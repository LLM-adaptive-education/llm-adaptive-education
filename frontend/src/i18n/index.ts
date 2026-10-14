import tr from "./tr.json";

const messages: Record<string, Record<string, string>> = { tr };
let language = "tr";

export function setLanguage(lang: string): void {
  if (messages[lang]) language = lang;
}

/** Arayüz metni. `{ad}` biçimindeki yer tutucular `vars` ile doldurulur. */
export function t(key: string, vars: Record<string, string | number> = {}): string {
  const text = messages[language]?.[key] ?? key;
  return text.replace(/\{(\w+)\}/g, (_, k: string) => String(vars[k] ?? `{${k}}`));
}
