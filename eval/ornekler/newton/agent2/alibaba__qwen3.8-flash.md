# Senaryo (Agent 2): alibaba__qwen3.8-flash

## seg_00 · tema: —

Giriş: Bir futbol topuna kimse dokunmadığında neden kendi kendine durur ya da hareket eder? Aslında doğanın tembel bir kuralı var.

- **concept** (45 sn): Eylemsizliğin temel tanımını ve net kuvvet sıfır iken hızın değişmemesi durumunu açıklamak.
    - Net kuvvet = 0 ise hız değişmez.
    - Duruyorsa durmaya devam eder, hareket ediyorsa sabit hızla gider.
    - Ön test hatası: Bu eğilim 'Kuvvet' değil, 'Eylemsizlik'tir.
- **concept** (35 sn): Eylemsizlik ile kütle arasındaki ilişkiyi ve kütlenin eylemsizlik ölçüsü olduğunu vurgulamak.
    - Eylemsizlik, mevcut durumu koruma direncidir.
    - Kütle arttıkça eylemsizlik artar (hareketi değiştirmek zorlaşır).
    - Küçük cisim kolayca durur/hareket eder, büyük cisim zorlanır.
- **worked_example** (70 sn): Günlük hayattan örneklerle (araç freni, yük gemisi) kavramı pekiştirmek ve adım adım analiz etmek.
    - Yük gemisi motoru kapansa bile dev kütlesi nedeniyle uzun süre duramaz.
    - Araba ani fren yapınca yolcular öne savrulur (eylemsizlik).
    - Emniyet kemeri, bu eylemsizliği kontrol eden dış kuvvettir.
    - _örnek:_ Galatasaray maçında otobüsle stadyuma giderken ani fren yapan şoförün yolculara etkisi.

Geçiş: Peki bu 'tembelliği' kırmak için ne gerekir? İşte ikinci yasa tam olarak bunu anlatıyor.

## seg_01 · tema: —

Giriş: İlk yasada kuvvet yoktu. Peki kuvvet varsa ne olur? Hareket nasıl değişir?

- **concept** (40 sn): Newton'ın Temel Yasası'nın formülünü (F_net = m·a) ve anlamını tanıtmak.
    - Net kuvvet varsa ivme oluşur.
    - Formül: F_net = m · a.
    - Kuvvet artarsa ivme artar, kütle artarsa ivme azalır.
- **worked_example** (60 sn): Kütle-ivme ilişkisini sayısal bir örnekle adım adım çözmek.
    - Adım 1: Net kuvveti bul.
    - Adım 2: Kütleyi belirle.
    - Adım 3: Formülü uygula (a = F/m).
    - Ön test düzeltmesi: Kuvvet ve ivme aynı yöndedir, zıt değil.
    - _örnek:_ Boş bir araba ile dolu bir arabayı aynı itiş gücüyle harekete geçirme farkı.
- **concept** (35 sn): SI birimlerini (N, kg, m/s²) ve vektörel yönleri açıklamak.
    - Kuvvet Newton (N), Kütle kg, İvme m/s².
    - F ve a vektördür, yönleri daima aynıdır.
    - Birimlerin uyumu önemlidir.
- **worked_example** (50 sn): Net Kuvvet-İvme grafiğinin eğiminin kütleyi verdiğini grafik üzerinden göstermek.
    - Grafikte x ekseni ivme (a), y ekseni kuvvet (F).
    - Doğrunun eğimi = m (kütle).
    - Ön test düzeltmesi: Eğim hız değil, kütle verir.
    - _örnek:_ Aynı kuvvet uygulanan iki farklı kütleli cismin ivme-kuvvet grafiği karşılaştırması.
    - _görsel:_ F-a grafiğinde eğimin m olduğunu gösteren basit bir koordinat sistemi çizimi.
