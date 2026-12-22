# Proje A — Kişiselleştirilmiş Video Eğitmen: Sistem Tasarımı ve 1. Dönem Planı

Tarih: 2026-10-07 · Son güncelleme: 2026-11-26 · Berat & Yunus

Bu doküman projenin **tek doğruluk kaynağıdır**: kararlar, mimari ve plan buradadır. Güncel durum (biten ve sıradaki işler) [CLAUDE.md](../CLAUDE.md)'de, deneme bulguları [deneme_bulgulari.md](deneme_bulgulari.md)'de, diğer dokümanların listesi [README.md](README.md)'de.

## Genel bakış

Sistem, bir konu veya kaynak alıp öğrenciye özel bir ders üretir. Ders JSON olarak üretilir ve tarayıcıda canlı olarak oynatılır. Dersin öncesinde kısa bir ön test, sonrasında da kısa bir son test yapılır. Bu doküman Berat ve Yunus'un (Proje A) üzerinde anlaştığı tasarımı topluyor.

- **Amaç:** Aynı konudan her öğrenci için farklı bir ders üretmek. Farkı yaratan, öğrencinin ön bilgisi (ön test) ve ilgi alanlarıdır (genel profil).
- **Ali'den bağımsız çalışma:** Ali'nin modülüne (Content Understanding V2) benzer bir kavram çıkarma ve kavram haritası servisini kendimiz yazacağız. Bu servis ayrı ve kolayca değiştirilebilir olacak. Ali'nin modülü hazır olduğunda aynı arayüzle yerine takılabilmeli.
- **Mevcut demo engine:** Elimizdeki JSON'dan ders üreten demo engine'i kullanmayacağız. Sadece fikir almak için inceleyeceğiz. Ders motoru yeni ders şemasına göre sıfırdan yazılacak.
- **Tek sözleşme:** Planlayıcının ürettiği ders JSON'u, ders motorunun doğrudan girdisi olacak. İki taraf yalnızca bu şema üzerinden konuşacak.

## Alınan kararlar

Ürün kararları aşağıdaki tabloda. Teknik mimari kararlar ayrı bir bölümde: Mimari kararlar.

