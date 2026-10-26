import type { EngineState, ObjectView, SceneObject } from "../../engine/types";
import { Avatar } from "../Avatar/Avatar";
import { SceneObjectView } from "./SceneObjectView";

const REGIONS: SceneObject["region"][] = ["title", "body", "work", "visual", "aside"];

/** Region tabanlı yerleşim: nesneler koordinat taşımaz; her `kind` bir CSS grid şablonu
 *  seçer. Avatar alanı (sağ alt) şablonda ayrılmıştır; içerik oraya taşmaz. */
export function Stage({
  state,
  resolveSrc,
}: {
  state: EngineState;
  resolveSrc: (src: string) => string;
}) {
  const byRegion = (region: SceneObject["region"]): ObjectView[] =>
    state.objects.filter((v) => v.object.region === region);

  return (
    <div className={`stage kind-${state.kind ?? "concept"}`}>
      {REGIONS.map((region) => {
        const views = byRegion(region);
        if (views.length === 0) return null;
        return (
          <section key={region} className={`region region-${region}`}>
            {views.map((v) => (
              <SceneObjectView key={v.object.id} view={v} resolveSrc={resolveSrc} />
            ))}
          </section>
        );
      })}
      <div className="region region-avatar">
        <Avatar
          viseme={state.viseme}
          speaking={state.status === "playing" && !!state.subtitle}
          lookAtContent
          size={112}
        />
      </div>
    </div>
  );
}
