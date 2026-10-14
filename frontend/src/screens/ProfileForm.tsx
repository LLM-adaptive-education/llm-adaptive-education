import { useState } from "react";
import { createLearner } from "../api/client";
import { t } from "../i18n";
import type { LearnerProfile, ProfileIn } from "../types/generated/schemas";

const AGE: ProfileIn["age_range"][] = ["13-17", "18-22", "23-30", "31+"];
const EDUCATION: ProfileIn["education"][] = ["high_school", "associate", "bachelor", "graduate", "working"];
const HOBBIES = ["spor", "video_oyunlari", "muzik", "film_dizi", "kitap", "sanat", "yemek", "seyahat", "teknoloji", "doga"];
const PREFERENCE: ProfileIn["learning_preference"][] = ["examples", "visuals", "step_by_step", "big_picture"];
const TONE: ProfileIn["tone"][] = ["friendly_humorous", "friendly_serious", "formal"];
const PACE: ProfileIn["pace"][] = ["slow_detailed", "medium", "fast_summary"];
const STYLE: ProfileIn["learning_style"][] = ["from_basics", "fast_if_known", "key_points_only"];

function Choice<T extends string>({
  name, options, value, onChange,
}: { name: string; options: T[]; value: T | ""; onChange: (v: T) => void }) {
  return (
    <fieldset className="field">
      <legend>{t(`profile.${name}`)}</legend>
      <div className="choices">
        {options.map((o) => (
          <label key={o} className={value === o ? "choice selected" : "choice"}>
            <input type="radio" name={name} checked={value === o} onChange={() => onChange(o)} />
            {t(`opt.${name}.${o}`)}
          </label>
        ))}
      </div>
    </fieldset>
  );
}

/** Tanıma testi (Modül 3). Sadece ilk girişte gösterilir. */
export function ProfileForm({ onDone }: { onDone: (profile: LearnerProfile) => void }) {
  const [nickname, setNickname] = useState("");
  const [age, setAge] = useState<ProfileIn["age_range"] | "">("");
  const [education, setEducation] = useState<ProfileIn["education"] | "">("");
  const [field, setField] = useState("");
  const [hobbies, setHobbies] = useState<string[]>([]);
  const [otherHobby, setOtherHobby] = useState("");
  const [favorite, setFavorite] = useState("");
  const [preference, setPreference] = useState<ProfileIn["learning_preference"] | "">("");
  const [tone, setTone] = useState<ProfileIn["tone"] | "">("");
  const [pace, setPace] = useState<ProfileIn["pace"] | "">("");
  const [style, setStyle] = useState<ProfileIn["learning_style"] | "">("");
  const [error, setError] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);

  const complete = nickname.trim() && age && education && preference && tone && pace && style;

  const toggleHobby = (h: string) =>
    setHobbies((prev) => (prev.includes(h) ? prev.filter((x) => x !== h) : [...prev, h]));

  const submit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!complete) return;
    setBusy(true);
    setError(null);
    try {
      // İlgi alanları öğrencinin dilinde metin olarak saklanır; planlayıcı bunları tema yapar.
      const hobbyTexts = hobbies.map((h) => t(`opt.hobby.${h}`));
      if (otherHobby.trim()) hobbyTexts.push(otherHobby.trim());
      const profile = await createLearner({
        nickname: nickname.trim(),
        age_range: age,
        education,
        field: field.trim() || null,
        hobbies: hobbyTexts,
        favorite_interests: favorite.trim() || null,
        learning_preference: preference,
        tone,
        pace,
        learning_style: style,
      });
      onDone(profile);
    } catch (err) {
      setError(String(err));
      setBusy(false);
    }
  };

  return (
    <form className="card form" onSubmit={submit}>
      <h2>{t("profile.title")}</h2>
      <p className="muted">{t("profile.intro")}</p>
      <label className="field">
        <span>{t("profile.nickname")}</span>
        <input value={nickname} maxLength={40} onChange={(e) => setNickname(e.target.value)} />
      </label>
      <Choice name="age_range" options={AGE} value={age} onChange={setAge} />
      <Choice name="education" options={EDUCATION} value={education} onChange={setEducation} />
      <label className="field">
        <span>{t("profile.field")} <span className="muted">{t("common.optional")}</span></span>
        <input value={field} placeholder={t("profile.field.placeholder")} onChange={(e) => setField(e.target.value)} />
      </label>
      <fieldset className="field">
        <legend>{t("profile.hobbies")}</legend>
        <div className="choices">
          {HOBBIES.map((h) => (
            <label key={h} className={hobbies.includes(h) ? "choice selected" : "choice"}>
              <input type="checkbox" checked={hobbies.includes(h)} onChange={() => toggleHobby(h)} />
              {t(`opt.hobby.${h}`)}
            </label>
          ))}
          <input className="other" value={otherHobby} placeholder={t("profile.hobbies.other")} onChange={(e) => setOtherHobby(e.target.value)} />
        </div>
      </fieldset>
      <label className="field">
        <span>{t("profile.favorite_interests")} <span className="muted">{t("common.optional")}</span></span>
        <textarea value={favorite} rows={2} placeholder={t("profile.favorite_interests.placeholder")} onChange={(e) => setFavorite(e.target.value)} />
      </label>
      <Choice name="learning_preference" options={PREFERENCE} value={preference} onChange={setPreference} />
      <Choice name="tone" options={TONE} value={tone} onChange={setTone} />
      <Choice name="pace" options={PACE} value={pace} onChange={setPace} />
      <Choice name="learning_style" options={STYLE} value={style} onChange={setStyle} />
      {error && <p role="alert" className="error">{t("error.generic", { message: error })}</p>}
      <button type="submit" className="primary" disabled={!complete || busy}>{t("profile.save")}</button>
    </form>
  );
}
