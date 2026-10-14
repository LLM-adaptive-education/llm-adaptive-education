import type { AudioPort } from "./types";

/** Ses çalmadan, süreyi zamanlayıcıyla geçiren port. Geliştirmede dersi hızlandırılmış
 *  oynatmak için (`?fast=1`); kelime ve viseme zamanlamaları yine sürülür. */
export class TimerAudioPort implements AudioPort {
  private elapsed = 0;
  private timer = 0;
  private running = false;
  private tick: (() => void) | null = null;
  private finish: (() => void) | null = null;
  private readonly speed: number;

  constructor(speed = 10) {
    this.speed = speed;
  }

  play(_src: string, durationMs: number, onTime: (ms: number) => void): Promise<void> {
    this.stop();
    this.elapsed = 0;
    return new Promise<void>((resolve) => {
      const step = 40;
      this.finish = () => {
        window.clearInterval(this.timer);
        this.running = false;
        this.finish = null;
        resolve();
      };
      this.tick = () => {
        this.elapsed += step * this.speed;
        onTime(Math.min(this.elapsed, durationMs));
        if (this.elapsed >= durationMs) this.finish?.();
      };
      this.resume();
    });
  }

  pause(): void {
    window.clearInterval(this.timer);
    this.running = false;
  }

  resume(): void {
    if (this.running || !this.tick) return;
    this.running = true;
    this.timer = window.setInterval(this.tick, 40);
  }

  stop(): void {
    this.finish?.();
  }
}