- **summary** (30 sn): İkinci yasanın ana noktalarını özetlemek.
    - F_net = m·a temel denklemdir.
    - İvme, kuvvetle doğru, kütleyle ters orantılıdır.
    - Grafik eğimi kütledir.
- **worked_example** (20 sn): Konuyu bütüncül olarak pekiştiren, öğrencinin ilgi alanına yönelik detaylı bir problem çözümü.
    - Soru: Bir kaleci topa müdahale ediyor.
    - Topun kütlesi ve hızındaki değişim biliniyor.
    - Ortalama kuvveti hesaplamak için F = m·(Δv/Δt) kullanılır.
    - Sonuç yorumlanır.
    - _örnek:_ Futbol topunun (0.45 kg) havadan gelirken kalecinin elinde durması sırasında oluşan ortalama kuvvetin hesaplanması.

Geçiş: Bu kuvvetler tek başına değildir; her kuvvetin bir karşılığı vardır. Üçüncü yasaya geçelim.

## seg_02 · tema: —

Giriş: Bir şeyi iterken, o şey de seni iter mi? Evet, fizik kuralları gereği mutlaka iter.

- **concept** (45 sn): Etki-Tepki yasasının tanımını ve kuvvet çiftlerinin özelliklerini açıklamak.
    - Her etkiye eşit büyüklükte, zıt yönde tepki vardır.
    - Kuvvetler farklı cisimler üzerinde etkir.
    - Ön test düzeltmesi: Etki ve tepki aynı cisimde DENGELEMEZ.
- **worked_example** (60 sn): Roket veya balon örneği üzerinden etki-tepki mekanizmasını adım adım göstermek.
    - Balon havayı aşağı üfler (Etki).
    - Hava balonu yukarı iter (Tepki).
    - Cisimler farklı olduğu için ikisi de hareket eder.
    - Sandık itme örneği ile karşılaştırma.
    - _örnek:_ Şişirilmiş bir balonun havasını bırakınca zıplaması veya roketin yakıtı aşağı püskürtüp yukarı gitmesi.
- **concept** (45 sn): Etki-tepki kuvvetlerinin bileşkesinin neden sıfır olmadığını vurgulamak.
    - Bileşke hesabı aynı cisimdeki kuvvetler içindir.
    - Farklı cisimler olduğu için birbirini götürmezler.
    - Her cisim kendi net kuvvetine göre ivmelenir.

Geçiş: Bu çift kuvvetleri anlamak, karmaşık sistemlerdeki kuvvetleri ayıklamak için şart. Diyagramlara bakalım.

## seg_03 · tema: —

Giriş: Gerçek hayatta cisimler genellikle tek başına değildir. Birbirine bağlı sistemleri nasıl çözeriz?

- **concept** (35 sn): Serbest Cisim Diyagramı (SCD) nedir ve nasıl çizilir?
    - Cismi izole et, üzerine etkiyen tüm kuvvetleri oklarla göster.
    - Uygulama noktası, yön ve büyüklük dikkat edilmeli.
    - Karmaşıklığı azaltmak için kritik araçtır.
- **worked_example** (55 sn): İple bağlı iki cisimli bir sistemde ivmeyi adım adım bulmak.
    - Adım 1: Sistemi tek parça gibi düşün (toplam kütle).
    - Adım 2: Dış kuvveti belirle.
    - Adım 3: F_net = m_toplam · a formülünü uygula.
    - Ön test düzeltmesi: 2kg + 3kg = 5kg toplam kütle, 15N / 5kg = 3 m/s².
    - _örnek:_ Yatay düzlemde ip ile bağlı K ve L cisimlerine uygulanan kuvvetin sisteme kazandırdığı ivme.
- **concept** (35 sn): İvme ile hız arasındaki farkı ve ilişkiyi netleştirmek.
    - İvme, hızın değişim oranıdır, hızın kendisi değildir.
    - İvme ve hız aynı yönde ise cisim hızlanır.
    - İvme ve hız zıt yönde ise cisim yavaşlar.

