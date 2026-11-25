"""Kavram haritası: `ConceptMap`.

Hiyerarşiktir (karar, 12 Kasım): konu kök; altında ana kavramlar (`parent_id` yok), her ana
kavramın altında alt kavramlar (`parent_id` = ana kavram). İki düzey vardır. Ön koşullar sırayı
belirler; yan bağlantılar (`links`) etiketlidir ve sırayı belirlemez (P43). Ön koşul döngüsü
reddedilmez (karar, 12 Kasım): ilişkiler korunur, döngü yalnızca sıra hesaplanırken kırılır."""

from typing import Literal

from pydantic import Field, model_validator

from .common import Id, Language, SourceRef, Strict


class Concept(Strict):
    id: Id
    name: str
    definition: str = Field(description="Bir-iki cümlelik kısa tanım.")
    source_refs: list[SourceRef] = Field(default_factory=list)
    parent_id: Id | None = Field(
        default=None, description="Alt kavramsa ana kavramın id'si; ana kavramsa None."
    )


class Prerequisite(Strict):
    """`prerequisite_id` bilinmeden `concept_id` anlaşılamaz."""

    prerequisite_id: Id
    concept_id: Id


LinkKind = Literal[
    "special_case_of", "uses", "confused_with", "contrasts_with", "example_of", "related"
]
"""Yan bağlantı türleri: özel hâli, kullanır, karıştırılır, karşıtı, örneği, ilişkili."""


class ConceptLink(Strict):
    """Sırayı belirlemeyen, etiketli ilişki: "`source_id`, `target_id`'nin <kind>'ıdır"."""

    source_id: Id
    target_id: Id
    kind: LinkKind
    description: str = Field(description="İlişkiyi açıklayan bir cümle.")


