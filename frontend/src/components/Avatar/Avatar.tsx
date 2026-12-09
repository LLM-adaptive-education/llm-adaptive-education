import { useContext, useEffect, useId, useRef } from "react";
import { type AvatarCharacter, AvatarCharacterContext } from "./character";
import {
  type EyeSprite,
  type MouthSprite,
  approach,
  blinkScale,
  drift,
  eyeSprite,
  mouthSprite,
  mouthTarget,
} from "./motion";
import "./Avatar.css";

/** Karakterlerin katmanları: `assets/<karakter>/` (bkz. backend/scripts/build_avatar_sprites.py). */
const FILES = import.meta.glob<string>("./assets/*/*.webp", { eager: true, import: "default" });
const asset = (character: AvatarCharacter, name: string) => FILES[`./assets/${character}/${name}.webp`];

/** Ana resmin üstüne konan ağız yamaları; "closed" ana resmin kendi ağzıdır. */
const MOUTHS: Exclude<MouthSprite, "closed">[] = ["mbp", "small", "a", "e", "o", "u"];
/** Göz yamaları; "open" ana resmin kendi gözleridir. */
const EYES: Exclude<EyeSprite, "open">[] = ["half", "closed"];
/** Bir ağız resmi en az bu kadar ekranda kalır; daha sık değişince titreme gibi görünür. */
const MOUTH_HOLD_MS = 60;

/**
 * Avatar v1: görsel üreticiyle çizilmiş stilize karakter (docs/arayuz_tasarimi.md: gerçekçi yüz
 * yok; öncelik davranışta). Ana resmin üstünde hizalı ağız ve göz yamaları durur; her karede
 * yalnızca biri görünür. Katmanlar `backend/scripts/build_avatar_sprites.py` ile üretilir.
 * Hangi TTS sağlayıcısının kullanıldığını bilmez; normalize viseme etiketini ve (varsa) çalan
 * sesin şiddetini alır.
 *
 * Davranışlar tek bir `requestAnimationFrame` döngüsünde, React yeniden çizimi olmadan
 * doğrudan SVG özniteliklerine yazılır:
 * - ağız: şekil ailesi viseme'den, açıklık gerçek ses şiddetinden (bkz. motion.ts)
 * - baş: konuşurken sesle hafif kalkıp eğilme, dururken nefes ve küçük salınım; derste
 *   içeriğe (sola) doğru hafifçe döner
 * - gözler: düzensiz aralıklarla kırpma (yarı kapalı → kapalı → yarı kapalı), arada çift kırpma
 * - halka: konuşurken sesle atar, kimin konuştuğunu gösterir
 * `prefers-reduced-motion` açıksa baş ve halka hareketleri durur, ağız ve kırpma kalır.
 */
