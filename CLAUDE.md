# CLAUDE.md

Proje A — kişiselleştirilmiş ders üreten sistem. Kullanıcı bir konu ya da kaynak verir; sistem kısa bir ön testle ne bildiğini ölçer, ona özel bir ders üretir ve dersi tarayıcıda avatarla oynatır; ders sonunda kısa bir son test yapar.

## Önce oku

- [docs/sistem_tasarimi.md](docs/sistem_tasarimi.md) — tek doğruluk kaynağı. Özellikle **Alınan kararlar** ve **Mimari kararlar** bölümleri.
- Bu iki bölümdeki kararlar **veridir, yeniden tartışılmaz.** Bir kararın değişmesi gerektiğini düşünüyorsan kodu değiştirme; dur ve kullanıcıya sor. Karar değişirse önce doküman güncellenir.
- [docs/pedagoji_kurallari.md](docs/pedagoji_kurallari.md) — üretilen içeriğin kuralları (P1–P44); prompt'lar ve kod bu kimliklere atıf yapar.
- [docs/README.md](docs/README.md) — bütün dokümanların listesi, önemli tarihler ve yeni bilginin nereye yazılacağı (karar, kural, bulgu, durum). Yeni doküman yazmadan önce oku.

## Komutlar (repo kökünden)

| Komut | Ne yapar |
| --- | --- |
| `make install` | Backend (`uv sync`) ve frontend (`npm install`) bağımlılıkları |
| `make schemas` | Pydantic → `shared/json-schema/` → `frontend/src/types/generated/schemas.ts` |
| `make schemas-check` | Üretilen dosyalar commit edilenle aynı mı |
| `make test` | Backend testleri (pytest) |
| `make e2e` | Tarayıcıda uçtan uca akış (Chrome, playwright-core); önce iki sunucu çalışmalı; ekran görüntülerini kaydeder. Gerçek LLM ile `E2E_TIMEOUT_SCALE=10`; Vite'ı başka bir backend'e yönlendirmek için `API_TARGET` |
| `make lint` | ruff + TypeScript typecheck |
| `make dev-backend` / `make dev-frontend` | FastAPI (:8000) / Vite (:5173) |
| `make dev-backend-mock` | FastAPI (:8000), API çağrısı yok: sahte LLM (çağrı başına 8 sn bekler, bekleme ekranları görünür) ve sahte ses; çıktılar `runs/mock/` |
| `make eval-mock` / `make eval-status` | Değerlendirme üretimi: bütün adımlar API çağrısı olmadan (`runs/eval_mock`) / gerçek üretimin durumu (`runs/eval`). Gerçek üretim: `cd backend && uv run python -m tutor_eval.generate run --steps agent1 …` (modeller ve konular `eval/generation.json`) |
| `make services` | Postgres ve Redis (docker compose; kod henüz kullanmıyor) |
| `docker compose -f docker-compose.prod.yml up -d --build` | Üretim/pilot kurulumu: backend + Caddy (frontend ve `/api` yönlendirmesi) |

Bir değişikliği bitmiş saymadan önce `make lint` ve `make test` geçmeli.

## Yapı

