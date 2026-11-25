"""Agent 1, konu paketi: konu bilgisi (`konu_bilgisi.md`) + kavram haritası + ön test + son test.

Dördü tek LLM çağrısında (güçlü model) birlikte üretilir (Mimari kararlar 3). Kod kimlikleri
üretir ve kuralları denetler (P2, P3, P6, P8, P31, P43). Kavram haritası hiyerarşiktir (ana ve
alt kavramlar, ön koşullar, yan bağlantılar). Konu bilgisi tek bir serbest anlatımdır.
Kural ihlalleri çıktıyı reddetmez, `warn()` ile kaydedilir; kodun düzeltebildiğini kod düzeltir."""

import difflib
import random
import re
import unicodedata
from dataclasses import dataclass

from pydantic import ValidationError

from tutor.prompts import load_prompt
from tutor.schemas import (
    Assessment,
    Concept,
    ConceptLink,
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
from .models import ConceptOut, QuestionOut, SubconceptOut, TopicPackageOut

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


MAIN_RANGE = (3, 8)
SUB_RANGE = (2, 5)
"""P43: ana kavram sayısı ve ana kavram başına alt kavram sayısı (dışına çıkmak uyarıdır)."""


def to_package(out: TopicPackageOut, index: SourceIndex, topic_id: str) -> TopicPackage:
    """LLM çıktısını sözleşme şemalarına çevirir; kuralları denetler. Kural ihlalleri uyarıdır;
    haritayı bozacak ihlalleri (döngü, bilinmeyen anahtar) kod düzeltir."""
    ids: dict[str, str] = {}
    concepts: list[Concept] = []

    def add(c: ConceptOut | SubconceptOut, parent_id: str | None) -> str:
        cid = _unique(f"c_{slug(c.key or c.name)}", ids.values())
        ids[c.key] = cid
        concepts.append(
            Concept(
                id=cid,
                name=c.name,
                definition=c.definition,
                source_refs=_refs(c, index),
                parent_id=parent_id,
            )
        )
        return cid

    for main in out.concepts:
        main_id = add(main, None)
        for sub in main.subconcepts:
            add(sub, main_id)
        if not SUB_RANGE[0] <= len(main.subconcepts) <= SUB_RANGE[1]:
            warn(f"P43: '{main.key}' {len(main.subconcepts)} alt kavram içeriyor ({SUB_RANGE})")
    if not MAIN_RANGE[0] <= len(out.concepts) <= MAIN_RANGE[1]:
        warn(f"P43: {len(out.concepts)} ana kavram var ({MAIN_RANGE})")

    cmap = ConceptMap(topic=index.topic, language=index.language, concepts=concepts)
    for p in out.prerequisites:  # geçersiz ilişki atılır; döngü kuran ilişki kalır (uyarı)
        pid, cid = _key(ids, p.prerequisite_key), _key(ids, p.concept_key)
        if not (pid and cid) or pid == cid:
            continue
        edge = Prerequisite(prerequisite_id=pid, concept_id=cid)
        try:
            cmap = ConceptMap.model_validate(
                {**cmap.model_dump(), "prerequisites": [*cmap.prerequisites, edge]}
            )
        except ValidationError as e:
            reason = e.errors()[0]["msg"].removeprefix("Value error, ")
            warn(f"ön koşul atıldı ({p.prerequisite_key} → {p.concept_key}): {reason}")
    if cycle := cmap.cycle():
        warn(
            f"P43: ön koşullarda döngü var ({cycle}); ilişkiler korundu, sıra hesaplanırken "
            "döngüdeki kavramlardan listede önce gelen önce alındı"
        )
    links = []
    for link in out.links:
        sid, tid = _key(ids, link.source_key), _key(ids, link.target_key)
        if sid and tid and sid != tid:
            links.append(
                ConceptLink(
                    source_id=sid, target_id=tid, kind=link.kind, description=link.description
                )
            )
    cmap = cmap.model_copy(update={"links": links})

    pre = _assessment(out.pre_test, "pre", topic_id, index.language, ids)
    post = _assessment(out.post_test, "post", topic_id, index.language, ids)
    for name, test in (("ön test", pre), ("son test", post)):
        measured = {cmap.main_of(cid) for q in test.questions for cid in q.concept_ids}
        missing = [c.id for c in cmap.main_concepts() if c.id not in measured]
        if missing:
            warn(f"P2: {name} şu ana kavramları ölçmüyor: {missing}")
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
        text = _fallback_knowledge(cmap)
    elif "\n" not in text:
        warn("P8: konu bilgisi tek satır; başlıklar ve paragraflar satır sonuyla ayrılmamış")
    knowledge = TopicKnowledge(
        topic=index.topic,
        language=index.language,
        strict_sources=index.strict_sources,
        text=text,
    )
    return TopicPackage(knowledge, cmap, pre, post)


def _refs(c: ConceptOut | SubconceptOut, index: SourceIndex) -> list[SourceRef]:
    """P30, P31: kavramın kaynak etiketleri; bilinmeyen parça kimlikleri atılır."""
    chunk_ids = {ch.id for ch in index.chunks}
    known = [ch for ch in c.chunk_ids if ch in chunk_ids]
    if len(known) != len(c.chunk_ids):
        unknown = [ch for ch in c.chunk_ids if ch not in chunk_ids]
        warn(f"P30: kavram '{c.key}': bilinmeyen parça kimlikleri atıldı {unknown}")
    if index.strict_sources and (c.external or not known):
        warn(f"P31: kavram '{c.key}': sadece verilen kaynaklar kullanılmalıydı")
    refs = [SourceRef(chunk_id=ch) for ch in known] or [SourceRef(external=True)]
    if c.external and known:
        refs.append(SourceRef(external=True))
    return refs


def _fallback_knowledge(cmap: ConceptMap) -> str:
    parts = []
    for main in cmap.main_concepts():
        parts.append(f"## {main.name}\n\n{main.definition}")
        parts += [f"### {k.name}\n\n{k.definition}" for k in cmap.children(main.id)]
    return "\n\n".join(parts)


def _assessment(
    questions: list[QuestionOut], kind: str, topic_id: str, language: str, ids: dict[str, str]
) -> Assessment:
    assessment_id = f"as_{kind}_{topic_id}"
    out = []
    for n, (q, concept_ids) in enumerate(_linked(questions, ids, kind), start=1):
        question_id = f"q_{kind}_{n:02d}"
        options = [Option(text=o.text, correct=o.correct) for o in q.options]
        shuffle_options(options, f"{assessment_id}/{question_id}")
        out.append(Question(id=question_id, stem=q.stem, options=options, concept_ids=concept_ids))
    return Assessment(id=assessment_id, kind=kind, language=language, questions=out)


def shuffle_options(options: list[Option], seed: str) -> None:
    """P5: doğru şıkkın yeri tahmin edilemesin diye şıkları karıştırır (LLM doğru şıkkı
    neredeyse hiç ilk sıraya koymuyor; 26 Kasım). Tohum sabittir: aynı soru her seferinde
    aynı sırayı alır, yeniden işlemede (ör. değerlendirme betikleri) sonuç değişmez."""
    random.Random(seed).shuffle(options)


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
    "shuffle_options",
    "slug",
    "to_package",
]
