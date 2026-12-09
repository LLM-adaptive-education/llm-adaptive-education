/**
 * Framework'ten bağımsız ders motoru.
 *
 * - Segmentler hazır oldukça `addSegment` ile eklenir; sıradaki segment yoksa motor
 *   "waiting" durumunda bekler (Mimari kararlar 5: 1. segment hazır olunca ders başlar).
 * - Sahne = {kind, initial, steps}: `initial` birlikte görünür, adımlar sırayla oynar;
 *   her adım bir öncekinin konuşması bitince başlar (mutlak zaman yok).
 * - `create` kalıcıdır, `highlight` geçicidir (adım bitince söner), `fadeOut` nesneyi kaldırır.
 * - Öğrencinin kontrolleri yalnızca durdur/devam (karar); geri sarma ve hız ayarı yok.
 * - Ses bir `AudioPort` üzerinden çalınır; kelime ve viseme zamanlamaları altyazıyı ve avatarı sürer.
 */
import type {
  AudioPort,
  EngineState,
  ObjectView,
  Scene,
  Segment,
  Step,
} from "./types";

/** Seslendirmesiz adımların (ör. yalnızca görsel oluşturma) bekleme süresi. */
export const SILENT_STEP_MS = 600;

type Listener = (state: EngineState) => void;

export class LessonEngine {
  private segments: (Segment | undefined)[] = [];
  private total = 0;
  private state: EngineState;
  private paused = false;
  private resumeWaiters: (() => void)[] = [];
  private segmentWaiters: (() => void)[] = [];
  private started = false;
  private stopped = false;
  private readonly audio: AudioPort;
  private readonly listener: Listener;
  private readonly resolveSrc: (src: string) => string;

  constructor(
    audio: AudioPort,
    listener: Listener,
    resolveSrc: (src: string) => string = (s) => s,
  ) {
    this.audio = audio;
    this.listener = listener;
    this.resolveSrc = resolveSrc;
    this.state = {
      status: "idle",
      segmentIndex: 0,
      totalSegments: 0,
      sceneId: null,
      kind: null,
      objects: [],
      subtitle: "",
      wordIndex: -1,
      viseme: "rest",
    };
  }

  getState(): EngineState {
    return this.state;
  }

  setTotalSegments(n: number): void {
    this.total = n;
    this.update({ totalSegments: n });
  }

  addSegment(segment: Segment): void {
    this.segments[segment.order] = segment;
    this.segmentWaiters.splice(0).forEach((w) => w());
  }

  /** Dersi baştan sona oynatır; ders bitince çözülür. */
  async start(): Promise<void> {
    if (this.started) return;
    this.started = true;
    for (let i = 0; i < this.total && !this.stopped; i++) {
      const segment = await this.waitForSegment(i);
      this.update({ segmentIndex: i });
      for (const scene of segment.scenes) {
        if (this.stopped) return;
        await this.playScene(scene);
      }
    }
    if (!this.stopped) this.update({ status: "finished", subtitle: "", viseme: "rest" });
  }

  pause(): void {
    if (this.state.status !== "playing") return;
    this.paused = true;
    this.audio.pause();
    this.update({ status: "paused" });
  }

  resume(): void {
    if (!this.paused) return;
    this.paused = false;
    this.audio.resume();
    this.update({ status: "playing" });
    this.resumeWaiters.splice(0).forEach((w) => w());
  }

  /** Çalan sesin anlık şiddeti (0–1); ses portu ölçemiyorsa null. Durum olayı üretmez: avatar
   *  her karede kendisi okur (saniyede 60 kez React güncellemesi olmasın diye). */
  audioLevel(): number | null {
    if (this.state.status !== "playing") return 0;
    return this.audio.level?.() ?? null;
  }

  /** Motoru kalıcı olarak durdurur (bileşen kaldırılırken). */
  stop(): void {
    this.stopped = true;
    this.audio.stop();
    this.segmentWaiters.splice(0).forEach((w) => w());
    this.resumeWaiters.splice(0).forEach((w) => w());
  }

  private async waitForSegment(i: number): Promise<Segment> {
    while (!this.segments[i] && !this.stopped) {
      this.update({ status: "waiting" });
      await new Promise<void>((r) => this.segmentWaiters.push(r));
    }
    if (!this.paused) this.update({ status: "playing" });
    return this.segments[i] as Segment;
  }

  private async playScene(scene: Scene): Promise<void> {
    this.update({
      sceneId: scene.id,
      kind: scene.kind,
      objects: scene.initial.map((object) => ({ object, emphasis: null, leaving: false })),
      subtitle: "",
      wordIndex: -1,
    });
    for (const step of scene.steps) {
      if (this.stopped) return;
      await this.untilResumed();
      this.applyStep(step);
      await this.speak(step);
      this.finishStep();
    }
  }

  private applyStep(step: Step): void {
    const objects = [...this.state.objects];
    if (step.action === "create" && step.object) {
      objects.push({ object: step.object, emphasis: null, leaving: false });
    } else if (step.target) {
      const i = objects.findIndex((v) => v.object.id === step.target);
      if (i >= 0) {
        objects[i] =
          step.action === "highlight"
            ? { ...objects[i], emphasis: step.emphasis ?? "focus" }
            : { ...objects[i], leaving: true };
      }
    }
    this.update({ objects, subtitle: step.say?.spoken ?? "", wordIndex: -1 });
  }

  private finishStep(): void {
    const objects: ObjectView[] = this.state.objects
      .filter((v) => !v.leaving)
      .map((v) => (v.emphasis ? { ...v, emphasis: null } : v));
    this.update({ objects, viseme: "rest", wordIndex: -1 });
  }

  private async speak(step: Step): Promise<void> {
    const audio = step.audio;
    if (!audio) {
      await this.sleep(SILENT_STEP_MS);
      return;
    }
    const { words, visemes } = audio;
    await this.audio.play(this.resolveSrc(audio.src), audio.duration_ms, (ms) => {
      const wordIndex = lastIndexAtOrBefore(words, (w) => w.start_ms, ms);
      const v = lastIndexAtOrBefore(visemes, (e) => e.start_ms, ms);
      const viseme = v >= 0 ? visemes[v].viseme : "rest";
      if (wordIndex !== this.state.wordIndex || viseme !== this.state.viseme) {
        this.update({ wordIndex, viseme });
      }
    });
  }

  private async untilResumed(): Promise<void> {
    while (this.paused && !this.stopped) {
      await new Promise<void>((r) => this.resumeWaiters.push(r));
    }
  }

  private sleep(ms: number): Promise<void> {
    return new Promise((r) => setTimeout(r, ms));
  }

  private update(patch: Partial<EngineState>): void {
    this.state = { ...this.state, ...patch };
    this.listener(this.state);
  }
}

/** Sıralı listede `at(item) <= t` olan son öğenin sırası; yoksa -1. */
export function lastIndexAtOrBefore<T>(items: T[], at: (item: T) => number, t: number): number {
  let lo = 0;
  let hi = items.length - 1;
  let found = -1;
  while (lo <= hi) {
    const mid = (lo + hi) >> 1;
    if (at(items[mid]) <= t) {
      found = mid;
      lo = mid + 1;
    } else {
      hi = mid - 1;
    }
  }
  return found;
}
