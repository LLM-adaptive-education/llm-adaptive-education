# Senaryo (Agent 2): alibaba__qwen4-max

## seg_00 · tema: —

Giriş: Takım otobüsü aniden fren yaptığında neden hepimiz öne doğru savruluruz?

- **concept** (45 sn): Eylemsizliği sezgiden tanıma taşıyıp ön testteki 'kuvvet' karışıklığını düzeltmek.
    - Net kuvvet sıfırsa hız değişmez: duran durur, hareketli sabit hızla düz gider
    - Bu korunma eğiliminin adı eylemsizliktir; eylemsizlik bir kuvvet değildir
    - Ön test hatası: 'durmayı/hareketi sürdürme eğilimi' kuvvet değil eylemsizliktir
    - Kuvvet durumu değiştiren etkidir, eylemsizlik durumu koruma eğilimidir
    - _örnek:_ Buz gibi kaygan zeminde itilip bırakılan topun sabit hızla dümdüz gitmeye devam etmesi.
    - _görsel:_ Yan yana iki kutu: solda 'net kuvvet = 0 → hız aynı', sağda 'eylemsizlik ≠ kuvvet' uyarısı.
- **worked_example** (45 sn): Kütlenin eylemsizliğin ölçüsü olduğunu sayılarla adım adım göstermek.
    - Adım 1: Aynı net kuvveti 2 kg ve 6 kg cisimlere uygula
    - Adım 2: Büyük kütleli cismin hızı daha az değişir
    - Sonuç: Kütle büyüdükçe hareket durumunu değiştirmek zorlaşır
    - Kütle, eylemsizliğin ölçüsüdür
    - _örnek:_ Aynı 6 N'lük itişle 2 kg ve 6 kg cisimlerin hız değişimini karşılaştırma (3 m/s² ve 1 m/s²).
- **concept** (40 sn): Eylemsizliğin günlük hayattaki karşılıklarını ve güvenlik sistemlerinin işlevini açıklamak.
    - Motorları kapatılan yük gemisi bir süre daha yol alır
    - Ani frende yolcu öne savrulur: yolcu eski hızını korumaya çalışır
    - Emniyet kemeri ileri hareketi durduran kuvveti sağlar
    - Hava yastığı kuvveti geniş alana yayar, durma süresini uzatıp ivmeyi azaltır
    - _örnek:_ Servis aracı fren yapınca öğrencilerin öne savrulması ve kemerin devreye girmesi.

Geçiş: Peki net kuvvet sıfır değilse hareket nasıl değişir; onu ikinci yasada adım adım göreceğiz.

## seg_01 · tema: futbol

Giriş: Aynı şutla hafif bir top füzeye dönerken ağır bir top zar zor kımıldar; farkı tek formül açıklıyor.

- **concept** (50 sn): Temel yasanın mantığını ve F_net = m·a bağıntısını futboldan sezgiyle kurmak.
    - Net kuvvet varsa cisim ivmeli hareket yapar: hızlanır, yavaşlar veya yön değiştirir
    - F_net = m·a; buradaki kuvvet tüm kuvvetlerin bileşkesidir
    - Eylemsizlik yasası bu formülün F_net = 0 özel hâlidir
    - İvme net kuvvetle doğru, kütleyle ters orantılıdır
    - _örnek:_ Aynı şut gücüyle futbol topunun ve ağır antrenman topunun farklı hızlanması.
    - _görsel:_ Topa gelen okların bileşkesinden çıkan tek F_net oku ve aynı yönde ivme oku.
- **worked_example** (55 sn): F_net = m·a ile ivme hesabını adım adım çözmek.
    - Adım 1: Verilenleri yaz (m = 0,5 kg, uygulanan kuvvet 12 N, zıt yönlü direnç 2 N)
    - Adım 2: Net kuvveti bul: 12 − 2 = 10 N
    - Adım 3: a = F_net/m = 10/0,5 = 20 m/s²
    - Adım 4: İvmenin yönü net kuvvetle aynıdır
    - _örnek:_ 0,5 kg'lık futbol topuna 12 N şut, hava direnci 2 N; ivme 20 m/s².
