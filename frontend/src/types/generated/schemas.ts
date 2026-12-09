/* Otomatik üretildi: shared/json-schema → `make schemas`. Elle düzenlemeyin. */

export interface Schemas {
  answers_in?: AnswersIn;
  assessment?: Assessment;
  assessment_result?: AssessmentResult;
  built_lesson?: BuiltLesson;
  concept_map?: ConceptMap;
  job_event?: JobEventOut;
  job_ref?: JobRef;
  learner_profile?: LearnerProfile;
  lesson?: Lesson;
  lesson_info?: LessonInfo;
  lesson_plan?: LessonPlan;
  lesson_request?: LessonRequest;
  lesson_storyboard?: LessonStoryboard;
  profile_in?: ProfileIn;
  public_assessment?: PublicAssessment;
  results?: Results;
  source_index?: SourceIndex;
  topic_knowledge?: TopicKnowledge;
  topic_summary?: TopicSummary;
}
/**
 * This interface was referenced by `Schemas`'s JSON-Schema
 * via the `definition` "AnswersIn".
 */
export interface AnswersIn {
  learner_id: string;
  answers: Answer[];
}
/**
 * This interface was referenced by `Schemas`'s JSON-Schema
 * via the `definition` "Answer".
 */
export interface Answer {
  question_id: string;
  /**
   * None: boş bırakıldı.
   */
  option_index: number | null;
  response_ms: number;
}
/**
 * This interface was referenced by `Schemas`'s JSON-Schema
 * via the `definition` "Assessment".
 */
export interface Assessment {
  id: string;
  kind: "pre" | "post";
  language: string;
  /**
   * @minItems 1
   */
  questions: [Question, ...Question[]];
}
/**
 * This interface was referenced by `Schemas`'s JSON-Schema
 * via the `definition` "Question".
 */
export interface Question {
  id: string;
  stem: string;
  /**
   * @minItems 2
   * @maxItems 5
   */
  options:
    | [Option, Option]
    | [Option, Option, Option]
    | [Option, Option, Option, Option]
    | [Option, Option, Option, Option, Option];
  /**
   * @minItems 1
   */
  concept_ids: [string, ...string[]];
}
/**
 * This interface was referenced by `Schemas`'s JSON-Schema
 * via the `definition` "Option".
 */
export interface Option {
  text: string;
  correct: boolean;
}
/**
 * This interface was referenced by `Schemas`'s JSON-Schema
 * via the `definition` "AssessmentResult".
 */
export interface AssessmentResult {
  assessment_id: string;
  learner_id: string;
  answers: Answer[];
  /**
   * Kavram id → bilme puanı (0–1). Kodla hesaplanır: doğrudan ölçülen kavramda doğru oranı, ölçülmeyende harita üzerinden çıkarım (P44), ana kavramda alt kavramlarının ortalaması. Hiç kanıtı olmayan kavram burada yer almaz.
   */
  concept_scores: {
    [k: string]: number;
  };
  /**
   * Puanı doğrudan soruyla değil, çıkarımla bulunan kavramlar (P44).
   */
  inferred: string[];
}
/**
 * Motorun girdisi. Her seslendirmenin sesi ve her görselin dosyası hazırdır.
 *
 * This interface was referenced by `Schemas`'s JSON-Schema
 * via the `definition` "BuiltLesson".
 */
export interface BuiltLesson {
  lesson_id: string;
  learner_id: string;
  topic: string;
  language: string;
  avatar_id: string;
  source_mode: "A" | "B";
  pre_test_id: string;
  post_test_id: string;
  /**
   * @minItems 1
   */
  segments: [Segment, ...Segment[]];
}
/**
 * This interface was referenced by `Schemas`'s JSON-Schema
 * via the `definition` "Segment".
 */
