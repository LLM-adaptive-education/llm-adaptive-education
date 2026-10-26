import { useEffect, useRef, useState } from "react";
import { Guide } from "../components/Guide/Guide";
import { t } from "../i18n";
import type { Answer, PublicAssessment } from "../types/generated/schemas";

const LETTERS = "ABCDEFGH";

/** Ön test ve son test: sorular tek tek gelir, cevap süresi ölçülür. Geri sayım yok; yalnızca
 *  "Soru 3/8" ilerlemesi. "Bilmiyorum" boş cevap olarak gider (`option_index: null`).
 *  Ön test sonucu öğrenciye gösterilmez (karar); cevaplar doğrudan gönderilir. */
export function TestRunner({
  test, nickname, onSubmit,
}: { test: PublicAssessment; nickname: string; onSubmit: (answers: Answer[]) => Promise<void> }) {
  const [started, setStarted] = useState(false);
  const [index, setIndex] = useState(0);
  const [answers, setAnswers] = useState<Answer[]>([]);
  const [chosen, setChosen] = useState<number | null | undefined>(undefined);
  const [busy, setBusy] = useState(false);
  const shownAt = useRef(0);

  useEffect(() => {
    shownAt.current = performance.now();
  }, [index, started]);

  const kind = test.kind;
  const total = test.questions.length;
  if (!started) {
    return (
      <div className="card">
        <Guide>
          <p>{t(`test.${kind}.title`, { name: nickname })}</p>
          <p>{t(`test.${kind}.intro`, { total })}</p>
        </Guide>
        <div className="actions">
          <span className="spacer" />
          <button type="button" className="button primary" onClick={() => setStarted(true)}>{t("test.start")}</button>
        </div>
      </div>
    );
  }

  const q = test.questions[index];
  const choose = (option: number | null, clickedAt: number) => {
    if (busy || chosen !== undefined) return;
    setChosen(option);
    const next = [
      ...answers,
      { question_id: q.id, option_index: option, response_ms: Math.round(clickedAt - shownAt.current) },
    ];
    setAnswers(next);
    // Seçim kısa bir an görünür; doğru/yanlış gösterilmez.
    window.setTimeout(() => {
      if (index + 1 < total) {
        setChosen(undefined);
        setIndex(index + 1);
      } else {
        setBusy(true);
        void onSubmit(next);
      }
    }, 250);
  };

  return (
    <div className="card question">
      <div className="progress-line">
        <span className="label">{t("test.question", { current: index + 1, total })}</span>
        <div className="bar"><div style={{ width: `${((index + 1) / total) * 100}%` }} /></div>
      </div>
      <h2 className="stem" key={q.id}>{q.stem}</h2>
      <div className="options">
        {q.options.map((text, i) => (
          <button
            type="button"
            key={`${q.id}-${i}`}
            className={chosen === i ? "option selected" : "option"}
            disabled={busy}
            onClick={(e) => choose(i, e.timeStamp)}
          >
            <span className="letter" aria-hidden>{LETTERS[i]}</span>
            <span>{text}</span>
          </button>
        ))}
      </div>
      <div className="actions">
        <button
          type="button"
          className={chosen === null ? "button link selected" : "button link"}
          disabled={busy}
          onClick={(e) => choose(null, e.timeStamp)}
        >
          {t("test.dont_know")}
        </button>
        {busy && <span className="muted small">{t("test.sending")}</span>}
      </div>
    </div>
  );
}