export function Avatar({
  character: characterProp,
  viseme = "rest",
  speaking = false,
  size = 120,
  lookAtContent = false,
  getLevel,
  label,
}: {
  /** Verilmezse bağlamdaki (öğrencinin seçtiği) karakter. */
  character?: AvatarCharacter;
  viseme?: string;
  speaking?: boolean;
  size?: number;
  /** Derste avatar sağ altta durur; başı hafifçe içeriğe döner. */
  lookAtContent?: boolean;
  /** Çalan sesin anlık şiddeti (0–1); ölçülemiyorsa null. Her karede çağrılır. */
  getLevel?: () => number | null;
  label?: string;
}) {
  const contextCharacter = useContext(AvatarCharacterContext);
  const character = characterProp ?? contextCharacter;
  const clipId = `avatar-clip-${useId().replace(/:/g, "")}`;
  const props = useRef({ viseme, speaking, lookAtContent, getLevel });
  const head = useRef<SVGGElement>(null);
  const ring = useRef<SVGCircleElement>(null);
  const svg = useRef<SVGSVGElement>(null);

  useEffect(() => {
    props.current = { viseme, speaking, lookAtContent, getLevel };
  }, [viseme, speaking, lookAtContent, getLevel]);

  useEffect(() => {
    const reduced = window.matchMedia?.("(prefers-reduced-motion: reduce)").matches ?? false;
    const seed = Math.random() * 10;
    let level = 0;
    let open = 0;
    let lift = 0;
    let turn = 0;
    let mouth: MouthSprite = "closed";
    let mouthSince = 0;
    let eye: EyeSprite = "open";
    let blinkStart = -1;
    let nextBlink = performance.now() + 1500 + Math.random() * 2500;
    let doubleBlink = false;
    let last = performance.now();
    let raf = 0;

    // Yamalar `data-layer` ile işaretli; ana resmin kendi ağzı/gözü ("closed", "open") yamasızdır.
    const layer = (name: string) => svg.current?.querySelector(`[data-layer="${name}"]`);
    const show = (prev: string, next: string) => {
      layer(prev)?.setAttribute("opacity", "0");
      layer(next)?.setAttribute("opacity", "1");
    };

    const frame = (now: number) => {
      const dt = Math.min(64, now - last);
      last = now;
      const t = now / 1000;
      const p = props.current;

      // Ses şiddeti: ölçülemiyorsa (null) açıklık yalnızca viseme'den gelir.
      const measured = p.speaking ? (p.getLevel?.() ?? null) : 0;
      const target = mouthTarget(p.viseme, measured, p.speaking);
      const levelTarget = measured ?? (p.speaking ? target.h / 10 : 0);
      level = approach(level, levelTarget, dt, levelTarget > level ? 40 : 120);

      // Ağız: açılış hızlı, kapanış biraz daha yavaş (gerçek çene gibi).
      open = approach(open, target.h, dt, target.h > open ? 28 : 50);
      const nextMouth = mouthSprite(p.viseme, open);
      if (nextMouth !== mouth && now - mouthSince >= MOUTH_HOLD_MS) {
        show(`mouth-${mouth}`, `mouth-${nextMouth}`);
        mouth = nextMouth;
        mouthSince = now;
      }

      // Baş: konuşurken sesle kalkar ve hafifçe eğilir; dururken nefes alır.
      if (!reduced) {
        lift = approach(lift, p.speaking ? level : 0, dt, 180);
        turn = approach(turn, p.lookAtContent ? -1 : 0, dt, 600);
        const tilt = drift(t * (p.speaking ? 1.4 : 0.6), seed) * (p.speaking ? 1.8 : 0.9) + lift * 1.2 + turn;
        const dy = Math.sin(t * 1.55) * 0.5 - lift * 1.4;
        head.current?.setAttribute("transform", `translate(0 ${dy.toFixed(2)}) rotate(${tilt.toFixed(2)} 60 118)`);
        if (ring.current) {
          ring.current.style.opacity = String(p.speaking ? 0.15 + lift * 0.45 : 0);
          ring.current.setAttribute("stroke-width", (1.5 + lift * 2.5).toFixed(2));
        }
      }

      // Göz kırpma: düzensiz aralık, arada çift kırpma.
      if (blinkStart < 0 && now >= nextBlink) blinkStart = now;
      let scale = 1;
      if (blinkStart >= 0) {
        const prog = (now - blinkStart) / 170;
        scale = blinkScale(prog);
        if (prog >= 1) {
          blinkStart = -1;
          if (doubleBlink) {
            doubleBlink = false;
            nextBlink = now + 140;
          } else {
            doubleBlink = Math.random() < 0.18;
            nextBlink = now + 2200 + Math.random() * 3800;
          }
        }
      }
      const nextEye = eyeSprite(scale);
      if (nextEye !== eye) {
        show(`eyes-${eye}`, `eyes-${nextEye}`);
        eye = nextEye;
      }

      raf = requestAnimationFrame(frame);
    };
    raf = requestAnimationFrame(frame);
    return () => cancelAnimationFrame(raf);
  }, []);

  return (
    <svg
      ref={svg}
      className={`avatar ${speaking ? "speaking" : ""}`}
      viewBox="0 0 120 120"
      width={size}
      height={size}
      role="img"
      aria-label={label}
      aria-hidden={label ? undefined : true}
    >
      <defs>
        <clipPath id={clipId}>
          <circle cx="60" cy="60" r="58" />
        </clipPath>
      </defs>
      <circle cx="60" cy="60" r="58" className="avatar-bg" />
      <g clipPath={`url(#${clipId})`}>
        <g ref={head}>
          <image href={asset(character, "base")} x="0" y="4" width="120" height="120" />
          {MOUTHS.map((key) => (
            <image key={key} data-layer={`mouth-${key}`} href={asset(character, `mouth_${key}`)} x="0" y="4" width="120" height="120" opacity="0" />
          ))}
          {EYES.map((key) => (
            <image key={key} data-layer={`eyes-${key}`} href={asset(character, `eyes_${key}`)} x="0" y="4" width="120" height="120" opacity="0" />
          ))}
        </g>
      </g>
      <circle ref={ring} cx="60" cy="60" r="57" className="avatar-ring" />
    </svg>
  );
}
