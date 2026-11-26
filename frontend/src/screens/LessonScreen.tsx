import { useCallback, useEffect, useMemo, useState } from "react";
import { assetUrl, getLessonInfo, getSegment, subscribeJob } from "../api/client";
import { WaitingGuide } from "../components/Guide/WaitingGuide";
import { LessonPlayer } from "../components/LessonPlayer/LessonPlayer";
import type { LearnerProfile, Segment } from "../types/generated/schemas";
import { waitingLines } from "./waiting";

const PARAMS = new URLSearchParams(window.location.search);

/** Ders üretim işini dinler; hazır olan segmentleri oynatıcıya verir. 1. segment hazır
 *  olunca ders başlatılabilir (Mimari kararlar 5). Ders planlanınca konu başlıkları
 *  gösterilir (docs/arayuz_tasarimi.md: ders hazırlığı kısa tutulur). */
export function LessonScreen({
  lessonId, learner = null, onFinished, onError, autoStart = false,
}: {
  lessonId: string;
  learner?: LearnerProfile | null;
  onFinished: () => void;
  onError: (m: string) => void;
  autoStart?: boolean;
}) {
  const [total, setTotal] = useState(0);
  const [titles, setTitles] = useState<string[]>([]);
  const [segments, setSegments] = useState<Segment[]>([]);
  const lines = useMemo(() => waitingLines("lesson", learner), [learner]);

  useEffect(
    () =>
      subscribeJob(lessonId, (e) => {
        const n = Number(e.data.total_segments);
        if (n) setTotal(n);
        if (e.data.stage === "plan") {
          getLessonInfo(lessonId).then((info) => setTitles(info.segment_titles ?? []), () => {});
        }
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

  if (total === 0) {
    return (
      <div className="card">
        <WaitingGuide lines={lines} />
      </div>
    );
  }
  return (
    <LessonPlayer
      totalSegments={total}
      segments={contiguous}
      segmentTitles={titles}
      waiting={<WaitingGuide lines={lines} />}
      resolveSrc={resolveSrc}
      onFinished={onFinished}
      autoStart={autoStart}
      fast={PARAMS.get("fast") === "1"}
    />
  );
}
