"""`TopicKnowledge` → `konu_bilgisi.md`. Başlık etiketleri dile göre
`prompts/<dil>/topic_markdown.json` dosyasından gelir.

Bölüm başlıkları kavram kimliğiyle başlar (`## c_klorofil — Klorofil`, P8). Agent 2 bütün
dosyayı, Agent 3 yalnızca genel bakışı ve kendi kavramının bölümünü okur."""

import json
from functools import cache

from tutor.prompts import PROMPTS_DIR
from tutor.schemas import KnowledgeSection, Source, SourceRef, TopicKnowledge


@cache
def _labels(language: str) -> dict[str, str]:
    return json.loads((PROMPTS_DIR / language / "topic_markdown.json").read_text("utf-8"))


def _line(text: str) -> str:
    """Madde içindeki metni tek satıra indirir; çok satırlı metin md listesini bozar."""
    return " ".join(text.split())


def _refs(refs: list[SourceRef], labels: dict[str, str]) -> str:
    tags = [f"[{r.chunk_id}]" for r in refs if r.chunk_id]
    if any(r.external for r in refs):
        tags.append(f"[{labels['external']}]")
    return ", ".join(tags) or labels["none"]


def _items(values: list[str], labels: dict[str, str]) -> list[str]:
    return [f"    - {_line(v)}" for v in values] or [f"    - {labels['none']}"]


def section_markdown(section: KnowledgeSection, language: str) -> str:
    t = _labels(language)
    lines = [
        f"## {section.concept_id} — {section.name}",
        f"- **{t['definition']}:** {_line(section.definition)}",
        f"- **{t['explanation']}:** {_line(section.explanation)}",
        f"- **{t['key_points']}:**",
        *_items(section.key_points, t),
        f"- **{t['examples']}:**",
        *_items(section.examples, t),
        f"- **{t['misconceptions']}:**",
        *_items([f"`{m.label}`: {m.description}" for m in section.misconceptions], t),
        f"- **{t['sources']}:** {_refs(section.source_refs, t)}",
    ]
    return "\n".join(lines)


def overview_markdown(knowledge: TopicKnowledge) -> str:
    t = _labels(knowledge.language)
    return f"# {knowledge.topic}\n\n## {t['overview']}\n{knowledge.overview}"


def render_markdown(knowledge: TopicKnowledge, sources: list[Source] | None = None) -> str:
    t = _labels(knowledge.language)
    parts = [overview_markdown(knowledge)]
    parts += [section_markdown(s, knowledge.language) for s in knowledge.sections]
    if knowledge.terms:
        parts.append(
            f"## {t['terms']}\n"
            + "\n".join(f"- **{_line(g.term)}:** {_line(g.definition)}" for g in knowledge.terms)
        )
    if sources:
        parts.append(
            f"## {t['source_list']}\n"
            + "\n".join(f"- [{s.id}] {s.title}{f' — {s.uri}' if s.uri else ''}" for s in sources)
        )
    return "\n\n".join(parts) + "\n"


def concept_markdown(knowledge: TopicKnowledge, concept_id: str) -> str:
    """Agent 3'ün gördüğü kısım: genel bakış + kavramın bölümü."""
    section = knowledge.section(concept_id)
    return overview_markdown(knowledge) + "\n\n" + section_markdown(section, knowledge.language)
