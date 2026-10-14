/** Backend istemcisi. Geliştirmede Vite `/api` isteklerini backend'e yönlendirir. */
import type { Segment } from "../types/generated/schemas";

export const API_BASE = "/api";

export interface JobRef {
  id: string;
  status: string;
}

export interface JobEventData {
  seq: number;
  type: "status" | "progress" | "segment_ready" | "done" | "error";
  message: string;
  data: Record<string, unknown>;
}

async function json<T>(resp: Response): Promise<T> {
  if (!resp.ok) throw new Error(`${resp.status} ${await resp.text()}`);
  return resp.json() as Promise<T>;
}

export function buildExampleLesson(): Promise<JobRef> {
  return fetch(`${API_BASE}/lessons/example`, { method: "POST" }).then((r) => json<JobRef>(r));
}

export function getSegment(lessonId: string, index: number): Promise<Segment> {
  return fetch(`${API_BASE}/lessons/${lessonId}/segments/${index}`).then((r) => json<Segment>(r));
}

export function assetUrl(lessonId: string, src: string): string {
  return `${API_BASE}/lessons/${lessonId}/${src}`;
}

/** İşin SSE akışını dinler. Tarayıcı bağlantı koparsa `Last-Event-ID` ile kendisi bağlanır.
 *  Dönen fonksiyon dinlemeyi bitirir. */
export function subscribeJob(jobId: string, onEvent: (e: JobEventData) => void): () => void {
  const source = new EventSource(`${API_BASE}/jobs/${jobId}/events`);
  const types: JobEventData["type"][] = ["status", "progress", "segment_ready", "done", "error"];
  for (const type of types) {
    source.addEventListener(type, (msg) => {
      const event = JSON.parse((msg as MessageEvent).data) as JobEventData;
      onEvent(event);
      if (type === "done" || type === "error") source.close();
    });
  }
  return () => source.close();
}
