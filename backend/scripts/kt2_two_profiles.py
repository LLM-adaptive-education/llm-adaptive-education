"""KT2 kontrolü: aynı konudan iki farklı öğrenci için iki ders üretir ve karşılaştırır.

Agent 1 yeniden çalışmaz; var olan bir konu çalıştırmasının (`runs/topic_*`) kavram haritası ve
ön testi kullanılır. İki sahte öğrenci:
- A: lise, futbol, yavaş ve temelden; ön testte her soruda yanlış şık seçer.
- B: üniversite, müzik, hızlı ve özet; ön testte yalnızca son kavramı ölçen soruları yanlış yapar.

Kullanım (backend klasöründen):
    uv run python scripts/kt2_two_profiles.py [--topic topic_xxx] [--new-topic]

`--topic` verilmezse kavram haritası olan en yeni konu kullanılır. `--new-topic` ile Agent 1 aynı
kaynaklardan yeniden çalışır (prompt değişikliğini denemek için); yeni konu `<konu>_r<n>` olur.
Dersler `runs/lesson_kt2_<konu>_a|b/` altına yazılır (tarayıcıda `?lesson=<klasör>`); yeniden
çalıştırmada biten aşamalar atlanır.
Rapor: `runs/kt2_<konu>.md`
"""

import argparse
import asyncio
import shutil
from pathlib import Path
from types import SimpleNamespace

from tutor.config import settings
from tutor.pipeline.assessment import score
from tutor.pipeline.runner import (
    LessonInput,
    RunStore,
    TopicInput,
    prepare_lesson,
    prepare_topic,
    topic_store,
)
from tutor.schemas import (
    Answer,
    Assessment,
    BuiltLesson,
    ConceptMap,
    LearnerProfile,
    LessonPlan,
)

PROFILES = {
    "a": LearnerProfile(
        learner_id="lr_kt2_a",
        nickname="Deniz",
        language="tr",
        age_range="13-17",
        education="high_school",
        hobbies=["futbol"],
        favorite_interests="Futbol oynuyorum, Galatasaray maçlarını kaçırmam.",
        learning_preference="step_by_step",
        tone="friendly_humorous",
        pace="slow_detailed",
        learning_style="from_basics",
    ),
    "b": LearnerProfile(
        learner_id="lr_kt2_b",
        nickname="Selin",
        language="tr",
        age_range="18-22",
        education="bachelor",
        field="mühendislik",
        hobbies=["müzik"],
        favorite_interests="Gitar çalıyorum, ses kaydı ve miksaj yapıyorum.",
        learning_preference="big_picture",
        tone="formal",
        pace="fast_summary",
        learning_style="key_points_only",
    ),
}


class Context(SimpleNamespace):
    """`prepare_lesson`'ın kullandığı `JobContext` alanları; ilerleme ekrana yazılır."""

    def emit(self, type: str, message: str = "", **data) -> None:
        print(f"  [{self.job.id}] {message}")


def latest_topic() -> str:
    dirs = sorted(
        (d for d in settings.runs_dir.glob("topic_*") if (d / "02_concept_map.json").exists()),
        key=lambda d: d.stat().st_mtime,
    )
    if not dirs:
        raise SystemExit("kavram haritası olan bir konu çalıştırması yok (runs/topic_*)")
    return dirs[-1].name


async def new_topic(topic_id: str) -> str:
    """Kaynak alma çıktısını kopyalayıp Agent 1'i yeniden çalıştırır."""
    base = topic_id.split("_r")[0]
    n = 2
    while (settings.runs_dir / f"{base}_r{n}").exists():
        n += 1
    new_id = f"{base}_r{n}"
    src, dst = settings.runs_dir / topic_id, settings.runs_dir / new_id
    dst.mkdir(parents=True)
    for name in ("00_input.json", "01_sources.json"):
        shutil.copy(src / name, dst / name)
    inp = TopicInput.model_validate_json((src / "00_input.json").read_text(encoding="utf-8"))
    await prepare_topic(Context(job=SimpleNamespace(id=new_id), run_dir=dst), inp)
    return new_id


def answers_for(key: str, pre: Assessment, cmap: ConceptMap) -> list[Answer]:
    last = cmap.main_order()[-1]
    weak = [last, *(c.id for c in cmap.children(last))]  # B'nin bilmediği ana kavram
    answers = []
    for q in pre.questions:
        correct = next(i for i, o in enumerate(q.options) if o.correct)
        wrong = next(i for i, o in enumerate(q.options) if not o.correct)
        right = key == "b" and not set(q.concept_ids) & set(weak)
        answers.append(
            Answer(question_id=q.id, option_index=correct if right else wrong, response_ms=5000)
        )
    return answers


async def run(topic_id: str) -> dict[str, Path]:
    topic = topic_store(topic_id)
    cmap = topic.load("02_concept_map", ConceptMap)
    pre = topic.load("03_pre_test", Assessment)
    (settings.runs_dir / "learners").mkdir(parents=True, exist_ok=True)
    dirs = {}
    for key, profile in PROFILES.items():
        (settings.runs_dir / "learners" / f"{profile.learner_id}.json").write_text(
            profile.model_dump_json(indent=2), encoding="utf-8"
        )
        result = score(pre, profile.learner_id, answers_for(key, pre, cmap))
        topic.save(f"04_pre_result_{profile.learner_id}", result)
        dirs[key] = RunStore(settings.runs_dir / f"lesson_kt2_{topic_id}_{key}").dir
    await asyncio.gather(
        *(
            prepare_lesson(
                Context(job=SimpleNamespace(id=d.name), run_dir=d),
                LessonInput(topic_id=topic_id, learner_id=PROFILES[key].learner_id),
            )
            for key, d in dirs.items()
        )
    )
    return dirs