export interface Segment {
  segment_id: string;
  concept_id: string;
  order: number;
  depth: "recap" | "standard" | "detailed";
  target_duration_sec: number;
  /**
   * Örnekte gerçekten kullanılan ilgi alanı; kullanılmadıysa boş.
   */
  interest_theme_used: string | null;
  source_refs: SourceRef[];
  /**
   * @minItems 1
   */
  scenes: [Scene, ...Scene[]];
}
/**
 * İçeriğin dayandığı kaynak parçası. `external=True` ise içerik dış bilgiden gelir.
 *
 * This interface was referenced by `Schemas`'s JSON-Schema
 * via the `definition` "SourceRef".
 */
export interface SourceRef {
  chunk_id: string | null;
  external: boolean;
}
/**
 * This interface was referenced by `Schemas`'s JSON-Schema
 * via the `definition` "Scene".
 */
export interface Scene {
  id: string;
  kind: "title" | "concept" | "worked_example" | "summary";
  /**
   * Tahta boş açılmaz.
   *
   * @minItems 1
   */
  initial: [TextObject | LatexObject | ImageObject, ...(TextObject | LatexObject | ImageObject)[]];
  /**
   * @minItems 1
   */
  steps: [Step, ...Step[]];
}
/**
 * This interface was referenced by `Schemas`'s JSON-Schema
 * via the `definition` "TextObject".
 */
export interface TextObject {
  id: string;
  type: "text";
  region: "title" | "body" | "work" | "aside";
  /**
   * Kısa; konuşulanı tekrarlamaz.
   */
  text: string;
  bullet: boolean;
}
/**
 * This interface was referenced by `Schemas`'s JSON-Schema
 * via the `definition` "LatexObject".
 */
export interface LatexObject {
  id: string;
  type: "latex";
  region: "body" | "work" | "aside";
  /**
   * KaTeX ile basılacak ifade.
   */
  text: string;
}
/**
 * This interface was referenced by `Schemas`'s JSON-Schema
 * via the `definition` "ImageObject".
 */
export interface ImageObject {
  id: string;
  type: "image";
  region: "visual";
  /**
   * Görsel üretim API'sine gidecek kısa tarif.
   */
  image_prompt: string;
  alt: string;
  /**
   * Üretilen dosyanın yolu. Lesson'da boş, BuiltLesson'da dolu.
   */
  src: string | null;
}
/**
 * This interface was referenced by `Schemas`'s JSON-Schema
 * via the `definition` "Step".
 */
export interface Step {
  action: "create" | "highlight" | "fadeOut" | "wait";
  /**
   * Yalnızca create.
   */
  object: (TextObject | LatexObject | ImageObject) | null;
  /**
   * highlight / fadeOut hedefi.
   */
  target: string | null;
  /**
   * Yalnızca highlight.
   */
  emphasis: ("focus" | "correct" | "error") | null;
  say: Say | null;
  audio: StepAudio | null;
}
/**
 * This interface was referenced by `Schemas`'s JSON-Schema
 * via the `definition` "Say".
 */
export interface Say {
  /**
   * Seslendirilecek düz metin. LaTeX ya da sembol içermez.
   */
  spoken: string;
}
/**
 * This interface was referenced by `Schemas`'s JSON-Schema
 * via the `definition` "StepAudio".
 */
export interface StepAudio {
  src: string;
  duration_ms: number;
  words: WordTiming[];
  visemes: VisemeEvent[];
}
/**
 * This interface was referenced by `Schemas`'s JSON-Schema
 * via the `definition` "WordTiming".
 */
export interface WordTiming {
  word: string;
  start_ms: number;
  end_ms: number;
}
/**
 * This interface was referenced by `Schemas`'s JSON-Schema
 * via the `definition` "VisemeEvent".
 */
export interface VisemeEvent {
  /**
   * Normalize viseme etiketi (bkz. docs/tts_arastirmasi.md).
   */
  viseme: string;
  start_ms: number;
}
/**
 * This interface was referenced by `Schemas`'s JSON-Schema
 * via the `definition` "ConceptMap".
 */
export interface ConceptMap {
  topic: string;
  language: string;
  /**
   * @minItems 1
   */
  concepts: [Concept, ...Concept[]];
  prerequisites: Prerequisite[];
  links: ConceptLink[];
}
/**
 * This interface was referenced by `Schemas`'s JSON-Schema
 * via the `definition` "Concept".
 */