class ConceptMap(Strict):
    topic: str
    language: Language
    concepts: list[Concept] = Field(min_length=1)
    prerequisites: list[Prerequisite] = Field(default_factory=list)
    links: list[ConceptLink] = Field(default_factory=list)

    @model_validator(mode="after")
    def _graph(self) -> "ConceptMap":
        ids = [c.id for c in self.concepts]
        if len(set(ids)) != len(ids):
            raise ValueError("kavram id'leri benzersiz olmalı")
        by_id = {c.id: c for c in self.concepts}
        for c in self.concepts:
            if c.parent_id is None:
                continue
            parent = by_id.get(c.parent_id)
            if parent is None:
                raise ValueError(f"bilinmeyen ana kavram: {c.parent_id}")
            if parent.parent_id is not None:
                raise ValueError(f"alt kavramın alt kavramı olamaz: {c.id}")
        for e in self.prerequisites:
            for cid in (e.prerequisite_id, e.concept_id):
                if cid not in by_id:
                    raise ValueError(f"ön koşul ilişkisinde bilinmeyen kavram: {cid}")
            if e.prerequisite_id == e.concept_id:
                raise ValueError(f"kavram kendisinin ön koşulu olamaz: {e.concept_id}")
            if self.main_of(e.prerequisite_id) == self.main_of(e.concept_id) and (
                by_id[e.prerequisite_id].parent_id is None or by_id[e.concept_id].parent_id is None
            ):
                raise ValueError(
                    f"ana kavram ile kendi alt kavramı arasında ön koşul olamaz: "
                    f"{e.prerequisite_id} → {e.concept_id}"
                )
        for link in self.links:
            for cid in (link.source_id, link.target_id):
                if cid not in by_id:
                    raise ValueError(f"yan bağlantıda bilinmeyen kavram: {cid}")
            if link.source_id == link.target_id:
                raise ValueError(f"kavram kendisine bağlanamaz: {link.source_id}")
        return self

    # --- Yapı -------------------------------------------------------------

    def concept(self, concept_id: str) -> Concept:
        return next(c for c in self.concepts if c.id == concept_id)

    def main_concepts(self) -> list[Concept]:
        return [c for c in self.concepts if c.parent_id is None]

    def children(self, concept_id: str) -> list[Concept]:
        return [c for c in self.concepts if c.parent_id == concept_id]

    def main_of(self, concept_id: str) -> str:
        """Alt kavramın ana kavramı; ana kavram kendisidir."""
        return self.concept(concept_id).parent_id or concept_id

    def prerequisites_of(self, concept_id: str) -> list[str]:
        return [e.prerequisite_id for e in self.prerequisites if e.concept_id == concept_id]

    def requires(self, concept_id: str) -> set[str]:
        """Kavramın geçişli olarak gerektirdiği kavramlar: ön koşulları ve alt kavramları (P44)."""
        direct: dict[str, set[str]] = {c.id: set() for c in self.concepts}
        for e in self.prerequisites:
            direct[e.concept_id].add(e.prerequisite_id)
        for c in self.concepts:
            if c.parent_id:
                direct[c.parent_id].add(c.id)
        seen: set[str] = set()
        stack = list(direct[concept_id])
        while stack:
            cid = stack.pop()
            if cid not in seen:
                seen.add(cid)
                stack.extend(direct[cid])
        return seen

    # --- Sıra -------------------------------------------------------------

    def main_order(self) -> list[str]:
        """Ana kavramların ders sırası (P10). Alt kavramlar arasındaki ön koşullar ana kavramlara
        taşınır. Eşit durumda ve döngüde listedeki sıra korunur (deterministik)."""
        mains = [c.id for c in self.main_concepts()]
        return _toposort(mains, self._lifted_edges())[0]

    def children_order(self, concept_id: str) -> list[str]:
        """Ana kavramın alt kavramları, kendi aralarındaki ön koşul sırasıyla."""
        kids = [c.id for c in self.children(concept_id)]
        inside = set(kids)
        edges = [
            (e.prerequisite_id, e.concept_id)
            for e in self.prerequisites
            if e.prerequisite_id in inside and e.concept_id in inside
        ]
        return _toposort(kids, edges)[0]

    def cycle(self) -> str | None:
        """Ön koşullarda (kavram düzeyinde ya da ana kavramlara taşınmış halde) döngü varsa
        açıklaması; yoksa None."""
        ids = [c.id for c in self.concepts]
        edges = [(e.prerequisite_id, e.concept_id) for e in self.prerequisites]
        if _toposort(ids, edges)[1]:
            return "kavramlar arasında"
        mains = [c.id for c in self.main_concepts()]
        if _toposort(mains, self._lifted_edges())[1]:
            return "ana kavramlar arasında (alt kavramların ön koşulları taşındığında)"
        return None

    def _lifted_edges(self) -> list[tuple[str, str]]:
        edges = []
        for e in self.prerequisites:
            a, b = self.main_of(e.prerequisite_id), self.main_of(e.concept_id)
            if a != b:
                edges.append((a, b))
        return edges


def _toposort(nodes: list[str], edges: list[tuple[str, str]]) -> tuple[list[str], bool]:
    """Kahn algoritması: (sıra, döngü var mı). Eşit durumda `nodes` sırası korunur. Döngüde
    takılınca kalanlardan listede ilk gelen alınır (gelen ilişkileri sıra için yok sayılır)."""
    position = {n: i for i, n in enumerate(nodes)}
    indegree = {n: 0 for n in nodes}
    for _, b in edges:
        indegree[b] += 1
    order: list[str] = []
    placed: set[str] = set()
    broken = False
    while len(order) < len(nodes):
        ready = [n for n in nodes if n not in placed and indegree[n] <= 0]
        if not ready:  # döngü: kalanlardan listede ilk geleni al
            broken = True
            ready = [next(n for n in nodes if n not in placed)]
        n = min(ready, key=position.__getitem__)  # hazır olanlardan listede ilk gelen
        order.append(n)
        placed.add(n)
        for a, b in edges:
            if a == n and b not in placed:
                indegree[b] -= 1
    return order, broken
