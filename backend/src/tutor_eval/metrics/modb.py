"""Mod B metrikleri (docs/degerlendirme_plani.md, D6): web araması ve konu hazırlığı. LLM gerekmez.

Kaynak: `runs/eval/modb/<konu>/<model>/r1/` (`00_research.json`, `01_sources.json`,
`02_concept_map.json`, testler, `manifest.json`).

Her konu için:
- Kullanılabilir kaynak oranı: aramanın bulduğu ve denenen sayfalardan metni alınıp
  kullanılanların oranı (kaynak sınırı dolduğu için denenmeyenler paydaya girmez); atlanma
  nedenleri (kısa metin: çoğunlukla JavaScript ile yüklenen sayfa, indirme hatası…).
- Kaynak çeşitliliği: kullanılan kaynak ve alan adı sayısı; tek kaynağın parçalar içindeki en
  büyük payı (bir sayfanın kaynak setinde baskın olması).
- Dış bilgi: kaynağa değil modelin kendi bilgisine dayandığı işaretlenen kavram sayısı.
- Kapsam: ana ve alt kavram sayısı; referans haritayla ve aynı konunun Mod A (verilen kaynak)
  Gemini haritalarıyla karşılaştırma. Ana kavramların adları elle incelemek için listelenir
  (anlamsal eşleştirme yapılmaz).
- Harita ve test kural metrikleri `tutor_eval.metrics.agent1` ile aynıdır.
- Cevabı veren model sürümü (`model_versions`): istenen modelden farklıysa raporda belirtilir.

Kullanım (backend klasöründen):
    uv run python -m tutor_eval.metrics.modb [--out ../runs/eval] [--write]
"""

import argparse
import json
import re
import statistics
from collections import Counter
from pathlib import Path
from urllib.parse import urlparse

from tutor.config import REPO_ROOT
from tutor.schemas import ConceptMap

from .agent1 import run_metrics

SCORES = REPO_ROOT / "eval" / "modb" / "scores.json"
REFERENCES = REPO_ROOT / "eval" / "concept_maps" / "topics"
BASE_MODEL = "gemini__gemini-2.5-flash"


def _json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def _domain(url: str | None) -> str:
    host = urlparse(url or "").netloc.lower()
    return host.removeprefix("www.")


LIMIT_REASON = "kaynak sınırına ulaşıldı"  # yeterli kaynak bulundu; sayfa kullanılamaz değil


def _reason(note: str | None) -> str:
    """Atlanma notunu kısa bir nedene indirger: "metin çok kısa (229 karakter)" → "metin çok
    kısa"; "indirilemedi: HTTPStatusError: … '403 Forbidden' …" → "indirilemedi: 403"."""
    note = (note or "bilinmiyor").strip()
    if note.startswith("indirilemedi"):
        code = re.search(r"\b([45]\d\d)\b", note)
        if code:
            return f"indirilemedi: {code.group(1)}"
        if "bayttan büyük" in note:
            return "indirilemedi: sayfa çok büyük"
        return "indirilemedi"
    return note.split("(")[0].strip()


def _map_counts(cmap: ConceptMap) -> dict:
    mains = cmap.main_concepts()
    return {
        "main": len(mains),
        "sub": len(cmap.concepts) - len(mains),
        "main_names": [m.name for m in mains],
    }


def research_metrics(run_dir: Path) -> dict:
    research = _json(run_dir / "00_research.json")
    pages = research.get("pages", [])
    used = [p for p in pages if p.get("status") == "used"]
    skipped = Counter(_reason(p.get("note")) for p in pages if p.get("status") != "used")
    index = _json(run_dir / "01_sources.json")
    per_source = Counter(ch["source_id"] for ch in index["chunks"])
    total = sum(per_source.values())
    tried = len(pages) - skipped.get(LIMIT_REASON, 0)  # sınır yüzünden denenmeyenler hariç
    return {
        "found": len(pages),
        "tried": tried,
        "used": len(used),
        "usable_rate": round(len(used) / tried, 3) if tried else None,
        "skipped": dict(skipped),
        "sources": len(index["sources"]),
        "domains": sorted({_domain(s.get("uri")) for s in index["sources"]}),
        "chunks": total,
        "top_source_share": round(max(per_source.values()) / total, 3) if total else None,
    }