def spoken_seconds(segment) -> float:
    ms = sum(st.audio.duration_ms for sc in segment.scenes for st in sc.steps if st.audio)
    return round(ms / 1000, 1)


def report(topic_id: str, dirs: dict[str, Path]) -> str:
    cmap = topic_store(topic_id).load("02_concept_map", ConceptMap)
    plans = {k: RunStore(d).load("05_plan", LessonPlan) for k, d in dirs.items()}
    lessons = {k: RunStore(d).load("built_lesson", BuiltLesson) for k, d in dirs.items()}
    lines = [f"# KT2: iki profil, bir konu ({cmap.topic}, {topic_id})", ""]
    for key, p in PROFILES.items():
        lines.append(
            f"- **{key.upper()}** {p.nickname}: {p.age_range}, {p.education}, "
            f"{p.favorite_interests} · hız {p.pace} · stil {p.learning_style} · "
            f"ders `{dirs[key].name}`"
        )
    lines += [
        "",
        "## Kavram bazında",
        "",
        "| Kavram | A derinlik | A hedef / ses (sn) | A yanlış soru | "
        "B derinlik | B hedef / ses (sn) | B yanlış soru |",
        "|---|---|---|---|---|---|---|",
    ]
    rows = {}
    for key in PROFILES:
        segs = {s.concept_id: s for s in lessons[key].segments}
        for planned in plans[key].segments:
            seg = segs[planned.concept_id]
            rows.setdefault(planned.concept_id, {})[key] = (
                planned.depth,
                f"{planned.target_duration_sec} / {spoken_seconds(seg)}",
                str(len(planned.missed_questions)),
            )
    for c in cmap.main_concepts():
        if c.id not in rows:
            continue
        cells = [c.name]
        for key in PROFILES:
            cells += list(rows[c.id].get(key, ("—", "—", "—")))
        lines.append("| " + " | ".join(cells) + " |")
    lines += ["", "## İlgi alanı ve ilk cümleler", ""]
    for key in PROFILES:
        lines.append(f"### {key.upper()}")
        for seg in lessons[key].segments:
            first = seg.spoken_texts()[0] if seg.spoken_texts() else ""
            lines.append(
                f"- `{seg.segment_id}` tema: {seg.interest_theme_used or '—'} · "
                f"{seg.word_count()} kelime · “{first[:160]}”"
            )
        lines.append("")
    common = set(rows)
    common = {cid for cid in common if len(rows[cid]) == 2}
    longer = [
        cid
        for cid in common
        if rows[cid]["a"][1].split(" / ")[0] != rows[cid]["b"][1].split(" / ")[0]
    ]
    a_ids = [s.concept_id for s in plans["a"].segments]
    b_ids = [s.concept_id for s in plans["b"].segments]
    totals = {k: sum(spoken_seconds(s) for s in lessons[k].segments) for k in PROFILES}
    greetings = {
        k: sum("merhaba" in (s.spoken_texts() or [""])[0].lower() for s in lessons[k].segments[1:])
        for k in PROFILES
    }
    themes = {k: sum(bool(s.interest_theme_used) for s in lessons[k].segments) for k in PROFILES}
    lines += [
        "## Gözlemler",
        "",
        f"- Kavram sayısı: {len(cmap.main_concepts())} ana, "
        f"{len(cmap.concepts) - len(cmap.main_concepts())} alt",
        f"- İlk segment dışında selamlamayla başlayan segment: A {greetings['a']}, "
        f"B {greetings['b']}",
        f"- İlgi alanı kullanılan segment: A {themes['a']}/{len(lessons['a'].segments)}, "
        f"B {themes['b']}/{len(lessons['b'].segments)}",
        "",
        "## KT2 ölçütleri",
        "",
        f"- İki farklı ders: {'evet' if a_ids != b_ids or totals['a'] != totals['b'] else 'HAYIR'}"
        f" (A {len(a_ids)} segment, {totals['a']:.0f} sn ses · "
        f"B {len(b_ids)} segment, {totals['b']:.0f} sn ses)",
        f"- Ortak kavramlarda farklı segment uzunluğu: "
        f"{'evet' if longer else 'HAYIR'} ({len(longer)}/{len(common)} kavram)",
    ]
    return "\n".join(lines) + "\n"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--topic", help="runs/ altındaki konu klasörü (topic_xxx)")
    parser.add_argument("--new-topic", action="store_true", help="Agent 1'i yeniden çalıştır")
    args = parser.parse_args()
    topic_id = args.topic or latest_topic()
    if args.new_topic:
        topic_id = asyncio.run(new_topic(topic_id))
    print(f"konu: {topic_id} · LLM: {settings.llm_strong} · TTS: {settings.tts_provider}")
    dirs = asyncio.run(run(topic_id))
    text = report(topic_id, dirs)
    path = settings.runs_dir / f"kt2_{topic_id}.md"
    path.write_text(text, encoding="utf-8")
    print(text)
    print(f"rapor: {path}")


if __name__ == "__main__":
    main()
