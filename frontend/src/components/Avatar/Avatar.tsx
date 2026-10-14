/**
 * Avatar v0: viseme'e göre değişen ağız. Hangi TTS sağlayıcısının kullanıldığını bilmez;
 * yalnızca normalize viseme etiketini alır (bkz. docs/tts_arastirmasi.md).
 * Gerçek 2D karakter çizimi Faz 3'te bu bileşenin yerine geçecek.
 */
const MOUTHS: Record<string, { rx: number; ry: number }> = {
  rest: { rx: 14, ry: 1.5 },
  MBP: { rx: 13, ry: 1 },
  A: { rx: 14, ry: 10 },
  E: { rx: 16, ry: 6 },
  I: { rx: 15, ry: 4 },
  O: { rx: 9, ry: 9 },
  U: { rx: 6, ry: 6 },
  FV: { rx: 13, ry: 3 },
  L: { rx: 12, ry: 6 },
  CONS: { rx: 12, ry: 4 },
};

export function Avatar({ viseme, speaking }: { viseme: string; speaking: boolean }) {
  const mouth = MOUTHS[viseme] ?? MOUTHS.rest;
  return (
    <svg className={`avatar ${speaking ? "speaking" : ""}`} viewBox="0 0 120 120" width="120" height="120" role="img" aria-label="Avatar">
      <circle cx="60" cy="60" r="54" fill="#ffd9b3" stroke="#e0a878" strokeWidth="3" />
      <circle cx="42" cy="50" r="5" fill="#333" />
      <circle cx="78" cy="50" r="5" fill="#333" />
      <ellipse cx="60" cy="80" rx={mouth.rx} ry={mouth.ry} fill="#7a2e2e" />
    </svg>
  );
}
