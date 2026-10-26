# Demo İncelemesi — "özel ders ai"dan Aktarılabilecekler

Tarih: 2026-10-09 · İncelenen: önceki demo projemiz (`özel ders ai`) · Durum: yalnızca inceleme, hiçbir şey kopyalanmadı

## Demo nedir

MEB ders kitabı PDF'inden çevrimdışı ders üreten bir sistem:

- Claude Code agent'ları iki fazda bir ders JSON'u üretir: `slayt-uretici` yapıyı, `ders-anlatici` anlatımı.
- Deterministik bir doğrulayıcı (`scripts/validate.py`) çıktıyı denetler.
- Ders, React + FastAPI platformunda TTS ile tahtaya yazılıyormuş gibi oynatılır.

Bizim sistemimize en yakın kısımları ders JSON formatı, motor ve TTS. İçerik üretimi ise temelden farklı (aşağıda "Aktarılmaması ya da uyarlanması gerekenler").

Demoda bakılacak ana dosyalar:

| Dosya | İçerik |
| --- | --- |
| `CONTRACT.md` | İki agent'ın paylaştığı mekanik sözleşme (tek doğruluk kaynağı) |
| `schema/lesson.schema.json`, `schema/lesson.skeleton.schema.json` | Tam ders ve iskelet şemaları (v0.7) |
| `.claude/agents/slayt-uretici.md`, `.claude/agents/ders-anlatici.md` | Faz 1 ve Faz 2 agent tanımları |
| `.claude/skills/ders-uret/SKILL.md` | İki fazı zincirleyen orkestratör |
| `scripts/validate.py` | Kategorili deterministik doğrulayıcı |
| `platform/frontend/src/lessonEngine.ts` | Framework'ten bağımsız ders motoru |
| `platform/backend/app/services/` | TTS istemcileri, ses cache'i, canlı soru-cevap (`scene_patch.py`, `prompt.py`) |
| `plan.md`, `docs/gelecek-implementasyonlar.md` | Ürün planı, ertelenen işler |
| `docs/design/design.md` | "Kağıt & Kalem" tasarım sistemi |

## Aktarılabilecek fikirler

### 1. Ders formatı ve motor (Öğrenci 2 tarafı)

En değerli kısım burası.

| Fikir | Demoda nasıl | Bizde karşılığı |
| --- | --- | --- |
| **LLM koordinat üretmez, `region` verir** | Her nesneye `title`, `body`, `work`, `aside` ya da `canvas` bölgesi veriliyor. Yerleşimi motor deterministik olarak hesaplıyor (aynı bölgedeki nesneler alt alta akıyor). Koordinat yalnızca geometri (`canvas`) için var. | Layout ve çakışma kontrolü gereksinimimizi büyük ölçüde baştan çözer. Avatar için sabit bir bölge eklemek yeterli. |
| **Sahne = `{kind, initial, steps}`** | `initial` açılışta hazır duran tahta. `steps` sırayla oynayan adımlar; mutlak zaman damgası yok, her adım bir öncekinin konuşması bitince başlıyor. `kind` (`title`, `concept`, `solving`, `question`, `summary`, `geometry`) layout'u seçiyor. | `Lesson` şemasındaki sahne yapısı için doğrudan model alınabilir. `kind` bizim layout şablonlarımız olur. |
| **Kapalı listeler** | Nesne tipleri (`text`, `latex`, `circle`, `rect`, `line`, `polygon`, `axes`, `image`) ve aksiyonlar (`create`, `fadeIn`, `fadeOut`, `move`, `transform`, `highlight`, `wait`) sabit listeler. Şemada `additionalProperties: false` var. | LLM çıktısının sınırını net çizer, motoru sade tutar. |
| **Gösterim ile seslendirmenin ayrılması** | Formül tahtaya `latex` olarak yazılıyor. `say.spoken` ise düz Türkçe: "x kare", "a bölü b". Validator, seslendirme metninde LaTeX veya sembol kalırsa hata veriyor. | TTS için zorunlu. Çok dillilik açısından da önemli: "LaTeX → konuşma" kuralları dil bazında tutulmalı. |
| **Kalıcılık semantiği** | `create` ile yazılan kalıcı, `highlight` geçici (konuşma bitince sönüyor). Vurgular anlam düzeyinde tanımlı (odak, doğru, hata), rengi renderer seçiyor. | Motor davranışı için hazır kurallar. |
| **Framework'ten bağımsız motor** | `LessonEngine` sınıfı React'ten ayrı. `speak()` fonksiyonu dışarıdan veriliyor. Gelecek işler listesinde, sahte `speak` ile dersi saniyeler içinde oynatan bir test kabuğu fikri var. | Motoru backend'e ve TTS'e ihtiyaç duymadan test etmeyi sağlar. Agent'larla geliştirirken çok işe yarar. |
| **Elle yazılıyor efekti** | Metin ve şekiller "tahtaya yazılıyor" gibi beliriyor. | Animasyon zenginliği için ucuz bir başlangıç. |

