# Senaryo (Agent 2): openai__gpt-6.1-terra

## seg_00 · tema: futbol

Giriş: Sürtünmenin ihmal edildiği bir sahada yuvarlanan futbol topu neden kendi kendine durmaz?

- **concept** (45 sn): Eylemsizliği futbol topunun hareketi üzerinden tanımlamak ve ön testteki kavram hatasını gidermek.
    - Net kuvvet sıfırken hız değişmez; duran cisim durur, hareketli cisim sabit hızla doğru boyunca ilerler.
    - Bu koruma eğiliminin adı kuvvet değil, eylemsizliktir.
    - Hatanın nedeni, hareketi koruma eğilimini onu değiştirebilen kuvvetle karıştırmaktır.
    - _örnek:_ Sürtünmenin ihmal edildiği düz bir sahada duran top durur, yuvarlanan top sabit hızla ilerler.
    - _görsel:_ Duran ve sağa sabit hızla giden iki topu, üzerlerindeki dengelenmiş kuvvetlerle gösteren şema.
- **worked_example** (40 sn): Kütlenin eylemsizliğin ölçüsü olduğunu adım adım açıklamak.
    - Başlangıçta duran iki cismin kütlelerini karşılaştır.
    - Aynı süre boyunca eşit net kuvvet uygulanırsa büyük kütlelinin hareket durumu daha az değişir.
    - Büyük kütle, daha büyük eylemsizlik demektir.
    - _örnek:_ Kütleleri farklı iki duran topa aynı süreyle eşit net kuvvet uygulanmasını karşılaştır.
- **concept** (65 sn): Eylemsizliğin gündelik sonuçlarını ve güvenlik araçlarının işlevini açıklamak.
    - Motorları kapanan gemi hareketini bir süre sürdürür; direnç kuvvetleri onu yavaşlatır.
    - Araç frenleyince yolcu ileri hareketini sürdürme eğilimindedir.
    - Kemer yolcuyu durduracak kuvveti sağlar; hava yastığı durma süresini artırıp kuvveti yayar.
    - _örnek:_ Ani fren yapan araçta kemerli yolcunun hareketini incele.

Geçiş: Hareket durumunun korunmasından, net kuvvetin hareketi nasıl değiştirdiğine geçelim.

## seg_01 · tema: —

Giriş: Aynı arabayı hafifçe ve güçlüce ittiğimizde hareketindeki değişim neden farklı olur?

- **concept** (35 sn): Net kuvvet ile ivme arasındaki temel yasayı tanımlayıp eylemsizlikle bağlamak.
    - Net kuvvet hareketin değişmesine, yani ivmeye yol açar.
    - Temel yasa F_net = m·a biçimindedir; m kütle, a ivmedir.
    - Net kuvvetin sıfır olması, önceki eylemsizlik durumunun özel hâlidir.
    - _örnek:_ Bir el arabasına uygulanan net itmenin hareketini değiştirmesini ele al.
- **worked_example** (40 sn): Temel yasayı kullanarak ivmeyi adım adım hesaplamak.
    - Verilenleri belirle: m = 2 kg, F_net = 6 N.
    - Denklemi a = F_net/m biçiminde düzenle.
    - Yerine koyarak a = 3 m/s² bul.
    - _örnek:_ Net 6 N kuvvet etkiyen 2 kg'lık bir arabanın ivmesini hesapla.
- **worked_example** (45 sn): Kuvvet ve kütlenin ivmeye etkisini karşılaştırarak ön testteki orantı hatasını gidermek.
    - Aynı kütlede net kuvvet iki katına çıkarsa ivme iki katına çıkar.
    - Aynı net kuvvette kütle iki katına çıkarsa ivme yarıya iner.
    - Ön testte yanlış sanılan kuvvetle doğru orantı ifadesi aslında doğrudur.
    - _örnek:_ 2 kg cisimde 6 N ve 12 N kuvvetleri, ardından 6 N kuvvet altında 2 kg ve 4 kg kütleleri karşılaştır.
- **concept** (45 sn): Birimleri ve net kuvvet ile ivmenin yön ilişkisini açıklayarak ön testteki yön hatasını düzeltmek.
    - Kütle kg, ivme m/s² ve net kuvvet N ile ölçülür; 1 N = 1 kg·m/s².
    - Net kuvvet ve ivme vektördür ve aynı yönlüdür.
    - Zıt yönlü oldukları ifadesi yanlıştır; net kuvvetin yönü ile başka yönleri karıştırma.
    - _örnek:_ Net kuvveti sola 8 N olan 4 kg'lık cismin ivmesini sola 2 m/s² olarak belirt.
- **worked_example** (70 sn): Net kuvvet-ivme grafiğinin eğiminden kütleyi bulup hızla karıştırılmasını önlemek.
    - Düşey eksene F_net, yatay eksene a yerleştir; doğru orijinden geçer.
    - Eğim ΔF_net/Δa = F_net/a = m ve tanα'dır.
    - Ön testte eğimin hız sanılması yanlıştır; eğimin birimi N/(m/s²) = kg olduğundan sonuç kütledir.
    - _örnek:_ Grafikte a = 2 m/s² iken F_net = 6 N noktasından eğimi 3 kg bul.
    - _görsel:_ Düşey ekseni F_net, yatay ekseni a olan; (2, 6) noktası ve eğimi işaretlenmiş doğrusal grafik.

