import { useEffect, useState } from "react";
import { buildExampleLesson } from "../api/client";
import { t } from "../i18n";
import { LessonScreen } from "./LessonScreen";

const AUTOPLAY = new URLSearchParams(window.location.search).get("autoplay") === "1";

/** Geliştirme sayfası (`?example=1`): elle yazılmış örnek dersi hazırlatıp oynatır.
 *  `&autoplay=1` kendiliğinden başlatır, `&fast=1` 10 kat hızlı oynatır. */
export function DevExample() {
  const [lessonId, setLessonId] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [requested, setRequested] = useState(false);

  const build = () => {
    setRequested(true);
    buildExampleLesson().then((job) => setLessonId(job.id), (e) => setError(String(e)));
  };
  useEffect(() => {
    if (AUTOPLAY) build();
    // eslint-disable-next-line react-hooks/exhaustive-deps -- yalnızca ilk açılışta
  }, []);

  return (
    <>
      {!requested && <button type="button" className="button primary" onClick={build}>{t("dev.buildExample")}</button>}
      {error && <p role="alert" className="notice">{t("error.generic", { message: error })}</p>}
      {lessonId && (
        <LessonScreen lessonId={lessonId} onFinished={() => {}} onError={setError} autoStart={AUTOPLAY} />
      )}
    </>
  );
}
