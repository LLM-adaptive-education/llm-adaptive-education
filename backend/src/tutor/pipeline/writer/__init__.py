"""Segment yazıcı (LLM, hızlı model): tek bir segmentin sahnelerini yazar.

Yazıcı diğer segmentlerin metnini görmez; yalnızca ortak ders özetini (`LessonPlan`) görür.
Böylece segmentler paralel yazılabilir ve terim, örnek ve ton tutarlı kalır
(Mimari kararlar 4-5)."""

from pydantic import TypeAdapter

from tutor.config import settings
from tutor.prompts import load_prompt
from tutor.providers.llm import LLMClient
from tutor.schemas import (
    ConceptMap,
    LessonPlan,
    PlannedSegment,
    Say,
    Scene,
    Segment,
    SourceIndex,
    SourceRef,
    Step,
)
from tutor.schemas.lesson import SceneObject

from ..concepts import slug
from ..ingest import LexicalRetriever
from ..llm_step import generate_validated
from .models import ObjOut, SegmentOut
from .rules import check_segment

CHUNKS_PER_SEGMENT = 4
_OBJECT = TypeAdapter(SceneObject)


def format_brief(plan: LessonPlan, cmap: ConceptMap, current: PlannedSegment) -> str:
    names = {c.id: c.name for c in cmap.concepts}
    lines = [
        f"Konu: {plan.topic}",
        f"Öğrenci: {plan.nickname} · Ton: {plan.tone} · Hız: {plan.pace}",
        "",
        "Segmentler (sırayla):",
    ]
    for s in plan.segments:
        mark = "  ← YAZACAĞIN SEGMENT" if s.segment_id == current.segment_id else ""
        lines.append(
            f"{s.order + 1}. [{s.depth}] {names.get(s.concept_id, s.concept_id)}: {s.goal}{mark}"
        )
    if plan.glossary:
        lines += ["", "Terim sözlüğü (bu terimleri bu anlamlarla kullan):"]
        lines += [f"- {g.term}: {g.definition}" for g in plan.glossary]
    return "\n".join(lines)


def format_segment(planned: PlannedSegment, cmap: ConceptMap) -> str:
    concept = next(c for c in cmap.concepts if c.id == planned.concept_id)
    words = round(planned.target_duration_sec * settings.words_per_second)
    lines = [
        f"Kavram: {concept.name}",
        f"Tanım: {concept.definition}",
        f"Derinlik: {planned.depth}",
        f"Hedef: {planned.goal}",
        f"Hedef kelime sayısı: yaklaşık {words}",
        f"Tema: {planned.interest_theme or 'yok'}",
    ]
    if planned.target_misconceptions:
        lines.append("Hedeflenecek yanılgılar: " + ", ".join(planned.target_misconceptions))
    return "\n".join(lines)


def relevant_chunks(planned: PlannedSegment, cmap: ConceptMap, index: SourceIndex) -> list:
    concept = next(c for c in cmap.concepts if c.id == planned.concept_id)
    by_id = {c.id: c for c in index.chunks}
    chosen = [by_id[r.chunk_id] for r in concept.source_refs if r.chunk_id in by_id]
    for hit in LexicalRetriever(index.chunks).search(f"{concept.name} {concept.definition}", k=8):
        if len(chosen) >= CHUNKS_PER_SEGMENT:
            break
        if hit not in chosen:
            chosen.append(hit)
    return chosen[:CHUNKS_PER_SEGMENT]


async def write_segment(
    *,
    plan: LessonPlan,
    planned: PlannedSegment,
    cmap: ConceptMap,
    index: SourceIndex,
    client: LLMClient | None = None,
) -> Segment:
    chunks = relevant_chunks(planned, cmap, index)
    chunk_text = "\n\n".join(
        f"[{c.id}]{f' (sayfa {c.page})' if c.page else ''}\n{c.text}" for c in chunks
    )
    rule = (
        "Sadece verilen kaynaklar kullanılacak; dış bilgi kullanma."
        if index.strict_sources
        else "Kaynaklar esas; eksikleri dış bilgiyle tamamlayabilirsin (uses_external: true)."
    )
    return await generate_validated(
        role="fast",
        prompt=load_prompt("segment_writer", plan.language),
        variables={
            "brief": format_brief(plan, cmap, planned),
            "segment": format_segment(planned, cmap),
            "source_rule": rule,
            "chunks": chunk_text or "(ilgili parça bulunamadı)",
        },
        output_type=SegmentOut,
        build=lambda out: to_segment(out, planned, index),
        client=client,
    )


def to_segment(out: SegmentOut, planned: PlannedSegment, index: SourceIndex) -> Segment:
    """LLM çıktısını `Segment`'e çevirir; şema ve pedagoji kurallarını denetler."""
    known_chunks = {c.id for c in index.chunks}
    unknown = [c for c in out.chunk_ids if c not in known_chunks]
    if unknown:
        raise ValueError(f"bilinmeyen parça kimlikleri: {unknown}")
    if index.strict_sources and out.uses_external:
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
        interest_theme_used=out.interest_theme_used if planned.interest_theme else None,
        source_refs=refs,
        scenes=scenes,
    )
    errors = check_segment(segment, planned, settings.words_per_second)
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


__all__ = ["format_brief", "format_segment", "relevant_chunks", "to_segment", "write_segment"]