| Konu | Karar |
| --- | --- |
| Araştırma agent'ının yetkisi (Mod B) | Kaç kaynak aranacağına ve hangi kaynakların kullanılacağına LLM karar verir. Bulunan kaynaklar kayıt altına alınır. |
| Üç agent'lı yapı | Ders üretimi üç role ayrılır: **Agent 1 (konu hazırlığı)** kaynakları okur ya da araştırır, konu bilgisi dosyası, kavram haritası ve testleri üretir; **Agent 2 (ders mimarı)** dersin senaryosunu tasarlar, içerik yazmaz; **Agent 3 (slayt yazıcı)** senaryodaki her segmentin slaytlarını yazar. Ayrıntılar: Mimari kararlar 3–5. |
| Konu bilgisi dosyası | Agent 1, ders hazırlayan agent'ların ihtiyaç duyduğu bütün bilgiyi tek bir serbest konu anlatımı olarak yazar (`konu_bilgisi.md`). Kod için gereken yapı (kavramlar, tanımlar, kaynaklar, ön koşullar) ayrı olarak kavram haritasındadır. Agent 2 ve 3 ham kaynağı değil bu anlatımın tamamını okur; Mod A ve Mod B bu noktada birleşir. |
| Pedagojik kararlar | Hangi kavramların, hangi sırayla, hangi derinlikte ve ne kadar sürede anlatılacağı kodla hesaplanır (ön test sonucundan) ve Agent 2'ye kısıt olarak verilir. Agent 2 bu kısıtlar içinde nasıl anlatılacağını tasarlar. |
| Slayt yazıcı | Agent 3 segment (kavram) başına çağrılır ve bir kavramın bütün slaytlarını birlikte yazar; segmentler paralel üretilir. |
| Mod B web araması | LLM sağlayıcısının yerleşik arama aracı kullanılır (OpenAI web search ya da Gemini Google Search grounding). Arayüz sağlayıcıdan bağımsız yazılır; yetersiz kalırsa ayrı bir arama API'sine geçilebilir. **Kaynaklar sağlayıcının kendi kaynak listesinden (grounding metadata, citation) alınır;** modelin yazdığı URL'lere güvenilmez (karar, 25 Kasım). Arama aracı ile JSON şeması birlikte kullanılamayan sağlayıcıda (Gemini 2.5 Flash, 25 Kasım denemesi) arama çağrısının metin cevabı kullanılmaz. Birlikte kullanılabilen sağlayıcıda JSON yalnızca ek bilgi (seçim nedeni) için kullanılır; listede olmayan URL atılır. Bulunan sayfalar indirilir ve Mod A ile aynı kaynak alma hattından geçer. Araştırma modeli ayrı ayarlanır (`LLM_RESEARCH`). |
| Mod A'da dış bilgi | Aksi belirtilmedikçe agent verilen kaynakların dışından da bilgi kullanabilir. Kullanıcı isterse "sadece verilen kaynaklar" seçeneğiyle bu kapatılır. |
| Ön test formatı | Sabit bir soru sayısı yok. LLM'den yalnızca 5 dakikada çözülebilecek çoktan seçmeli sorular hazırlaması istenir. |
| Kavram haritası | Hiyerarşiktir (karar, 12 Kasım): konu kök; altında 3–8 **ana kavram**, her ana kavramın altında 2–5 **alt kavram**. Kavramlar arasında iki tür bağ vardır: sırayı belirleyen **ön koşullar** (ana ve alt kavramlar arasında; döngü kursa da atılmaz, 12 Kasım) ve sırayı belirlemeyen, etiketli **yan bağlantılar** (ör. "özel hâli", "karıştırılır"). Konunun kendisi kök olduğu için ayrıca bir "genel bakış" kavramı yazılmaz. |
| Ön test yöntemi | Sabit test + çıkarım (karar, 12 Kasım). Kavram başına bir soru sorulmaz; sabit bir test (yaklaşık 5 dk) alt kavramları ölçer, bir soru birden fazla alt kavramı ölçebilir. Ölçülmeyen kavramların durumu kodla, harita üzerinde çıkarılır: ileri bir kavram doğru cevaplandıysa onun gerektirdiği kavramlar biliniyor, temel bir kavram yanlış cevaplandıysa ona dayanan kavramlar zayıf olabilir sayılır (P44; 4 Aralık'tan beri çıkarımla 0 değil 0,5: `standard` anlatılır). |
| Tanıma testinin kapsamı | İlk taslak bu dokümanda (Modül 3). Üzerinde birlikte değişiklik yapılacak. |
| Dil | İlk sürüm Türkçe. Başka dillerin kolayca eklenebileceği şekilde tasarlanacak. |
| Araçlar | API'ler kullanılacak. Açık kaynak modeller de değerlendirilecek. |
| LLM sağlayıcısı | Gemini (`gemini-2.5-flash`) kullanılır (karar, 26 Ekim). OpenAI ve EVREN istemcileri de model katmanının (`LLMClient`) arkasındadır, yapılandırmayla seçilebilir; EVREN LLM için kullanılmaz (denemede yavaş ve kurallara uyumu zayıf), yalnızca TTS için kullanılır. |
| İş bölümü | Öğrenci 1 / Öğrenci 2 ayrımı yok; bütün modüller üzerinde birlikte çalışılacak. Roadmap'teki "Üretim hattı" ve "Sunum" sütunları kişileri değil, paralel yürüyen iş akışlarını gösterir. |
| Deneme konusu | Sistem bitince seçilecek. Geliştirme sırasında geçici örnek konular ve kaynaklar kullanılır. |
| Ders biçimi | Dersler JSON olarak üretilir. Motor bu JSON'u tarayıcıda canlı olarak render eder; video dosyası üretilmez. |
| Repo | Tek repo (monorepo), içinde `backend/` ve `frontend/` klasörleri. Ayrıntılar Mimari ve repo yapısı bölümünde. |
| Avatar | İki avatar var: kadın ve erkek öğretmen (karar, 9 Aralık). Öğrenci tanıma testinin ilk sorusunda seçer; seçim profile (`avatar`) kaydedilir, bütün akışta ve derste (`avatar_id`) o avatar görünür. Ses avatara göre seçilir (karar, 18 Aralık): eşleme `providers/tts/voices.json` dosyasındadır (sağlayıcı → avatar → ses; `TTS_VOICE` verilirse hepsini ezer). OpenAI'de kadın avatar `marin`, erkek avatar `cedar` sesiyle konuşur. EVREN `voxcpm2` sesi sabitleyemediği için orada eşleme yoktur; aynı derste kadın ve erkek sesi karışabilir (bkz. [tts_arastirmasi.md](tts_arastirmasi.md)). |
| Segment yapısı | Ders tek parça değil, **ana kavram** başına segmentlerden oluşur (12 Kasım: hiyerarşik haritayla segment birimi ana kavram oldu; segmentin hangi alt kavramları hangi derinlikte anlatacağını planlayıcı belirler). Ders zaten öğrenciye özel üretildiği için varyant üretilmez: her segmentin uzunluğu ve derinliği ön teste göre belirlenir ve segment yalnızca bu uzunlukta, tek sürüm olarak üretilir. Bu karar kesindir (karar yetkisi bizde). |
| Konuyu kim veriyor | Kullanıcı kendi dersini kendisi hazırlatır: konuyu (Mod B) ya da kaynakları (Mod A) kendisi verir. |
| Ön test sonucu | Öğrenciye gösterilmez. Ön testten sonra doğrudan ders hazırlığına geçilir. Ana kavram bazında karşılaştırma ders sonundaki sonuç ekranında gösterilir. |
| Ders kontrolleri | Sadece durdurma ve devam ettirme var. Geri sarma ve hız ayarı yok. |
| Arayüz tasarımı | [arayuz_tasarimi.md](arayuz_tasarimi.md)'deki "Sıcak çalışma masası" önerisi uygulanır (27 Ekim): ders dışındaki ekranlar sıcak ve kişisel (kırık beyaz zemin, kiremit vurgu rengi, avatar rehber), ders sahnesi nötr. Açık tema varsayılan, koyu tema seçenek. Yazı tipi Atkinson Hyperlegible Next. Altyazı varsayılan kapalı, açılabilir. Testlerde geri sayım yok; "Bilmiyorum" seçeneği var (boş cevap). Sonuç ekranında yalnızca kişinin kendi önceki haliyle kıyas; puan tablosu, rozet yok. |
| Ders sırasında soru sorma | 1. dönemde yok. Etkileşim (interaktivite) kapsamında 2. dönemde eklenecek; gerçek zamanlı adaptasyondaki canlı segment yeniden yazma ile aynı mekanizmayı kullanacak. |
| TTS | Sağlayıcıdan bağımsız bir TTS katmanı kurulur. Sağlayıcı zamanlama vermiyorsa kelime zamanlamaları forced alignment ile hesaplanır, viseme'ler Türkçe harf → viseme kuralıyla türetilir. Varsayılan sağlayıcı EVREN `voxcpm2` (26 Ekim denemesi); zamanlama vermediği için forced alignment eklenene kadar kelime zamanlamaları ses süresinden tahmin edilir. OpenAI (`gpt-4o-mini-tts`, sabit sesler) de seçilebilir: `TTS_PROVIDER=openai` (eklendi, 18 Aralık; varsayılan değişmedi). Ayrıntılar: [tts_arastirmasi.md](tts_arastirmasi.md). |
| Kişisel veri | Tanıma testi, test sonuçları ve oturum kayıtları normal şekilde veritabanında saklanır. |

## Sistem akışı

Ders üretimi üç role ayrılır. Agent 1 konu başına bir kez çalışır; Agent 2 ve Agent 3 her öğrencinin dersi için çalışır. Pedagojik kararları (neyin, hangi derinlikte, ne kadar sürede anlatılacağı) kod verir.

```mermaid
flowchart LR
    A["Mod A<br/>kullanıcının kaynakları"] --> A1
    B["Mod B<br/>konu + web araştırması"] --> A1
    A1["Agent 1 — Konu hazırlığı"] --> MD["konu_bilgisi.md<br/>serbest konu anlatımı"]
    A1 --> CM["Kavram haritası"]
    A1 --> TG["Ön test + son test"]
    TG --> PRE["Ön test<br/>5 dk, çoktan seçmeli"]
    PROF["Tanıma testi<br/>bir kez"] --> PL
    PRE --> PL["Planlayıcı (kod)<br/>kavramlar, sıra, derinlik, süre"]
    CM --> PL
    PL -- "kısıtlar" --> A2["Agent 2 — Ders mimarı<br/>senaryo: slaytlar, akış, örnekler"]
    MD --> A2
    A2 --> A3["Agent 3 — Slayt yazıcı<br/>segment başına, paralel"]
    MD --> A3
    A3 --> MED["Medya<br/>TTS + görsel"]
    MED --> ENG["Ders motoru<br/>tarayıcıda canlı render + avatar"]
    ENG --> POST["Son test"]
    TG -. "ders öncesinde üretilir" .-> POST
```

1. **Kaynak girişi:** Mod A'da kaynaklar kullanıcıdan alınır. Mod B'de yalnızca konu alınır ve Agent 1 web'de araştırma yapar.
2. **Agent 1 — Konu hazırlığı:** Kaynaklardan tek bir LLM çağrısıyla `konu_bilgisi.md` dosyasını, kavram haritasını, ön testi ve son testi birlikte üretir. İşi burada biter.
3. **Tanıma testi:** Öğrenci sisteme ilk girişinde bir kez yapar.
4. **Ön test:** Öğrenci 5 dakikada çözülebilecek çoktan seçmeli testi çözer. Sonuç öğrenciye gösterilmez.
5. **Planlayıcı (kod):** Ön test sonucu, kavram haritası ve profilden hangi kavramların, hangi sırayla, hangi derinlikte ve ne kadar sürede anlatılacağını hesaplar.
6. **Agent 2 — Ders mimarı:** Bu kısıtlar içinde dersin senaryosunu tasarlar: her segmentte kaç slayt olacağı, slaytların türü, neyi gösterecekleri, ana noktaları, örnek fikirleri, ilgi alanı temaları ve segmentler arası geçişler. İçerik yazmaz.
7. **Agent 3 — Slayt yazıcı:** Her segmentin slaytlarını senaryoya uyarak yazar: seslendirme, ekran yazıları, görsel prompt'ları. Segmentler paralel üretilir.
8. **Medya:** Seslendirme (TTS) ve görseller üretilir. 1. segment hazır olunca ders başlar.
9. **Ders motoru:** JSON tarayıcıda canlı olarak render edilir. Avatar TTS ile senkron konuşur.
10. **Son test:** Ders bitince kısa son test uygulanır ve ön testle ana kavram bazında karşılaştırılır.

## Modüller

### 1. Kaynak alma (iki mod)

- **Mod A, kaynak verilir:** Kullanıcı kaynakları kendisi verir (PDF, slayt, ders videosu transkripti, metin). Ders bu kaynaklara dayanır. Aksi belirtilmedikçe agent eksikleri tamamlamak için dış bilgi de kullanabilir.
    - "Sadece verilen kaynaklar" seçeneği (`strict_sources: true`) işaretlenirse agent dış bilgi kullanmaz.
    - Dış bilgiden gelen içerik kaynak izinde "dış bilgi" olarak işaretlenir.
- **Mod B, sadece konu verilir:** Kullanıcı yalnızca konuyu verir. Agent web'de araştırma yapıp kaynak bulur ve üretimi bulduklarına dayandırır.
    - Kaç kaynak aranacağına, hangi sitelerin kullanılacağına ve araştırmanın ne zaman yeterli olduğuna LLM karar verir.
    - Bulunan kaynaklar (URL, başlık, erişim tarihi) kaydedilir. Böylece sonradan neye dayanıldığı görülebilir.
- Her iki modda da kaynaklar parçalanıp indekslenir (RAG). Sonraki bütün adımlar bu indeksten beslenir.
- Üretilen her içerik parçası hangi kaynaktan geldiğini tutmalı (kaynak izi). Bu, halüsinasyonu kontrol etmeyi ve sonradan değerlendirme yapmayı kolaylaştırır.

### 2. Konu hazırlığı — Agent 1 (Ali'nin modülünün bizdeki karşılığı)

Agent 1 konu başına bir kez çalışır ve üç çıktı üretir. İşi bitince ders hazırlayan agent'lar yalnızca bu çıktıları kullanır.

**1. `konu_bilgisi.md` — konu anlatımı.** Ders hazırlayan agent'ların okuyacağı, konuya dair bütün bilgi; Agent 1'in yazdığı tek bir serbest metin (karar, 26 Ekim). Her kavramı adıyla anlatır; tanımlar, kurallar, formüller, sayısal bilgiler, kaynaktaki örnekler ve kavramlar arasındaki ilişkiler buradadır (P8, P9). Kod başına konu başlığını, sonuna kaynak listesini ekler:

```markdown
# Fotosentez

## Fotosentez

### Girdiler
Fotosentez, bitkilerin ışık enerjisiyle ...

## Klorofil

### Işığın soğurulması
Işığı yakalayan klorofildir ...

## Kaynak listesi
```

- Metin Markdown'dır: her ana kavram `##`, her alt kavram `###` başlığı altında anlatılır (P8). Agent'lara bölünmüş verilmez; Agent 2 ve Agent 3 metnin tamamını okur. Agent 3'e hangi kavramı yazacağı ayrıca söylenir; ilgili kısmı metinden kendisi bulur. Böylece kavramlar arasındaki bağlar da görülür.
- Kodun kavram bazında ihtiyaç duyduğu bilgi (ad, kısa tanım, kaynak etiketleri, dış bilgi işareti, ön koşullar) kavram haritasındadır (P30, P31).
- Bir kavramın metinde yeterince anlatılıp anlatılmadığı kodla denetlenmez; değerlendirme setinde ölçülür.
- Dosya insan tarafından okunabilir; neyin anlatılacağı ders üretilmeden kontrol edilebilir.

**2. Kavram haritası.** Hiyerarşik bir haritadır (karar, 12 Kasım). Ayrı bir servis gibi tasarlanır: Ali'nin modülü aynı `ConceptMap` çıktısını verirse yerine geçebilir.

```
Konu (kök, haritada düğüm değil)
├── Ana kavram  ── ders segmenti (3–8 tane)
│     ├── alt kavram   (her ana kavramda 2–5)
│     └── alt kavram
└── Ana kavram
      └── …
```

- **Kavramlar:** kimlik, ad, tanım, kaynak referansları; alt kavramlarda ana kavramın kimliği (`parent_id`). İki düzey vardır; alt kavramın alt kavramı olmaz.
- **Ön koşullar:** "A bilinmeden B anlaşılamaz". Ana ya da alt kavramlar arasında olabilir. Ana kavramların ders sırası, alt kavramlar arasındaki ön koşulların ana kavramlara taşınmasıyla da belirlenir.
    - **Döngüler atılmaz (karar, 12 Kasım):** Döngü çoğu zaman ilişkilerin yanlışlığından değil, alt kavramların ana kavramlara gruplanmasından doğar (A'nın bir alt kavramı B'ye, B'nin bir alt kavramı A'ya dayanır). İlişkiler haritada kalır ve çıkarımda (P44) kullanılır; döngü yalnızca sıra hesaplanırken kırılır: döngüdeki kavramlardan listede önce gelen önce anlatılır. Döngü uyarı olarak kaydedilir.
- **Yan bağlantılar:** Sırayı belirlemeyen, etiketli ilişkiler: `special_case_of` (özel hâli), `uses` (kullanır), `confused_with` (karıştırılır), `contrasts_with` (zıttı/karşıtı), `example_of` (örneği), `related` (ilişkili). Her bağlantının bir cümlelik açıklaması vardır. Ders mimarı (Agent 2) geçişlerde ve sık yapılan hataları ele alırken kullanır.
- Konunun kendisi kök olduğu için ayrıca bir "genel bakış" kavramı yazılmaz.

**3. Ön test ve son test.** Bkz. Modül 4.

Üç çıktı **tek bir LLM çağrısında** birlikte üretilir (karar). Kaynaklar bir kez okunur; testler, aynı çağrıda kurulan kavram haritasına dayanır.

Tek çağrının çıktısı uzun olduğu için iki önlem alınır:
- md kısa ve öz tutulur: alt kavram başına birkaç cümle ya da madde; uzun paragraflar değil.
- Kural ihlalleri yeniden denemeye yol açmaz, uyarı olarak kaydedilir (bkz. Mimari kararlar 10).

Kaynak, tek çağrıya sığmayacak kadar büyükse önce parça parça özetlenir (map-reduce), md bu özetlerden yazılır.

### 3. Genel öğrenci tanıma testi (bir kez)

- Sisteme ilk girişte bir kez yapılır ve konudan bağımsızdır. Öğrenci istediği zaman güncelleyebilir.
- Hedef süre 2–3 dakikadır. Kişisel veri en az düzeyde tutulur: ad yerine rumuz, tam yaş yerine yaş aralığı istenir.
- Çıktısı `LearnerProfile` olur. Derste ilgiyi artıracak örnekleri seçmek ve anlatım tarzını ayarlamak için kullanılır (örneğin futbolla ilgilenen birine futboldan örnek).

**İlk taslak sorular** (üzerinde birlikte oynanacak):

| # | Soru | Tip | Seçenekler | Derste kullanımı |
| --- | --- | --- | --- | --- |
| 1 | Sana nasıl hitap edelim? | Kısa metin | Rumuz | Avatarın öğrenciye hitabı |
| 2 | Yaş aralığın nedir? | Tek seçim | 13–17, 18–22, 23–30, 31 ve üzeri | Dil düzeyi ve örneklerin seçimi |
| 3 | Eğitim durumun nedir? | Tek seçim | Lise, ön lisans, lisans, yüksek lisans ve üzeri, çalışıyorum | Anlatım derinliği |
| 4 | Hangi alanda okuyorsun ya da çalışıyorsun? | Kısa metin | Örn. bilgisayar mühendisliği | Alanına yakın örnekler |
| 5 | Boş zamanlarında neler yaparsın? | Çoklu seçim + diğer | Spor, video oyunları, müzik, film ve dizi, kitap, sanat ve çizim, yemek, seyahat, teknoloji, doğa | Örneklerin teması |
| 6 | Bunlardan en çok sevdiğin 1–2 şeyi biraz açar mısın? | Kısa metin | Örn. "Galatasaray'ı takip ediyorum", "Minecraft oynuyorum" | Somut, kişisel örnekler |
| 7 | Bir konuyu en iyi nasıl öğrenirsin? | Tek seçim | Örneklerle, görsellerle, adım adım anlatımla, önce büyük resmi görerek | Sahnelerin yapısı |
| 8 | Nasıl bir anlatım tonu istersin? | Tek seçim | Samimi ve esprili, samimi ama ciddi, resmi | Seslendirme metninin tonu |
| 9 | Anlatım hızı nasıl olsun? | Tek seçim | Yavaş ve detaylı, orta, hızlı ve özet | Derinlik ve TTS hızı |
| 10 | Yeni bir konu öğrenirken kendini nasıl tanımlarsın? | Tek seçim | Temelden başlamayı severim, temel bilgim varsa hızlı geçerim, sadece önemli noktaları isterim | Planlayıcının varsayılan derinliği |
| 11 | Rehberin kim olsun? (ilk ekranda sorulur, 9 Aralık) | Tek seçim, resimli | Kadın öğretmen, erkek öğretmen | Bütün akışta ve derste görünen avatar |

### 4. Ön test ve son test (ders öncesinde birlikte üretilir)

- İkisi de **ders başlamadan, aynı anda** üretilir; Agent 1'in tek çağrısında, `konu_bilgisi.md` ve kavram haritasıyla birlikte.
- Her soru bir ya da birkaç kavrama bağlıdır (`concept_ids`); genellikle alt kavramlara. Kavram başına bir soru sorulmaz (karar, 12 Kasım).
- **Ön test — sabit test + çıkarım:** Sabit bir soru sayısı yoktur. LLM'den yaklaşık 5 dakikada çözülebilecek kısa çoktan seçmeli sorular hazırlaması istenir (P1). Süre hesaplanmaz ve denetlenmez (karar, 26 Ekim). Sorular haritanın çıkarım yapılabilecek noktalarını ölçer: birkaç alt kavramı birlikte gerektiren ileri sorular ve ön koşul durumundaki temel alt kavramları ölçen sorular. Her ana kavram en az bir soruyla (doğrudan ya da alt kavramları üzerinden) ölçülür (P2). Sonuç öğrenciye gösterilmez; doğrudan ders hazırlığına geçilir.
- **Puanlama ve çıkarım (kod, P44):** Önce soruların doğrudan ölçtüğü kavramların doğru oranı hesaplanır. Doğrudan ölçülmeyen kavram için: onu gerektiren (ön koşulu olduğu ya da alt kavramı olduğu) bir kavram tamamen doğru cevaplandıysa biliniyor (1); gerektirdiği bir kavram tamamen yanlış cevaplandıysa zayıf olabilir (0,5; `standard` anlatılır) sayılır. Çıkarımla 0 verilmez; 0, dolayısıyla `detailed`, yalnızca doğrudan yanlış cevaplanan kavrama düşer (karar, 4 Aralık; eski kuralda 0 idi, simülasyonda çoğu yanlış çıktı, [degerlendirme_plani.md](degerlendirme_plani.md) D4). İkisi çakışırsa "biliniyor" kazanır. Hiçbir kanıt yoksa kavram ölçülmemiş kalır. Ana kavramın puanı alt kavramlarının (ve varsa kendi doğrudan ölçümünün) ortalamasıdır. Hangi puanların çıkarımla bulunduğu sonuçta ayrıca tutulur (`inferred`).
- **Son test:** Aynı yaklaşımla kısa, çoktan seçmeli bir test olarak hazırlanır. Dersin sonunda öğrenmenin gerçekleşip gerçekleşmediğini ölçer.
- Ön ve son test aynı ana kavramları ölçmeli ama aynı soruları içermemeli (paralel formlar). Son test de aynı yöntemle puanlanır; böylece öğrenme kazanımı ana kavram bazında karşılaştırılabilir.
- Her sorunun tam bir doğru şıkkı olur. Şıkların sırasını kod, soru kimliğinden türeyen sabit bir tohumla karıştırır; doğru şıkkın yeri tahmin edilemez (P5, 26 Kasım). Yanlış şıklar gerçekçidir: o kavramda yapılan yaygın hatalara dayanır. Şıklar ayrıca etiketlenmez (karar, 26 Ekim: yanılgı etiketleri kaldırıldı; bkz. P13).
- Yapısal kontroller kodla yapılır. Soruların kaynakla tutarlılığı ayrıca bir modelle denetlenmez (karar, 26 Ekim: eski P7 kaldırıldı).

### 5. Ders hazırlığı (kişiye özel): planlayıcı (kod) + Agent 2 + Agent 3

**Planlayıcı (kod) — kısıtlar.** LLM kullanmaz; aynı girdi her zaman aynı kısıtları verir ve testlerle doğrulanır.
- Girdiler: kavram haritası, ön test sonucu, profil.
- **Segmentler:** Her ana kavram bir segmenttir; segment, ana kavramın anlatılacak alt kavramlarını sırasıyla ve her birinin derinliğiyle listeler.
- **Sıra (P10):** Ana kavramlar ve her segmentin içindeki alt kavramlar ön koşul sırasına dizilir.
- **Derinlik (P11):** Derinlik alt kavram düzeyinde, puanlama ve çıkarımın sonucundan seçilir. Bilinen alt kavram anlatılmaz; anlatılacak bir kavramın ön koşuluysa ya da öğrenci temelden başlamak istiyorsa kısa hatırlatma (`recap`) olur. Kısmen bilinen ya da ölçülmemiş alt kavram `standard`, bilinmeyen alt kavram `detailed` anlatılır (öğrenci yalnızca önemli noktaları istiyorsa `standard`). Segmentin derinliği alt kavramlarının en derinidir. Bütün alt kavramları bilinen ana kavram plana girmez (ön koşul ya da temelden başlama durumunda hatırlatma olarak girer).
- **Süre:** Segmentin süresi, anlatılacak alt kavramların derinliğe göre taban sürelerinin toplamı × profildeki hız çarpanıdır.
- **Yan bağlantılar:** Plandaki kavramlar arasındaki yan bağlantılar (ad, tür, açıklama) Agent 2'ye verilir.
- **Yanlış cevaplanan sorular (P13):** Öğrencinin ön testte yanlış cevapladığı ya da boş bıraktığı sorular (soru, seçtiği şık, doğru şık), sorunun ölçtüğü kavramların ana kavramının segmentine yazılır. Hatanın nedenini ve nasıl ele alınacağını Agent 2 ve Agent 3 kendisi belirler.
- Çıktısı `LessonPlan`'dır (kısıtlar). Varyant üretilmez; her segment yalnızca uygun uzunlukta üretilir.

**Agent 2 — Ders mimarı (LLM, ders başına tek çağrı).** İçerik yazmaz; dersin senaryosunu tasarlar.
- Girdiler: kısıtlar (`LessonPlan`: segmentler, alt kavramları ve derinlikleri, yan bağlantılar), `konu_bilgisi.md`, profil (ton, hız, öğrenme tercihi, ilgi alanları).
- Her segment için: kaç slayt olacağı; her slaytın türü (`kind`), amacı, ana noktaları, varsa örnek fikri ve görsel fikri, tahmini süresi; segmentin girişi ve bir sonrakine geçişi.
- **İlgi alanı temaları (P12):** Hangi örneğin hangi kavrama daha iyi oturduğunu bütün dersi görerek seçer. Aynı tema art arda gelmez (kodla kontrol edilir). Tema kavrama uymuyorsa kullanılmaz.
- Profildeki öğrenme tercihi slayt türü seçimini etkiler (ör. görsel tercih eden öğrenciye daha fazla görsel).
- Çıktısı `LessonStoryboard`'dur (senaryo). Validator senaryonun kısıtlara uyduğunu kodla denetler: aynı kavramlar ve sıra, segment süreleri, detaylı segmentte çözümlü örnek slaytı. Uymazsa ihlal uyarı olarak kaydedilir; senaryo kabul edilir.

**Agent 3 — Slayt yazıcı (LLM, segment başına, paralel).**
- Girdiler: senaryodaki kendi segmenti, yazacağı ana kavramın adı ve anlatacağı alt kavramlar (derinlikleriyle), `konu_bilgisi.md`'nin tamamı, terim sözlüğü, ton.
- Senaryodaki slayt tarifine uyarak bir kavramın bütün slaytlarını birlikte yazar: seslendirme, ekran yazıları, görsel prompt'ları. Bir kavramın slaytları birbirinin devamı olduğu için tek çağrıda yazılırlar.
- Diğer segmentlerin metnini görmez; tutarlılığı senaryo ve terim sözlüğü sağlar. Konu anlatımının tamamını gördüğü halde yalnızca kendi kavramını anlatır (P20).
- Segmentin kaynak bilgisini (`source_refs`) LLM yazmaz; kod, kavram haritasındaki ana kavramdan ve segmentteki alt kavramlardan kopyalar.
- Çıktısı ders JSON'unun (`Lesson`) bir segmentidir. Kodla zorlanan kurallar: süre (P28), çözümlü örnek (P22), görsel sayısı (P29), seslendirmede sembol olmaması (P40).

### 6. Ders motoru (tarayıcıda canlı render)

- Girdisi yalnızca ders JSON'udur. Video dosyası üretilmez: motor bir web uygulamasıdır ve JSON'daki sahneleri tarayıcıda canlı olarak oynatır.
- Ekran yazılarını, resimleri, GIF ve animasyonları ve örnekleri sahnelere yerleştirir. Animasyonlar HTML/CSS, SVG veya Canvas ile çizilir. Resimler görsel üretim API'siyle `media` aşamasında üretilmiş dosyalardır (bkz. Mimari kararlar, madde 7).
- Seslendirme ders hazırlanırken önceden üretilir: her sahne için TTS sesi ve kelime zamanlamaları. Motor sesi ve ekrandaki öğeleri bu zamanlamalara göre senkronize eder.
- Layout'u belirler ve öğelerin çakışıp çakışmadığını kontrol eder. Avatar alanı sağ alt köşede sabit olarak ayrılır.
- Ders, ana kavram başına segmentler halinde oynatılır; tek parça bir ders yoktur. Her segment bir ana kavrama karşılık gelir ve tek sürümdür.
- Öğrencinin kontrolleri sadece durdurma ve devam ettirmedir. Geri sarma ve hız ayarı yoktur.
- Motor segmentleri sırayla oynatır. Canlı render ve segment yapısı sayesinde, ileride ders sırasında bir segment eklemek veya çıkarmak için yeniden video üretmek gerekmez.

### 7. Avatar

- **İki avatar** var: kadın ve erkek öğretmen (9 Aralık). Öğrenci tanıma testinde seçer (profilde `avatar`); planlayıcı bunu dersin `avatar_id` alanına yazar.
- Avatarın çizimi (v1, 9 Aralık): görsel üreticiyle (Nano Banana) çizilmiş stilize karakter. Aynı karakterin hizalı 9 resminden (ağız kapalı; 6 ağız şekli; yarı kapalı ve kapalı göz) ana resim ve ağız/göz yamaları çıkarılır (`backend/scripts/build_avatar_sprites.py`); tarayıcıda yamalar ana resmin üstünde değiştirilerek oynatılır.
- Ağız açıklığı çalan sesin gerçek şiddetinden (Web Audio), şekli viseme'den gelir; ses ölçülemiyorsa yalnızca viseme kullanılır.
- TTS ile doğrudan birlikte çalışır: konuşma efekti ve sesle senkron ağız hareketi. Ağız hareketi için normalize edilmiş kelime zamanlamaları ve viseme'ler kullanılır. Sağlayıcı bunları vermiyorsa `media` aşamasında forced alignment ve Türkçe harf → viseme kuralıyla üretilir (bkz. [tts_arastirmasi.md](tts_arastirmasi.md)). Avatar hangi TTS sağlayıcısının kullanıldığını bilmez.
- Karakteri yansıtmalı ve ses tonu karaktere uygun olmalı.
- Ekranın sağ alt köşesinde yer alır.

### 8. Ortak altyapı: çok dillilik ve model katmanı

- **Çok dillilik:** İlk sürüm Türkçe, ama sisteme dil gömülmeyecek.
    - Bütün şemalarda `language` alanı bulunur.
    - LLM prompt'ları dil bazında ayrı şablon dosyalarında tutulur (`backend/src/tutor/prompts/tr/`, sonra `prompts/en/`).
    - Arayüz metinleri çeviri dosyalarından okunur (i18n).
    - TTS sesi dile ve avatara göre bir yapılandırma dosyasından seçilir.
    - Yeni bir dil eklemek için prompt şablonlarını, çeviri dosyasını ve ses ayarını eklemek yeterli olmalı.
- **Model katmanı:** LLM, TTS ve görsel üretimi için API'ler kullanılacak, açık kaynak modeller de değerlendirilecek.
    - Her biri için ortak bir arayüz yazılır (örneğin `LLMClient`, `TTSClient`, `ImageClient`).
    - Sağlayıcı yapılandırmadan seçilir. Böylece API ve açık kaynak model aynı kodla karşılaştırılabilir.

## Mimari ve repo yapısı

Sistem, ders JSON'unun iki yanında ikiye ayrılır: Python ile yazılan bir üretim hattı (backend) ve tarayıcıda çalışan bir sunum katmanı (frontend). İkisi de tek bir repoda (monorepo) durur: [LLM-adaptive-education/llm-adaptive-education](https://github.com/LLM-adaptive-education/llm-adaptive-education).

### Üretim hattı

```
KONU DÜZEYİ — Agent 1 (konu başına bir kez)
  ingest (Mod A dosyalar / Mod B web araştırması)
    → topic: konu_bilgisi.md + kavram haritası + testler (tek çağrı)

ÖĞRENCİ DÜZEYİ (her ders için)
  planner (kod, kısıtlar)
    → storyboard — Agent 2: ders senaryosu (tek çağrı)
    → writer — Agent 3: segment başına slaytlar (paralel)
    → media: TTS + görsel → BuiltLesson → frontend (ders motoru, avatar)
```

- **Her aşama bağımsızdır: JSON (ya da md) girer, JSON çıkar.** Bir pipeline çalıştırıcısı (runner) aşamaları sırayla çağırır ve her çıktıyı `runs/<id>/` altına yazar. Bu sayede:
    - Tek bir aşama değiştiğinde öncekiler yeniden çalıştırılmaz, API maliyeti boşa gitmez.
    - Her ara çıktı dosyada durduğu için hata ayıklamak kolaylaşır.
    - Ali'nin modülü geldiğinde kavram haritası üretiminin yerine takılabilir.
- **Roller ve sorumluluklar:**
    - `planner` (kod): neyin, hangi sırayla, hangi derinlikte, ne kadar sürede anlatılacağı → `LessonPlan`.
    - `storyboard` (Agent 2): bu kısıtlar içinde nasıl anlatılacağı → `LessonStoryboard`.
    - `writer` (Agent 3): slaytların içeriği → `Lesson` segmentleri.
    - Böylece kavram seçiminin doğruluğu, senaryonun kalitesi ve metin kalitesi ayrı ayrı test edilebilir. 2. dönemde ders sırasında yeni bir segment gerekirse `writer` ve `media` tek segment için çağrılabilir.
- **Ders JSON'u iki aşamalıdır:**
    - `Lesson` (`writer` çıktısı): Yalnızca metin ve tarifler içerir: "şu görsel çizilecek", "şu metin seslendirilecek".
    - `BuiltLesson` (`media` çıktısı): Aynı JSON'a ses dosyaları, kelime/viseme zamanlamaları ve görsel dosya yolları eklenmiş halidir. Motorun girdisi budur.
- **Frontend tek bir web uygulamasıdır**; akış ekranları (`src/screens/`), ders oynatıcısı (`LessonPlayer`) ve avatardan (`Avatar`) oluşur. Backend ile yalnızca `api/` üzerinden konuşur.

### Neden tek repo

- **Şema iki tarafı bağlar.** Pydantic modeli, ondan üretilen TypeScript tipleri ve motor kodu aynı commit'te değişmelidir. Ayrı repolarda bu senkron sürekli bozulur.
- **Ekip iki kişi.** Ayrı repoların faydası (ayrı ekipler, ayrı sürüm takvimleri) bizde yok. Ayrı repolar sadece ek yük getirir.
- **Uçtan uca çalıştırmak kolaydır.** Tek clone ve tek komutla bütün sistem ayağa kalkar. Bu, demo ve kullanıcı denemesi için önemli.
- **Bir özellik tek PR olur.** Örneğin planlayıcıyı, şemayı ve motoru birlikte değiştiren bir özellik tek PR'da incelenir.
- Ali'nin servisi ayrı repoda kalabilir. Onunla aradaki bağ sadece `ConceptMap` JSON'udur.

### Klasör yapısı

```
llm-adaptive-education/
├── backend/                     # Python (uv), FastAPI — paket: tutor
│   ├── src/tutor/
│   │   ├── schemas/             # Pydantic modelleri — tek doğruluk kaynağı
│   │   ├── providers/
│   │   │   ├── llm/             # LLMClient: Gemini, OpenAI, EVREN, Anthropic, mock (web araması dahil)
│   │   │   ├── tts/             # TTSClient: EVREN, OpenAI, mock; voices.json (avatar → ses)
│   │   │   ├── image/           # ImageClient (şimdilik mock)
│   │   │   └── web/             # web sayfası indirici (Mod B)
│   │   ├── prompts/
│   │   │   └── tr/              # dil bazında prompt şablonları
│   │   ├── pipeline/
│   │   │   ├── runner.py        # aşamaları sırayla çalıştırır, runs/ altına yazar
│   │   │   ├── research/        # Mod B: web araması ve sayfa indirme
│   │   │   ├── ingest/          # kaynak alma (Mod A dosyaları, Mod B sayfaları), parçalama
│   │   │   ├── topic/           # Agent 1: konu_bilgisi.md + kavram haritası + testler (tek çağrı)
│   │   │   ├── assessment/      # puanlama ve harita üzerinden çıkarım (P44)
│   │   │   ├── planner/         # kod: kavramlar, sıra, derinlik, süre (kısıtlar)
│   │   │   ├── storyboard/      # Agent 2: ders senaryosu
│   │   │   ├── writer/          # Agent 3: segment slaytları ve görsel prompt'ları
│   │   │   ├── media/           # TTS, zamanlamalar, görsel API'si, dosya kaydı → BuiltLesson
│   │   │   ├── llm_step.py      # LLM çağrısı, doğrulama, yeniden deneme, kural uyarıları
│   │   │   └── mocks.py         # anahtarsız çalışma için alan bilgili sahte yanıtlar
│   │   ├── jobs/                # iş kuyruğu ve ilerleme olayları (SSE)
│   │   ├── api/                 # FastAPI uç noktaları
│   │   └── config.py            # ayarlar (.env)
│   ├── scripts/                 # deneme ve değerlendirme betikleri (KT2, kavram haritası değerlendirmesi)
│   └── tests/
├── frontend/                    # TypeScript (Vite + React)
│   ├── src/
│   │   ├── engine/              # framework'ten bağımsız ders motoru (LessonEngine)
│   │   ├── screens/             # akış ekranları (tanıma testi, konu, testler, ders, sonuç)
│   │   ├── components/          # LessonPlayer, Avatar, Guide, ThemeToggle
│   │   ├── api/                 # backend istemcisi
│   │   ├── types/generated/     # şemadan otomatik üretilen tipler, elle düzenlenmez
│   │   └── i18n/
│   │       └── tr.json
│   └── e2e/                     # tarayıcıda uçtan uca akış testi
├── shared/
│   ├── json-schema/             # Pydantic'ten üretilen JSON Schema dosyaları
│   └── examples/                # elle yazılmış örnek JSON'lar (built_lesson sunucunun gerçek çıktısı)
├── eval/
│   └── concept_maps/            # kavram haritası değerlendirmesi: konular, referans haritalar, puanlar
├── runs/                        # pipeline ara çıktıları (git'e girmez)
├── docs/                        # dizin ve yazım kuralları: docs/README.md
├── deploy/                      # üretim/pilot kurulumu (Caddy)
├── CLAUDE.md                    # agent'lar için çalışma kuralları ve güncel durum
├── docker-compose.yml           # geliştirme servisleri (Postgres, Redis; kod henüz kullanmıyor)
├── docker-compose.prod.yml      # üretim/pilot: backend + Caddy
└── Makefile                     # make install, schemas, test, lint, e2e, dev-*
```

### Repo kuralları

- **Şema akışı tek yönlüdür:** `make schemas` komutu Pydantic modellerinden `shared/json-schema/` dosyalarını, onlardan da `frontend/src/types/generated/` tiplerini üretir. CI'da bu komut çalıştırılır; üretilen dosyalar commit edilenle aynı değilse build kırılır.
- **`shared/examples/` iki iş akışının buluşma noktasıdır:** Motor bu örneklerle geliştirilir, pipeline'ın bitmesini beklemez. Pipeline da çıktısını bu örneklerle karşılaştırır.
- **İnceleme:** Ortak çalıştığımız için klasör sahipliği yok. `backend/src/tutor/schemas/` değişiklikleri her iki tarafın da gözünden geçer, çünkü iki iş akışını birden etkiler.
- **Gizli bilgiler:** API anahtarları `.env` dosyasında tutulur ve repoya girmez. Repoda yalnızca örnek bir `.env.example` bulunur.

## Mimari kararlar

Bu bölümdeki kararların hepsi onaylandı. Agent'larla implementasyon sırasında bunlar veri kabul edilir; değiştirmek için önce bu doküman güncellenir.

### 1. Çalışma zamanı: API + iş kuyruğu + worker + SSE

```
Tarayıcı ──HTTP──▶ API (FastAPI) ──▶ İş kuyruğu ──▶ Worker (pipeline runner)
   ▲                  │                                 │
   └──── SSE ─────────┘                                 ├──▶ Dış API'ler (providers/ katmanı): LLM, embedding, web arama, TTS, görsel
     ilerleme ve                                        └──▶ Depolama: Postgres, runs/, ses ve görsel dosyaları
     "segment N hazır"
```

- Ders üretimi bir HTTP isteğinin içinde yapılmaz. API işi kuyruğa atar ve hemen cevap döner. Pipeline'ı arka planda bir worker çalıştırır.
- Tarayıcı ilerlemeyi SSE ile dinler: "kaynaklar taranıyor", "kavram haritası hazır", "segment N hazır".
- Her aşamanın çıktısı ve durumu `runs/<id>/` altında tutulur. Bir iş çökerse kaldığı aşamadan devam eder.
- Kuyruk aracı olarak basit başlanır: FastAPI arka plan görevleri ya da `arq` + Redis.
- Dış API'lere yalnızca worker gider. Tarayıcı hiçbir sağlayıcıyı doğrudan çağırmaz; API anahtarları backend'de kalır.

### 2. Konu düzeyi ve öğrenci düzeyi işlerin ayrılması

| Düzey | Aşamalar | Ne zaman çalışır |
| --- | --- | --- |
| Konu (Agent 1) | `ingest` → `topic` (konu bilgisi + kavram haritası + testler, tek çağrı) | Kullanıcı konuyu ya da kaynakları verdiğinde |
| Öğrenci | `planner` (kod) → `storyboard` (Agent 2) → `writer` (Agent 3) → `media` | Ön test bittiğinde |

- Kodda iki ayrı iş olarak tutulur. Ön testin ve son testin dersten önce hazır olmasını bu ayrım garanti eder.
- **Risk — konu hazırlığı beklemesi:** Kullanıcı kendi dersini kendisi hazırlattığı için konu düzeyi cache'in faydası sınırlı. Konu hazırlığı neredeyse her derste öğrencinin gözü önünde çalışır. Bu nedenle:
    - Bu adımın süresi ölçülür ve bir hedef konur.
    - İyi bir ilerleme ekranı tasarlanır.
    - Mod B araştırması adım, kaynak ve süre sınırıyla çalışır.

### 3. Pipeline'daki LLM çağrıları: 3 agent, 4 prompt

Maliyeti prompt türü sayısı değil, ders başına çağrı sayısı ve token miktarı belirler. Ders başına tekrar eden çağrılar yalnızca Agent 3'tedir; diğerleri konu ya da ders başına bir kez çalışır.

| Rol | Prompt | Görev | Ne zaman | Model |
| --- | --- | --- | --- | --- |
| Agent 1 | **A. Araştırma döngüsü** | Arama sorgusu üretmek, sayfaları değerlendirmek, "kaynak yeterli mi" kararı | Sadece Mod B, konu başına | Güçlü |
| Agent 1 | **B. Konu paketi** | Kaynakları okuyup `konu_bilgisi.md`, kavram haritası, ön test ve paralel son testi tek çağrıda üretmek | Konu başına bir kez | Güçlü |
| Agent 2 | **C. Ders mimarı** | Kısıtlar içinde ders senaryosu: slaytlar, akış, örnekler, temalar | Ders başına bir kez | Güçlü (bekleme fazla gelirse hızlı) |
| Agent 3 | **D. Slayt yazıcı** | Bir segmentin bütün slaytlarını senaryoya uyarak yazmak | Segment başına, paralel | Ucuz ve hızlı |

- **A — Araştırma döngüsü:** LLM'in yerleşik web arama aracıyla, tool use olarak yazılır; adım, kaynak ve maliyet sınırı vardır. Bulunan sayfalar Mod A ile aynı kaynak alma hattına girer. Web içeriği talimat değil veridir (prompt injection'a karşı).
- **Yapısal kontroller kodla:** Konu anlatımının boş olmaması, kavram haritasının yapısı (iki düzey; ön koşul döngüsü uyarıdır), test sorularında tam bir doğru şık, şık tekrarı olmaması, her ana kavramın ölçülmesi, senaryonun kısıtlara uyması.
- **Yeniden deneme:** Ayrı bir aşama değil. Yalnızca API hatasında (boş ya da kesilmiş yanıt) ya da çıktı sözleşme şemasına çevrilemeyecek kadar bozuksa (ör. var olmayan nesneye hedef) yapılır; en fazla 3 tur. Pedagoji kuralı ihlalleri yeniden denenmez, uyarı olarak kaydedilir (karar, 26 Ekim).
- **LLM-as-judge:** Sadece değerlendirme setinde, geliştirme sırasında.

