# Senaryo (Agent 2): evren__gemma-4-31b

## seg_00 · tema: futbol

Giriş: Sahada top ayağına gelene kadar neden dümdüz gider veya neden durduğu yerde kalır?

- **concept** (50 sn): Eylemsizliği sezgisel olarak tanıtmak ve tanımını yapmak.
    - Net kuvvet sıfırsa hareket değişmez
    - Duruyorsa durmaya, hareketliyse sabit hızla gitmeye devam etme eğilimi
    - Ön test hatası: Bunun 'kuvvet' değil, bir 'özellik/eğilim' yani eylemsizlik olduğu vurgulanmalı
    - _örnek:_ Çim sahada duran bir futbol topunun, kimse vurmadığı sürece sonsuza kadar orada kalması.
    - _görsel:_ Duran bir top ve yanında 'Net Kuvvet = 0' yazısı.
- **worked_example** (60 sn): Eylemsizlik ve kütle arasındaki ilişkiyi adım adım açıklamak.
    - Kütle eylemsizliğin ölçüsüdür
    - Kütle arttıkça mevcut durumu koruma isteği artar
    - Hareket durumunu değiştirmenin zorlaşması
    - _örnek:_ Futbol topunu itmek kolaydır ama aynı boyuttaki ağır bir sağlık topunu itmek daha zordur çünkü eylemsizliği daha fazladır.
- **concept** (40 sn): Eylemsizliğin günlük hayat ve güvenlik sistemlerindeki karşılığını göstermek.
    - Ani frenleme sonrası öne savrulma
    - Yük gemilerinin motor kapansa da ilerlemesi
    - Emniyet kemeri ve hava yastığının bu savrulmayı durdurma görevi
    - _örnek:_ Otobüste ayaktayken şoför aniden frene bastığında gövdenin ileri gitmesi.

Geçiş: Peki, bu durgunluğu bozup topa hız kazandırdığımızda neler oluyor? Hadi bunu inceleyelim.

## seg_01 · tema: —

Giriş: Topa vurduğun anda onu nasıl hızlandırdığını matematiksel olarak görmeye hazır mısın?

- **concept** (50 sn): Temel yasanın tanımını ve formülünü sunmak.
    - Net kuvvet $\rightarrow$ İvmeli hareket
    - $F_{net} = m \cdot a$ formülü
    - Eylemsizliğin ($F=0$) aslında bu yasanın özel bir hali olduğu
    - _örnek:_ Boşlukta bir kutuya kuvvet uygulamak.
    - _görsel:_ $F=m\cdot a$ formülünün merkezde olduğu sade bir grafik.
- **worked_example** (60 sn): Kuvvet, kütle ve ivme arasındaki orantıları çözümlü anlatmak.
    - Kuvvet artarsa ivme artar (doğru orantı)
    - Kütle artarsa ivme azalır (ters orantı)
    - Ön test hatası: Net kuvvet ile ivmenin HER ZAMAN AYNI yönde olduğu vurgusu
    - _örnek:_ Aynı kuvvetle hem hafif bir tenis topuna hem ağır bir bowling topuna vurulduğundaki ivme farkı.
- **concept** (40 sn): Birimleri ve vektörel doğayı açıklamak.
    - Kütle: kg, İvme: $m/s^2$, Kuvvet: Newton (N)
    - Hem F hem a vektöreldir (yönleri vardır)
    - Vektörlerin aynı yöne bakma zorunluluğu
- **worked_example** (85 sn): Grafik yorumlama yeteneğini geliştirmek.
    - F-a grafiğinin lineer yapısı
    - Eğim ($\tan\alpha$) = $F / a$
    - Ön test hatası: Eğimin hızı değil, kütleyi verdiği kanıtlanmalı
    - _örnek:_ Orijinden geçen bir doğru üzerinden eğim hesabı yaparak kütleyi bulma.

Geçiş: Şimdi öğrendiğimiz bu kuvvetlerin sadece tek bir objeyi değil, birbirini etkileyen nesneleri nasıl etkilediğine bakalım.

## seg_02 · tema: futbol

Giriş: Duvara karşı top oynarken topun sana geri dönmesi tesadüf mü, yoksa gizli bir anlaşma mı?

- **concept** (60 sn): Etki-tepki kuvvetlerinin temel özelliklerini tanımlamak.
    - Her etkiye karşılık eşit ve zıt bir tepki vardır
    - $F_{etki} = -F_{tepki}$
    - Kritik nokta: Kuvvetler ASLA aynı cisim üzerinde değildir
    - _örnek:_ Ayakkabının topa vuruşu (etki) ve topun ayakkabıya uyguladığı basınç (tepki).
    - _görsel:_ Bir ayak ve top arasında zıt yönlü iki ok ($\text{F}_{etki}$ ve $\text{F}_{tepki}$).
- **concept** (40 sn): Yasayı teknolojik ve doğal örneklerle pekiştirmek.
    - Balonun havasının boşalma yönü ve balonun gidişi
    - Roketlerin yakıt püskürterek yükselmesi
    - Sandığı iterken ellerimizde hissettiğimiz direnç
    - _örnek:_ Drone pervanelerinin havayı aşağı itip kendini yukarı kaldırması.
- **worked_example** (50 sn): Etki-tepki kuvvetlerinin neden birbirini yok etmediğini açıklamak.
    - Bileşke kuvvet için kuvvetlerin aynı cisimde olması gerekir
    - Ön test hatası: Farklı cisimlerde oldukları için toplanamazlar
    - Sonuç: Net kuvvet sıfırlanmaz, her cisim kendi ivmesini kazanır
    - _örnek:_ İki buz patencisinin birbirini itmesi sonucunda ikisinin de ters yönlere kayması.

