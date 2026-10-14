import { t } from "../i18n";
import type { Results } from "../types/generated/schemas";

const pct = (v: number | null) => (v === null ? "—" : `%${Math.round(v * 100)}`);

/** Sonuç ekranı: ön test ve son test kavram bazında karşılaştırılır. */
export function ResultsScreen({ results, onNewTopic }: { results: Results; onNewTopic: () => void }) {
  return (
    <div className="card">
      <h2>{t("results.title")}: {results.topic}</h2>
      <table className="results">
        <thead>
          <tr><th>{t("results.concept")}</th><th>{t("results.before")}</th><th>{t("results.after")}</th></tr>
        </thead>
        <tbody>
          {results.concepts.map((c) => {
            const better = c.post !== null && c.pre !== null && c.post > c.pre;
            return (
              <tr key={c.concept_id}>
                <td>{c.name}</td>
                <td>{pct(c.pre)}</td>
                <td className={better ? "improved" : ""}>{pct(c.post)}</td>
              </tr>
            );
          })}
        </tbody>
      </table>
      <button className="primary" onClick={onNewTopic}>{t("results.newTopic")}</button>
    </div>
  );
}
