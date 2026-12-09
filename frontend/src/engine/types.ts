import type {
  ImageObject,
  LatexObject,
  Scene,
  Segment,
  Step,
  TextObject,
} from "../types/generated/schemas";

export type SceneObject = TextObject | LatexObject | ImageObject;
export type Emphasis = NonNullable<Step["emphasis"]>;
export type SceneKind = Scene["kind"];
export type { Scene, Segment, Step };

/** Sesi çalan dış bağımlılık. Tarayıcıda HTMLAudioElement, testlerde sahte port. */
export interface AudioPort {
  /** Sesi çalar; çalarken `onTime` ile geçen süreyi (ms) bildirir; bitince çözülür. */
  play(src: string, durationMs: number, onTime: (ms: number) => void): Promise<void>;
  pause(): void;
  resume(): void;
  stop(): void;
  /** Çalan sesin anlık şiddeti (0–1); ölçülemiyorsa yoktur ya da null döner. Avatarın ağzını
   *  gerçek sese göre açmak için (tahmini viseme zamanlamaları sesle tam örtüşmeyebilir). */
  level?(): number | null;
}

export type EngineStatus = "idle" | "playing" | "paused" | "waiting" | "finished";

export interface ObjectView {
  object: SceneObject;
  emphasis: Emphasis | null;
  /** fadeOut sırasında true; adım bitince nesne kaldırılır. */
  leaving: boolean;
}

export interface EngineState {
  status: EngineStatus;
  segmentIndex: number;
  totalSegments: number;
  sceneId: string | null;
  kind: SceneKind | null;
  objects: ObjectView[];
  /** Şu an seslendirilen metin (altyazı). */
  subtitle: string;
  /** Altyazıda vurgulanacak kelimenin sırası; yoksa -1. */
  wordIndex: number;
  /** Avatarın ağız şekli (normalize viseme etiketi). */
  viseme: string;
}
