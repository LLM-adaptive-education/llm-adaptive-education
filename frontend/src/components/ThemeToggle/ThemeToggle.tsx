import { useEffect, useState } from "react";
import { t } from "../../i18n";

type Theme = "light" | "dark";
const KEY = "proje_a.theme";

function stored(): Theme {
  try {
    return localStorage.getItem(KEY) === "dark" ? "dark" : "light";
  } catch {
    return "light";
  }
}

/** Açık tema varsayılandır; koyu tema bir seçenektir (docs/arayuz_tasarimi.md). Seçim bu tarayıcıda kalır. */
export function ThemeToggle() {
  const [theme, setTheme] = useState<Theme>(stored);

  useEffect(() => {
    document.documentElement.dataset.theme = theme;
    try {
      localStorage.setItem(KEY, theme);
    } catch {
      /* gizli pencere vb.: seçim yalnızca bu oturumda kalır */
    }
  }, [theme]);

  const next = theme === "light" ? "dark" : "light";
  return (
    <button
      type="button"
      className="icon-button"
      aria-label={t(`theme.${next}`)}
      title={t(`theme.${next}`)}
      onClick={() => setTheme(next)}
    >
      {theme === "light" ? "☾" : "☀"}
    </button>
  );
}
