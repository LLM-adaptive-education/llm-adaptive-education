# Hakem orkestratörü talimatı

> **4 Aralık'tan beri tam çalıştırma orkestratörsüz yapılır:** `uv run python -m tutor_eval.judge run GÖREV HAKEM [--set all|repeat|…] [--max-groups G] [--parallel 4]` (`judge/runner.py`). Betik aşağıdaki döngünün aynısını kodla yürütür (her grup temiz bağlamlı ayrı bir `claude -p`, aynı prompt, yalnızca Read/Write, tam model kimliği) ve sonda `validate` çalıştırır. Geçersiz cevaplar için karar (düzeltme ya da `retire`) yine bu dosyadaki kurallarla elle verilir. Neden: Opus orkestratör kalibrasyonda kotanın yarısından fazlasını harcadı (docs/degerlendirme_plani.md, "Orkestratörsüz çalıştırma"). Bu talimat kalibrasyonun nasıl yapıldığının kaydıdır.

Bu dosya, hakem değerlendirmesini yürüten Claude Code oturumunun (orkestratör) izlediği adımlardır. Yöntem ve kararlar: [docs/degerlendirme_plani.md](../../docs/degerlendirme_plani.md) ("Hakem çalıştırma yöntemi"), ölçütler: [docs/hakem_rubrigi.md](../../docs/hakem_rubrigi.md). Komutlar `backend/` klasöründen çalışır.

## Kurallar

- Subagent'a yalnızca madde dosyasının yolunu ve cevap yolunu ver. Maddenin hangi modelden geldiğini söyleme; `items.jsonl`, `variables/`, `runs/eval/` içeriğini subagent'a verme.
- Ham cevap (`answers/…`) silinmez ve elle değiştirilmez. Düzeltme yalnızca `fixed/` altına, not dosyasıyla yazılır ve hakemin kararını (etiket, puan, kazanan) asla değiştirmez.
- Bir aşama bitince kullanıcıya rapor ver ve onay bekle (aşağıdaki "Sıra").
- Kota sınırına yaklaşınca yeni grup başlatma; iş kaldığı yerden sürer (cevabı olan madde yeniden verilmez).

## Bir grubun döngüsü

1. Sıradaki maddeler:
   ```
   uv run python -m tutor_eval.judge next GÖREV HAKEM --set KÜME --n N
   ```
   Çıktı `{"item": …, "answer": …}` listesidir. Liste boşsa o küme bitmiştir.
2. Subagent başlat (Agent aracı; `subagent_type: general-purpose`; `model`: `haiku` ya da `sonnet`, hakemle aynı). Prompt:
   > Sen bir değerlendirme hakemisin. Aşağıdaki her madde için: madde dosyasını Read ile oku, içindeki talimatı uygula ve cevabını yalnızca dosyadaki "Cevap biçimi"ne uyan tek bir JSON nesnesi olarak, verilen cevap yoluna Write ile yaz (kod çiti ya da açıklama ekleme). Yalnızca Read ve Write araçlarını kullan: Bash, arama ya da başka hiçbir araç (MCP araçları dahil) kullanma; başka hiçbir dosyayı okuma ya da yazma. Kanıt alıntılarını madde dosyasındaki metinden birebir kopyala. Maddeleri birbirinden bağımsız değerlendir. Bitince yalnızca yazdığın dosyaların yollarını listele.
   > 1. madde: `<item>` → cevap: `<answer>`
   > 2. …
   Subagent'ın döngüsünde Read ve Write dışında bir araç çağrısı görürsen grubun `log` notuna yaz.
3. Grubu kaydet:
   ```
   uv run python -m tutor_eval.judge log GÖREV HAKEM ID1 ID2 … [--note "…"]
   ```
   (`--set repeat` gruplarında HAKEM yerine `haiku_r2` / `sonnet_r2` yaz.)
