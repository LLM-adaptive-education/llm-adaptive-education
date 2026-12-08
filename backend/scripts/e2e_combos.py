"""Karar matrisinden çıkan model birleşimlerini uygulamanın hattıyla uçtan uca çalıştırır (D9):
konu hazırlığı (Agent 1) → iki profil için ders (planlayıcı → Agent 2 → Agent 3 → medya).
Batch API yok; süreler bir kullanıcının gerçekten bekleyeceği süredir.

Birleşimler (Agent 1 / Agent 2 / Agent 3):
- B: gpt-6.1-terra / deepseek-v4.1-flash / gpt-6.1-terra
- C: gpt-6.1-terra / gpt-6-luna / gpt-6.1-terra
- D: gpt-6-luna / deepseek-v4.1-flash / gpt-6-luna
Aynı Agent 1 modelini kullanan birleşimler konu paketini paylaşır (B ve C). Kaynak, değerlendirme
konusunun kaynağıdır (`eval/concept_maps/topics/<konu>/source.txt`); profiller ve ön test
cevapları değerlendirme üretimindekilerle aynıdır (`tutor_eval.generate.profiles`). Dersler
sırayla üretilir (paralel istek bekleme süresini bozmasın); segmentler uygulamadaki gibi en çok
3'er paralel.

Çıktılar `runs/eval_e2e/` altında (konu `topic_e2e_<konu>_<model>`, ders
`lesson_e2e_<konu>_<birleşim, küçük harf>_<profil>`); her klasörün çağrı kaydı kendi
`llm_calls.jsonl`'ında.
Yeniden çalıştırmada biten aşamalar atlanır. Ses varsayılan olarak sahte TTS (EVREN'in süresi model
seçimiyle ilgisiz); gerçek ses için `--tts`. Rapor: `runs/eval_e2e/rapor_<konu>.md`.

Anahtarı olmayan sağlayıcı sessizce sahte modele düşeceği için betik başta durur. `--mock`: bütün
modeller sahte (API çağrısı yok, çıktı `runs/eval_e2e_mock/`), betiğin kendisini denemek için.

Kullanım (backend klasöründen):
    uv run python scripts/e2e_combos.py [--topic newton] [--combos B C D] [--tts] [--mock]
"""

import argparse
import asyncio
import json
import shutil
import time
from pathlib import Path
from types import SimpleNamespace

from tutor.config import REPO_ROOT, settings
from tutor.pipeline.assessment import score
from tutor.pipeline.llm_step import use_routes
from tutor.pipeline.runner import LessonInput, TopicInput, prepare_lesson, prepare_topic
from tutor.providers.llm import log_calls_to, resolved_provider
from tutor.schemas import Assessment, ConceptMap
from tutor_eval.generate.profiles import PROFILES, answers_for
from tutor_eval.metrics.system import cost

TERRA, LUNA, DEEPSEEK = "openai:gpt-6.1-terra", "openai:gpt-6-luna", "alibaba:deepseek-v4.1-flash"
COMBOS = {
    "B": (TERRA, DEEPSEEK, TERRA),
    "C": (TERRA, LUNA, TERRA),
    "D": (LUNA, DEEPSEEK, LUNA),
}
TOPICS_DIR = REPO_ROOT / "eval" / "concept_maps" / "topics"
OUT = REPO_ROOT / "runs" / "eval_e2e"


class Context(SimpleNamespace):
    """`prepare_topic` / `prepare_lesson`'ın kullandığı `JobContext` alanları."""

    def emit(self, type: str, message: str = "", **data) -> None:
        print(f"  [{self.job.id}] {message}", flush=True)


def short(route: str) -> str:
    return route.split(":", 1)[1].replace(".", "_")


def label(route: str) -> str:
    return route.split(":", 1)[1]


def ctx(run_dir: Path) -> Context:
    return Context(job=SimpleNamespace(id=run_dir.name), run_dir=run_dir)


async def topic(name: str, model: str) -> Path:
    d = OUT / f"topic_e2e_{name}_{short(model)}"
    (d / "uploads").mkdir(parents=True, exist_ok=True)
    shutil.copy(TOPICS_DIR / name / "source.txt", d / "uploads" / "source.txt")
    title = (TOPICS_DIR / name / "topic.txt").read_text(encoding="utf-8").strip()
    started = time.perf_counter()
    with use_routes(strong=model), log_calls_to(d):
        await prepare_topic(ctx(d), TopicInput(topic=title, files=["source.txt"]))
    print(f"konu {d.name}: {time.perf_counter() - started:.1f} sn (bitmişse atlandı)")
    return d


def learners(topic_dir: Path) -> None:
    cmap = ConceptMap.model_validate_json((topic_dir / "02_concept_map.json").read_text())
    pre = Assessment.model_validate_json((topic_dir / "03_pre_test.json").read_text())
    (OUT / "learners").mkdir(parents=True, exist_ok=True)
    for key, profile in PROFILES.items():
        (OUT / "learners" / f"{profile.learner_id}.json").write_text(
            profile.model_dump_json(indent=2), encoding="utf-8"
        )
        result = score(pre, profile.learner_id, answers_for(key, pre, cmap), cmap)
        (topic_dir / f"04_pre_result_{profile.learner_id}.json").write_text(
            result.model_dump_json(indent=2), encoding="utf-8"
        )


