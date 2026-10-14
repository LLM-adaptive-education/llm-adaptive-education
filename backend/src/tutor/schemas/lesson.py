"""Ders formatı: `Lesson` (segment yazıcının ürettiği metin + tarifler) ve
`BuiltLesson` (medya aşamasından sonra ses, zamanlama ve görsel dosyaları eklenmiş hali).

Sahne modeli (bkz. docs/proje_a_sistem_tasarimi.md, Mimari kararlar madde 6):
- Sahne = {kind, initial, steps}. `initial` açılışta birlikte görünür; `steps` sırayla oynar.
- Mutlak zaman damgası yok: her adım bir öncekinin konuşması bitince başlar.
- Nesneler koordinat taşımaz; `region` ile yerleşir. Yerleşimi motor yapar.
- Avatar alanı motor tarafından ayrılır; içerik oraya konamaz.
"""

from typing import Annotated, Literal

from pydantic import Field, model_validator

from .common import Id, Language, SourceRef, Strict
from .lesson_plan import Depth
from .source import SourceMode

Region = Literal["title", "body", "work", "aside", "visual"]
"""title: başlık · body: ana içerik · work: adım adım çözüm/çalışma alanı ·
aside: kalıcı kısa not/uyarı · visual: görsel alanı."""

SceneKind = Literal["title", "concept", "worked_example", "summary"]
"""Layout şablonunu seçer. worked_example: body solda, work sağda."""

Emphasis = Literal["focus", "correct", "error"]
"""Vurgu anlamı; rengi motor seçer."""


# --- Sahne nesneleri (kapalı liste) -------------------------------------------------


class TextObject(Strict):
    id: Id
    type: Literal["text"] = "text"
    region: Literal["title", "body", "work", "aside"]
    text: str = Field(min_length=1, max_length=200, description="Kısa; konuşulanı tekrarlamaz.")
    bullet: bool = False


class LatexObject(Strict):
    id: Id
    type: Literal["latex"] = "latex"
    region: Literal["body", "work", "aside"]
    text: str = Field(min_length=1, description="KaTeX ile basılacak ifade.")


class ImageObject(Strict):
    id: Id
    type: Literal["image"] = "image"
    region: Literal["visual"] = "visual"
    image_prompt: str = Field(
        min_length=1, max_length=400, description="Görsel üretim API'sine gidecek kısa tarif."
    )
    alt: str = Field(min_length=1, max_length=120)
    src: str | None = Field(
        default=None, description="Üretilen dosyanın yolu. Lesson'da boş, BuiltLesson'da dolu."
    )


SceneObject = Annotated[TextObject | LatexObject | ImageObject, Field(discriminator="type")]


# --- Ses ve zamanlama (yalnızca BuiltLesson'da dolu) --------------------------------


class WordTiming(Strict):
    word: str
    start_ms: int = Field(ge=0)
    end_ms: int = Field(ge=0)


class VisemeEvent(Strict):
    viseme: str = Field(description="Normalize viseme etiketi (bkz. docs/tts_arastirmasi.md).")
    start_ms: int = Field(ge=0)


class StepAudio(Strict):
    src: str
    duration_ms: int = Field(ge=0)
    words: list[WordTiming] = Field(default_factory=list)
    visemes: list[VisemeEvent] = Field(default_factory=list)


# --- Adımlar ve sahneler ------------------------------------------------------------


class Say(Strict):
    spoken: str = Field(
        min_length=1, description="Seslendirilecek düz metin. LaTeX ya da sembol içermez."
    )


class Step(Strict):
    action: Literal["create", "highlight", "fadeOut", "wait"]
    object: SceneObject | None = Field(default=None, description="Yalnızca create.")
    target: Id | None = Field(default=None, description="highlight / fadeOut hedefi.")
    emphasis: Emphasis | None = Field(default=None, description="Yalnızca highlight.")
    say: Say | None = None
    audio: StepAudio | None = None

    @model_validator(mode="after")
    def _shape(self) -> "Step":
        a = self.action
        if a == "create" and (self.object is None or self.target is not None):
            raise ValueError("create adımı object ister, target almaz")
        if a in ("highlight", "fadeOut") and (self.target is None or self.object is not None):
            raise ValueError(f"{a} adımı target ister, object almaz")
        if a == "wait" and (self.say is None or self.object or self.target):
            raise ValueError("wait adımı yalnızca say taşır")
        if self.emphasis is not None and a != "highlight":
            raise ValueError("emphasis yalnızca highlight adımında olur")
        if self.audio is not None and self.say is None:
            raise ValueError("say olmayan adımda audio olamaz")
        return self


