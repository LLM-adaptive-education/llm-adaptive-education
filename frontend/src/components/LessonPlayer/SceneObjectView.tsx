import katex from "katex";
import "katex/dist/katex.min.css";
import { useMemo } from "react";
import type { ObjectView } from "../../engine/types";

export function SceneObjectView({
  view,
  resolveSrc,
}: {
  view: ObjectView;
  resolveSrc: (src: string) => string;
}) {
  const { object, emphasis, leaving } = view;
  const className = [
    "obj",
    `obj-${object.type}`,
    emphasis ? `emphasis-${emphasis}` : "",
    leaving ? "leaving" : "",
    object.type === "text" && object.bullet ? "bullet" : "",
  ]
    .filter(Boolean)
    .join(" ");

  const latexHtml = useMemo(
    () =>
      object.type === "latex"
        ? katex.renderToString(object.text, { throwOnError: false, displayMode: true })
        : "",
    [object],
  );

  if (object.type === "image") {
    return object.src ? (
      <img className={className} src={resolveSrc(object.src)} alt={object.alt} />
    ) : (
      <div className={`${className} placeholder`}>{object.alt}</div>
    );
  }
  if (object.type === "latex") {
    return <div className={className} dangerouslySetInnerHTML={{ __html: latexHtml }} />;
  }
  return <div className={className}>{object.text}</div>;
}
