"""Agent 1, konu paketi: konu bilgisi (`konu_bilgisi.md`) + kavram haritası + ön test + son test.

Dördü tek LLM çağrısında (güçlü model) birlikte üretilir (Mimari kararlar 3). Kod kimlikleri
üretir, md'yi yapılandırılmış çıktıdan yazar ve kuralları denetler (P2, P4, P6, P8, P9)."""

import difflib
import re
import unicodedata
from dataclasses import dataclass

from tutor.prompts import load_prompt
from tutor.schemas import (
    Assessment,
    Concept,
    ConceptMap,
    GlossaryTerm,
    KnowledgeSection,
    MisconceptionNote,
    Option,
    Prerequisite,
    Question,
    SourceIndex,
    SourceRef,
    TopicKnowledge,
)

from ..llm_step import StageError, generate_validated
from .markdown import concept_markdown, render_markdown
from .models import ConceptOut, QuestionOut, TopicPackageOut

MAX_SOURCE_CHARS = 200_000
"""Bundan büyük kaynaklar için parça parça çıkarma (map-reduce) gerekir; henüz yok."""


@dataclass
class TopicPackage:
    knowledge: TopicKnowledge
    concept_map: ConceptMap
    pre_test: Assessment
    post_test: Assessment


async def build_topic_package(index: SourceIndex, topic_id: str) -> TopicPackage:
    text = format_chunks(index)
    if len(text) > MAX_SOURCE_CHARS:
        raise StageError(
            f"kaynak çok büyük ({len(text)} karakter); şimdilik en fazla {MAX_SOURCE_CHARS}"
        )
    prompt = load_prompt("topic_package", index.language)
    rule = (
        "Sadece verilen kaynaklar kullanılacak; dış bilgi kullanma."
        if index.strict_sources
        else "Kaynaklar esas; eksikleri dış bilgiyle tamamlayabilirsin (external: true)."
    )
    return await generate_validated(
        role="strong",
        prompt=prompt,
        variables={"topic": index.topic, "source_rule": rule, "chunks": text},
        output_type=TopicPackageOut,
        build=lambda out: to_package(out, index, topic_id),
    )


def format_chunks(index: SourceIndex) -> str:
    lines = []
    for c in index.chunks:
        page = f" (sayfa {c.page})" if c.page else ""
        lines.append(f"[{c.id}]{page}\n{c.text}")
    return "\n\n".join(lines)


def to_package(out: TopicPackageOut, index: SourceIndex, topic_id: str) -> TopicPackage:
    """LLM çıktısını sözleşme şemalarına çevirir; kuralları denetler (ihlalde ValueError)."""
    chunk_ids = {c.id for c in index.chunks}
    ids: dict[str, str] = {}
    concepts = []
    sections = []
    misconceptions: dict[str, set[str]] = {}
    for c in out.concepts:
        cid = _unique(f"c_{slug(c.key or c.name)}", ids.values())
        ids[c.key] = cid
        unknown = [ch for ch in c.chunk_ids if ch not in chunk_ids]
        if unknown:
            raise ValueError(f"kavram '{c.key}': bilinmeyen parça kimlikleri {unknown}")
        if index.strict_sources and (c.external or not c.chunk_ids):
            raise ValueError(f"kavram '{c.key}': sadece verilen kaynaklar kullanılmalı")
        refs = [SourceRef(chunk_id=ch) for ch in c.chunk_ids] or [SourceRef(external=True)]
        if c.external and c.chunk_ids:
            refs.append(SourceRef(external=True))
        concepts.append(
            Concept(
                id=cid,
                name=c.name,
                definition=c.definition,
                difficulty=c.difficulty,
                source_refs=refs,
            )
        )
        section = _section(c, cid, refs)
        sections.append(section)
        misconceptions[cid] = {m.label for m in section.misconceptions}
    prerequisites = [
        Prerequisite(
            prerequisite_id=_key(ids, p.prerequisite_key), concept_id=_key(ids, p.concept_key)
        )
        for p in out.prerequisites
    ]
    cmap = ConceptMap(
        topic=index.topic, language=index.language, concepts=concepts, prerequisites=prerequisites
    )
    pre = _assessment(out.pre_test, "pre", topic_id, index.language, ids)
    post = _assessment(out.post_test, "post", topic_id, index.language, ids)
    for name, test in (("ön test", pre), ("son test", post)):
        measured = {cid for q in test.questions for cid in q.concept_ids}
        missing = [c.id for c in concepts if c.id not in measured]
        if missing:
            raise ValueError(f"P2: {name} şu kavramları ölçmüyor: {missing}")
        for q in test.questions:
            allowed = set().union(*(misconceptions[cid] for cid in q.concept_ids))
            for o in q.options:
                if o.misconception and o.misconception not in allowed:
                    raise ValueError(
                        f"P4: {name}, '{q.stem}': yanılgı etiketi '{o.misconception}' sorunun "
                        f"kavramlarının sık yanılgılarında yok; şu etiketlerden birini kullan: "
                        f"{sorted(allowed)}"
                    )
    pre_stems = {q.stem.strip().lower() for q in pre.questions}
    repeated = [q.stem for q in post.questions if q.stem.strip().lower() in pre_stems]
    if repeated:
        raise ValueError(f"P6: son test ön testteki soruları tekrar ediyor: {repeated}")
    knowledge = TopicKnowledge(
        topic=index.topic,
        language=index.language,
        strict_sources=index.strict_sources,
        overview=out.overview,
        sections=sections,
        terms=[GlossaryTerm(term=t.term, definition=t.definition) for t in out.terms],
    )
    return TopicPackage(knowledge, cmap, pre, post)


