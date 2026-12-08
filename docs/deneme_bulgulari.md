# Deneme Bulguları

Tarih: 2026-11-25 · Amaç: Gerçek LLM ile yapılan denemelerde ve kod incelemelerinde görülen sorunları tek yerde tutmak; neyin açık, neyin çözülmüş olduğunu izlemek

Bu dosya bir kayıt defteridir: kararlar burada alınmaz. Bir bulgu kural ya da tasarım değişikliği gerektiriyorsa önce [pedagoji_kurallari.md](pedagoji_kurallari.md) ya da [sistem_tasarimi.md](sistem_tasarimi.md) güncellenir, sonra buradaki durum "çözüldü" yapılır. Bulguları sistematik olarak ölçme yöntemleri: [degerlendirme_metrikleri.md](degerlendirme_metrikleri.md).

## Yeni bulgu eklerken

- Her deneme kendi başlığını alır: tarih, ne denendiği, model, `runs/` altındaki kimlikler (konu `topic_…`, ders `lesson_…`). `runs/` git'e girmez; kimlikler yalnızca denemeyi yapan makinede açılır.
- Her bulgu bir satır: ne görüldü, hangi kurala dokunuyor (ör. P43), mümkünse sayı.
- Durum: **açık**, **çözüldü** (tarih ve PR ile) ya da **kabul** (bilinçli olarak bırakıldı, nedeniyle).
- Çözülen bulgu silinmez, durumu değiştirilir.

## Özet: açık bulgular

