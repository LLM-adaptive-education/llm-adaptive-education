"""Agent 2, ders mimarı (LLM, ders başına tek çağrı): kısıtlar + konu bilgisi + profil →
ders senaryosu `LessonStoryboard`.

İçerik yazmaz; her segmentin slaytlarını, örnek fikirlerini ve ilgi alanı temalarını bütün
dersi görerek tasarlar (Mimari kararlar 4). Kısıt ihlalleri çıktıyı reddetmez, `warn()` ile
kaydedilir. Segmentler plana sırayla eşlenir; eksik segment için planın hedefinden tek slaytlık
basit bir senaryo kurulur."""

from tutor.prompts import load_prompt
from tutor.providers.llm import LLMClient
from tutor.schemas import (
    LearnerProfile,
    LessonPlan,
    LessonStoryboard,
    PlannedSegment,
    SlidePlan,
    StoryboardSegment,
    TopicKnowledge,
)

from ..llm_step import generate_validated, warn
from ..planner import format_missed, format_subconcepts
from ..topic.markdown import render_markdown
from .models import StoryboardOut, StoryboardSegmentOut
from .rules import check_storyboard

MIN_SLIDE_SECONDS = 3
MAX_SLIDE_SECONDS = 300
"""`SlidePlan.est_seconds` sınırları; LLM'in verdiği süre bu aralığa çekilir."""


def format_constraints(plan: LessonPlan) -> str:
    lines = []
    for s in plan.segments:
        lines.append(
            f"- {s.segment_id} | {s.concept_name} | derinlik: {s.depth} | "
            f"hedef süre: {s.target_duration_sec} sn"
        )
        lines.append(f"  Hedef: {s.goal}")
        lines += format_subconcepts(s, indent="  ")
        lines += format_missed(s.missed_questions, indent="  ")
    if plan.links:
        lines += ["", "Kavramlar arasındaki yan bağlantılar:"]
        lines += [f"- {k.source} → {k.target} ({k.kind}): {k.description}" for k in plan.links]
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
            "constraints": format_constraints(plan),
        },
        output_type=StoryboardOut,
        build=lambda out: to_storyboard(out, plan),
        client=client,
    )


def to_storyboard(out: StoryboardOut, plan: LessonPlan) -> LessonStoryboard:
    """LLM çıktısını `LessonStoryboard`'a çevirir; kısıt ihlallerini uyarı olarak bildirir."""
    wanted = [s.segment_id for s in plan.segments]
    got = [s.segment_id for s in out.segments]
    if got != wanted:
        warn(f"P15: segmentler kısıtlardakiyle uymuyor: {wanted}; gelen: {got}; sırayla eşlendi")
    segments = []
    for n, planned in enumerate(plan.segments):
        if n < len(out.segments):
            segments.append(_segment(out.segments[n], planned))
        else:
            segments.append(_fallback(planned))
    board = LessonStoryboard(lesson_id=plan.lesson_id, language=plan.language, segments=segments)
    for message in check_storyboard(board, plan):
        warn(message)
    return board


def _segment(s: StoryboardSegmentOut, planned: PlannedSegment) -> StoryboardSegment:
    slides = [
        SlidePlan(
            kind=sl.kind,
            purpose=sl.purpose.strip() or planned.goal,
            key_points=sl.key_points,
            example=sl.example or None,
            visual_idea=sl.visual_idea or None,
            est_seconds=min(MAX_SLIDE_SECONDS, max(MIN_SLIDE_SECONDS, sl.est_seconds)),
        )
        for sl in s.slides
    ]
    return StoryboardSegment(
        segment_id=planned.segment_id,
        concept_id=planned.concept_id,
        interest_theme=(s.interest_theme or "").strip() or None,
        intro=s.intro.strip() or planned.goal,
        transition=(s.transition or "").strip() or None,
        slides=slides or _fallback(planned).slides,
    )


def _fallback(planned: PlannedSegment) -> StoryboardSegment:
    warn(f"P15: {planned.segment_id} için senaryo yok; planın hedefinden basit senaryo kuruldu")
    seconds = min(MAX_SLIDE_SECONDS, planned.target_duration_sec)
    return StoryboardSegment(
        segment_id=planned.segment_id,
        concept_id=planned.concept_id,
        intro=planned.goal,
        slides=[SlidePlan(kind="concept", purpose=planned.goal, est_seconds=seconds)],
    )


__all__ = ["build_storyboard", "format_constraints", "format_profile", "to_storyboard"]
