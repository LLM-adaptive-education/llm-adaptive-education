import { describe, expect, it } from "vitest";
import { VISEME_SHAPES, approach, blinkScale, eyeSprite, mouthSprite, mouthTarget } from "./motion";

describe("mouthTarget", () => {
  it("konuşmuyorsa ağız kapalı", () => {
    expect(mouthTarget("A", 0.9, false).h).toBe(0);
  });

  it("ses ölçülemiyorsa yalnızca viseme kullanılır", () => {
    expect(mouthTarget("A", null, true)).toEqual(VISEME_SHAPES.A);
  });

  it("ses yüksekken ağız daha çok açılır", () => {
    expect(mouthTarget("A", 0.9, true).h).toBeGreaterThan(mouthTarget("A", 0.2, true).h);
  });

  it("sessizlikte ağız kapanmaya gider", () => {
    expect(mouthTarget("A", 0.01, true).h).toBeLessThan(VISEME_SHAPES.A.h * 0.2);
  });

  it("tahmini viseme 'rest' dese de ses sürüyorsa ağız açılır", () => {
    expect(mouthTarget("rest", 0.7, true).h).toBeGreaterThan(3);
  });

  it("m, b, p sesinde dudaklar neredeyse kapalı kalır", () => {
    expect(mouthTarget("MBP", 0.8, true).h).toBeLessThan(2);
  });
});

describe("yardımcılar", () => {
  it("approach kare hızından bağımsız: iki yarım adım bir tam adıma eşit", () => {
    const one = approach(0, 10, 32, 40);
    const two = approach(approach(0, 10, 16, 40), 10, 16, 40);
    expect(two).toBeCloseTo(one, 6);
  });

  it("göz kırpma kapanır ve yeniden açılır", () => {
    expect(blinkScale(0)).toBe(1);
    expect(blinkScale(0.4)).toBeCloseTo(0.1);
    expect(blinkScale(1)).toBe(1);
  });

  it("göz kırpma yarı kapalıdan kapalıya geçer", () => {
    expect(eyeSprite(1)).toBe("open");
    expect(eyeSprite(0.6)).toBe("half");
    expect(eyeSprite(0.1)).toBe("closed");
  });
});

describe("mouthSprite", () => {
  it("kapalı ağız ve m, b, p", () => {
    expect(mouthSprite("A", 0)).toBe("closed");
    expect(mouthSprite("MBP", 1)).toBe("mbp");
  });

  it("açıklık küçükse viseme ailesi yerine hafif açık ağız", () => {
    expect(mouthSprite("A", 2)).toBe("small");
    expect(mouthSprite("A", 9)).toBe("a");
  });

  it("viseme ailesine göre şekil", () => {
    expect(mouthSprite("I", 6)).toBe("e");
    expect(mouthSprite("O", 8)).toBe("o");
    expect(mouthSprite("U", 6)).toBe("u");
  });

  it("ünsüzde yüksek ses ağzı açar", () => {
    expect(mouthSprite("CONS", 4)).toBe("small");
    expect(mouthSprite("rest", 9)).toBe("a");
  });
});
