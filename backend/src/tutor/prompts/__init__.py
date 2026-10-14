"""Prompt şablonları. Her prompt `prompts/<dil>/<ad>.system.md` ve `<ad>.user.md`
dosyalarından oluşur. Kullanıcı şablonunda değişkenler `$degisken` biçimindedir
(`string.Template`), böylece JSON örneklerindeki süslü parantezler sorun çıkarmaz.

Prompt sürümü dosya içeriğinin hash'idir; loglarda `ad@hash` olarak görünür."""

import hashlib
from dataclasses import dataclass
from pathlib import Path
from string import Template

PROMPTS_DIR = Path(__file__).parent


@dataclass(frozen=True)
class Prompt:
    name: str
    language: str
    system: str
    user_template: str

    @property
    def id(self) -> str:
        digest = hashlib.sha256((self.system + self.user_template).encode()).hexdigest()
        return f"{self.name}@{digest[:8]}"

    def render_user(self, **variables: object) -> str:
        return Template(self.user_template).substitute(variables)


def load_prompt(name: str, language: str = "tr") -> Prompt:
    base = PROMPTS_DIR / language
    system = (base / f"{name}.system.md").read_text(encoding="utf-8").strip()
    user = (base / f"{name}.user.md").read_text(encoding="utf-8").strip()
    return Prompt(name, language, system, user)
