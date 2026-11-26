# CLAUDE.md

Proje A — kişiselleştirilmiş ders üreten sistem. Kullanıcı bir konu ya da kaynak verir; sistem kısa bir ön testle ne bildiğini ölçer, ona özel bir ders üretir ve dersi tarayıcıda avatarla oynatır; ders sonunda kısa bir son test yapar.

## Önce oku

- [docs/proje_a_sistem_tasarimi.md](docs/proje_a_sistem_tasarimi.md) — tek doğruluk kaynağı. Özellikle **Alınan kararlar** ve **Mimari kararlar** bölümleri.
- Bu iki bölümdeki kararlar **veridir, yeniden tartışılmaz.** Bir kararın değişmesi gerektiğini düşünüyorsan kodu değiştirme; dur ve kullanıcıya sor. Karar değişirse önce doküman güncellenir.
- Diğer dokümanlar: [docs/demo_incelemesi.md](docs/demo_incelemesi.md), [docs/tts_arastirmasi.md](docs/tts_arastirmasi.md).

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
| `make services` | Postgres ve Redis (docker compose; kod henüz kullanmıyor) |
| `docker compose -f docker-compose.prod.yml up -d --build` | Üretim/pilot kurulumu: backend + Caddy (frontend ve `/api` yönlendirmesi) |

Bir değişikliği bitmiş saymadan önce `make lint` ve `make test` geçmeli.

## Yapı