def topic_row(run_dir: Path, out: Path) -> dict:
    topic = run_dir.parts[-3]
    manifest = _json(run_dir / "manifest.json")
    row = {
        "topic": topic,
        "model": manifest["model"],
        "model_versions": manifest["calls"].get("model_versions") or [],
        "status": manifest["status"],
        "error": manifest["error"],
        "seconds": manifest["seconds"],
    }
    timings = run_dir / "timings.json"
    if timings.exists():
        row["timings"] = _json(timings)
    if manifest["status"] != "ok":
        return row
    row["research"] = research_metrics(run_dir)
    cmap = ConceptMap.model_validate_json((run_dir / "02_concept_map.json").read_text("utf-8"))
    row["external_concepts"] = sum(
        any(ref.external for ref in c.source_refs) for c in cmap.concepts
    )
    row["map"] = _map_counts(cmap)
    row["agent1"] = {k: v for k, v in run_metrics(run_dir).items() if k in ("map", "pre", "post")}

    ref_path = REFERENCES / topic / "reference.json"
    if ref_path.exists():
        ref = ConceptMap.model_validate_json(ref_path.read_text("utf-8"))
        row["reference"] = _map_counts(ref)
        row["main_minus_reference"] = row["map"]["main"] - row["reference"]["main"]
    mode_a = []
    for p in sorted((out / "agent1" / topic / BASE_MODEL).glob("*/02_concept_map.json")):
        mode_a.append(_map_counts(ConceptMap.model_validate_json(p.read_text("utf-8"))))
    if mode_a:
        row["mode_a"] = {
            "runs": len(mode_a),
            "main_mean": round(statistics.mean(m["main"] for m in mode_a), 2),
            "sub_mean": round(statistics.mean(m["sub"] for m in mode_a), 2),
            "main_names_r1": mode_a[0]["main_names"],
        }
    return row


def collect(out: Path) -> list[dict]:
    return [topic_row(p.parent, out) for p in sorted(out.glob("modb/*/*/*/manifest.json"))]


def summarize(rows: list[dict]) -> dict:
    ok = [r for r in rows if r["status"] == "ok"]
    found = sum(r["research"]["found"] for r in ok)
    tried = sum(r["research"]["tried"] for r in ok)
    used = sum(r["research"]["used"] for r in ok)
    skipped: Counter = Counter()
    for r in ok:
        skipped.update(r["research"]["skipped"])
    return {
        "topics": len(rows),
        "ok": len(ok),
        "model_versions": sorted({v for r in rows for v in r["model_versions"]}),
        "found": found,
        "tried": tried,
        "used": used,
        "usable_rate": round(used / tried, 3) if tried else None,
        "skipped": dict(skipped),
        "top_source_share_mean": round(
            statistics.mean(r["research"]["top_source_share"] for r in ok), 3
        )
        if ok
        else None,
        "external_concepts": sum(r["external_concepts"] for r in ok),
        "seconds_median": statistics.median(r["seconds"] for r in ok) if ok else None,
    }


def markdown(rows: list[dict]) -> str:
    head = (
        "| konu | bulunan | kullanılan | alan adı | en büyük kaynak payı | ana / alt "
        "| referans ana / alt | Mod A ana / alt | dış bilgi | süre (sn) |\n"
        "|---|---|---|---|---|---|---|---|---|---|"
    )
    lines = [head]
    for r in rows:
        if r["status"] != "ok":
            lines.append(f"| {r['topic']} | hata: {r['error']} |||||||||")
            continue
        rs, m = r["research"], r["map"]
        ref = r.get("reference")
        ma = r.get("mode_a")
        lines.append(
            f"| {r['topic']} | {rs['found']} | {rs['used']} | {len(rs['domains'])} "
            f"| {rs['top_source_share']} | {m['main']} / {m['sub']} "
            f"| {f'{ref["main"]} / {ref["sub"]}' if ref else '—'} "
            f"| {f'{ma["main_mean"]} / {ma["sub_mean"]}' if ma else '—'} "
            f"| {r['external_concepts']} | {r['seconds']} |"
        )
    return "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--out", type=Path, default=REPO_ROOT / "runs" / "eval")
    parser.add_argument("--write", action="store_true", help=f"sonuçları {SCORES} dosyasına yaz")
    args = parser.parse_args()
    rows = collect(args.out)
    result = {"summary": summarize(rows), "topics": rows}
    print(markdown(rows))
    print()
    print(json.dumps(result["summary"], ensure_ascii=False, indent=1))
    if args.write:
        SCORES.parent.mkdir(parents=True, exist_ok=True)
        SCORES.write_text(json.dumps(result, ensure_ascii=False, indent=1) + "\n", "utf-8")
        print(f"yazıldı: {SCORES.relative_to(REPO_ROOT)}")


if __name__ == "__main__":
    main()
