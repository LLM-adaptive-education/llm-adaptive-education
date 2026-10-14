import { useCallback, useEffect, useState } from "react";
import { assetUrl, buildExampleLesson, getSegment, subscribeJob } from "./api/client";
import { LessonPlayer } from "./components/LessonPlayer/LessonPlayer";
import { t } from "./i18n";
import type { Segment } from "./types/generated/schemas";

// Geliştirme sayfası: örnek dersi backend'de segment segment hazırlatır ve hazır olan
// segmentleri oynatır. Gerçek akış (tanıma testi → konu → ön test → ders → son test)
// sonraki adımlarda bu sayfanın yerini alacak.
const EXAMPLE_SEGMENT_COUNT = 2;
const PARAMS = new URLSearchParams(window.location.search);
const AUTOPLAY = PARAMS.get("autoplay") === "1";
const FAST = PARAMS.get("fast") === "1";

export default function App() {
  const [lessonId, setLessonId] = useState<string | null>(null);
  const [segments, setSegments] = useState<Segment[]>([]);
  const [error, setError] = useState<string | null>(null);

  const build = async () => {
    setError(null);
    setSegments([]);
    try {
      const job = await buildExampleLesson();
      setLessonId(job.id);
      subscribeJob(job.id, (e) => {
        if (e.type === "segment_ready") {
          const index = Number(e.data.segment_index);
          void getSegment(job.id, index).then((seg) =>
            setSegments((prev) => [...prev, seg].sort((a, b) => a.order - b.order)),
          );
        }
        if (e.type === "error") setError(e.message);
      });
    } catch (err) {
      setError(String(err));
    }
  };

  useEffect(() => {
    if (AUTOPLAY) void build();
    // eslint-disable-next-line react-hooks/exhaustive-deps -- yalnızca ilk açılışta
  }, []);

  const resolveSrc = useCallback((src: string) => assetUrl(lessonId ?? "", src), [lessonId]);

  return (
    <main className="app">
      <h1>{t("app.title")}</h1>
      {!lessonId && <button onClick={build}>{t("dev.buildExample")}</button>}
      {lessonId && segments.length === 0 && <p>{t("dev.preparing")}</p>}
      {error && <p role="alert">{t("error.generic", { message: error })}</p>}
      {lessonId && (
        <LessonPlayer
          key={lessonId}
          totalSegments={EXAMPLE_SEGMENT_COUNT}
          segments={segments}
          resolveSrc={resolveSrc}
          autoStart={AUTOPLAY}
          fast={FAST}
        />
      )}
    </main>
  );
}
