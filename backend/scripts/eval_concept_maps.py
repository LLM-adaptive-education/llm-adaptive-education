"""Kavram haritası değerlendirmesi: Agent 1 (konu paketi) aynı kaynakla farklı modellerde.

Konular `eval/concept_maps/topics/<konu>/` altındadır (`source.txt`, `topic.txt`). Her çalıştırma
`runs/eval/<konu>/<model>/r<n>/` altına yazılır: ham LLM çıktısı (`llm_output.json`), kavram
haritası, konu bilgisi, testler, LLM çağrı kaydı, uyarılar ve `summary.json`. Biten çalıştırma
atlanır; yarıda kalan iş kaldığı yerden sürer. Anahtarı olmayan model mock'a düşmez, hata verir.

Kullanım (backend klasöründen):
    uv run python scripts/eval_concept_maps.py --topics newton
    uv run python scripts/eval_concept_maps.py --topics newton fotosentez \\
        --models gemini:gemini-2.5-flash evren:glm-5.3 --repeats 3

API'siz üretilen bir çıktıyı (ör. bir Claude Code agent'ı) aynı koddan geçirmek:
    uv run python scripts/eval_concept_maps.py --export-prompt <klasör> --topics fotosentez
    uv run python scripts/eval_concept_maps.py --topics fotosentez --models claude-code:sonnet \\
        --from-file <klasör>/output.json

Kod değişince kayıtlı ham çıktıları LLM'i yeniden çağırmadan işlemek (süre ve token korunur):
    uv run python scripts/eval_concept_maps.py --rebuild

Referans haritayla karşılaştırma ayrı bir adımdır (eşleştirme gerekir).
"""

import argparse
import asyncio
import json
import time
from pathlib import Path

import tutor.pipeline.topic as topic_stage
from tutor.config import REPO_ROOT, settings
from tutor.pipeline.assessment import score
from tutor.pipeline.ingest import ingest_files
from tutor.pipeline.llm_step import collect_warnings
from tutor.pipeline.topic import build_topic_package, format_chunks, render_markdown, to_package
from tutor.pipeline.topic.models import TopicPackageOut
from tutor.prompts import load_prompt
from tutor.schemas import Answer, ConceptMap, SourceIndex

TOPICS_DIR = REPO_ROOT / "eval" / "concept_maps" / "topics"
EVAL_RUNS = REPO_ROOT / "runs" / "eval"
DEFAULT_MODELS = [
    "gemini:gemini-2.5-flash",
    "openai:gpt-5-mini",
    "anthropic:claude-sonnet-5-5",
]
KEYS = {
    "gemini": "gemini_api_key",
    "openai": "openai_api_key",
    "anthropic": "anthropic_api_key",
    "evren": "evren_api_key",
}
# --from-file ile içe aktarılan çıktıların model etiketi "claude-code:<model>" olur.
SOURCE_RULE = "Kaynaklar esas; eksikleri dış bilgiyle tamamlayabilirsin (external: true)."
"""`build_topic_package` ile aynı kural (strict_sources kapalı)."""


def check_keys(models: list[str]) -> None:
    missing = [m for m in models if not getattr(settings, KEYS[m.partition(":")[0]], "")]
    if missing:
        raise SystemExit(f"anahtarı olmayan modeller (.env): {', '.join(missing)}")


def model_dir_name(route: str) -> str:
    return route.replace(":", "__").replace("/", "_")


def load_index(topic: str) -> SourceIndex:
    folder = TOPICS_DIR / topic
    title = (folder / "topic.txt").read_text(encoding="utf-8").strip()
    return ingest_files(title, [folder / "source.txt"], language="tr")


