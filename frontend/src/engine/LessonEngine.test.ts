import { describe, expect, it } from "vitest";
import builtLesson from "../../../shared/examples/built_lesson.example.json";
import type { BuiltLesson } from "../types/generated/schemas";
import { LessonEngine, lastIndexAtOrBefore } from "./LessonEngine";
import type { AudioPort, EngineState } from "./types";

const lesson = builtLesson as unknown as BuiltLesson;

/** Gerçek ses olmadan anında biten port; her çalmada başta, ortada ve sonda zaman bildirir. */
class FakeAudio implements AudioPort {
  played: string[] = [];
  gate: Promise<void> | null = null;
  async play(src: string, durationMs: number, onTime: (ms: number) => void) {
    this.played.push(src);
    onTime(0);
    if (this.gate) await this.gate;
    onTime(durationMs / 2);
    onTime(durationMs);
  }
  pause() {}
  resume() {}
  stop() {}
}

function setup() {
  const audio = new FakeAudio();
  const states: EngineState[] = [];
  const engine = new LessonEngine(audio, (s) => states.push(s), (src) => `/api/${src}`);
  engine.setTotalSegments(lesson.segments.length);
  return { audio, states, engine };
}

const spokenSteps = lesson.segments.flatMap((s) =>
  s.scenes.flatMap((sc) => sc.steps.filter((st) => st.audio)),
);

describe("LessonEngine", () => {
  it("bütün dersi sırayla oynatır", async () => {
    const { audio, states, engine } = setup();
    lesson.segments.forEach((s) => engine.addSegment(s));
    await engine.start();
    expect(audio.played).toEqual(spokenSteps.map((s) => `/api/${s.audio!.src}`));
    expect(states.at(-1)!.status).toBe("finished");
    const scenes = [...new Set(states.map((s) => s.sceneId).filter(Boolean))];
    expect(scenes).toEqual(lesson.segments.flatMap((s) => s.scenes.map((sc) => sc.id)));
  });

  it("highlight geçicidir, create kalıcıdır", async () => {
    const { states, engine } = setup();
    lesson.segments.forEach((s) => engine.addSegment(s));
    await engine.start();
    const during = states.find((s) => s.objects.some((o) => o.object.id === "sonuc" && o.emphasis));
    expect(during?.objects.find((o) => o.object.id === "sonuc")?.emphasis).toBe("correct");
    const lastOfScene = [...states].reverse().find((s) => s.sceneId === "sc_01_b")!;
    expect(lastOfScene.objects.map((o) => o.object.id)).toContain("a1");
    expect(lastOfScene.objects.every((o) => o.emphasis === null)).toBe(true);
  });

  it("sıradaki segment hazır değilse bekler, gelince devam eder", async () => {
    const { audio, states, engine } = setup();
    engine.addSegment(lesson.segments[0]);
    const done = engine.start();
    await new Promise((r) => setTimeout(r, 10));
    expect(states.at(-1)!.status).toBe("waiting");
    engine.addSegment(lesson.segments[1]);
    await done;
    expect(audio.played).toHaveLength(spokenSteps.length);
  });

  it("durdurulunca sıradaki adıma geçmez, devam edince sürer", async () => {
    const { audio, states, engine } = setup();
    lesson.segments.forEach((s) => engine.addSegment(s));
    let open!: () => void;
    audio.gate = new Promise((r) => (open = r));
    const done = engine.start();
    await new Promise((r) => setTimeout(r, 0));
    engine.pause();
    audio.gate = null;
    open();
    await new Promise((r) => setTimeout(r, 10));
    expect(states.at(-1)!.status).toBe("paused");
    expect(audio.played).toHaveLength(1);
    engine.resume();
    await done;
    expect(audio.played).toHaveLength(spokenSteps.length);
  });

  it("viseme ve kelime zamanlamaları ağzı ve altyazıyı sürer", async () => {
    const { states, engine } = setup();
    lesson.segments.forEach((s) => engine.addSegment(s));
    await engine.start();
    expect(states.some((s) => s.wordIndex > 0)).toBe(true);
    expect(states.some((s) => s.viseme !== "rest")).toBe(true);
  });
});

describe("lastIndexAtOrBefore", () => {
  it("ikili aramayla doğru sırayı bulur", () => {
    const xs = [0, 100, 250, 400];
    expect(lastIndexAtOrBefore(xs, (x) => x, -1)).toBe(-1);
    expect(lastIndexAtOrBefore(xs, (x) => x, 0)).toBe(0);
    expect(lastIndexAtOrBefore(xs, (x) => x, 260)).toBe(2);
    expect(lastIndexAtOrBefore(xs, (x) => x, 999)).toBe(3);
  });
});
