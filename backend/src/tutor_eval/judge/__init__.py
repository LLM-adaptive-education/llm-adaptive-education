"""Hakem ve çözücü: prompt'lar, çıktı şemaları ve girdileri metne çeviren yardımcılar.
Ölçütler: docs/hakem_rubrigi.md (3 Aralık sürümü).

Hakem ve çözücü Claude aboneliğinde subagent'larla çalışır (docs/degerlendirme_plani.md, "Hakem
çalıştırma yöntemi"); cevaplar kodla `models` şemalarına ve `checks.problems` kurallarına göre
doğrulanır. Hakem modeli puanladığı çıktıyı üreten modelle aynı aileden olamaz."""

from pathlib import Path

from tutor.prompts import Prompt
from tutor.schemas import LearnerProfile, LessonPlan, LessonStoryboard, PlannedSegment, Segment

from .models import (
    FaithfulnessOut,
    FaithfulnessVerifyOut,
    LessonChecklistOut,
    PairwiseOut,
    SegmentChecklistOut,
    SolverOut,
    StoryboardChecklistOut,
    ToneOut,
)

PROMPTS_DIR = Path(__file__).resolve().parent.parent / "prompts"
TASKS = {
    "judge_faithfulness": FaithfulnessOut,
    "judge_faithfulness_verify": FaithfulnessVerifyOut,
    "judge_segment_checklist": SegmentChecklistOut,
    "judge_lesson_checklist": LessonChecklistOut,
    "judge_storyboard_checklist": StoryboardChecklistOut,
    "judge_pairwise_segment": PairwiseOut,
    "judge_pairwise_storyboard": PairwiseOut,
    "judge_tone": ToneOut,
    "solver": SolverOut,
}


def load_eval_prompt(name: str, language: str = "tr") -> Prompt:
    """Değerlendirme prompt'u (`tutor_eval/prompts/<dil>/`); uygulamanınkilerle aynı biçim."""
    base = PROMPTS_DIR / language
    system = (base / f"{name}.system.md").read_text(encoding="utf-8").strip()
    user = (base / f"{name}.user.md").read_text(encoding="utf-8").strip()
    return Prompt(name, language, system, user)


def segment_text(segment: Segment) -> str:
    """Segment sahne sahne: "Ses:" seslendirme, "Ekran:" ekran yazıları ve formüller."""
    lines = []
    for n, scene in enumerate(segment.scenes, 1):
        lines.append(f"### Sahne {n} ({scene.kind})")
        for obj in scene.initial:
            if obj.type in ("text", "latex"):
                lines.append(f"Ekran: {obj.text}")
        for step in scene.steps:
            if step.object is not None and step.object.type in ("text", "latex"):
                lines.append(f"Ekran: {step.object.text}")
            if step.say is not None:
                lines.append(f"Ses: {step.say.spoken}")
    return "\n".join(lines)


def spoken_text(segment: Segment) -> str:
    return "\n".join(segment.spoken_texts())


def profile_text(profile: LearnerProfile, *, hide_name: bool = True) -> str:
    """Hakeme giden profil özeti; ad ve rumuz varsayılan olarak gizlenir (hakem_rubrigi.md)."""
    parts = [
        f"Yaş aralığı: {profile.age_range}",
        f"Eğitim: {profile.education}" + (f" ({profile.field})" if profile.field else ""),
        f"İlgi alanları: {', '.join(profile.hobbies)}; {profile.favorite_interests}",
        f"Öğrenme tercihi: {profile.learning_preference}",
        f"Hız: {profile.pace}",
        f"Öğrenme biçimi: {profile.learning_style}",
        f"Ton: {profile.tone}",
    ]
    if not hide_name:
        parts.insert(0, f"Rumuz: {profile.nickname}")
    return "\n".join(f"- {p}" for p in parts)


def plan_text(plan: LessonPlan, planned: PlannedSegment) -> str:
    subs = "\n".join(f"  - {s.name} ({s.depth}): {s.definition}" for s in planned.subconcepts)
    return (
        f"- Ana kavram: {planned.concept_name} · derinlik: {planned.depth} · "
        f"hedef süre: {planned.target_duration_sec} sn · segment {planned.order + 1}/"
        f"{len(plan.segments)}\n- Amaç: {planned.goal}\n- Alt kavramlar:\n{subs or '  (yok)'}"
    )


def missed_text(planned: PlannedSegment | list[PlannedSegment]) -> str:
    """Öğrencinin ön testte yanlış yaptığı sorular; bir segmentin ya da bütün dersin."""
    segs = planned if isinstance(planned, list) else [planned]
    missed = [m for s in segs for m in s.missed_questions]
    if not missed:
        return "(yok)"
    return "\n".join(
        f"- {m.stem} | seçtiği: {m.chosen or 'boş'} | doğru: {m.correct}" for m in missed
    )


def previous_text(plan: LessonPlan, planned: PlannedSegment) -> str:
    """Bu segmentten önceki segmentlerin ana ve alt kavramları (K12)."""
    prev = [s for s in plan.segments if s.order < planned.order]
    if not prev:
        return "(yok — bu ilk segment)"
    return "\n".join(
        f"- {s.concept_name}: " + (", ".join(c.name for c in s.subconcepts) or "(alt kavram yok)")
        for s in sorted(prev, key=lambda s: s.order)
    )


def plan_overview_text(plan: LessonPlan) -> str:
    """Dersin bütün planı (senaryo görevleri için)."""
    return "\n\n".join(f"### Segment {s.order + 1}\n{plan_text(plan, s)}" for s in plan.segments)


def lesson_text(segments: list[Segment]) -> str:
    """Dersin bütün segmentleri sırayla (ders kontrol listesi)."""
    return "\n\n".join(
        f"## Segment {n}\n{segment_text(s)}"
        for n, s in enumerate(sorted(segments, key=lambda s: s.order), 1)
    )


def storyboard_text(board: LessonStoryboard) -> str:
    """Senaryo okunur metin olarak: segment başına açılış, slaytlar ve geçiş."""
    out = []
    for n, seg in enumerate(board.segments, 1):
        lines = [f"### Segment {n}", f"İlgi alanı teması: {seg.interest_theme or '(yok)'}"]
        lines.append(f"Açılış: {seg.intro}")
        for k, sl in enumerate(seg.slides, 1):
            lines.append(f"- Slayt {k} ({sl.kind}, ~{sl.est_seconds} sn): {sl.purpose}")
            lines += [f"    - {p}" for p in sl.key_points]
            if sl.example:
                lines.append(f"    - Örnek: {sl.example}")
            if sl.visual_idea:
                lines.append(f"    - Görsel: {sl.visual_idea}")
        if seg.transition:
            lines.append(f"Geçiş: {seg.transition}")
        out.append("\n".join(lines))
    return "\n\n".join(out)


__all__ = [
    "TASKS",
    "lesson_text",
    "load_eval_prompt",
    "missed_text",
    "plan_overview_text",
    "plan_text",
    "previous_text",
    "profile_text",
    "segment_text",
    "spoken_text",
    "storyboard_text",
]
