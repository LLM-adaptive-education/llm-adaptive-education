import type { AudioPort } from "./types";

/** HTMLAudioElement tabanlı ses portu. Çalarken her karede geçen süreyi bildirir.
 *  Ses yüklenemezse ders durmasın diye beklenen süre kadar bekleyip devam eder.
 *
 *  Ses şiddeti (`level`) Web Audio `AnalyserNode` ile ölçülür; avatarın ağzı bununla açılır.
 *  Ses öğesi analiz grafiğine yalnızca AudioContext çalışır durumdayken bağlanır: bağlandıktan
 *  sonra ses yalnızca bu grafikten çıkar, askıdaki bir bağlam sesi kısardı. Bağlanamazsa
 *  `level` null döner ve avatar tahmini viseme'lerle oynar. Ses adresleri aynı kaynaktan
 *  (`/api`) gelir; başka kaynaktan CORS'suz gelseydi analiz sessizlik verirdi. */
export class BrowserAudioPort implements AudioPort {
  private el = new Audio();
  private raf = 0;
  private finish: (() => void) | null = null;
  private ctx: AudioContext | null = null;
  private analyser: AnalyserNode | null = null;
  private samples: Float32Array<ArrayBuffer> | null = null;
  /** Uyarlamalı normalleştirme için yakın geçmişteki en yüksek RMS (yavaşça söner). */
  private peak = 0.08;
  /** Çalan klipte şimdiye kadar ölçülen en yüksek RMS; sessiz klibi (sahte TTS) ayırt etmek için. */
  private clipPeak = 0;

  play(src: string, durationMs: number, onTime: (ms: number) => void): Promise<void> {
    this.stop();
    this.clipPeak = 0;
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
          // Çalma başladıysa sayfa kullanıcı etkileşimi almıştır; bağlam çalışır açılabilir.
          this.connectAnalyser();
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
    if (this.ctx && this.ctx.state !== "running") void this.ctx.resume();
    void this.el.play();
  }

  stop(): void {
    this.el.pause();
    cancelAnimationFrame(this.raf);
    this.finish?.();
  }

  level(): number | null {
    if (!this.analyser || !this.samples || this.ctx?.state !== "running") return null;
    if (this.el.paused) return 0;
    this.analyser.getFloatTimeDomainData(this.samples);
    let sum = 0;
    for (const x of this.samples) sum += x * x;
    const rms = Math.sqrt(sum / this.samples.length);
    this.clipPeak = Math.max(this.clipPeak, rms);
    // Tamamen sessiz klip (sahte TTS sessiz WAV üretir): ölçüm anlamsız, avatar viseme'lere döner.
    if (this.clipPeak < 0.004 && this.el.currentTime > 0.3) return null;
    this.peak = Math.max(rms, this.peak * 0.998, 0.04);
    // Konuşmanın gürültü tabanının altını sıfırla, gerisini en yüksek değere göre ölçekle.
    const v = (rms - 0.008) / (this.peak - 0.008);
    return Math.min(1, Math.max(0, v));
  }

  private connectAnalyser(): void {
    if (this.analyser) {
      if (this.ctx && this.ctx.state !== "running") void this.ctx.resume();
      return;
    }
    const Ctx = window.AudioContext ?? (window as unknown as { webkitAudioContext?: typeof AudioContext }).webkitAudioContext;
    if (!Ctx) return;
    try {
      const ctx = this.ctx ?? new Ctx();
      this.ctx = ctx;
      const attach = () => {
        if (this.analyser || ctx.state !== "running") return;
        const analyser = ctx.createAnalyser();
        analyser.fftSize = 1024;
        analyser.smoothingTimeConstant = 0.2;
        ctx.createMediaElementSource(this.el).connect(analyser).connect(ctx.destination);
        this.analyser = analyser;
        this.samples = new Float32Array(analyser.fftSize);
      };
      if (ctx.state === "running") attach();
      else void ctx.resume().then(attach, () => {});
    } catch {
      // Analiz kurulamazsa ses yine HTMLAudioElement'ten doğrudan çalar.
      this.analyser = null;
    }
  }
}
