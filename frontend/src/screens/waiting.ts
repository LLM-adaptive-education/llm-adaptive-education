import { t } from "../i18n";
import type { LearnerProfile } from "../types/generated/schemas";

/** Bekleme ekranlarında avatarın söyleyeceği cümleler. Kişisel cümleler profilden gelir;
 *  hiçbiri ilerleme ya da süre iddiası taşımaz. */
export function waitingLines(kind: "topic" | "lesson", learner: LearnerProfile | null, mode: "A" | "B" = "A"): string[] {
  const name = learner?.nickname ?? "";
  const interest = learner?.hobbies[0];
  const personal = interest ? [t("wait.interest", { interest })] : [];
  if (kind === "topic") {
    return [
      t(mode === "B" ? "wait.topic.research" : "wait.topic.start", { name }),
      ...personal,
      t("wait.topic.warmup"),
      t("wait.tip.guess"),
      t("wait.topic.flow"),
      t("wait.tip.pause"),
    ];
  }
  return [
    t("wait.lesson.start", { name }),
    t("wait.lesson.adapt"),
    ...personal,
    t("wait.lesson.button"),
    t("wait.tip.subtitles"),
    t("wait.tip.pause"),
  ];
}
