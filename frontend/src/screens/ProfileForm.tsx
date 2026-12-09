import { useState } from "react";
import { createLearner } from "../api/client";
import { Avatar } from "../components/Avatar/Avatar";
import { AVATAR_CHARACTERS, type AvatarCharacter, AvatarCharacterContext, DEFAULT_AVATAR } from "../components/Avatar/character";
import { Guide } from "../components/Guide/Guide";
import { t } from "../i18n";
import type { LearnerProfile, ProfileIn } from "../types/generated/schemas";

const AGE: ProfileIn["age_range"][] = ["13-17", "18-22", "23-30", "31+"];
const EDUCATION: ProfileIn["education"][] = ["high_school", "associate", "bachelor", "graduate", "working"];
const HOBBIES = ["spor", "video_oyunlari", "muzik", "film_dizi", "kitap", "sanat", "yemek", "seyahat", "teknoloji", "doga"];
const PREFERENCE: ProfileIn["learning_preference"][] = ["examples", "visuals", "step_by_step", "big_picture"];
const TONE: ProfileIn["tone"][] = ["friendly_humorous", "friendly_serious", "formal"];
const PACE: ProfileIn["pace"][] = ["slow_detailed", "medium", "fast_summary"];
const STYLE: ProfileIn["learning_style"][] = ["from_basics", "fast_if_known", "key_points_only"];

type Single = "age_range" | "education" | "learning_preference" | "tone" | "pace" | "learning_style";
type Step =
  | { key: "avatar"; kind: "avatar"; optional: false }
  | { key: "nickname" | "field"; kind: "text"; optional: boolean }
  | { key: "favorite_interests"; kind: "textarea"; optional: true }
  | { key: "hobbies"; kind: "multi"; optional: true }
  | { key: Single; kind: "single"; options: string[]; optional: false };

/** Tanıma testinin 11 sorusu (Modül 3), her ekranda bir soru. İlk soru rehber avatarı seçtirir;
 *  sonraki soruları seçilen avatar sorar. */
const STEPS: Step[] = [
  { key: "avatar", kind: "avatar", optional: false },
  { key: "nickname", kind: "text", optional: false },
  { key: "age_range", kind: "single", options: AGE, optional: false },
  { key: "education", kind: "single", options: EDUCATION, optional: false },
  { key: "field", kind: "text", optional: true },
  { key: "hobbies", kind: "multi", optional: true },
  { key: "favorite_interests", kind: "textarea", optional: true },
  { key: "learning_preference", kind: "single", options: PREFERENCE, optional: false },
  { key: "tone", kind: "single", options: TONE, optional: false },
  { key: "pace", kind: "single", options: PACE, optional: false },
  { key: "learning_style", kind: "single", options: STYLE, optional: false },
];

/** Tanıma testi. Sadece ilk girişte gösterilir; avatar soruları tek tek sorar
 *  (docs/arayuz_tasarimi.md: her ekranda tek soru, ilerleme görünür, 2–3 dk hissi). */
