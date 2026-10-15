"""Agent 2, ders mimarı (LLM, ders başına tek çağrı): kısıtlar + konu bilgisi + profil →
ders senaryosu `LessonStoryboard`.

İçerik yazmaz; her segmentin slaytlarını, örnek fikirlerini ve ilgi alanı temalarını bütün
dersi görerek tasarlar (Mimari kararlar 4). Senaryo kısıtlara uymazsa hata listesiyle tekrar
denenir."""

from tutor.prompts import load_prompt
from tutor.providers.llm import LLMClient
from tutor.schemas import (
    LearnerProfile,
    LessonPlan,
    LessonStoryboard,
    SlidePlan,
    StoryboardSegment,
    TopicKnowledge,
)

from ..llm_step import generate_validated
from ..topic.markdown import render_markdown
from .models import StoryboardOut
from .rules import check_storyboard


def format_constraints(plan: LessonPlan, knowledge: TopicKnowledge) -> str:
    lines = []
    for s in plan.segments:
        section = knowledge.section(s.concept_id)
        lines.append(
            f"- {s.segment_id} | {section.name} | derinlik: {s.depth} | "
            f"hedef süre: {s.target_duration_sec} sn"
        )
        lines.append(f"  Hedef: {s.goal}")
        if s.target_misconceptions:
            notes = {m.label: m.description for m in section.misconceptions}
            described = [f"{m} ({notes[m]})" if m in notes else m for m in s.target_misconceptions]
            lines.append("  Hedeflenecek yanılgılar: " + "; ".join(described))
    return "\n".join(lines)


def format_profile(profile: LearnerProfile) -> str:
    lines = [
        f"Rumuz: {profile.nickname}",
        f"Yaş aralığı: {profile.age_range}",
        f"Eğitim: {profile.education}",
        f"Alan: {profile.field or 'belirtilmedi'}",
        f"İlgi alanları: {', '.join(profile.hobbies) or 'belirtilmedi'}",
        f"En sevdikleri: {profile.favorite_interests or 'belirtilmedi'}",
        f"Öğrenme tercihi: {profile.learning_preference}",
        f"Ton: {profile.tone}",
        f"Hız: {profile.pace}",
    ]
    return "\n".join(lines)


async def build_storyboard(
    *,
    plan: LessonPlan,
    knowledge: TopicKnowledge,
    profile: LearnerProfile,
    client: LLMClient | None = None,
) -> LessonStoryboard:
    return await generate_validated(
        role="strong",
        prompt=load_prompt("storyboard", plan.language),
        variables={
            "knowledge": render_markdown(knowledge),
            "profile": format_profile(profile),
            "constraints": format_constraints(plan, knowledge),
        },
        output_type=StoryboardOut,
        build=lambda out: to_storyboard(out, plan),
        client=client,
    )


def to_storyboard(out: StoryboardOut, plan: LessonPlan) -> LessonStoryboard:
    """LLM çıktısını `LessonStoryboard`'a çevirir; kısıtlara uyduğunu denetler."""
    concept_of = {s.segment_id: s.concept_id for s in plan.segments}
    board = LessonStoryboard(
        lesson_id=plan.lesson_id,
        language=plan.language,
        segments=[
            StoryboardSegment(
                segment_id=s.segment_id,
                concept_id=concept_of.get(s.segment_id, "bilinmiyor"),
                interest_theme=(s.interest_theme or "").strip() or None,
                intro=s.intro,
                transition=(s.transition or "").strip() or None,
                slides=[
                    SlidePlan(
                        kind=sl.kind,
                        purpose=sl.purpose,
                        key_points=sl.key_points,
                        example=sl.example or None,
                        visual_idea=sl.visual_idea or None,
                        est_seconds=sl.est_seconds,
                    )
                    for sl in s.slides
                ],
            )
            for s in out.segments
        ],
    )
    errors = check_storyboard(board, plan)
    if errors:
        raise ValueError("\n".join(errors))
    return board


__all__ = ["build_storyboard", "format_constraints", "format_profile", "to_storyboard"]