export interface Concept {
  id: string;
  name: string;
  /**
   * Bir-iki cümlelik kısa tanım.
   */
  definition: string;
  source_refs: SourceRef[];
  /**
   * Alt kavramsa ana kavramın id'si; ana kavramsa None.
   */
  parent_id: string | null;
}
/**
 * `prerequisite_id` bilinmeden `concept_id` anlaşılamaz.
 *
 * This interface was referenced by `Schemas`'s JSON-Schema
 * via the `definition` "Prerequisite".
 */
export interface Prerequisite {
  prerequisite_id: string;
  concept_id: string;
}
/**
 * Sırayı belirlemeyen, etiketli ilişki: "`source_id`, `target_id`'nin <kind>'ıdır".
 *
 * This interface was referenced by `Schemas`'s JSON-Schema
 * via the `definition` "ConceptLink".
 */
export interface ConceptLink {
  source_id: string;
  target_id: string;
  kind: "special_case_of" | "uses" | "confused_with" | "contrasts_with" | "example_of" | "related";
  /**
   * İlişkiyi açıklayan bir cümle.
   */
  description: string;
}
/**
 * SSE ile gelen olayın `data` alanı.
 *
 * This interface was referenced by `Schemas`'s JSON-Schema
 * via the `definition` "JobEventOut".
 */
export interface JobEventOut {
  seq: number;
  type: "status" | "progress" | "segment_ready" | "done" | "error";
  message: string;
  data: {
    [k: string]: unknown;
  };
  at: string;
}
/**
 * İş oluşturan uç noktaların cevabı (ayrıntılı durum: GET /jobs/{id}).
 *
 * This interface was referenced by `Schemas`'s JSON-Schema
 * via the `definition` "JobRef".
 */
export interface JobRef {
  id: string;
  kind: string;
  status: "queued" | "running" | "done" | "failed";
}
/**
 * This interface was referenced by `Schemas`'s JSON-Schema
 * via the `definition` "LearnerProfile".
 */
export interface LearnerProfile {
  learner_id: string;
  nickname: string;
  language: string;
  age_range: "13-17" | "18-22" | "23-30" | "31+";
  education: "high_school" | "associate" | "bachelor" | "graduate" | "working";
  field: string | null;
  hobbies: string[];
  /**
   * Serbest metin: en sevdiği 1–2 şeyin açıklaması.
   */
  favorite_interests: string | null;
  learning_preference: "examples" | "visuals" | "step_by_step" | "big_picture";
  tone: "friendly_humorous" | "friendly_serious" | "formal";
  pace: "slow_detailed" | "medium" | "fast_summary";
  learning_style: "from_basics" | "fast_if_known" | "key_points_only";
  /**
   * Bütün akışta görünen rehber avatar.
   */
  avatar: "female" | "male";
}
/**
 * This interface was referenced by `Schemas`'s JSON-Schema
 * via the `definition` "Lesson".
 */
export interface Lesson {
  lesson_id: string;
  learner_id: string;
  topic: string;
  language: string;
  avatar_id: string;
  source_mode: "A" | "B";
  pre_test_id: string;
  post_test_id: string;
  /**
   * @minItems 1
   */
  segments: [Segment, ...Segment[]];
}
/**
 * This interface was referenced by `Schemas`'s JSON-Schema
 * via the `definition` "LessonInfo".
 */
export interface LessonInfo {
  id: string;
  total_segments: number | null;
  /**
   * Segmentlerin kavram adları, ders sırasıyla.
   */
  segment_titles: string[];
  ready_segments: number[];
  finished: boolean;
}
/**
 * This interface was referenced by `Schemas`'s JSON-Schema
 * via the `definition` "LessonPlan".
 */
export interface LessonPlan {
  lesson_id: string;
  learner_id: string;
  topic: string;
  language: string;
  avatar_id: string;
  nickname: string;
  tone: "friendly_humorous" | "friendly_serious" | "formal";
  pace: "slow_detailed" | "medium" | "fast_summary";
  glossary: GlossaryTerm[];
  /**
   * Plandaki kavramlar arasındaki yan bağlantılar.
   */
  links: PlannedLink[];
  /**
   * @minItems 1
   */
  segments: [PlannedSegment, ...PlannedSegment[]];
}
/**
 * This interface was referenced by `Schemas`'s JSON-Schema
 * via the `definition` "GlossaryTerm".
 */
