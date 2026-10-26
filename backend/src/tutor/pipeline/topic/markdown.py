"""`TopicKnowledge` → `konu_bilgisi.md`. Başlık etiketleri dile göre
`prompts/<dil>/topic_markdown.json` dosyasından gelir.

Konu anlatımı tek bir metindir; Agent 2 ve Agent 3 dosyanın tamamını okur."""

import json
from functools import cache

from tutor.prompts import PROMPTS_DIR
from tutor.schemas import Source, TopicKnowledge


@cache
def _labels(language: str) -> dict[str, str]:
    return json.loads((PROMPTS_DIR / language / "topic_markdown.json").read_text("utf-8"))


def render_markdown(knowledge: TopicKnowledge, sources: list[Source] | None = None) -> str:
    parts = [f"# {knowledge.topic}", knowledge.text.strip()]
    if sources:
        t = _labels(knowledge.language)
        parts.append(
            f"## {t['source_list']}\n"
            + "\n".join(f"- [{s.id}] {s.title}{f' — {s.uri}' if s.uri else ''}" for s in sources)
        )
    return "\n\n".join(parts) + "\n"