def export_prompt(topic: str, target: Path) -> None:
    """Diğer modellere giden prompt'u birebir dosyalara yazar (system, user, çıktı şeması)."""
    target.mkdir(parents=True, exist_ok=True)
    index = load_index(topic)
    prompt = load_prompt("topic_package", "tr")
    user = prompt.render_user(
        topic=index.topic, source_rule=SOURCE_RULE, chunks=format_chunks(index)
    )
    (target / "system.md").write_text(prompt.system, encoding="utf-8")
    (target / "user.md").write_text(user, encoding="utf-8")
    schema = TopicPackageOut.model_json_schema()
    (target / "schema.json").write_text(
        json.dumps(schema, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(f"{topic}: {prompt.id}, {len(index.chunks)} parça → {target}")


async def run_one(topic: str, route: str, repeat: int, from_file: Path | None = None) -> Path:
    """`from_file` verilirse LLM çağrılmaz: dışarıda (ör. API'siz, bir agent'la) aynı prompt'la
    üretilmiş `TopicPackageOut` JSON'u, API çıktısıyla aynı koddan (`to_package`) geçirilir."""
    out = EVAL_RUNS / topic / model_dir_name(route) / f"r{repeat}"
    if (out / "summary.json").exists():
        print(f"  atlandı (var): {out.relative_to(REPO_ROOT)}")
        return out
    out.mkdir(parents=True, exist_ok=True)
    index = load_index(topic)
    (out / "01_sources.json").write_text(index.model_dump_json(indent=2), encoding="utf-8")

    # Çağrı kaydı ve uyarılar bu çalıştırmanın klasörüne yazılsın; model bu çağrı için seçilir.
    settings.runs_dir, settings.llm_strong = out, route
    raw: list[TopicPackageOut] = []
    summary: dict = {"topic": topic, "model": route, "repeat": repeat}
    started = time.perf_counter()
    error = None
    try:
        if from_file is None:
            original = topic_stage.to_package

            def capture(o: TopicPackageOut, *args, **kwargs):  # ham çıktıyı da sakla
                raw.append(o)
                return original(o, *args, **kwargs)

            topic_stage.to_package = capture
            try:
                await build_topic_package(index, topic_id=f"eval_{topic}")
            finally:
                topic_stage.to_package = original
        else:
            raw.append(TopicPackageOut.model_validate_json(from_file.read_text(encoding="utf-8")))
            summary |= {"imported_from": str(from_file), "prompt_id": _prompt_id()}
    except Exception as e:  # başarısız çalıştırma da kayda geçer
        error = f"{type(e).__name__}: {e}"
    summary["seconds"] = None if from_file else round(time.perf_counter() - started, 1)
    calls = out / "llm_calls.jsonl"
    if calls.exists():
        records = [json.loads(line) for line in calls.read_text(encoding="utf-8").splitlines()]
        summary["attempts"] = len(records)
        summary["usage"] = records[-1].get("usage")
        summary["prompt_id"] = records[-1].get("prompt_id")
    if raw:
        (out / "llm_output.json").write_text(raw[-1].model_dump_json(indent=2), encoding="utf-8")
    if error and not raw:
        summary["error"] = error
        print(f"  HATA: {error}")
        _write(out / "summary.json", summary)
        return out
    return build(out, index, raw[-1], summary)


def build(out: Path, index: SourceIndex, output: TopicPackageOut, summary: dict) -> Path:
    """Ham çıktıyı `to_package`'tan geçirir; çıktıları ve özeti yazar."""
    with collect_warnings() as found:
        package = to_package(output, index, f"eval_{summary['topic']}")
    for name, obj in (
        ("02_concept_map", package.concept_map),
        ("02_topic_knowledge", package.knowledge),
        ("03_pre_test", package.pre_test),
        ("03_post_test", package.post_test),
    ):
        (out / f"{name}.json").write_text(obj.model_dump_json(indent=2), encoding="utf-8")
    (out / "konu_bilgisi.md").write_text(
        render_markdown(package.knowledge, index.sources), encoding="utf-8"
    )
    summary = {k: v for k, v in summary.items() if k != "error"}
    summary |= {"warnings": found} | stats(package.concept_map, package.pre_test)
    _write(out / "summary.json", summary)
    return out


def rebuild_all() -> list[dict]:
    """Kayıtlı ham çıktıları güncel kodla yeniden işler; LLM çağrılmaz."""
    rows = []
    for summary_path in sorted(EVAL_RUNS.glob("*/*/r*/summary.json")):
        out = summary_path.parent
        output = _saved_output(out)
        if output is None:
            print(f"  ham çıktı yok, atlandı: {out.relative_to(REPO_ROOT)}")
            continue
        summary = json.loads(summary_path.read_text(encoding="utf-8"))
        index = SourceIndex.model_validate_json((out / "01_sources.json").read_text("utf-8"))
        (out / "llm_output.json").write_text(output.model_dump_json(indent=2), encoding="utf-8")
        build(out, index, output, summary)
        rows.append(json.loads(summary_path.read_text(encoding="utf-8")))
    return rows


def _saved_output(out: Path) -> TopicPackageOut | None:
    if (out / "llm_output.json").exists():
        return TopicPackageOut.model_validate_json((out / "llm_output.json").read_text("utf-8"))
    for path in sorted((out / "llm_warnings").glob("*.json"), reverse=True):
        data = json.loads(path.read_text(encoding="utf-8"))
        if "output" in data:  # eski çalıştırmalar ham çıktıyı yalnızca uyarı dosyasında tutar
            return TopicPackageOut.model_validate(data["output"])
    return None


def _prompt_id() -> str:
    return load_prompt("topic_package", "tr").id


def _write(path: Path, data: dict) -> None:
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


def stats(cmap: ConceptMap, pre) -> dict:
    """Referanssız ölçülebilenler: sayılar ve teşhis gücü (hepsi doğru öğrencide ölçülmeyen)."""
    subs = [c for c in cmap.concepts if c.parent_id]
    correct = [
        Answer(
            question_id=q.id,
            option_index=next(i for i, o in enumerate(q.options) if o.correct),
            response_ms=0,
        )
        for q in pre.questions
        if any(o.correct for o in q.options)
    ]
    result = score(pre, "eval", correct, cmap)
    unmeasured = [c.name for c in subs if c.id not in result.concept_scores]
    return {
        "main_concepts": len(cmap.main_concepts()),
        "subconcepts": len(subs),
        "prerequisites": len(cmap.prerequisites),
        "links": len(cmap.links),
        "pre_questions": len(pre.questions),
        "unmeasured_when_all_correct": unmeasured,
    }


def print_table(rows: list[dict]) -> None:
    head = f"{'konu':<16}{'model':<32}{'sn':>6}{'ana':>5}{'alt':>5}{'önk':>5}{'yan':>5}"
    head += f"{'soru':>6}{'ölçülmeyen':>12}{'uyarı':>7}{'çıktı tok':>11}"
    print("\n" + head)
    for r in rows:
        seconds = r.get("seconds") or "-"
        if "error" in r:
            print(f"{r['topic']:<16}{r['model']:<32}{seconds:>6}  HATA: {r['error'][:60]}")
            continue
        usage = r.get("usage") or {}
        unmeasured = f"{len(r['unmeasured_when_all_correct'])}/{r['subconcepts']}"
        print(
            f"{r['topic']:<16}{r['model']:<32}{seconds:>6}{r['main_concepts']:>5}"
            f"{r['subconcepts']:>5}{r['prerequisites']:>5}{r['links']:>5}{r['pre_questions']:>6}"
            f"{unmeasured:>12}{len(r['warnings']):>7}{usage.get('output_tokens', '-'):>11}"
        )


async def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--topics", nargs="+", default=sorted(p.name for p in TOPICS_DIR.iterdir()))
    parser.add_argument("--models", nargs="+", default=DEFAULT_MODELS)
    parser.add_argument("--repeats", type=int, default=1)
    parser.add_argument(
        "--from-file",
        type=Path,
        help="LLM çağırmadan bu JSON çıktısını işle (tek konu, tek model etiketi, ör. "
        "claude-code:sonnet)",
    )
    parser.add_argument("--repeat", type=int, default=1, help="--from-file için tekrar numarası")
    parser.add_argument("--export-prompt", type=Path, help="prompt'u <klasör>/<konu>/ altına yaz")
    parser.add_argument("--rebuild", action="store_true", help="kayıtlı ham çıktıları yeniden işle")
    args = parser.parse_args()
    if args.export_prompt:
        for topic in args.topics:
            export_prompt(topic, args.export_prompt / topic)
        return
    if args.rebuild:
        print_table(rebuild_all())
        return
    if args.from_file:
        (topic,), (route,) = args.topics, args.models
        out = await run_one(topic, route, args.repeat, from_file=args.from_file)
        print_table([json.loads((out / "summary.json").read_text(encoding="utf-8"))])
        return
    check_keys(args.models)
    rows = []
    for topic in args.topics:
        for route in args.models:
            for repeat in range(1, args.repeats + 1):
                print(f"{topic} · {route} · r{repeat}", flush=True)
                out = await run_one(topic, route, repeat)
                rows.append(json.loads((out / "summary.json").read_text(encoding="utf-8")))
    print_table(rows)


if __name__ == "__main__":
    asyncio.run(main())
