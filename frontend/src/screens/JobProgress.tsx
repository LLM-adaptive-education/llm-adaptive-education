import { useEffect, useState } from "react";
import { subscribeJob } from "../api/client";
import { t } from "../i18n";
import type { JobEventOut } from "../types/generated/schemas";

/** Bir arka plan işinin ilerlemesini SSE ile gösterir (ör. konu hazırlığı). */
export function JobProgress({
  jobId, title, onDone, onError,
}: { jobId: string; title: string; onDone: () => void; onError: (message: string) => void }) {
  const [messages, setMessages] = useState<string[]>([]);

  useEffect(
    () =>
      subscribeJob(jobId, (e: JobEventOut) => {
        if (e.type === "progress") setMessages((m) => [...m, e.message]);
        if (e.type === "done") onDone();
        if (e.type === "error") onError(e.message);
      }),
    [jobId, onDone, onError],
  );

  return (
    <div className="card">
      <h2>{title}</h2>
      <div className="spinner" aria-hidden />
      <ul className="steps">
        {messages.map((m, i) => (
          <li key={i} className={i === messages.length - 1 ? "current" : "done"}>{m}</li>
        ))}
        {messages.length === 0 && <li className="current">{t("common.loading")}</li>}
      </ul>
    </div>
  );
}
