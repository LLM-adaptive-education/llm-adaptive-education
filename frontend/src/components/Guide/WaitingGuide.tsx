import { useEffect, useState } from "react";
import { Guide } from "./Guide";

const INTERVAL_MS = 7000;

/** Beklerken avatar birkaç saniyede bir yeni bir cümle söyler (docs/arayuz_tasarimi.md, Bekleme
 *  ekranları). Amaç kullanıcıyı sıkmamak; ilerleme iddiası taşımaz. Cümleler sırayla döner. */
export function WaitingGuide({ lines }: { lines: string[] }) {
  const [index, setIndex] = useState(0);

  useEffect(() => {
    if (lines.length < 2) return;
    const id = window.setInterval(() => setIndex((i) => (i + 1) % lines.length), INTERVAL_MS);
    return () => window.clearInterval(id);
  }, [lines.length]);

  return (
    <Guide>
      <p key={index} className="waiting-line">{lines[index % Math.max(1, lines.length)]}</p>
    </Guide>
  );
}
