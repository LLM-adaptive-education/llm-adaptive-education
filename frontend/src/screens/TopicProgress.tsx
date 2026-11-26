import { useEffect, useMemo, useState } from "react";
import { getTopic, subscribeJob, type TopicMode } from "../api/client";
import { Guide } from "../components/Guide/Guide";
import { WaitingGuide } from "../components/Guide/WaitingGuide";
import { t } from "../i18n";
import type { JobEventOut, LearnerProfile, TopicSummary } from "../types/generated/schemas";
import { waitingLines } from "./waiting";

/** Konu hazırlığı. Beklerken avatar sohbet eder ve isteğe bağlı bir ısınma sorusu sorar
 *  (amaç kullanıcıyı sıkmamak). Hazır olunca bulunan kavramlar ekrana tek tek düşer
 *  (docs/arayuz_tasarimi.md: pre-training). Mod B'de web'de bulunan kaynaklar da listelenir. */
export function TopicProgress({
  topicId, topic, mode, learner, onReady, onError,
}: {
  topicId: string;
  topic: string;
  mode: TopicMode;
  learner: LearnerProfile | null;
  onReady: () => void;
  onError: (message: string) => void;
}) {
  const [summary, setSummary] = useState<TopicSummary | null>(null);
  const lines = useMemo(() => waitingLines("topic", learner, mode), [learner, mode]);

  useEffect(
    () =>
      subscribeJob(topicId, (e: JobEventOut) => {
        if (e.type === "done") getTopic(topicId).then(setSummary, (err) => onError(String(err)));
        if (e.type === "error") onError(e.message);
      }),
    [topicId, onError],
  );

  if (summary) {
    const concepts = summary.concepts ?? [];
    const webSources = summary.mode === "B" ? (summary.sources ?? []) : [];
    return (
      <div className="card">
        <Guide>
          <p>{t("topic.ready", { count: concepts.length })}</p>
        </Guide>
        <ul className="concept-list">
          {concepts.map((c, i) => (
            <li key={c} style={{ animationDelay: `${i * 140}ms` }}>{c}</li>
          ))}
        </ul>
        {webSources.length > 0 && (
          <div className="source-list">
            <span className="field-label">{t("topic.web_sources", { count: webSources.length })}</span>
            <ul>
              {webSources.map((s) => (
                <li key={s.uri ?? s.title}>
                  {s.uri ? <a href={s.uri} target="_blank" rel="noreferrer noopener">{s.title}</a> : s.title}
                  {s.uri && <span className="muted small"> · {hostOf(s.uri)}</span>}
                </li>
              ))}
            </ul>
          </div>
        )}
        <div className="actions">
          <span className="muted small">{t("topic.ready.next")}</span>
          <button type="button" className="button primary" onClick={onReady}>{t("topic.to_pretest")}</button>
        </div>
      </div>
    );
  }

  return (
    <div className="card">
      <WaitingGuide lines={lines} />
      <div className="typing" aria-label={t("topic.preparing")} role="status">
        <span /><span /><span />
      </div>
      {topic && <WarmupQuestion topic={topic} />}
    </div>
  );
}

function hostOf(uri: string): string {
  try {
    return new URL(uri).hostname.replace(/^www\./, "");
  } catch {
    return uri;
  }
}

/** İsteğe bağlı ısınma sorusu: cevap kaydedilmez, yalnızca konuya zihnen hazırlar. */
function WarmupQuestion({ topic }: { topic: string }) {
  const [text, setText] = useState("");
  const [sent, setSent] = useState(false);

  if (sent) {
    return (
      <div className="warmup">
        <p className="warmup-answer">{text}</p>
        <Guide><p>{t("wait.warmup.reply")}</p></Guide>
      </div>
    );
  }
  return (
    <form
      className="warmup"
      onSubmit={(e) => {
        e.preventDefault();
        if (text.trim()) setSent(true);
      }}
    >
      <span className="field-label">{t("wait.warmup.question", { topic })}</span>
      <div className="warmup-row">
        <input
          className="input"
          value={text}
          maxLength={300}
          aria-label={t("wait.warmup.label")}
          placeholder={t("wait.warmup.placeholder")}
          onChange={(e) => setText(e.target.value)}
        />
        <button type="submit" className="button secondary" disabled={!text.trim()}>{t("wait.warmup.send")}</button>
      </div>
    </form>
  );
}
