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


RESPONDERS: dict[type[BaseModel], object] = {ConceptsAndTestsOut: concepts_and_tests}