async def lesson(topic_dir: Path, name: str, combo: str, key: str) -> Path:
    _, a2, a3 = COMBOS[combo]
    d = OUT / f"lesson_e2e_{name}_{combo.lower()}_{key}"
    d.mkdir(parents=True, exist_ok=True)
    inp = LessonInput(topic_id=topic_dir.name, learner_id=PROFILES[key].learner_id)
    with use_routes(strong=a2, fast=a3), log_calls_to(d):
        await prepare_lesson(ctx(d), inp)
    return d


def run_cost(d: Path) -> tuple[float, int, int]:
    """(liste fiyatıyla maliyet, çağrı, hatalı çağrı)."""
    total, calls, errors = 0.0, 0, 0
    f = d / "llm_calls.jsonl"
    for line in f.read_text(encoding="utf-8").splitlines() if f.exists() else []:
        c = json.loads(line)
        calls += 1
        if c.get("error") or not c.get("usage"):
            errors += 1
            continue
        total += cost(c["provider"], c["model"], c["usage"]) or 0.0
    return total, calls, errors


def timings(d: Path) -> dict:
    f = d / "timings.json"
    return json.loads(f.read_text()) if f.exists() else {}


def report(name: str, combos: list[str]) -> str:
    lines = [
        f"# Uçtan uca birleşimler ({name})",
        "",
        "Bekleme: konu = Agent 1; ders = senaryo + segmentler (segmentler en çok 3'er paralel; "
        "medya dahil, ses sahte TTS ise neredeyse 0). Maliyet liste fiyatıyla "
        "(`tutor_eval.metrics.system.PRICES`).",
        "",
        "| Birleşim | Agent 1 / 2 / 3 | Konu (sn) | Ders a (sn) | Ders b (sn) | Toplam a (sn) | "
        "Maliyet konu | Maliyet ders a | Maliyet ders b | Hatalı çağrı |",
        "|---|---|---|---|---|---|---|---|---|---|",
    ]
    for combo in combos:
        a1, a2, a3 = COMBOS[combo]
        td = OUT / f"topic_e2e_{name}_{short(a1)}"
        t_topic = timings(td).get("topic")
        c_topic, n, e = run_cost(td)
        cells, costs, errs = [], [], e
        for key in PROFILES:
            ld = OUT / f"lesson_e2e_{name}_{combo.lower()}_{key}"
            t = timings(ld)
            segs = [v for k, v in t.items() if k.startswith("segment_")]
            wait = t.get("storyboard", 0) + (max(segs) if segs else 0)
            cells.append(round(wait, 1) if segs else None)
            c, _, e = run_cost(ld)
            costs.append(round(c, 4))
            errs += e
        total_a = round(t_topic + cells[0], 1) if None not in (t_topic, cells[0]) else None
        lines.append(
            f"| {combo} | {label(a1)} / {label(a2)} / {label(a3)} | "
            f"{t_topic and round(t_topic, 1)} | {cells[0]} | {cells[1]} | {total_a} | "
            f"{c_topic:.4f} | {costs[0]} | {costs[1]} | {errs} |"
        )
    return "\n".join(lines) + "\n"


async def main_async(name: str, combos: list[str]) -> None:
    topics: dict[str, Path] = {}
    for combo in combos:
        a1 = COMBOS[combo][0]
        if a1 not in topics:
            topics[a1] = await topic(name, a1)
            learners(topics[a1])
        for key in PROFILES:
            started = time.perf_counter()
            d = await lesson(topics[a1], name, combo, key)
            print(f"ders {d.name}: {time.perf_counter() - started:.1f} sn", flush=True)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--topic", default="newton", help="eval/concept_maps/topics altındaki konu")
    parser.add_argument("--combos", nargs="+", default=list(COMBOS), choices=list(COMBOS))
    parser.add_argument("--tts", action="store_true", help="ayardaki TTS sağlayıcısını kullan")
    parser.add_argument("--mock", action="store_true", help="sahte modellerle dene (API yok)")
    args = parser.parse_args()
    global OUT
    if args.mock:
        OUT = OUT.with_name("eval_e2e_mock")
        for combo in COMBOS:
            COMBOS[combo] = tuple(f"mock:{r.split(':', 1)[1]}" for r in COMBOS[combo])
    missing = {
        r.split(":")[0]
        for c in args.combos
        for r in COMBOS[c]
        if not args.mock and resolved_provider(r.split(":")[0]) == "mock"
    }
    if missing:
        raise SystemExit(f"anahtar yok: {', '.join(sorted(missing))} (.env)")
    settings.runs_dir = OUT  # konu, öğrenci ve ders klasörleri burada aranır
    if not args.tts:
        settings.tts_provider = "mock"
    OUT.mkdir(parents=True, exist_ok=True)
    print(
        f"konu: {args.topic} · birleşimler: {' '.join(args.combos)} · TTS: {settings.tts_provider}"
    )
    asyncio.run(main_async(args.topic, args.combos))
    text = report(args.topic, args.combos)
    path = OUT / f"rapor_{args.topic}.md"
    path.write_text(text, encoding="utf-8")
    print(text)
    print(f"rapor: {path}")


if __name__ == "__main__":
    main()