Geçiş: Şimdi kuvvetlerin iki cisim arasındaki karşılıklı etkileşimde nasıl ortaya çıktığına bakalım.

## seg_02 · tema: futbol

Giriş: Bir futbol topu yere çarpıp sekerken yer de toptan bir kuvvet hisseder mi?

- **concept** (45 sn): Etki-tepki çiftini sıfırdan tanımlamak ve ön testteki yanlış yargıyı düzeltmek.
    - İki cisim etkileştiğinde her biri diğerine kuvvet uygular.
    - Kuvvetler eşit büyüklükte, zıt yönlü ve farklı cisimler üzerindedir.
    - Eşit büyüklük ifadesi doğrudur; aynı cisme etki ettikleri yargısı yanlıştır.
    - _örnek:_ Top yere kuvvet uygularken yer de topa eşit büyüklükte zıt yönlü kuvvet uygular.
    - _görsel:_ Top ile yeri ayrı gösterip her kuvvet okunu etki ettiği cismin üzerine yerleştiren şema.
- **concept** (35 sn): Etki-tepki çiftlerini günlük ve teknolojik örneklerde tanımak.
    - Sandığı iten el ile sandık birbirine karşılıklı kuvvet uygular.
    - Yere çarpan top ve yer birbirine kuvvet uygular; yerin topa kuvveti sekmeye katkı sağlar.
    - Balon veya roket gazı geriye iterken gaz da onları ileri iter; dron havayı aşağı iterken hava dronu yukarı iter.
    - _örnek:_ Galatasaray maçında yere çarpıp seken top ile roketten çıkan gazı karşılaştır.
- **worked_example** (70 sn): Etki-tepki çiftinin farklı cisimlerde olduğunu ve tek bir cismin net kuvvet hesabında birbirini götürmediğini göstermek.
    - Elin sandığa 10 N sağa kuvvet uyguladığını al; sandığın ele kuvveti 10 N sola olur.
    - Kuvvetleri etki ettikleri cisimlere ayrı yaz; sandığın net kuvvetine el üzerindeki kuvveti katma.
    - Net kuvvet aynı cisme etki eden kuvvetlerden bulunur; çift birbiriyle dengelenmez.
    - _örnek:_ El ve sandık arasındaki 10 N'luk karşılıklı kuvvetleri cisimlerine ayırarak incele.

Geçiş: Bu karşılıklı kuvvetleri ayrı cisimlerde izlemek, sıradaki kuvvet diyagramlarını kurmayı kolaylaştırır.

## seg_03 · tema: —

Giriş: İple bağlı iki kutu çekildiğinde tek bir ivmeyi hangi kuvvetler belirler?

- **concept** (25 sn): Serbest cisim diyagramının nasıl kurulduğunu ve etki-tepki kuvvetlerinin nasıl ayrıldığını göstermek.
    - İncelenecek cismi veya sistemi seç; etki eden tüm kuvvetleri uygulama noktaları, yönleri ve bilinen büyüklükleriyle göster.
    - Farklı cisimlerdeki etki-tepki kuvvetlerini ayrı diyagramlara yerleştir.
    - _örnek:_ Yatay zemindeki tek bir kutuya etki eden kuvvetleri göster.
    - _görsel:_ Bir kutunun ağırlık, zemin kuvveti ve yatay çekme oklarını gösteren serbest cisim diyagramı.
- **worked_example** (65 sn): Bağlı cisimlerde sistemin net dış kuvvetinden ortak ivmeyi hesaplayarak ön test hatasını düzeltmek.
    - K ve L'yi birlikte seç: toplam kütle 2 + 3 = 5 kg; ip kuvvetleri sistem içinde kalır.
    - Sürtünmesiz yatay yönde net dış kuvvet 15 N'dur; F_net = m_toplam·a uygula.
    - a = 15/5 = 3 m/s²; ön testteki 1 m/s² sonucu toplam kütle ve net dış kuvvetle tutarlı değildir.
    - _örnek:_ 2 kg ve 3 kg'lık iple bağlı kutulara yatay 15 N uygulanmasını çöz.
- **concept** (35 sn): Hesaplanan ivmenin hızla ilişkisini açıklamak.
    - İvme hızın kendisini veya yönünü tek başına vermez.
    - Hız ve ivme aynı yöndeyse sürat artar; zıt yöndeyse azalır.
    - _örnek:_ Sağa ivmelenen kutular sağa gidiyorsa hızlanır, sola gidiyorsa yavaşlar.

Geçiş: Kuvvet diyagramına eklenebilen yüzey kuvvetlerinden biri olan sürtünmeye geçelim.

## seg_04 · tema: futbol

Giriş: Aynı futbol topu çimde ve daha kaygan bir zeminde neden farklı biçimde yavaşlar?

