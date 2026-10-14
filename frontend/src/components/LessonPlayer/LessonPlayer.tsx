import { useCallback, useEffect, useRef, useState } from "react";
import { BrowserAudioPort } from "../../engine/browserAudio";
import { LessonEngine } from "../../engine/LessonEngine";
import { TimerAudioPort } from "../../engine/timerAudio";
import type { EngineState, Segment } from "../../engine/types";
import { t } from "../../i18n";
import { Stage } from "./Stage";
import { Subtitle } from "./Subtitle";
import "./LessonPlayer.css";

interface Props {
  totalSegments: number;
  /** Hazır olan segmentler; yeni segment geldikçe dizi büyür. */
  segments: Segment[];
  resolveSrc: (src: string) => string;
  onFinished?: () => void;
  /** İlk segment gelince kendiliğinden başlat (geliştirme sayfası, `?autoplay=1`). */
  autoStart?: boolean;
  /** Ses yerine zamanlayıcıyla 10 kat hızlı oynat (geliştirme, `?fast=1`). */
  fast?: boolean;
}

export function LessonPlayer({
  totalSegments,
  segments,
  resolveSrc,
  onFinished,
  autoStart = false,
  fast = false,
}: Props) {
  const [state, setState] = useState<EngineState | null>(null);
  const [engine, setEngine] = useState<LessonEngine | null>(null);
  const added = useRef(0);

  // Motor efekt içinde oluşturulur: StrictMode efektleri iki kez çalıştırıp arada temizlediğinde
  // durdurulan motor yeniden kullanılmaz, yerine yenisi kurulur.
  useEffect(() => {
    const audio = fast ? new TimerAudioPort() : new BrowserAudioPort();
    const e = new LessonEngine(audio, setState, resolveSrc);
    added.current = 0;
    // Motor dış bir sistem; efekt içinde kurulması StrictMode'da durdurulmuş motorun
    // yeniden kullanılmasını önler (bilinçli setState).
    // oxlint-disable-next-line react/set-state-in-effect
    setEngine(e);
    return () => e.stop();
  }, [resolveSrc, fast]);
  useEffect(() => engine?.setTotalSegments(totalSegments), [engine, totalSegments]);
  useEffect(() => {
    if (!engine) return;
    for (; added.current < segments.length; added.current++) {
      engine.addSegment(segments[added.current]);
    }
  }, [engine, segments]);

  const status = state?.status ?? "idle";
  const start = useCallback(
    () => void engine?.start().then(() => onFinished?.()),
    [engine, onFinished],
  );
  useEffect(() => {
    if (autoStart && engine && segments.length > 0) start();
  }, [autoStart, engine, segments.length, start]);

  return (
    <div className="player">
      {state && <Stage state={state} resolveSrc={resolveSrc} />}
      {status === "waiting" && <div className="player-notice">{t("player.waiting")}</div>}
      {status === "finished" && <div className="player-notice">{t("player.finished")}</div>}
      <Subtitle text={state?.subtitle ?? ""} wordIndex={state?.wordIndex ?? -1} />
      <div className="controls">
        {status === "idle" && (
          <button onClick={start} disabled={segments.length === 0}>
            {t("player.play")}
          </button>
        )}
        {status === "playing" && <button onClick={() => engine?.pause()}>{t("player.pause")}</button>}
        {status === "paused" && <button onClick={() => engine?.resume()}>{t("player.resume")}</button>}
        {state && totalSegments > 0 && (
          <span className="progress">
            {t("player.segment", {
              current: Math.min(state.segmentIndex + 1, totalSegments),
              total: totalSegments,
            })}
          </span>
        )}
      </div>
    </div>
  );
}