class Scene(Strict):
    id: Id
    kind: SceneKind
    initial: list[SceneObject] = Field(min_length=1, description="Tahta boş açılmaz.")
    steps: list[Step] = Field(min_length=1)

    @model_validator(mode="after")
    def _ids(self) -> "Scene":
        defined: set[str] = set()
        for o in self.initial:
            if o.id in defined:
                raise ValueError(f"sahne {self.id}: tekrar eden id {o.id}")
            defined.add(o.id)
        for i, st in enumerate(self.steps):
            if st.object is not None:
                if st.object.id in defined:
                    raise ValueError(f"sahne {self.id} adım {i}: tekrar eden id {st.object.id}")
                defined.add(st.object.id)
            if st.target is not None and st.target not in defined:
                raise ValueError(f"sahne {self.id} adım {i}: hedef {st.target} henüz tanımlı değil")
        if self.kind == "worked_example" and not self._uses_region("work"):
            raise ValueError(f"sahne {self.id}: worked_example work bölgesini kullanmalı")
        if self.kind in ("title", "summary") and self._uses_region("work"):
            raise ValueError(f"sahne {self.id}: {self.kind} work bölgesini kullanamaz")
        return self

    def objects(self) -> list[TextObject | LatexObject | ImageObject]:
        return list(self.initial) + [s.object for s in self.steps if s.object is not None]

    def _uses_region(self, region: str) -> bool:
        return any(o.region == region for o in self.objects())


class Segment(Strict):
    segment_id: Id
    concept_id: Id
    order: int = Field(ge=0)
    depth: Depth
    target_duration_sec: int = Field(ge=10, le=600)
    interest_theme_used: str | None = Field(
        default=None, description="Örnekte gerçekten kullanılan ilgi alanı; kullanılmadıysa boş."
    )
    source_refs: list[SourceRef] = Field(default_factory=list)
    scenes: list[Scene] = Field(min_length=1)

    def spoken_texts(self) -> list[str]:
        return [st.say.spoken for sc in self.scenes for st in sc.steps if st.say]

    def word_count(self) -> int:
        return sum(len(t.split()) for t in self.spoken_texts())


class Lesson(Strict):
    lesson_id: Id
    learner_id: Id
    topic: str
    language: Language
    avatar_id: Id
    source_mode: SourceMode
    pre_test_id: Id
    post_test_id: Id
    segments: list[Segment] = Field(min_length=1)

    @model_validator(mode="after")
    def _segments(self) -> "Lesson":
        orders = [s.order for s in self.segments]
        if orders != list(range(len(self.segments))):
            raise ValueError("segment sırası 0'dan başlayıp kesintisiz artmalı")
        ids = [s.segment_id for s in self.segments]
        if len(set(ids)) != len(ids):
            raise ValueError("segment id'leri benzersiz olmalı")
        scene_ids = [sc.id for s in self.segments for sc in s.scenes]
        if len(set(scene_ids)) != len(scene_ids):
            raise ValueError("sahne id'leri ders genelinde benzersiz olmalı")
        return self


class BuiltLesson(Lesson):
    """Motorun girdisi. Her seslendirmenin sesi ve her görselin dosyası hazırdır."""

    @model_validator(mode="after")
    def _built(self) -> "BuiltLesson":
        for seg in self.segments:
            for sc in seg.scenes:
                for i, st in enumerate(sc.steps):
                    if st.say is not None and st.audio is None:
                        raise ValueError(f"sahne {sc.id} adım {i}: ses üretilmemiş")
                for o in sc.objects():
                    if isinstance(o, ImageObject) and not o.src:
                        raise ValueError(f"sahne {sc.id}: görsel {o.id} üretilmemiş")
        return self