Geçiş: Sistemlerdeki en büyük engel genellikle yüzeylerin sürtünmesidir. Sürtünmeyi inceleyelim.

## seg_04 · tema: futbol

Giriş: Çim saha ile beton saha arasında futbolcunun kayma mesafesi neden farklıdır? Cevap sürtünmede gizli.

- **concept** (30 sn): Sürtünme kuvvetinin tanımı ve yönünü açıklamak.
    - Harekete veya hareket eğilimine ZIT yönde etkir.
    - Yüzeyler arasındaki mikroskobik pürüzlerden kaynaklanır.
    - Olumsuz gibi görünse de yürümek için gereklidir.
- **worked_example** (60 sn): Statik ve Kinetik sürtünme katsayılarını karşılaştırmalı bir örnekle çözmek.
    - Statik (k_s): Duran cismi harekete geçirmeye karşı koyar.
    - Kinetik (k_k): Hareket halindeki cisme karşı koyar.
    - Genellikle k_s > k_k'dir (Ön test düzeltmesi).
    - F_smax = k_s · N, F_k = k_k · N.
    - _örnek:_ Futbolcunun çim sahada dururken ayağının kaymaması (statik) vs. kayarak düşmesi (kinetik).
- **concept** (40 sn): Tepki kuvveti (N) ile ağırlık (mg) arasındaki ilişkiyi ve formülü derinleştirmek.
    - Yatay düzlemde N = mg olabilir.
    - Ancak başka dikey kuvvetler varsa N değişir.
    - Sürtünme N'ye bağlıdır, dolayısıyla dikey kuvvetlere de bağlıdır.
- **worked_example** (50 sn): Düşey duvara bastırılan veya üst üste konulan cisimlerde sürtünme analizi.
    - Duvara bastırma durumunda N, uygulanan yatay kuvvete eşittir.
    - Üst üste cisimlerde birlikte hareket sınırı sürtünme ile belirlenir.
    - Maksimum ivme = μg formülü türetilebilir.
- **summary** (30 sn): Sürtünme türlerini ve hesaplama mantığını özetlemek.
    - Sürtünme, hareketi engeller.
    - Statik > Kinetik (genelde).
    - Hesaplamada önce N bulunmalı.

Geçiş: Sürtünme sadece yatayda değil, asansör veya eğik düzlem gibi özel durumlarda da işin içine girer.

## seg_05 · tema: —

Giriş: Asansörde tartıldığınızda kilonuz değişir mi? Ya da otobüs hızlanırken geriye gitmeniz?

- **worked_example** (55 sn): İvmeli araç içindeki sarkan cismin açısını hesaplamak.
    - Cisme etkiyen kuvvetler: Yerçekimi (mg) ve Gerilme (T).
    - Yatayda ivme yaratmak için T'nin yatay bileşeni gerekir.
    - tan(θ) = a/g bağıntısı kurulur.
    - Ön test düzeltmesi: Otobüs hızlanırken cisim geriye sapar çünkü cisim eski hızını korumak ister (eylemsizlik).
    - _örnek:_ Otobüste tavana asılı bir tutacağın hızlanma sırasında yaptığı açı.
- **worked_example** (60 sn): Asansördeki görünür ağırlık değişimini senaryolarla açıklamak.
    - Yukarı hızlanma / Aşağı yavaşlama: Görünür ağırlık artar (T = m(g+a)).
    - Aşağı hızlanma / Yukarı yavaşlama: Görünür ağırlık azalır (T = m(g-a)).
    - Sabit hız / Durma: Görünür ağırlık gerçeğe eşittir (T = mg).
    - Ön test düzeltmesi: Tartının daha çok göstermesi için yukarı hızlanma gerekir.
    - _örnek:_ Asansörde baskülün üzerindeki su kabının farklı hareketlerdeki ölçümleri.

Geçiş: Bu ders sonu. Tüm yasaları birleştirerek gerçek hayat problemlerini çözebilirsiniz.
