/** Backend istemcisi. Geliştirmede Vite, üretimde Caddy `/api` isteklerini backend'e yönlendirir. */
import type {
  Answer,
  BuiltLesson,
  JobEventOut,
  JobRef,
  LearnerProfile,
  LessonInfo,
  ProfileIn,
  PublicAssessment,
  Results,
  Segment,
  TopicSummary,
} from "../types/generated/schemas";

export const API_BASE = "/api";

async function json<T>(resp: Response): Promise<T> {
  if (!resp.ok) {
    let detail = await resp.text();
    try {
      const body = JSON.parse(detail) as { detail?: unknown };
      if (body.detail) detail = typeof body.detail === "string" ? body.detail : JSON.stringify(body.detail);
    } catch {
      /* düz metin hata */
    }
    throw new Error(detail || `${resp.status}`);
  }
  if (resp.status === 204) return undefined as T;
  return resp.json() as Promise<T>;
}

function post<T>(path: string, body: unknown): Promise<T> {
  return fetch(`${API_BASE}${path}`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
  }).then((r) => json<T>(r));
}

function get<T>(path: string): Promise<T> {
  return fetch(`${API_BASE}${path}`).then((r) => json<T>(r));
}

// --- Öğrenci -------------------------------------------------------------------------
export const createLearner = (profile: ProfileIn) => post<LearnerProfile>("/learners", profile);
export const getLearner = (id: string) => get<LearnerProfile>(`/learners/${id}`);

// --- Konu ----------------------------------------------------------------------------
export type TopicMode = "A" | "B";

/** Mod A: dosyalar ve/veya metin. Mod B: yalnızca konu; kaynakları web araştırması bulur. */
export function createTopic(topic: string, files: File[], text: string, strictSources: boolean, mode: TopicMode = "A"): Promise<JobRef> {
  const form = new FormData();
  form.append("topic", topic);
  form.append("mode", mode);
  form.append("strict_sources", String(strictSources));
  for (const f of files) form.append("files", f);
  if (text.trim()) form.append("text", text.trim());
  return fetch(`${API_BASE}/topics`, { method: "POST", body: form }).then((r) => json<JobRef>(r));
}
export const getTopic = (id: string) => get<TopicSummary>(`/topics/${id}`);
export const getPreTest = (topicId: string) => get<PublicAssessment>(`/topics/${topicId}/pre-test`);
export const getPostTest = (topicId: string) =>
  get<PublicAssessment>(`/topics/${topicId}/post-test`);
export const submitPreTest = (topicId: string, learnerId: string, answers: Answer[]) =>
  post<void>(`/topics/${topicId}/pre-test/answers`, { learner_id: learnerId, answers });
export const submitPostTest = (topicId: string, learnerId: string, answers: Answer[]) =>
  post<Results>(`/topics/${topicId}/post-test/answers`, { learner_id: learnerId, answers });

// --- Ders ----------------------------------------------------------------------------
export const createLesson = (topicId: string, learnerId: string) =>
  post<JobRef>("/lessons", { topic_id: topicId, learner_id: learnerId });
export const buildExampleLesson = () => post<JobRef>("/lessons/example", {});
export const getLesson = (id: string) => get<BuiltLesson>(`/lessons/${id}`);
export const getLessonInfo = (id: string) => get<LessonInfo>(`/lessons/${id}/info`);
export const getSegment = (lessonId: string, index: number) =>
  get<Segment>(`/lessons/${lessonId}/segments/${index}`);
export const assetUrl = (lessonId: string, src: string) => `${API_BASE}/lessons/${lessonId}/${src}`;

// --- İşler ---------------------------------------------------------------------------
/** İşin SSE akışını dinler. Bağlantı koparsa tarayıcı `Last-Event-ID` ile kendisi bağlanır.
 *  Dönen fonksiyon dinlemeyi bitirir. */
export function subscribeJob(jobId: string, onEvent: (e: JobEventOut) => void): () => void {
  const source = new EventSource(`${API_BASE}/jobs/${jobId}/events`);
  const types: JobEventOut["type"][] = ["status", "progress", "segment_ready", "done", "error"];
  for (const type of types) {
    source.addEventListener(type, (msg) => {
      onEvent(JSON.parse((msg as MessageEvent).data) as JobEventOut);
      if (type === "done" || type === "error") source.close();
    });
  }
  return () => source.close();
}
