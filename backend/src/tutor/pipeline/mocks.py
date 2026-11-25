"""Anahtarsız geliştirme için alan bilgili sahte LLM yanıtları.

Yanıtlar prompt'taki veriden (kaynak parçaları, kısıtlar, slayt tarifleri) türetilir ve
kurallara uyar; böylece pipeline API anahtarı olmadan uçtan uca çalışır.
İçerik kalitesi önemsizdir."""

import itertools
import re

from pydantic import BaseModel

from .storyboard.models import SlideOut, StoryboardOut, StoryboardSegmentOut
from .topic.models import (
    ConceptOut,
    LinkOut,
    OptionOut,
    PrerequisiteOut,
    QuestionOut,
    SubconceptOut,
    TopicPackageOut,
)
from .writer.models import ObjOut, SceneOut, SegmentOut, StepOut

_CHUNK = re.compile(r"^\[(ch_\d+)\][^\n]*\n(.+?)(?=\n\n\[ch_|\Z)", re.S | re.M)


def topic_package(system: str, user: str) -> TopicPackageOut:
    """Her kaynak parçası bir ana kavram, her ana kavramın iki alt kavramı (tanım ve uygulama).
    Testte her ana kavram için bir temel soru (1. alt kavram) ve bir ileri soru (iki alt kavram
    birlikte) bulunur; çıkarım (P44) böylece mock'la da denenebilir."""
    chunks = _CHUNK.findall(user)[:5]
    concepts = []
    for n, (chunk_id, text) in enumerate(chunks, start=1):
        words = re.findall(r"\w+", text)
        name = " ".join(words[:3]) or f"Kavram {n}"
        definition = re.split(r"(?<=[.!?])\s", text.strip())[0][:200]
        subconcepts = [
            SubconceptOut(
                key=f"kavram_{n}_{k}",
                name=f"{name}: {label}",
                definition=f"{definition} ({label})",
                chunk_ids=[chunk_id],
                external=False,
            )
            for k, label in enumerate(("tanım", "uygulama"), start=1)
        ]
        concepts.append(
            ConceptOut(
                key=f"kavram_{n}",
                name=name,
                definition=definition,
                chunk_ids=[chunk_id],
                external=False,
                subconcepts=subconcepts,
            )
        )
    prerequisites = [  # alt kavramlar arasında: tanım → uygulama → sonraki kavramın tanımı
        PrerequisiteOut(prerequisite_key=a.key, concept_key=b.key)
        for a, b in itertools.pairwise(s for c in concepts for s in c.subconcepts)
    ]
    links = [
        LinkOut(
            source_key=b.subconcepts[0].key,
            target_key=a.subconcepts[0].key,
            kind="confused_with",
            description=f"{b.name} ile {a.name} sık karıştırılır.",
        )
        for a, b in itertools.pairwise(concepts)
    ][:1]

    def question(c: ConceptOut, kind: str, advanced: bool) -> QuestionOut:
        stem = (
            f"{c.name} için hangisi doğrudur?"
            if kind == "pre"
            else f"Aşağıdakilerden hangisi {c.name} kavramını doğru açıklar?"
        )
        if advanced:
            stem = f"{stem} (uygulama)"
        return QuestionOut(
            stem=stem,
            options=[
                OptionOut(text=c.definition or c.name, correct=True),
                OptionOut(text=f"{c.name} ile ilgisi yoktur", correct=False),
                OptionOut(text=f"{c.name} tersine işler", correct=False),
            ],
            concept_keys=[s.key for s in (c.subconcepts if advanced else c.subconcepts[:1])],
        )

    def test(kind: str) -> list[QuestionOut]:
        return [question(c, kind, advanced) for c in concepts for advanced in (False, True)]

    def section(c: ConceptOut, text: str) -> str:
        subs = "\n\n".join(f"### {s.name}\n\n{s.definition}" for s in c.subconcepts)
        return f"## {c.name}\n\n{text.strip()[:400]}\n\n{subs}"

    return TopicPackageOut(
        concepts=concepts,
        prerequisites=prerequisites,
        links=links,
        knowledge="\n\n".join(
            section(c, text) for c, (_, text) in zip(concepts, chunks, strict=True)
        )
        or "Konu anlatımı.",
        pre_test=test("pre"),
        post_test=test("post"),
    )


_CONSTRAINT = re.compile(r"^- (\S+) \| (.+?) \| derinlik: (\w+) \| hedef süre: (\d+) sn$", re.M)


