# Proje A — Kişiselleştirilmiş Video Eğitmen: Sistem Tasarımı ve 1. Dönem Planı

Tarih: 2026-10-07 · Berat & Yunus

## Genel bakış

Sistem, bir konu veya kaynak alıp öğrenciye özel bir ders üretir. Ders JSON olarak üretilir ve tarayıcıda canlı olarak oynatılır. Dersin öncesinde kısa bir ön test, sonrasında da kısa bir son test yapılır. Bu doküman Berat ve Yunus'un (Proje A) üzerinde anlaştığı tasarımı topluyor.

- **Amaç:** Aynı konudan her öğrenci için farklı bir ders üretmek. Farkı yaratan, öğrencinin ön bilgisi (ön test) ve ilgi alanlarıdır (genel profil).
- **Ali'den bağımsız çalışma:** Ali'nin modülüne (Content Understanding V2) benzer bir kavram çıkarma ve kavram haritası servisini kendimiz yazacağız. Bu servis ayrı ve kolayca değiştirilebilir olacak. Ali'nin modülü hazır olduğunda aynı arayüzle yerine takılabilmeli.
- **Mevcut demo engine:** Elimizdeki JSON'dan ders üreten demo engine'i kullanmayacağız. Sadece fikir almak için inceleyeceğiz. Ders motoru yeni ders şemasına göre sıfırdan yazılacak.
- **Tek sözleşme:** Planlayıcının ürettiği ders JSON'u, ders motorunun doğrudan girdisi olacak. İki taraf yalnızca bu şema üzerinden konuşacak.

## Alınan kararlar

| Konu | Karar |
| --- | --- |
| Araştırma agent'ının yetkisi (Mod B) | Kaç kaynak aranacağına ve hangi kaynakların kullanılacağına LLM karar verir. Bulunan kaynaklar kayıt altına alınır. |
| Mod A'da dış bilgi | Aksi belirtilmedikçe agent verilen kaynakların dışından da bilgi kullanabilir. Kullanıcı isterse "sadece verilen kaynaklar" seçeneğiyle bu kapatılır. |
| Ön test formatı | Sabit bir soru sayısı yok. LLM'den yalnızca 5 dakikada çözülebilecek çoktan seçmeli sorular hazırlaması istenir. |
| Tanıma testinin kapsamı | İlk taslak bu dokümanda (Modül 3). Üzerinde birlikte değişiklik yapılacak. |
| Dil | İlk sürüm Türkçe. Başka dillerin kolayca eklenebileceği şekilde tasarlanacak. |
| Araçlar | API'ler kullanılacak. Açık kaynak modeller de değerlendirilecek. |
| Ders biçimi | Dersler JSON olarak üretilir. Motor bu JSON'u tarayıcıda canlı olarak render eder; video dosyası üretilmez. |
| Repo | Tek repo (monorepo), içinde `backend/` ve `frontend/` klasörleri. Ayrıntılar Mimari ve repo yapısı bölümünde. |
| Avatar | İlk aşamada tek avatar. Sonraki aşamalarda öğrenci farklı avatarlar seçebilecek. |
| Segment yapısı | Ders tek parça değil, kavram başına segmentlerden oluşur. Ders zaten öğrenciye özel üretildiği için varyant üretilmez: her segmentin uzunluğu ve derinliği ön teste göre belirlenir ve segment yalnızca bu uzunlukta, tek sürüm olarak üretilir. |

## Sistem akışı

Kavram haritası hem testleri hem de dersi besler. Son test, ön testle birlikte ders başlamadan üretilir.

```mermaid
flowchart LR
    A["Mod A<br/>kaynaklar verilir"] --> IDX["Kaynak indeksi<br/>RAG, kaynak izi"]
    B["Mod B<br/>konu + web araştırma"] --> IDX
    IDX --> CM["Kavram haritası<br/>kavram + ön koşul"]
    CM --> TG["Test üretimi<br/>ön ve son test"]
    TG --> PRE["Ön test<br/>5 dk, çoktan seçmeli"]
    CM --> PL["Ders planlayıcı<br/>ne, ne kadar detaylı"]
    PROF["Tanıma testi<br/>bir kez, hobiler"] --> PL
    PRE --> PL
    PL --> LJ["Ders JSON<br/>yazı, görsel, metin"]
    LJ --> ENG["Ders motoru<br/>tarayıcıda canlı render<br/>TTS + avatar"]
    ENG --> POST["Son test<br/>kısa, kavrama bağlı"]
    TG -. "ders öncesinde üretilir" .-> POST
```

