"""Kavram haritalarını referansa göre puanlar.

Girdiler:
- referans: `eval/concept_maps/topics/<konu>/reference.json`
- model çıktısı: `runs/eval/<konu>/<model>/r1/02_concept_map.json` (+ `summary.json`)
- eşleştirme: `eval/concept_maps/alignments/<konu>/<model>.json` — her model alt kavramının karşılık
  geldiği referans kavramlar (boş liste: karşılığı yok). Ana kavram eşlemesi elle yapılmaz,
  alt kavramlardan türetilir: bir model ana kavramı, en az iki alt kavramının (alt kavramı
  ikiden azsa birinin) düştüğü referans ana kavramlara karşılık gelir.

Ölçütler (alt kavram düzeyi esastır):
- kapsama (recall): referans alt kavramlarından en az bir model alt kavramıyla karşılanan oran
- geçerlilik (precision): model alt kavramlarından bir referans kavrama karşılık gelen oran
- birebir uyum: tam olarak bir model alt kavramıyla ve yalnızca onunla karşılanan referans alt
  kavram oranı (bölme ve birleştirme bunu düşürür; ayrıntı düzeyinin uyumu)
- hiyerarşi: eşleşen alt kavramlardan doğru ana kavramın altında olanların oranı
- ön koşul doğruluğu (precision): eşlenebilen model ön koşullarından referansta da geçerli olanlar
  (referansta geçişli olarak A, B'nin gerektirdiği bir kavramsa doğru)
- ön koşul kapsaması (recall): referans ön koşullarından modelde geçişli olarak bulunanlar
- sıra: ana kavram sırasının referansla Kendall tau benzerliği (-1..1)
- karışıklık bağlantıları: referanstaki "karıştırılır" bağlantılarından modelde ("karıştırılır"
  ya da "karşıtı" türüyle) aynı iki kavram arasında kurulanlar

Kullanım (backend klasöründen): uv run python scripts/score_concept_maps.py
Çıktı: eval/concept_maps/scores.json
"""

import itertools
import json
from collections import Counter, defaultdict

from tutor.config import REPO_ROOT
from tutor.schemas import ConceptMap

EVAL = REPO_ROOT / "eval" / "concept_maps"
RUNS = REPO_ROOT / "runs" / "eval"


def load_map(path) -> ConceptMap:
    return ConceptMap.model_validate_json(path.read_text(encoding="utf-8"))