4. Birkaç gruptan sonra doğrula:
   ```
   uv run python -m tutor_eval.judge validate GÖREV HAKEM [--repeat]
   ```
   Kod çitine sarılmış cevap otomatik düzeltilir (not yazılır). Kalan `invalid` maddeler için:
   - Hata yalnızca biçimdeyse (JSON sözdizimi, alan adının yazımı, `"Yes"` gibi etiket yazımı): ham cevabı `fixed/<hakem>/<id>.json` olarak düzeltilmiş hâliyle yaz, yanına `<id>.note.md` içinde ne değiştiğini bir cümleyle yaz, yeniden doğrula.
   - Karar eksik ya da kurala aykırıysa (bir maddeye cevap yok, `na` verilemeyen yerde `na`, gerekçesiz `no`): düzeltme yapma. `retire` ile ham cevabı kenara al (silinmez, `.invalid_<n>.json` olur), madde yeniden `next` listesine girer.

Aynı anda en fazla 4 subagent çalıştır.

| Görev | Hakem | Grup büyüklüğü (`--n`) |
| --- | --- | --- |
| `judge_faithfulness` | haiku | 4 |
| `judge_faithfulness_verify` | sonnet | 4 |
| `judge_segment_checklist` | sonnet (4 Aralık kalibrasyonundan sonra) | 5 |
| `judge_lesson_checklist` | haiku | 3 |
| `judge_storyboard_checklist` | haiku | 3 |
| `judge_pairwise_segment` | sonnet | 5 |
| `judge_pairwise_storyboard` | haiku (6 Aralık; kalibrasyonda sonnet de) | 3 |
| `judge_tone` | haiku | 10 |
| `solver` | haiku | 4 |

## Sıra

1. **Hazırlık:** `uv run python -m tutor_eval.judge prepare` (bir kez; yeniden çalıştırmak yalnızca yeni maddeleri ekler).
2. **Pilot:** `--set pilot` ile `judge_faithfulness`, `judge_segment_checklist` (her biri 10) ve `judge_pairwise_segment` (20); **iki hakemle de**. Sonra `validate`, `status`, ve kullanıcıya rapor: kota tüketimi, şema hatası oranı, gerekçelerin makullüğü, prompt sorunları. Kullanıcı onaylamadan devam etme.
3. **Kalibrasyon kümesi:** `--set calib` ile bütün hakem görevleri, iki hakemle de (çözücü hariç). Sadakat için önce aşama 1 (`haiku` ve `sonnet`), sonra `prepare-verify` ve aşama 2. Bitince kullanıcıya rapor; insan etiketlemesi bu kümeyle yapılır (hakem cevapları etiketleyenlere gösterilmez).
3b. **Bilinen hata ekleme:** `uv run python -m tutor_eval.judge prepare-perturb` (bir kez; maddeler kodla bozulmuş kopyalardır, doğru cevap bilinir). Sonra `--set perturb` ile **iki hakemle de**: `judge_faithfulness` (30), `judge_segment_checklist` (30), `judge_pairwise_segment` (20). Sadakatte önce aşama 1 (`haiku` ve `sonnet`), sonra `prepare-verify` ve aşama 2 (`judge_faithfulness_verify`, `sonnet`, `--set perturb`; kalibrasyonda da aynı: `--set calib`). Subagent'a maddenin bozuk olduğunu söyleme; prompt aynıdır. Bitince kullanıcıya yalnızca `aggregate` çıktısındaki `perturb` bölümünü raporla.
4. **Tam çalıştırma:** `--set all`, yalnızca varsayılan hakemle (tablodaki). Kalibrasyonda bir görev için hakem değiştiyse o görevde yeni hakem kullanılır. Sadakat: önce bütün aşama 1, sonra `prepare-verify`, sonra aşama 2.
5. **Tekrar kümesi:** `--set repeat`, varsayılan hakemle (cevaplar `answers/<hakem>_r2/`).
6. **Puanlar:** `uv run python -m tutor_eval.judge aggregate --write` → `eval/judge/scores.json`.

Durum her zaman: `uv run python -m tutor_eval.judge status`.
