# Uçtan uca birleşim C, profil a

## seg_00 · c_eylemsizlik_yasasi · detailed · hedef 90 sn · tema: —

**Sahne seg_00_sc0 (concept)**

> Ekran (text, title): Eylemsizlik yasası
- Merhaba Deniz! Bir geminin motoru kapandığında neden hemen durmadığını hiç düşündün mü? Gemi, hareket etmeye devam eder; motor kapanınca aniden fren yapmaz.
> Ekran (text, body): Net kuvvet: Kuvvetlerin vektörel toplamı
- Önce net kuvveti tanıyalım. Bu, cisme etki eden kuvvetlerin yönleri de dikkate alınarak bulunan toplamıdır. Sıfır olması, hiç kuvvet olmadığı anlamına gelmez; kuvvetler birbirini dengeleyebilir.
> Ekran (text, body): Net kuvvet sıfırsa hareket durumu değişmez.
- Newton’ın birinci yasasına göre net kuvvet sıfırsa duran cisim durur; hareket eden cisim sabit hızla yoluna devam eder.
- Hareketi sürdürmek için mutlaka net kuvvet gerektiğini düşünmek kolaydır. Ama sıfır net kuvvet cismi hızlandırmaz; hızı değiştirmez.

**Sahne seg_00_sc1 (worked_example)**

> Ekran (text, title): Örnek: Yük gemisi
> Ekran (text, body): Sabit hızla ilerleyen geminin motoru kapanıyor. Dirençler ihmal ediliyor. Gemi ne yapar?
- Deniz, şimdi gemiyi birlikte inceleyelim. Motor kapandıktan sonra su ve hava direncinin ihmal edildiğini düşünelim.
> Ekran (text, work): Kuvvetler dengede → net kuvvet sıfır
- Önce kuvvetlere bakalım. Bu ideal durumda kuvvetlerin vektörel toplamı sıfırdır. Yani geminin hareket durumunu değiştirecek net kuvvet yoktur.
> Ekran (text, work): Başlangıçta hareket ediyor.
- Sonra başlangıç durumunu belirleyelim: Gemi zaten hareket ediyor. Başlangıçta dursaydı, durmaya devam ederdi.
> Ekran (text, work): Sonuç: Aynı hız büyüklüğü ve yönüyle ilerler.
- Öyleyse hemen durmaz; hızının büyüklüğünü ve yönünü korur. Bu hareket durumunu koruma eğilimine eylemsizlik deriz.
- Kısacası motor kapanınca gemi, sanki görünmez bir duvara çarpmış gibi durmaz.

**Sahne seg_00_sc2 (concept)**

> Ekran (text, title): Günlük yaşamda eylemsizlik
> Ekran (text, body): Gemi: Motor kapansa da bir süre ilerler.
- Gerçekte su direnci gemiyi yavaşlatır, ama hemen durdurmaz. Bu yüzden gemiler limana yaklaşırken motorlarını önceden kapatabilir.
> Ekran (text, body): Yolcu: Araç dururken ileri hareketini sürdürme eğilimindedir.
- Otomobil aniden durduğunda yolcu ileri hareketini sürdürme eğilimindedir. Emniyet kemeri onu durduracak kuvveti sağlar.
- Hava yastığı da kuvveti geniş alana yayar ve durma süresini artırır. Şimdi hareketin nasıl değiştiğini net kuvvet ve kütle üzerinden inceleyelim.

## seg_01 · c_temel_yasa · detailed · hedef 150 sn · tema: futbol

**Sahne seg_01_sc0 (concept)**

> Ekran (text, title): Newton'ın temel yasası
- Deniz, aynı futbol topuna daha güçlü vurduğunda hareketindeki değişim nasıl farklılaşır? Topa etki eden net kuvvet daha büyükse top daha büyük ivme kazanır. Top, güçlü şutu hemen fark eder!
> Ekran (latex, body): \vec{F}_{\text{net}}=m\vec{a}
- Temel yasaya göre net kuvvet, kütle ile ivmenin çarpımıdır. Kuvvet ve ivme aynı yönlüdür.
- Aynı kütlede net kuvvet artarsa ivme artar. Aynı net kuvvet, daha büyük kütleli bir cisimde daha küçük ivme oluşturur.

**Sahne seg_01_sc1 (worked_example)**

