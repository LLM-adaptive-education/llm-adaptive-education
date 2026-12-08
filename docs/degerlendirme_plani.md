# Değerlendirme Planı

Tarih: 2026-11-26 · Amaç: Sistemi ve kullandığı modelleri [degerlendirme_metrikleri.md](degerlendirme_metrikleri.md)'deki metriklerle nasıl ölçeceğimizi; hangi modellerin hangi rolde deneneceğini ve işlerin sırasını belirlemek · Durum: taslak, onay bekliyor

Bu dosya bir plandır. Sonuçlar `eval/<alan>/` altına (puanlar, özet) ve bulgular [deneme_bulgulari.md](deneme_bulgulari.md)'ye yazılır. Bir sonuç kararı değiştirecekse (ör. varsayılan model) önce [sistem_tasarimi.md](sistem_tasarimi.md) güncellenir.

## Cevaplanacak sorular

1. **Sistem işe yarıyor mu?** Öğrenci dersten sonra daha çok biliyor mu? Ön test çıkarımı (P44) doğru mu? Kişiselleştirme dersleri gerçekten farklılaştırıyor mu?
2. **Hangi durumda hangi model uygun?** Her model Agent 1 (kavram haritası + testler), Agent 2 (senaryo) ve Agent 3 (segment metni) rollerinde ayrı ayrı ölçülür: kalite, süre ve maliyet. Sonuç bir karar matrisidir (D9): varsayılan, en hızlı, en ucuz, yurt içi/veri gizliliği, internetsiz (yerel), konu türü (sözel, sayısal) ve kaynak uzunluğu için önerilen model. Açık ağırlıklı modellerde ölçek büyüdükçe kalite nasıl değişiyor?
3. **Ton seçimi (samimi ve esprili / samimi ama ciddi / resmi) eğitime katkı sağlıyor mu?** Önce ton gerçekten metne yansıyor mu ve içerik kalitesini bozuyor mu (otomatik); sonra öğrencinin kendi seçtiği tonla aldığı ders, seçmediği tonla aldığı derse göre kazanım, motivasyon ve tercih açısından farklı mı (pilot). Ayrıntı: D10.
4. **Mod B kaynakları yeterli mi?** Kaynak kalitesi ve kapsam taşması (D6).

Ses (TTS) ayrıca ölçülmez (karar, 26 Kasım): tek sağlayıcı var (EVREN `voxcpm2`), karşılaştırılacak alternatif yok ve bilinen sorun (ses tutarlılığı) ölçmekle değil sağlayıcı değiştirmekle çözülür. Pilotta 2–3 anket sorusu ve 2–3 dersin elle dinlenmesi yeterli (D8). Sabit sesli yeni bir TTS sağlayıcısı denenirse o zaman iki sağlayıcı aynı metinlerle karşılaştırılır (Whisper ile WER, ses tutarlılığı, kısa dinleme testi).

## Genel düzen: önce üret, sonra değerlendir

Üretim ve değerlendirme birbirinden bağımsız iki aşamadır (karar, 26 Kasım).

1. **Üretim:** Bütün üretici modeller sistemin kendi hattıyla çalıştırılır; çıktılar ve kayıtlar `runs/eval/` altına yazılır. Hakem yoktur.
2. **Değerlendirme:** Ayrı betikler `runs/eval/`'i okur ve puanlar. Hakem modeli, rubrik ya da metrik değişirse dersler yeniden üretilmeden yeniden puanlanır. Hangi hakemin ve ne kadar bütçenin kullanılacağına çıktılar görüldükten sonra karar verilir (karar, 3 Aralık: Claude Sonnet ve Haiku, Claude aboneliğinden; bkz. [Hakem çalıştırma yöntemi](#hakem-çalıştırma-yöntemi-karar-3-aralık)).

Hakem ders üretim hattının bir aşaması değildir; öğrencinin gördüğü hiçbir şeyi değiştirmez (sistem_tasarimi.md: "LLM-as-judge: Sadece değerlendirme setinde"). Hakem prompt'ları ve çıktı şemaları `tutor_eval` paketindedir (`prompts/tr/judge_*.md`, `judge/models.py`). Hakem çağrıları `providers/` üzerinden değil, Claude Code oturumunda subagent'larla yapılır; çıktılar kodla şemaya göre doğrulanır (CLAUDE.md kural 5'in değerlendirmeye özgü istisnası; bkz. Hakem çalıştırma yöntemi).

| Aşama | Ne | LLM |
| --- | --- | --- |
| Hazırlık | Kayıt ve manifest altyapısı, `local` sağlayıcısı, konu seti, prompt'ların dondurulması | Yok |
| **Üretim** | Aşağıdaki 5 adım; çıktılar `runs/eval/` altına | Üretici modeller |
| Yedek | `runs/eval/` arşivi ortak bir yere | Yok |
| **Değerlendirme** | Önce kodla ölçülenler, sonra çözücüler ve hakem | Çözücüler, hakem |
| Karar | Karar matrisi (D9), uçtan uca birleşimler | Az |
| Pilot | Seçilen yapılandırmayla (D8) | Seçilen model |

### Üretimin sırası

Agent 2 ve Agent 3'ü ayrı ölçmek için Gemini'nin konu paketi ve senaryosu sabit girdi olarak kullanılır; bu yüzden üretim aşamalıdır:

1. **Agent 1:** bütün modeller, 6 konu × 3 tekrar.
2. **Agent 2:** bütün modeller, Gemini'nin konu paketi ve 2 profilin ders planıyla, 2 tekrar.
3. **Agent 3:** bütün modeller, Gemini'nin senaryosuyla, 1 tekrar (eval-v1.1; önce 2).
4. **Ton:** bütün modeller, aynı plandan 3 tonda (Agent 2 + Agent 3); 3 konuda: İpek Yolu (ortaokul sözel), Türev (lise sayısal), İSG (mesleki) (eval-v1.1; önce 6 konu).
5. **Mod B:** yalnızca Gemini, 6 konu adı, 1 tekrar (eval-v1.1; önce 2).

**eval-v1.1 (26 Kasım, bütçe):** Gemini Agent 1'de çağrı başına çıktı tahminin ~3 katı çıktı (15–34 bin token, yaklaşık yarısı düşünme; 18 çalıştırma 1,03 $). Bu yüzden yukarıdaki tekrarlar azaltıldı ve Gemini Agent 2'den itibaren Batch API ile (yarı fiyatına) üretilir: `run --batch`. Batch çağrılarının süresi kuyruk beklemesidir; Gemini'nin hızı Agent 1'in normal çağrılarından ve normal modda küçük bir Agent 2/3 örneğinden ölçülür, sistem tablosu batch çağrılarını süreye katmaz. Batch API `response_json_schema`'yı yok sayıyor; batch'te şema `response_schema` ile verilir (ifadesi biraz farklı, raporda belirtilir). Agent 1 ayarları değişmedi; Agent 1 çıktıları eval-v1 ile üretildi.

**eval-v1.2 (26 Kasım, model listesi):** OpenAI modelleri (`gpt-4.1`, `gpt-4o-mini`) bütçe kararına kadar üretimden çıkarıldı. Qwen API modelleri Alibaba Cloud Model Studio'dan (`alibaba:` sağlayıcısı, uluslararası uç; yeni hesaba model başına 1M token ücretsiz kota): `qwen3.8-flash` (ücretli, $0,15 / $0,47) ve `qwen4-max` (1M ücretsiz kota, 79 gün; kota bitince durur), düşünme kapalı. Deneme (26 Kasım): `response_format: json_schema` yalnızca `qwen3.8` ailesinde uygulanıyor; `qwen3.5-flash/plus` şemayı modele iletmiyor, `qwen3.5-27b` tutarsız. EVREN `qwen3.8-flash-next` çıkarıldı (Alibaba `qwen3.8-flash` ile aynı model). Qwen3.5-9B (Kaggle'da vLLM 0.34 sunucusu açılmadı; Alibaba'da yok) ve Qwen2.5-32B (Kaggle'da yavaş, eski nesil) çıkarıldı; Kaggle'da Qwen2.5-7B ve 14B kalır (internetsiz senaryo ve yerel donanım hızı). Sıra: bütün modellerin Agent 1/2/3'ü, sonra ton, en son Mod B.

