import type { ReactNode } from "react";
import { Avatar } from "../Avatar/Avatar";

/** Akışın rehberi: aynı avatar her ekranda konuşma balonuyla öğrenciye hitap eder
 *  (docs/arayuz_tasarimi.md, Çerçeve). Derste avatar sahnenin içinde, sağ altta durur. */
export function Guide({ children }: { children: ReactNode }) {
  return (
    <div className="guide">
      <Avatar size={76} />
      <div className="bubble" aria-live="polite">{children}</div>
    </div>
  );
}
