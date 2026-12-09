# Değerlendirme Sonuçları

Tarih: 2026-12-09 · Amaç: Değerlendirmenin bütün sonuçlarını final raporu yazacak kişi için tek yerde, yorumuyla ve sınırlarıyla vermek

Bu doküman sonuçların özetidir; yöntemin ayrıntısı [degerlendirme_plani.md](degerlendirme_plani.md)'de, hakem soruları [hakem_rubrigi.md](hakem_rubrigi.md)'de, tarihli kayıtlar ve sorunlar [deneme_bulgulari.md](deneme_bulgulari.md)'de. Ham çıktılar (`runs/`, ~1,7 GB) git'e girmez; sayıların hepsi git'teki `eval/` dosyalarındandır ve her bölümde kaynağı yazılıdır. Niteliksel örnekler (bir konunun bütün modellerdeki harita, senaryo ve ders metinleri): [eval/ornekler/](../eval/ornekler/README.md).

## Okurken

- **Kalite q:** İkili karşılaştırmanın Bradley–Terry puanı (bt, 0 = ortalama model) ortalama bir modele karşı kazanma olasılığına çevrilir: q = 1 / (1 + e^−bt). %95 bootstrap güven aralıkları çakışan modeller **ayırt edilemedi** diye yazılmalı (plandaki karar; hakem beraberliği nadiren verdiği için yakın modellerin farkı büyük görünebilir).
- **Kontrol listesi oranı:** O maddeye "evet" denen segment/ders oranı (uygulanamaz olanlar hariç); ortalama, hakemle güvenilir ölçülemeyen maddeler çıkarılarak alınır.
- **Model adları** `sağlayıcı:model` biçimindedir. Sağlayıcılar: Gemini (Google), OpenAI, Alibaba (Qwen ve DeepSeek API), EVREN (kurum içi sunucu), yerel (Kaggle'da vLLM ile çalıştırılan açık ağırlıklı Qwen2.5).
- Sayılarda ondalık ayırıcı virgüldür; tablolardaki model sırası o tablonun kalite sırasıdır.

## 1. Ne ölçüldü, nasıl üretildi

**Sorular** (plan, "Cevaplanacak sorular"): (1) Sistem öğrenciye göre farklı ve iyi ders üretiyor mu? (2) Hangi durumda hangi model uygun (rol başına kalite, süre, maliyet → karar matrisi)? (3) Ton seçimi metne yansıyor mu? Ton deneyinin pilot kısmı ve ayrı ton üretimi yapılmadı (bkz. §10).

**Düzen:** Önce bütün modellerle aynı girdilerden üretim, sonra ayrı değerlendirme. Agent 2 ve 3 karşılaştırmasında girdi sabittir: bütün modeller Gemini'nin konu paketiyle (Agent 1) ve Agent 3'te Gemini'nin senaryosuyla (Agent 2) çalıştı; böylece her fark ölçülen role aittir.

- **Konular (6):** Fotosentez, Kurtuluş Savaşı, Newton'ın hareket yasaları, İpek Yolu, Türev, İSG kişisel koruyucu donanım. Kaynaklar `eval/concept_maps/topics/`. Sayısal: Newton, Türev; diğerleri sözel. Kaynak uzunluğu ~1.250–2.700 kelime.
- **Sahte öğrenciler (2):** a: lise, futbol, yavaş ve temelden, samimi-esprili ton; ön testte her soruyu yanlış yapar. b: üniversite, müzik, hızlı ve özet, resmi ton; yalnızca son ana kavramın sorularını yanlış yapar (`backend/src/tutor_eval/generate/profiles.py`).
- **Modeller (9):** `gemini:gemini-2.5-flash` (temel), `openai:gpt-6.1-terra`, `openai:gpt-6-luna`, `alibaba:qwen4-max`, `alibaba:qwen3.8-flash`, `alibaba:deepseek-v4.1-flash`, `evren:gemma-4-31b`, `local:Qwen/Qwen2.5-14B-Instruct`, `local:Qwen/Qwen2.5-7B-Instruct`. Seçim ve elenenler: plan, "Modeller" (`eval/generation.json`).

**Üretim dökümü** (`runs/eval/`, kod `eval-v1.x`):

| Adım | Ne | Çalıştırma | Başarısız |
| --- | --- | --- | --- |
| Agent 1 | 6 konu × 3 tekrar × 9 model | 162 | 3 (Qwen2.5-14B 2, Qwen2.5-7B 1) |
| Agent 2 | 6 konu × 2 profil × 2 tekrar × 9 model | 216 | 0 |
| Agent 3 | 6 konu × 2 profil × 1 tekrar × 9 model (540 segment) | 108 ders | 0 |
| Mod B | 6 konu, yalnızca Gemini | 6 | 0 |

Çağrı düzeyinde hata (API hatası ya da şemaya uymayan çıktı, yeniden denenir): yerel Qwen2.5 30/235, EVREN 7/109, diğerleri 0.

**Harcama** (liste fiyatıyla; Batch API yarı fiyat): Alibaba 4,47 $ (bir kısmı ücretsiz kotadan), Gemini 2,13 $, OpenAI 1,38 $, EVREN ve yerel 0 $; uçtan uca deneme 0,58 $. Toplam ~8,6 $. Hakem ve çözücü Claude aboneliğinden çalıştı (tam çalıştırma 397 `claude -p` süreci; API'de olsaydı ~26 $). Fiyatlar 8 Aralık'ta sağlayıcı sayfalarından doğrulandı (plan, "Maliyet tahmini").

## 2. Hakem ve güvenilirliği

LLM hakem: Claude Haiku 5.5 ve Sonnet 5.5 (Sonnet düşük düşünme seviyesinde). Görev başına hakem kalibrasyonla seçildi (plan, "Kalibrasyon sonucu"): sadakat aşama 1, ders ve senaryo kontrol listesi, senaryo karşılaştırması, ton ve çözücü Haiku; segment kontrol listesi, segment karşılaştırması ve sadakat aşama 2 Sonnet. Kota için kapsam daraltıldı (6 Aralık): segment görevleri her dersin segmentlerinin yarısında (60 yuvanın 33'ü).

| Kanıt | Sonuç | Kaynak |
| --- | --- | --- |
| İnsanla uyum, segment kontrol listesi (30 segment, 1 etiketleyen) | Sonnet α 0,84 (Haiku 0,74) | `eval/judge/scores.json` → `human` |
| İnsanla uyum, segment karşılaştırması (30 çift) | Sonnet α 0,65 (beraberlik hariç 0,77); eşik 0,667'nin hemen altı, gerekçesiyle raporlanır | aynı |
| Bilinen hata ekleme: sadakat (sayı 10 artırıldı, 30 segment) | Yakalama 30/30, yanlış alarm 0 (Sonnet) | `perturb` |
| Hata ekleme: karşılaştırma (bozuk segment, 20 çift) | Sonnet 20/20 doğru; bozuk hâl uzunken de 10/10 | `perturb` |
| Hata ekleme: kontrol listesi | Çözümlü örnek (K5) ve ekran = ses (K13) 10/10; tekrar (K12) 6/10 → K12 raporlanmaz | `perturb` |
| Ayna (aynı çift ters sırayla) | Segment: %100 tutarlı; senaryo: %90 | `pairwise_agent3/2.mirror_consistency` |
| Uzunluk yanlılığı (kararlı çiftlerde uzun olanın kazanma oranı) | Segment 0,50 (yanlılık yok); **senaryo 0,59** (hafif yanlılık) | `longer_wins` |
| Aynı hakemin iki cevabı (tekrar kümesi) | Segment karşılaştırması α 0,67; senaryo karşılaştırması 0,69; ton 1,0 | `agreement.*.self` |

Hakemle ölçülemeyen segment maddeleri (raporda "hakemle ölçülemedi"): K1 terimler açıklanıyor mu, K3 önce sezgi, K12 önceki segmenti tekrar etmeme, K13 ekran yazısı seslendirmenin aynısı değil. K2, K7, K14'te cevapların neredeyse hepsi "evet" olduğu için α yerine uyum yüzdesi verilir. Ders ve senaryo kontrol listeleri ile senaryo karşılaştırmasında yalnızca Haiku–Sonnet uyumu var (insan etiketi yok; aynı aileden iki hakem zayıf kanıttır); senaryo kontrol listesinde bazı maddelerin uyumu düşük (s1 slayt sırası, s5 tercih uyumu, s7 içerik yazmama; α < 0,45).

## 3. Agent 3: ders metni (D3)

**İkili karşılaştırma** (Sonnet, 242 karşılaştırma; aynı konu, profil ve segment için iki modelin metni; "bu öğrenciye hangisi daha iyi öğretiyor"):

| Model | bt | %95 GA | q |
| --- | --- | --- | --- |
| alibaba:qwen4-max | 2,15 | 1,47 – 3,14 | 0,90 |
| openai:gpt-6.1-terra | 1,80 | 1,21 – 2,54 | 0,86 |
| openai:gpt-6-luna | 1,15 | 0,59 – 1,82 | 0,76 |
| gemini:gemini-2.5-flash | 0,78 | 0,24 – 1,38 | 0,69 |
| alibaba:deepseek-v4.1-flash | 0,69 | 0,11 – 1,33 | 0,67 |
| alibaba:qwen3.8-flash | 0,32 | −0,30 – 0,98 | 0,58 |
| evren:gemma-4-31b | −0,41 | −0,95 – 0,05 | 0,40 |
| local:Qwen2.5-14B | −2,14 | −3,22 – −1,37 | 0,11 |
| local:Qwen2.5-7B | −4,33 | −5,25 – −3,65 | 0,01 |

Yorum: qwen4-max, terra ve luna üst grup (aralıklar çakışıyor, aralarında sıra kesin değil); Gemini, deepseek ve qwen3.8 orta grup (luna ile de çakışıyor); gemma altta; iki Qwen2.5 her şeyden açıkça kötü ve birbirinden de ayrı. Hakemin kararı en çok yanlış kavramaların ele alınması (69), açıklık (63) ve öğrenci düzeyine uygunluk (37) üzerinden verdi. Kırılım (`eval/decision/matrix.md`): sayısal konularda luna, sözel konularda qwen4-max ve terra öne çıkıyor; kısa kaynakta qwen3.8 belirgin biçimde düşüyor (bu alt kümeler 70–170 karşılaştırma, aralıklar geniş).

**Kontrol listesi, sadakat, okunabilirlik:**

| Model | Segment listesi | Ders listesi | Desteklenen iddia | Çelişen iddia | Ateşman (ses) |
| --- | --- | --- | --- | --- | --- |
| openai:gpt-6-luna | 0,95 | 0,94 | %90 | 0 | 60 |
| alibaba:qwen4-max | 0,94 | 0,96 | %88 | 0 | 70 |
| openai:gpt-6.1-terra | 0,94 | 0,88 | %90 | 1 | 63 |
| alibaba:deepseek-v4.1-flash | 0,92 | 0,77 | %87 | 2 | 68 |
| evren:gemma-4-31b | 0,89 | 0,85 | %85 | 1 | 61 |
| alibaba:qwen3.8-flash | 0,88 | 0,96 | %84 | 2 | 69 |
| gemini:gemini-2.5-flash | 0,87 | 0,85 | %89 | 1 | 61 |
| local:Qwen2.5-14B | 0,68 | 0,46 | %90 | 4 | 56 |
| local:Qwen2.5-7B | 0,55 | 0,42 | %89 | 5 | 59 |

- Segment listesi (Sonnet, model başına 33–38 segment) K2, K4–K11, K14'ün ortalaması. Ders listesi (Haiku, 12 ders): geçişler, tek selamlama, ton tutarlılığı, istenen ton.
- **Sadakat** (iki aşama): Haiku metni atomik iddialara böler ve konu bilgisine göre etiketler; "çelişiyor" denenleri Sonnet yeniden kontrol eder. 9 modelde ~4.400 iddia; toplam 16 çelişki, 9'u Qwen2.5'lerde. "Kaynakta yok" oranı %9–16 (genel bilgi eklemesi, hata sayılmaz). Qwen2.5'lerin desteklenen oranı yüksek görünür çünkü daha az ve daha basit iddia kuruyorlar (segment başına ~11–12, diğerleri ~15–16).
- **Ateşman okunabilirlik** (Türkçe; 50–69 "orta güçlükte"): bütün modeller orta düzeyde; seslendirmede cümle ortalaması 9–12 kelime.
- Kod metrikleri (`eval/content/scores.json`): **`detailed` segmentler hedef sürenin altında** (seslendirme süresinin hedefe oranı, medyan 0,48–0,84; Gemini, luna ve terra ~1), `recap` ve `standard` hedefi aşıyor. Kişiselleştirme sırası doğru (her derste `detailed` segment `standard`'dan uzun) ama fark planın istediğinden az. Açık bulgu (P28).

## 4. Agent 2: senaryo (D3)

**İkili karşılaştırma** (Haiku, 154 karşılaştırma; 6 Aralık'ta kota nedeniyle Sonnet'ten Haiku'ya geçti, Haiku–Sonnet α 0,69):

| Model | bt | %95 GA | q | Senaryo listesi | Plan uyumu P16 / P17 |
| --- | --- | --- | --- | --- | --- |
| alibaba:deepseek-v4.1-flash | 2,39 | 1,62 – 3,97 | 0,92 | 0,93 | %89 / %98 |
| alibaba:qwen4-max | 0,98 | 0,28 – 1,83 | 0,73 | 0,94 | %100 / %100 |
| openai:gpt-6-luna | 0,88 | 0,23 – 1,63 | 0,71 | 0,96 | %98 / %100 |
| alibaba:qwen3.8-flash | 0,79 | 0,15 – 1,47 | 0,69 | 0,95 | %100 / %100 |
| openai:gpt-6.1-terra | 0,77 | 0,03 – 1,50 | 0,68 | 0,98 | %100 / %100 |
| gemini:gemini-2.5-flash | 0,01 | −0,89 – 0,85 | 0,50 | 0,91 | %100 / %90 |
| evren:gemma-4-31b | −0,39 | −1,34 – 0,24 | 0,41 | 0,96 | %100 / %100 |
| local:Qwen2.5-14B | −2,46 | −3,54 – −1,70 | 0,08 | 0,62 | %64 / %72 |
| local:Qwen2.5-7B | −2,99 | −4,05 – −2,40 | 0,05 | 0,62 | %33 / %90 |

Yorum: deepseek'in puanı en yüksek ama aralığı qwen4-max ve luna ile kenarda çakışıyor; ayrıca bu görevde hakemde **hafif uzunluk yanlılığı** var (uzun senaryo %59 kazanıyor) ve deepseek'in senaryoları API modelleri içinde en uzunu (ortalama ~4.300 çıktı token'ı). Kontrol listesi deepseek'i değil terra'yı öne koyuyor. Dolayısıyla "deepseek senaryoda en iyi" denebilir ama kesin değil. Plan uyumu (kod, modelin onarılmamış ilk çıktısı): P15 aynı segmentler aynı sırada (Qwen2.5-14B dışında %100), P16 slayt süreleri hedefin ±%20'si, P17 `detailed` segmentte çözümlü örnek.

## 5. Agent 1: kavram haritası ve testler (D1, D2)

Kod metrikleri (`eval/agent1/scores.json`; model başına 18 çalıştırma):

| Model | Ana / alt kavram (ort.) | Harita kuralı ihlali (P43) | "Genel bakış" kavramı | Ölçülmeyen ana kavram | En uzun şık doğru | Çözücü (kaynakla) |
| --- | --- | --- | --- | --- | --- | --- |
| openai:gpt-6.1-terra | 6,1 / 17,3 | 0 | 0 | 2 | %23 | %99 |
| openai:gpt-6-luna | 4,6 / 16,0 | 3 | 0 | 1 | %40 | %100 |
| alibaba:qwen4-max | 5,8 / 19,7 | 1 | 3 | 3 | %51 | %99 |
| alibaba:qwen3.8-flash | 5,1 / 14,3 | 0 | 2 | 10 | %55 | %99 |
| gemini:gemini-2.5-flash | 5,6 / 21,1 | 8 | 5 | 9 | %53 | %100 |
| alibaba:deepseek-v4.1-flash | 5,8 / 18,4 | 6 | 3 | 10 | %58 | %98 |
| evren:gemma-4-31b | 4,9 / 11,2 | 5 | 3 | 13 | %50 | %100 |
| local:Qwen2.5-14B | 3,0 / 6,5 | 11 | 2 | 24 | %35 | %93 |
| local:Qwen2.5-7B | 4,1 / 10,1 | 31 | 0 | 68 | %12 | %81 |

- "En uzun şık doğru": doğru cevabın en uzun şık olma oranı; şans düzeyi %25. Yüksekse öğrenci bilmeden tahmin edebilir (IWF madde yazım kusuru). terra şans düzeyinde, diğer API modellerinin çoğu iki katı. Qwen2.5'lerin düşük oranı iyi kalite değil: ön testi son teste kopyalıyorlar (14B'de 42, 7B'de 44 soru) ve ana kavramların çoğunu ölçmüyorlar.
- **Çözücü** (Haiku soruları cevap anahtarı olmadan çözer): kaynakla ve kaynaksız doğruluk aynı ve tavanda (%98–100). Soruların cevaplanabilir olduğunu gösterir ama soruların kaynağa özgü olup olmadığını ölçemez (sorular genel bilgiyle çözülebiliyor); sınırlılık.
- **Referans haritaya göre doğruluk** (F1) yalnızca önceki çalışmada 3 konuda ve 4 modelde ölçüldü (`eval/concept_maps/scores.json`): alt kavram F1 ortalaması Gemini 0,97, terra 0,93, Claude Haiku 0,92, gpt-5-mini 0,88. Değerlendirmenin 9 modeli için hesaplanmadı (eşleştirme gerekiyor). Yani Agent 1'de tek bir kalite sayısı yok; karar matrisinde kural metrikleri yan yana verildi.

## 6. Ön test çıkarımı (D4)

LLM'siz simülasyon (9 modelin haritaları, 4 bilgi profili, profil başına 200 sahte öğrenci, %10 kayma): çıkarım kuralı, konuyu iyi bilen öğrencide çıkarımla verilen 0'ların ~%90'ında yanılıyordu. Dört aday kural aynı öğrencilerle karşılaştırıldı ve **B seçildi** (4 Aralık): çıkarımla 0 verilmez, ön koşulu bilinmeyen kavram 0,5 (`standard`) alır. Tablo ve gerekçe: plan, D4; sonuçlar `eval/inference/`. Keşif bulgusu: gereksiz `detailed` anlatımın asıl kaynağı, birden çok kavramı ölçen tek yanlış sorunun hepsini 0 yapması (kural D); pilottan sonra yeniden ele alınacak.

## 7. Kişiselleştirme (D5)

- Aynı konudan iki profile farklı plan (`eval/ornekler/newton/plan_a.md` ve `plan_b.md`): a'da 7 segment, çoğu `detailed`; b'de 6 segment, çoğu `recap` ve `standard`, hedef süreler kısa.
- Hakem (segment listesi, Sonnet): K8 anlatım planlanan derinliğe uygun mu: API modelleri %78–94, Qwen2.5 %17–34. K9 ön testte yanlış cevaplanan soruya değiniliyor mu: Qwen2.5-7B dışında %96–100. K6 ilgi alanı kullanımı uygun mu: API modellerinde %65–94, Qwen2.5'lerde %50–67.
- Kod: derinlik–süre uyumu (§3): sıra doğru, fark az.
- Kör eşleştirme (hakem metni hangi öğrenciye ait bulabiliyor mu) bilerek yapılmadı: iki profil o kadar farklı ki görev tavanda kalırdı (plan, D5).

## 8. Mod B: web araştırması (D6)

Kısa raporlanır (karar, 7 Aralık). Üretim sırasında `gemini-2.5-flash` isteğine `gemini-3.5-flash-lite` cevap verdi: Google modeli kaldırdı ve 1 Aralık 2026'dan beri istekleri otomatik yönlendiriyor. Bu yüzden Mod B haritaları Mod A ile karşılaştırılmaz. Kaynak metrikleri (`eval/modb/scores.json`, 6 konu): aramanın bulduğu 39 sayfadan 35'i denendi, 26'sı kullanıldı (kullanılabilir oran %74). Atlanma nedenleri: 6 metin çok kısa, 2 sayfa çok büyük, 1 erişim engeli (403); 4 sayfa kaynak sınırı dolduğu için denenmedi. Tek bir sayfanın kaynak setindeki payı ortalama %46. Dış bilgi işaretli kavram yok. Konu başına ~20 sn. Haritalar dar (ör. Newton 3 ana / 5 alt kavram).

## 9. Sistem, karar matrisi ve uçtan uca deneme (D7, D9)

**Süre ve maliyet** (`eval/system/scores.json`, `eval/decision/matrix.md`; medyan süre, çağrı başına; maliyet liste fiyatıyla ders başına = Agent 1 + Agent 2 + 5 × Agent 3):

| Model | Agent 1 (sn) | Agent 2 (sn) | Agent 3 (sn) | Ders başına |
| --- | --- | --- | --- | --- |
| openai:gpt-6-luna | 44* | 15* | 12 | 0,016 $ |
| alibaba:qwen3.8-flash | 72 | 28 | 20 | 0,018 $ |
| alibaba:deepseek-v4.1-flash | 53 | 20 | 12 | 0,057 $ |
| openai:gpt-6.1-terra | (Batch) | (Batch) | (Batch) | 0,154 $ |
| gemini:gemini-2.5-flash | 88 | 38** | 20** | 0,188 $ |
| alibaba:qwen4-max | 93 | 35 | 21 | 0,214 $ |
| evren:gemma-4-31b | 256 | 131 | 103 | kurum içi kredi |
| local:Qwen2.5-14B / 7B | 864 / 835 | 509 / 269 | 276 / 285 | 0 (Kaggle 2×T4) |

\* Tek bir Batch dışı çağrı. \** Uygulama kayıtlarından (değerlendirmede Batch API kullanıldı; Batch süresi kuyruk beklemesidir).

**Karar matrisi** (D9): plandaki kurallar sonuçlardan önce sabitlendi: varsayılan = toplam bekleme ≤ 3 dk içinde en yüksek Agent 3 kalitesi; hızlı/ucuz = kalitesi varsayılanın en fazla %10 altında olan en hızlı/ucuz model; ayrıca yurt içi ve yerel. Tek modelli yapılandırmada sonuç: varsayılan ve hızlı qwen4-max (bekleme 148 sn), ucuz gpt-6.1-terra (eşiği yalnızca bu iki model geçti), yurt içi gemma-4-31b, yerel Qwen2.5-14B. Bekleme = konu hazırlığı + senaryo + ilk segment (oynatıcı ilk segment hazır olunca başlar). Grafikler: `eval/decision/*.svg` (kalite–süre, kalite–maliyet, Bradley–Terry aralıkları).

**Uçtan uca birleşimler** (8 Aralık, `backend/scripts/e2e_combos.py`; rollere farklı model; Newton, iki profil; ayrıntı deneme_bulgulari.md):

| Birleşim (Agent 1 / 2 / 3) | Konu hazırlığı | Ders başlayana kadar (a / b) | Ders başına |
| --- | --- | --- | --- |
| B: terra / deepseek / terra | 109 sn | 72 / 48 sn | ~0,15 $ |
| C: terra / luna / terra | 109 sn | 63 / 48 sn | ~0,13 $ |
| D: luna / deepseek / luna | 66 sn | 70 / 27 sn | ~0,03 $ |

Hepsi hatasız çalıştı. Birleşimlerin kalitesi ayrıca hakemle ölçülmedi; rol başına sonuçlardan alınır. **Uygulamanın varsayılan modeli henüz seçilmedi** (şu an `gemini-2.5-flash`, fiilen `gemini-3.5-flash-lite`).

## 10. Ton (D10)

Ayrı ton üretimi ve ton deneyi yapılmadı (kapsam kararı). Mevcut derslerle **manipülasyon kontrolü**: Haiku, tonu söylenmeden segmentin tonunu tahmin etti (108 segment; şans %33): doğruluk %57. Samimi-esprili tonun %52'si, resmi tonun %63'ü doğru bulundu; hatalar çoğunlukla "samimi ama ciddi"ye kayıyor (resmi → samimi-ciddi 20, esprili → samimi-ciddi 16). Model başına %42 (deepseek, terra, Qwen2.5-7B) ile %75 (qwen3.8, gemma, luna) arası (12 segment; küçük örneklem). Yorum: ton metne yansıyor ama sınırlar bulanık; özellikle bazı modeller resmi ve esprili tonu ayırt edilecek kadar belirgin yazmıyor. Ders listesindeki "istenen ton" maddesi (d4) de bunu destekliyor (%50–100).

## 11. Sınırlılıklar (raporda yazılmalı)

- Tek insan etiketleyen; insanlar arası uyum ölçülemedi. Hakemler aynı aileden (Claude); ders ve senaryo kontrol listeleri ile senaryo karşılaştırmasında insan kanıtı yok.
- İkili karşılaştırmanın insanla α'sı eşiğin hemen altında (0,65); senaryo karşılaştırmasında hafif uzunluk yanlılığı.
- Kota için kapsam daraltıldı: segment görevleri yarı örneklemde, Sonnet düşük düşünme seviyesinde, senaryo karşılaştırması Haiku'da.
- Agent 1'de tek bir kalite sayısı yok; harita F1'i yalnızca önceki 4 modelde; çözücü tavanda.
- Agent 2 ve 3 Gemini'nin girdileriyle ölçüldü; rollerin birbirinden bağımsız olduğu varsayılır (uçtan uca deneme yalnızca süre ve maliyeti doğruladı).
- Agent 3 profil başına tek tekrar; konu türü kırılımında örneklem küçük.
- Batch API ile üretilen modellerin süresi yok ya da tek çağrıya dayanıyor; Gemini sağlayıcı tarafından değerlendirme sonrasında başka modele yönlendirildi.
- Mod B yalnızca Gemini ile ve yönlendirilmiş modelle; Mod B kaynaklarıyla ders üretilmedi.
- Kullanıcı denemesi (pilot) henüz yapılmadı: öğrenme kazanımı ölçülmedi; bütün sonuçlar içerik kalitesine dairdir.

## Kaynak dosyalar

| Dosya | İçerik | Üreten |
| --- | --- | --- |
| `eval/judge/scores.json` | hakem puanları, uyum, hata ekleme, insan uyumu | `python -m tutor_eval.judge aggregate --write` |
| `eval/agent1/scores.json` | Agent 1 kod metrikleri | `make eval-agent1` |
| `eval/inference/` | P44 simülasyonu ve kural karşılaştırması | `python -m tutor_eval.metrics.inference` |
| `eval/content/scores.json` | okunabilirlik, derinlik–süre, plan uyumu | `python -m tutor_eval.metrics.content --write` |
| `eval/system/scores.json` | süre, token, maliyet, uyarılar | `python -m tutor_eval.metrics.system --write` |
| `eval/modb/scores.json` | Mod B kaynak metrikleri | `python -m tutor_eval.metrics.modb --write` |
| `eval/decision/` | karar matrisi ve grafikler | `python -m tutor_eval.metrics.decision --write` |
| `eval/concept_maps/scores.json` | referans haritaya göre F1 (önceki çalışma) | `backend/scripts/score_concept_maps.py` |
| `eval/ornekler/` | okunabilir örnek çıktılar | `backend/scripts/export_examples.py` |

Betikler `backend/` klasöründen `uv run` ile çalışır ve `runs/` klasörünü okur; `runs/` olmadan yeniden üretilemez, ama sonuç dosyaları git'tedir.
