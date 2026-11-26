import { Guide } from "../components/Guide/Guide";
import { t } from "../i18n";
import type { ConceptResult, Results } from "../types/generated/schemas";

const pct = (v: number | null) => (v === null ? "—" : `%${Math.round(v * 100)}`);

/** "Sırada ne var" önerisi (Hattie ve Timperley). Öğrenci yalnızca kendi önceki haliyle
 *  kıyaslanır; puan tablosu, sıralama, rozet yok (docs/arayuz_tasarimi.md). */
function nextStep(c: ConceptResult): string {
  if (c.post === null) return t("results.next.not_asked");
  if (c.post >= 1) return t("results.next.mastered");
  if (c.pre !== null && c.post > c.pre) return t("results.next.improving");
  return t("results.next.review");
}

/** Sonuç ekranı: ön test ve son test kavram bazında karşılaştırılır. */
export function ResultsScreen({
  results, nickname, onNewTopic,
}: { results: Results; nickname: string; onNewTopic: () => void }) {
  return (
    <div className="card">
      <Guide>
        <p>{t("results.greet", { name: nickname, topic: results.topic })}</p>
        <p className="muted small">{t("results.explain")}</p>
      </Guide>
      <ul className="result-list">
        {results.concepts.map((c) => (
          <li key={c.concept_id} className="result">
            <h3>{c.name}</h3>
            <div className="result-bars">
              <span className="muted small">{t("results.before")}</span>
              <div className="bar before"><div style={{ width: `${(c.pre ?? 0) * 100}%` }} /></div>
              <span className="small value">{pct(c.pre)}</span>
              <span className="muted small">{t("results.after")}</span>
              <div className="bar"><div style={{ width: `${(c.post ?? 0) * 100}%` }} /></div>
              <span className="small value">{pct(c.post)}</span>
            </div>
            <p className="next small">{nextStep(c)}</p>
          </li>
        ))}
      </ul>
      <div className="actions">
        <span className="spacer" />
        <button type="button" className="button primary" onClick={onNewTopic}>{t("results.newTopic")}</button>
      </div>
    </div>
  );
}
