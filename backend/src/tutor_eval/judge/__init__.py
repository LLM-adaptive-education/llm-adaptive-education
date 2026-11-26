"""Hakem ve çözücü: prompt'lar, çıktı şemaları ve girdileri metne çeviren yardımcılar.
Ölçütler: docs/hakem_rubrigi.md. Taslak: henüz çalıştırıcı yok (bütçe kararını bekliyor).

Çağrılar `tutor.providers` üzerinden, JSON şemasıyla yapılır (CLAUDE.md kural 5). Hakem modeli
puanladığı çıktıyı üreten modelle aynı aileden olamaz (docs/degerlendirme_plani.md)."""

from pathlib import Path

from tutor.prompts import Prompt
from tutor.schemas import LearnerProfile, LessonPlan, PlannedSegment, Segment

from .models import FaithfulnessOut, ProfileMatchOut, RubricOut, SolverOut, ToneOut

PROMPTS_DIR = Path(__file__).resolve().parent.parent / "prompts"
TASKS = {
    "judge_faithfulness": FaithfulnessOut,
    "judge_rubric": RubricOut,
    "judge_tone": ToneOut,
    "judge_profile_match": ProfileMatchOut,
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


def profile_text(profile: LearnerProfile, *, hide_name: bool = False) -> str:
    """Hakeme giden profil özeti. Eşleştirmede ad gizlenir (hitaptan eşleştirilmesin)."""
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


def missed_text(planned: PlannedSegment) -> str:
    if not planned.missed_questions:
        return "(yok — R5 için null döndür)"
    return "\n".join(
        f"- {m.stem} | seçtiği: {m.chosen or 'boş'} | doğru: {m.correct}"
        for m in planned.missed_questions
    )


__all__ = [
    "TASKS",
    "load_eval_prompt",
    "missed_text",
    "plan_text",
    "profile_text",
    "segment_text",
    "spoken_text",
]