### 2. Üretim hattı (Öğrenci 1 tarafı)

| Fikir | Demoda nasıl | Bizde karşılığı |
| --- | --- | --- |
| **İki fazlı üretim, şemayla zorlanan sınır** | Faz 1 yapıyı ve açılış tahtasını üretiyor, anlatım üretmesi yasak. Faz 2 yalnızca `steps` ekliyor; yapıyı değiştirip değiştirmediği bir korunum (preservation) kontrolüyle denetleniyor. | Bizim `planner` / `writer` ayrımının aynısı. Korunum kontrolü de aktarılabilir: `writer`, `LessonPlan`'daki kavram sırasını ve kararları değiştiremez. |
| **Süre konuşmadan hesaplanıyor** | Adım süresi = kelime sayısı / 2,5 saniye. LLM süre uydurmuyor; validator beyan edilen süreyi ±%20 bandında kontrol ediyor. | Segment uzunluğunu ön teste göre belirleme kararımıza tam uyuyor. `planner` `target_duration_sec` verir, `writer` o kadar kelime yazar, validator kontrol eder. 2,5 değeri kendi TTS'imize göre yeniden ölçülmeli. |
| **Deterministik validator + düzeltme döngüsü** | Tek komut; hatalar kategorili (şema, graf, sahne, korunum, süre, seslendirme sızıntısı, değerlendirme) ve `--json` ile makine tarafından okunabiliyor. LLM'e yalnızca raporlanan hatalar geri veriliyor, en fazla 3 tur. | Her pipeline aşamasına konabilir. Agent ile geliştirmede de, çalışma anındaki LLM çağrılarında da aynı desen kullanılabilir. |
| **Grounding ile pedagojinin ayrılması** | Olgular kaynağa dayanmalı (`provenance` alanıyla). Anlatım dili ve örnekler serbest ama yanlış olamaz. Sayısal iddialar kod çalıştırılarak doğrulanıyor. | Kaynak izi ve halüsinasyon kontrolü fikrimizin somut bir kuralı. |
| **Yanılgıya bağlı şıklar** | Çoktan seçmeli sorularda tam bir şık `correct: true`, her yanlış şık bir kavram yanılgısıyla etiketleniyor (`misconception`). Soru bir alt konuya bağlanıyor (`topicId` + `topicLabel`). | Ön ve son test soruları için çok iyi: yanlış cevap yalnızca "bilmiyor" değil, "şunu karıştırıyor" bilgisi verir ve planlayıcı bunu kullanabilir. |
| **Üretim durumu takibi** | Her konunun bir `state.json` dosyası var: hangi aşamada, yarıda mı kaldı, aynı üretim iki kez başlatılmasın. | Bizim `runs/<lesson_id>/` yapısına eklenebilir. |
| **Hata notundan bir ders** | LLM'den `sceneId` ve `fromStepIndex` isteniyor ama model uydurduğu için backend bunları eziyor. | Genel kural: kod tarafından zaten bilinen alanları LLM'e ürettirme. Hem token tasarrufu, hem daha az hata. |

### 3. TTS ve altyapı

| Fikir | Demoda nasıl | Bizde karşılığı |
| --- | --- | --- |
| **Sağlayıcı soyutlaması** | `TTS_PROVIDER=gemini\|grok`; iki istemci aynı arayüze sahip. | `TTSClient` fikrimizin çalışan bir örneği. |
| **İçerik hash'iyle ses cache'i** | `sha1(model\|voice\|metin)` anahtarıyla diske yazılıyor. Yalnızca tamamlanan üretimler cache'leniyor (geçici dosyaya yazıp rename ederek). | `media` aşaması için doğrudan uygun. Aynı metin bir daha üretilmez, maliyet düşer. |
| **Mock modu ve fallback** | API anahtarı yoksa backend sabit cevap veriyor; TTS başarısız olursa tarayıcının kendi TTS'ine düşüyor. | Anahtar olmadan da uçtan uca geliştirme yapılabilir; agent'lar ve CI için önemli. |
| **Sağlayıcıya özel ton ayarı** | Gemini'ye "sıcak, öğretici bir tonla söyle" öneki ekleniyor. Grok düz metin okuyucu olduğu için ona aynı önek eklenirse öneki de seslendiriyor. | Ses tonunu avatara göre ayarlarken sağlayıcıya göre farklı davranmak gerekecek. |