- **concept** (40 sn): SI birimlerini ve kuvvet-ivme yön ilişkisini netleştirip ön testteki yön hatasını düzeltmek.
    - Kütle kg, ivme m/s², kuvvet N; 1 N = 1 kg·m/s²
    - Kuvvet ve ivme vektöreldir ve her zaman aynı yönlüdür
    - Ön test hatası: 'net kuvvet ve ivme zıt yönlüdür' yanlıştır
    - 'İvme net kuvvetle doğru orantılıdır' ifadesi doğrudur
    - _örnek:_ Kaleye doğru 10 N net kuvvet alan topun ivmesinin de kaleye doğru olması.
- **worked_example** (55 sn): Net kuvvet-ivme grafiğinin eğiminin kütle olduğunu örnek üzerinden göstermek.
    - Grafik orijinden geçen doğrudur: F_net arttıkça a artar
    - Eğim = tanα = F/a = m
    - Adım adım: (a = 2 m/s², F = 8 N) noktasından m = 8/2 = 4 kg
    - Ön test hatası: eğim hızı değil kütleyi verir
    - _örnek:_ F–a grafiğinde 2 m/s²'de 8 N okunan doğrunun eğiminden 4 kg kütlesinin bulunması.
- **summary** (25 sn): İkinci yasanın formül, oran, birim ve grafik çıktılarını tek ekranda toplamak.
    - F_net = m·a; ivme kuvvetle doğru, kütleyle ters orantılı
    - Kuvvet ve ivme aynı yönlü
    - F–a grafiğinin eğimi kütle
    - Sık hata: yönleri zıt sanmak ve eğimi hız sanmak

Geçiş: Şimdi bu kuvvetleri kimin kime uyguladığına, yani etki-tepki çiftlerine bakalım.

## seg_02 · tema: —

Giriş: Duvara ittiğinde elin neden acır; duvar sana da mı itiyor?

- **concept** (45 sn): Etki-tepki çiftinin eşit büyüklük, zıt yön ve farklı cisim özelliklerini tanımlamak.
    - A, B'ye kuvvet uyguluyorsa B de A'ya eşit büyüklükte zıt kuvvet uygular
    - F_etki = −F_tepki; kuvvetler daima çiftler hâlinde doğar
    - İki kuvvet farklı cisimler üzerindedir
    - Ön test hatası: 'aynı cisim üzerinde etki eder' yanlıştır; 'eşit büyüklükte tepki vardır' doğrudur
    - _örnek:_ Sandığı iterken sandığın ele geri doğru itmesi.
    - _görsel:_ İki ayrı cisim kutusu üzerinde eşit uzunlukta, zıt yönlü iki ok; okların farklı kutularda olduğu vurgulanır.
- **concept** (30 sn): Etki-tepki yasasını günlük ve teknolojik örneklerle somutlaştırmak.
    - Top yere vurur, yer topa tepki verip sekmesini sağlar
    - Balonun havası bir yöne çıkar, balon ters yöne gider
    - Roket ve dronlar gazı/havayı aşağı iterek yukarı hareket eder
    - _örnek:_ Şişirilmiş balonu bırakınca havanın çıkış yönünün tersine uçması.
- **worked_example** (55 sn): Etki-tepki kuvvetlerinin birbirini dengelemediğini iki cismi ayrı ayrı analiz ederek göstermek.
    - Adım 1: 3 kg sandığa 12 N itme uygula, sandığın ele tepkisi 12 N
    - Adım 2: Sadece sandığı ele al: net kuvvet 12 N, a = 4 m/s²
    - Adım 3: Tepki eli etkiler, sandığın denkleminde yer almaz
    - Farklı cisimlerdeki kuvvetler toplanmaz; Temel Yasa'daki net kuvvetle karıştırılmamalı
    - _örnek:_ Sürtünmesiz zeminde 3 kg sandığın 12 N ile itilmesi ve el-sandık kuvvet çiftinin ayrılması.

