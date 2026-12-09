"""Karar matrisi: Pareto sınırı ve plandaki karar kuralları (LLM yok)."""

from tutor_eval.metrics.decision import canonical, pareto, recommend, win_prob


def test_pareto_and_helpers():
    rows = [
        {"model": "a", "q": 0.9, "s": 50},
        {"model": "b", "q": 0.8, "s": 10},
        {"model": "c", "q": 0.7, "s": 20},  # b'den hem kötü hem yavaş
        {"model": "d", "q": None, "s": 5},
    ]
    assert pareto(rows, "q", "s") == {"a", "b"}
    assert win_prob(0) == 0.5 and win_prob(None) is None
    assert canonical("alibaba:deepseek-v4.1-flash-1017") == "alibaba:deepseek-v4.1-flash"


def test_recommend_rules():
    def cfg(m, q, wait, cost, domestic=False):
        return {
            "model": m,
            "quality_agent3": q,
            "wait_s": wait,
            "cost_per_lesson": cost,
            "domestic": domestic,
        }

    configs = [
        cfg("x:best_slow", 0.95, 400, 0.5),  # 3 dk'yı aşıyor: varsayılan olamaz
        cfg("x:good", 0.90, 170, 0.2),
        cfg("x:fast", 0.82, 60, 0.3),  # 0,90 × 0,9 = 0,81 eşiğinin üstünde
        cfg("x:cheap_bad", 0.50, 30, 0.01),
        cfg("local:m", 0.30, 900, 0.0, domestic=True),
    ]
    r = recommend(configs)
    assert r["default"] == "x:good" and r["quality_floor"] == 0.81
    assert r["fast"] == "x:fast" and r["cheap"] == "x:good"
    assert r["domestic"] == "local:m" and r["local"] == "local:m"
