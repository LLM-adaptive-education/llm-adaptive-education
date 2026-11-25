"""Agent 3, slayt yazıcı (LLM, hızlı model): tek bir segmentin sahnelerini yazar.

Ham kaynağı görmez; senaryodaki kendi slayt tariflerini ve `konu_bilgisi.md`'nin tamamını görür,
yalnızca kendi kavramını anlatır (P20). Diğer segmentlerin metnini görmez; tutarlılığı senaryo ve
terim sözlüğü sağlar. Böylece segmentler paralel yazılabilir (Mimari kararlar 3-5). Segmentin
kaynak bilgisini kod, kavram haritasındaki kavramdan kopyalar (P30)."""

from pydantic import TypeAdapter

from tutor.config import settings
from tutor.prompts import load_prompt
from tutor.providers.llm import LLMClient
from tutor.schemas import (
    ConceptMap,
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

from ..llm_step import generate_validated, warn
from ..planner import format_missed, format_subconcepts
from ..topic import render_markdown, slug
from .models import ObjOut, SceneOut, SegmentOut
from .rules import check_segment

_OBJECT = TypeAdapter(SceneObject)

TEXT_MAX = 200
ALT_MAX = 120
IMAGE_PROMPT_MAX = 400
"""Metin, görsel açıklaması ve görsel prompt'u sınırları; aşan metin kısaltılır."""

TEXT_REGIONS = {"title", "body", "work", "aside"}
LATEX_REGIONS = {"body", "work", "aside"}


def format_brief(plan: LessonPlan, board: LessonStoryboard, current: PlannedSegment) -> str:
    lines = [
        f"Konu: {plan.topic}",
        f"Öğrenci: {plan.nickname} · Ton: {plan.tone} · Hız: {plan.pace}",
        "",
        "Dersin akışı (sırayla):",
    ]
    for planned, seg in zip(plan.segments, board.segments, strict=True):
        mark = "  ← YAZACAĞIN SEGMENT" if planned.segment_id == current.segment_id else ""
        lines.append(
            f"{planned.order + 1}. [{planned.depth}] {planned.concept_name}: {seg.intro}{mark}"
        )
    total = len(plan.segments)
    place = (
        "dersin ilk segmenti; öğrenciyi selamlayarak aç"
        if current.order == 0
        else "ders sürüyor; selamlama yapma, önceki segmentin devamı olarak başla"
    )
    lines += ["", f"Dersteki yeri: {current.order + 1}/{total} ({place})"]
    glossary = [(g.term, g.definition) for g in plan.glossary]
    if glossary:
        lines += ["", "Terim sözlüğü (bu terimleri bu anlamlarla kullan):"]
        lines += [f"- {term}: {definition}" for term, definition in glossary]
    return "\n".join(lines)


def format_segment(planned: PlannedSegment, board_seg: StoryboardSegment) -> str:
    words = round(planned.target_duration_sec * settings.words_per_second)
    lines = [
        f"Ana kavram: {planned.concept_name}",
        f"Derinlik: {planned.depth}",
        f"Hedef: {planned.goal}",
        f"Hedef kelime sayısı: yaklaşık {words}",
        f"Tema: {board_seg.interest_theme or 'yok'}",
        f"Açılış: {board_seg.intro}",
        f"Geçiş: {board_seg.transition or 'yok'}",
    ]
    lines += format_subconcepts(planned)
    lines += format_missed(planned.missed_questions)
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
    cmap: ConceptMap,
    client: LLMClient | None = None,
) -> Segment:
    board_seg = board.segment(planned.segment_id)
    source_refs = segment_source_refs(cmap, planned)
    rule = (
        "Sadece konu bilgisindeki olguları kullan; dış bilgi kullanma."
        if knowledge.strict_sources
        else "Konu bilgisi esas; gerekirse eksikleri doğru dış bilgiyle tamamlayabilirsin."
    )
    return await generate_validated(
        role="fast",
        prompt=load_prompt("segment_writer", plan.language),
        variables={
            "brief": format_brief(plan, board, planned),
            "segment": format_segment(planned, board_seg),
            "source_rule": rule,
            "knowledge": render_markdown(knowledge),
        },
        output_type=SegmentOut,
        build=lambda out: to_segment(out, planned, board_seg, source_refs),
        client=client,
    )


def segment_source_refs(cmap: ConceptMap, planned: PlannedSegment) -> list[SourceRef]:
    """P30: segmentin kaynakları; ana kavramın ve anlatılan alt kavramların etiketleri."""
    ids = [planned.concept_id] + [s.concept_id for s in planned.subconcepts]
    refs = [r for cid in ids for r in cmap.concept(cid).source_refs]
    return list({r.model_dump_json(): r for r in refs}.values())


