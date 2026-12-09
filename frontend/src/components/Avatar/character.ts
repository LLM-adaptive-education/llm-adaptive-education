import { createContext } from "react";

/** Rehber avatar karakterleri: `Avatar/assets/<karakter>/` klasörleri; öğrenci tanıma testinde
 *  seçer (profilde `avatar`, derste `avatar_id`; docs/sistem_tasarimi.md, Modül 7). */
export const AVATAR_CHARACTERS = ["female", "male"] as const;
export type AvatarCharacter = (typeof AVATAR_CHARACTERS)[number];
export const DEFAULT_AVATAR: AvatarCharacter = "female";

export function toAvatarCharacter(value: string | null | undefined): AvatarCharacter {
  return AVATAR_CHARACTERS.find((c) => c === value) ?? DEFAULT_AVATAR;
}

/** Bütün akışta görünen avatar; `App` öğrencinin profilinden verir. */
export const AvatarCharacterContext = createContext<AvatarCharacter>(DEFAULT_AVATAR);