> Ekran (text, title): İvmeyi bulalım
> Ekran (text, body): İki kilogramlık cisme sağa doğru altı newton net kuvvet etki ediyor. İvme nedir?
- Şimdi bir cismin ivmesini birlikte bulalım. Kütlesi iki kilogram, üzerine etki eden net kuvvet ise sağa doğru altı newton.
> Ekran (latex, work): m=2\,\mathrm{kg},\quad F_{\text{net}}=6\,\mathrm{N}\;\text{sağa}
- Önce bilinenleri yazalım. Aradığımız büyüklük ivme; yönünü bulurken de net kuvvetin yönünü kullanacağız.
> Ekran (latex, work): F_{\text{net}}=ma\quad\Rightarrow\quad a=\frac{F_{\text{net}}}{m}
- Temel yasada ivmeyi yalnız bırakmak için net kuvveti kütleye böleriz. Kuvveti kütleyle çarpmak kolayca akla gelebilir, ama burada bölme yapmalıyız.
> Ekran (latex, work): a=\frac{6}{2}=3\,\mathrm{m/s^2}
- Altıyı ikiye böldüğümüzde ivmenin büyüklüğü saniye kare başına üç metre çıkar.
> Ekran (text, work): İvme: 3 m/s², sağa
- Net kuvvet sağa olduğundan ivme de sağadır, sola değil. Sonucumuz saniye kare başına üç metre sağa.
- Yani hem büyüklüğü hem de yönü kontrol ettik.

**Sahne seg_01_sc2 (concept)**

> Ekran (text, title): Grafik eğimi ve kütle
- Grafikte eğimin neyi verdiği, eksenlere hangi büyüklüğü yerleştirdiğimize bağlıdır.
> Ekran (latex, body): \text{Dikey: }F_{\text{net}},\;\text{yatay: }a\quad\Rightarrow\quad\text{eğim}=\frac{F_{\text{net}}}{a}=m
- Dikey eksen net kuvvet, yatay eksen ivmeyse eğim, kuvvetin ivmeye oranıdır. Bu da kütleyi verir.
> Ekran (latex, body): \text{Dikey: }a,\;\text{yatay: }F_{\text{net}}\quad\Rightarrow\quad\text{eğim}=\frac{a}{F_{\text{net}}}=\frac{1}{m}
- Eksenleri ters çevirirsek eğim, ivmenin kuvvete oranı, yani kütlenin tersidir. Eksenlere bakmadan eğime kütle deme; grafik küçük bir ters köşe yapabilir.
> Ekran (latex, body): m_X=\frac{2}{4},\quad m_Y=\frac{4}{4},\quad m_Z=\frac{4}{3}\quad\Rightarrow\quad m_X<m_Y<m_Z
- Örneğin kuvveti ivmeye böldüğümüzde, X, Y ve Z cisimlerinin kütleleri küçükten büyüğe bu sırada çıkar.
- Burada sıralamayı eğimleri ezberleyerek değil, kuvvetin ivmeye oranlarını karşılaştırarak yaptık.

**Sahne seg_01_sc3 (worked_example)**

> Ekran (text, title): Hız ve ivme yönleri
> Ekran (text, body): İleri hareket eden bir araç, farklı yönlerde ivmelenirse ne olur?
- Deniz, ileri giden bir araç düşün. Net kuvvetin yönü bize ivmenin yönünü söyler; fakat tek başına aracın hızının yönünü söylemez.
> Ekran (text, work): Hız ileri, ivme ileri: araç hızlanır.
- Araç ileri giderken ivmesi de ileriyse hızının büyüklüğü artar. Yani araç hızlanır.
> Ekran (text, work): Hız ileri, ivme geri: araç yavaşlar.
- Aynı araç ileri giderken ivmesi geriye yönelirse hızıyla ivmesi zıt yönlüdür. Bu kez araç yavaşlar.
> Ekran (text, work): İp geriye eğik: ivme ileri yönde olabilir.
- Araçla birlikte hareket eden asılı cismin ipi geriye eğilmişse ivme ileriyedir. Araç ileri yönde hızlanıyor olabilir. Geri yönde hızlanma ise ivmenin geriye yönelmesini gerektirir.
> Ekran (text, work): İvme yönü, hız yönünü tek başına belirlemez.
- Hatta ileri ivmelenen araç, geri giderken yavaşlıyor da olabilir. İvme ile hız yönünü ayrı ayrı düşünmek işimizi kolaylaştırır.
- Sırada, birbirine etki eden iki cismin oluşturduğu kuvvet çiftlerini inceleyeceğiz.