1. **Kaynak girişi:** Mod A'da kaynaklar kullanıcıdan alınır. Mod B'de yalnızca konu alınır ve agent web'de araştırma yapar.
2. **Kaynak indeksi:** Kaynaklar parçalanır ve RAG için indekslenir.
3. **Kavram haritası:** Kavramlar ve aralarındaki ön koşul ilişkileri çıkarılır.
4. **Test üretimi:** Ön test ve son test birlikte üretilir. Her soru kavramlara bağlıdır.
5. **Tanıma testi:** Öğrenci sisteme ilk girişinde bir kez yapar. Yaş ve hobiler gibi bilgilerden genel bir profil çıkarılır.
6. **Ön test:** Öğrenci 5 dakikada çözülebilecek çoktan seçmeli testi çözer.
7. **Ders planlama:** Kavram haritası, kaynaklar, ön test sonucu ve profil birleştirilir. Hangi kavramın ne kadar detaylı anlatılacağına ve hangi örneklerin kullanılacağına karar verilir.
8. **Ders JSON'u:** Ekran yazıları, resimler, animasyonlar ve seslendirme metni bu JSON'da tanımlanır. Her kavram ayrı bir segmenttir ve uzunluğu ön teste göre belirlenmiştir.
9. **Ders motoru:** JSON tarayıcıda canlı olarak render edilir. Avatar TTS ile senkron konuşur.
10. **Son test:** Ders bitince kısa son test uygulanır ve ön testle kavram bazında karşılaştırılır.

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

### 2. Kavram haritası servisi (Ali'nin modülünün bizdeki karşılığı)

- Kaynaklardan kavramları çıkarır ve kavramlar arasındaki ön koşul ilişkilerini kurar.
- Her kavram için kısa tanım, zorluk seviyesi ve kaynak referansları tutulur.
- Ayrı bir servis olarak yazılır: girdisi kaynak indeksi, çıktısı `ConceptMap` JSON'u. Ali'nin modülü aynı çıktıyı verirse doğrudan yerine geçebilir.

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

### 4. Ön test ve son test (ders öncesinde birlikte üretilir)

- İkisi de **ders başlamadan, aynı anda** ve kavram haritasından üretilir.
- Her soru bir veya birkaç kavrama bağlıdır (`concept_ids`). Böylece sonuçlar kavram bazında okunabilir.
- **Ön test:** Sabit bir soru sayısı yoktur. LLM'den yalnızca 5 dakikada çözülebilecek, temel düzeyde çoktan seçmeli sorular hazırlaması istenir. LLM her soru için tahmini çözüm süresini de verir; toplamın 5 dakikayı aşmadığı kod tarafında kontrol edilir. Testin amacı, hangi kavramların bilindiğini tespit etmektir.
- **Son test:** Aynı yaklaşımla kısa, çoktan seçmeli bir test olarak hazırlanır. Dersin sonunda öğrenmenin gerçekleşip gerçekleşmediğini ölçer.
- Ön ve son test aynı kavramları ölçmeli ama aynı soruları içermemeli (paralel formlar). Böylece öğrenme kazanımı kavram bazında karşılaştırılabilir.

### 5. Ders planlama (kişiye özel)

- Girdiler: kavram haritası, kaynaklar, ön test sonucu ve genel profil.
- Hangi kavramın anlatılacağına, hangisinin atlanacağına ve her birinin ne kadar detaylı anlatılacağına karar verir. Bilinmeyen bir kavramın ön koşulları da biliniyor mu diye kontrol edilir.
- Örnekler, profildeki ilgi alanlarına göre seçilir. Anlatımın tonu ve hızı da profile göre ayarlanır.
- Seçilen her kavram için **tek bir segment** üretir. Segmentin uzunluğu ve derinliği ön test sonucuna göre belirlenir:
    - Ön testte bilinen kavram: kısa bir hatırlatma ya da hiç anlatılmaz.
    - Kısmen bilinen kavram: standart uzunlukta anlatım.
    - Bilinmeyen kavram: daha uzun ve detaylı anlatım, gerekirse ek örnek. Ön koşulları da bilinmiyorsa önce onlar anlatılır.