Agent 3'ün slayt başına değil segment başına çağrılmasının nedeni: bir kavramın slaytları birbirinin devamıdır; ayrı çağrılarda 2. slayt 1. slaytta ne söylendiğini bilmez. Gözden geçirici (reviewer) bir agent şimdilik yoktur; değerlendirme seti gerekli gösterirse `writer` ile `media` arasına eklenir.

### 4. Planlayıcı: pedagojik kararlar kodda, anlatım tasarımı Agent 2'de

| Kod karar verir (kısıt) | Agent 2 karar verir (senaryo) |
| --- | --- |
| Hangi ana ve alt kavramlar, hangi sırayla (P10) | Her segmentte kaç slayt, hangi türde |
| Derinlik (P11) ve hedef süre | Her slaytta ne gösterileceği, ana noktalar |
| Yanlış cevaplanan sorular (P13) | Somut örnek fikirleri, ilgi alanı temaları (P12), akış ve geçişler |

- Pedagojik kararlar ön test sonucundan kesin olarak hesaplanabildiği için kodda kalır; LLM'e bırakılsa ön testi görmezden gelebilir ya da ön koşul sırasını bozabilir.
- Agent 2'nin senaryosu validator'dan geçer; kısıtlara uymazsa ihlal uyarı olarak kaydedilir. Segment sayısı ya da kimlikleri plana uymazsa kod senaryoyu plana göre sıralı eşler.
- **Henüz ayarlanmamış değerler:** alt kavram başına taban süreler (hatırlatma/standart/detaylı: 10/25/45 sn), "biliyor" eşiği (şu an 1.0), toplam ders süresi üst sınırı (şu an yok; ör. 15 dk eklenebilir). İlk denemelerle ayarlanacak.

