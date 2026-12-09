"""P44 aday kuralları (docs/degerlendirme_plani.md, D4): yalnızca simülasyonda karşılaştırmak için.
Sistem bu modülü kullanmaz. Karşılaştırma sonucu B seçildi (karar, 4 Aralık) ve
`tutor.pipeline.assessment` içinde kodlandı; sonuçlar `eval/inference/rules.json`.

- `system`: sistemin kendi puanlaması (`tutor.pipeline.assessment.score`); 4 Aralık'tan beri B.
- `old`: 12 Kasım–4 Aralık arasındaki kural: gerektirdiği bir kavram tamamen yanlışsa 0.
  Karşılaştırma yeniden üretilebilsin diye burada ayrıca tutulur (sistemin eski koduyla aynı
  sonucu verdiği 19 080 simüle cevapta doğrulandı).
- `A`: çıkarım yalnızca "biliniyor" yönünde yayılır; çıkarımla 0 verilmez, kanıtı olmayan kavram
  ölçülmemiş kalır (planlayıcıda `standard`).
- `B`: çıkarımla "bilinmiyor" denen kavram 0 değil kısmi (0,5) sayılır, yani `standard`; `detailed`
  yalnızca doğrudan yanlış cevaplanan kavrama verilir.
- `C`: "bilinmiyor" yayılması için gerektirilen kavramlarda en az iki ayrı yanlış soru gerekir;
  tek yanlış soruda kavram ölçülmemiş kalır.
- `D`: birden çok kavramı ölçen yanlış soru, kavramlarının her birine 0 değil kısmi kanıt verir
  (k kavramlı soruda 1 − 1/k; yanlışın bir kavramdan gelmesi beklenir). Çıkarım bugünkü gibidir.

Ana kavram puanı her kuralda bugünkü gibi alt kavramların (ve varsa kendi doğrudan ölçümünün)
ortalamasıdır.
"""

from collections import defaultdict

from tutor.pipeline.assessment import score
from tutor.schemas import Answer, Assessment, ConceptMap

RULES = ("old", "A", "B", "C", "D")
PARTIAL = 0.5  # B: çıkarımla "bilinmiyor"un puanı (planlayıcıda `standard`)


def _results(test: Assessment, answers: list[Answer]) -> list[tuple[list[str], bool]]:
    """Soru başına (ölçtüğü kavramlar, doğru mu). Cevaplanmayan soru yanlış sayılır."""
    by_question = {a.question_id: a for a in answers}
    out = []
    for q in test.questions:
        a = by_question.get(q.id)
        chosen = q.options[a.option_index] if a and a.option_index is not None else None
        out.append((list(q.concept_ids), chosen is not None and chosen.correct))
    return out


def _direct(results: list[tuple[list[str], bool]], partial: bool) -> dict[str, float]:
    values: dict[str, list[float]] = defaultdict(list)
    for concepts, ok in results:
        k = len(concepts)
        wrong = 1 - 1 / k if partial and k > 1 else 0.0
        for cid in concepts:
            values[cid].append(1.0 if ok else wrong)
    return {cid: round(sum(v) / len(v), 3) for cid, v in values.items()}


def infer(
    rule: str, cmap: ConceptMap, test: Assessment, answers: list[Answer]
) -> tuple[dict[str, float], list[str]]:
    """(puanlar, çıkarımla bulunanlar); `tutor.pipeline.assessment.score` ile aynı biçimde."""
    if rule == "system":
        result = score(test, "lr_sim", answers, cmap)
        return result.concept_scores, result.inferred
    if rule not in RULES:
        raise ValueError(f"bilinmeyen kural: {rule}")
    results = _results(test, answers)
    known_ids = {c.id for c in cmap.concepts}
    direct = {c: v for c, v in _direct(results, rule == "D").items() if c in known_ids}
    requires = {c.id: cmap.requires(c.id) for c in cmap.concepts}
    mastered = {c for c, v in direct.items() if v >= 1.0}
    failed = {c for c, v in direct.items() if v <= 0.0}
    wrong_questions = [set(concepts) for concepts, ok in results if not ok]

    scores: dict[str, float] = {}
    inferred: list[str] = []
    for c in cmap.concepts:
        if c.id in direct:
            scores[c.id] = direct[c.id]
            continue
        if any(c.id in requires[d] for d in mastered):
            scores[c.id] = 1.0
            inferred.append(c.id)
            continue
        evidence = requires[c.id] & failed
        if not evidence or rule == "A":
            continue
        if rule == "B":
            scores[c.id] = PARTIAL
        elif rule == "C":
            if sum(bool(q & evidence) for q in wrong_questions) < 2:
                continue
            scores[c.id] = 0.0
        else:  # old, D
            scores[c.id] = 0.0
        inferred.append(c.id)

    for main in cmap.main_concepts():
        kids = [scores[k.id] for k in cmap.children(main.id) if k.id in scores]
        if not kids:
            continue
        values = kids + ([direct[main.id]] if main.id in direct else [])
        scores[main.id] = round(sum(values) / len(values), 3)
        if main.id in inferred:
            inferred.remove(main.id)
    return scores, inferred
