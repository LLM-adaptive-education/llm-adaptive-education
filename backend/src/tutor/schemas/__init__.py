"""Sözleşme şemaları — tek doğruluk kaynağı.

Değişiklik sonrası `make schemas` çalıştırılır: JSON Schema ve TypeScript tipleri buradan üretilir.
"""

from .assessment import (
    Answer,
    Assessment,
    AssessmentResult,
    Option,
    PublicAssessment,
    PublicQuestion,
    Question,
)
from .common import SourceRef
from .concept import Concept, ConceptMap, Prerequisite
from .lesson import (
    BuiltLesson,
    ImageObject,
    LatexObject,
    Lesson,
    Say,
    Scene,
    Segment,
    Step,
    StepAudio,
    TextObject,
    VisemeEvent,
    WordTiming,
)
from .lesson_plan import GlossaryTerm, LessonPlan, PlannedSegment
from .profile import LearnerProfile
from .source import Chunk, Source, SourceIndex

# JSON Schema olarak dışa aktarılan kök modeller (dosya adı → model).
EXPORTED = {
    "source_index": SourceIndex,
    "concept_map": ConceptMap,
    "learner_profile": LearnerProfile,
    "assessment": Assessment,
    "assessment_result": AssessmentResult,
    "public_assessment": PublicAssessment,
    "lesson_plan": LessonPlan,
    "lesson": Lesson,
    "built_lesson": BuiltLesson,
}

__all__ = [
    "EXPORTED",
    "Answer",
    "Assessment",
    "AssessmentResult",
    "BuiltLesson",
    "Chunk",
    "Concept",
    "ConceptMap",
    "GlossaryTerm",
    "ImageObject",
    "LatexObject",
    "LearnerProfile",
    "Lesson",
    "LessonPlan",
    "Option",
    "PlannedSegment",
    "PublicAssessment",
    "PublicQuestion",
    "Prerequisite",
    "Question",
    "Say",
    "Scene",
    "Segment",
    "Source",
    "SourceIndex",
    "SourceRef",
    "Step",
    "StepAudio",
    "TextObject",
    "VisemeEvent",
    "WordTiming",
]