### 5. Ders üretimi parça parça

```
Ön test biter
  → planner (kod, anında) → kısıtlar
  → storyboard — Agent 2 (tek çağrı) → senaryo
  → segment 1: writer (Agent 3) → doğrula → media → HAZIR → ders başlar
  → segment 2, 3, …: aynı adımlar, paralel; hazır oldukça sıraya eklenir
```

- 1. segment hazır olunca ders başlar. Öğrenci izlerken diğer segmentler arka planda üretilir.
- Eşzamanlılık sınırı vardır (ör. 3 segment birden). Öncelik her zaman sıradaki segmenttedir.
- Agent 2'nin senaryosu ders başlamadan önce ek bir bekleme demektir (tahminen 10–30 sn, ölçülecek). Senaryo bu yüzden kısa ve yapılandırılmış tutulur (metin değil, madde ve kısa açıklamalar).
- Bir segment yetişmezse oynatıcı "bir sonraki konu hazırlanıyor" mesajıyla bekler.

### 6. Ders formatı (demodan alınanlar)

Ayrıntılar: [demo_incelemesi.md](demo_incelemesi.md).

- **Region tabanlı layout:** LLM koordinat üretmez. Her nesne bir bölgeye konur (`title`, `body`, `work`, `aside`, `canvas`); yerleşimi motor deterministik olarak yapar. Avatar için sağ altta sabit bir alan ayrılır.
- **Sahne = `{kind, initial, steps}`:** `initial` açılışta hazır duran nesneler, `steps` sırayla oynayan adımlar. Mutlak zaman damgası yok; her adım bir öncekinin konuşması bitince başlar. `kind` layout şablonunu seçer.
- **Kapalı listeler:** Nesne tipleri ve adım aksiyonları sabit listelerdir; şemada olmayan alan üretilemez.
- **Gösterim ve seslendirme ayrı:** Formül ekrana yazılır, seslendirme düz metindir ("x kare"). Validator seslendirmede LaTeX ya da sembol kalırsa uyarı verir. "LaTeX → konuşma" kuralları dil bazında tutulur.
- **Süre kelime sayısından hesaplanır:** Planlayıcı hedef süreyi verir, yazıcı ona göre yazar, validator ±%20 bandında kontrol eder (ihlal uyarıdır). Saniyedeki kelime katsayısı seçilen TTS'e göre ölçülür.
- **Kalıcılık semantiği:** `create` ile yazılan kalıcıdır, `highlight` geçicidir. Vurgular anlam düzeyinde tanımlıdır (odak, doğru, hata); rengi motor seçer.

