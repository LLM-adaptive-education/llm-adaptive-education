import "./Avatar.css";

/**
 * Avatar v0.5: orta düzeyde stilize 2D karakter (docs/arayuz_tasarimi.md: gerçekçi yüz yok; öncelik
 * davranışta). Ağız viseme'e göre değişir, gözler arada kırpılır, derste bakış içeriğe döner.
 * Hangi TTS sağlayıcısının kullanıldığını bilmez; yalnızca normalize viseme etiketini alır
 * (bkz. docs/tts_arastirmasi.md). Gerçek 2D karakter çizimi Faz 3'te bu bileşenin yerine geçecek.
 */
const MOUTHS: Record<string, { rx: number; ry: number }> = {
  rest: { rx: 9, ry: 1.5 },
  MBP: { rx: 8, ry: 1 },
  A: { rx: 9, ry: 7 },
  E: { rx: 10, ry: 4.5 },
  I: { rx: 10, ry: 3 },
  O: { rx: 6, ry: 6 },
  U: { rx: 4.5, ry: 4.5 },
  FV: { rx: 8.5, ry: 2.5 },
  L: { rx: 8, ry: 4.5 },
  CONS: { rx: 8, ry: 3 },
};

export function Avatar({
  viseme = "rest",
  speaking = false,
  size = 120,
  lookAtContent = false,
  label,
}: {
  viseme?: string;
  speaking?: boolean;
  size?: number;
  /** Derste avatar sağ altta durur; bakışı sola yukarı, içeriğe döner. */
  lookAtContent?: boolean;
  label?: string;
}) {
  const mouth = MOUTHS[viseme] ?? MOUTHS.rest;
  const [gx, gy] = lookAtContent ? [-1.6, -1] : [0, 0];
  return (
    <svg
      className={`avatar ${speaking ? "speaking" : ""}`}
      viewBox="0 0 120 120"
      width={size}
      height={size}
      role="img"
      aria-label={label}
      aria-hidden={label ? undefined : true}
    >
      <circle cx="60" cy="60" r="58" className="avatar-bg" />
      <path d="M22 120 C26 100 42 94 60 94 C78 94 94 100 98 120 Z" className="avatar-shirt" />
      <rect x="52" y="84" width="16" height="14" rx="6" className="avatar-skin" />
      <circle cx="28" cy="62" r="6" className="avatar-skin" />
      <circle cx="92" cy="62" r="6" className="avatar-skin" />
      <circle cx="60" cy="58" r="32" className="avatar-skin" />
      <path d="M27 56 C26 33 41 22 60 22 C80 22 95 33 93 56 C88 44 76 38 62 40 C50 41 36 44 27 56 Z" className="avatar-hair" />
      <path d="M43 50 Q48 47 53 50" className="avatar-brow" />
      <path d="M67 50 Q72 47 77 50" className="avatar-brow" />
      <g className="avatar-eyes">
        <ellipse cx="48" cy="60" rx="5" ry="5.5" className="avatar-eye" />
        <ellipse cx="72" cy="60" rx="5" ry="5.5" className="avatar-eye" />
        <circle cx={48 + gx} cy={60 + gy} r="2.6" className="avatar-pupil" />
        <circle cx={72 + gx} cy={60 + gy} r="2.6" className="avatar-pupil" />
      </g>
      <circle cx="40" cy="71" r="5" className="avatar-cheek" />
      <circle cx="80" cy="71" r="5" className="avatar-cheek" />
      <ellipse cx="60" cy="77" rx={mouth.rx} ry={mouth.ry} className="avatar-mouth" />
    </svg>
  );
}
