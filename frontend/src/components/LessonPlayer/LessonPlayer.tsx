import { type ReactNode, useCallback, useEffect, useRef, useState } from "react";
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
  /** Segmentlerin kavram adları (planlayıcıdan); yoksa segmentin ilk başlığı kullanılır. */
  segmentTitles?: string[];
  resolveSrc: (src: string) => string;
  /** İlk segment hazır olana kadar başlangıç panelinde gösterilir (ör. avatar sohbeti). */
  waiting?: ReactNode;
  onFinished?: () => void;
  /** İlk segment gelince kendiliğinden başlat (geliştirme sayfası, `?autoplay=1`). */
  autoStart?: boolean;
  /** Ses yerine zamanlayıcıyla 10 kat hızlı oynat (geliştirme, `?fast=1`). */
  fast?: boolean;
}

const SUBTITLE_KEY = "proje_a.subtitles";

function storedSubtitles(): boolean {
  try {
    return localStorage.getItem(SUBTITLE_KEY) === "on";
  } catch {
    return false;
  }
}

const PauseIcon = () => (
  <svg width="14" height="14" viewBox="0 0 14 14" aria-hidden><rect x="2" y="1" width="3.5" height="12" rx="1" fill="currentColor" /><rect x="8.5" y="1" width="3.5" height="12" rx="1" fill="currentColor" /></svg>
);
const PlayIcon = () => (
  <svg width="14" height="14" viewBox="0 0 14 14" aria-hidden><path d="M3 1.5v11a1 1 0 0 0 1.5.86l9-5.5a1 1 0 0 0 0-1.72l-9-5.5A1 1 0 0 0 3 1.5Z" fill="currentColor" /></svg>
);

function firstTitle(segment: Segment | undefined): string {
  const obj = segment?.scenes[0]?.initial.find((o) => o.region === "title");
  return obj && obj.type === "text" ? obj.text : "";
}

export function LessonPlayer({
  totalSegments,
  segments,
  segmentTitles = [],
  resolveSrc,
  waiting,
  onFinished,
  autoStart = false,
  fast = false,
}: Props) {
  const [state, setState] = useState<EngineState | null>(null);
  const [engine, setEngine] = useState<LessonEngine | null>(null);
  // Altyazı varsayılan kapalı (redundancy ilkesi); erişilebilirlik için açılabilir.
  const [subtitles, setSubtitles] = useState(storedSubtitles);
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
  useEffect(() => {
    try {
      localStorage.setItem(SUBTITLE_KEY, subtitles ? "on" : "off");
    } catch {
      /* gizli pencere vb. */
    }
  }, [subtitles]);

  const getLevel = useCallback(() => engine?.audioLevel() ?? null, [engine]);
  const status = state?.status ?? "idle";
  const start = useCallback(
    () => void engine?.start().then(() => onFinished?.()),
    [engine, onFinished],
  );
  useEffect(() => {
    if (autoStart && engine && segments.length > 0) start();
  }, [autoStart, engine, segments.length, start]);

  const titleOf = (i: number) => segmentTitles[i] || firstTitle(segments[i]) || "";
  const current = Math.min(state?.segmentIndex ?? 0, Math.max(0, totalSegments - 1));

  return (
    <div className="player">
      <div className="player-head">
        <span className="segment-label">
          {t("player.segment", { current: current + 1, total: totalSegments })}
          {titleOf(current) && <strong>: {titleOf(current)}</strong>}
        </span>
        <ol className="segment-dots" aria-hidden>
          {Array.from({ length: totalSegments }, (_, i) => (
            <li key={i} className={i < current || status === "finished" ? "done" : i === current && status !== "idle" ? "current" : ""} />
          ))}
        </ol>
      </div>

      <div className="stage-wrap">
        {state && <Stage state={state} resolveSrc={resolveSrc} getLevel={getLevel} />}
        {status === "idle" && (
          <div className="stage-overlay">
            <div className="overlay-panel">
              <h2>{t("player.outline")}</h2>
              <ol className="outline">
                {Array.from({ length: totalSegments }, (_, i) => (
                  <li key={i}>{titleOf(i) || t("player.preparing_title")}</li>
                ))}
              </ol>
              {segments.length === 0 && waiting && <div className="overlay-waiting">{waiting}</div>}
              <button type="button" className="button primary" onClick={start} disabled={segments.length === 0}>
                {segments.length === 0 ? t("player.first_preparing") : t("player.play")}
              </button>
            </div>
          </div>
        )}
        {status === "waiting" && <div className="stage-overlay soft"><p>{t("player.waiting")}</p></div>}
        {status === "finished" && <div className="stage-overlay soft"><p>{t("player.finished")}</p></div>}
      </div>

      {subtitles && <Subtitle text={state?.subtitle ?? ""} wordIndex={state?.wordIndex ?? -1} />}

      <div className="controls">
        {status === "playing" && (
          <button type="button" className="button primary" onClick={() => engine?.pause()}>
            <PauseIcon /> {t("player.pause")}
          </button>
        )}
        {status === "paused" && (
          <button type="button" className="button primary" onClick={() => engine?.resume()}>
            <PlayIcon /> {t("player.resume")}
          </button>
        )}
        <span className="spacer" />
        <button
          type="button"
          className={subtitles ? "button secondary toggled" : "button secondary"}
          aria-pressed={subtitles}
          onClick={() => setSubtitles((s) => !s)}
        >
          {t("player.subtitles")}
        </button>
      </div>
    </div>
  );
}