| Konu | Bulgu | İlgili kural | İlk görüldüğü |
| --- | --- | --- | --- |
| Testler | En uzun şık sık doğru cevap (21 sorunun 11'i) | P5 | 26 Kasım |
| Testler | Bazı ana kavramlar ön ya da son testte ölçülmüyor; soru haritada olmayan kavrama bağlanıyor | P2 | 26 Kasım |
| Kavram haritası | "Genel bakış / giriş" ana kavramı üretiliyor; yalnızca prompt'ta yasak | P43 | 25 Kasım |
| Kavram haritası | Ana kavram başına alt kavram sınırı (5) aşılıyor; dar konularda alt kavramlar bağımsız değil | P43 | 25 Kasım |
| Kavram haritası | Konu hazırlığı öğrenci seviyesini bilmiyor; web kaynakları kapsamı taşırabiliyor (Türev → Jacobi matrisi) | — | 26 Kasım |
| Ön test çıkarımı | Yanlış cevaplanan tek ileri soru birden fazla alt kavramı 0 yapıyor; ana kavram puanı kısmi kanıttan hesaplanıyor | P44 | 25 Kasım |
| Segment içeriği | Seslendirme hedef kelime sayısının altında kalıyor | P28 | 25 Kasım |
| Mod B | Uzun bir sayfa kaynak setinde baskın oluyor (sayfa başına parça sınırı yok) | — | 25 Kasım |
| Mod B | JavaScript ile yüklenen siteler (Khan Academy, Scribd) ve sertifika zinciri eksik siteler kullanılamıyor | — | 25–26 Kasım |
| Maliyet kaydı | Arama aracı ücreti `llm_calls.jsonl`'a girmiyor (düşünme token'ları 26 Kasım'da eklendi) | — | 25 Kasım |
| Arayüz | E2E ders ekranı görüntüsünde tahta boş (ilk ses geç yükleniyor olabilir) | — | 25 Kasım |
| Süre | Konu hazırlığı 56–134 sn; çoğu Agent 1'in cevap süresi | — | 26 Kasım |
| TTS | EVREN `voxcpm2` sesi sabitleyemiyor; adımlar farklı sesle okunabiliyor ([tts_arastirmasi.md](tts_arastirmasi.md)) | — | 26 Ekim |
| Değerlendirme üretimi | Kurum içi EVREN sunucusu yoğun: deepseek çağrıları medyan ~15 dk, aynı model Alibaba API'sinde ~53 sn; gemma ve glm'de 429 hataları | — | 27 Kasım |
| Değerlendirme üretimi | OpenAI Batch API işleri 10–24 saat sürdü; kayıttaki süre gerçek bekleme değil | — | 2 Aralık |
| Değerlendirme üretimi | Yerel Qwen modelleri Agent 1'de ön testi son teste kopyalıyor (42–44 soru) ve ana kavramların çoğunu ölçmüyor | P2 | 3 Aralık |
| Değerlendirme (kod metrikleri) | P28 (kelime sayısı) uyarısı bütün modellerde sık; 9 modelin 8'inde 60 çağrıda 17–54 uyarı | P28 | 3 Aralık |
| Değerlendirme (kod metrikleri) | Simüle öğrencide çıkarımla 0 verilen birimlerin gerçekte bilinen oranı ileri profilde ~%80 | P44 | 3 Aralık |
| Hakem | İkili karşılaştırmanın insanla α'sı eşiğin hemen altında (Sonnet 0,65; beraberliklerden); segment maddeleri K1, K3, K12, K13 hakemle ölçülemiyor | — | 4 Aralık |
| LLM sağlayıcı | `gemini-2.5-flash` isteğine `gemini-3.5-flash-lite` cevap veriyor (API'nin bildirdiği model sürümü); Google'ın kullanımdan kaldırma sayfası bunu doğruluyor: model kaldırıldı, 1 Aralık 2026'dan beri istekler otomatik olarak 3.5-flash-lite'a gidiyor. Uygulamanın varsayılan modeli de bu ad | — | 7 Aralık |
| Mod B | Konu hazırlığı kapsamı daraltıyor: alt kavram sayısı referansın ve Mod A'nın yaklaşık yarısı (Newton 3 ana / 5 alt) | P43, P2 | 7 Aralık |
| Segment içeriği | `detailed` segmentler hedef sürenin altında kalıyor (medyan oran 0,48–0,84; Gemini, gpt-6-luna ve gpt-6.1-terra ~1), `recap` ve `standard` segmentler üstüne çıkıyor | P28 | 7 Aralık |

---

## 25 Kasım — Kod incelemesi: hiyerarşik kavram haritası ve çıkarım (PR #2)

Küçük bir sahte haritayla `infer_scores` denendi.

- **Açık (P44):** Bir ileri soru iki alt kavramı birlikte ölçüyor ve yanlış cevaplanıyorsa ikisi de 0 oluyor. Oysa yanlış cevap yalnızca "en az biri bilinmiyor" demek. Bu 0'lar ön koşul üzerinden başka ana kavramlara yayılıyor; dersler gereğinden uzayabilir. Yayılma kısmı 4 Aralık'ta kapandı (çıkarımla 0 verilmiyor, P44 kuralı B); doğrudan ölçümde iki kavramın birden 0 olması açık (aday D, kullanıcı denemesinden sonra; [degerlendirme_plani.md](degerlendirme_plani.md) D4).
- **Açık (P44):** Ana kavram puanı yalnızca puanı olan alt kavramların ortalaması. Tek bir alt kavram çıkarımla 0 bulunduysa ana kavram 0 görünüyor. Bu puan `inferred` listesinden de çıkarılıyor; sonuç ekranı onu doğrudan ölçülmüş gibi gösteriyor.

## 25 Kasım — Uçtan uca akış, gerçek Gemini (Mod A)

Model `gemini-2.5-flash`, TTS EVREN. E2E betiğinin 3 cümlelik fotosentez kaynağı. Konu `topic_8a6fba1f47`, ders `lesson_3a458a3942`.

- **Çözüldü (26 Kasım, PR #4):** Doğru şık hiçbir soruda ilk sırada değildi (14/14). Kod şıkları karıştırmıyordu. E2E'nin "2. şık = yanlış cevap" varsayımı gerçek LLM'de geçersizdi. Artık şıklar kodla karıştırılıyor (P5).
- **Açık (P43):** Agent 1 "Fotosenteze Giriş" ana kavramı üretti. Kaynak çok kısaydı (3 cümle).
- **Açık (P28):** 3 segmentin 2'sinde seslendirme hedefin %23–25 altında kaldı.
- **Açık (P42):** Bir segmentte LaTeX `visual` bölgesine konmuş; kod `body`'ye taşıdı.
- **Açık:** E2E'nin `07_ders_oynuyor` ekran görüntüsünde tahta boş. Aynı ders `?lesson=` ile açılınca içerik 1,5. saniyede görünüyor; ilk ses dosyası geç yükleniyor olabilir.
- **Çözüldü (26 Kasım):** Gemini düşünme token'ları kayda girmiyordu (`gemini_client.py` yalnızca `candidates_token_count` alıyordu); maliyet olduğundan düşük görünüyordu. Artık `output_tokens` düşünmeyi de içeriyor, ayrıca `thinking_tokens` yazılıyor.
- Süreler: konu hazırlığı 58 sn; ders hazırlığı ~90 sn (senaryo 27 sn + 3 segment paralel ~61 sn).

## 25 Kasım — Mod B, gerçek Gemini, tek konu (API)

Konu `topic_5639d7ca60` ("Fotosentez"). Yalnızca araştırma ve konu hazırlığı.

- Arama 9 sn (9 sayfa bulundu, 5'i kullanıldı); Agent 1 68 sn. Kaynakların hepsi eğitim sitesi (TÜBİTAK, Vikipedi, Küre Ansiklopedi, biyoakademi, biyolojici.net PDF); dış bilgi işareti yok.
- **Açık:** Khan Academy sayfaları JavaScript ile yüklendiği için 288 karakter çıktı ve atlandı.
- **Açık (P43):** Yine "Fotosenteze Genel Bakış" ana kavramı; iki ana kavramda 6 alt kavram (sınır 5).
- **Açık:** Parçaların 19/43'ü Vikipedi'den; uzun bir sayfa kaynak setinde baskın.
- **Açık:** PDF kaynağında başlık çıkmıyor, alan adı kullanılıyor.
- **Açık:** Arama aracının istek başına ücreti bilinmiyor; maliyet kaydında yok.

## 26 Kasım — Mod B, gerçek Gemini, tarayıcıdan üç konu

Konu `topic_751d59e5bb` (Kurtuluş Savaşı'nın hazırlık dönemi), `topic_dbf7924e58` (Türev), `topic_60957c69a8` (Engelmann deneyi). Yalnızca konu hazırlığına kadar; ders üretilmedi.

| Konu | Ekranda bekleme | Arama | Agent 1 | Bulunan / kullanılan | Harita |
| --- | --- | --- | --- | --- | --- |
| Kurtuluş Savaşı'nın hazırlık dönemi | 134 sn | 14 sn | 118 sn | 13 / 5 | 5 ana, 18 alt |
| Türev | 95 sn | 13 sn | 81 sn | 9 / 5 | 6 ana, 27 alt |
| Engelmann deneyi | 56 sn | 12 sn | 42 sn | 7 / 5 | 3 ana, 10 alt |

- **Açık:** Scribd sayfaları da JavaScript yüzünden atlanıyor. İki sayfa SSL sertifika zinciri hatası verdi (`CERTIFICATE_VERIFY_FAILED`); yedek sayfalar yetti.
- **Çözüldü (26 Kasım, PR #4):** Doğru şık 21 ön test sorusunun yalnızca 1'inde ilk sıradaydı.
- **Açık (P5):** En uzun şık 21 sorunun 11'inde doğru cevap. Şık karıştırma bunu çözmüyor; prompt tarafında.
- **Açık:** Kapsam taşması: "Türev"de çok değişkenli türev ve Jacobi matrisi ana kavram oldu (Vikipedi). Konu hazırlığı öğrenciden bağımsız tasarlandığı için seviye bilgisi Agent 1'e gitmiyor.
- **Açık (P43):** Dar konuda alt kavramlar bir anlatımın bölümleri ("Deneyin Amacı / Kurulumu / Gözlemleri"); "bağımsız bilinebilir" tanımına uymuyor. Ön koşul döngüsü uyarısı çıktı.
- **Açık (P2):** Türev'de bir test sorusu haritada olmayan bir kavram anahtarına bağlandı (atıldı); ön ve son testte birer ana kavram ölçülmüyor.
- Hata yolu (mock): kaynak bulunamayınca ekranda "web'de bu konu için kullanılabilir kaynak bulunamadı" çıkıyor; `00_research.json` başarısız aramada da yazılıyor.

## 27 Kasım — Değerlendirme üretimi: EVREN yoğunluğu ve deepseek'in değiştirilmesi

Agent 1 üretimi, `eval/generation.json` eval-v1.5 → eval-v1.9. Kayıtlar `runs/eval_arsiv/` (EVREN deepseek) ve `runs/eval/` (Alibaba deepseek).

- **Açık (altyapı):** `evren:deepseek-v4.1-flash` ile Agent 1 çağrıları 17 başarılı çağrıda medyan 895 sn (en kısa 293, en uzun 2153 sn); hatalılarla birlikte (21 çağrı) 934 sn. Aynı model Alibaba API'sinde (`alibaba:deepseek-v4.1-flash`) 18 çağrıda medyan 53,1 sn, hata yok. Oturum notunda ~1113 sn yazıyordu; kayıtlardan bu sayı doğrulanamadı.
- 21 çağrının 4'ü 429 ile döndü ("hesabınız bu modelde en fazla 1 eşzamanlı istek açabilir"). EVREN'de ayrıca `glm-5.3` hiç çıktı vermedi (27 Kasım'da çıkarıldı) ve `gemma-4-31b` Agent 1'de medyan 256 sn sürdü (Gemini 88 sn).
- Etki: 6 konu × 3 tekrar deepseek üretimi EVREN'de saatler sürüyordu ve süre karşılaştırması anlamsız oluyordu; süre ölçümü sunucu yoğunluğunu ölçüyor, modeli değil.
- **Alınan önlem (3 Aralık, eval-v1.9, commit 130bd58):** EVREN deepseek üretimden çıkarıldı (yalnızca Agent 1 üretilebildi, 17/18; çıktıları `runs/eval_arsiv/` altında duruyor), yerine `alibaba:deepseek-v4.1-flash` eklendi. Agent 3 çıktıları tarihli sürümle (`alibaba:deepseek-v4.1-flash-1017`) üretildi; sistem metriklerinde ayrı model adı olarak görünür.
- Durum: **çözüldü** (3 Aralık). EVREN süreleri modeller arası süre karşılaştırmasına katılmamalı; rapora "kurum içi sunucu, yoğunluğa bağlı" notuyla girer.

## 1–2 Aralık — OpenAI Batch API süreleri ve bağlantı kopması

- **Kabul:** OpenAI Batch API işleri (gpt-6-luna, gpt-6.1-terra; Agent 1–3, `runs/eval/_batch/`) 10–24 saat sürdü; pencere 24 saat. Kaynak: oturum notu; kayıtlarda gönderim saati tutulmadığı için doğrulanamadı. Çağrı kayıtlarında `batch: true` ve `latency_ms` ~3 sn görünüyor: bu sonuç toplama süresi, gerçek bekleme değil. Bu yüzden Agent 1 özetindeki "medyan 3,0 sn" OpenAI için yanıltıcı. Sonuçlar 2 Aralık'ta (15:58 sonrası) toplandı. Alınan önlem: Batch işleri gönder-ve-çık (`--no-wait`) ile çalıştırılıyor. Süre karşılaştırmasında Batch modelleri ayrı etiketlenmeli (henüz yapılmadı).
- **Açık:** 1 Aralık'ta üretim sırasında bir bağlantı kopması yaşandı. Ayrıntısı bilinmiyor (kaynak: oturum notu). Kayıtlarda 1 Aralık tarihli hiçbir çağrı yok (son kayıt 30 Kasım, sonraki 2 Aralık). Hata mesajı ya da başarısız tekrar bulunamadı; Agent 1'deki 3 hatalı çalıştırma 26 Kasım'dan, hepsi yerel Qwen modelinden: Qwen2.5-14B zaman aşımı (newton, r2), Qwen2.5-7B yanıt `max_tokens`'ta kesildi (kurtulus_savasi, r3), Qwen2.5-14B "kavram id'leri benzersiz" şema hatası (turev, r1). Üretimde eksik tekrar kalıp kalmadığı bu kayıtlardan anlaşılamıyor.
- Başka hata kümeleri (`llm_calls.jsonl`): Qwen2.5-14B 21 zaman aşımı (26 Kasım 18, 30 Kasım 3), Qwen2.5-7B 7 zaman aşımı (26 Kasım); gemma-4-31b 29 Kasım ve 30 Kasım'da `max_tokens`'ta kesilen 6 segment çıktısı.

## 3 Aralık — Değerlendirme üretimi: kod metrikleri

Kaynak: `eval/agent1/scores.json`, `eval/inference/scores.json`, `eval/system/scores.json`. 9 model; Agent 1 için 6 konu × 3 tekrar (18 çalıştırma). Hakemsiz, yalnızca kodla ölçüldü.

- **Açık (P5):** Doğru şıkkın en uzun şık olma oranı (şans ~0,25): gpt-6.1-terra 0,23; gpt-6-luna 0,40; qwen4-max 0,51; gemini 0,53; qwen3.8-flash 0,55; deepseek 0,58. Önceki "21 sorunun 11'i" bulgusu bu ölçümle bütün büyük modellerde doğrulandı; yalnızca terra şans düzeyinde.
- **Açık (P43):** Ana kavram sayısı ve haritayla ilgili kural ihlalleri: Qwen2.5-7B 31, Qwen2.5-14B 11, Gemini 8, deepseek 6, gemma 5, gpt-6-luna 3, qwen4-max 1, qwen3.8-flash 0, gpt-6.1-terra 0. "Genel bakış / giriş" ana kavramı: Gemini 5, deepseek 3, qwen4-max 3, gemma 3 (18 haritada).
- **Açık (P2):** Ölçülmeyen ana kavram sayısı: Qwen2.5-7B 68, Qwen2.5-14B 24, gemma 13, qwen3.8-flash ve deepseek 10, Gemini 9; gpt-6.1-terra 2, gpt-6-luna 1. Yerel Qwen modellerinde son test sorusu ön testle aynı (`post_repeats_pre`: 14B 42, 7B 44; diğer modellerde 0).
- **Açık (P28):** Segment yazarında kelime sayısı uyarısı sık. Agent 3 kayıtlarında P28 uyarıları (60 çağrı başına; yerel Qwen'de 61): Qwen2.5-7B 54, deepseek 47, gemma 44 (66 çağrı), qwen3.8-flash 44, Qwen2.5-14B 41, gpt-6-luna 38, Gemini 28, qwen4-max 17, gpt-6.1-terra 8. Bütün kayıtlarda segment yazarının en sık uyarısı P28 (355), "diğer" (795, çoğu yinelenen id gibi kod düzeltmeleri) hariç.
- **Açık (P44):** Simüle öğrenci (200 öğrenci, hata payı 0,1) üzerinde, 9 modelin ortalaması (eski kural; 4 Aralık'tan beri `eval/inference/rules.json`, `old`): çıkarımla 0 verilen birimlerin gerçekte bilinen oranı hiç bilmeyen profilde 0,02, temel 0,32, kısmi 0,37, ileri 0,80. Yani ileri öğrencide çıkarımın "0" demesi çoğunlukla yanlış. "Gereksiz anlatım" (bilinen konunun yine anlatılması) 0,36–0,47; ölçülmeyen birim payı ~0,29–0,31. 25 Kasım'daki P44 bulgusunun ölçülmüş hâli. **Alınan önlem (4 Aralık):** P44 değişti, çıkarımla "bilinmiyor" 0 değil 0,5 (`standard`); dört aday kuralın karşılaştırması [degerlendirme_plani.md](degerlendirme_plani.md) D4'te. Durum: **çözüldü** (çok kavramlı soru kısmı açık).
- **Altyapı:** Süre (Agent 1 medyan): deepseek (Alibaba) 53 sn, qwen3.8-flash 72 sn, Gemini 90 sn, qwen4-max 93 sn, gemma (EVREN) 333 sn, Qwen2.5-7B 922 sn, Qwen2.5-14B 2519 sn (Kaggle'da yerel). Yerel modellerde hata oranı yüksek: Agent 1 `topic_package` çağrılarında Qwen2.5-14B %51, Qwen2.5-7B %30.
- Maliyet: Gemini çağrı başı `topic_package` 0,054 $ (ortalama 10 294 düşünme token'ı); Alibaba ve EVREN çağrıları için fiyat tablosu yok (`cost_per_call` boş).

## 3 Aralık — Hakem pilotu (Claude Haiku ve Sonnet)

Kaynak: oturum notu; ham cevaplar `runs/eval_judge/` altında (burada yeniden sayılmadı). Pilot: sadakat 10, segment kontrol listesi 10, ikili karşılaştırma 20 madde; her madde Haiku ve Sonnet ile. Bütün cevaplar şemaya uydu.

- İkili karşılaştırma: 17/20 maddede aynı kazanan. Haiku "A"yı 13/20, Sonnet 10/20 seçti; olası sıra yanlılığı, örnek küçük. **Açık:** A/B sırası yarı yarıya dengelenmiş mi ve yanlılık tam çalıştırmada büyüyor mu, bakılacak.
- Segment kontrol listesi: 140 kararın 129'unda aynı cevap (%92).
- Sadakat: hiçbir maddede "contradicted" etiketi yok; ikinci aşama (Sonnet ile yeniden kontrol) tam çalıştırmada neredeyse hiç devreye girmeyecek. Kanıt alıntılarının çoğu konu bilgisinde birebir geçiyor (Haiku 87/94, Sonnet 90/96); kalanlar özet ya da formül yazımı farkı. Alınan önlem: alıntı kodla denetleniyor (`judge/checks.py`, `evidence_in_source`); geçmeyen alıntı cevabı geçersiz kılmaz, puanlarda model başına `evidence_not_verbatim` olarak sayılır. "contradicted" yokluğu kalibrasyonda insan etiketiyle sınanacak: **açık**.
- Süreç: bir subagent dosyayı `Write` yerine `Bash` ile yazdı; bir başkası ilgisiz bir araç (Docs) çağırdı. Alınan önlem: subagent prompt'u yalnızca Read ve Write'a izin veriyor, kanıtın birebir kopyalanmasını istiyor; orkestratör başka araç çağrısını grup notuna yazıyor (`eval/judge/ORKESTRATOR.md`). Durum: **çözüldü** (3 Aralık).

## 4 Aralık — Hakem kalibrasyonu, hata ekleme ve orkestratörsüz çalıştırma

Kaynak: `python -m tutor_eval.judge aggregate` (`perturb`, `human`, `agreement`); oturum kayıtlarındaki token sayımları (Claude Code `~/.claude/projects/…`); `runs/eval_judge/*/cli_runs.jsonl`. Kararlar: [degerlendirme_plani.md](degerlendirme_plani.md), "Kalibrasyon sonucu".

- Kalibrasyon kümesi (iki hakem) ve 80 hata ekleme maddesi bitti; bütün cevaplar şemaya uydu, düzeltme ve kenara alma yok. Kalibrasyon sadakatinde yine hiç "contradicted" yok; hata eklemede iki hakem de 30 sayı değişikliğinin hepsini yakaladı (aşama 2 Sonnet 30/30 doğruladı). **Kabul:** sadakat hakemi bozuk sayıyı yakalıyor; gerçek çıktılarda çelişki azlığı hakemin körlüğü değil.
- Pilotta görülen olası sıra yanlılığı (Haiku "A" 13/20): hata eklemede asıl hâlin yeri dengeli; Haiku 18/20, Sonnet 20/20 doğru seçti. **Kabul.**
- K12 (önceki segmenti tekrar etmeme) iki hakemde de %60 yakalama (aynı 6/10). Kaçanların 2'sinde ödünç alınan sahne kısa bir hatırlatma ya da başlık sahnesiydi (`perturb.py` bozması zayıf). **Kabul:** K12 hakemle raporlanmaz.
- Haiku'nun segment kontrol listesindeki hatası tek yönlü değil: K1 ve K13'te insandan sert (K13'te 4'e karşı 13 "hayır"), K3, K4 ve K8'de yumuşak. **Çözüldü (4 Aralık):** segment kontrol listesi Sonnet'e geçti.
- İnsan etiketlemesinde 30 karşılaştırmanın 4'ü "berabere"; hakemler beraberliği nadiren veriyor (Sonnet 1, Haiku 1). İkili karşılaştırmanın insanla α'sı bu yüzden eşiğin altında (Sonnet 0,65). **Kabul:** raporda yazılır.
- Orkestratör maliyeti: pilot ve kalibrasyonun üç orkestratör oturumunda Opus 42 $, hakem subagent'ları 37 $ (API fiyatı karşılığı); orkestratör her adımda ~170 bin token bağlamı yeniden okuyor (oturum başına ~180 çağrı, ~30M önbellek okuması). **Çözüldü (4 Aralık):** tam çalıştırma `judge run` betiğiyle, orkestratörsüz.
- `claude -p --model haiku` kısaltması Haiku 4.5'e (`claude-haiku-4-5-20251001`) gitti; kalibrasyon `claude-haiku-5-5` ile yapılmıştı. İlk denemenin 20 ton cevabı `runs/eval_arsiv/judge_cli_deneme_haiku45/`'e taşındı. **Çözüldü:** betik tam model kimliğini veriyor ve cevabı veren modeli her grupta denetliyor (yanlışsa cevabı `.wrong_model.json` olarak kenara alır ve durur). Claude Code'un kendi yan işleri için Haiku 4.5 de kayıtta görünüyor; hakem cevabını 5.5 veriyor.
- `claude -p` grup başına sabit yükü subagent'ınkinden büyük değil: 10 ton maddesi için ~36–41 bin önbellek yazımı (subagent: 45–52 bin).
- İnsan etiket dosyası formdan `answers.json` adıyla geldi (form `etiket_<ad>.json` indiriyor; tarayıcı adı değiştirmiş olabilir); `etiket_yunus.json` olarak kopyalandı.
- İlk tam çalıştırmada (4 Aralık akşamı; ton ve ders kontrol listesi bitti, senaryo kontrol listesinin 8. grubunda kota doldu) betik kota mesajını ("You've hit your session limit · resets …") tanımadı: aradığı ifadeler arasında "session limit" yoktu. Art arda 3 hata kuralıyla yeni grup başlatmadı ama sürmekte olan gruplar limitte asılı kaldı ve kabuk döngüsü sonraki göreve geçti; elle durduruldu. Veri kaybı yok: 9 yeni senaryo cevabı geçerli, yarım dosya yok; cevapsız maddeler yeniden sırada. Çıktı tamponlandığı için log dosyası eksikti (`cli_runs.jsonl` tamdı). **Çözüldü (6 Aralık):** mesaj tanınıyor; kota, yanlış model ya da art arda 3 hatada sürmekte olan süreçler sonlandırılıyor; komut 3 koduyla çıkıyor (kabuk döngüsü `|| break` ile duruyor); çıktı anında yazılıyor. Aynı çalıştırmada bir Haiku ders cevabının sonunda `}` eksikti; `fixed/` altında düzeltildi (not yazıldı).

## 7 Aralık — Mod B, değerlendirme üretimi (D6)

`python -m tutor_eval.generate run --steps modb`: 6 konu, `gemini:gemini-2.5-flash` istendi, yalnızca araştırma ve konu hazırlığı. Çıktılar `runs/eval/modb/<konu>/gemini__gemini-2.5-flash/r1/`, metrikler `eval/modb/scores.json` (`python -m tutor_eval.metrics.modb`). 6/6 başarılı; konu başına ortalama ~20 sn; maliyet ~0,1 $.

- **Açık (sağlayıcı):** Bütün çağrılarda API'nin bildirdiği model sürümü `gemini-3.5-flash-lite` (`llm_calls.jsonl`, `usage.model_version`); düşünme token'ı 0. 26–27 Kasım'daki Agent 1–3 üretiminde aynı ada `gemini-2.5-flash` cevap vermişti. Ad artık başka (daha küçük) bir modele yönlendiriliyor görünüyor. Sonuç: Mod B ile Mod A'nın Gemini sonuçları aynı modelden değil; uygulamanın varsayılan modeli (`gemini-2.5-flash`) de büyük olasılıkla flash-lite ile çalışıyor (pilottan önce bakılmalı).
- Kullanılabilir kaynak: denenen 35 sayfanın 26'sı (%74). Atlananlar: 6 kısa metin (JavaScript ile yüklenen sayfalar), 2 çok büyük sayfa, 1 HTTP 403; 4 sayfa kaynak sınırı (5) dolduğu için denenmedi.
- Kaynak çeşitliliği: konu başına 3–5 alan adı; tek kaynağın parça payı ortalama %46 (fotosentez %65, türev %62). "Uzun sayfa baskın" bulgusu sürüyor.
- Dış bilgi işaretli kavram yok.
- **Açık (kapsam):** Haritalar dar: alt kavram sayısı referansın ve Mod A'nın yaklaşık yarısı (ör. ipek_yolu 5/13, referans 7/29, Mod A 6/25). Newton'da yalnızca üç yasa (3 ana / 5 alt; serbest cisim diyagramı, sürtünme, ivmeli ortamlar yok), bir ana kavram alt kavram sınırının altında (P43), ön testte 3 soru. Kurtuluş Savaşı'nda 2, Türev'de 1 ana kavram testte ölçülmüyor (P2). Daralmanın nedeni (daha az kaynak mı, daha küçük model mi) bu veriyle ayrılamaz.
- 26 Kasım'daki kapsam taşması (Türev → çok değişkenli türev, Jacobi matrisi) bu çalıştırmada görülmedi.

## 7 Aralık — Kod metrikleri ve karar matrisi (D3, D5, D7, D9)

LLM yok. `tutor_eval.metrics.content` (`eval/content/scores.json`), `tutor_eval.metrics.decision` (`eval/decision/`: `matrix.md`, `scores.json`, SVG grafikler), `system` yeniden (`eval/system/scores.json`).

- Segment kontrol listesi ortalaması artık K1, K3, K12, K13'ü içermiyor (hakem_rubrigi.md); bütün modellerin ortalaması yükseldi (ör. Qwen2.5-14B 0,60 → 0,68), sıralama değişmedi.
- Okunabilirlik (Ateşman, seslendirme): modeller 56–70 arası ("orta güçlükte"); en okunur qwen4-max (70), en zor Qwen2.5-14B (56). Ekran yazıları 55–78.
- Derinlik–süre (D5): `detailed` segmentlerin seslendirmesi hedef sürenin medyan 0,48–0,84'ü (Gemini, gpt-6-luna, gpt-6.1-terra ~1); `recap` ve `standard` hedefi aşıyor (1,0–2,2). Bütün derslerde `detailed` segmentler `standard`'dan uzun, yani sıra doğru ama fark planın istediğinden az. **Açık** (P28 bulgusuyla aynı kaynak).
- Agent 2 plan uyumu (ham çıktı): API modellerinde P15 %100, P16 %89–100, P17 %90–100; Qwen2.5-7B'de P16 %33, 14B'de P17 %72.
- Sistem: Mod B çağrıları (`runs/eval/modb`, yönlendirilmiş model) `eval_modb` olarak ayrıldı; önceki çalıştırmada Gemini Agent 1 süresine karışıyordu (medyan 87,5 → 67,3 sn görünmüştü).
- Karar matrisi, plandaki kurallarla (tek modelli yapılandırma; aday, karar değil, uygulamanın varsayılan modeli henüz seçilmedi): varsayılan qwen4-max (Agent 3 q 0,895; toplam bekleme 148 sn, 8 Aralık tanımıyla); hızlı: qwen4-max (kalite eşiği 0,805'i yalnızca qwen4-max ve gpt-6.1-terra geçiyor; terra'nın süresi yok); ucuz: eşiği geçen iki model içinde gpt-6.1-terra (0,15 $/ders; qwen4-max 0,21 $); yurt içi: gemma-4-31b; yerel: Qwen2.5-14B.
- Sınırlar: Batch API ile üretilen çağrıların süresi yok (gpt-6.1-terra; gpt-6-luna Agent 1/2'de tek çağrı; Gemini Agent 2/3 süresi 1 Aralık öncesi uygulama kayıtlarından). EVREN için fiyat yok (kurum içi kredi). Agent 1'de tek bir kalite sayısı yok: çözücü tavanda, kavram haritası F1'i bu modellerle ölçülmedi (eşleştirme gerekir).
- Fiyatlar (8 Aralık, sağlayıcı sayfalarından; 1M token, girdi/çıktı, liste): gpt-6-luna 0,10 / 0,50; gpt-6.1-terra 1,00 / 5,00; Alibaba International: qwen4-max 1,50 / 4,50, qwen3.8-flash 0,15 / 0,47, deepseek-v4.1-flash (ve -1017) gündüz 0,30 / 1,20, gece 0,15 / 0,60 (üretim çağrıları gece tarifesindeydi; matriste gündüz); gemini-2.5-flash fiyat sayfasından kalktı, yerine geçen 3.5-flash-lite 0,30 / 2,50 (eski tabloyla aynı). Ders başına (liste): luna 0,016 $, qwen3.8-flash 0,018 $, deepseek 0,057 $, terra 0,154 $, Gemini 0,188 $, qwen4-max 0,214 $.

## 8 Aralık — Uçtan uca model birleşimleri (D9)

`backend/scripts/e2e_combos.py --topic newton`: uygulamanın hattı (konu hazırlığı → planlayıcı → Agent 2 → Agent 3 → medya), değerlendirme profilleri a (7 segment) ve b (6 segment), Batch yok, sahte TTS. Çıktılar ve rapor `runs/eval_e2e/` (`rapor_newton.md`). B ve C aynı terra konu paketini kullanır. 50 çağrı, hata yok; toplam 0,58 $ (liste fiyatı; tahmin 0,44 $ idi, dersler 5 yerine 6–7 segment).

| Birleşim (Agent 1 / 2 / 3) | Konu hazırlığı | Ders başlayana kadar (a / b) | Dersin tamamı (a / b) | Maliyet (konu + 2 ders) |
| --- | --- | --- | --- | --- |
| B: gpt-6.1-terra / deepseek-v4.1-flash / gpt-6.1-terra | 109 sn | 72 / 48 sn | 139 / 70 sn | 0,30 $ |
| C: gpt-6.1-terra / gpt-6-luna / gpt-6.1-terra | 109 sn | 63 / 48 sn | 131 / 76 sn | 0,27 $ |
| D: gpt-6-luna / deepseek-v4.1-flash / gpt-6-luna | 66 sn | 70 / 27 sn | 117 / 49 sn | 0,06 $ |

- "Ders başlayana kadar" = senaryo + ilk segment: oynatıcı ilk segment hazır olunca başlar, kalanlar oynatılırken yazılır (segmentler en çok 3'er paralel). Karar matrisinin bekleme tanımı buna göre düzeltildi (önceden Agent 3'ün 90. yüzdeliği).
- gpt-6.1-terra'nın süresi ilk kez ölçüldü (değerlendirme üretimi Batch'teydi): konu paketi 109 sn, segment 14–66 sn (qwen4-max'ın değerlendirmedeki medyanı 21 sn, 90. yüzdeliği 38 sn).
- Senaryoda deepseek luna'dan hızlı değil (12–43 sn'ye karşı 34–39 sn); B ile C'nin farkı yalnızca senaryo kalitesi (deepseek q 0,92, luna 0,71).
- Ders başına maliyet (konu dahil, iki dersin ortalaması): B ~0,15 $, C ~0,13 $, D ~0,03 $; Gemini değerlendirmede 0,19 $.
- Birleşimlerin kalitesi hakemle ölçülmedi (karar); rol başına sonuçlardan alınır. Kabul edilen sınır: Agent 2 ve 3 değerlendirmede Gemini'nin konu paketi ve senaryosuyla çalıştı, rollerin birbirinden bağımsız olduğu varsayılır.
- Uygulamanın varsayılan modeli henüz seçilmedi.
