/**
 * Avatarın hareket hesabı (React'ten ve DOM'dan bağımsız, test edilebilir).
 *
 * Ağız iki kaynaktan beslenir: normalize viseme etiketi ağzın *şeklini* (genişlik, yuvarlaklık,
 * diş) verir; gerçek ses şiddeti ölçülebiliyorsa *açıklığı* büyük ölçüde o belirler. EVREN TTS
 * kelime zamanlaması vermediği için viseme'ler süreden tahmin edilir ve sesle tam örtüşmez;
 * ses şiddeti ise her zaman sesle eş zamanlıdır (docs/tts_arastirmasi.md).
 */

export interface MouthShape {
  /** Ağız genişliği (viewBox birimi). */
  w: number;
  /** Açıklık (viewBox birimi); 0 kapalı. */
  h: number;
  /** Üst dişin görünme payı (0–1). */
  teeth: number;
}

export const VISEME_SHAPES: Record<string, MouthShape> = {
  rest: { w: 15, h: 0, teeth: 0 },
  MBP: { w: 13, h: 0, teeth: 0 },
  A: { w: 17, h: 10, teeth: 0.5 },
  E: { w: 19, h: 6.5, teeth: 0.8 },
  I: { w: 19, h: 4, teeth: 1 },
  O: { w: 11, h: 9, teeth: 0.2 },
  U: { w: 8.5, h: 6, teeth: 0 },
  FV: { w: 16, h: 3, teeth: 1 },
  L: { w: 15, h: 6.5, teeth: 0.6 },
  CONS: { w: 16, h: 4.5, teeth: 0.7 },
};

/** Ses bu düzeyin altındaysa kelime arası sessizlik sayılır, ağız kapanmaya gider. */
const SILENCE = 0.06;

/**
 * Hedef ağız şekli. `level` null ise (ses ölçülemiyor: hızlı oynatma, testler) yalnızca
 * viseme kullanılır. Ölçülebiliyorsa açıklık viseme ile ses şiddetinin karışımıdır;
 * tahmini viseme "rest" dese de ses sürüyorsa ağız açılır, sessizlikte kapanır.
 */
export function mouthTarget(viseme: string, level: number | null, speaking: boolean): MouthShape {
  const base = VISEME_SHAPES[viseme] ?? VISEME_SHAPES.rest;
  if (!speaking) return VISEME_SHAPES.rest;
  if (level === null) return base;
  if (level < SILENCE) return { ...base, h: base.h * 0.15 };
  const shape = base.h > 0 || viseme === "MBP" ? base : VISEME_SHAPES.CONS;
  // Dudaklar kapanan ünsüzde (m, b, p) kısa süre kapalı kalır; ses sürse de açılmaz.
  if (viseme === "MBP") return { ...shape, h: level * 1.5 };
  const h = Math.min(12, 0.4 * shape.h + level * 7.5);
  return { ...shape, h };
}

/** Kare hızından bağımsız üstel yumuşatma: `tau` ms'de hedefe yaklaşık %63 yaklaşır. */
export function approach(current: number, target: number, dtMs: number, tauMs: number): number {
  return current + (target - current) * (1 - Math.exp(-dtMs / tauMs));
}

export type MouthSprite = "closed" | "mbp" | "small" | "a" | "e" | "o" | "u";

/**
 * Ağız resmini seçer: `h` yumuşatılmış açıklık (mouthTarget'ın ölçeği, 0–12). Şekil ailesini
 * viseme verir (a; e/i; o; u), açıklık küçükse aile yerine "small" ya da "closed" seçilir.
 * Tahmini viseme ünsüz ya da "rest" iken ses yüksekse ağız "a" ile açılır.
 */
export function mouthSprite(viseme: string, h: number): MouthSprite {
  if (viseme === "MBP") return h < 2.5 ? "mbp" : "small";
  if (h < 1.2) return "closed";
  if (h < 3.5) return "small";
  switch (viseme) {
    case "A":
      return "a";
    case "E":
    case "I":
      return "e";
    case "O":
      return h >= 5 ? "o" : "u";
    case "U":
      return "u";
    case "L":
    case "FV":
      return h >= 6 ? "e" : "small";
    default:
      return h >= 7 ? "a" : "small";
  }
}

export type EyeSprite = "open" | "half" | "closed";

/** Göz kırpmanın dikey ölçeğinden (blinkScale) göz resmi. */
export function eyeSprite(scale: number): EyeSprite {
  if (scale > 0.75) return "open";
  return scale > 0.4 ? "half" : "closed";
}

/** Birbirinin katı olmayan frekanslı sinüslerin toplamı: tekrar etmeyen, yumuşak bir dalgalanma
 *  (-1…1 arası). Baş sallanması ve nefes için. */
export function drift(tSec: number, seed = 0): number {
  return (
    0.5 * Math.sin(tSec * 0.71 + seed) +
    0.3 * Math.sin(tSec * 1.37 + seed * 2.1) +
    0.2 * Math.sin(tSec * 2.93 + seed * 3.7)
  );
}

/** Göz kırpmanın gözü kapatma oranı: `p` 0–1 kırpma ilerlemesi → dikey ölçek (1 açık). */
export function blinkScale(p: number): number {
  if (p <= 0 || p >= 1) return 1;
  // Hızlı kapanış (%40), daha yavaş açılış (%60).
  const closed = p < 0.4 ? p / 0.4 : 1 - (p - 0.4) / 0.6;
  return 1 - 0.9 * closed;
}