- **concept** (25 sn): Sürtünmenin temas yüzeylerinde ortaya çıkışını ve yönünü açıklamak.
    - Sürtünme, temas eden yüzeylerin göreli kaymasına veya kayma eğilimine karşı koyar.
    - Kayan bir cisimde sürtünme, yüzeye göre kayma yönüne zıttır.
    - Sürtünme temel yasa denkleminde bir kuvvet terimidir.
    - _örnek:_ Çimde yuvarlanan futbol topunun yavaşlamasında yüzeyle etkileşimi düşün.
- **worked_example** (40 sn): Kinetik sürtünme büyüklüğünü normal kuvvetten adım adım hesaplamak.
    - Kayan cisim için F_s = k_k·N kullan; k_k yüzeylere, N zeminin normal kuvvetine bağlıdır.
    - Yatay zeminde düşey yönde ivme ve başka düşey kuvvet yoksa N = mg olur.
    - m = 2 kg, g = 10 m/s² ve k_k = 0,2 için N = 20 N, F_s = 4 N bul.
    - _örnek:_ Yatay zeminde kayan 2 kg'lık bir cisme etki eden sürtünmeyi hesapla.
- **worked_example** (50 sn): Statik ve kinetik sürtünmeyi adım adım ayırıp ön testteki katsayı hatasını düzeltmek.
    - Statik sürtünme uygulanan kuvvete uyum sağlar; en büyük değeri k_s·N'dir.
    - Kayma başlayınca kinetik sürtünme k_k·N olur.
    - Genellikle k_s > k_k'dir; ön testte seçilen k_s < k_k ters sıralamadır.
    - _örnek:_ N = 20 N, k_s = 0,4 ve k_k = 0,3 için 5 N'luk itmede statik sürtünmeyi 5 N, maksimumu 8 N ve kayarken kinetik sürtünmeyi 6 N bul.
- **worked_example** (45 sn): Duvara bastırılan bir cisimde sürtünmenin yönünü ve yeterliliğini analiz etmek.
    - Cisim yatay F kuvvetiyle duvara bastırılıyorsa normal kuvvet N = F'dir.
    - Aşağı kayma eğilimine karşı statik sürtünme yukarı yönelir ve en çok k_s·N olabilir.
    - Dengede kalması için ağırlık mg, maksimum statik sürtünmeyi aşmamalıdır.
    - _örnek:_ F = 50 N, k_s = 0,4 ve ağırlığı 15 N olan cismin kaymadan durabildiğini göster.
    - _görsel:_ Duvara bastırılan blokta yatay itme ve normal kuvvet ile düşey ağırlık ve sürtünme okları.
- **worked_example** (50 sn): Üst üste cisimlerin birlikte hareketinde sürtünmenin rolünü ve sınırını hesaplamak.
    - Sürtünmesiz zemindeki alt blokla birlikte ivmelenen üst bloğu ele al; onu yatayda sürtünme ivmelendirir.
    - Üst blok için gereken sürtünme m_üst·a, en büyük statik sürtünme k_s·m_üst·g'dir.
    - Kaymama koşulundan a ≤ k_s·g bulunur; sistem ivmesi toplam kütleyle hesaplanabilir.
    - _örnek:_ k_s = 0,3 ve g = 10 m/s² için birlikte hareketin en büyük ivmesini 3 m/s² bul.

Geçiş: Şimdi temel yasayı ivmeli araç ve asansör gibi özel durumlara uygulayalım.

## seg_05 · tema: —

Giriş: Otobüs hızlanırken asılı tutacak neden geriye sapar, asansörde baskül neden farklı gösterebilir?

- **worked_example** (55 sn): İvmeli araçta asılı cismin sapmasını temel yasayla açıklayıp ön test hatasını düzeltmek.
    - Yatay ivmeyle hareket eden araçta tutacak ivmenin ters yönüne sapar; yatay net kuvvet sıfır değildir.
    - İp gerilmesinin düşey bileşeni mg'yi dengeler, yatay bileşeni ma'yı sağlar.
    - Bileşenlerin oranından tanθ = a/g bulunur; net kuvvet yok seçimi yanlıştır.
    - _örnek:_ a = 2 m/s² ve g = 10 m/s² için tutacağın ivmenin tersine sapmasını ve tanθ = 0,2 değerini bul.
    - _görsel:_ Sağa ivmelenen araçta sola sapmış tutacak üzerinde gerilme, ağırlık ve ivme okları.
- **worked_example** (60 sn): Asansörde görünür ağırlığı ivmenin yönüyle hesaplayarak ön test hatasını düzeltmek.
    - Baskül kuvveti yukarı, ağırlık mg aşağı yönlüdür; yukarı ivmede T = m(g + a), aşağı ivmede T = m(g − a).
    - Sabit hızda veya dururken a = 0 ve T = mg'dir; aşağı sabit hız göstergede artış yapmaz.
    - 0,5 kg cismin baskülde 0,6 kg görünmesi için g = 10 m/s² alınırsa T = 6 N ve ivme 2 m/s² yukarıdır; yukarı hızlanma bunu sağlar.
    - _örnek:_ 500 g'lık su kabının baskülde 600 g görünmesi için gerekli ivmeyi çöz.