## seg_02 · c_etki_tepki_yasasi · detailed · hedef 90 sn · tema: —

**Sahne seg_02_sc0 (concept)**

> Ekran (text, title): Etki-tepki yasası
- Deniz, topa raketle vurduğunda yalnızca top mu kuvvet hisseder? Hayır, raket de topun itişini hisseder. Top da boş durmuyor!
> Ekran (text, body): Karşılıklı kuvvetler: eşit büyüklükte, zıt yönlü
- Newton'ın üçüncü yasasına göre iki cisim birbirine eşit büyüklükte ve zıt yönlü kuvvet uygular.
> Ekran (text, aside): Kuvvetler farklı cisimlere etki eder.
- Bu kuvvetler farklı cisimler üzerindedir; bu yüzden tek bir cismin kuvvetleri olarak birbirini götürmez.
- Çifti ararken aynı etkileşimdeki iki cismin karşılıklı kuvvetlerine bak.

**Sahne seg_02_sc1 (worked_example)**

> Ekran (text, title): Raket ve top
> Ekran (text, body): Raket topu ileri itiyor. Tepki kuvveti hangisi?
- Şimdi bu çifti birlikte bulalım. Raket topu ileri doğru itiyor; peki top ne yapıyor?
> Ekran (text, work): Etkileşen cisimler: raket ve top
- Önce etkileşen iki cismi seç: raket ve top. Aradığımız iki kuvvet, bu cisimlerin birbirine uyguladığı kuvvetlerdir.
> Ekran (text, work): Raketin topa kuvveti: ileri
- İlk kuvvet, raketin topa uyguladığı ileri yönlü itiştir.
> Ekran (text, work): Topun rakete kuvveti: geri
- Tepki ise topun rakete uyguladığı geri yönlü itiştir. Topa uygulanan yer çekimi bu çiftin parçası değildir; o, farklı bir etkileşime aittir.
> Ekran (text, work): Eşit büyüklük · zıt yön · farklı cisimler
- İki kuvvet eşit büyüklükte ve zıt yönlüdür. Biri topa, diğeri rakete etki eder.
- Dolayısıyla topun rakete kuvvetinin eşi, raketin topa kuvvetidir.

**Sahne seg_02_sc2 (concept)**

> Ekran (text, title): Gündelik yaşamda etki-tepki
> Ekran (text, body): Kişi ↔ sandık
- Sandığı iterken sandık da elini ters yönde iter. Yere çarpan top ile yer de birbirine karşılıklı kuvvet uygular.
> Ekran (text, body): Balon ↔ hava
- Balon havayı geriye iterken hava da balonu ileri iter. Dron pervaneleri de havayla karşılıklı kuvvet uygular.
- Her örnekte çiftin kuvvetleri iki ayrı cisim üzerindedir. Kuvvetleri çözümlerken önce hangi cismi incelediğimizi ve ona etki eden kuvvetleri belirleyeceğiz.

## seg_03 · c_serbest_cisim_ve_sistemler · detailed · hedef 155 sn · tema: —

**Sahne seg_03_sc0 (concept)**

> Ekran (text, title): Önce cismi seç
- Deniz, birden fazla cisim birlikte hareket ediyorsa kuvvet hesabına nereden başlamalıyız? Önce inceleyeceğin cismi ya da sistemi seç. Sonra onu çevresinden ayırıp üzerine etki eden kuvvetleri düşün.
- Serbest cisim diyagramında yalnız seçtiğin cisme etki eden kuvvetleri yönleriyle gösterirsin. Temas eden iki cismin birbirine uyguladığı kuvvetler, farklı cisimlerde oldukları için ayrı diyagramlarda yer alır.
> Ekran (latex, body): F_{\text{net}}=ma
- İlgili doğrultuda kuvvetleri işaretleriyle topla. Bulduğun net kuvveti, seçtiğin cismin veya sistemin kütlesiyle ivmesinin çarpımına eşitle.

**Sahne seg_03_sc1 (worked_example)**

