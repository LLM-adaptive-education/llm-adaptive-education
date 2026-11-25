import { useState } from "react";
import { createTopic } from "../api/client";
import { Guide } from "../components/Guide/Guide";
import { t } from "../i18n";

const ACCEPT = ".pdf,.docx,.pptx,.txt,.md,.html,.htm,.vtt,.srt";
const MAX_TEXT_CHARS = 200_000;
const MAX_BYTES = 20 * 1024 * 1024;

/** Konu ve kaynak girişi. Mod A (kaynak yükleme) çalışır; Mod B (yalnızca konu) henüz yok ve
 *  kapalı gösterilir. İki mod ayrı kartlarda sunulur (docs/design.md). */
export function TopicForm({ nickname, onCreated }: { nickname: string; onCreated: (jobId: string, topic: string) => void }) {
  const [topic, setTopic] = useState("");
  const [files, setFiles] = useState<File[]>([]);
  const [text, setText] = useState("");
  const [strict, setStrict] = useState(false);
  const [dragging, setDragging] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);

  const add = (list: FileList | null) => {
    const picked = Array.from(list ?? []);
    const tooBig = picked.find((f) => f.size > MAX_BYTES);
    if (tooBig) setError(t("topic.too_big", { name: tooBig.name }));
    else setError(null);
    setFiles((prev) => [...prev, ...picked.filter((f) => f.size <= MAX_BYTES && !prev.some((p) => p.name === f.name))]);
  };

  const submit = async (e: React.FormEvent) => {
    e.preventDefault();
    setBusy(true);
    setError(null);
    try {
      const job = await createTopic(topic.trim(), files, text, strict);
      onCreated(job.id, topic.trim());
    } catch (err) {
      setError(t("error.generic", { message: String(err) }));
      setBusy(false);
    }
  };

  const hasSource = files.length > 0 || text.trim().length > 0;

  return (
    <form className="card form" onSubmit={submit}>
      <Guide>
        <p>{t("topic.greet", { name: nickname })}</p>
      </Guide>

      <div className="mode-cards" role="radiogroup" aria-label={t("topic.mode")}>
        <div className="mode-card selected" role="radio" aria-checked="true">
          <strong>{t("topic.mode_a")}</strong>
          <span className="muted small">{t("topic.mode_a.desc")}</span>
        </div>
        <div className="mode-card disabled" role="radio" aria-checked="false" aria-disabled="true">
          <strong>{t("topic.mode_b")} <span className="badge">{t("common.soon")}</span></strong>
          <span className="muted small">{t("topic.mode_b.desc")}</span>
        </div>
      </div>

      <label className="field">
        <span className="field-label">{t("topic.name")}</span>
        <input className="input" value={topic} maxLength={200} placeholder={t("topic.name.placeholder")} onChange={(e) => setTopic(e.target.value)} />
      </label>

      <div className="field">
        <span className="field-label">{t("topic.files")}</span>
        <label
          className={dragging ? "dropzone dragging" : "dropzone"}
          onDragOver={(e) => {
            e.preventDefault();
            setDragging(true);
          }}
          onDragLeave={() => setDragging(false)}
          onDrop={(e) => {
            e.preventDefault();
            setDragging(false);
            add(e.dataTransfer.files);
          }}
        >
          <input
            type="file"
            multiple
            accept={ACCEPT}
            className="visually-hidden"
            onChange={(e) => {
              add(e.target.files);
              e.target.value = "";
            }}
          />
          <span className="dropzone-title">{t("topic.drop")}</span>
          <span className="muted small">{t("topic.files.hint")}</span>
        </label>
        {files.length > 0 && (
          <ul className="file-list">
            {files.map((f) => (
              <li key={f.name}>
                <span>{f.name}</span>
                <span className="muted small">{formatSize(f.size)}</span>
                <button
                  type="button"
                  className="button link"
                  aria-label={t("topic.remove", { name: f.name })}
                  onClick={() => setFiles((prev) => prev.filter((p) => p !== f))}
                >
                  {t("common.remove")}
                </button>
              </li>
            ))}
          </ul>
        )}
      </div>

      <label className="field">
        <span className="field-label">{t("topic.text")}</span>
        <textarea
          className="input textarea"
          rows={5}
          value={text}
          maxLength={MAX_TEXT_CHARS}
          placeholder={t("topic.text.placeholder")}
          onChange={(e) => setText(e.target.value)}
        />
      </label>

      <label className="toggle-row">
        <input type="checkbox" checked={strict} onChange={(e) => setStrict(e.target.checked)} />
        <span>
          <strong>{t("topic.strict")}</strong>
          <span className="muted small">{t(strict ? "topic.strict.on" : "topic.strict.off")}</span>
        </span>
      </label>

      {error && <p role="alert" className="notice">{error}</p>}

      <div className="actions">
        <span className="muted small">{!hasSource ? t("topic.need_files") : ""}</span>
        <button type="submit" className="button primary" disabled={!topic.trim() || !hasSource || busy}>
          {t("topic.create")}
        </button>
      </div>
    </form>
  );
}

function formatSize(bytes: number): string {
  return bytes < 1024 * 1024 ? `${Math.max(1, Math.round(bytes / 1024))} KB` : `${(bytes / 1024 / 1024).toFixed(1)} MB`;
}