### 4. Dokümantasyon ve agent'la çalışma düzeni

- **`CONTRACT.md` tek doğruluk kaynağı.** Agent tanımları ayrıntıyı tekrar etmiyor, sözleşmeye referans veriyor. Sözleşmede "bu değişirse şema dosyaları ve motor da birlikte güncellenir" kuralı yazılı.
- **"Çözülmüş kararlar" bölümü.** `plan.md` içinde "agent bunları veri kabul etsin, yeniden tartışmasın" diye bir liste var.
- **Gelecek işler dosyası.** Ertelenen işler gerekçesi ve "ne zaman dönülecek" tetikleyicisiyle birlikte not edilmiş.

Bu üç desen, `CLAUDE.md` ve modül spec'leri için doğrudan şablon olabilir.

### 5. 2. döneme saklanacaklar

- **Canlı soru-cevap (`scenePatch`):** Öğrenci soru sorunca sahnenin kalan adımları yeniden yazılıyor (`replaceFrom`) ve LLM çıktısı akış (streaming) halinde, kısmi JSON olarak işleniyor. Varyant üretmeme kararımız düşünüldüğünde, 2. dönemde "öğrenci zorlandı" anında segmenti yeniden yazmak için en uygun desen bu.
- **Olay logu ve konu ustalığı:** `comprehension_checked` olayları ve konu bazında üstel hareketli ortalamayla (EMA) tutulan bir ustalık tahmini (`topic_mastery`) var. Knowledge tracing için basit bir başlangıç noktası.

## Aktarılmaması ya da uyarlanması gerekenler

- **Üretim modeli temelden farklı.** Demo, konu başına bir kez, insan kontrolünde, Claude Code agent'larıyla (opus) çevrimdışı üretim yapıyor. Örnek bir ders yaklaşık 24 dakika ve 89 adım. Bizde ders her öğrenci için çalışma anında API ile üretilecek. Bu yüzden agent tanımları değil, içlerindeki kurallar aktarılmalı. Pipeline, maliyet ve gecikme sınırları olan normal bir kod olacak.
- **Kaynak.** Demo sabit MEB PDF'leri ve sayfa aralıklarıyla çalışıyor. Bizde Mod A/B ile rastgele kaynaklar ve web araştırması var.
- **Graf yapısı.** Demonun `decision`, `call` ve `return` düğümlü dallanan grafı var. Bizim kavram segmentlerinden oluşan doğrusal listemize göre 1. dönemde fazla karmaşık. Ancak 2. dönemde kullanılabilir.
- **Avatar ve zamanlamalar demoda yok.** TTS yalnızca ses (PCM) döndürüyor, kelime ya da viseme zamanlaması yok. Avatar senkronu bizim için tamamen yeni bir iş.
- **Alana özel kısımlar.** LaTeX, geometri ve LGS matematiğine özel kurallar genelleştirilmeli.
- **Ölü veri uyarısı.** Demonun kendi notlarına göre şemada olup motorun okumadığı alanlar zamanla "ölü veri"ye dönüşmüş: `kind` platformda kullanılmıyor, üretilen `recap.spoken` hiç oynatılmıyor. TS tiplerini şemadan otomatik üretme ve CI kontrolü kararımız bunu önlemek için. Ek olarak, motorun şemadaki her alanı kullandığını gösteren bir test de eklenebilir.

## Alınan kararlar

Aşağıdakilerin hepsi onaylandı ve [proje_a_sistem_tasarimi.md](proje_a_sistem_tasarimi.md) içindeki "Mimari kararlar" bölümüne işlendi:

- [x] Region tabanlı layout ve `{kind, initial, steps}` sahne yapısını `Lesson` şemasına almak
- [x] Süreyi kelime sayısından hesaplamak ve validator ile ±%20 bandında kontrol etmek
- [x] Her pipeline aşamasına kategorili validator ve en fazla 3 turlu düzeltme döngüsü koymak — 26 Ekim'de değişti: kural ihlalleri uyarıdır, yeniden deneme yalnızca API hatası ve bozuk şema içindir
- [x] Ön ve son test sorularında yanlış şıkları yanılgı etiketiyle üretmek — 26 Ekim'de kaldırıldı: şıklar etiketlenmiyor, yanlış cevaplanan sorular doğrudan derse veriliyor (P4, P13, P25)
- [x] Ses cache'ini, mock modunu ve tarayıcı TTS fallback'ini `media` ve motor için baştan kurmak
- [x] `CONTRACT.md` benzeri tek sözleşme dosyasını ve "çözülmüş kararlar" listesini `CLAUDE.md` düzenine almak