export interface GlossaryTerm {
  term: string;
  definition: string;
}
/**
 * Plandaki iki kavram arasındaki yan bağlantı; Agent 2'ye adlarıyla verilir.
 *
 * This interface was referenced by `Schemas`'s JSON-Schema
 * via the `definition` "PlannedLink".
 */
export interface PlannedLink {
  source: string;
  target: string;
  kind: "special_case_of" | "uses" | "confused_with" | "contrasts_with" | "example_of" | "related";
  description: string;
}
/**
 * Bir ana kavramın segmenti.
 *
 * This interface was referenced by `Schemas`'s JSON-Schema
 * via the `definition` "PlannedSegment".
 */
export interface PlannedSegment {
  segment_id: string;
  /**
   * Ana kavramın id'si.
   */
  concept_id: string;
  concept_name: string;
  order: number;
  /**
   * Alt kavramların en derini.
   */
  depth: "recap" | "standard" | "detailed";
  /**
   * Anlatılacak alt kavramlar, ön koşul sırasıyla. Bilinen ve hatırlatılması gerekmeyenler yer almaz.
   */
  subconcepts: PlannedSubconcept[];
  target_duration_sec: number;
  /**
   * Bu segmentin öğrenme hedefi; segment yalnızca bunu anlatır.
   */
  goal: string;
  /**
   * Bu ana kavramı (ya da alt kavramlarını) ölçen ve ön testte yanlış cevaplanan sorular (P13, P25).
   */
  missed_questions: MissedQuestion[];
}
/**
 * Segmentte anlatılacak alt kavram ve derinliği (P11).
 *
 * This interface was referenced by `Schemas`'s JSON-Schema
 * via the `definition` "PlannedSubconcept".
 */
export interface PlannedSubconcept {
  concept_id: string;
  name: string;
  definition: string;
  depth: "recap" | "standard" | "detailed";
}
/**
 * Öğrencinin ön testte yanlış cevapladığı ya da boş bıraktığı soru (P13).
 *
 * This interface was referenced by `Schemas`'s JSON-Schema
 * via the `definition` "MissedQuestion".
 */
export interface MissedQuestion {
  stem: string;
  /**
   * Öğrencinin seçtiği şık; boş bıraktıysa None.
   */
  chosen: string | null;
  correct: string;
}
/**
 * This interface was referenced by `Schemas`'s JSON-Schema
 * via the `definition` "LessonRequest".
 */
export interface LessonRequest {
  topic_id: string;
  learner_id: string;
}
/**
 * This interface was referenced by `Schemas`'s JSON-Schema
 * via the `definition` "LessonStoryboard".
 */
export interface LessonStoryboard {
  lesson_id: string;
  language: string;
  /**
   * @minItems 1
   */
  segments: [StoryboardSegment, ...StoryboardSegment[]];
}
/**
 * This interface was referenced by `Schemas`'s JSON-Schema
 * via the `definition` "StoryboardSegment".
 */
export interface StoryboardSegment {
  segment_id: string;
  concept_id: string;
  /**
   * Bu segmentin örneğinde kullanılacak ilgi alanı (P12).
   */
  interest_theme: string | null;
  /**
   * Segmentin açılış fikri.
   */
  intro: string;
  /**
   * Sonraki segmente geçiş fikri.
   */
  transition: string | null;
  /**
   * @minItems 1
   */
  slides: [SlidePlan, ...SlidePlan[]];
}
/**
 * This interface was referenced by `Schemas`'s JSON-Schema
 * via the `definition` "SlidePlan".
 */
