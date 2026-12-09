# Örnek çıktılar

Değerlendirme üretiminin ham çıktıları (`runs/`) git'e girmez; bu klasör bir konunun (Newton'ın hareket yasaları) bütün modellerdeki çıktılarını okunabilir Markdown olarak tutar. Raporda niteliksel örnek (alıntı, model karşılaştırması, iki profilin farkı) için. Sonuçların özeti: [docs/degerlendirme_sonuclari.md](../../docs/degerlendirme_sonuclari.md).

Üreten: `cd backend && uv run python scripts/export_examples.py --topic newton` (`runs/` gerekir).

| Yol | İçerik |
| --- | --- |
| `newton/temel/` | Agent 2 ve 3'ün girdisi olan Gemini konu paketi: kavram haritası, ön ve son test (JSON), `konu_bilgisi.md` |
| `newton/agent1/<model>.md` | her modelin kavram haritası (ana → alt kavramlar, ön koşullar, yan bağlantılar) ve ön testi (doğru şık ✓); 1. tekrar |
| `newton/plan_a.md`, `plan_b.md` | planlayıcının iki sahte öğrenciye verdiği plan: alt kavram derinlikleri (`recap`, `standard`, `detailed`), hedef süreler, ön testte yanlış yapılan sorular. Agent 2/3'te bütün modeller bu planla çalıştı |
| `newton/agent2/<model>.md` | senaryo (profil a, 1. tekrar): segment başına slaytlar, ana noktalar, örnek ve görsel fikri |
| `newton/agent3/<model>_<profil>.md` | ders metni: sahne sahne ekran yazıları (`> Ekran`) ve seslendirme (`-`) |
| `newton/e2e/` | uçtan uca birleşimler B, C, D (`scripts/e2e_combos.py`, 8 Aralık) ve süre/maliyet raporu |

Profiller: a lise, futbol, yavaş ve temelden, samimi-esprili ton; b üniversite, müzik, hızlı ve özet, resmi ton. Model klasör adları `sağlayıcı__model` biçimindedir (`alibaba__deepseek-v4.1-flash-1017`, Agent 3'te kullanılan tarihli sürümdür).