- Varyant üretilmez. Ders başından öğrenciye özel olduğu için her segment yalnızca uygun uzunlukta üretilir.
- Çıktısı ders JSON'udur (şema için Veri şemaları bölümüne bakın).

### 6. Ders motoru (tarayıcıda canlı render)

- Girdisi yalnızca ders JSON'udur. Video dosyası üretilmez: motor bir web uygulamasıdır ve JSON'daki sahneleri tarayıcıda canlı olarak oynatır.
- Ekran yazılarını, resimleri, GIF ve animasyonları ve örnekleri sahnelere yerleştirir. Animasyonlar HTML/CSS, SVG veya Canvas ile çizilir.
- Seslendirme ders hazırlanırken önceden üretilir: her sahne için TTS sesi ve kelime zamanlamaları. Motor sesi ve ekrandaki öğeleri bu zamanlamalara göre senkronize eder.
- Layout'u belirler ve öğelerin çakışıp çakışmadığını kontrol eder. Avatar alanı sağ alt köşede sabit olarak ayrılır.
- Ders, kavram başına segmentler halinde oynatılır; tek parça bir ders yoktur. Her segment bir kavrama karşılık gelir ve tek sürümdür.
- Motor segmentleri sırayla oynatır. Canlı render ve segment yapısı sayesinde, ileride ders sırasında bir segment eklemek veya çıkarmak için yeniden video üretmek gerekmez.

### 7. Avatar

- İlk aşamada **tek avatar** olacak. Şemada `avatar_id` alanı baştan bulunur; sonraki aşamalarda öğrenci farklı avatarlar seçebilecek.
- Avatarın çizimi: 2D karakter, tarayıcıda SVG veya sprite olarak çizilir.
- TTS ile doğrudan birlikte çalışır: konuşma efekti ve sesle senkron ağız hareketi. Ağız hareketi için TTS'in verdiği viseme veya kelime zamanlamaları kullanılır; bunlar yoksa ses seviyesine göre basit bir ağız animasyonu yapılır.
- Karakteri yansıtmalı ve ses tonu karaktere uygun olmalı.
- Ekranın sağ alt köşesinde yer alır.

### 8. Ortak altyapı: çok dillilik ve model katmanı

- **Çok dillilik:** İlk sürüm Türkçe, ama sisteme dil gömülmeyecek.
    - Bütün şemalarda `language` alanı bulunur.
    - LLM prompt'ları dil bazında ayrı şablon dosyalarında tutulur (`prompts/tr/`, sonra `prompts/en/`).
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
┌────────┐  ┌─────────┐  ┌──────────┐  ┌─────────┐  ┌─────────┐  ┌─────────┐      ┌──────────────────────┐
│ ingest │→ │concepts │→ │assessment│→ │ planner │→ │ writer  │→ │  media  │ ──→  │ frontend: test       │
│ Mod A/B│  │kavram   │  │ön/son    │  │karar    │  │metin    │  │TTS,     │      │ ekranları, ders      │
└────────┘  │haritası │  │test      │  │verir    │  │yazar    │  │görsel   │      │ motoru, avatar       │
            └─────────┘  └──────────┘  └─────────┘  └─────────┘  └─────────┘      └──────────────────────┘
                                profile ──┘      ↑ ön test sonucu
