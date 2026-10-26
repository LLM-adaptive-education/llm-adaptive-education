"""Agent 1, konu paketi: konu bilgisi (`konu_bilgisi.md`) + kavram haritası + ön test + son test.

Dördü tek LLM çağrısında (güçlü model) birlikte üretilir (Mimari kararlar 3). Kod kimlikleri
üretir ve kuralları denetler (P2, P3, P6, P8, P31). Konu bilgisi tek bir serbest anlatımdır.
Kural ihlalleri çıktıyı reddetmez, `warn()` ile kaydedilir; kodun düzeltebildiğini kod düzeltir."""

import difflib
import re
import unicodedata
from dataclasses import dataclass

from pydantic import ValidationError

from tutor.prompts import load_prompt
from tutor.schemas import (
    Assessment,
    Concept,
    ConceptMap,
    Option,
    Prerequisite,
    Question,
    SourceIndex,
    SourceRef,
    TopicKnowledge,
)

from ..llm_step import StageError, generate_validated, warn
from .markdown import render_markdown
from .models import QuestionOut, TopicPackageOut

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
    for c in out.concepts:
        cid = _unique(f"c_{slug(c.key or c.name)}", ids.values())
        ids[c.key] = cid
        known = [ch for ch in c.chunk_ids if ch in chunk_ids]
        if len(known) != len(c.chunk_ids):
            unknown = [ch for ch in c.chunk_ids if ch not in chunk_ids]
            warn(f"P30: kavram '{c.key}': bilinmeyen parça kimlikleri atıldı {unknown}")
        if index.strict_sources and (c.external or not known):
            warn(f"P31: kavram '{c.key}': sadece verilen kaynaklar kullanılmalıydı")
        refs = [SourceRef(chunk_id=ch) for ch in known] or [SourceRef(external=True)]
        if c.external and known:
            refs.append(SourceRef(external=True))
        concepts.append(
            Concept(
                id=cid,
                name=c.name,
                definition=c.definition,
                source_refs=refs,
            )
        )
    prerequisites = []
    for p in out.prerequisites:
        pid, cid = _key(ids, p.prerequisite_key), _key(ids, p.concept_key)
        if pid and cid and pid != cid:
            prerequisites.append(Prerequisite(prerequisite_id=pid, concept_id=cid))
    try:
        cmap = ConceptMap(
            topic=index.topic,
            language=index.language,
            concepts=concepts,
            prerequisites=prerequisites,
        )
    except ValidationError:
        warn("ön koşul ilişkilerinde döngü var; ön koşullar atıldı")
        cmap = ConceptMap(topic=index.topic, language=index.language, concepts=concepts)
    pre = _assessment(out.pre_test, "pre", topic_id, index.language, ids)
    post = _assessment(out.post_test, "post", topic_id, index.language, ids)
    for name, test in (("ön test", pre), ("son test", post)):
        measured = {cid for q in test.questions for cid in q.concept_ids}
        missing = [c.id for c in concepts if c.id not in measured]
        if missing:
            warn(f"P2: {name} şu kavramları ölçmüyor: {missing}")
        for q in test.questions:
            if sum(o.correct for o in q.options) != 1:
                warn(f"P3: {name}, '{q.stem}': tam bir doğru şık olmalı")
            texts = [o.text.strip().lower() for o in q.options]
            if len(set(texts)) != len(texts):
                warn(f"P3: {name}, '{q.stem}': şıklar tekrar ediyor")
    pre_stems = {q.stem.strip().lower() for q in pre.questions}
    repeated = [q.stem for q in post.questions if q.stem.strip().lower() in pre_stems]
    if repeated:
        warn(f"P6: son test ön testteki soruları tekrar ediyor: {repeated}")
    text = out.knowledge.strip()
    if not text:
        warn("P8: konu bilgisi (knowledge) boş; kavram tanımları kullanıldı")
        text = "\n\n".join(f"{c.name}: {c.definition}" for c in concepts)
    knowledge = TopicKnowledge(
        topic=index.topic,
        language=index.language,
        strict_sources=index.strict_sources,
        text=text,
    )
    return TopicPackage(knowledge, cmap, pre, post)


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
                options=[Option(text=o.text, correct=o.correct) for o in q.options],
                concept_ids=concept_ids,
            )
            for n, (q, concept_ids) in enumerate(_linked(questions, ids, kind), start=1)
        ],
    )


def _linked(
    questions: list[QuestionOut], ids: dict[str, str], kind: str
) -> list[tuple[QuestionOut, list[str]]]:
    """Soruları kavramlara bağlar; hiçbir kavrama bağlanamayan soru atılır."""
    linked = []
    for q in questions:
        concept_ids = list(dict.fromkeys(c for k in q.concept_keys if (c := _key(ids, k))))
        if concept_ids:
            linked.append((q, concept_ids))
        else:
            warn(f"{kind} testi, '{q.stem}': hiçbir kavrama bağlanamadı; soru atıldı")
    return linked


KEY_MATCH_CUTOFF = 0.85
"""Uzun çıktılarda model anahtarı bir-iki harf yanlış yazabiliyor (26 Ekim denemesi:
"loodosentez_..." ← "fotosentez_..."). Bu benzerlikteki tek aday kabul edilir."""


def _key(ids: dict[str, str], key: str) -> str | None:
    if key in ids:
        return ids[key]
    normalized = slug(key)
    by_slug = {slug(k): v for k, v in ids.items()}
    if normalized in by_slug:
        return by_slug[normalized]
    close = difflib.get_close_matches(normalized, list(by_slug), n=2, cutoff=KEY_MATCH_CUTOFF)
    if len(close) == 1:
        return by_slug[close[0]]
    warn(f"bilinmeyen kavram anahtarı: '{key}'; atıldı (geçerli anahtarlar: {sorted(ids)})")
    return None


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
    "format_chunks",
    "render_markdown",
    "slug",
    "to_package",
]