> Ekran (text, title): Bağlı cisimlerde gerilme
> Ekran (text, body): Sürtünmesiz düzlem: 2 kg ve 3 kg cisimler iple bağlı. 3 kg'lık cisim 10 N ile sağa çekiliyor.
- Şimdi iki bağlı cisme bakalım. Üç kilogramlık cisim sağa çekiliyor. İp gergin kaldığı için iki cisim birlikte, aynı ivmeyle hareket ediyor. İpteki gerilmeyi bulmak istiyoruz.
> Ekran (latex, work): m_{\text{sistem}}=2+3=5\ \text{kg}
- Önce iki cismi tek bir sistem seçelim. Toplam kütle beş kilogram. İpteki gerilme sistem içinde kaldığından sistemin net dış kuvvetine katılmaz.
> Ekran (latex, work): a=\frac{10}{5}=2\ \text{m/s}^2
- Sistemi yatayda çeken dış kuvvet on newton. Bunu toplam kütleye bölersek ortak ivme saniye kare başına iki metre olur.
> Ekran (latex, work): T=m_{2}\,a=2\cdot2
- Şimdi yalnız iki kilogramlık cismi seç. Yatayda ona etki eden tek kuvvet ip gerilmesi. O hâlde gerilme, bu cismin kütlesiyle ortak ivmenin çarpımıdır.
> Ekran (latex, work): T=4\ \text{N}
- İkiyle ikiyi çarpınca gerilme dört newton çıkar.
- Ön testte iki sonucuna ulaşmıştın. Bu, ortak ivmeyi gerilmeyle karıştırmış olmaktan kaynaklanabilir. Sayıları aynı görünse bile biri ivme, diğeri kuvvettir. Gerilmeyi bulmak için tek cismin denklemini ayrıca kullan.

**Sahne seg_03_sc2 (concept)**

> Ekran (text, title): Makaralı sistemler
> Ekran (text, body): İdeal ip ve makara: ortak ivme büyüklüğü, aynı gerilme
- Deniz, aynı fikri makaraya da taşıyalım. İdeal ip ve makarada gerilme ipin her yerinde aynı büyüklüktedir. Bağlı cisimlerin ivme büyüklükleri de ortaktır.
> Ekran (latex, body): G_L=(m_K+m_L)a
- Sürtünmesiz yatay masadaki K, asılı L'ye bağlı olsun. Hareket doğrultusunda sistemi çeken dış kuvvet L'nin ağırlığıdır. Bu ağırlığı toplam kütleyle ortak ivmenin çarpımına eşitleriz.
- İvmeden sonra gerilmeyi bulmak için tek cismi seçeriz. İki cisim de asılıysa sistem denkleminde ağırlıkların farkı, toplam kütleyle ivmenin çarpımına eşittir.

**Sahne seg_03_sc3 (concept)**

> Ekran (text, title): Eğik düzlemde kuvvet
> Ekran (latex, body): G_{\parallel}=G\sin\alpha
- Sürtünmesiz eğik düzlemde ağırlığın tamamı eğim boyunca etki etmez. Eğim boyunca aşağı yönlü bileşen, ağırlık çarpı sinüs alfadır.
- Net kuvveti bulurken bu bileşeni, eğim doğrultusundaki diğer kuvvetlerle yönlerine dikkat ederek toplarsın.
> Ekran (latex, body): \begin{aligned}T-G_K\sin\alpha&=m_Ka\\G_L-T&=m_La\end{aligned}
- Eğik düzlemdeki K, iple asılı L'ye bağlı ve yukarı ivmeleniyor olsun. K için gerilmeden ağırlığın eğim boyunca bileşenini çıkarırız. Aşağı ivmelenen L içinse ağırlıktan gerilmeyi çıkarırız.
- Böylece her cisme kendi denklemini uygulamış oluruz. Sırada, temas eden cisimler arasındaki sürtünmenin ortak hareketi nasıl sınırladığı var.

## seg_04 · c_surtunme_kuvveti · detailed · hedef 150 sn · tema: futbol

**Sahne seg_04_sc0 (concept)**