- `backend/src/tutor/` — Python paketi
    - `schemas/` sözleşme şemaları · `providers/` LLM (web araması dahil), TTS, görsel istemcileri ve web sayfası indirici · `prompts/<dil>/` prompt şablonları
    - `pipeline/` aşamalar (Mimari kararlar 3–5). Konu: (Mod B: `research` →) `ingest → topic` (Agent 1: konu bilgisi + kavram haritası + testler, tek çağrı; `konu_bilgisi.md`'yi kod yazar). Ders: `planner` (kod, kısıtlar) `→ storyboard` (Agent 2, senaryo) `→ writer` (Agent 3, segment başına, paralel) `→ media`.
    - LLM çıktı modelleri her aşamanın `models.py` dosyasındadır; `mocks.py` anahtarsız çalışma için sahte yanıtları üretir.
    - `jobs/` iş kuyruğu ve ilerleme olayları
    - `api/` FastAPI (`/jobs/{id}/events` SSE akışı) · `config.py` ayarlar
- `frontend/` — Vite + React + TypeScript
    - `src/engine/` framework'ten bağımsız ders motoru (`LessonEngine`, ses portları); testler Vitest ile, sahte ses portuyla
    - `src/screens/` akış ekranları (`App.tsx` akışı yönetir) · `src/components/` `LessonPlayer`, `Avatar`, `Guide` (avatar + konuşma balonu), `ThemeToggle` · görsel dil: [docs/design.md](docs/design.md)
    - `src/i18n/` arayüz metinleri · `src/api/` backend istemcisi · `e2e/` tarayıcı akış testi
    - Geliştirme: `?fast=1` dersi 10 kat hızlı oynatır; `?example=1&autoplay=1` örnek dersi hazırlatıp oynatır; `?lesson=<id>` `runs/<id>/` altındaki hazır dersi oynatır (betiklerle üretilen dersler için)
- `shared/json-schema/` (üretilir) · `shared/examples/` (elle yazılmış örnekler)
- `eval/` — değerlendirme setleri. `concept_maps/`: konu kaynakları, elle hazırlanmış referans haritalar, model eşleştirmeleri ve puanlar (betikler `backend/scripts/eval_concept_maps.py`, `score_concept_maps.py`)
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

Faz 4 (23–29 Kasım, entegrasyon ve kullanıcı denemesi) sürüyor. Dönem 29 Kasım'da biter (bkz. tasarım dokümanı, Roadmap).

- **Bitti:**
    - repo iskeleti, şemalar, örnekler, tip üretimi
    - LLM sağlayıcı katmanı (Gemini, OpenAI, EVREN, Anthropic, mock); varsayılan LLM Gemini `gemini-2.5-flash`
    - TTS: EVREN `voxcpm2` (`TTS_PROVIDER=evren`), kelime zamanlamaları süreden tahmin
    - süreç içi iş kuyruğu ve SSE
    - pedagoji kuralları; kural ihlalleri uyarıdır (`runs/llm_warnings/`), yeniden deneme yalnızca API hatası ve bozuk şema için
    - üretim hattı: Mod A kaynak alma (PDF, Word, PowerPoint, metin, HTML, VTT/SRT altyazı, yapıştırılan metin); Agent 1 (kavram haritası + tek serbest konu anlatımı + ön/son test, tek çağrı); planlayıcı (kod; yanlış cevaplanan soruları segmente yazar); Agent 2 (senaryo); Agent 3 (segment başına, konu anlatımının tamamını görür); medya
    - hiyerarşik kavram haritası (12 Kasım): 3–8 ana kavram × 2–5 alt kavram, ön koşullar ve etiketli yan bağlantılar; ön test sabit test + çıkarım (P44, `pipeline/assessment`); segment = ana kavram, derinlik alt kavram düzeyinde
    - bütün ekranlar (tanıma testi → konu → ön test → ders → son test → sonuç)
    - gerçek LLM + gerçek TTS ile uçtan uca akış tarayıcıda çalışıyor (`E2E_TIMEOUT_SCALE=10 make e2e`)
    - KT2 kontrolü: aynı konudan iki profile iki farklı ders (`backend/scripts/kt2_two_profiles.py`, rapor `runs/kt2_<konu>.md`, dersler `?lesson=lesson_kt2_<konu>_a|b`)
    - kavram haritası değerlendirmesi (`eval/concept_maps/`): üç konu, referans haritalar, dört model
    - Mod B (yalnızca konu): Gemini Google Search ile tek arama çağrısı; kaynaklar API'nin kaynak listesinden, sayfalar indirilip Mod A hattından geçer (`pipeline/research`, kayıt `00_research.json`, model `LLM_RESEARCH`); konu hazır ekranında bulunan kaynaklar listelenir. Mock ile sınandı; gerçek Gemini ile uçtan uca denenmedi
- **Sıradakiler:**
    - ders kalitesi için değerlendirme seti (rubrik, sahte profiller, LLM-as-judge); P28 (kelime sayısı) uyarıları sık
    - çıkarımın (P44) etkisini ölçmek: yanlış cevaplanan tek bir ileri soru birden fazla alt kavramı 0 yapıyor; ana kavram puanı kısmi kanıttan hesaplanabiliyor
    - kullanıcı denemesi (5–10 kişi), demo ve dönem sonu raporu
    - kalite bulguları (25 Kasım, Gemini ile e2e; konu `topic_8a6fba1f47`, ders `lesson_3a458a3942`):
        - doğru şık hiçbir soruda ilk sırada değil (14/14); kod şıkları karıştırmıyor (P5). E2E'nin "2. şık = yanlış cevap" varsayımı da gerçek LLM'de geçersiz, sonuç ekranındaki puanlar anlamsız
        - Agent 1 "Fotosenteze Giriş" ana kavramı üretti; P43 yasaklıyor ama yalnızca prompt'ta (kaynak 3 cümleydi)
        - P28: 3 segmentin 2'sinde seslendirme hedefin %23–25 altında; bir segmentte P42 (LaTeX görsel bölgesinde)
        - e2e'nin `07_ders_oynuyor` ekran görüntüsünde tahta boş; `?lesson=` ile açınca içerik görünüyor (ilk ses geç yükleniyor olabilir)
        - Gemini düşünme token'ları `llm_calls.jsonl`'a girmiyor (`candidates_token_count`); maliyet olduğundan düşük görünür
    - Mod B bulguları (25 Kasım, gerçek Gemini; konu `topic_5639d7ca60`, "Fotosentez"):
        - arama 9 sn (9 sayfa bulundu, 5'i kullanıldı), Agent 1 68 sn; kaynakların hepsi eğitim sitesi, dış bilgi işareti yok
        - Khan Academy sayfaları JavaScript ile yüklendiği için 288 karakter çıktı ve atlandı; bu tür siteler kaynak olarak kullanılamıyor
        - yine "Fotosenteze Genel Bakış" ana kavramı (P43, yalnızca prompt'ta); iki ana kavramda 6 alt kavram (sınır 5)
        - parçaların 19/43'ü Vikipedi'den: uzun bir sayfa kaynak setinde baskın oluyor (sayfa başına üst sınır yok)
        - PDF kaynağında başlık çıkmıyor, alan adı kullanılıyor
        - arama aracının istek başına ücreti bilinmiyor; maliyet kaydında yok
    - Mod B bulguları (26 Kasım, gerçek Gemini, tarayıcıdan üç konu; `topic_751d59e5bb` tarih, `topic_dbf7924e58` türev, `topic_60957c69a8` Engelmann deneyi):
        - konu hazırlığı ekranda 56–134 sn; arama 12–14 sn, gerisi Agent 1'in cevap süresi (tarihte 118 sn)
        - Scribd sayfaları da JavaScript yüzünden atlanıyor; iki sayfa SSL sertifika zinciri hatası verdi (`CERTIFICATE_VERIFY_FAILED`), yedek sayfalar yetti
        - doğru şık 21 ön test sorusunun yalnızca 1'inde ilk sırada; en uzun şık 21'in 11'inde doğru (P5)
        - kapsam taşması: "Türev"de çok değişkenli türev ve Jacobi matrisi ana kavram oldu (Vikipedi); konu hazırlığı öğrenci seviyesini bilmiyor
        - dar konuda alt kavramlar bir anlatımın bölümleri ("Deneyin Amacı / Kurulumu / Gözlemleri"); P43'teki "bağımsız bilinebilir" tanımına uymuyor; ön koşul döngüsü uyarısı
        - Türev: test sorusu haritada olmayan bir kavram anahtarına bağlandı (atıldı); ön ve son testte birer ana kavram ölçülmüyor (P2)
    - Mod B: gerçek Gemini ile uçtan uca deneme; çok adımlı "kaynak yeterli mi" döngüsü; OpenAI ve Anthropic için arama (arama + JSON birlikte destekleniyorsa JSON yalnızca ek bilgi için)
    - gerçek görsel sağlayıcısı, forced alignment, ses dosyalarını MP3'e çevirme
    - sabit sesli TTS sağlayıcısı: EVREN `voxcpm2` sesi sabitleyemiyor, her adım farklı sesle okunabiliyor (bkz. docs/tts_arastirmasi.md)