Geçiş: Bu kuvvet çiftlerini doğru çizmek, serbest cisim diyagramlarının temelidir.

## seg_03 · tema: futbol

Giriş: Antrenmanda yan yana dizilmiş iki malzeme arabasını tek ip gibi çektiğimizde ikisi birlikte nasıl hızlanır?

- **concept** (30 sn): Serbest cisim diyagramının ne olduğunu ve nasıl çizildiğini göstermek.
    - Cisim tek başına çizilir, üzerine etki eden tüm kuvvetler ok olarak gösterilir
    - Her okun yönü, uygulama noktası ve büyüklüğü belirtilir
    - Etki-tepki çiftinin hangi oku hangi cisme ait olduğu ayrı tutulur
    - Diyagram, net kuvveti görmeyi kolaylaştırır
    - _örnek:_ Sürtünmesiz zeminde iple çekilen malzeme arabasının diyagramı: ağırlık, zemin tepkisi, ip gerilmesi.
    - _görsel:_ Tek cisim kutusu üzerinde aşağı ağırlık, yukarı N, sağa doğru çekme kuvveti okları.
- **worked_example** (55 sn): İple bağlı iki cisimli sistemde ivmeyi adım adım hesaplayıp ön test hatasını düzeltmek.
    - Adım 1: Sistemi tek cisim gibi al, m_toplam = 2 + 3 = 5 kg
    - Adım 2: Net dış kuvvet 15 N, iç ip gerilmeleri birbirini götürür
    - Adım 3: a = 15/5 = 3 m/s²
    - Ön test hatası: kuvveti yalnızca 3 kg'a bölmek; ortak ivmede toplam kütle kullanılır
    - _örnek:_ Sürtünmesiz sahada iple bağlı 2 kg ve 3 kg malzeme arabalarına 15 N uygulanması.
- **concept** (30 sn): İvmenin hızın kendisini değil değişimini belirlediğini ayırt ettirmek.
    - İvme ile hız aynı yöndeyse cisim hızlanır
    - Zıt yöndeyse cisim yavaşlar
    - İvmenin yönü hızın yönünü söylemez
    - Temel yasa ivmeyi verir, hızın değerini doğrudan vermez
    - _örnek:_ Kaleye giden topa ters yönlü net kuvvet etki ederse top yavaşlar ama bir süre aynı yöne gitmeye devam eder.

Geçiş: Gerçek zeminde bu hesaba bir kuvvet daha eklenir: sürtünme.

## seg_04 · tema: —

Giriş: Islak sahada neden kayarız da kuru çimde aynı hareketle sağlam basarız?

- **concept** (30 sn): Sürtünme kuvvetinin kaynağını ve yönünü tanıtmak.
    - Temas eden iki yüzey arasındaki etkileşimden doğar
    - Harekete veya hareket etme eğilimine daima zıt yöndedir
    - Yatay düzlemde hareket yönünün tersine bakar
    - Temel yasa denklemlerinde bir kuvvet terimi olarak yer alır
    - _örnek:_ Zeminde kayan bir sandığın yavaşlayıp durması.
    - _görsel:_ Sağa hareket oku, sola sürtünme oku ve temas yüzeyinin yakınlaştırılmış pürüzlü çizimi.
- **worked_example** (50 sn): F_s = k·N bağıntısıyla sürtünme kuvvetini ve ivmeyi adım adım hesaplamak.
    - Adım 1: Yatay zeminde N = mg = 4 × 10 = 40 N
    - Adım 2: F_s = k·N = 0,2 × 40 = 8 N
    - Adım 3: 20 N itmeye karşı net kuvvet 20 − 8 = 12 N
    - Adım 4: a = 12/4 = 3 m/s² (g = 10 m/s² alındı)
    - _örnek:_ k = 0,2 olan zeminde 4 kg sandığın 20 N ile itilmesi.