def to_segment(
    out: SegmentOut,
    planned: PlannedSegment,
    board_seg: StoryboardSegment,
    source_refs: list[SourceRef],
) -> Segment:
    """LLM çıktısını `Segment`'e çevirir. Kural ihlalleri `warn()` ile kaydedilir; oynatıcıyı
    bozacak yapısal hataları (tanımsız hedef, tekrar eden id, yanlış bölge) kod onarır.
    Kaynak bilgisi (P30) LLM'den gelmez; kavramın kaynakları kopyalanır."""
    scenes = [_scene(f"{planned.segment_id}_sc{n}", sc) for n, sc in enumerate(out.scenes)]
    segment = Segment(
        segment_id=planned.segment_id,
        concept_id=planned.concept_id,
        order=planned.order,
        depth=planned.depth,
        target_duration_sec=planned.target_duration_sec,
        interest_theme_used=out.interest_theme_used if board_seg.interest_theme else None,
        source_refs=list(source_refs),
        scenes=scenes,
    )
    for message in check_segment(segment, planned, settings.words_per_second, board_seg):
        warn(message)
    return segment


def _scene(scene_id: str, sc: SceneOut) -> Scene:
    defined: set[str] = set()
    initial = [_unique_id(_object(o), defined, scene_id) for o in sc.initial]
    steps: list[Step] = []
    for n, st in enumerate(sc.steps):
        say = Say(spoken=st.spoken.strip()) if st.spoken and st.spoken.strip() else None
        if st.action == "create" and st.object is not None:
            obj = _unique_id(_object(st.object), defined, scene_id)
            steps.append(Step(action="create", object=obj, say=say))
            continue
        if st.action in ("highlight", "fadeOut"):
            target = slug(st.target) if st.target else None
            if target in defined:
                emphasis = st.emphasis if st.action == "highlight" else None
                steps.append(Step(action=st.action, target=target, emphasis=emphasis, say=say))
                continue
            warn(f"sahne {scene_id} adım {n}: hedef '{st.target}' tanımsız; konuşmaya çevrildi")
        elif st.action == "create":
            warn(f"sahne {scene_id} adım {n}: create adımında nesne yok; konuşmaya çevrildi")
        if say is not None:
            steps.append(Step(action="wait", say=say))
    kind = sc.kind
    uses_work = any(o.region == "work" for o in initial + [s.object for s in steps if s.object])
    if kind == "worked_example" and not uses_work:
        warn(f"P22: sahne {scene_id}: worked_example work bölgesini kullanmıyor; concept yapıldı")
        kind = "concept"
    if kind in ("title", "summary") and uses_work:
        warn(f"sahne {scene_id}: {kind} work bölgesini kullanamaz; work nesneleri body'ye alındı")
        initial = [_to_body(o) for o in initial]
        steps = [
            s.model_copy(update={"object": _to_body(s.object)}) if s.object else s for s in steps
        ]
    return Scene(id=scene_id, kind=kind, initial=initial, steps=steps)


def _unique_id(obj: SceneObject, defined: set[str], scene_id: str) -> SceneObject:
    if obj.id in defined:
        new = next(f"{obj.id}_{k}" for k in range(2, 1000) if f"{obj.id}_{k}" not in defined)
        warn(f"sahne {scene_id}: tekrar eden id '{obj.id}' → '{new}'")
        obj = obj.model_copy(update={"id": new})
    defined.add(obj.id)
    return obj


def _to_body(o: SceneObject) -> SceneObject:
    return o.model_copy(update={"region": "body"}) if o.region == "work" else o


def _object(o: ObjOut) -> SceneObject:
    """Nesneyi şemaya uydurur: bölgeyi türe göre düzeltir, uzun metinleri kısaltır (P21, P42)."""
    data: dict = {"id": slug(o.id) or "nesne", "type": o.type}
    if o.type == "image":
        if o.region != "visual":
            warn(f"P42: görsel '{o.id}' visual bölgesine alındı")
        data |= {
            "region": "visual",
            "image_prompt": _clip(o.image_prompt or o.alt or "görsel", IMAGE_PROMPT_MAX, o.id),
            "alt": _clip(o.alt or o.image_prompt or "görsel", ALT_MAX, o.id),
        }
        return _OBJECT.validate_python(data)
    allowed = TEXT_REGIONS if o.type == "text" else LATEX_REGIONS
    region = o.region if o.region in allowed else "body"
    if region != o.region:
        warn(f"P42: {o.type} '{o.id}' {o.region} bölgesinde olamaz; body'ye alındı")
    text = (o.text or "").strip() or "…"
    if o.type == "text":
        text = _clip(text, TEXT_MAX, o.id, rule="P21")
        if o.bullet:
            data["bullet"] = True
    data |= {"region": region, "text": text}
    return _OBJECT.validate_python(data)


def _clip(text: str, limit: int, object_id: str, rule: str = "uzunluk") -> str:
    if len(text) <= limit:
        return text
    warn(f"{rule}: '{object_id}' {len(text)} karakter; {limit} karaktere kısaltıldı")
    return text[: limit - 1].rstrip() + "…"


__all__ = [
    "format_brief",
    "format_segment",
    "segment_source_refs",
    "to_segment",
    "write_segment",
]
