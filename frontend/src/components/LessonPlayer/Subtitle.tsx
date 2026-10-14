export function Subtitle({ text, wordIndex }: { text: string; wordIndex: number }) {
  if (!text) return <div className="subtitle" />;
  const words = text.split(/\s+/);
  return (
    <div className="subtitle" aria-live="polite">
      {words.map((w, i) => (
        <span key={i} className={i === wordIndex ? "word current" : "word"}>
          {w}{" "}
        </span>
      ))}
    </div>
  );
}