> Ekran (text, title): Statik sürtünme
- Deniz, futbolcunun ayağı yerde kaymadan itiş yapmasını sağlayan kuvvet ne olabilir? Zemin, ayağın geriye kayma eğilimine karşı ileri yönlü sürtünme uygular. Kramponlar iş başında!
> Ekran (text, body): Sürtünme: Kaymaya veya kayma eğilimine karşı koyar.
- Sürtünme, temas eden yüzeyler arasındaki kaymaya veya kayma eğilimine karşı koyar. Kayma yokken buna statik sürtünme deriz.
> Ekran (latex, body): f_{s,\max}=k_sN
- Statik sürtünme gereken değeri alır. En büyük değeri, statik sürtünme katsayısı ile normal kuvvetin çarpımıdır.
- Bu değer bir üst sınırdır; sürtünme her zaman maksimum değildir.
> Ekran (text, aside): Üst sınır 12 N, uygulanan kuvvet 8 N ise sürtünme 8 N’dir.
- Örneğin durgun bir cisme sekiz newton uygulanırken sınır on iki newtonsa sürtünme, kuvvete zıt yönde sekiz newtondur. Sınır ile gerçek değeri karıştırmak kolaydır.

**Sahne seg_04_sc1 (worked_example)**

> Ekran (text, title): Statik sürtünme: Sınırı karşılaştır
> Ekran (text, body): Yatay zeminde durgun cisim: m = 3 kg, kₛ = 0,6, F = 15 N, g = 10 m/s². Kayar mı?
- Şimdi yatay zeminde duran üç kilogramlık cisme on beş newtonluk yatay kuvvet uygulayalım. Önce normal kuvveti, ardından sürtünme sınırını bulalım.
> Ekran (latex, work): N=mg=3\cdot10=30\,\mathrm{N}
- Düşeyde başka kuvvet olmadığından normal kuvvet, ağırlığa eşittir: otuz newton.
> Ekran (latex, work): f_{s,\max}=0{,}6\cdot30=18\,\mathrm{N}
- Katsayıyla çarpınca maksimum statik sürtünme on sekiz newton çıkar.
> Ekran (latex, work): 15\,\mathrm{N}<18\,\mathrm{N}
- Gereken on beş newton bu sınırı aşmaz. Dolayısıyla cisim durabilir.
> Ekran (latex, work): f_s=15\,\mathrm{N}\quad\text{(kuvvete zıt)}
- Gerçek sürtünme sınır değil, uygulanan kuvvete zıt yönde on beş newtondur.
- Aynı koşullarda dört kilogramlık başka bir cisim için sınır on iki newtonsa, yirmi newtonluk kuvvet bu sınırı aşar ve kayma başlar.

**Sahne seg_04_sc2 (worked_example)**

> Ekran (text, title): Kinetik sürtünme
> Ekran (text, body): Sağa kayan cisim: m = 4 kg, N = 40 N, kₖ = 0,2. Sürtünme nedir?
- Cisim artık yüzeye göre kayıyorsa kinetik sürtünme devrededir. Sağa kayan cisimde sürtünme sola yönelir; yani bağıl kaymaya karşı koyar.
> Ekran (latex, work): f_k=k_kN
- Büyüklüğü, kinetik sürtünme katsayısı ile normal kuvvetin çarpımıdır. Bunu statik sürtünmenin üst sınırıyla karıştırma.
- Burada normal kuvvet kırk newton, kinetik katsayı ise sıfır virgül ikidir.
> Ekran (latex, work): f_k=0{,}2\cdot40=8\,\mathrm{N}
- Çarpınca kinetik sürtünme sekiz newton bulunur.
- Bu kuvvet sola yönelir.
> Ekran (latex, work): N=20\,\mathrm{N}:\quad f_k=0{,}2\cdot20=4\,\mathrm{N}
- Normal kuvvet yirmi newton olsaydı sonuç dört newton olurdu. İki newton sonucu, çarpımda kolayca yapılabilecek bir hatadır: yirminin beşte biri dörttür.

**Sahne seg_04_sc3 (concept)**