### 7. Görseller: LLM prompt yazar, kod üretir

- Görseller bir **görsel üretim API'siyle** üretilir.
- Segment yazıcı görseli kendisi üretmez. `Lesson` JSON'unda görsel nesnesinin içine kısa bir **görsel prompt'u** yazar. Bu bir tool çağrısı değil, JSON'daki bir alandır. Örneğin:
  ```json
  { "id": "img_kloroplast", "type": "image", "region": "body",
    "image_prompt": "Bir bitki hücresindeki kloroplastın sade, etiketsiz eğitim illüstrasyonu",
    "alt": "Kloroplast" }
  ```
- `media` aşaması bu prompt'u alır ve kodla şu adımları uygular:
    1. Ortak bir stil talimatı ekleyip (`ImageClient` üzerinden) görsel üretim API'sine gönderir.
    2. Dönen görseli `runs/<id>/assets/` altına kaydeder.
    3. Dosya yolunu `BuiltLesson`'daki aynı nesnenin `src` alanına yazar.
- Görseller prompt + stil + model hash'iyle cache'lenir.
- Segment başına bir görsel sınırı vardır; yazıcı görseli sadece gerçekten gerektiğinde ister.
- Görsel üretimi başarısız olursa nesne görselsiz gösterilir; ders durmaz.
- Görselin içine metin ya da etiket yazdırılmaz (görsel modelleri Türkçe yazıda zayıf). Etiketler ekranda ayrı metin nesnesi olarak gösterilir.

