import type { AudioPort } from "./types";

/** HTMLAudioElement tabanlı ses portu. Çalarken her karede geçen süreyi bildirir.
 *  Ses yüklenemezse ders durmasın diye beklenen süre kadar bekleyip devam eder. */
export class BrowserAudioPort implements AudioPort {
  private el = new Audio();
  private raf = 0;
  private finish: (() => void) | null = null;

  play(src: string, durationMs: number, onTime: (ms: number) => void): Promise<void> {
    this.stop();
    return new Promise<void>((resolve) => {
      let done = false;
      const end = () => {
        if (done) return;
        done = true;
        cancelAnimationFrame(this.raf);
        onTime(durationMs);
        this.finish = null;
        resolve();
      };
      this.finish = end;
      const tick = () => {
        onTime(this.el.currentTime * 1000);
        this.raf = requestAnimationFrame(tick);
      };
      this.el.src = src;
      this.el.onended = end;
      this.el.onerror = () => window.setTimeout(end, durationMs);
      this.el
        .play()
        .then(() => {
          this.raf = requestAnimationFrame(tick);
        })
        .catch(() => window.setTimeout(end, durationMs));
    });
  }

  pause(): void {
    this.el.pause();
    cancelAnimationFrame(this.raf);
  }

  resume(): void {
    void this.el.play();
  }

  stop(): void {
    this.el.pause();
    cancelAnimationFrame(this.raf);
    this.finish?.();
  }
}
