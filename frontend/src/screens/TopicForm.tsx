import { useState } from "react";
import { createTopic, type TopicMode } from "../api/client";
import { Guide } from "../components/Guide/Guide";
import { t } from "../i18n";

const ACCEPT = ".pdf,.docx,.pptx,.txt,.md,.html,.htm,.vtt,.srt";
const MAX_TEXT_CHARS = 200_000;
const MAX_BYTES = 20 * 1024 * 1024;

/** Konu ve kaynak girişi. Mod A: dosya yükleme ve/veya metin yapıştırma. Mod B: yalnızca konu;
 *  kaynakları web araştırması bulur. İki mod ayrı kartlarda sunulur (docs/arayuz_tasarimi.md). */
export function TopicForm({ nickname, onCreated }: { nickname: string; onCreated: (jobId: string, topic: string, mode: TopicMode) => void }) {
  const [mode, setMode] = useState<TopicMode>("A");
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
      const job = mode === "B" ? await createTopic(topic.trim(), [], "", false, "B") : await createTopic(topic.trim(), files, text, strict);
      onCreated(job.id, topic.trim(), mode);
    } catch (err) {
      setError(t("error.generic", { message: String(err) }));
      setBusy(false);
    }
  };

  const hasSource = mode === "B" || files.length > 0 || text.trim().length > 0;

  return (
    <form className="card form" onSubmit={submit}>
      <Guide>
        <p>{t("topic.greet", { name: nickname })}</p>
      </Guide>

      <div className="mode-cards" role="radiogroup" aria-label={t("topic.mode")}>
        {(["A", "B"] as const).map((m) => (
          <button
            key={m}
            type="button"
            className={mode === m ? "mode-card selected" : "mode-card"}
            role="radio"
            aria-checked={mode === m}
            onClick={() => setMode(m)}
          >
            <strong>{t(m === "A" ? "topic.mode_a" : "topic.mode_b")}</strong>
            <span className="muted small">{t(m === "A" ? "topic.mode_a.desc" : "topic.mode_b.desc")}</span>
          </button>
        ))}
      </div>

      <label className="field">
        <span className="field-label">{t("topic.name")}</span>
        <input className="input" value={topic} maxLength={200} placeholder={t("topic.name.placeholder")} onChange={(e) => setTopic(e.target.value)} />
      </label>

      {mode === "A" ? (
        <>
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
        </>
      ) : (
        <p className="muted small">{t("topic.mode_b.hint")}</p>
      )}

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
