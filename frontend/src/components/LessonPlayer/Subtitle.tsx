/** Altyazı: yalnızca o an söylenen cümleyi gösterir, söylenen kelimeyi vurgular.
 *  Uzun bir seslendirmede alan taşmaz. */
export function Subtitle({ text, wordIndex }: { text: string; wordIndex: number }) {
  if (!text) return <div className="subtitle" />;
  const words = text.split(/\s+/).filter(Boolean);
  // Cümle sınırları: nokta, soru ve ünlem işaretiyle biten kelimeler.
  const sentences: [number, number][] = [];
  let start = 0;
  words.forEach((w, i) => {
    if (/[.!?…]["')]*$/.test(w) || i === words.length - 1) {
      sentences.push([start, i]);
      start = i + 1;
    }
  });
  const current = Math.max(0, wordIndex);
  const [from, to] = sentences.find(([a, b]) => current >= a && current <= b) ?? sentences[0];
  return (
    <div className="subtitle" aria-live="polite">
      {words.slice(from, to + 1).map((w, i) => (
        <span key={from + i} className={from + i === wordIndex ? "word current" : "word"}>
          {w}{" "}
        </span>
      ))}
    </div>
  );
}