export interface SlidePlan {
  kind: "title" | "concept" | "worked_example" | "summary";
  /**
   * Slaytın amacı; tek cümle.
   */
  purpose: string;
  key_points: string[];
  /**
   * Varsa örnek fikri.
   */
  example: string | null;
  /**
   * Varsa görsel fikri.
   */
  visual_idea: string | null;
  /**
   * Tahmini seslendirme süresi.
   */
  est_seconds: number;
}
/**
 * Tanıma testinin cevapları; `learner_id` ve `language` sunucu tarafından eklenir.
 *
 * This interface was referenced by `Schemas`'s JSON-Schema
 * via the `definition` "ProfileIn".
 */
export interface ProfileIn {
  nickname: string;
  age_range: "13-17" | "18-22" | "23-30" | "31+";
  education: "high_school" | "associate" | "bachelor" | "graduate" | "working";
  field: string | null;
  hobbies: string[];
  favorite_interests: string | null;
  learning_preference: "examples" | "visuals" | "step_by_step" | "big_picture";
  tone: "friendly_humorous" | "friendly_serious" | "formal";
  pace: "slow_detailed" | "medium" | "fast_summary";
  learning_style: "from_basics" | "fast_if_known" | "key_points_only";
  avatar: "female" | "male";
}
/**
 * This interface was referenced by `Schemas`'s JSON-Schema
 * via the `definition` "PublicAssessment".
 */
export interface PublicAssessment {
  id: string;
  kind: "pre" | "post";
  language: string;
  questions: PublicQuestion[];
}
/**
 * This interface was referenced by `Schemas`'s JSON-Schema
 * via the `definition` "PublicQuestion".
 */
export interface PublicQuestion {
  id: string;
  stem: string;
  options: string[];
}
/**
 * This interface was referenced by `Schemas`'s JSON-Schema
 * via the `definition` "Results".
 */
export interface Results {
  topic: string;
  concepts: ConceptResult[];
}
/**
 * Bir ana kavramın ön ve son test puanı (P44; ölçülmediyse None).
 *
 * This interface was referenced by `Schemas`'s JSON-Schema
 * via the `definition` "ConceptResult".
 */
export interface ConceptResult {
  concept_id: string;
  name: string;
  pre: number | null;
  post: number | null;
}
/**
 * This interface was referenced by `Schemas`'s JSON-Schema
 * via the `definition` "SourceIndex".
 */
export interface SourceIndex {
  topic: string;
  language: string;
  mode: "A" | "B";
  /**
   * True ise içerik yalnızca verilen kaynaklara dayanır.
   */
  strict_sources: boolean;
  sources: Source[];
  chunks: Chunk[];
}
/**
 * This interface was referenced by `Schemas`'s JSON-Schema
 * via the `definition` "Source".
 */
export interface Source {
  id: string;
  kind: "pdf" | "slides" | "text" | "transcript" | "web";
  title: string;
  uri: string | null;
  accessed_at: string | null;
  /**
   * Mod B: agent bu kaynağı neden seçti (kısa not).
   */
  reason: string | null;
}
/**
 * This interface was referenced by `Schemas`'s JSON-Schema
 * via the `definition` "Chunk".
 */
export interface Chunk {
  id: string;
  source_id: string;
  order: number;
  text: string;
  page: number | null;
}
/**
 * This interface was referenced by `Schemas`'s JSON-Schema
 * via the `definition` "TopicKnowledge".
 */
export interface TopicKnowledge {
  topic: string;
  language: string;
  strict_sources: boolean;
  /**
   * Konu anlatımı; bütün kavramları adıyla anlatır.
   */
  text: string;
}
/**
 * This interface was referenced by `Schemas`'s JSON-Schema
 * via the `definition` "TopicSummary".
 */
export interface TopicSummary {
  id: string;
  ready: boolean;
  topic: string | null;
  mode: ("A" | "B") | null;
  /**
   * Ana kavramların adları, ders sırasıyla.
   */
  concepts: string[];
  sources: TopicSource[];
}
/**
 * Konunun dayandığı kaynak (konu hazır ekranında listelenir).
 *
 * This interface was referenced by `Schemas`'s JSON-Schema
 * via the `definition` "TopicSource".
 */
export interface TopicSource {
  title: string;
  /**
   * Web kaynağıysa adresi (Mod B).
   */
  uri: string | null;
}
