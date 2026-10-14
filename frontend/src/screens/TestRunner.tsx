import { useEffect, useRef, useState } from "react";
import { t } from "../i18n";
import type { Answer, PublicAssessment } from "../types/generated/schemas";

/** Ön test ve son test ekranı: sorular tek tek gelir, cevap süresi ölçülür.
 *  Ön test sonucu öğrenciye gösterilmez (karar); cevaplar doğrudan gönderilir. */
export function TestRunner({
  test, onSubmit,
}: { test: PublicAssessment; onSubmit: (answers: Answer[]) => Promise<void> }) {
  const [started, setStarted] = useState(false);
  const [index, setIndex] = useState(0);
  const [answers, setAnswers] = useState<Answer[]>([]);
  const [busy, setBusy] = useState(false);
  const shownAt = useRef(0);

  useEffect(() => {
    shownAt.current = performance.now();
  }, [index, started]);

  const kind = test.kind;
  if (!started) {
    return (
      <div className="card">
        <h2>{t(`test.${kind}.title`)}</h2>
        <p className="muted">
          {t(`test.${kind}.intro`, { minutes: Math.max(1, Math.round(test.total_seconds / 60)) })}
        </p>
        <button className="primary" onClick={() => setStarted(true)}>{t("test.start")}</button>
      </div>
    );
  }

  const q = test.questions[index];
  const choose = async (option: number, clickedAt: number) => {
    if (busy) return;
    const next = [
      ...answers,
      { question_id: q.id, option_index: option, response_ms: Math.round(clickedAt - shownAt.current) },
    ];
    setAnswers(next);
    if (index + 1 < test.questions.length) {
      setIndex(index + 1);
    } else {
      setBusy(true);
      await onSubmit(next);
    }
  };

  return (
    <div className="card question">
      <p className="muted">{t("test.question", { current: index + 1, total: test.questions.length })}</p>
      <div className="progress-bar"><div style={{ width: `${(index / test.questions.length) * 100}%` }} /></div>
      <h2>{q.stem}</h2>
      <div className="options">
        {q.options.map((text, i) => (
          <button key={i} className="option" disabled={busy} onClick={(e) => void choose(i, e.timeStamp)}>{text}</button>
        ))}
      </div>
    </div>
  );
}