**EVREN sınırı (27 Kasım):** Yoğunlukta hesap bütün EVREN modellerinde toplam en fazla 4, yoğun bir modelde en fazla 2 eşzamanlı istek açabiliyor (aşılırsa 429 `fair_share_limit_exceeded`); `glm-5.3` ayrıca sık sık 503 "model dolu" dönüyor. İlk denemede (3 model × 3 iş, Agent 3'te iş başına ~5 paralel segment) isteklerin çoğu bu yüzden başarısız oldu. EVREN istemcisi artık eşzamanlı isteği sınırlar (`EVREN_MAX_CONCURRENCY=4` toplam, `EVREN_MAX_PER_MODEL=2` model başına) ve 429/503'te EVREN'in bildirdiği süre kadar bekleyip yeniden dener; bekleme süresi `wait_ms` olarak kaydedilir ve hız ölçümünden çıkarılır. Bu sınır uygulamayı da ilgilendirir: EVREN seçilirse Agent 3'ün paralel segmentleri sıraya girer. Yoğunlukta tek bir Agent 1 cevabı 8–13 dk sürdü; zaman aşımı 1200 sn'ye çıkarıldı. `glm-5.3` yoğunlukta kullanılamadı (18 Agent 1 denemesinin hepsi 429/503); EVREN üretiminden çıkarıldı, `deepseek-v4.1-flash` ve `gemma-4-31b` ile devam edildi.

**eval-v1.7 (30 Kasım, OpenAI Batch):** OpenAI modelleri (`gpt-6-luna`, `gpt-6.1-terra`; düşünme kapalı, `OPENAI_REASONING_EFFORT=none`) Agent 1'den itibaren bütün adımlarda Batch API ile (yarı fiyatına) üretilir: `run --batch` artık Gemini ve OpenAI'yi birlikte kapsar (`llm_batch()`, `providers/llm/openai_batch.py`). OpenAI'de batch isteğinin gövdesi normal istekteki (`responses.parse`) ile aynıdır (aynı katı JSON şeması); Gemini'deki şema farkı yoktur. Batch çağrılarının süresi kuyruk beklemesi olduğundan OpenAI modellerinin hızı ölçülmez; raporda belirtilir. Gönderilen OpenAI batch işleri `runs/eval/_batch/openai_<adım>.json` dosyasına yazılır; süreç kapanırsa (bilgisayar kapandı) aynı komut yeniden çalıştırılınca istekler yeniden gönderilmez, cevaplar OpenAI'de süren ya da biten işlerden alınır. Tek istekli denemede batch 5–7,5 saat sürdü (30 Kasım). 1 Aralık'ta izleme sırasında bir bağlantı kopması bütün istekleri başarısız saydırdı ve istekler ikinci kez gönderildi (kopyalar hiç işlenmeden iptal edildi); artık geçici sorgu hataları yeniden denenir, istek yeniden gönderilmez. `--no-wait` (gönder ve çık, yalnızca OpenAI): istekler gönderilir, süreç cevap beklemeden biter; aynı komut daha sonra çalıştırılınca gelen cevaplar alınır, gerekirse (şemaya uymayan cevap) yeni istek gönderilir. Batch'te bir dersin bütün segmentleri aynı anda istenir.

Teknik eleme üretim sırasında kendiliğinden kaydedilir (bkz. Eleme). Kalite elemesi yapılmaz.

### Değerlendirmeden önce yapılamayanlar

- Uçtan uca model birleşimleri (D9): hangi birleşimin deneneceği karar matrisinden çıkar.
- Pilot (D8): yapılandırma değerlendirmeden sonra seçilir.
- Gözden geçirici (reviewer) agent: yalnızca değerlendirme gerekli gösterirse eklenir.

## Ortak düzen

- **Konu seti:** Mevcut 3 konu (`eval/concept_maps/topics/`: fotosentez, kurtulus_savasi, newton) + 3 yeni konu: bir matematik (ör. türev), bir kısa kaynak (3–5 paragraf), bir uzun kaynak (birden çok sayfalık PDF/HTML). Toplam 6 konu, Mod A, kaynaklar sabit dosyalar.
- **Profiller:** Üretim için 2 öğrenci profili (KT2'deki gibi farklı ön test sonuçları ve tercihler). Simülasyon (D4) için 4 sahte bilgi durumu: hiçbir şey bilmiyor, temel bilgili, kısmi, ileri.
- **Her model ayrı ayrı:** Eleme turunu geçen her model üç rolün hepsinde çalıştırılır (yalnızca "en iyiler" değil). Elenen model de karar matrisinde nedeniyle yer alır.
- **Eleme:** Yalnızca teknik nedenle: ilk konunun 3 denemesinin hiçbirinde geçerli JSON yok ya da tek çağrı 10 dakikayı aşıyor. Kalite düşüklüğü eleme nedeni değildir.
- **Yalıtım:** Agent 2/3 karşılaştırmasında herkes aynı Agent 1 çıktısını (aynı konu paketi, aynı ders planı) alır; yalnızca ölçülen rolün modeli değişir.
- **Dondurma:** Üretim boyunca prompt'lar ve kod değişmez; bütün modeller aynı commit'te çalışır. Üretim sırasında bir prompt düzeltilirse önceki çıktılar karşılaştırılamaz olur ve baştan üretilir.
- **Kayıt:** Her çalıştırma `runs/eval/<adım>/<konu>/<model>/<tekrar>/` altında şunları tutar:
    - girdiler: kaynak, konu paketi, ders planı, profil, ton
    - her aşamanın çıktı JSON'u
    - `manifest.json`: sağlayıcı, model, ayarlar, git commit, tarih; yerel modelde GPU ve nicemleme
    - `llm_calls.jsonl`, `timings.json`, `llm_warnings/`
    - hata (geçersiz JSON, zaman aşımı): hata da sonuçtur, silinmez
- **Süre ölçümü:** Her çağrıda toplam süre, girdi/çıktı/düşünme token'ı, saniye başına çıktı token'ı, yeniden deneme sayısı, cevabı veren model sürümü. İlk token süresi ölçülmez: istemciler cevabı akışla almıyor ve JSON çıktıda kullanıcı zaten cevabın tamamını bekliyor. Aşama süresi ayrıca ölçülür (Agent 3 paralel çalıştığı için aşama süresi çağrı sürelerinin toplamı değildir; sağlayıcının eşzamanlı çağrı sınırı burada görünür). Yerel modellerin süreleri yalnızca aynı donanımdaki modellerle karşılaştırılır. Raporlanan değer medyan ve 90. yüzdelik.
- **Yedek:** `runs/` git'e girmez. Üretim bitince `runs/eval/` sıkıştırılıp ortak bir yere yedeklenir; kaybolursa yeniden üretmek günler ve bütçe ister.
- **Sonuçlar:** Puanlar ve özet tablolar `eval/<alan>/scores.json` ve `eval/<alan>/README.md` (git'e girer), `eval/concept_maps/` düzeniyle aynı.

## Modeller

### Üretim (runs) modelleri

Model adları `config.py`'deki `sağlayıcı:model` biçimindedir.

| # | Model | Sağlayıcı | Neden | Agent 1 | Agent 2 | Agent 3 | Ton | Mod B |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | `gemini:gemini-2.5-flash` | Gemini API | Şu anki varsayılan; temel çizgi; Agent 2/3 için sabit girdiyi üretir | ✓ | ✓ | ✓ | ✓ | ✓ |
| 2 | `openai:gpt-4.1` | OpenAI API | Güçlü API referansı | ✓ | ✓ | ✓ | ✓ | |
| 3 | `openai:gpt-4o-mini` | OpenAI API | Ucuz ve hızlı API referansı | ✓ | ✓ | ✓ | ✓ | |
| 4 | `evren:glm-5.3` | EVREN | Yurt içi; 26 Ekim'deki ilk denemede yavaş ve kurallara uyumu zayıftı, sistematik olarak yeniden ölçülür (düşünme kapalı) | ✓ | ✓ | ✓ | ✓ | |
| 5 | `evren:deepseek-v4.1-flash` | EVREN | Yurt içi, hızlı sürüm | ✓ | ✓ | ✓ | ✓ | |
| 6 | `evren:qwen3.8-flash-next` | EVREN | Yurt içi, hızlı sürüm | ✓ | ✓ | ✓ | ✓ | |
| 7 | `evren:gemma-4-31b` | EVREN | Yurt içi, orta boy | ✓ | ✓ | ✓ | ✓ | |
| 8 | `local:Qwen/Qwen2.5-7B-Instruct` | Yerel (vLLM) | Ölçekleme serisi, en küçük | ✓* | ✓ | ✓ | ✓ | |
| 9 | `local:Qwen/Qwen2.5-14B-Instruct` | Yerel (vLLM) | Ölçekleme serisi | ✓* | ✓ | ✓ | ✓ | |
| 10 | `local:Qwen/Qwen2.5-32B-Instruct` | Yerel (vLLM) | Ölçekleme serisi; GPU'ya bağlı | ✓* | ✓ | ✓ | ✓ | |
| 11 | `local:Qwen/Qwen2.5-72B-Instruct` | Yerel (vLLM) | Ölçekleme serisi; güçlü açık referans; GPU'ya bağlı | ✓* | ✓ | ✓ | ✓ | |
| 12 | `local:Qwen/Qwen3.5-9B` | Yerel (vLLM/Ollama) | Yeni nesil küçük model; 8 GB sınıfı donanım | ✓ | ✓ | ✓ | ✓ | |

\* Qwen2.5'in tek seferde üretebildiği yaklaşık 8K token, Agent 1'in 8–12 bin token'lık çıktısına yetmeyebilir; eleme turunda görülür. Yetmezse bu modeller yalnızca Agent 2/3'te ve tonda yer alır.

Yedek: Qwen3.5-9B donanıma sığmazsa yerine `google/gemma-4-E4B-it`. Qwen2.5-32B/72B için GPU yoksa ölçekleme serisi 7B–14B ile sınırlanır; güçlü açık referans `evren:gemma-4-31b` olur.

Kavram haritası değerlendirmesinde ölçülmüş `gpt-5-mini`, Claude Haiku ve `gpt-6.1-terra` sonuçları (`eval/concept_maps/scores.json`) karşılaştırma tablosunda korunur; yeniden çalıştırılmaz.

### Üretim istek tahmini (model başına)

Varsayım: ders başına ortalama 5 segment.

| Adım | Hesap | İstek |
| --- | --- | --- |
| Agent 1 (ilk konunun 3 denemesi eleme turudur) | 6 konu × 3 tekrar | 18 |
| Agent 2 | 6 konu × 2 profil × 2 tekrar | 24 |
| Agent 3 | 24 ders × ~5 segment | ~120 |
| Ton | 6 konu × 3 ton = 18 ders → 18 Agent 2 + ~90 Agent 3 | ~108 |
| **Toplam** | | **~270** |

12 modelde ~3.250 istek: API modellerine (Gemini, OpenAI, EVREN) ~1.900, yerel modellere ~1.350. Gemini'ye ayrıca Mod B için ~24 istek. Kesin sayı, üretim gerçek modellerle başlamadan önce bütün hattın mock sağlayıcıyla bir kez çalıştırılmasıyla bulunur.

Azaltma seçenekleri (gerekirse): ton deneyini 3 konuda yapmak (model başına −54), Agent 3'ü tek tekrarla çalıştırmak (model başına −60).

### Maliyet tahmini (26 Kasım)

Model başına üretim (6 konu): ~270 istek, ~1,2M girdi ve ~0,85M çıktı token'ı (düşünme hariç; 25–26 Kasım Gemini kayıtlarının medyanlarından: Agent 1 ~6K/8K, Agent 2 ~3K/3,5K, Agent 3 ~4K/2,3K; %10 yeniden deneme payı). Fiyatlar 1M token başına girdi/çıktı, 26 Kasım'da kontrol edildi; kullanmadan önce sağlayıcı sayfasından doğrulanmalı.

| Model | Fiyat | Üretim (model başına) | Not |
| --- | --- | --- | --- |
| `gemini-2.5-flash` | $0,30 / $2,50 (çıktıya düşünme dahil) | ~$2,5–4,5 | Düşünme payı bilinmiyor; eleme turunda ölçülür. Mod B araması günde 1.500 istek ücretsiz |
| `gpt-4.1` | $2 / $8 | ~$9 | |
| `gpt-4o-mini` | $0,15 / $0,60 | ~$0,7 | |
| EVREN (4 model) | Kredi | ? | Ücretsiz dönem 1 Kasım'da bitmiş olabilir; kota ve kredi doğrulanmalı |
| Yerel Qwen (Kaggle) | $0 | GPU saati | Bkz. Kaggle |
| Hakem: Claude Sonnet 5.5 ve Haiku 5.5 | Claude aboneliği | $0 (abonelik kotası) | 3 Aralık kararı; önceki API tahmini Sonnet Batch ~$21, Haiku ~$1, ikinci hakem `gpt-4.1` ~$4 idi |

Toplam para: üretim ~$13–15 (EVREN hariç), değerlendirme ~$25–30 (26 Kasım tahmini). 3 Aralık: hakem ve çözücü abonelikten yapılır; değerlendirmenin para maliyeti yoktur.

**Doğrulanmış fiyatlar ve ölçülen ders maliyeti (8 Aralık).** Fiyatlar sağlayıcı sayfalarından (liste fiyatı, Batch indirimi ve ücretsiz kota hariç); ders maliyeti üretimdeki ortalama token sayılarından: Agent 1 + Agent 2 + 5 × Agent 3 (`eval/decision/`). Karar matrisi (D9) bu fiyatları kullanır (`tutor_eval.metrics.system.PRICES`).

| Model | Girdi / çıktı ($/1M) | Ders başına | Not |
| --- | --- | --- | --- |
| `openai:gpt-6-luna` | 0,10 / 0,50 | 0,016 $ | Batch yarı fiyat |
| `alibaba:qwen3.8-flash` | 0,15 / 0,47 | 0,018 $ | International (Singapur); 1M token ücretsiz kota (90 gün) |
| `alibaba:deepseek-v4.1-flash` | 0,30 / 1,20 (gece 0,15 / 0,60) | 0,057 $ | Gündüz 08–22 UTC+8; üretim çağrıları gece tarifesindeydi |
| `openai:gpt-6.1-terra` | 1,00 / 5,00 | 0,154 $ | Batch yarı fiyat |
| `gemini:gemini-2.5-flash` | 0,30 / 2,50 | 0,188 $ | Fiyat sayfasından kalktı; 1 Aralık'tan beri istekler `gemini-3.5-flash-lite`'a gidiyor (aynı fiyat, çıktıya düşünme dahil). Ders maliyetinin çoğu düşünme token'ı |
| `alibaba:qwen4-max` | 1,50 / 4,50 | 0,214 $ | International; 1M token ücretsiz kota (90 gün) |
| `evren:gemma-4-31b` | — | — | Kurum içi kredi; kamuya açık fiyat yok |
| `local:` Qwen2.5 | 0 | 0 | Donanım maliyeti |

**Kaggle (yerel modeller):** 2×T4 (2×16 GB, fp16; bf16 ve FP8 yok), haftada 30 saat, oturum başına 12 saat (bazı kaynaklar 9). Üretim Kaggle not defterinin içinde çalışır: vLLM `localhost`'ta, `tutor_eval.generate` aynı makinede (`LOCAL_BASE_URL=http://localhost:8001/v1`); repo özel olduğu için GitHub erişim anahtarı Kaggle Secret olarak verilir; Agent 2/3'ün temel girdisi (`runs/eval/agent1` ve `agent2`'deki Gemini çıktıları) veri seti olarak yüklenir; çıktılar `/kaggle/working`'den indirilir. Sığanlar: Qwen2.5-7B (fp16, TP=2), 14B (AWQ), 32B (AWQ, TP=2, bağlam ~16–24K), Qwen3.5-9B (fp16, TP=2). 72B (AWQ ~41 GB) sığmaz; çıkarıldı. Ölçüm (26 Kasım, vLLM 0.34, Kaggle 2×T4): Qwen2.5-7B fp16 TP=2 tek istekte ~20 token/sn; Qwen2.5-14B AWQ TP=2 aynı anda 1 / 8 / 20 istekte toplam 35 / 223 / 333 token/sn. Kurulum her oturumda ~9 dk (vLLM ~4 dk, model yükleme ~4–5 dk). Üretimde aynı anda ~20 istek gidecek şekilde çalıştırılır (`--concurrency 7–8`; Agent 3 iş başına 3 segment). Qwen modelinin tam üretimi ~0,5M çıktı token'ı: 14B için ~45–60 dk; 7B ve 9B benzer ya da daha kısa, 32B ~1,5–2 sa (tahmin). Dört yerel model toplam ~4–5 sa; 30 saatlik haftalık hakkın küçük bir kısmı. Uçtan uca test (Qwen2.5-7B, fotosentez, Agent 1/2/3): 6/6 çalıştırma başarılı, geçersiz JSON yok.

### Değerlendirme modelleri (üretimden sonra)

| Model | Rol | Neden |
| --- | --- | --- |
| Claude Sonnet 5.5 (`claude-sonnet-5-5`) | **Hakem:** ikili karşılaştırma, segment kontrol listesi (4 Aralık kalibrasyonundan sonra), sadakatin ikinci aşaması ("çelişiyor" denen ifadelerin yeniden kontrolü) | Claude üretici listesinde yok; bütün üretici modelleri aynı ölçekle puanlayabilir (kendi ailesini kayırma sorunu yok) |
| Claude Haiku 5.5 (`claude-haiku-5-5`) | **Hakem:** ders ve senaryo kontrol listeleri, sadakatin ilk aşaması (ifade çıkarma ve etiketleme), ton tahmini | Basit, kısa kararlar; kotayı az harcar. Kalibrasyonda bir görevde yetersiz çıkarsa o görev Sonnet'e geçer |
| Claude Haiku 5.5 (`claude-haiku-5-5`) | Çözücü (cevaplanabilirlik, D2), kaynakla ve kaynaksız | 3 Aralık kararı; hakemle aynı yöntemle (abonelik, subagent). Önceki plan: `gpt-4o-mini`, Qwen2.5-7B ve Kumru-2B (farklı güç seviyeleri) |

`gpt-4.1` ikinci hakem olarak çıkarıldı (3 Aralık): OpenAI modelleri (`gpt-6-luna`, `gpt-6.1-terra`) artık üretici listesinde ve API bütçesi kullanılmıyor. Çözücü olarak yalnızca Haiku kullanılır (3 Aralık). Kaynakla koşul cevap anahtarı hatalarını ve kaynakla cevaplanamayan soruları bulur; asıl kazanç buradadır. Kaynaksız koşulda Haiku güçlü bir model olduğundan yüksek doğru oranı "soru ipucu veriyor" değil "soru genel bilgiyle çözülebiliyor" diye yorumlanır; ipucu sızıntısı ayrıca kod metrikleriyle ölçülür (en uzun şık, kökle örtüşen şık; `tutor_eval.metrics.agent1`). Raporda sınırlama olarak yazılır. Zayıf çözücü (Qwen2.5-7B, Kumru-2B) ve `gpt-4o-mini` çıkarıldı.

Hakemler arası uyum Sonnet ile Haiku arasında ölçülür; aynı aileden oldukları için bu uyum sınırlı bir kanıttır, hakemin geçerliliği asıl olarak insanlarla uyumla (kalibrasyon) gösterilir.

**Rubrik ve prompt'lar:** [hakem_rubrigi.md](hakem_rubrigi.md); prompt'lar `backend/src/tutor_eval/prompts/tr/judge_*.md`, çıktı şemaları `tutor_eval/judge/models.py` (taslak, 26 Kasım).

#### Hakem çalıştırma yöntemi (karar, 3 Aralık)

Hakem çağrıları API'den değil, Claude aboneliğinden (Claude Code) yapılır; para maliyeti yoktur, sınır abonelik kotasıdır. 26 Kasım'daki "üyelik yalnızca küçük işlerde kullanılır" kararının yerini alır.

- **Orkestratör ve subagent'lar:** Bir Claude Code oturumu orkestratördür. İş maddelerini subagent'lara dağıtır; her subagent'a birkaç madde ve hakem modeli (Sonnet ya da Haiku) verilir. Subagent maddeyi okur, prompt'u uygular ve cevabı JSON dosyası olarak verilen yere yazar. Orkestratörün izlediği adımlar bir talimat dosyasında yazılıdır; iş yarıda kalırsa bir sonraki oturum kaldığı yerden sürdürür.
- **Orkestratörsüz çalıştırma (karar, 4 Aralık):** Kalibrasyonda orkestratör oturumu (Opus) kotanın ~%53'ünü harcadı (oturum kayıtlarındaki token sayımından, API fiyatı karşılığı: orkestratör 42 $, hakemler 37 $); her adımda büyüyen bağlamını yeniden okuyor. Tam çalıştırma bu yüzden bir betikle yapılır (`python -m tutor_eval.judge run GÖREV HAKEM`, `judge/runner.py`): her grup için temiz bağlamlı ayrı bir `claude -p` süreci, prompt subagent prompt'unun aynısı, yalnızca Read ve Write araçları, tam model kimliği (`claude-haiku-5-5`, `claude-sonnet-5-5`). Hakem tarafı (model, madde, talimat, temiz bağlam) kalibrasyondakiyle aynıdır; fark, projenin CLAUDE.md'sinin, MCP sunucularının ve skill'lerin yüklenmemesidir. Grup başına maliyet, tur ve token `<görev>/cli_runs.jsonl`'a yazılır; cevabı veren model kimliği her grupta denetlenir. Kota hatasında yeni grup başlatılmaz, sonraki çalıştırma kaldığı yerden sürer. Not: `--model haiku` kısaltması Haiku 4.5'e gidiyor (4 Aralık denemesi; o 20 cevap `runs/eval_arsiv/judge_cli_deneme_haiku45/`'e taşındı).
- **Kota için kapsam daraltma (karar, 6 Aralık):** Kalan işin ~%90'ı Sonnet'ti ve Haiku kayıtlarında çıktı token'ının neredeyse tamamı düşünmeydi (cevap ~100 token, madde başına ~8.800 çıktı token'ı). Üç değişiklik, ayrıca sınanmadan:
    - Sonnet tam çalıştırmada `--effort low` ile çalışır (`runner.EFFORT`); Haiku varsayılan seviyede kalır. Sonnet'in kalibrasyon cevapları (segment kontrol listesi 80, ikili karşılaştırmalar 70 ve 20) varsayılan seviyeyle yazılmıştı; kalibrasyonun tam çalıştırmadaki ayarı doğrudan ölçmediği raporda sınırlılık olarak yazılır. Her grubun seviyesi `cli_runs.jsonl`'da.
    - Segment düzeyindeki üç görev (kontrol listesi, sadakat, ikili karşılaştırma) her dersin segmentlerinin yarısında (yukarı yuvarlanır) puanlanır: 60 segment yuvasının 33'ü. Bütün modeller aynı plana göre aynı segmentleri ürettiği için seçim (konu, profil, segment) üzerinden yapılır; üç görevde de aynı segmentler seçilir. Kalibrasyon ve hata ekleme maddeleri her zaman kalır. Model başına: kontrol listesi ve sadakat ~60 yerine ~36 segment, ikili karşılaştırma 80 yerine ~44 karşılaştırma. Sadakat aşama 2 yalnızca seçilen segmentlerden hazırlanır.
    - Tekrar kümeleri örneklemle küçülür (sadakat 22, ikili karşılaştırma 23); senaryo karşılaştırmasında yarıya iner (12→6). Segment kontrol listesinde (Sonnet) tekrar kümesi yok; Sonnet'in kendi kendisiyle uyumu yalnızca segment karşılaştırmasında ölçülür.
    - Ayna maddeleri (aynı çift ters sırada; konum yanlılığı) segment karşılaştırmasında 72→20, senaryo karşılaştırmasında 30→10.
    - Senaryo karşılaştırması daraltılmadı (model başına 32 karşılaştırma; yarıya inerse 9 modelin güven aralıkları büyük ölçüde çakışır) ama **Haiku'yla puanlanır**: bu görevde insan etiketi ve hata ekleme yok, tek kanıt Haiku–Sonnet uyumu (α 0,69, eşiğin üstünde); Sonnet madde başına ~10 kat pahalı. Sonnet'in 20 kalibrasyon cevabı kalır.
    - Seçim madde kimliğinin özetiyle yapılır, `items.jsonl` değişmez; kapsam okunurken kümelere `unsampled` ve `repeat_dropped` olarak yansır (`store.apply_scope`). Seçim dışı maddeler (daraltmadan önce puanlanmış birkaç sadakat maddesi dahil) puanlara girmez.
- **İş maddeleri kodla hazırlanır:** Bir betik `runs/eval/` çıktılarından her görev için madde dosyaları üretir (prompt metni ve girdiler, `judge_*.md` dosyalarından aynen). Model adı ve çıktının yolu maddede yer almaz; madde kimlikleri modeli belli etmez. Subagent `runs/eval/`'i doğrudan okumaz, yalnızca kendi maddelerini okur. Hangi maddenin hangi modele ait olduğu ayrı bir eşleme dosyasındadır.
- **Kayıt yeri:** Madde dosyaları ve ham hakem cevapları `runs/eval_judge/<görev>/` altında (git'e girmez); her cevapta hakem modeli, tarih ve Claude Code sürümü yazılır. Doğrulanmış puanların özeti `eval/judge/scores.json` ve `eval/judge/README.md` (git'e girer).
- **Şema doğrulaması kodda:** Abonelikte JSON şeması modele zorlanamaz. Bir betik her cevabı `judge/models.py`'deki Pydantic şemasıyla doğrular. Şemaya uymayan cevap **silinmez**: ham hâli olduğu gibi kalır ve "hatalı" diye işaretlenir. Hata yalnızca biçimdeyse (JSON sözdizimi, alan adı, etiketin yazımı) elle düzeltilir; düzeltilmiş hâl ayrı bir dosyaya yazılır ve ne değiştiği not edilir. Düzeltme hakemin kararını (etiket, puan) asla değiştirmez. Elle düzeltilemeyen madde yeniden puanlatılır; eski cevap yine silinmez. Hata ve düzeltme sayıları raporlanır.
- **Hakem rolleri:** Her görev tek hakemle çalışır (yukarıdaki tablo). İki hakem birlikte yalnızca kalibrasyon alt kümesinde ve hata ekleme maddelerinde çalışır; orada her görev için Haiku ile Sonnet'in hata yakalama oranı ve insanla uyumu karşılaştırılır ve görev, eşiği geçen en hafif hakemde kalır.
- **Tekrarlanabilirlik:** Sıcaklık ve diğer ayarlar kontrol edilemez. Bunu ölçmek için maddelerin yaklaşık %10'u aynı hakeme ikinci kez puanlatılır (kendi kendisiyle uyum). Raporda sınırlama olarak yazılır.
- **Sıra:** (1) Pilot: ~10 segment (ve ~20 ikili karşılaştırma), her iki hakemle; kota tüketimi, şema hatası oranı ve prompt sorunları görülür. (2) Kalibrasyon ve hata ekleme maddeleri (aşağıda). (3) Tam çalıştırma, görev görev; gerekirse birden çok oturuma yayılır. Kalibrasyonun tam çalıştırmadan önce yapılması, eşiği geçemeyen bir görevde kotanın boşa harcanmasını önler.

**Hakem kalibrasyonu (karar, 4 Aralık; eski hâli: iki kişi, görev başına ~50 madde, kişi başı 3–4 saat):** Hakemin geçerliliği iki kanıtla gösterilir: bilinen hata ekleme (insansız, nesnel) ve tek kişinin küçük bir kümeyi etiketlemesi. İkinci etiketleyen gerekmez; bulunursa aynı formla eklenir. Neden: ikinci kişi bulunamadı ve etiketleme yükü ağırdı; sadakat ve kontrol listesi gibi nesnel görevlerde doğru cevabı bilinen hatalar insan etiketinden daha güçlü kanıttır.

- **Bilinen hata ekleme (doğru cevap bilinir):** Segmentlerden kodla, LLM'siz bozulmuş kopyalar üretilir (`python -m tutor_eval.judge prepare-perturb`, `judge/perturb.py`; kontrol listesi ve karşılaştırmada kaynak kalibrasyon kümesi, sadakatte uygun sayısı olan segmentler); hakemler (Haiku ve Sonnet) bozuk ve bozulmamış hâli ayrı maddeler olarak, hangisinin bozuk olduğunu bilmeden puanlar.
    - Sadakat: 30 segmentte seslendirmede geçen ve konu bilgisinde de bulunan bir sayı (tarih, ölçü) segmentin her yerinde 10 artırılır (son rakam ve Türkçe ek değişmez). Beklenen: o ifade "çelişiyor" (aşama 2'den sonra). Ölçü: yakalama oranı; bozulmamış hâllerde yanlış alarm oranı.
    - Kontrol listesi: 30 segmentte (her türden 10) tek bir maddeyi bozan değişiklik: `detailed` segmentten çözümlü örnek sahnelerinin çıkarılması (K5), aynı dersin önceki bir segmentinden bir konu sahnesinin eklenmesi (K12), ekran yazılarının seslendirmenin aynısı yapılması (K13). Beklenen: o madde "hayır". Ölçü: "hayır" oranı (yakalama); bozulmamış hâlde "evet" oranı; diğer maddelerin değişme oranı. K4 (somut örnek) ve K9 (yanlış soruya değinme) kodla güvenilir biçimde bozulamadığı için alınmadı (örnek ve değinme metne dağılmış).
    - İkili karşılaştırma: 20 çiftte segmentin asıl hâli bozuk hâliyle karşılaştırılır (en uzun konu sahnesi çıkarılmış, sahne sırası karışık; yarısında bozuk hâl bir sahnenin tekrarıyla asıl hâlden uzun yapılmış, uzunluk yanlılığını sınamak için; asıl hâlin A/B yeri ve bozuğun uzunluğu çapraz dengeli). Beklenen: asıl hâl kazanır. Ölçü: doğru seçim oranı.
    - Eşik (sonuçlar görülmeden): yakalama ya da doğru seçim ≥ %80 ve yanlış alarm ≤ %10. Geçemeyen görev ya da madde hakemle raporlanmaz.
- **Tek kişinin etiketlemesi (öznel kararlar için):** Proje sahibi, kalibrasyon kümesinden ~30 ikili karşılaştırma ve ~30 segmentin kontrol listesini etiketler (~1,5–2 saat). Etiketleme formu hakemin cevabını ve maddenin modelini göstermez. İnsan–hakem uyumu Krippendorff α ile raporlanır; α < 0,667 ise o metrik hakemle raporlanmaz. Sadakat insan etiketlemesine girmez (hata ekleme daha güçlü kanıt). İnsanlar arası uyum (görevin öznellik tavanı) ölçülemez; raporda sınırlılık olarak yazılır.
- **İnsan etiketi ve hata ekleme olmayan görevler:** Ders ve senaryo kontrol listeleri ile senaryo karşılaştırmasında yalnızca Haiku–Sonnet uyumu (kalibrasyon kümesi) raporlanır; aynı aileden iki hakemin uyumu zayıf kanıttır, raporda sınırlılık olarak yazılır.
- Ton tahmini ve çözücü için insan etiketi gerekmez: doğru cevap (seçilen ton, cevap anahtarı) bilinir.
- Kalibrasyon sonucuna göre her görev için hakem seçilir: Haiku bir görevde Sonnet kadar başarılıysa (hata yakalama ve insanla uyum) o görevde Haiku kullanılır.

**Kalibrasyon sonucu (4 Aralık):** `python -m tutor_eval.judge aggregate` (`perturb`, `human`, `agreement` bölümleri); etiketleyen: proje sahibi (`runs/eval_judge/insan/etiket_yunus.json`, 30 + 30 madde).

| Görev | Ölçüt | Haiku | Sonnet | Karar |
| --- | --- | --- | --- | --- |
| Sadakat | bozuk sayıyı yakalama / yanlış alarm | 30/30 / 0 | 30/30 / 0 | Haiku (aşama 2 Sonnet, 30/30 doğruladı) |
| İkili karşılaştırma (segment) | bozuk segmenti eleme (bozuk hâl uzunken) | %90 (%90) | %100 (%100) | Sonnet; eşik notu aşağıda |
| | insanla α (beraberlik hariç) | 0,60 (0,70) | 0,65 (0,77); %95 GA 0,36–0,87 | |
| Segment kontrol listesi | insanla α, bütün maddeler | 0,74 | 0,84 | **Sonnet'e geçti** |
| | α ≥ 0,667 olan madde | 7/14 | 10/14 | |
| | K13'te bozulmamış hâle yanlış alarm | %40 | %10 | |
| Ders kontrol listesi | Haiku–Sonnet α | 0,62–0,83 | | Haiku |
| Senaryo kontrol listesi | Haiku–Sonnet α (uyum %85–100) | –0,05–1,0 | | Haiku |
| Senaryo karşılaştırması | Haiku–Sonnet α | 0,69 | | Sonnet; 6 Aralık'ta Haiku'ya geçti (kota) |
| Ton | Haiku–Sonnet α | 0,85 | | Haiku |

- **Segment kontrol listesi Sonnet'e geçti** (kullanıcı kararı): Haiku ile K8 (derinlik uygun mu, kişiselleştirmenin doğrudan ölçüsü; insanla α 0,23) ve K4 (somut örnek, 0,59) raporlanamıyordu; Sonnet'te 0,74 ve 0,71. Haiku hata yönü maddeye göre değişiyor: K1 ve K13'te insandan sert, K3, K4 ve K8'de yumuşak. Bedel: kalan hakem işinin kotası ~%20 artar.
- **Hakemle raporlanmayan segment maddeleri (Sonnet):** K1 (α 0,39), K3 (0,61), K13 (0,59) insanla uyumda; K12 hata eklemede (iki hakem de %60; kaçan 4 maddenin 2'sinde eklenen sahne kısa bir hatırlatma ya da başlık sahnesiydi, bozma zayıftı; çıkarılınca da %75). Raporda "hakemle ölçülemedi" diye yer alır. K2, K7 ve K14'te cevapların neredeyse hepsi "evet" olduğundan α anlamsızlaşıyor (uyum %97–100); bunlar uyum yüzdesiyle raporlanır.
- **İkili karşılaştırma eşiğin altında, Sonnet'le raporlanır (karar, sonuçlar görüldükten sonra; raporda yazılır):** Önceden konan eşik α ≥ 0,667 idi; Sonnet beraberlik dahil 0,65 aldı. Gerekçe: anlaşmazlığın çoğu insanın "berabere" dediği 4 maddeden geliyor (Sonnet beraberliği nadiren veriyor), beraberlik hariç 23/26 uyum (α 0,77); 30 maddede güven aralığı eşiği içine alıyor; hata eklemede 20/20 ve uzunluk yanlılığı görülmedi. Raporda: eşik, gerçekleşen α, beraberlik hariç α ve güven aralığı; Sonnet'in az beraberlik vermesi yakın modeller arasındaki farkı büyütebileceği için Bradley–Terry puanları güven aralığıyla verilir ve aralıkları çakışan modeller "ayırt edilemedi" diye yazılır; tek etiketleyen olduğu için insanlar arası uyum ölçülemedi.
- Ders ve senaryo kontrol listeleri, senaryo karşılaştırması ve ton için insan etiketi ya da hata ekleme yok; karar yalnızca Haiku–Sonnet uyumuna dayanır (sınırlılık).

### Seçilmeyenler

| Model | Neden |
| --- | --- |
| Qwen2.5-0.5B / 1.5B | Agent 1'in iç içe şemasını ve Türkçe uzun içeriğini üretemez; şema zorlamalı çözümleme JSON'u geçerli kılar ama içerik anlamsız olur. Ölçekleme serisinin alt ucu 7B |
| Kumru-2B (üretici olarak) | Aynı neden; yalnızca çözücü rolünde |
| Qwen3.5-4B | Qwen3.5-9B ile aynı soruya cevap verir |
| Mistral-7B-Instruct-v0.3 | Türkçe zayıf |
| Llama-3.1-8B-Instruct | Resmî desteklenen diller arasında Türkçe yok |
| Gemma-2-27B-it | Bağlam penceresi 8K token: Agent 1'in girdisi ve çıktısı sığmaz |
| Gemma-4-E4B-it | Qwen3.5-9B ile aynı soru; yalnızca yedek |
| Bütün ASR modelleri (Whisper, Qwen3-ASR, Nemotron, Wav2Vec2) | Sistemde ses girdisi yok ve ses ayrıca ölçülmüyor |
| SFT/DPO rolleri | Proje A model eğitmiyor |

**Doğrulanmalı (üretimden önce):**
- EVREN modellerinin `json_schema` desteği ve kotası (`backend/scripts/probe_structured_output.py`).
- Model adlarının (Qwen3.5, Gemma-4, EVREN sürümleri) güncel adları.
- Qwen2.5'in Agent 1 çıktısına yetip yetmediği (eleme turu).

## Metrikler ve deneyler

Numaralar [degerlendirme_metrikleri.md](degerlendirme_metrikleri.md)'deki öncelik sırasına karşılık gelir. Hepsi değerlendirme aşamasında, `runs/eval/` üzerinden çalışır.

### D1. Agent 1: kavram haritası — öncelik 10

- Mevcut `eval/concept_maps/` genişletilir: yumuşak eşleştirmeyle P/R/F1, ön koşul kenarı F1, yapı metrikleri (düzey sayısı, yan bağlantı sayısı).
- Açık bulgular sayılır: "genel bakış" ana kavramı (P43), alt kavram sınırı aşımı, ön koşul döngüsü.

### D2. Agent 1: test soruları — öncelik 3

- **Kural kontrolleri (kod):** IWF madde yazım kusurlarının kodla bakılabilenleri: en uzun şık doğru mu (açık bulgu: 21'de 11), "hepsi/hiçbiri" şıkları, şık uzunluk dengesi, soru kökünde ipucu kelime, olumsuz kök.
- **Kapsam (kod):** Her ana kavram ön ve son testte ölçülüyor mu (açık bulgu, P2); haritada olmayan kavrama bağlanan soru.
- **Cevaplanabilirlik (çözücü):** Çözücü (Haiku, 3 Aralık) soruları kaynakla ve kaynaksız çözer (her modelin yalnızca 1. tekrarı). İstenen: kaynakla yüksek, kaynaksız şans düzeyine (%25) yakın.
- **Paralel form (kod + çözücü):** Ön ve son testin çözücü doğru oranları yakın mı.

### D3. Agent 2 ve Agent 3: ders içeriği — öncelik 4 ve rubrik

- Agent 2 karşılaştırmasında Agent 3 yoktur, senaryo tek başına puanlanır; Agent 3 karşılaştırmasında senaryo Gemini'ninkidir. Her fark hangi role ait olduğu bilinerek ölçülür.
- **Kalite ölçümü (karar, 3 Aralık):** 1–5 puanlı rubrik (R1–R7) yerine iki yöntem. Neden: LLM hakemlerin mutlak 1–5 puanları kararsızdır ve orta değerlere yığılır; yedi ayrı sıralı ölçütte insanlar arası α ≥ 0,667 de zordur; elle etiketleme ağırdır. Ayrıntı: [hakem_rubrigi.md](hakem_rubrigi.md).
    - **İkili karşılaştırma (Sonnet):** Aynı yuvadaki (aynı konu, profil ve segment; Agent 2'de aynı konu ve profil) iki modelin çıktısı yan yana verilir; hakem hangisinin bu öğrenciye daha iyi öğrettiğini seçer (berabere olabilir). Bütün modeller aynı girdiyle ürettiği için karşılaştırma adildir. Sonuçlardan Bradley–Terry yöntemiyle her rol için model sıralaması ve puanı (bootstrap güven aralığıyla) çıkar; karar matrisinin (D9) kalite sütunu budur. Çiftler her modelin eşit sayıda karşılaştırılacağı biçimde örneklenir. Agent 3: 60 yuva × ~6 çift ≈ 360 karşılaştırma; Agent 2 (yalnızca r1): 12 yuva × ~12 çift ≈ 144. Sıra etkisi için çiftlerin ~%20'si ters sırayla yeniden sorulur.
    - **Evet/hayır kontrol listesi (segment: Sonnet, 4 Aralık kalibrasyonundan sonra; ders ve senaryo: Haiku):** Rubrik ölçütleri tek tek evet/hayır sorularına çevrildi (segment, ders ve senaryo düzeyi); her soru bir P kuralına bağlıdır. Metrik: model başına her maddenin "evet" oranı (uygulanamaz olanlar hariç).
- Agent 2: senaryonun planla uyumu (segment sırası, bütün ana kavramlar var mı) ve P-kural uyarıları (kod); senaryo kontrol listesi ve ikili karşılaştırma (hakem, yalnızca r1 tekrarları: 108 senaryo).
- Agent 3:
    - Kural uyarı oranı (`llm_warnings/`): P28 kelime sayısı, P42 bölge vb.
    - Sadakat (iki aşama): Haiku segment metnini atomik ifadelere böler ve her ifadeyi konu bilgisine göre etiketler; "çelişiyor" denen ifadeleri Sonnet yeniden kontrol eder, son etiket Sonnet'inkidir. Metrikler: çelişen ifade sayısı (en önemlisi, yanlış bilgi), desteklenen oranı, kaynakta olmayan oranı.
    - Segment kontrol listesi (540 segment) ve ders kontrol listesi (akış, selamlama, ton tutarlılığı; 108 ders).
    - İkili karşılaştırma (yukarıda).
    - Ateşman okunabilirlik (`say.spoken` ve ekran metni).
- Her iki rolde: süre, token, maliyet (Gemini düşünme token'ları kayda girmiyor; üretimden önce düzeltilir).

### D4. Ön test çıkarımı — öncelik 2

LLM gerekmez; üretimi beklemez. Konu paketleri için sahte öğrenciler üretilir: alt kavram düzeyinde bir bilgi durumu (ön koşullara uygun) seçilir; her soru, ölçtüğü alt kavramların hepsi biliniyorsa yüksek, değilse düşük olasılıkla doğru cevaplanır (kayma ve tahmin olasılıkları, ör. %10 ve %25).

- Çıkarımın (`pipeline/assessment`) her alt kavram için verdiği karar gerçek bilgi durumuyla karşılaştırılır: doğruluk, "biliyor" denip bilmeyen oranı (gereksiz atlama), "bilmiyor" denip bilen oranı (gereksiz uzatma), AUROC.
- Açık P44 bulguları sayıya dökülür: tek yanlış ileri sorunun kaç alt kavramı 0 yaptığı.
- Pilotta ALEKS tarzı ek problemlerle insan üzerinde doğrulanır (D8).
- **P44 pilottan önce değişir (karar, 3 Aralık):** Simülasyon (`eval/inference/scores.json`), konuyu iyi bilen öğrencide ("ileri" profil) çıkarımla verilen 0'ların ~%90'ının yanlış olduğunu gösterdi; sorun bütün modellerde aynı, yani kuralda. Tek bir kayma (bilinen sorunun yanlış cevaplanması) ya da çok kavramı ölçen tek bir yanlış soru, birden fazla alt kavramı 0'a, dolayısıyla `detailed` anlatıma götürüyor. Aday kurallar aynı simülasyonla karşılaştırılır:
    - A. Çıkarım yalnızca "biliniyor" yönünde yayılır; çıkarımla 0 verilmez, kanıtı olmayan kavram ölçülmemiş (`standard`) kalır.
    - B. Çıkarımla "bilinmiyor" denen kavram 0 değil ölçülmemiş sayılır (`standard`); `detailed` yalnızca doğrudan yanlış cevaplanan kavrama verilir.
    - C. "Bilinmiyor" yayılması için en az iki bağımsız yanlış kanıt gerekir.
    - D. Birden çok kavramı ölçen yanlış soru, kavramlarının her birine 0 değil kısmi kanıt verir.
  Seçim ölçütü (sonuçlar görülmeden sabitlendi): önce gereksiz atlama oranı (en zararlısı) artmamalı; sonra çıkarımla 0 yanılgısı ve gereksiz anlatım oranı en düşük, AUROC en yüksek olan kural. Seçilen kural önce [pedagoji_kurallari.md](pedagoji_kurallari.md) (P44) ve [sistem_tasarimi.md](sistem_tasarimi.md)'ye yazılır, sonra kodlanır. Eski kuralla üretilmiş dersler yeniden üretilmez (Agent 2/3 karşılaştırması sabit plan üzerinden yapılır); simülasyon iki kural için de raporlanır.
- **Sonuç (karar, 4 Aralık): B seçildi.** Simülasyon: 9 model, 4 profil, profil başına 200 sahte öğrenci, kayma 0,1; bütün kurallar aynı öğrencilerle (`python -m tutor_eval.metrics.inference --rules`, `eval/inference/rules.json`). Dört profilin ortalaması:

  | Kural | Gereksiz atlama | Gereksiz anlatım | Çıkarımla 0 yanılgısı | AUROC | Gereksiz ayrıntı* | Bilinmeyene ayrıntı* |
  |---|---|---|---|---|---|---|
  | eski | 0,181 | 0,409 | 0,377 | 0,743 | 0,109 | 0,437 |
  | A | 0,181 | 0,409 | — | 0,738 | 0,093 | 0,376 |
  | B | 0,181 | 0,409 | — | 0,738 | 0,093 | 0,376 |
  | C | 0,181 | 0,409 | 0,357 | 0,741 | 0,096 | 0,399 |
  | D | 0,181 | 0,409 | 0,373 | 0,733 | 0,033 | 0,196 |

  \* Ölçütte yok, sonradan eklendi: bilinen birime 0 (`detailed`) verilme oranı; bilinmeyen birime 0 verilme oranı.
    - Gereksiz atlama hiçbir kuralda değişmiyor (adaylar yalnızca "bilinmiyor" yönünü değiştiriyor). Gereksiz anlatım da değişmiyor: ölçüt 0 ile `standard`'ı ayırmıyor, ikisi de "anlatılır". Çıkarımla 0 yanılgısını yalnızca A ve B kaldırıyor; AUROC farkları 0,01'in altında. A ile B planlayıcıda aynı kararları verir; B, zayıflık kanıtını ana kavram puanında tuttuğu için seçildi.
    - **Keşif bulgusu (ölçüt dışı, sonradan bakıldı):** Gereksiz `detailed`'ın asıl kaynağı çıkarım değil, birden çok kavramı ölçen tek yanlış sorunun doğrudan ölçümde hepsine 0 vermesi. D bunu 0,109'dan 0,033'e indiriyor ama bilinmeyen birimlerin `detailed` alma oranı 0,437'den 0,196'ya düşüyor; B+D birlikte 0,026 ve 0,163. D benimsenmedi; karar kullanıcı denemesindeki geri bildirimle (bildiği yerde uzadı mı, bilmediği yerde yetersiz mi) yeniden ele alınır.

### D5. Kişiselleştirme — öncelik 5

- Üretimdeki 2 profilin dersleri kullanılır (ek üretim yok).
- Kod: derinlik–içerik uyumu ("atla" denen kavram derste geçmiyor mu, "detaylı" denen kavramın süre payı).
- Kör eşleştirme (hakem) çıkarıldı (karar, 3 Aralık): iki profil yaş, ilgi alanı ve tonda o kadar farklı ki (derslerde "Futbol" teması açıkça geçiyor) her model tavana yakın çıkar ve görev modelleri ayırmaz. Yerine kontrol listesindeki "öğrencinin yanlış yaptığı sorular ele alınıyor mu" ve "anlatım planlanan derinliğe uygun mu" maddeleri kullanılır.

### D6. Mod B

- Yalnızca Gemini (arama + kaynak listesi yalnızca orada uygulanmış).
- Kullanılabilir kaynak oranı, alan çeşitliliği (tek sayfanın parça payı), kapsam taşması (referans haritası olan 3 konuda haritaya göre fazla ana kavram).
- **Kısa raporlanır (karar, 7 Aralık):** Mod B üretiminde `gemini-2.5-flash` isteğine `gemini-3.5-flash-lite` cevap verdi (sağlayıcı yönlendirmesi, 1 Aralık'tan beri; deneme_bulgulari.md); Mod A çıktıları başka modelle üretildiği için harita kapsamı Mod A ile karşılaştırılmaz. Raporlanan: kaynak metrikleri (kullanılabilir kaynak oranı, atlanma nedenleri, tek kaynağın parça payı) ve yönlendirme bulgusu (`eval/modb/scores.json`).

### D7. Sistem metrikleri — öncelik 8

- Aşama başına süre, ders başına token ve maliyet, yeniden deneme oranı, uyarı oranı, geçerli JSON oranı. `runs/` kayıtlarından toplayan tek bir betik; mevcut `runs/` için de çalıştırılır (bugünkü sistemin referansı).

### D8. Pilot — öncelik 1, 2, 6, 7

- 5–10 kişi, D9 sonucunda seçilen yapılandırma.
- **Katılımcı içi düzen (ton için, D10):** Her katılımcı setten iki kısa ders alır (iki farklı konu, her biri 5–8 dk). Birinde kendi seçtiği ton, diğerinde seçmediği bir ton kullanılır (seçtiği "resmi" ise öbürü "samimi ve esprili", tersi de). Ders sırası ve konu–ton eşleşmesi katılımcılar arasında dengelenir. Katılımcıya tonun değiştiği ders bitince söylenir. Oturum yaklaşık 40–50 dk.
- Ön/son test kazanımı: öğrenci başına c, grup ⟨g⟩, d_av ve d_z, Wilcoxon, bootstrap güven aralığı; kavram bazında kazanç (atlanan ve detaylı anlatılan kavramlar karşılaştırılır).
- Ek problemler: çıkarımın "biliyor/bilmiyor" dediği kavramlardan 2–4 sınama sorusu (D4'ün insan üzerindeki doğrulaması).
- Anketler: SUS-TR, Paas tek madde, IMI kısa form (ilgi/zevk), avatar için 3–5 madde, ses için 2–3 madde (anlaşılır mı, tutarlı mı, rahatsız edici mi; 1–5), açık uçlu soru.
- Ses için ayrıca: pilottan önce 2–3 ders baştan sona dinlenir; terim, sayı ve yabancı kelime telaffuzu hataları bulgu olarak yazılır.
- Sınırlar degerlendirme_metrikleri.md'de "Küçük örneklemin sınırları" bölümünde; sonuçlar "pilot / uygulanabilirlik" olarak sunulur.

### D9. Model karar matrisi

D1–D3 ve D7'nin sonuçları tek tabloda birleşir: her model × rol için kalite (D1–D3 metriklerinin özeti), medyan ve 90. yüzdelik süre, çağrı başına ve ders başına maliyet, geçerli JSON oranı, uyarı oranı; konu türü (sözel/sayısal) ve kaynak uzunluğu (kısa/uzun) kırılımı.

- Her rol için kalite–süre ve kalite–maliyet grafiği; başka bir modelden hem daha kötü hem daha yavaş/pahalı olan modeller elenir (Pareto sınırı).
- Bu sınırdan durumlara göre öneri çıkarılır:

| Durum | Öncelik | Örnek karar kuralı |
| --- | --- | --- |
| Varsayılan | Kalite, makul süre | Agent 1'de en yüksek kalite; toplam bekleme ≤ 3 dk |
| Hızlı | Bekleme süresi | Kalite varsayılanın en fazla %10 altında olan en hızlı model |
| Ucuz | Ders başına maliyet | Aynı kalite eşiğiyle en ucuz model |
| Yurt içi / veri gizliliği | Verinin yurt dışına çıkmaması | Yalnızca EVREN ve yerel modeller içinde en iyisi |
| İnternetsiz / yerel | Donanım | 8 GB, 24 GB, 80 GB sınıfında çalışan en iyi model |
| Sayısal konu, uzun kaynak | Konu türü | Kırılımda ayrışan model varsa |

- Eşikler (%10, 3 dk) sonuçlar görülmeden önce sabitlenir; sonradan değiştirilirse raporda yazılır.
- **Uygulama (7 Aralık):** `python -m tutor_eval.metrics.decision --write` → `eval/decision/` (`matrix.md`, grafikler). Kalite: Agent 2/3'te Bradley–Terry puanı ortalama modele karşı kazanma olasılığına çevrilir (q); %10 eşiği bu ölçekte uygulanır. Kurallar tek modelli yapılandırmaya uygulandı; toplam bekleme = konu hazırlığı (Agent 1 medyanı) + dersin başlaması (Agent 2 medyanı + Agent 3 medyanı; oynatıcı ilk segment hazır olunca başlar, kalanlar oynatılırken yazılır). 8 Aralık'ta düzeltildi: önceki tanım ilk segment yerine Agent 3'ün 90. yüzdeliğini alıyordu; uçtan uca ölçüm, bekletenin ilk segment olduğunu gösterdi. Agent 1'de tek kalite sayısı olmadığı için (çözücü tavanda, harita F1'i ölçülmedi) varsayılan kuralında kalite Agent 3'ünkidir; Agent 1 kural metrikleri yan yana verilir. Sonuçlar ve sınırlar: deneme_bulgulari.md, 7 Aralık.
- Matristen çıkan 2–3 birleşim (ör. güçlü model Agent 1'de + hızlı model Agent 2/3'te) uçtan uca çalıştırılır; toplam bekleme ve ders başına maliyet bu birleşimlerle raporlanır.
- **Uçtan uca birleşimler (8 Aralık):** `backend/scripts/e2e_combos.py` (Newton, değerlendirme profilleri a ve b, Batch yok, sahte TTS; çıktılar `runs/eval_e2e/`). Rol başına en iyi modellerden üç birleşim (Agent 1 / 2 / 3): B terra / deepseek / terra, C terra / luna / terra, D luna / deepseek / luna. Birleşimlerin kalitesi ayrıca hakemle ölçülmedi (karar, 8 Aralık): rollerin kalitesi rol başına ölçümlerden alınır, uçtan uca çalıştırma yalnızca süre, maliyet ve hatasız çalışmayı doğrular. Sonuçlar: deneme_bulgulari.md, 8 Aralık. Uygulamanın varsayılan modeli henüz seçilmedi.

### D10. Ton seçiminin katkısı

**a) Ton metne yansıyor mu, içeriği bozuyor mu (üretimdeki ton dersleri, insan gerekmez):**
- **Manipülasyon kontrolü:** Hakem (Haiku), tonu söylenmeden bir segmenti okur ve hangi tonda yazıldığını tahmin eder (şans %33). Bütün segmentler değil, örneklem: her model × ton için 6 segment (karar, 3 Aralık). Ton deneyinden önce mevcut Agent 3 dersleriyle (profil a esprili, b resmi) iki tonda bir ön ölçüm yapılır. Kod: hitap biçimi (sen/siz), ünlem ve soru oranı, cümle uzunluğu.
- **İçerik bozuluyor mu:** Üç ton arasında sadakat, kontrol listesi oranları, P28 kelime sayısı ve okunabilirlik karşılaştırılır.
- Her üretici modelde ayrı ölçülür; "hangi model tonu tutturuyor" karar matrisine (D9) girer.

**b) Eğitime katkısı (pilot):**
- D8'deki katılımcı içi düzenle: kendi seçtiği ton ile seçmediği ton arasında kavram bazında kazanım (c), IMI ilgi/zevk, Paas bilişsel yük ve "hangi dersi tercih ederdin" sorusu karşılaştırılır.
- Literatürde konuşma dili/kişiselleştirme ilkesi (Mayer'in personalization principle) öğrenmeye küçük-orta bir katkı bildirir; 5–10 kişiyle böyle bir farkın kazanımda istatistiksel olarak görülmesi beklenmez. Kazanım farkı betimsel ve güven aralığıyla raporlanır; asıl beklenen sinyal motivasyon, tercih ve açık uçlu cevaplardadır.
- Konu farkı ve sıra etkisi dengelemeyle azaltılır ama n küçük olduğu için tamamen ayrılamaz; raporda sınır olarak yazılır.

## Yapılacak kod işleri

Üretimden önce:
1. **`local` LLM sağlayıcısı** (yapıldı, 26 Kasım): OpenAI uyumlu herhangi bir uç (vLLM, Ollama); `LOCAL_BASE_URL`.
2. **Kayıt** (yapıldı, 26 Kasım): `llm_calls.jsonl`'a düşünme token'ları (Gemini'de çıktıya eklenir; açık bulgu kapandı), cevabı veren model sürümü ve çağrı kimliği; `log_calls_to()` bloğunda kayıt çalıştırma klasörüne yazılır ve her çağrının prompt'u ile cevabı (hata varsa ham cevap) `llm_payloads/` altına saklanır. `manifest.json` üretim çalıştırıcısının işi.
3. **Üretim çalıştırıcısı** (yapıldı, 26 Kasım; `backend/src/tutor_eval/generate`, yapılandırma `eval/generation.json`; `tutor` bu paketi içe aktarmaz): `eval_concept_maps.py` ve `kt2_two_profiles.py` genelleştirilir: adım (agent1, agent2, agent3, ton, modb), model listesi, konu listesi, tekrar; sabit girdiler (Gemini'nin konu paketi ve senaryosu) dosyadan okunur; hata olursa kaydedip devam eder; yarıda kalırsa kaldığı yerden sürer.
4. **Aşamaya model ve ton verebilmek** (yapıldı, 26 Kasım): `use_routes(strong=…, fast=…)` bloğu rollerin modelini ayarlardan bağımsız belirler; `plan_lesson(tone=…)` tonu profilden bağımsız verir.

Değerlendirme için:

5. **Metrik betikleri** (Agent 1'in kodla ölçülenleri yapıldı, 26 Kasım: `tutor_eval.metrics.agent1`, `make eval-agent1`; P43 sınırları, genel bakış kavramı, döngü, en uzun şık ve kökle örtüşen şık doğru mu, doğru/çeldirici uzunluk oranı, hepsi/hiçbiri, olumsuz kök, P2 kapsamı, P3, P6 tekrarı): test kural kontrolleri, kapsam, cevaplanabilirlik, sadakat, kontrol listesi ve ikili karşılaştırma hakemi, Bradley–Terry sıralaması (prompt'lar `prompts/tr/judge_*.md`; iş maddesi hazırlayıcı, doğrulayıcı ve birleştirici betikler, orkestratör talimatı; bkz. Hakem çalıştırma yöntemi), P44 simülatörü, sistem tablosu, karar matrisi, kazanım istatistikleri.

Pilot için:

6. **Pilot arayüzü:** aynı katılımcıya iki ders; ek problem bölümü; anket ekranları (SUS, Paas, IMI, avatar ve ses soruları, tercih sorusu); cevaplar `runs/<id>/` altına.

Hakem ve çözücü çağrıları CLAUDE.md kural 5'in (`providers/` üzerinden) istisnasıdır: abonelikte subagent'larla yapılır, şema kodda doğrulanır (bkz. Hakem çalıştırma yöntemi).

## Takvim

Final teslimi 21 Aralık 2026. 29 Kasım (KT4) iç kilometre taşı.

| Dönem | İş |
| --- | --- |
| 27 Kasım – 3 Aralık | Kod işleri 1–4; yerel model sunucusu; mock ile tam deneme ve istek sayımı; eleme turu; D4 (P44 simülasyonu) ve D7 (mevcut `runs/`), LLM gerektirmez |
| 4 – 10 Aralık | **Üretim** (adım 1–5); `runs/eval/` yedeği; kod işi 5; hakem kalibrasyonu (iki kişi, ~50 madde); pilot arayüzü (kod işi 6) |
| 11 – 17 Aralık | **Değerlendirme** (D1–D3, D5, D6, D10a); D9 karar matrisi ve yapılandırma seçimi; D8 pilot (D10b dahil) |
| 18 – 21 Aralık | Sonuçların final rapora, postere ve sunuma işlenmesi |

## Açık sorular

- **Donanım:** Qwen2.5-32B ve 72B için GPU nerede (üniversite sunucusu, kiralık)? 72B yarım hassasiyette yaklaşık 145 GB, 4 bit nicemlemeyle yaklaşık 40 GB bellek ister.
- **Bütçe ve kota:** OpenAI ve EVREN kotası. Eleme turundan sonra `llm_calls.jsonl` ile tahmin edilir. Hakem için Anthropic API kullanılmıyor (3 Aralık); sınır Claude aboneliğinin kotası, pilotta ölçülür.
- **Elle etiketleme:** Çözüldü (4 Aralık): tek kişi (proje sahibi), ~30 ikili karşılaştırma + ~30 segment; ikinci kişi isteğe bağlı. Yerine bilinen hata ekleme ("Hakem kalibrasyonu").
- **Pilot katılımcıları** ve deneme yeri.