- **worked_example** (55 sn): Statik ve kinetik sürtünmeyi eşik değeri üzerinden ayırıp katsayı hatasını düzeltmek.
    - Durgun cisimde sürtünme, itmeye eşit ve zıt; en fazla F_smax = k_s·N olabilir
    - Hareket başlayınca F_s = k_k·N ile genellikle sabit kalır
    - Genellikle k_s > k_k; ön testte seçilen k_s < k_k yanlıştır
    - Sayısal kontrol: N = 50 N, k_s = 0,4 → eşik 20 N; k_k = 0,2 → hareket hâlinde 10 N
    - _örnek:_ Ağır bir dolabı önce güçlükle yerinden oynatıp sonra daha kolay itmeye devam etmek.
- **worked_example** (55 sn): Özel sürtünme düzeneklerinde N'nin nasıl bulunduğunu ve sistem sınırını göstermek.
    - Duvara bastırılan cisimde N, uygulanan yatay F'ye eşittir
    - Adım adım: F = 30 N, k = 0,5 → F_s = 15 N; ağırlık 10 N ise cisim düşmez
    - Üst üste cisimlerde üsttekini taşıyan kuvvet aradaki sürtünmedir
    - Birlikte hareketin maksimum ivmesini bu sürtünme belirler; sistem için F_net = m_toplam·a kullanılır
    - _örnek:_ Düşey duvara 30 N ile bastırılan 1 kg cisim ve üst üste konmuş iki kutunun birlikte hızlanması.

Geçiş: Son olarak bu kuvvet analizlerini ivmeli araç ve asansör gibi özel durumlara uygulayacağız.

## seg_05 · tema: futbol

Giriş: Takım otobüsü hızlanınca asılı tutacaklar geriye sallanır, stadyum asansöründe ise baskül farklı değer gösterir; ikisi de aynı yasaların işi.

- **worked_example** (55 sn): İvmeli araçta asılı cismin sapmasını tanθ = a/g ile çözüp ön testteki 'net kuvvet yok' hatasını düzeltmek.
    - Adım 1: Asılı cisme ip gerilmesi ve ağırlık etki eder; bileşkeleri sıfır değildir
    - Adım 2: Yatay bileşen ivmeyi verir, düşey bileşen ağırlığı dengeler → tanθ = a/g
    - Adım 3: a = 5 m/s², g = 10 m/s² ise tanθ = 0,5
    - Araç hızlanırken cisim geriye, yavaşlarken ileri sapar; sapma ivmenin tersinedir
    - _örnek:_ Hızlanan takım otobüsünün tavanına asılı forma/tutacak, a = 5 m/s² için sapma açısı.
    - _görsel:_ Otobüs içinde düşeyle θ açısı yapan ip, üzerinde T ve mg okları ile yatay net kuvvet oku.
- **worked_example** (50 sn): Asansörde görünür ağırlığın ivmenin yönüne göre değişimini sayısal örnekle göstermek ve sabit hız hatasını düzeltmek.
    - İvme yukarı yönlüyse T = mg + ma (yukarı hızlanan veya aşağı yavaşlayan)
    - İvme aşağı yönlüyse T = mg − ma; ivme sıfırsa T = mg
    - Adım adım: 0,5 kg su kabı 6 N ölçülüyorsa 6 = 5 + 0,5a → a = 2 m/s² yukarı
    - Ön test hatası: sabit hız ivme vermez, ölçüm değişmez; artış için yukarı yönde hızlanma gerekir
    - _örnek:_ Stadyum asansöründe basküldeki 0,5 kg su kabının 600 g gibi ölçülmesi (g = 10 m/s²).
