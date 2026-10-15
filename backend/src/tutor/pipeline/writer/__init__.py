"""Agent 3, slayt yazıcı (LLM, hızlı model): tek bir segmentin sahnelerini yazar.

Ham kaynağı görmez; senaryodaki kendi slayt tariflerini ve `konu_bilgisi.md`'nin genel bakış ile
kavram bölümünü görür. Diğer segmentlerin metnini de görmez; tutarlılığı senaryo ve terim sözlüğü
sağlar. Böylece segmentler paralel yazılabilir (Mimari kararlar 3-5)."""

from pydantic import TypeAdapter

from tutor.config import settings
from tutor.prompts import load_prompt
from tutor.providers.llm import LLMClient
from tutor.schemas import (
    LessonPlan,
    LessonStoryboard,
    PlannedSegment,
    Say,
    Scene,
    Segment,
    SourceRef,
    Step,
    StoryboardSegment,
    TopicKnowledge,
)
from tutor.schemas.lesson import SceneObject

from ..llm_step import generate_validated
from ..topic import concept_markdown, slug
from .models import ObjOut, SegmentOut
from .rules import check_segment

_OBJECT = TypeAdapter(SceneObject)


def format_brief(
    plan: LessonPlan, board: LessonStoryboard, knowledge: TopicKnowledge, current: PlannedSegment
) -> str:
    names = {s.concept_id: s.name for s in knowledge.sections}
    lines = [
        f"Konu: {plan.topic}",
        f"Öğrenci: {plan.nickname} · Ton: {plan.tone} · Hız: {plan.pace}",
        "",
        "Dersin akışı (sırayla):",
    ]
    for planned, seg in zip(plan.segments, board.segments, strict=True):
        mark = "  ← YAZACAĞIN SEGMENT" if planned.segment_id == current.segment_id else ""
        name = names.get(planned.concept_id, planned.concept_id)
        lines.append(f"{planned.order + 1}. [{planned.depth}] {name}: {seg.intro}{mark}")
    glossary = [(g.term, g.definition) for g in plan.glossary]
    glossary += [(t.term, t.definition) for t in knowledge.terms]
    if glossary:
        lines += ["", "Terim sözlüğü (bu terimleri bu anlamlarla kullan):"]
        lines += [f"- {term}: {definition}" for term, definition in glossary]
    return "\n".join(lines)


def format_segment(
    planned: PlannedSegment, board_seg: StoryboardSegment, knowledge: TopicKnowledge
) -> str:
    section = knowledge.section(planned.concept_id)
    words = round(planned.target_duration_sec * settings.words_per_second)
    lines = [
        f"Kavram: {section.name}",
        f"Derinlik: {planned.depth}",
        f"Hedef: {planned.goal}",
        f"Hedef kelime sayısı: yaklaşık {words}",
        f"Tema: {board_seg.interest_theme or 'yok'}",
        f"Açılış: {board_seg.intro}",
        f"Geçiş: {board_seg.transition or 'yok'}",
    ]
    if planned.target_misconceptions:
        notes = {m.label: m.description for m in section.misconceptions}
        described = [
            f"{m} ({notes[m]})" if m in notes else m for m in planned.target_misconceptions
        ]
        lines.append("Hedeflenecek yanılgılar: " + "; ".join(described))
    lines += ["", "Slaytlar (her slayt bir sahne; aynı sırada ve aynı türde yaz):"]
    for n, sl in enumerate(board_seg.slides, start=1):
        slide_words = round(sl.est_seconds * settings.words_per_second)
        lines.append(f"- Slayt {n} · tür: {sl.kind} · yaklaşık {slide_words} kelime")
        lines.append(f"  Amaç: {sl.purpose}")
        if sl.key_points:
            lines.append("  Ana noktalar: " + "; ".join(sl.key_points))
        if sl.example:
            lines.append(f"  Örnek: {sl.example}")
        if sl.visual_idea:
            lines.append(f"  Görsel fikri: {sl.visual_idea}")
    return "\n".join(lines)


async def write_segment(
    *,
    plan: LessonPlan,
    board: LessonStoryboard,
    planned: PlannedSegment,
    knowledge: TopicKnowledge,
    client: LLMClient | None = None,
) -> Segment:
    board_seg = board.segment(planned.segment_id)
    rule = (
        "Sadece verilen kaynaklar kullanılacak; dış bilgi kullanma."
        if knowledge.strict_sources
        else "Konu bilgisi esas; eksikleri dış bilgiyle tamamlayabilirsin (uses_external: true)."
    )
    return await generate_validated(
        role="fast",
        prompt=load_prompt("segment_writer", plan.language),
        variables={
            "brief": format_brief(plan, board, knowledge, planned),
            "segment": format_segment(planned, board_seg, knowledge),
            "source_rule": rule,
            "knowledge": concept_markdown(knowledge, planned.concept_id),
        },
        output_type=SegmentOut,
        build=lambda out: to_segment(out, planned, board_seg, knowledge),
        client=client,
    )


def to_segment(
    out: SegmentOut,
    planned: PlannedSegment,
    board_seg: StoryboardSegment,
    knowledge: TopicKnowledge,
) -> Segment:
    """LLM çıktısını `Segment`'e çevirir; şema ve pedagoji kurallarını denetler."""
    known_chunks = knowledge.chunk_ids()
    unknown = [c for c in out.chunk_ids if c not in known_chunks]
    if unknown:
        raise ValueError(f"konu bilgisinde olmayan kaynak etiketleri: {unknown}")
    if knowledge.strict_sources and out.uses_external:
        raise ValueError("P31: sadece verilen kaynaklar kullanılmalı (uses_external false olmalı)")
    refs = [SourceRef(chunk_id=c) for c in out.chunk_ids]
    if out.uses_external:
        refs.append(SourceRef(external=True))

    scenes = []
    for n, sc in enumerate(out.scenes):
        scenes.append(
            Scene(
                id=f"{planned.segment_id}_sc{n}",
                kind=sc.kind,
                initial=[_object(o) for o in sc.initial],
                steps=[
                    Step(
                        action=st.action,
                        object=_object(st.object) if st.object else None,
                        target=slug(st.target) if st.target else None,
                        emphasis=st.emphasis if st.action == "highlight" else None,
                        say=Say(spoken=st.spoken.strip())
                        if st.spoken and st.spoken.strip()
                        else None,
                    )
                    for st in sc.steps
                ],
            )
        )
    segment = Segment(
        segment_id=planned.segment_id,
        concept_id=planned.concept_id,
        order=planned.order,
        depth=planned.depth,
        target_duration_sec=planned.target_duration_sec,
        interest_theme_used=out.interest_theme_used if board_seg.interest_theme else None,
        source_refs=refs,
        scenes=scenes,
    )
    errors = check_segment(segment, planned, settings.words_per_second, board_seg)
    if errors:
        raise ValueError("\n".join(errors))
    return segment


def _object(o: ObjOut) -> SceneObject:
    data: dict = {"id": slug(o.id) or "nesne", "type": o.type, "region": o.region}
    if o.type == "image":
        data |= {"image_prompt": o.image_prompt or "", "alt": o.alt or ""}
    else:
        data["text"] = o.text or ""
        if o.type == "text" and o.bullet:
            data["bullet"] = True
    return _OBJECT.validate_python(data)


__all__ = ["format_brief", "format_segment", "to_segment", "write_segment"]
