"""Anahtarsız geliştirme için alan bilgili sahte LLM yanıtları.

Yanıtlar prompt'taki veriden (ör. kaynak parçaları) türetilir ve kurallara uyar; böylece
pipeline API anahtarı olmadan uçtan uca çalışır. İçerik kalitesi önemsizdir."""

import re

from pydantic import BaseModel

from .concepts.models import (
    ConceptOut,
    ConceptsAndTestsOut,
    OptionOut,
    PrerequisiteOut,
    QuestionOut,
)
from .writer.models import ObjOut, SceneOut, SegmentOut, StepOut

_CHUNK = re.compile(r"^\[(ch_\d+)\][^\n]*\n(.+?)(?=\n\n\[ch_|\Z)", re.S | re.M)


def concepts_and_tests(system: str, user: str) -> ConceptsAndTestsOut:
    chunks = _CHUNK.findall(user)[:5]
    concepts = []
    for n, (chunk_id, text) in enumerate(chunks, start=1):
        words = re.findall(r"\w+", text)
        name = " ".join(words[:3]) or f"Kavram {n}"
        definition = re.split(r"(?<=[.!?])\s", text.strip())[0][:200]
        concepts.append(
            ConceptOut(
                key=f"kavram_{n}",
                name=name,
                definition=definition,
                difficulty="basic",
                chunk_ids=[chunk_id],
                external=False,
            )
        )
    prerequisites = [
        PrerequisiteOut(prerequisite_key=a.key, concept_key=b.key)
        for a, b in zip(concepts, concepts[1:], strict=False)
    ]

    def question(c: ConceptOut, kind: str) -> QuestionOut:
        stem = (
            f"{c.name} için hangisi doğrudur?"
            if kind == "pre"
            else f"Aşağıdakilerden hangisi {c.name} kavramını doğru açıklar?"
        )
        return QuestionOut(
            stem=stem,
            options=[
                OptionOut(text=c.definition or c.name, correct=True, misconception=None),
                OptionOut(
                    text=f"{c.name} ile ilgisi yoktur", correct=False, misconception="ilgisiz-sanir"
                ),
                OptionOut(
                    text=f"{c.name} tersine işler", correct=False, misconception="tersini-sanir"
                ),
            ],
            concept_keys=[c.key],
            est_seconds=30,
        )

    return ConceptsAndTestsOut(
        concepts=concepts,
        prerequisites=prerequisites,
        pre_test=[question(c, "pre") for c in concepts],
        post_test=[question(c, "post") for c in concepts],
    )


def _field(user: str, label: str, default: str = "") -> str:
    m = re.search(rf"^{label}: (.+)$", user, re.M)
    return m.group(1).strip() if m else default


def segment(system: str, user: str) -> SegmentOut:
    """Segment planından, hedef kelime sayısını tutturan kurala uygun bir segment üretir."""
    concept = _field(user, "Kavram", "Kavram")
    depth = _field(user, "Derinlik", "standard")
    words = int(re.sub(r"\D", "", _field(user, "Hedef kelime sayısı", "40")) or 40)
    theme = _field(user, "Tema", "yok")
    theme = None if theme == "yok" else theme
    chunk_ids = re.findall(r"^\[(ch_\d+)\]", user, re.M)[:2]

    def obj(id, type, region, text=None, bullet=None, image_prompt=None, alt=None):
        return ObjOut(
            id=id,
            type=type,
            region=region,
            text=text,
            bullet=bullet,
            image_prompt=image_prompt,
            alt=alt,
        )

    def step(action, spoken, object=None, target=None, emphasis=None):
        return StepOut(
            action=action, object=object, target=target, emphasis=emphasis, spoken=spoken
        )

    initial = [obj("baslik", "text", "title", text=concept)]
    if depth == "detailed":
        initial.append(
            obj(
                "gorsel",
                "image",
                "visual",
                image_prompt=f"{concept} için sade bir illüstrasyon",
                alt=concept,
            )
        )
    scenes = [
        SceneOut(
            kind="concept",
            initial=initial,
            steps=[
                step("wait", f"Şimdi {concept} kavramına bakalım."),
                step(
                    "create",
                    f"{concept} bu konunun önemli bir parçası.",
                    object=obj("m1", "text", "body", text=f"{concept}: temel fikir", bullet=True),
                ),
                step("highlight", "Bu noktayı aklında tut.", target="m1", emphasis="focus"),
            ],
        )
    ]
    if depth == "detailed":
        example = f"{theme} ile bir örnek" if theme else "Bir örnek"
        scenes.append(
            SceneOut(
                kind="worked_example",
                initial=[
                    obj("baslik", "text", "title", text=example),
                    obj("soru", "text", "body", text=f"{concept} burada nasıl işler?"),
                ],
                steps=[
                    step(
                        "create",
                        "Önce durumu inceleyelim.",
                        object=obj("a1", "text", "work", text="1. Durumu incele"),
                    ),
                    step(
                        "create",
                        "Sonra sonucu yazalım.",
                        object=obj("a2", "text", "work", text="2. Sonucu bul"),
                    ),
                    step("highlight", "İşte sonuç.", target="a2", emphasis="correct"),
                ],
            )
        )
    # Hedef kelime sayısını tutturmak için dolguyu adımlara dağıt (ya da son adımı kısalt).
    spoken_steps = [st for sc in scenes for st in sc.steps if st.spoken]
    total = sum(len(st.spoken.split()) for st in spoken_steps)
    if total < words:
        filler = "bunu birlikte adım adım düşünelim".split()
        missing = words - total
        for k, st in enumerate(spoken_steps):
            share = missing // len(spoken_steps) + (1 if k < missing % len(spoken_steps) else 0)
            if share:
                extra = " ".join(filler[i % len(filler)] for i in range(share))
                st.spoken = f"{st.spoken} {extra}."
    elif total > words:
        last = spoken_steps[-1]
        keep = max(1, len(last.spoken.split()) - (total - words))
        last.spoken = " ".join(last.spoken.split()[:keep])
    return SegmentOut(
        scenes=scenes,
        interest_theme_used=theme if depth == "detailed" else None,
        chunk_ids=chunk_ids,
        uses_external=False,
    )


RESPONDERS: dict[type[BaseModel], object] = {
    ConceptsAndTestsOut: concepts_and_tests,
    SegmentOut: segment,
}
