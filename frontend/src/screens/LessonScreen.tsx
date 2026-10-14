import { useCallback, useEffect, useState } from "react";
import { assetUrl, getSegment, subscribeJob } from "../api/client";
import { LessonPlayer } from "../components/LessonPlayer/LessonPlayer";
import { t } from "../i18n";
import type { Segment } from "../types/generated/schemas";

const PARAMS = new URLSearchParams(window.location.search);

/** Ders üretim işini dinler; hazır olan segmentleri oynatıcıya verir. 1. segment hazır
 *  olunca ders başlatılabilir (Mimari kararlar 5). */
export function LessonScreen({
  lessonId, onFinished, onError, autoStart = false,
}: { lessonId: string; onFinished: () => void; onError: (m: string) => void; autoStart?: boolean }) {
  const [total, setTotal] = useState(0);
  const [segments, setSegments] = useState<Segment[]>([]);

  useEffect(
    () =>
      subscribeJob(lessonId, (e) => {
        const n = Number(e.data.total_segments);
        if (n) setTotal(n);
        if (e.type === "segment_ready") {
          void getSegment(lessonId, Number(e.data.segment_index)).then((seg) =>
            setSegments((prev) =>
              prev.some((s) => s.order === seg.order) ? prev : [...prev, seg].sort((a, b) => a.order - b.order),
            ),
          );
        }
        if (e.type === "error") onError(e.message);
      }),
    [lessonId, onError],
  );

  // Oynatıcı segmentleri sırayla bekler; diziye yalnızca kesintisiz baştan gelenler verilir.
  const contiguous = segments.filter((s, i) => s.order === i);
  const resolveSrc = useCallback((src: string) => assetUrl(lessonId, src), [lessonId]);

  return (
    <>
      {contiguous.length === 0 && <p className="muted">{t("lesson.preparing")}</p>}
      {total > 0 && (
        <LessonPlayer
          totalSegments={total}
          segments={contiguous}
          resolveSrc={resolveSrc}
          onFinished={onFinished}
          autoStart={autoStart}
          fast={PARAMS.get("fast") === "1"}
        />
      )}
    </>
  );
}