> Ekran (text, title): Düşey duvarda sürtünme
- Şimdi bir cismi avucunla duvara bastırdığını düşün. Başka yatay kuvvet yoksa duvarın normal kuvveti, yatay bastırma kuvvetine eşittir.
> Ekran (latex, body): N=F
- Daha güçlü bastırmak, normal kuvveti ve sürtünme sınırını artırır.
> Ekran (text, body): Aşağı kayma veya kayma eğilimi → sürtünme yukarı
- Cisim aşağı kayıyorsa sürtünme yukarı yönelir. Durgunsa da aşağı kayma eğilimine karşı koyabilir.
> Ekran (latex, body): m=1\,\mathrm{kg},\quad F=50\,\mathrm{N},\quad k_s=0{,}5,\quad g=10\,\mathrm{m/s^2}
- Bir kilogramlık durgun cismi elli newtonla bastıralım. Katsayı sıfır virgül beş ve yer çekimi ivmesi on olsun.
> Ekran (latex, body): f_{s,\max}=25\,\mathrm{N},\qquad f_s=mg=10\,\mathrm{N}
- Maksimum sürtünme yirmi beş newtondur; ancak ağırlığı dengelemek için yukarı yönlü on newton yeterlidir.
- Yine sınırla gerçek değeri ayırdık. Şimdi üst üste duran cisimler birlikte hızlanırken statik sürtünmenin bu kez nasıl ivme sağladığına bakalım.

## seg_05 · c_ust_uste_cisimler · detailed · hedef 90 sn · tema: —

**Sahne seg_05_sc0 (concept)**

> Ekran (text, title): Üst üste cisimlerin ortak hareketi
- Deniz, alttaki kitabı çektiğinde üstteki kitap neden onunla birlikte hareket edebilir? Kitaplar gizlice anlaşmadı; aralarında sürtünme var!
> Ekran (text, body): Üstteki L’yi ivmelendiren: statik sürtünme
- Alttaki K çekilirken üstteki L kaymıyorsa, L’yi yatayda ivmelendiren kuvvet statik sürtünmedir.
> Ekran (latex, body): f_s=m_La
- L için sürtünme kuvveti, L’nin kütlesi ile ortak ivmenin çarpımına eşittir. Bu kuvvet L’nin ivmesi yönündedir.
> Ekran (latex, body): F=(m_K+m_L)a
- Alt yüzey sürtünmesizse, iki kitabı tek sistem seçip çekme kuvvetini toplam kütle çarpı ivmeye eşitleriz.

**Sahne seg_05_sc1 (worked_example)**

> Ekran (text, title): Kaymadan hareketin ivme sınırı
> Ekran (text, body): Yatay yüzeyde üst üste cisimler: En büyük ortak ivme nedir?
> Ekran (latex, body): k_s=0{,}4,\quad g=10\ \mathrm{m/s^2}
- Şimdi sürtünmenin kitapları ne kadar hızlı ivmelendirebileceğine bakalım. Üstteki kitabın ihtiyaç duyduğu yatay kuvvet, şekildeki sürtünmedir.
> Ekran (latex, work): f_s=m_La
- Ortak ivme büyüdükçe, üst cismi ivmelendirmek için gereken sürtünme de büyür.
> Ekran (latex, work): f_{s,\max}=k_s m_Lg
- Ama statik sürtünmenin bir sınırı var. Yatay yüzeyde normal kuvvet, üst cismin kütlesi çarpı yer çekimi ivmesidir. Sınır sürtünmeyi katsayıyla çarparak buluruz.
> Ekran (latex, work): m_La_{\max}=k_s m_Lg
- Kaymadan ulaşılabilecek sınırda, gereken sürtünme en büyük sürtünmeye eşittir. İki taraftaki üst cisim kütlesini sadeleştiririz.
> Ekran (latex, work): a_{\max}=k_s g
- Böylece en büyük ortak ivme, statik sürtünme katsayısı çarpı yer çekimi ivmesi olur.
> Ekran (latex, work): a_{\max}=0{,}4\cdot 10=4\ \mathrm{m/s^2}
- Sıfır virgül dördü onla çarparsak sonuç saniye kare başına dört metre çıkar.
- Ön testte onu seçmek, katsayıyı hesaba katmamaktan kaynaklanmış olabilir. Yer çekimi ivmesini doğrudan almak yerine katsayıyla çarpmayı unutma.
> Ekran (text, aside): Sınır ivme = katsayı × yer çekimi ivmesi
- Bu sınırın üzerinde üst cisim kaymadan birlikte ivmelenemez. Şimdi benzer kuvvet analizini ivmelenen araçlara ve asansörlerdeki cisimlere uygulayacağız.

## seg_06 · c_ivmeli_araclar · detailed · hedef 115 sn · tema: —

**Sahne seg_06_sc0 (concept)**