Geçiş: Peki, bu karşılıklı kuvvetleri kağıt üzerine döküp analiz etsek nasıl olurdu? Birazdan göreceğiz.

## seg_03 · tema: —

Giriş: Karmaşık problemleri çözmek için fizikçilerin kullandığı 'röntgen filmi' yöntemini öğrenmeye ne dersin?

- **concept** (35 sn): Serbest cisim diyagramının mantığını öğretmek.
    - Tüm kuvvetlerin görselleştirilmesi
    - Oklarla yön ve büyüklük temsili
    - Analizi basitleştirme yöntemi
    - _örnek:_ Masadaki bir kitabın üzerine etki eden ağırlık ve normal kuvveti çizmek.
    - _görsel:_ Tek bir noktaya odaklanmış kuvvet okları içeren basit bir şema.
- **worked_example** (60 sn): Birden fazla cisim içeren sistemlerde ivme hesabını yaptırmak.
    - Toplam kütle yaklaşımı ($m_{\text{toplam}}$)
    - Sistemin ortak ivmesi: $a = F_{\text{net}} / m_{\text{toplam}}$
    - Ön test hatasıyla çözüm: 2kg+3kg=5kg toplam kütle üzerinden $15/5=3\text{ m/s}^2$ sonucu
    - _örnek:_ iple bağlı iki bloğun çekilmesi problemi.
- **concept** (30 sn): İvmenin yönü ile hızın değişimi arasındaki farkı netleştirmek.
    - $	ext{Ivme } 	ext{ve } 	ext{hız aynı yönlüyse } 	o 	ext{ hızlanma}$
    - $	ext{Ivme } 	ext{ve } 	ext{hız zıt yönlüyse } 	o 	ext{ yavaşlama}$
    - İvme hızın kendisi değil, değişim oranıdır
    - _örnek:_ Kalecinin gelen topu yakalamadan hemen önce yavaşlatması.

Geçiş: Gerçek dünyada hiçbir yüzey mükemmel pürüzsüz değildir. Şimdi bu sistemi biraz zorlaştıralım ve sürtünmeyi ekleyelim.

## seg_04 · tema: futbol

Giriş: Topu sahada sürerken neden sonsuza kadar gitmiyor da sonunda duruyor?

- **concept** (40 sn): Sürtünme kuvvetinin tanımını ve yönünü vermek.
    - Yüzey etkileşimi
    - Bağımsız değişken: Daima harekete veya eğilime zıt yönlü
    - Engelleme özelliği
    - _örnek:_ Çim sahanın topu yavaşlatması (sentetik çim vs gerçek çim farkı).
    - _görsel:_ Sağa giden bir top ve sola bakan kırmızı bir sürtünme oku.
- **worked_example** (60 sn): Sürtünme kuvvetini hesaplama formülünü öğretmek.
    - Formül: $F_s = k 	imes N$
    - Katsayının (k) yüzey cinsine bağlılığı
    - Normal kuvvetin (N) etkisi
    - _örnek:_ Tahtayı beton üzerinde itmek ile buz üzerinde itmek arasındaki kuvvet farkı.
- **worked_example** (60 sn): Statik ve kinetik sürtünme farkını detaylandırmak.
    - Statik: Harekete başlatma aşaması ($F_{smax}$)
    - Kinetik: Hareket devam ederken
    - Ön test hatası: Genel olarak $k_{statik} > k_{kinetik}$ olduğu için başlatmanın daha zor olduğu
    - _örnek:_ Ağır bir dolabı ilk ittirme anındaki zorluk ile ittikten sonraki rahatlama.
- **worked_example** (50 sn): Özel geometrik sürtünme durumlarını analiz etmek.
    - Dikey duvar uygulamaları ($N = F_{\text{basma}}$)
    - Üst üste binen cisimlerin beraber hareketi
    - Maksimum ivme sınırı
    - _örnek:_ Bir kitabı dik duvara bastırarak aşağı kaymasını engelleme girişimi.

Geçiş: Sürtünmeyi artık biliyoruz. Peki bu bilgi bizi ivmeli araçlardaki garip olaylara nasıl götürür?

## seg_05 · tema: —

Giriş: Asansörde tartıya çıktığında bazen daha zayıf bazen daha kilolu hissetmen bir illüzyon mu, yoksa fizik mi?

- **worked_example** (60 sn): İvmeli araç içindeki sapma açısını hesaplamak.
    - Sapma açısının sebebi: Atalet/Eylemsizlik
    - $	an	heta = a/g$ bağıntısı
    - Ön test hatası: Sapma yönü ile araç ivmesinin zıt olduğu (hızlanan araçta geriye sapma)
    - _örnek:_ Otobüsteki askıların araç kalkışında arkaya doğru sallanması.
    - _görsel:_ Hızlanan bir araç ve arka tarafa eğilmiş bir sarkaç görseli.
- **worked_example** (55 sn): Asansördeki görünür ağırlık değişimlerini açıklamak.
    - Yukarı ivmelenen/aşağı yavaşlayan: $T = mg + ma$ (Ağırlaşma)
    - Aşağı ivmelenen/yukarı yavaşlayan: $T = mg - ma$ (Hafifleme)
    - Ön test hatası: Sabit hızda kütlenin değişmediği, ancak ivmede 'ölçülen değerin' değiştiği
    - _örnek:_ Baskül üzerindeyken asansörün aniden yukarı kalktığında rakamın artması.