```

- **Her aşama bağımsızdır: JSON girer, JSON çıkar.** Bir pipeline çalıştırıcısı (runner) aşamaları sırayla çağırır ve her çıktıyı `runs/<lesson_id>/` altına yazar (`01_sources.json`, `02_concepts.json` …). Bu sayede:
    - Tek bir aşama değiştiğinde öncekiler yeniden çalıştırılmaz, API maliyeti boşa gitmez.
    - Her ara çıktı dosyada durduğu için hata ayıklamak kolaylaşır.
    - Ali'nin modülü geldiğinde `concepts` aşamasının yerine takılır; başka hiçbir şey değişmez.
- **Planlayıcı ikiye bölünür:**
    - `planner` yalnızca karar verir: hangi kavramlar, hangi sırayla, hangi derinlikte, hangi hedef sürede, hangi ilgi alanından örnek. Çıktısı küçük bir `LessonPlan` JSON'udur.
    - `writer` her segment için seslendirme metnini, ekran yazılarını ve görsel tariflerini yazar. Segmentler birbirinden bağımsız olduğu için paralel üretilebilir.
    - Böylece kavram seçiminin doğruluğu metin kalitesinden ayrı test edilebilir. 2. dönemde ders sırasında yeni bir segment gerekirse `writer` ve `media` tek segment için çağrılabilir.
- **Ders JSON'u iki aşamalıdır:**
    - `Lesson` (`writer` çıktısı): Yalnızca metin ve tarifler içerir: "şu görsel çizilecek", "şu metin seslendirilecek".
    - `BuiltLesson` (`media` çıktısı): Aynı JSON'a ses dosyaları, kelime/viseme zamanlamaları ve görsel URL'leri eklenmiş halidir. Motorun girdisi budur.
    - Böylece Öğrenci 1 medya işiyle uğraşmaz. Öğrenci 2 de elle yazılmış örnek JSON'larla baştan çalışabilir.
- **Frontend tek bir web uygulamasıdır** ve üç ana bileşenden oluşur:
    - `TestRunner`: tanıma testi, ön test ve son test ekranları
    - `LessonPlayer`: segmentleri ve sahneleri oynatır, layout ve çakışma kontrolü burada yapılır
    - `Avatar`: sesi ve zamanlamaları alıp ağız animasyonunu çizer

  Frontend backend ile yalnızca `api/` üzerinden konuşur.

### Neden tek repo

- **Şema iki tarafı bağlar.** Pydantic modeli, ondan üretilen TypeScript tipleri ve motor kodu aynı commit'te değişmelidir. Ayrı repolarda bu senkron sürekli bozulur.
- **Ekip iki kişi.** Ayrı repoların faydası (ayrı ekipler, ayrı sürüm takvimleri) bizde yok. Ayrı repolar sadece ek yük getirir.
- **Uçtan uca çalıştırmak kolaydır.** Tek clone ve tek komutla bütün sistem ayağa kalkar. Bu, demo ve kullanıcı denemesi için önemli.
- **Bir özellik tek PR olur.** Örneğin planlayıcıyı, şemayı ve motoru birlikte değiştiren bir özellik tek PR'da incelenir.
- Ali'nin servisi ayrı repoda kalabilir. Onunla aradaki bağ sadece `ConceptMap` JSON'udur.

### Klasör yapısı

```
llm-adaptive-education/
├── backend/                     # Python (uv), FastAPI
│   ├── schemas/                 # Pydantic modelleri — tek doğruluk kaynağı
│   ├── models/                  # LLMClient, TTSClient, ImageClient (API / açık kaynak)
│   ├── prompts/
│   │   └── tr/                  # dil bazında prompt şablonları
│   ├── pipeline/
│   │   ├── runner.py            # aşamaları sırayla çalıştırır, runs/ altına yazar
│   │   ├── ingest/              # Mod A / Mod B, RAG indeksi
│   │   ├── concepts/            # kavram haritası servisi (Ali'nin modülüyle değiştirilebilir)
│   │   ├── assessment/          # ön ve son test üretimi
│   │   ├── profile/             # tanıma testi tanımı ve LearnerProfile
│   │   ├── planner/             # karar: kavramlar, sıra, derinlik, süre
│   │   ├── writer/              # segment metinleri ve görsel tarifleri
│   │   └── media/               # TTS, zamanlamalar, görseller → BuiltLesson
│   ├── api/                     # FastAPI uç noktaları
│   └── tests/
├── frontend/                    # TypeScript (Vite + React)
│   └── src/
│       ├── types/generated/     # şemadan otomatik üretilen tipler, elle düzenlenmez
│       ├── components/
│       │   ├── TestRunner/
│       │   ├── LessonPlayer/
│       │   └── Avatar/
│       └── i18n/
│           └── tr.json
├── shared/
│   ├── json-schema/             # Pydantic'ten üretilen JSON Schema dosyaları
│   └── examples/                # elle yazılmış örnek Lesson / BuiltLesson JSON'ları
├── runs/                        # pipeline ara çıktıları (git'e girmez)
├── docs/
│   └── proje_a_sistem_tasarimi.md
├── docker-compose.yml
└── Makefile                     # make schemas, make dev, make test
```

### Repo kuralları

- **Şema akışı tek yönlüdür:** `make schemas` komutu Pydantic modellerinden `shared/json-schema/` dosyalarını, onlardan da `frontend/src/types/generated/` tiplerini üretir. CI'da bu komut çalıştırılır; üretilen dosyalar commit edilenle aynı değilse build kırılır.
- **`shared/examples/` ikimizin buluşma noktasıdır:** Öğrenci 2 bu örneklerle motoru geliştirir, Öğrenci 1'in pipeline'ını beklemez. Öğrenci 1 de çıktısını bu örneklerle karşılaştırır.
- **Sahiplik `CODEOWNERS` ile tanımlanır:**
    - `backend/pipeline/` (`media/` hariç): Öğrenci 1
    - `backend/pipeline/media/` ve `frontend/`: Öğrenci 2
    - `backend/schemas/`, `backend/models/` ve `backend/api/`: ikimizin onayı gerekir
- **Gizli bilgiler:** API anahtarları `.env` dosyasında tutulur ve repoya girmez. Repoda yalnızca örnek bir `.env.example` bulunur.

## Veri şemaları

Ders JSON'u (`Lesson` / `BuiltLesson`), üretim hattı ile ders motoru arasındaki tek sözleşmedir. Diğer şemalar da modüllerin birbirinden bağımsız geliştirilebilmesi için gerekli.

| Şema | Üreten | Kullanan | İçerik |
| --- | --- | --- | --- |
| `SourceIndex` | Kaynak alma | Kavram servisi, test üretimi, planlayıcı | Mod (A/B), `strict_sources`, kaynak listesi (URL veya dosya, erişim tarihi), parçalar, kaynak izi |
| `ConceptMap` | Kavram servisi | Testler, planlayıcı | Kavramlar (id, ad, tanım, zorluk, kaynak ref.), ön koşul kenarları |
| `LearnerProfile` | Tanıma testi | Planlayıcı | Rumuz, yaş aralığı, eğitim, alan, ilgi alanları, öğrenme tercihi, ton, hız, dil |
| `Assessment` | Test üretimi | Test arayüzü, planlayıcı | Tür (ön/son), çoktan seçmeli sorular, doğru cevap, `concept_ids`, soru başına tahmini süre |
| `AssessmentResult` | Test arayüzü | Planlayıcı, analiz | Cevaplar, süreler, kavram bazında skor |
| `LessonPlan` | `planner` | `writer` | Seçilen kavramlar, sıra, derinlik, hedef süre, örnek temaları |
| `Lesson` | `writer` | `media` | Aşağıdaki alanlar (ses ve görsel henüz yok, sadece metin ve tarifler) |
| `BuiltLesson` | `media` | Ders motoru | `Lesson` + ses dosyaları, kelime/viseme zamanlamaları, görsel URL'leri |

`Lesson` içinde bulunması gerekenler:

- **Üst bilgi:** `lesson_id`, konu, `language`, `learner_id`, `avatar_id`, kaynak modu, bağlı ön test ve son test id'leri
- **Segmentler:** Her biri bir kavrama bağlıdır (`concept_id`) ve sıralıdır. Her segmentte şunlar bulunur:
    - derinlik seviyesi (örneğin kısa hatırlatma, standart, detaylı)
    - **sahneler** listesi
- **Her sahnede:**
    - `narration`: seslendirilecek metin (TTS ve avatar bunu kullanır)
    - `audio`: üretilen TTS sesinin referansı ve kelime/viseme zamanlamaları (`media` aşamasında doldurulur, yalnızca `BuiltLesson`'da bulunur)
    - `on_screen_text`: ekranda çıkacak yazılar (başlık, maddeler)
    - `visuals`: resim, GIF ve animasyon öğeleri. Her biri için türü, üretim ipucu (prompt) veya kaynak, ekrandaki yeri ve zamanlaması tutulur.
    - `example`: varsa örnek ve hangi ilgi alanına dayandığı
    - `avatar`: görünür mü, duygu veya ton ipucu
    - `source_refs`: içeriğin dayandığı kaynak parçaları; dış bilgiden geliyorsa işaretli
- **Segment uzunluğu:** Her segmentte ön teste göre seçilen derinlik (`depth`) ve hedef süre (`target_duration_sec`) bulunur. Varyant alanı yoktur; her segment tek sürümdür.

Şemalar Pydantic modeli olarak yazılmalı ve bunlardan JSON Schema üretilmeli. LLM çıktısı bu şemaya göre doğrulanır. Tarayıcıdaki motor da aynı JSON Schema'yı kullanır (örneğin TypeScript tiplerini bu şemadan üreterek).

## Roadmap (1. dönem)

Dönem 14 hafta, 12 Ekim 2026 ile 17 Ocak 2027 arası olarak planlandı. Planı belirleyen kural şu: önce sade bir uçtan uca akış çalışacak, görsel zenginlik ve avatar ondan sonra eklenecek. Böylece dönem sonunda en kötü ihtimalle avatarsız ama çalışan bir MVP elimizde olur.

```mermaid
gantt
    title Proje A, 1. dönem
    dateFormat YYYY-MM-DD
    axisFormat %d %b
    section Birlikte
    Faz 0 · Hazırlık ve şemalar          :f0, 2026-10-12, 14d
    Faz 4 · Entegrasyon ve deneme        :f4, 2027-01-04, 14d
    section Öğrenci 1
    Kaynak, kavram haritası, testler     :a1, 2026-10-26, 28d
    Planlayıcı ve araştırma agent'ı      :a2, 2026-11-23, 21d
    Kalite, doğrulama, model karşılaştırma :a3, 2026-12-14, 21d
    section Öğrenci 2
    Tarayıcı motoru v0 (sahne + TTS)     :b1, 2026-10-26, 28d
    Görseller, segmentler, test ekranı   :b2, 2026-11-23, 21d
    Animasyon ve avatar                  :b3, 2026-12-14, 21d
    section Kilometre taşları
    KT1 · Modüller ayrı ayrı çalışıyor   :milestone, m1, 2026-11-22, 0d
    KT2 · Uçtan uca iskelet              :milestone, m2, 2026-12-13, 0d
    KT3 · Zengin ders + avatar           :milestone, m3, 2027-01-03, 0d
    KT4 · MVP ve kullanıcı denemesi      :milestone, m4, 2027-01-17, 0d
