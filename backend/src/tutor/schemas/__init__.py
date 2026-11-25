"""Sözleşme şemaları — tek doğruluk kaynağı.

Değişiklik sonrası `make schemas` çalıştırılır: JSON Schema ve TypeScript tipleri buradan üretilir.
"""

from .api import (
    AnswersIn,
    ConceptResult,
    JobEventOut,
    JobRef,
    LessonInfo,
    LessonRequest,
    ProfileIn,
    Results,
    TopicSource,
    TopicSummary,
)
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
from .concept import Concept, ConceptLink, ConceptMap, LinkKind, Prerequisite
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
from .lesson_plan import (
    GlossaryTerm,
    LessonPlan,
    MissedQuestion,
    PlannedLink,
    PlannedSegment,
    PlannedSubconcept,
)
from .profile import LearnerProfile
from .source import Chunk, Source, SourceIndex
from .storyboard import LessonStoryboard, SlidePlan, StoryboardSegment
from .topic import TopicKnowledge

# JSON Schema olarak dışa aktarılan kök modeller (dosya adı → model).
EXPORTED = {
    "source_index": SourceIndex,
    "topic_knowledge": TopicKnowledge,
    "concept_map": ConceptMap,
    "learner_profile": LearnerProfile,
    "assessment": Assessment,
    "assessment_result": AssessmentResult,
    "public_assessment": PublicAssessment,
    "lesson_plan": LessonPlan,
    "lesson_storyboard": LessonStoryboard,
    "lesson": Lesson,
    "built_lesson": BuiltLesson,
    # API giriş/çıkış modelleri
    "profile_in": ProfileIn,
    "answers_in": AnswersIn,
    "lesson_request": LessonRequest,
    "topic_summary": TopicSummary,
    "results": Results,
    "lesson_info": LessonInfo,
    "job_ref": JobRef,
    "job_event": JobEventOut,
}

__all__ = [
    "EXPORTED",
    "AnswersIn",
    "ConceptResult",
    "JobEventOut",
    "JobRef",
    "LessonInfo",
    "LessonRequest",
    "ProfileIn",
    "Results",
    "TopicSource",
    "TopicSummary",
    "Answer",
    "Assessment",
    "AssessmentResult",
    "BuiltLesson",
    "Chunk",
    "Concept",
    "ConceptLink",
    "ConceptMap",
    "GlossaryTerm",
    "ImageObject",
    "LatexObject",
    "LearnerProfile",
    "Lesson",
    "LessonPlan",
    "LessonStoryboard",
    "LinkKind",
    "MissedQuestion",
    "Option",
    "PlannedLink",
    "PlannedSegment",
    "PlannedSubconcept",
    "PublicAssessment",
    "PublicQuestion",
    "Prerequisite",
    "Question",
    "Say",
    "Scene",
    "Segment",
    "SlidePlan",
    "Source",
    "SourceIndex",
    "SourceRef",
    "Step",
    "StoryboardSegment",
    "StepAudio",
    "TextObject",
    "TopicKnowledge",
    "VisemeEvent",
    "WordTiming",
]
