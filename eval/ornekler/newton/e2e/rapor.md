# Uçtan uca birleşimler (newton)

Bekleme: konu = Agent 1; ders = senaryo + segmentler (segmentler en çok 3'er paralel; medya dahil, ses sahte TTS ise neredeyse 0). Maliyet liste fiyatıyla (`tutor_eval.metrics.system.PRICES`).

| Birleşim | Agent 1 / 2 / 3 | Konu (sn) | Ders a (sn) | Ders b (sn) | Toplam a (sn) | Maliyet konu | Maliyet ders a | Maliyet ders b | Hatalı çağrı |
|---|---|---|---|---|---|---|---|---|---|
| B | gpt-6.1-terra / deepseek-v4.1-flash / gpt-6.1-terra | 109.3 | 139.4 | 70.0 | 248.7 | 0.0513 | 0.1591 | 0.0941 | 0 |
| C | gpt-6.1-terra / gpt-6-luna / gpt-6.1-terra | 109.3 | 131.0 | 75.7 | 240.3 | 0.0513 | 0.134 | 0.0815 | 0 |
| D | gpt-6-luna / deepseek-v4.1-flash / gpt-6-luna | 66.0 | 117.3 | 49.4 | 183.3 | 0.0061 | 0.0341 | 0.0164 | 0 |