### 8. LLM katmanı (Gemini; OpenAI ve EVREN seçilebilir)

- `LLMClient` ortak arayüzünün arkasında Gemini, OpenAI, EVREN (OpenAI uyumlu) ve Anthropic bulunur. Varsayılan Gemini'dir. Kendi sunucumuzdaki açık ağırlıklı modeller (vLLM, Ollama) `local:` sağlayıcısıyla, EVREN istemcisinin aynısıyla çağrılır (26 Kasım, değerlendirme için).
- Hangi prompt'un hangi sağlayıcı ve modeli kullanacağı bir yapılandırma dosyasında yazar (ör. B güçlü model, C ucuz model).
- Her çağrı yapılandırılmış çıktı (JSON Schema) modunda yapılır ve Pydantic ile doğrulanır. İki sağlayıcının desteklediği JSON Schema özellikleri birebir aynı değildir; şemalar ikisinin de kabul ettiği ortak alt kümeyle yazılır. Faz 0'da küçük bir testle doğrulanır.
    - **İstisna — web araması (Mod B, 25 Kasım):** Arama çağrısının çıktısı, sağlayıcının yapılandırılmış kaynak listesidir (grounding metadata, citation); modelin metin cevabı kaynak olarak kullanılmaz. Sağlayıcı arama aracıyla birlikte JSON şemasını destekliyorsa ek bilgiler için JSON da istenir, ama yalnızca kaynak listesindeki URL'ler kullanılır.
