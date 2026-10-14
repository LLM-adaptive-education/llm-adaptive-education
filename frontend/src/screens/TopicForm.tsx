import { useState } from "react";
import { createTopic } from "../api/client";
import { t } from "../i18n";

const ACCEPT = ".pdf,.txt,.md,.vtt,.srt";

/** Konu oluşturma. Mod A (kaynak yükleme) çalışır; Mod B (yalnızca konu) Faz 2'nin sonunda. */
export function TopicForm({ onCreated }: { onCreated: (jobId: string) => void }) {
  const [topic, setTopic] = useState("");
  const [files, setFiles] = useState<File[]>([]);
  const [strict, setStrict] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);

  const submit = async (e: React.FormEvent) => {
    e.preventDefault();
    setBusy(true);
    setError(null);
    try {
      const job = await createTopic(topic.trim(), files, strict);
      onCreated(job.id);
    } catch (err) {
      setError(String(err));
      setBusy(false);
    }
  };

  return (
    <form className="card form" onSubmit={submit}>
      <h2>{t("topic.title")}</h2>
      <div className="tabs">
        <button type="button" className="tab selected">{t("topic.mode_a")}</button>
        <button type="button" className="tab" disabled>{t("topic.mode_b")}</button>
      </div>
      <label className="field">
        <span>{t("topic.name")}</span>
        <input value={topic} maxLength={200} placeholder={t("topic.name.placeholder")} onChange={(e) => setTopic(e.target.value)} />
      </label>
      <label className="field">
        <span>{t("topic.files")}</span>
        <input type="file" multiple accept={ACCEPT} onChange={(e) => setFiles(Array.from(e.target.files ?? []))} />
      </label>
      <label className="check">
        <input type="checkbox" checked={strict} onChange={(e) => setStrict(e.target.checked)} />
        {t("topic.strict")}
      </label>
      {error && <p role="alert" className="error">{t("error.generic", { message: error })}</p>}
      <button type="submit" className="primary" disabled={!topic.trim() || files.length === 0 || busy}>
        {t("topic.create")}
      </button>
    </form>
  );
}