def score_run(topic: str, model: str) -> dict:
    ref = load_map(EVAL / "topics" / topic / "reference.json")
    run = RUNS / topic / model / "r1"
    pred = load_map(run / "02_concept_map.json")
    summary = json.loads((run / "summary.json").read_text(encoding="utf-8"))
    align = json.loads((EVAL / "alignments" / topic / f"{model}.json").read_text("utf-8"))
    refs: dict[str, list[str]] = {k: v["refs"] for k, v in align["subconcepts"].items()}

    ref_ids = {c.id for c in ref.concepts}
    ref_subs = [c.id for c in ref.concepts if c.parent_id]
    pred_subs = [c for c in pred.concepts if c.parent_id]
    missing = [c.id for c in pred_subs if c.id not in refs]
    unknown = {r for v in refs.values() for r in v} - ref_ids
    if missing or unknown:
        raise SystemExit(f"{topic}/{model}: eşleşmemiş {missing}, bilinmeyen referans {unknown}")

    def ref_main(rid: str) -> str:
        return ref.main_of(rid)

    # Ana kavram eşlemesi: alt kavramların düştüğü referans ana kavramlar
    main_map: dict[str, list[str]] = {}
    for m in pred.main_concepts():
        kids = pred.children(m.id)
        hits = Counter(
            r for s in kids for r in {ref_main(x) for x in refs[s.id]}
        )  # alt kavram sayısı
        need = 2 if len(kids) > 2 else 1
        main_map[m.id] = sorted(r for r, n in hits.items() if n >= need)
    all_refs = refs | main_map  # model kavramı → referans kavramlar

    # Alt kavramlar
    covered = {r for s in pred_subs for r in refs[s.id] if r in ref_subs}
    valid = [s for s in pred_subs if refs[s.id]]
    by_ref = defaultdict(list)
    for s in pred_subs:
        for r in refs[s.id]:
            by_ref[r].append(s.id)
    one_to_one = [r for r in ref_subs if len(by_ref[r]) == 1 and refs[by_ref[r][0]] == [r]]
    recall = len(covered) / len(ref_subs)
    precision = len(valid) / len(pred_subs) if pred_subs else 0.0
    f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0

    # Hiyerarşi
    pairs = [(s, r) for s in pred_subs for r in refs[s.id] if r in ref_subs]
    in_place = [(s, r) for s, r in pairs if ref_main(r) in main_map[s.parent_id]]
    misplaced = sorted({s.name for s, r in pairs if (s, r) not in in_place})

    # Ana kavramlar
    ref_mains = [c.id for c in ref.main_concepts()]
    covered_mains = {r for v in main_map.values() for r in v}
    main_recall = len(covered_mains & set(ref_mains)) / len(ref_mains)
    main_precision = sum(bool(v) for v in main_map.values()) / len(main_map)

    # Ön koşullar
    ref_requires = {c.id: ref.requires(c.id) for c in ref.concepts}
    judged = correct = 0
    for e in pred.prerequisites:
        a, b = all_refs.get(e.prerequisite_id, []), all_refs.get(e.concept_id, [])
        cand = [(x, y) for x in a for y in b if x != y]
        if not cand:
            continue
        judged += 1
        correct += any(x in ref_requires[y] for x, y in cand)
    pred_requires = {c.id: pred.requires(c.id) for c in pred.concepts}
    inverse = defaultdict(list)
    for pid, rs in all_refs.items():
        for r in rs:
            inverse[r].append(pid)
    ref_edges = [(e.prerequisite_id, e.concept_id) for e in ref.prerequisites]
    found = sum(
        any(a != b and a in pred_requires[b] for a in inverse[x] for b in inverse[y])
        for x, y in ref_edges
    )

    # Sıra (Kendall tau)
    pred_order = pred.main_order()
    position = {}
    for i, m in enumerate(pred_order):
        for r in main_map[m]:
            position.setdefault(r, i)
    common = [r for r in ref.main_order() if r in position]
    conc = disc = 0
    for x, y in itertools.combinations(common, 2):  # referansta x, y'den önce
        if position[x] < position[y]:
            conc += 1
        elif position[x] > position[y]:
            disc += 1
    tau = (conc - disc) / (conc + disc) if conc + disc else None

    # Karışıklık bağlantıları
    confused = [(x.source_id, x.target_id) for x in ref.links if x.kind == "confused_with"]
    pred_links = [
        (x.source_id, x.target_id)
        for x in pred.links
        if x.kind in ("confused_with", "contrasts_with")
    ]

    def catches(a: str, b: str, x: str, y: str) -> bool:  # iki uç da birebir eşleşmeli
        ra, rb = all_refs.get(a, []), all_refs.get(b, [])
        if {x, y} <= set(ra) or {x, y} <= set(rb):  # iki uç tek kavramda: yanılgı ayrılmamış
            return False
        return (x in ra and y in rb) or (y in ra and x in rb)

    caught = sum(any(catches(a, b, x, y) for a, b in pred_links) for x, y in confused)

    not_concepts = [
        {"name": s.name, "note": align["subconcepts"][s.id]["note"]}
        for s in pred_subs
        if not refs[s.id]
    ]
    return {
        "topic": topic,
        "model": model,
        "main_concepts": len(main_map),
        "subconcepts": len(pred_subs),
        "ref_main_concepts": len(ref_mains),
        "ref_subconcepts": len(ref_subs),
        "sub_recall": round(recall, 3),
        "sub_precision": round(precision, 3),
        "sub_f1": round(f1, 3),
        "one_to_one": round(len(one_to_one) / len(ref_subs), 3),
        "main_recall": round(main_recall, 3),
        "main_precision": round(main_precision, 3),
        "hierarchy": round(len(in_place) / len(pairs), 3) if pairs else None,
        "prereq_precision": round(correct / judged, 3) if judged else None,
        "prereq_recall": round(found / len(ref_edges), 3) if ref_edges else None,
        "prereq_judged": judged,
        "order_tau": round(tau, 3) if tau is not None else None,
        "confusions_caught": caught,
        "confusions_total": len(confused),
        "missing_ref_subconcepts": [ref.concept(r).name for r in ref_subs if r not in covered],
        "not_concepts": not_concepts,
        "misplaced": misplaced,
        "merged": [s.name for s in pred_subs if sum(r in ref_subs for r in refs[s.id]) > 1],
        "split": [ref.concept(r).name for r in ref_subs if len(by_ref[r]) > 1],
        "unmeasured": len(summary.get("unmeasured_when_all_correct", [])),
        "warnings": len(summary.get("warnings", [])),
        "seconds": summary.get("seconds"),
        "output_tokens": (summary.get("usage") or {}).get("output_tokens"),
    }


def main() -> None:
    rows = []
    for topic_dir in sorted((EVAL / "alignments").iterdir()):
        for f in sorted(topic_dir.glob("*.json")):
            rows.append(score_run(topic_dir.name, f.stem))
    (EVAL / "scores.json").write_text(
        json.dumps(rows, ensure_ascii=False, indent=1) + "\n", encoding="utf-8"
    )
    cols = [
        ("sub_recall", "kapsama"),
        ("sub_precision", "geçerli"),
        ("sub_f1", "F1"),
        ("one_to_one", "birebir"),
        ("hierarchy", "hiyer."),
        ("main_recall", "ana-kap"),
        ("prereq_precision", "önk-doğ"),
        ("prereq_recall", "önk-kap"),
        ("order_tau", "sıra"),
    ]
    head = f"{'konu':<16}{'model':<28}" + "".join(f"{n:>9}" for _, n in cols) + f"{'karış.':>8}"
    print(head)
    for r in rows:
        vals = "".join(f"{(r[k] if r[k] is not None else '-'):>9}" for k, _ in cols)
        print(
            f"{r['topic']:<16}{r['model']:<28}{vals}{r['confusions_caught']:>4}/{r['confusions_total']}"
        )
    by_model = defaultdict(list)
    for r in rows:
        by_model[r["model"]].append(r)
    print("\nORTALAMA (3 konu)")
    for model, rs in by_model.items():
        avg = {
            k: round(
                sum(r[k] for r in rs if r[k] is not None)
                / max(1, sum(r[k] is not None for r in rs)),
                3,
            )
            for k, _ in cols
        }
        print(f"{'':<16}{model:<28}" + "".join(f"{avg[k]:>9}" for k, _ in cols))


if __name__ == "__main__":
    main()