```

### Faz 0 — Hazırlık ve şemalar (Hafta 1–2, 12–25 Ekim)

Birlikte:

- Demo engine'i incele, alınacak fikirleri listele.
- Pydantic şemalarının ilk sürümünü yaz: `SourceIndex`, `ConceptMap`, `LearnerProfile`, `Assessment`, `AssessmentResult`, `Lesson`.
- Elle hazırlanmış 1–2 örnek `Lesson` JSON'u oluştur. Ders motoru bunlarla geliştirilecek.
- Repo iskeletini kur; model katmanını (`LLMClient`, `TTSClient`, `ImageClient`) ve i18n yapısını baştan koy.
- İlk kullanılacak API'leri seç (LLM, Türkçe TTS, görsel üretimi) ve değerlendirilecek açık kaynak modellerin aday listesini çıkar.
- Tanıma testi taslağını gözden geçir ve son haline getir.
- Deneme konusu olarak tek bir konu seç. Bütün geliştirme bu konu üzerinden yapılacak.

### Faz 1 — Çekirdek modüller (Hafta 3–6, 26 Ekim–22 Kasım)

| Öğrenci 1 | Öğrenci 2 |
| --- | --- |
| Mod A: kaynak yükleme, parçalama, RAG indeksi, kaynak izi, `strict_sources` seçeneği | Tarayıcı motoru v0: JSON'daki sahneleri tarayıcıda oynatma, önceden üretilmiş TTS sesiyle senkron |
| Kavram haritası servisi: kavramlar, ön koşul ilişkileri, zorluk | Layout şablonları: başlık, madde, görsel alanı, sağ altta avatar için boş alan |
| Tanıma testi ve `LearnerProfile` | TTS üretim adımı: sahne başına ses ve kelime zamanlamaları |
| Ön test ve son testin birlikte üretimi: 5 dakikalık çoktan seçmeli, süre kontrolü, kavramlara bağlı | Segment bazlı oynatma: her kavram ayrı segment |

**KT1 (22 Kasım):** Gerçek bir kaynaktan kavram haritası, ön test ve son test üretiliyor. Elle yazılmış ders JSON'u tarayıcıda sesli olarak oynatılıyor.

### Faz 2 — Kişiselleştirme ve ilk entegrasyon (Hafta 7–9, 23 Kasım–13 Aralık)

| Öğrenci 1 | Öğrenci 2 |
| --- | --- |
| Ders planlayıcı: kavram seçimi ve derinlik (ön test + kavram haritası) | Resim üretimi veya bulma, sahneye yerleştirme |
| İlgi alanına, tona ve hıza göre kişiselleştirme (profil) | Çakışma kontrolü: yazı, görsel ve avatar alanı üst üste binmesin |
| `Lesson` JSON üretimi ve şemaya göre doğrulama | Tanıma testi, ön test ve son test ekranları, sonuçların kaydı |
| Segment uzunluğunu ve derinliğini ön test sonucuna göre belirleme | Farklı uzunluktaki segmentlerin layout'a ve süreye düzgün oturması |
| Mod B: konu verilince web'de araştırma yapan agent | Planlayıcının ürettiği JSON ile motoru birleştirme |

**KT2 (13 Aralık):** Uçtan uca iskelet çalışıyor: konu veya kaynak → kavram haritası → ön test → kişiye özel ders JSON'u → tarayıcıda ders → son test. Aynı konudan iki farklı profil için iki farklı ders üretilebiliyor. Ön testte farklı sonuç alan iki öğrencinin aynı kavram için aldığı segmentlerin uzunlukları farklı.

### Faz 3 — Zenginleştirme (Hafta 10–12, 14 Aralık–3 Ocak)

| Öğrenci 1 | Öğrenci 2 |
| --- | --- |
| Kaynak izi ve halüsinasyon kontrolü; dış bilgi işaretlemesi | GIF ve basit animasyonlar (geçişler, vurgular, adım adım çizim) |
| Kavram haritası için küçük bir elle doğrulama seti | Avatar v1: 2D çizim, TTS ile senkron ağız hareketi, sağ alt köşe |
| Test sorularının kalitesi: zorluk, çeldiriciler, 5 dakika sınırı | Karaktere uygun ses tonu seçimi |
| API ve açık kaynak model karşılaştırması (kalite, maliyet, süre) | Ders hazırlama süresini ve maliyetini, tarayıcı performansını ölçme |

**KT3 (3 Ocak):** Ders görsellerle, animasyonlarla ve avatarla oynatılıyor. Avatar yetişmezse fallback olarak statik karakter görseli kullanılır.

Not: Bu faz yılbaşına denk geliyor, iş yükü buna göre hafif tutulabilir.

### Faz 4 — Entegrasyon ve kullanıcı denemesi (Hafta 13–14, 4–17 Ocak)

Birlikte:

- Hata düzeltme ve uçtan uca stabilite.
- 5–10 arkadaşla kullanılabilirlik denemesi: tanıma testi → ön test → ders → son test → kısa anket.
- Demo ve dönem sonu raporu.
- 2. dönem için hazırlık: segment yapısının ve oynatma loglarının gerçek zamanlı adaptasyona uygun olduğunu kontrol et.

**KT4 (17 Ocak):** Hocanın istediği MVP hazır: verilen profil ve kaynak için kişiselleştirilmiş ders üretilip tarayıcıda oynatılıyor.

### Kilometre taşları

| Tarih | Kilometre taşı | Kontrol |
| --- | --- | --- |
| 25 Ekim | Şemalar v1 | İki taraf aynı şemayı kullanıyor, örnek JSON hazır |
| 22 Kasım | KT1 · Modüller ayrı ayrı çalışıyor | Kavram haritası ve testler üretiliyor; JSON tarayıcıda sesli oynuyor |
| 13 Aralık | KT2 · Uçtan uca iskelet | Konudan son teste kadar tek akış; iki profil için iki farklı ders; segment uzunlukları ön teste göre değişiyor |
| 3 Ocak | KT3 · Zengin ders + avatar | Görseller, animasyon ve avatar derste |
| 17 Ocak | KT4 · MVP ve kullanıcı denemesi | 5–10 kişilik deneme yapıldı, geri bildirim toplandı |

### İş bölümü

| Kişi | Sorumluluk |
| --- | --- |
| Öğrenci 1 | Kaynak alma ve araştırma agent'ı, kavram haritası servisi, tanıma testi içeriği, ön ve son test üretimi, ders planlayıcı, model karşılaştırması |
| Öğrenci 2 | Tarayıcı ders motoru, layout ve çakışma kontrolü, resim, GIF ve animasyon, TTS üretim adımı, avatar, test ekranları |
| Birlikte | Şemalar, model katmanı ve i18n altyapısı, demo engine incelemesi, entegrasyon, dönem sonu kullanılabilirlik denemesi |

## Kalan açık sorular

- **API bütçesi:** Kullanılabilecek aylık bir bütçe var mı? Model seçimini ve açık kaynak modellere ne kadar ağırlık verileceğini etkiler.
- **Türkçe TTS:** Hangi sağlayıcı hem iyi Türkçe ses hem de avatar için kelime veya viseme zamanlaması veriyor? Faz 0'da kısa bir deneme ile seçilmeli.
- **Varyantsız segment kararı:** Hocanın mailinde her segmentin 2–3 varyantla (standart, basitleştirilmiş, ekstra örnek) hazırlanması isteniyordu ve 2. dönemdeki gerçek zamanlı adaptasyon buna dayanıyordu. Biz varyant yerine ön teste göre tek uzunlukta segment üretmeyi seçtik. Bu karar toplantıda hocaya anlatılmalı. Ayrıca 2. dönemde öğrenci ders sırasında zorlanırsa ne yapılacağı konuşulmalı: yeni segment anında mı üretilecek, yoksa başka bir yöntem mi kullanılacak?
- **Kişisel veri:** Tanıma testi ve test sonuçları nerede, ne kadar süre saklanacak? Pilot çalışmada kullanılacaksa etik kurul gerekebilir.

## Sonraki adımlar

- [ ] Öğrenci 1 ve Öğrenci 2 rollerini netleştir
- [ ] Demo engine'i incele ve alınacak fikirleri listele (sahne yapısı, oynatma yöntemi, eksikler)
- [ ] Pydantic şemalarının ilk sürümünü yaz: `SourceIndex`, `ConceptMap`, `LearnerProfile`, `Assessment`, `AssessmentResult`, `Lesson`
- [ ] Elle hazırlanmış örnek bir `Lesson` JSON'u oluştur. Böylece ders motoru planlayıcıyı beklemeden geliştirilebilir.
- [ ] Repo iskeletini Mimari ve repo yapısı bölümündeki klasör yapısına göre kur; `make schemas` akışını ve `CODEOWNERS` dosyasını ekle
- [ ] Tanıma testi taslağını gözden geçir
- [ ] Türkçe TTS sağlayıcılarını kısa bir denemeyle karşılaştır
- [ ] Tek bir konu üzerinden sade uçtan uca akışı çalıştır: kaynak → kavram haritası → ön test → ders JSON → tarayıcıda sesli ders
- [ ] Kararları ve roadmap'i iki haftalık Perşembe toplantısında Yekta Hoca ile paylaş