def _section(c: ConceptOut, cid: str, refs: list[SourceRef]) -> KnowledgeSection:
    """P8/P9: her kavramın md'de eksiksiz bir bölümü olur."""
    missing = [
        label
        for label, value in (
            ("explanation", c.explanation.strip()),
            ("key_points", c.key_points),
            ("misconceptions", c.misconceptions),
        )
        if not value
    ]
    if missing:
        raise ValueError(f"P9: kavram '{c.key}' bölümünde boş alanlar: {missing}")
    notes: dict[str, MisconceptionNote] = {}
    for m in c.misconceptions:
        label = slug(m.label) or slug(m.description)
        if not label:
            raise ValueError(f"P4: kavram '{c.key}': yanılgı etiketi boş")
        notes.setdefault(label, MisconceptionNote(label=label, description=m.description))
    return KnowledgeSection(
        concept_id=cid,
        name=c.name,
        definition=c.definition,
        explanation=c.explanation,
        key_points=[p for p in c.key_points if p.strip()],
        examples=[e for e in c.examples if e.strip()],
        misconceptions=list(notes.values()),
        source_refs=refs,
    )


def _assessment(
    questions: list[QuestionOut], kind: str, topic_id: str, language: str, ids: dict[str, str]
) -> Assessment:
    return Assessment(
        id=f"as_{kind}_{topic_id}",
        kind=kind,
        language=language,
        questions=[
            Question(
                id=f"q_{kind}_{n:02d}",
                stem=q.stem,
                options=[
                    Option(
                        text=o.text,
                        correct=o.correct,
                        misconception=None if o.correct else (slug(o.misconception or "") or None),
                    )
                    for o in q.options
                ],
                concept_ids=[_key(ids, k) for k in q.concept_keys],
                est_seconds=q.est_seconds,
            )
            for n, q in enumerate(questions, start=1)
        ],
    )


KEY_MATCH_CUTOFF = 0.85
"""Uzun çıktılarda model anahtarı bir-iki harf yanlış yazabiliyor (26 Ekim denemesi:
"loodosentez_..." ← "fotosentez_..."). Bu benzerlikteki tek aday kabul edilir."""


def _key(ids: dict[str, str], key: str) -> str:
    if key in ids:
        return ids[key]
    normalized = slug(key)
    by_slug = {slug(k): v for k, v in ids.items()}
    if normalized in by_slug:
        return by_slug[normalized]
    close = difflib.get_close_matches(normalized, list(by_slug), n=2, cutoff=KEY_MATCH_CUTOFF)
    if len(close) == 1:
        return by_slug[close[0]]
    raise ValueError(
        f"bilinmeyen kavram anahtarı: '{key}'; yalnızca şu anahtarları kullan: {sorted(ids)}"
    )


def slug(text: str) -> str:
    text = text.replace("ı", "i").replace("İ", "i")
    text = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", "_", text.lower()).strip("_")[:48]


def _unique(base: str, taken) -> str:
    taken = set(taken)
    cand, n = base, 2
    while cand in taken:
        cand, n = f"{base}_{n}", n + 1
    return cand


__all__ = [
    "TopicPackage",
    "build_topic_package",
    "concept_markdown",
    "format_chunks",
    "render_markdown",
    "slug",
    "to_package",
]
