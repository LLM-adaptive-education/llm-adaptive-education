import { useCallback, useEffect, useState } from "react";
import { assetUrl, getLesson, getLessonInfo } from "../api/client";
import { LessonPlayer } from "../components/LessonPlayer/LessonPlayer";
import { t } from "../i18n";
import type { Segment } from "../types/generated/schemas";

const PARAMS = new URLSearchParams(window.location.search);

/** Geliştirme sayfası (`?lesson=<id>`): `runs/<id>/` altında hazır olan dersi (built_lesson)
 *  iş kuyruğundan bağımsız oynatır; betiklerle üretilen dersleri incelemek için.
 *  `&autoplay=1` kendiliğinden başlatır, `&fast=1` 10 kat hızlı oynatır. */
export function DevLesson({ lessonId }: { lessonId: string }) {
  const [segments, setSegments] = useState<Segment[] | null>(null);
  const [titles, setTitles] = useState<string[]>([]);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    getLesson(lessonId).then((l) => setSegments(l.segments), (e) => setError(String(e)));
    getLessonInfo(lessonId).then((i) => setTitles(i.segment_titles ?? []), () => {});
  }, [lessonId]);
  const resolveSrc = useCallback((src: string) => assetUrl(lessonId, src), [lessonId]);

  if (error) return <p role="alert" className="notice">{t("error.generic", { message: error })}</p>;
  if (!segments) return <p className="muted">{t("dev.preparing")}</p>;
  return (
    <LessonPlayer
      totalSegments={segments.length}
      segments={segments}
      segmentTitles={titles}
      resolveSrc={resolveSrc}
      onFinished={() => {}}
      autoStart={PARAMS.get("autoplay") === "1"}
      fast={PARAMS.get("fast") === "1"}
    />
  );
}