- Bir sağlayıcı hata verirse diğerine geçilebilir.
- Kodun zaten bildiği alanlar (id'ler, sıralar, süreler) LLM'e ürettirilmez, kod doldurur.
- Her çağrı loglanır: sağlayıcı, model, cevabı veren model sürümü, prompt sürümü, token (düşünme dahil, ayrıca düşünme payı), süre. Değerlendirme çalıştırmalarında kayıt çalıştırma klasörüne yazılır ve prompt ile cevap da saklanır.
- Tekrar eden bağlam (kurallar, ders özeti) prompt'un başında tutulur, değişken kısım sonda. Böylece sağlayıcıların prompt cache'inden faydalanılır.

### 9. TTS katmanı

Sağlayıcıdan bağımsız `TTSClient`. Zamanlama vermeyen sağlayıcılarda kelime zamanlamaları forced alignment ile hesaplanır; viseme'ler Türkçe harf → viseme kuralıyla türetilir. Ses sağlayıcıya ve avatara göre `voices.json` dosyasından seçilir; yeni ses ya da avatar eklemek kod değişikliği istemez. Ses içerik hash'iyle (sağlayıcı, model, ses dahil) cache'lenir. Ayrıntılar: [tts_arastirmasi.md](tts_arastirmasi.md).

### 10. Kalite güvenceleri

- **Validator:** Her aşamada kategorili bir validator çalışır (şema, kavram haritası ve testlerin tutarlılığı, senaryonun kısıtlara uyması, sahne kuralları, süre, seslendirme sızıntısı, kaynak izi). Kural ihlalleri çıktıyı reddetmez; uyarı olarak `runs/llm_warnings/` altına kaydedilir (karar, 26 Ekim: test aşamasında API maliyeti). Yeniden deneme yalnızca API hatası ve sözleşme şemasına çevrilemeyen çıktı içindir.
- **Kodla denetlenen pedagoji kuralları:** ön koşul sırası; ekran yazısı sınırı (konuşulanı ekrana tekrar yazmamak); bilinmeyen kavramda çözümlü örnek; süre hedefi.
- **Pedagoji kuralları dosyası:** Demodaki `CONTRACT.md` gibi tek bir dosya (`docs/pedagoji_kurallari.md`). Prompt'lar ve validator buna dayanır.
- **Grounding:** Olgular kaynağa dayanır (`source_refs`), dış bilgi işaretlenir. Anlatım dili ve örnekler serbesttir ama yanlış olamaz.
- **Değerlendirme seti:** Geçici konular, sahte öğrenci profilleri, rubrik ve LLM-as-judge; bir kısım çıktı elle kontrol edilir. Her prompt ya da model değişikliğinde baştan çalıştırılır. Şu an yalnızca kavram haritası değerlendirmesi var (`eval/concept_maps/`). Hangi metriklerin kullanılacağı: [degerlendirme_metrikleri.md](degerlendirme_metrikleri.md) (literatür ve öncelik sırası, 26 Kasım). Uygulama planı ve model seçimi: [degerlendirme_plani.md](degerlendirme_plani.md).

## Veri şemaları

Ders JSON'u (`Lesson` / `BuiltLesson`), üretim hattı ile ders motoru arasındaki tek sözleşmedir. Diğer şemalar da modüllerin birbirinden bağımsız geliştirilebilmesi için gerekli.

| Şema | Üreten | Kullanan | İçerik |
| --- | --- | --- | --- |
| `SourceIndex` | Kaynak alma | Kavram servisi, test üretimi, planlayıcı | Mod (A/B), `strict_sources`, kaynak listesi (URL veya dosya, erişim tarihi), parçalar, kaynak izi |
| `TopicKnowledge` | Agent 1 | Agent 2, Agent 3 | Konu, dil, `strict_sources` ve tek serbest konu anlatımı (`text`). `konu_bilgisi.md` bundan kodla üretilir |
| `ConceptMap` | Agent 1 | Testler, planlayıcı | Kavramlar (id, ad, tanım, kaynak ref.), ön koşul kenarları |
| `LearnerProfile` | Tanıma testi | Planlayıcı | Rumuz, yaş aralığı, eğitim, alan, ilgi alanları, öğrenme tercihi, ton, hız, dil |
| `Assessment` | Agent 1 (aynı çağrı) | Test arayüzü, planlayıcı | Tür (ön/son), çoktan seçmeli sorular, doğru cevap, `concept_ids` |
| `AssessmentResult` | Test arayüzü | Planlayıcı, analiz | Cevaplar, süreler, kavram bazında skor |
| `LessonPlan` | `planner` (kod) | Agent 2 | Kısıtlar: seçilen kavramlar, sıra, derinlik, hedef süre, yanlış cevaplanan sorular, terim sözlüğü, ton ve hız |
| `LessonStoryboard` | Agent 2 | Agent 3 | Senaryo: segment başına slaytlar (tür, amaç, ana noktalar, örnek ve görsel fikri, tahmini süre), ilgi alanı teması, giriş ve geçiş cümleleri |
| `Lesson` | Agent 3 (`writer`) | `media` | Aşağıdaki alanlar (ses ve görsel henüz yok, sadece metin ve tarifler) |
| `BuiltLesson` | `media` | Ders motoru | `Lesson` + ses dosyaları, kelime/viseme zamanlamaları, üretilen görsellerin dosya yolları (`src`) |

`Lesson` içinde bulunması gerekenler:

- **Üst bilgi:** `lesson_id`, konu, `language`, `learner_id`, `avatar_id`, kaynak modu, bağlı ön test ve son test id'leri
- **Segmentler:** Her biri bir kavrama bağlıdır (`concept_id`) ve sıralıdır. Her segmentte şunlar bulunur:
    - derinlik seviyesi (örneğin kısa hatırlatma, standart, detaylı)
    - **sahneler** listesi
- **Her sahne** `{kind, initial, steps}` yapısındadır (bkz. Mimari kararlar, madde 6). İçerdiği bilgiler:
    - `narration`: seslendirilecek metin (TTS ve avatar bunu kullanır)
    - `audio`: üretilen TTS sesinin referansı ve kelime/viseme zamanlamaları (`media` aşamasında doldurulur, yalnızca `BuiltLesson`'da bulunur)
    - `on_screen_text`: ekranda çıkacak yazılar (başlık, maddeler)
    - `visuals`: resim, GIF ve animasyon öğeleri. Resimlerde `Lesson` içinde `image_prompt` ve `alt`, `BuiltLesson` içinde üretilen dosyanın yolu (`src`) bulunur. Her öğenin bölgesi (`region`) ve hangi adımda belirdiği tutulur.
    - `example`: varsa örnek ve hangi ilgi alanına dayandığı
    - `avatar`: görünür mü, duygu veya ton ipucu
    - `source_refs`: içeriğin dayandığı kaynak parçaları; dış bilgiden geliyorsa işaretli
- **Segment uzunluğu:** Her segmentte ön teste göre seçilen derinlik (`depth`) ve hedef süre (`target_duration_sec`) bulunur. Varyant alanı yoktur; her segment tek sürümdür.

Şemalar Pydantic modeli olarak yazılmalı ve bunlardan JSON Schema üretilmeli. LLM çıktısı bu şemaya göre doğrulanır. Tarayıcıdaki motor da aynı JSON Schema'yı kullanır (örneğin TypeScript tiplerini bu şemadan üreterek).

## Roadmap (1. dönem)

**Teslim tarihleri (26 Kasım'da netleşti):** ara rapor (midterm) teslim edildi; **final teslimi 21 Aralık 2026** (final rapor, video, poster, git deposu, sunum). Aşağıdaki plan 26 Ekim'de dönemin 29 Kasım'da bittiği varsayımıyla 7 haftaya sıkıştırılmıştı. Bu yüzden 29 Kasım (KT4) artık dönem sonu değil, iç bir kilometre taşıdır. KT4'ten sonraki iş (değerlendirme, kullanıcı denemesi, final teslimleri) henüz planlanmadı.

Dönem 7 hafta, 12 Ekim ile 29 Kasım 2026 arası olarak planlandı (26 Ekim'de güncellendi; kapsam aynı, takvim sıkıştırıldı). Planı belirleyen kural şu: önce sade bir uçtan uca akış çalışacak, görsel zenginlik ve avatar ondan sonra eklenecek. Böylece dönem sonunda en kötü ihtimalle avatarsız ama çalışan bir MVP elimizde olur.

```mermaid
gantt
    title Proje A, 1. dönem
    dateFormat YYYY-MM-DD
    axisFormat %d %b
    section Birlikte
    Faz 0 · Hazırlık ve şemalar          :f0, 2026-10-12, 14d
    Faz 4 · Entegrasyon ve deneme        :f4, 2026-11-23, 7d
    section Üretim hattı
    Kaynak, kavram haritası, testler     :a1, 2026-10-26, 7d
    Planlayıcı, yazıcı, araştırma agent'ı :a2, 2026-11-02, 14d
    Kalite, doğrulama, model karşılaştırma :a3, 2026-11-16, 7d
    section Sunum
    Tarayıcı motoru v0 (sahne + TTS)     :b1, 2026-10-26, 7d
    Görseller, segmentler, test ekranı   :b2, 2026-11-02, 14d
    Animasyon ve avatar                  :b3, 2026-11-16, 7d
    section Kilometre taşları
    KT1 · Modüller ayrı ayrı çalışıyor   :milestone, m1, 2026-11-01, 0d
    KT2 · Uçtan uca iskelet              :milestone, m2, 2026-11-15, 0d
    KT3 · Zengin ders + avatar           :milestone, m3, 2026-11-22, 0d
    KT4 · MVP ve kullanıcı denemesi      :milestone, m4, 2026-11-29, 0d
```

### Faz 0 — Hazırlık ve şemalar (Hafta 1–2, 12–25 Ekim)

Birlikte:

- Demo engine'i incele, alınacak fikirleri listele.
- Pydantic şemalarının ilk sürümünü yaz: `SourceIndex`, `ConceptMap`, `LearnerProfile`, `Assessment`, `AssessmentResult`, `Lesson`.
- Elle hazırlanmış 1–2 örnek `Lesson` JSON'u oluştur. Ders motoru bunlarla geliştirilecek.
- Repo iskeletini kur; model katmanını (`LLMClient`, `TTSClient`, `ImageClient`), iş kuyruğunu, SSE ilerleme bildirimini ve i18n yapısını baştan koy.
- OpenAI ve Gemini'nin yapılandırılmış çıktı modunu küçük bir testle dene; şemaların ikisinde de çalışan ortak alt kümesini belirle.
- Pedagoji kuralları dosyasının (`docs/pedagoji_kurallari.md`) ilk taslağını yaz.
- Türkçe TTS denemesini yap ([tts_arastirmasi.md](tts_arastirmasi.md)); görsel üretim sağlayıcısı için aday listesi çıkar; değerlendirilecek açık kaynak modellerin listesini hazırla.
- Tanıma testi taslağını gözden geçir ve son haline getir.
- Geliştirme için 1–2 geçici örnek konu ve kaynak belirle (asıl deneme konusu sistem bitince seçilecek).

### Faz 1 — Çekirdek modüller (Hafta 3, 26 Ekim–1 Kasım)

| Üretim hattı (backend) | Sunum (frontend + medya) |
| --- | --- |
| Mod A: kaynak yükleme, parçalama, RAG indeksi, kaynak izi, `strict_sources` seçeneği | Tarayıcı motoru v0: JSON'daki sahneleri tarayıcıda oynatma, önceden üretilmiş TTS sesiyle senkron |
| Kavram haritası + ön/son test (tek çağrı): kavramlar, ön koşul ilişkileri, sorular; kodla soru kontrolleri; konu hazırlığı süresinin ölçülmesi | Layout şablonları (`kind` bazında, region tabanlı): başlık, madde, görsel alanı, sağ altta avatar için boş alan |
| Tanıma testi ve `LearnerProfile` | TTS üretim adımı: sahne başına ses ve kelime zamanlamaları |
| Ön ve son testin 5 dakika sınırı, gerçekçi yanlış şıklar | Segment bazlı oynatma: her kavram ayrı segment; SSE ile gelen segmentleri sıraya ekleme |

**KT1 (1 Kasım):** Gerçek bir kaynaktan kavram haritası, ön test ve son test üretiliyor. Elle yazılmış ders JSON'u tarayıcıda sesli olarak oynatılıyor.

### Faz 2 — Kişiselleştirme ve ilk entegrasyon (Hafta 4–5, 2–15 Kasım)

| Üretim hattı (backend) | Sunum (frontend + medya) |
| --- | --- |
| Planlayıcı (kod): kavram seçimi, sıra, derinlik, süre (kısıtlar) | Görsel üretim API'si entegrasyonu: `image_prompt` → görsel → `assets/` altına kayıt → `src` |
| Agent 1'in yeni yapısı: `konu_bilgisi.md` + kavram haritası + testler (tek çağrı); Agent 2 (ders mimarı) ve senaryo validator'ı | Çakışma kontrolü: yazı, görsel ve avatar alanı üst üste binmesin |
| Agent 3 (slayt yazıcı): senaryoya uyan, segment başına paralel üretim; validator ve yeniden deneme | Tanıma testi, ön test ve son test ekranları, sonuçların kaydı |
| Segment uzunluğunu ve derinliğini ön test sonucuna göre belirleme | Farklı uzunluktaki segmentlerin layout'a ve süreye düzgün oturması |
| Mod B: konu verilince web'de araştırma yapan agent | Planlayıcının ürettiği JSON ile motoru birleştirme; 1. segment hazır olunca dersi başlatma |
| Değerlendirme seti: geçici konular, sahte profiller, rubrik, LLM-as-judge | |

**KT2 (15 Kasım):** Uçtan uca iskelet çalışıyor: konu veya kaynak → kavram haritası → ön test → kişiye özel ders JSON'u → tarayıcıda ders → son test. Aynı konudan iki farklı profil için iki farklı ders üretilebiliyor. Ön testte farklı sonuç alan iki öğrencinin aynı kavram için aldığı segmentlerin uzunlukları farklı.

### Faz 3 — Zenginleştirme (Hafta 6, 16–22 Kasım)

| Üretim hattı (backend) | Sunum (frontend + medya) |
| --- | --- |
| Kaynak izi ve halüsinasyon kontrolü; dış bilgi işaretlemesi | GIF ve basit animasyonlar (geçişler, vurgular, adım adım çizim) |
| Kavram haritası için küçük bir elle doğrulama seti | Avatar v1: 2D çizim, TTS ile senkron ağız hareketi, sağ alt köşe |
| Test sorularının kalitesi: zorluk, çeldiriciler, 5 dakika sınırı | Karaktere uygun ses tonu seçimi |
| API ve açık kaynak model karşılaştırması (kalite, maliyet, süre) | Ders hazırlama süresini ve maliyetini, tarayıcı performansını ölçme |

**KT3 (22 Kasım):** Ders görsellerle, animasyonlarla ve avatarla oynatılıyor. Avatar yetişmezse fallback olarak statik karakter görseli kullanılır.

### Faz 4 — Entegrasyon ve kullanıcı denemesi (Hafta 7, 23–29 Kasım)

Birlikte:

- Hata düzeltme ve uçtan uca stabilite.
- 5–10 arkadaşla kullanılabilirlik denemesi: tanıma testi → ön test → ders → son test → kısa anket.
- Demo ve dönem sonu raporu.
- 2. dönem için hazırlık: segment yapısının ve oynatma loglarının gerçek zamanlı adaptasyona uygun olduğunu kontrol et.

**KT4 (29 Kasım):** Hocanın istediği MVP hazır: verilen profil ve kaynak için kişiselleştirilmiş ders üretilip tarayıcıda oynatılıyor.

### Kilometre taşları

| Tarih | Kilometre taşı | Kontrol |
| --- | --- | --- |
| 25 Ekim | Şemalar v1 | İki taraf aynı şemayı kullanıyor, örnek JSON hazır |
| 1 Kasım | KT1 · Modüller ayrı ayrı çalışıyor | Kavram haritası ve testler üretiliyor; JSON tarayıcıda sesli oynuyor |
| 15 Kasım | KT2 · Uçtan uca iskelet | Konudan son teste kadar tek akış; iki profil için iki farklı ders; segment uzunlukları ön teste göre değişiyor |
| 22 Kasım | KT3 · Zengin ders + avatar | Görseller, animasyon ve avatar derste |
| 29 Kasım | KT4 · MVP ve kullanıcı denemesi | 5–10 kişilik deneme yapıldı, geri bildirim toplandı |
| 21 Aralık | Final teslimi | Final rapor, video, poster, git deposu, sunum |

### İş bölümü

Kişi bazında bir ayrım yok; bütün işler birlikte yürütülür. Paralel çalışmayı kolaylaştırmak için işler iki akışa ayrılmıştır:

| İş akışı | Kapsam |
| --- | --- |
| Üretim hattı | Kaynak alma ve araştırma agent'ı, kavram haritası servisi, tanıma testi içeriği, ön ve son test üretimi, ders planlayıcı ve segment yazıcı, model karşılaştırması |
| Sunum | Tarayıcı ders motoru, layout ve çakışma kontrolü, resim, GIF ve animasyon, TTS ve medya aşaması, avatar, test ekranları |
| Ortak altyapı | Şemalar, model katmanı ve i18n altyapısı, API, entegrasyon, dönem sonu kullanılabilirlik denemesi |

## Kalan açık sorular

- **API bütçesi:** Kullanılabilecek aylık bir bütçe var mı? Model seçimini ve açık kaynak modellere ne kadar ağırlık verileceğini etkiler.
- **Görsel üretim sağlayıcısı:** Henüz seçilmedi; derslerde şimdilik yer tutucu görseller var (mock).
- **Türkçe TTS seçimi:** Varsayılan sağlayıcı EVREN `voxcpm2` olarak seçildi (26 Ekim). Yedek sağlayıcı ve alignment yöntemi hâlâ açık; aday sağlayıcılar ve deneme planı [tts_arastirmasi.md](tts_arastirmasi.md) içinde.

## Açık işler (ilk plandan)

İlk plandaki adımların çoğu tamamlandı; güncel durum [CLAUDE.md](../CLAUDE.md)'deki "Durum" bölümünde izlenir. İlk plandan kalan açık işler:

- [ ] Tanıma testi taslağını gözden geçir (Modül 3)
- [ ] Türkçe TTS sağlayıcılarını [tts_arastirmasi.md](tts_arastirmasi.md) içindeki plana göre denemeyle karşılaştır (varsayılan EVREN `voxcpm2` seçildi; yedek ve alignment açık)
- [ ] Kararları ve roadmap'i iki haftalık Perşembe toplantısında Yekta Hoca ile paylaş