export function ProfileForm({ onDone }: { onDone: (profile: LearnerProfile) => void }) {
  const [index, setIndex] = useState(-1); // -1: karşılama
  const [text, setText] = useState<Record<string, string>>({});
  const [single, setSingle] = useState<Partial<Record<Single, string>>>({});
  const [avatar, setAvatar] = useState<AvatarCharacter | null>(null);
  const [hobbies, setHobbies] = useState<string[]>([]);
  const [otherHobby, setOtherHobby] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);

  const nickname = (text.nickname ?? "").trim();

  const submit = async () => {
    setBusy(true);
    setError(null);
    try {
      // İlgi alanları öğrencinin dilinde metin olarak saklanır; planlayıcı bunları tema yapar.
      const hobbyTexts = hobbies.map((h) => t(`opt.hobby.${h}`));
      if (otherHobby.trim()) hobbyTexts.push(otherHobby.trim());
      const profile = await createLearner({
        nickname,
        age_range: single.age_range as ProfileIn["age_range"],
        education: single.education as ProfileIn["education"],
        field: text.field?.trim() || null,
        hobbies: hobbyTexts,
        favorite_interests: text.favorite_interests?.trim() || null,
        learning_preference: single.learning_preference as ProfileIn["learning_preference"],
        tone: single.tone as ProfileIn["tone"],
        pace: single.pace as ProfileIn["pace"],
        learning_style: single.learning_style as ProfileIn["learning_style"],
        avatar: avatar ?? DEFAULT_AVATAR,
      });
      onDone(profile);
    } catch (err) {
      setError(String(err));
      setBusy(false);
    }
  };

  if (index < 0) {
    return (
      <div className="card">
        <Guide>
          <p>{t("profile.welcome")}</p>
          <p>{t("profile.intro")}</p>
        </Guide>
        <div className="actions">
          <span className="spacer" />
          <button type="button" className="button primary" onClick={() => setIndex(0)}>
            {t("profile.begin")}
          </button>
        </div>
      </div>
    );
  }

  const step = STEPS[index];
  const last = index === STEPS.length - 1;
  const answered =
    step.optional ||
    (step.kind === "avatar" && avatar !== null) ||
    (step.kind === "text" && (text[step.key] ?? "").trim() !== "") ||
    (step.kind === "single" && !!single[step.key]);
  const next = () => (last ? void submit() : setIndex(index + 1));

  const pick = (key: Single, value: string) => {
    setSingle((s) => ({ ...s, [key]: value }));
    // Tek seçimli sorularda seçim cevaptır; kısa bir an gösterilip sonraki soruya geçilir.
    if (!last) window.setTimeout(() => setIndex((i) => (i === index ? i + 1 : i)), 220);
  };

  const pickAvatar = (value: AvatarCharacter) => {
    setAvatar(value);
    window.setTimeout(() => setIndex((i) => (i === index ? i + 1 : i)), 450);
  };

  return (
    <AvatarCharacterContext value={avatar ?? DEFAULT_AVATAR}>
    <form
      className="card form"
      onSubmit={(e) => {
        e.preventDefault();
        if (answered && !busy) next();
      }}
    >
      <div className="progress-line">
        <span className="label">{t("profile.progress", { current: index + 1, total: STEPS.length })}</span>
        <div className="bar"><div style={{ width: `${((index + 1) / STEPS.length) * 100}%` }} /></div>
      </div>

      <Guide>
        {STEPS[index - 1]?.key === "nickname" && nickname && <p>{t("profile.greet", { name: nickname })}</p>}
        <p>{t(`profile.${step.key}`)}</p>
        {step.optional && <p className="muted small">{t("profile.optional_hint")}</p>}
      </Guide>

      <div className="answer" key={step.key}>
        {step.kind === "avatar" && (
          <div className="choice-list avatar-choice" role="radiogroup" aria-label={t("profile.avatar")}>
            {AVATAR_CHARACTERS.map((c) => (
              <button
                type="button"
                key={c}
                role="radio"
                aria-checked={avatar === c}
                className={avatar === c ? "choice-card selected" : "choice-card"}
                onClick={() => pickAvatar(c)}
              >
                <Avatar character={c} size={120} />
                {t(`opt.avatar.${c}`)}
              </button>
            ))}
          </div>
        )}
        {step.kind === "text" && (
          <input
            className="input"
            autoFocus
            aria-label={t(`profile.${step.key}`)}
            value={text[step.key] ?? ""}
            maxLength={step.key === "nickname" ? 40 : 120}
            placeholder={t(`profile.${step.key}.placeholder`)}
            onChange={(e) => setText((s) => ({ ...s, [step.key]: e.target.value }))}
          />
        )}
        {step.kind === "textarea" && (
          <textarea
            className="input"
            autoFocus
            rows={3}
            aria-label={t(`profile.${step.key}`)}
            value={text[step.key] ?? ""}
            placeholder={t(`profile.${step.key}.placeholder`)}
            onChange={(e) => setText((s) => ({ ...s, [step.key]: e.target.value }))}
          />
        )}
        {step.kind === "single" && (
          <div className="choice-list" role="radiogroup" aria-label={t(`profile.${step.key}`)}>
            {step.options.map((o) => (
              <button
                type="button"
                key={o}
                role="radio"
                aria-checked={single[step.key] === o}
                className={single[step.key] === o ? "choice-card selected" : "choice-card"}
                onClick={() => pick(step.key, o)}
              >
                {t(`opt.${step.key}.${o}`)}
              </button>
            ))}
          </div>
        )}
        {step.kind === "multi" && (
          <div className="chips">
            {HOBBIES.map((h) => (
              <button
                type="button"
                key={h}
                aria-pressed={hobbies.includes(h)}
                className={hobbies.includes(h) ? "pill selected" : "pill"}
                onClick={() => setHobbies((p) => (p.includes(h) ? p.filter((x) => x !== h) : [...p, h]))}
              >
                {t(`opt.hobby.${h}`)}
              </button>
            ))}
            <input
              className="input pill-input"
              value={otherHobby}
              aria-label={t("profile.hobbies.other")}
              placeholder={t("profile.hobbies.other")}
              onChange={(e) => setOtherHobby(e.target.value)}
            />
          </div>
        )}
      </div>

      {error && <p role="alert" className="notice">{t("error.generic", { message: error })}</p>}

      <div className="actions">
        <button type="button" className="button secondary" onClick={() => setIndex(index - 1)} disabled={busy}>
          {t("common.back")}
        </button>
        {((step.kind !== "single" && step.kind !== "avatar") || last) && (
          <button type="submit" className="button primary" disabled={!answered || busy}>
            {last ? t("profile.save") : step.optional && !hasValue(step, text, hobbies, otherHobby) ? t("common.skip") : t("common.next")}
          </button>
        )}
      </div>
    </form>
    </AvatarCharacterContext>
  );
}

function hasValue(step: Step, text: Record<string, string>, hobbies: string[], other: string): boolean {
  if (step.kind === "multi") return hobbies.length > 0 || other.trim() !== "";
  if (step.kind === "text" || step.kind === "textarea") return (text[step.key] ?? "").trim() !== "";
  return true;
}