- `backend/src/tutor/` — Python paketi
    - `schemas/` sözleşme şemaları · `providers/` TTS (EVREN, OpenAI, mock; avatar → ses eşlemesi `tts/voices.json`), LLM (Gemini, OpenAI, EVREN, Anthropic, Alibaba Qwen API `alibaba:`, yerel OpenAI uyumlu sunucu `local:`; web araması dahil; değerlendirme için Gemini ve OpenAI Batch API `llm_batch()`), görsel istemcileri ve web sayfası indirici · `prompts/<dil>/` prompt şablonları
    - `pipeline/` aşamalar (Mimari kararlar 3–5). Konu: (Mod B: `research` →) `ingest → topic` (Agent 1: konu bilgisi + kavram haritası + testler, tek çağrı; `konu_bilgisi.md`'yi kod yazar). Ders: `planner` (kod, kısıtlar) `→ storyboard` (Agent 2, senaryo) `→ writer` (Agent 3, segment başına, paralel) `→ media`.
    - LLM çıktı modelleri her aşamanın `models.py` dosyasındadır; `mocks.py` anahtarsız çalışma için sahte yanıtları üretir.
    - Değerlendirme için: `use_routes()` (`pipeline/llm_step.py`) bir blokta aşamaların modelini, `log_calls_to()` (`providers/llm`) çağrı kaydının yerini belirler; `plan_lesson(tone=…)` tonu profilden bağımsız verir.
    - `jobs/` iş kuyruğu ve ilerleme olayları
    - `api/` FastAPI (`/jobs/{id}/events` SSE akışı) · `config.py` ayarlar
- `frontend/` — Vite + React + TypeScript
    - `src/engine/` framework'ten bağımsız ders motoru (`LessonEngine`, ses portları); testler Vitest ile, sahte ses portuyla
    - `src/screens/` akış ekranları (`App.tsx` akışı yönetir) · `src/components/` `LessonPlayer`, `Avatar`, `Guide` (avatar + konuşma balonu), `ThemeToggle` · görsel dil: [docs/arayuz_tasarimi.md](docs/arayuz_tasarimi.md)
    - `src/i18n/` arayüz metinleri · `src/api/` backend istemcisi · `e2e/` tarayıcı akış testi
    - Geliştirme: `?fast=1` dersi 10 kat hızlı oynatır; `?example=1&autoplay=1` örnek dersi hazırlatıp oynatır; `?lesson=<id>` `runs/<id>/` altındaki hazır dersi oynatır (betiklerle üretilen dersler için)
- `shared/json-schema/` (üretilir) · `shared/examples/` (elle yazılmış örnekler)
- `backend/src/tutor_eval/` — değerlendirme paketi; `tutor`'u kütüphane olarak kullanır, `tutor` onu **içe aktarmaz**. `generate/`: bütün modellerle üretim, çıktılar `runs/eval/<adım>/<konu>/<model>/<tekrar>/` (`manifest.json`, çağrı kaydı, prompt ve cevaplar); `metrics/`: kodla ölçülen metrikler (`make eval-agent1`; `content` okunabilirlik ve plan uyumu, `system` süre ve maliyet, `decision` karar matrisi D9 → `eval/decision/`); `judge/`: hakem ve çözücü (Claude aboneliğinde): madde hazırlama, doğrulama, puanlar (`python -m tutor_eval.judge`), bilinen hata ekleme (`perturb.py`) ve insan etiketleme formu (`human.py`, `human-form` → `runs/eval_judge/insan/form.html`), maddeler ve cevaplar `runs/eval_judge/`, tam çalıştırma orkestratörsüz `judge run` (`runner.py`, grup başına `claude -p`), kalibrasyonun orkestratör talimatı `eval/judge/ORKESTRATOR.md`
- `eval/` — değerlendirme setleri. `generation.json`: üretimin modelleri, konuları, tekrarları. `concept_maps/`: konu kaynakları, elle hazırlanmış referans haritalar, model eşleştirmeleri ve puanlar (betikler `backend/scripts/eval_concept_maps.py`, `score_concept_maps.py`)
- `docs/` — dokümanlar; dizin ve nereye ne yazılacağı: `docs/README.md`
- `runs/` — pipeline ara çıktıları, git'e girmez

## Kurallar

1. **Şema tek doğruluk kaynağıdır:** `backend/src/tutor/schemas/`. Şemayı değiştirdikten sonra:
    - `make schemas` çalıştır.
    - Etkilenen `shared/examples/` dosyalarını güncelle.
    - Testleri geçir.
2. **Üretilen dosyalar elle düzenlenmez:** `shared/json-schema/*`, `frontend/src/types/generated/*`.
3. **`built_lesson.example.json` sunucunun gerçek çıktısıdır:** Bütün alanlar dolu olmalı (`model_dump(mode="json")` ile yazılır). Diğer örnekler elle yazılır ve kendi kurallarımıza uymalıdır; örneğin süre kuralı.
4. **Pipeline aşamaları:** Her aşama JSON alır, JSON verir ve çıktısını `runs/<id>/` altına yazar. Aşamalar birbirinin iç yapısına dokunmaz; yalnızca şemalar üzerinden konuşur.
5. **LLM çağrıları:**
    - Sadece `providers/` üzerinden yapılır. Her çağrı yapılandırılmış çıktı (JSON Schema) kullanır ve sonuç Pydantic ile doğrulanır.
    - İstisna, web araması (Mod B): kaynaklar sağlayıcının kaynak listesinden (grounding metadata, citation) alınır; modelin yazdığı URL'ler kullanılmaz (tasarım dokümanı, Mimari kararlar 8).
    - İstisna, değerlendirme hakemi ve çözücüsü (`tutor_eval`): bu çağrılar Claude aboneliğinde subagent'larla yapılır; cevaplar kodla Pydantic şemasına göre doğrulanır (docs/degerlendirme_plani.md, "Hakem çalıştırma yöntemi").
    - Kodun zaten bildiği alanları (id'ler, sıralar, süreler, dosya yolları) LLM'e ürettirme; kod doldurur.
6. **Prompt'lar koda gömülmez:** `backend/src/tutor/prompts/<dil>/` altında dosya olarak durur. Kullanıcıya görünen metinler de koda gömülmez; frontend'de `i18n/` kullanılır. Kodda Türkçeye özel varsayım yapma, dil `language` alanından gelir.
7. **Anahtarsız çalışma ve testler:**
    - Her sağlayıcı istemcisinin bir mock modu vardır. Anahtar yoksa sistem mock'la uçtan uca çalışabilmelidir.
    - Testler gerçek API çağırmaz. Her testin 30 sn zaman sınırı var (`pytest-timeout`).
    - Arka plan işi başlatan uç noktalar `async def` olmalı; kuyruk çalışan bir event loop ister.
    - API anahtarları yalnızca `.env` dosyasında durur ve asla commit edilmez.
8. **Görseller:** LLM sadece JSON'a `image_prompt` yazar. Görseli `media` aşaması `ImageClient` ile üretir, `runs/<id>/assets/` altına kaydeder ve yolunu `src` alanına yazar.
9. **Ders formatı:**
    - LLM koordinat üretmez; nesneler `region` ile yerleşir.
    - Seslendirme metni (`say.spoken`) LaTeX ya da sembol içermez.
    - Süre kelime sayısından hesaplanır (`settings.words_per_second`).
10. **Dil:** Kod yorumları, docstring'ler, dokümanlar ve kullanıcıya dönük hata mesajları Türkçe; tanımlayıcılar (değişken, fonksiyon, alan adları) İngilizce.

## Durum

Final teslimi 21 Aralık 2026: final rapor, video, poster, git deposu, sunum. Ara rapor teslim edildi. İç plan: tasarım dokümanı, Roadmap (29 Kasım KT4 iç kilometre taşı). Denemelerde görülen sorunlar: [docs/deneme_bulgulari.md](docs/deneme_bulgulari.md).

- **Bitti:**
    - repo iskeleti, şemalar, örnekler, tip üretimi
    - LLM sağlayıcı katmanı (Gemini, OpenAI, EVREN, Anthropic, Alibaba, yerel, mock; Gemini ve OpenAI Batch API); varsayılan LLM Gemini `gemini-2.5-flash` (Google 1 Aralık 2026'dan beri bu isteği `gemini-3.5-flash-lite`'a yönlendiriyor; yeni varsayılan model henüz seçilmedi, adaylar aşağıda)
    - TTS: EVREN `voxcpm2` (`TTS_PROVIDER=evren`), kelime zamanlamaları süreden tahmin; OpenAI (`TTS_PROVIDER=openai`, 18 Aralık, gerçek API ile denenmedi); ses avatara göre `providers/tts/voices.json`
    - süreç içi iş kuyruğu ve SSE
    - pedagoji kuralları; kural ihlalleri uyarıdır (`runs/llm_warnings/`), yeniden deneme yalnızca API hatası ve bozuk şema için
    - üretim hattı: Mod A kaynak alma (PDF, Word, PowerPoint, metin, HTML, VTT/SRT altyazı, yapıştırılan metin); Agent 1 (kavram haritası + tek serbest konu anlatımı + ön/son test, tek çağrı); planlayıcı (kod; yanlış cevaplanan soruları segmente yazar); Agent 2 (senaryo); Agent 3 (segment başına, konu anlatımının tamamını görür); medya
    - hiyerarşik kavram haritası (12 Kasım): 3–8 ana kavram × 2–5 alt kavram, ön koşullar ve etiketli yan bağlantılar; ön test sabit test + çıkarım (P44, `pipeline/assessment`); segment = ana kavram, derinlik alt kavram düzeyinde
    - bütün ekranlar (tanıma testi → konu → ön test → ders → son test → sonuç)
    - gerçek LLM + gerçek TTS ile uçtan uca akış tarayıcıda çalışıyor (`E2E_TIMEOUT_SCALE=10 make e2e`)
    - KT2 kontrolü: aynı konudan iki profile iki farklı ders (`backend/scripts/kt2_two_profiles.py`, rapor `runs/kt2_<konu>.md`, dersler `?lesson=lesson_kt2_<konu>_a|b`)
    - kavram haritası değerlendirmesi (`eval/concept_maps/`): üç konu, referans haritalar, dört model
    - Mod B (yalnızca konu): Gemini Google Search ile tek arama çağrısı; kaynaklar API'nin kaynak listesinden, sayfalar indirilip Mod A hattından geçer (`pipeline/research`, kayıt `00_research.json`, model `LLM_RESEARCH`); konu hazır ekranında bulunan kaynaklar listelenir. Gerçek Gemini ile dört konuda konu hazırlığına kadar denendi; Mod B kaynaklarıyla ders üretimi gerçek LLM ile denenmedi
    - test şıklarının sırası kodla karıştırılır (P5)
    - değerlendirme metrikleri araştırması ([docs/degerlendirme_metrikleri.md](docs/degerlendirme_metrikleri.md))
    - çıkarım (P44) 4 Aralık'ta değişti: çıkarımla 0 verilmez (kural B; simülasyon `eval/inference/rules.json`)
    - değerlendirme (plan [docs/degerlendirme_plani.md](docs/degerlendirme_plani.md), sonuçların özeti [docs/degerlendirme_sonuclari.md](docs/degerlendirme_sonuclari.md), örnek çıktılar `eval/ornekler/`, tarihli kayıtlar [docs/deneme_bulgulari.md](docs/deneme_bulgulari.md), 3–8 Aralık):
        - üretim: 9 model × 6 konu, Agent 1–3 (`runs/eval/`; kod `eval-v1.x`, `eval/generation.json`); Mod B yalnızca Gemini
        - hakem ve çözücü (Claude aboneliği; kapsam 6 Aralık'ta daraltıldı): kontrol listeleri, sadakat, ikili karşılaştırma (Bradley–Terry), ton tahmini, kalibrasyon (insan etiketi, bilinen hata ekleme) → `eval/judge/scores.json`
        - kod metrikleri: `eval/agent1`, `inference`, `content` (okunabilirlik, derinlik–süre, plan uyumu), `system` (süre, token, liste fiyatıyla maliyet; fiyatlar 8 Aralık'ta doğrulandı), `modb`
        - karar matrisi D9 (`eval/decision/`: `matrix.md`, grafikler) ve uçtan uca birleşimler (`backend/scripts/e2e_combos.py`, `runs/eval_e2e/`)
        - ton deneyi (D10a) atlandı; mevcut ton tahmini manipülasyon kontrolü olarak raporlanır. Mod B kısa raporlanır (D6, 7 Aralık)
- **Sıradakiler:**
    - kullanıcı kararı bekleyenler: uygulamanın yeni varsayılan modeli (uçtan uca denenen birleşimler, Agent 1 / 2 / 3: B gpt-6.1-terra / deepseek-v4.1-flash / gpt-6.1-terra, C gpt-6.1-terra / gpt-6-luna / gpt-6.1-terra, D gpt-6-luna / deepseek-v4.1-flash / gpt-6-luna; seçilince önce tasarım dokümanı); pilot kapsamı; referans harita düzeltmeleri (türev, İpek Yolu, İSG)
    - çıkarım (P44): çok kavramlı tek yanlış sorunun bütün kavramlarını 0 yapması (D) kullanıcı denemesinden sonra yeniden ele alınacak
    - kullanıcı denemesi (5–10 kişi), demo; final teslimleri (rapor, video, poster, sunum)
    - açık kalite bulguları: [docs/deneme_bulgulari.md](docs/deneme_bulgulari.md) (özet tablosu en üstte)
    - Mod B: kaynaklarıyla gerçek LLM ile ders üretimi; çok adımlı "kaynak yeterli mi" döngüsü; OpenAI ve Anthropic için arama (arama + JSON birlikte destekleniyorsa JSON yalnızca ek bilgi için)
    - gerçek görsel sağlayıcısı, forced alignment, ses dosyalarını MP3'e çevirme
    - sabit sesli TTS sağlayıcısı: EVREN `voxcpm2` sesi sabitleyemiyor, her adım farklı sesle okunabiliyor (bkz. docs/tts_arastirmasi.md)