> Ekran (text, title): İvmeli araçta asılı cisim
- Deniz, araç hızlanırken tavandaki süs neden eğilir? Peki asansörde baskül neden farklı gösterir? Önce araca bakalım.
> Ekran (text, body): İpin eğimi, ivmeye ters yöndedir.
- Cisim araçla birlikte ivmelenirken ip ivmenin tersine eğilir. Gerilme ve ağırlığın bileşkesi ise ivme yönündedir.
> Ekran (latex, body): \tan\theta=\frac{a}{g}\quad\Rightarrow\quad a=g\tan\theta
- İpin düşeyle yaptığı açının tanjantı, ivmenin yer çekimi ivmesine oranıdır.
- İp arkaya eğilirse ivme ileriyedir. Araç ileri hızlanıyor veya geri giderken yavaşlıyor olabilir.

**Sahne seg_06_sc1 (worked_example)**

> Ekran (text, title): İpin eğiminden ivmeye
> Ekran (latex, body): \theta=30^\circ,\quad g=10\ \mathrm{m/s^2}
> Ekran (text, body): İp aracın arkasına eğiliyor.
- İp arkaya eğilmiş ve cisim araçla birlikte hareket ediyor. İvme, eğimin tersine, yani ileriye yönelir.
> Ekran (latex, work): a=g\tan\theta=10\tan 30^\circ
- Büyüklüğü bulmak için yer çekimi ivmesini ve otuz derecelik açıyı bağıntıda yerine koy.
> Ekran (latex, work): \tan 30^\circ=\frac{1}{\sqrt{3}}
- Otuz derecenin tanjantı, bir bölü karekök üçtür.
> Ekran (text, aside): İp ivmeyi gösterir; hızın yönünü tek başına belirlemez.
- Burada hızla ivmeyi karıştırmak kolaydır. Araç ileri giderken hızlanabilir veya geri giderken yavaşlayabilir. Geri yönde hızlanıyorsa ip bu yönde eğilmez.
> Ekran (latex, work): a=\frac{10}{\sqrt{3}}\approx 5{,}8\ \mathrm{m/s^2}\quad\text{ileri}
- Sonuç yaklaşık saniye kare başına beş virgül sekiz metredir; yönü ileridir.
- Yani ip bize ivmeyi söyler, aracın nereye gittiğini değil!

**Sahne seg_06_sc2 (concept)**

> Ekran (text, title): Asansörde görünür ağırlık
> Ekran (latex, body): \text{Yukarı ivme:}\quad T-mg=ma\quad\Rightarrow\quad T>mg
- Asansöre göre durgun, ipe asılı bir cisim düşün. Yukarı ivmede ip gerilmesi ağırlıktan büyüktür.
> Ekran (latex, body): \text{Aşağı ivme:}\quad mg-T=ma\quad\Rightarrow\quad T<mg
- Aşağı ivmede ise ağırlık gerilmeden büyüktür. İvme sıfırsa ikisi eşittir.
- Yukarı ivme, yukarı hızlanmaya da aşağı giderken yavaşlamaya da uyabilir.
> Ekran (text, aside): Baskül destek kuvvetine bağlı gösterir; kütle değişmez.
- Baskül gösterimi destek kuvvetine bağlıdır. Kütlen değişmez; baskül sadece kuvvetteki değişimi gösterir.

**Sahne seg_06_sc3 (worked_example)**

> Ekran (text, title): Gerilmeden ivme yönüne
> Ekran (latex, body): T=60\ \mathrm{N},\quad mg=50\ \mathrm{N}
> Ekran (text, body): Asansöre göre durgun, tavana asılı cisim
- Asansörde asılı cisme bakalım. İp yukarı doğru altmış newton, ağırlık ise aşağı doğru elli newton uygulasın.
> Ekran (latex, work): F_{\text{net}}=60-50=10\ \mathrm{N}\quad\text{yukarı}
- Yukarı kuvvet daha büyük olduğundan net kuvvet on newton ve yukarı yönlüdür.
> Ekran (text, aside): Büyük kuvvetin yönü, net kuvvetin yönüdür.
- Aşağı yönü seçmek, bu kuvvet farkının yönünü ters yorumlamaktan kaynaklanabilir. Büyük olanın yönüne dikkat et.
> Ekran (text, work): Net kuvvet yukarı → ivme yukarı
- İvme de net kuvvetle aynı yönde, yani yukarıdır. Görünür ağırlığın artması da bununla uyumludur; cismin kütlesi değişmez.
- Yönü bulduk, Deniz: yukarı!