def storyboard(system: str, user: str) -> StoryboardOut:
    """Kısıtlardan, kurallara uyan bir senaryo üretir (P12, P15–P17, P29)."""
    hobbies = _field(user, "İlgi alanları", "")
    themes = [] if hobbies in ("", "belirtilmedi") else [h.strip() for h in hobbies.split(",")]
    rows = _CONSTRAINT.findall(user)
    segments, theme_i, previous = [], 0, None
    for n, (segment_id, name, depth, seconds) in enumerate(rows):
        seconds = int(seconds)
        theme = None
        if themes and depth != "recap":
            theme = themes[theme_i % len(themes)]
            theme_i += 1
            if theme == previous:  # P12: art arda aynı tema yok
                theme = None
        previous = theme
        if depth == "detailed":
            first = seconds // 2
            slides = [
                SlideOut(
                    kind="concept",
                    purpose=f"{name} kavramını açıklamak.",
                    key_points=[f"{name}: temel fikir"],
                    example=None,
                    visual_idea=f"{name} için sade bir illüstrasyon",
                    est_seconds=first,
                ),
                SlideOut(
                    kind="worked_example",
                    purpose=f"{name} kavramını bir örnekle çözmek.",
                    key_points=["Durumu incele", "Sonucu bul"],
                    example=f"{theme} ile bir örnek" if theme else "Gündelik bir örnek",
                    visual_idea=None,
                    est_seconds=seconds - first,
                ),
            ]
        else:
            verb = "hatırlatmak" if depth == "recap" else "açıklamak"
            slides = [
                SlideOut(
                    kind="concept",
                    purpose=f"{name} kavramını {verb}.",
                    key_points=[f"{name}: temel fikir"],
                    example=None,
                    visual_idea=None,
                    est_seconds=seconds,
                )
            ]
        segments.append(
            StoryboardSegmentOut(
                segment_id=segment_id,
                interest_theme=theme,
                intro=f"{name} ile başlayalım.",
                transition=None if n == len(rows) - 1 else "Sıradaki kavrama geçelim.",
                slides=slides,
            )
        )
    return StoryboardOut(segments=segments)


def _field(user: str, label: str, default: str = "") -> str:
    m = re.search(rf"^{label}: (.+)$", user, re.M)
    return m.group(1).strip() if m else default


_SLIDE = re.compile(r"^- Slayt \d+ · tür: (\w+) · yaklaşık \d+ kelime$", re.M)


def _obj(id, type, region, text=None, bullet=None, image_prompt=None, alt=None) -> ObjOut:
    return ObjOut(
        id=id,
        type=type,
        region=region,
        text=text,
        bullet=bullet,
        image_prompt=image_prompt,
        alt=alt,
    )


def _step(action, spoken, object=None, target=None, emphasis=None) -> StepOut:
    return StepOut(action=action, object=object, target=target, emphasis=emphasis, spoken=spoken)


def _scene(kind: str, concept: str, theme: str | None, visual: bool) -> SceneOut:
    if kind == "worked_example":
        title = f"{theme} ile bir örnek" if theme else "Bir örnek"
        return SceneOut(
            kind=kind,
            initial=[
                _obj("baslik", "text", "title", text=title),
                _obj("soru", "text", "body", text=f"{concept} burada nasıl işler?"),
            ],
            steps=[
                _step(
                    "create",
                    "Önce durumu inceleyelim.",
                    _obj("a1", "text", "work", text="1. Durumu incele"),
                ),
                _step(
                    "create",
                    "Sonra sonucu yazalım.",
                    _obj("a2", "text", "work", text="2. Sonucu bul"),
                ),
                _step("highlight", "İşte sonuç.", target="a2", emphasis="correct"),
            ],
        )
    if kind in ("title", "summary"):
        return SceneOut(
            kind=kind,
            initial=[_obj("baslik", "text", "title", text=concept)],
            steps=[
                _step(
                    "create",
                    f"{concept} konusunu toparlayalım.",
                    _obj("m1", "text", "body", text=f"{concept}: özet", bullet=True),
                )
            ],
        )
    initial = [_obj("baslik", "text", "title", text=concept)]
    if visual:
        prompt = f"{concept} için sade bir illüstrasyon"
        initial.append(_obj("gorsel", "image", "visual", image_prompt=prompt, alt=concept))
    return SceneOut(
        kind="concept",
        initial=initial,
        steps=[
            _step("wait", f"Şimdi {concept} kavramına bakalım."),
            _step(
                "create",
                f"{concept} bu konunun önemli bir parçası.",
                _obj("m1", "text", "body", text=f"{concept}: temel fikir", bullet=True),
            ),
            _step("highlight", "Bu noktayı aklında tut.", target="m1", emphasis="focus"),
        ],
    )


def segment(system: str, user: str) -> SegmentOut:
    """Senaryodaki slaytlardan, hedef kelime sayısını tutturan kurala uygun bir segment üretir."""
    concept = _field(user, "Kavram", "Kavram")
    words = int(re.sub(r"\D", "", _field(user, "Hedef kelime sayısı", "40")) or 40)
    theme = _field(user, "Tema", "yok")
    theme = None if theme == "yok" else theme
    kinds = _SLIDE.findall(user) or ["concept"]
    visual = "Görsel fikri:" in user
    scenes = [_scene(kind, concept, theme, visual and n == 0) for n, kind in enumerate(kinds)]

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
        interest_theme_used=theme if "worked_example" in kinds else None,
    )


RESPONDERS: dict[type[BaseModel], object] = {
    TopicPackageOut: topic_package,
    StoryboardOut: storyboard,
    SegmentOut: segment,
}
