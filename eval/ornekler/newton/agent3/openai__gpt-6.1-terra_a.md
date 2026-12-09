# Ders (Agent 3): openai__gpt-6.1-terra, profil a

## seg_00 · c_eylemsizlik_yasasi · detailed · hedef 150 sn · tema: futbol

**Sahne seg_00_sc0 (concept)**

> Ekran (text, title): Newton'ın Birinci Yasası: Eylemsizlik
- Merhaba Deniz! Duran bir futbol topu neden durur? Ya da kaleye doğru yuvarlanan bir top neden hızını koruma eğilimindedir? İşin sırrı eylemsizlikte.
> Ekran (text, body): Net kuvvet sıfırsa hız değişmez.
- Topa etki eden net kuvvet sıfırsa top duruyorsa durmaya devam eder. Hareket ediyorsa sabit hızla, doğru boyunca ilerler.
- Yani topun hızı da yönü de değişmez.
> Ekran (text, aside): Durumu koruma eğilimi: kuvvet değil, eylemsizlik.
- Bu eğilimi kuvvetle karıştırmak kolaydır. Ama adı kuvvet değil, eylemsizliktir; cismin mevcut hareket durumunu koruma eğilimidir.
- Topun durumunu koruması için onu sürekli itmek gerekmez.

**Sahne seg_00_sc1 (concept)**

> Ekran (text, title): Eylemsizlik ve kütle
> Ekran (text, body): Eylemsizlik: Durgunluğu veya sabit hızlı hareketi koruma eğilimi
- Eylemsizlik hem duran hem de sabit hızla hareket eden cisimler için geçerlidir. Peki bu eğilimin ölçüsü nedir?
> Ekran (text, body): Kütle arttıkça eylemsizlik artar.
- Cevap kütle! Kütlesi daha büyük bir cismin hareket durumunu değiştirmek daha zordur.
- Örneğin hafif, tek bir kale direğini düşün. Bir de direkleri ve ağıyla daha büyük kütleli, tamamlanmış bir kaleyi düşün.
> Ekran (text, aside): Daha büyük kütle → hareket durumunu değiştirmek daha zor
- Diğer koşullar aynıysa kaleyi harekete geçirmek daha zordur. Aynı şekilde, hareket eden kaleyi durdurmak da daha zordur. Kale adeta mevcut durumuna bağlı bir taraftar!

**Sahne seg_00_sc2 (worked_example)**

> Ekran (text, title): Çözelim: Trendeki futbol topu
> Ekran (text, body): Sabit hızla giden trende yere göre duran top, tren aniden fren yapınca trene göre neden ileri gider?
- Deniz, topun başlangıçta trene göre durduğunu düşün. Tren fren yapınca top neden vagonun önüne doğru gider? Yatay etkileşimin çok küçük olduğunu varsayalım.
> Ekran (text, work): 1. Başlangıç: Top ve tren aynı hızla ilerler.
- Top vagona göre dursa da yere göre trenle birlikte hareket eder. Yani başlangıçta ikisinin ileri yönlü hızı aynıdır.
> Ekran (text, work): 2. Fren: Tren yavaşlar; top hızını koruma eğilimindedir.
- Frenin etkisiyle tren yavaşlar. Topa yatay yönde kayda değer bir net kuvvet etki etmediğinden top eski hızını yaklaşık olarak korur.
> Ekran (text, work): Sonuç: Top, yavaşlayan trene göre ileri gider.
- Bu yüzden top vagona göre ileri gider. Onu ileri fırlatan gizli bir kuvvet aramana gerek yok!
- Topun durması ya da hızının değişmesi içinse üzerine bir net kuvvet etki etmelidir.

**Sahne seg_00_sc3 (concept)**

> Ekran (text, title): Eylemsizlik günlük hayatta
> Ekran (text, body): Yük gemisi: Motorlar kapanınca bir süre daha ilerler.
- Bir yük gemisi, motorları kapatılsa da hareketini bir süre sürdürür. Suyun ve havanın etkileri ise zamanla gemiyi yavaşlatır.
> Ekran (text, body): Ani fren: Yolcu, araca göre öne hareket eder.
- Otomobil aniden fren yaptığında yolcu da hareketini koruma eğilimindedir. Araç yavaşladığı için yolcu araca göre öne doğru savrulur.
- Maça giden bir futbolcu düşün: Emniyet kemeri, fren sırasında ona kuvvet uygulayarak yavaşlamasına yardımcı olur.
> Ekran (text, aside): Kemer ve hava yastığı yaralanma riskini azaltır.
- Hava yastığı da çarpışmada durma süresini artırır ve kuvveti daha geniş alana yayar. İkisi birlikte korunmaya yardımcı olur; kemerini takmayı unutma!
- Eylemsizlik durumu koruma eğilimidir. Şimdi bir cismi hareket ettirmek veya hareketini değiştirmek için ne gerektiğini öğrenelim.

## seg_01 · c_temel_yasa · detailed · hedef 235 sn · tema: —

**Sahne seg_01_sc0 (concept)**

> Ekran (text, title): Newton'ın Temel Yasası
- Deniz, duran bir cismi harekete geçirmek ya da hareket eden bir cismi hızlandırmak veya yavaşlatmak için ne yapmalıyız? Bir futbol topuna vurduğunda top ilk anda hızlanmaya başlar.
> Ekran (latex, body): \vec{F}_{\text{net}}=m\vec{a}
- Temel yasa bu değişimi açıklar: Cisme etki eden net kuvvet, kütlesi ile ivmesinin çarpımına eşittir. İvme, hızın değişimini anlatır.
- Cismin harekete geçmesi, hızlanması, yavaşlaması veya yön değiştirmesi için net kuvvet gerekir. Net kuvvet sıfırsa ivme de sıfırdır. Böylece az önce öğrendiğin eylemsizlik yasası, temel yasanın özel bir durumu olur.

**Sahne seg_01_sc1 (concept)**

> Ekran (text, title): Kuvvet, kütle ve ivme
> Ekran (latex, body): a=\frac{F_{\text{net}}}{m}
- Bu kez yasayı ivmeyi bulacak şekilde yazalım: İvme, net kuvvetin kütleye bölünmesine eşittir.
> Ekran (text, body): Sabit kütlede: net kuvvet artarsa ivme artar.
- Kütle değişmezken net kuvveti iki katına çıkarırsan ivme de iki katına çıkar. Yani kuvvetle ivme doğru orantılıdır.
> Ekran (text, body): Sabit net kuvvette: kütle artarsa ivme azalır.
- Şimdi aynı net kuvvetin boş bir futbol topuna ve kum dolu, daha ağır bir topa etki ettiğini düşün. Ağır top daha az ivme kazanır. Kütleyi iki katına çıkarırsan ivme yarıya iner; kum dolu top pek hızlı bir oyuncu olmayabilir!
- Kısacası ivme, net kuvvetle doğru, kütleyle ters orantılıdır.

**Sahne seg_01_sc2 (concept)**

> Ekran (text, title): Birimler ve yön
> Ekran (latex, body): m:\ \mathrm{kg}\qquad a:\ \mathrm{m/s^2}\qquad F_{\text{net}}:\ \mathrm{N}
- Uluslararası Birim Sistemi'nde kütleyi kilogram, ivmeyi metre bölü saniye kare, kuvveti ise newton ile ölçeriz. Birimleri yazmak, hesabının neyi bulduğunu anlamana yardımcı olur.
- Bir topa etki eden net kuvvet sağa yönelmişse topun ivmesi de sağa yönelir. Görseldeki iki ok bu ortak yönü gösteriyor.
> Ekran (text, aside): Net kuvvet ve ivme aynı yönlüdür.
- Kuvvet ve ivme vektöreldir; yani hem büyüklükleri hem yönleri vardır. Burada önemli ayrıntı, sözünü ettiğimiz kuvvetin net kuvvet olmasıdır.
- Net kuvvetle ivmenin zıt yönlü olduğunu düşünmek kolay bir karışıklık. Oysa sıfırdan farklı net kuvvet ve ivme her zaman aynı yönlüdür; hızın yönü ise ayrıca değerlendirilir.

**Sahne seg_01_sc3 (worked_example)**

> Ekran (text, title): Bir sandığın ivmesi
> Ekran (text, body): 10 kg kütleli sandığa sağa doğru 50 N net kuvvet etki ediyor. İvmesi nedir?
- Deniz, şimdi yasayı bir sandık üzerinde deneyelim. Kütlesi on kilogram ve sandığa etki eden net kuvvet sağa doğru elli newton. İvmenin büyüklüğünü ve yönünü bulacağız.
> Ekran (latex, work): m=10\ \mathrm{kg},\quad F_{\text{net}}=50\ \mathrm{N}
- Önce verilenleri ayıralım: Kütle on kilogram, net kuvvet elli newton. Soruda kuvvetin net kuvvet olduğu belirtiliyor; bu yüzden onu doğrudan kullanabiliriz.
> Ekran (latex, work): a=\frac{F_{\text{net}}}{m}
- Aradığımız ivme olduğu için net kuvveti kütleye böleriz. Böylece temel yasayı bilinmeyene göre düzenlemiş oluruz.
> Ekran (latex, work): a=\frac{50}{10}=5\ \mathrm{m/s^2}
- Sayıları yerine koyalım: Elli bölü on, beş eder. İvmenin birimi metre bölü saniye karedir.
> Ekran (text, work): İvme: 5 m/s², sağa doğru
- Net kuvvet sağa yöneldiğinden ivme de sağa yönelir.
- Sonuç, sağa doğru beş metre bölü saniye karedir. Sandık için yönü tahmin etmedik; net kuvvetin yönünden bulduk.

**Sahne seg_01_sc4 (concept)**

> Ekran (text, title): Net kuvvet–ivme grafiği
> Ekran (text, body): Yatay eksen: ivme  |  Düşey eksen: net kuvvet
- Şimdi sabit kütleli bir cisim için grafiği düşünelim. Yatay eksene ivmeyi, düşey eksene net kuvveti yerleştiriyoruz. Kuvvet ve ivme birlikte arttıkça, orijinden geçen düz bir doğru elde ederiz.
> Ekran (latex, body): \text{Eğim}=\frac{\Delta F_{\text{net}}}{\Delta a}=m
- Doğrunun eğimi, net kuvvetteki değişimin ivmedeki değişime oranıdır. Temel yasaya göre bu oran cismin kütlesini verir.
> Ekran (text, body): Aynı ölçekli grafiklerde: daha dik doğru → daha büyük kütle
- İki cismin grafiklerini aynı ölçekle çizersek, doğrusu daha dik olanın kütlesi daha büyüktür. Çünkü aynı ivme için ona daha büyük net kuvvet gerekir.
> Ekran (text, aside): Eğim hız değil, kütledir.
- Grafiklerde eğimi hızla ilişkilendirmek aklına gelebilir; ancak eksenler hangi büyüklüğü bulduğunu değiştirir.
- Burada düşey eksen kuvvet, yatay eksen ivme olduğu için eğim hız değil, kütledir.

**Sahne seg_01_sc5 (summary)**

> Ekran (text, title): Temel yasayı toparlayalım
> Ekran (latex, body): \vec{F}_{\text{net}}=m\vec{a}
- Deniz, temel yasada net kuvvet, kütle ile ivmenin çarpımına eşittir.
> Ekran (text, body): Sabit kütlede kuvvet artarsa ivme artar; sabit kuvvette kütle artarsa ivme azalır.
- Kütle sabitken daha büyük net kuvvet, daha büyük ivme demektir. Net kuvvet sabitken kütle artarsa ivme azalır.
> Ekran (text, body): Net kuvvet ve ivme aynı yönlüdür.
- Net kuvvet ve ivme aynı yönlüdür. Net kuvvetin düşey, ivmenin yatay eksende olduğu grafiğin eğimi de kütleyi verir.
- Artık kuvvetlerin hareketi nasıl değiştirdiğini biliyorsun. Şimdi bu kuvvetlerin nasıl etkileştiğine bakalım.

## seg_02 · c_etki_tepki_yasasi · detailed · hedef 150 sn · tema: —

**Sahne seg_02_sc0 (concept)**

> Ekran (text, title): Newton'ın Etki-Tepki Yasası
- Deniz, duvara yumruk attığında elinin neden acıdığını ya da yere çarpan bir topun neden sektiğini düşündün mü? Duvarla yumruklaşmanı önermem ama bu olaylar bize bir ipucu verir.
- Ayağın topa kuvvet uygular. Aynı anda top da ayağına kuvvet uygular. İşte bu karşılıklı etkileşim üçüncü yasanın konusudur.
> Ekran (text, body): Etki ve tepki: eşit büyüklükte, zıt yönlü
- İki cisim etkileştiğinde kuvvetler çift olarak ortaya çıkar. Bunlar eşit büyüklükte ve zıt yönlüdür.
> Ekran (text, aside): Kuvvetler farklı cisimlere etki eder.
- En önemli ayrıntı şu: Ayağın kuvveti topa, topun kuvveti ise ayağa etki eder.
- Yani çiftin üyeleri aynı cisme değil, farklı cisimlere uygulanır.

**Sahne seg_02_sc1 (worked_example)**

> Ekran (text, title): Çözümlü örnek: Roket
> Ekran (text, body): Roket gazları aşağı iterse tepki kuvveti hangi cisme, hangi yönde etki eder?
- Şimdi bir roket düşün. Motoru çalışırken oluşan gazları aşağı doğru itiyor. Tepki kuvvetinin yönünü ve hangi cisme uygulandığını birlikte bulalım.
> Ekran (text, work): 1. Roketin gazlara kuvveti: aşağı
- Önce etkiyi seçelim: Roket gazlara aşağı yönlü kuvvet uygular. Bu kuvvetin etki ettiği cisim gazlardır.
> Ekran (text, work): 2. Gazların rokete kuvveti: yukarı
- Tepkiyi bulmak için cisimlerin rollerini değiştir. Gazlar da rokete yukarı yönlü kuvvet uygular. İki kuvvetin büyüklükleri eşittir.
> Ekran (text, work): Sonuç: Tepki rokete yukarı doğru etki eder.
- Sonuç olarak tepki kuvveti rokete yukarı doğru etki eder. Yeterli olduğunda roketin yükselmesini sağlar.
- Dikkat et: Kuvvetlerden biri gazlarda, diğeri rokettedir. Roket gazları iterken gazlar da aynı anda roketi iter.

**Sahne seg_02_sc2 (concept)**

> Ekran (text, title): Etki-tepki çevremizde
> Ekran (text, body): Sandık: El sandığı, sandık eli iter.
- Bir sandığı ittiğinde sandık da elini ters yönde iter. Sandık sessiz olabilir ama karşılık vermeyi iyi bilir.
> Ekran (text, body): Top: Top yeri, yer topu iter.
- Top yere çarptığında yere aşağı yönlü kuvvet uygular. Yer de topa yukarı yönlü kuvvet uygular; bu kuvvet topun sekmesini sağlayabilir.
- Yine kuvvetleri alan cisimler farklı: Birini yer, diğerini top hisseder.
> Ekran (text, body): Balon: Hava bir yöne, balon ters yöne
- Şişirilmiş balonun havası çıkarken balon havayı bir yöne iter, hava da balonu ters yöne iter. Rokette de gazlarla benzer bir etkileşim vardır.
> Ekran (text, body): Dron: Pervaneler havayı aşağı iter.
- Dronun pervaneleri ise havayı aşağı iter; hava da drona yukarı yönlü kuvvet uygular.

**Sahne seg_02_sc3 (concept)**

> Ekran (text, title): Eşit ve zıt: Peki dengeler mi?
> Ekran (text, aside): Eşit ve zıt olmak, aynı cisimde denge demek değildir.
- Deniz, ön testte eşit büyüklük ifadesi yanıltıcı görünmüş olabilir. Oysa etki ve tepkinin eşit büyüklükte olması doğrudur. Yanlış olan, aynı cisme etki ettiklerini söylemektir.
- Neden? Çünkü bu iki kuvvet farklı cisimler üzerindedir. Bu yüzden tek bir cismin kuvvetlerini toplarken birbirlerini dengelemezler.
> Ekran (text, body): Ayak topu iter; top ayağı iter.
- Ayak topu, top da ayağı iter. Topun hareketini incelerken ayağın topa uyguladığı kuvveti dikkate alırız; topun ayağa uyguladığını değil.
> Ekran (text, body): Her cismin net kuvveti ayrı değerlendirilir.
- Her cismin net kuvvetini kendi üzerindeki kuvvetler belirler. Bu kuvvet çifti, tek başına her iki cismin net kuvvetinin sıfır olduğunu göstermez; cisimler ivme de kazanabilir.
- Kuvvetlerin çiftler halinde ortaya çıktığını gördük. Şimdi bu kuvvetleri daha karmaşık sistemlerde nasıl analiz edeceğimize geçelim.

## seg_03 · c_kuvvet_diyagramlari_uygulama · detailed · hedef 125 sn · tema: —

**Sahne seg_03_sc0 (concept)**

> Ekran (text, title): Kuvvetleri görünür kılalım
- Deniz, bazen bir değil, birbirine bağlı birkaç cisimle uğraşırız. Kuvvetleri nasıl takip edip ortak ivmeyi bulacağız? Önce işe bir topu inceleyerek başlayalım.
> Ekran (text, body): Serbest cisim diyagramı: Cisme etki eden tüm kuvvetler
- Serbest cisim diyagramı, seçtiğimiz cisme etki eden bütün kuvvetleri gösterir. Her kuvvetin uygulama noktasını, yönünü ve büyüklüğünü belirtiriz. Böylece karmaşık sistemleri çözmek kolaylaşır.
- Duran top için yer çekimi aşağı, zeminin tepki kuvveti yukarı yönlüdür. Oklar eşit büyüklüktedir; top sessizce yerinde kalır.
- Diyagramda her oku topa etki eden ayrı bir kuvvet olarak düşün.

**Sahne seg_03_sc1 (worked_example)**

> Ekran (text, title): Bağlı topların ortak ivmesi
> Ekran (text, body): Sürtünmesiz yatay düzlemde, 2 kg ve 3 kg kütleli iki top iple bağlı. İkinci topa sağa doğru 15 N uygulanıyor. Ortak ivme kaçtır?
- Şimdi birbirine iple bağlı, hayli ağır iki futbol topu düşün. İp gergin kalsın ve ikisi birlikte hareket etsin. Uygulanan kuvvetle ortak ivmelerini bulalım.
> Ekran (text, work): Sistem: iki top birlikte
- İki topu tek bir sistem seçiyoruz. İpin toplara uyguladığı kuvvetler sistem içinde kalır; toplam dış kuvvete eklenmez.
> Ekran (latex, work): F_{\text{net,dış}}=15\,\mathrm{N}\quad(\text{sağa})
- Ağırlıklar ve zeminin tepkileri düşeyde dengelenir. Yatayda net dış kuvvet, sağa doğru on beş newtondur.
> Ekran (latex, work): m_{\text{toplam}}=2+3=5\,\mathrm{kg}
- Toplam kütle iki artı üç, yani beş kilogram. Yalnızca kuvvet uygulanan topu hesaba katmak veya kütleleri yanlış toplamak sonucu değiştirebilir.
> Ekran (latex, work): F_{\text{net,dış}}=m_{\text{toplam}}\,a
- Temel yasayı tüm sisteme uygularız: net dış kuvvet, toplam kütle ile ortak ivmenin çarpımıdır.
> Ekran (latex, work): a=\frac{15}{5}=3\,\mathrm{m/s^2}\quad(\text{sağa})
- On beşi beşe böleriz. Ortak ivme sağa doğru üç metre bölü saniye karedir.
- Yani sonuç bir değil, üçtür. Burada iki topun kütlesini birlikte kullanmak önemli.
> Ekran (text, aside): Sistem seçildiğinde toplam kütleyi kullan.
- Kısacası sistemin tamamını hızlandırıyoruz; hiçbir topu kütle hesabının dışında bırakma.

**Sahne seg_03_sc2 (concept)**

> Ekran (text, title): İvme ve hız aynı şey değil
> Ekran (text, body): İvme: hızın değişim oranı
- Peki ivmeyi bulunca hızı da bulmuş olur muyuz? Hayır. İvme, hızın nasıl değiştiğini anlatır; hızın değerini veya yönünü tek başına söylemez.
> Ekran (text, body): Aynı yön: hızlanma  |  Zıt yön: yavaşlama
- Hız ve ivme aynı yöndeyse cisim hızlanır; zıt yöndeyse yavaşlar. İkisini karşılaştırmak, hareketin hikâyesini anlamamızı sağlar.
- Mesela bir topu yukarı fırlat. Hava direncini ihmal edersek ivmesi uçuş boyunca aşağı yönlüdür.
> Ekran (text, body): Çıkış: hız yukarı, ivme aşağı  |  İniş: hız ve ivme aşağı
- Top çıkarken hızı yukarıdır ve yavaşlar. Tepede hızı bir an sıfırdır; ardından aşağı inerken hızlanır. İvmesiyse yön değiştirmez.
- Şimdi kuvvetleri diyagramlarla göstermeyi ve sistemlerde uygulamayı öğrendik. Sırada harekete karşı koyan önemli bir kuvvet var: sürtünme.

## seg_04 · c_surtunme_kuvveti · detailed · hedef 210 sn · tema: futbol

**Sahne seg_04_sc0 (concept)**

> Ekran (text, title): Sürtünme kuvveti ve yönü
- Deniz, çimde yuvarlanan bir futbol topu neden sonunda durur? Ya da bir kaykay yokuş aşağı inerken neden her zaman hızlanmaz? İşin içinde sürtünme var; görünmez bir fren gibi düşünebilirsin.
> Ekran (text, body): Temas eden yüzeyler: sürtünme kuvveti
- Sürtünme, temas eden yüzeylerin etkileşiminden doğar. Yüzeylerin pürüzlülüğü de bunda rol oynar.
> Ekran (text, body): Yönü: göreli harekete veya hareket eğilimine zıt
- Kuvvet, yüzeyler arasındaki harekete ya da hareket etme eğilimine ters yöndedir.
- Çimde kayan bir top için sürtünme geriye yönelir ve topu yavaşlatır. Tam yuvarlanan bir topun durmasında ise yuvarlanma direnci de rol oynar.

**Sahne seg_04_sc1 (worked_example)**

> Ekran (text, title): Kinetik sürtünmeyi hesaplayalım
> Ekran (text, body): Yatay zeminde kayan futbol topu: kütle 2 kg, kinetik sürtünme katsayısı 0,2. Sürtünme kaç N?
- Şimdi topun yatay zeminde kaydığını varsayalım. Kütlesi iki kilogram, kinetik sürtünme katsayısı sıfır virgül iki. Sürtünmeyi adım adım bulalım.
> Ekran (latex, work): F_{\text{s}}=k_{\text{k}}N
- Kinetik sürtünmenin büyüklüğü, katsayı ile yüzeyin dik tepki kuvvetinin çarpımıdır. Katsayı, temas eden yüzeylerin cinsine bağlıdır.
> Ekran (latex, work): N=mg=2\cdot 10=20\,\mathrm{N}
- Yer çekimi ivmesini on metre bölü saniye kare alalım. Başka düşey kuvvet yoksa düz zeminin tepkisi ağırlığa eşittir: yirmi newton.
- Bu eşitlik her durumda geçerli değildir. Örneğin eğik bir düzlemde tepki, ağırlığın yüzeye dik bileşeniyle ilişkilidir.
> Ekran (latex, work): F_{\text{s}}=0{,}2\cdot 20=4\,\mathrm{N}
- Sıfır virgül ikiyi yirmiyle çarptığında dört newton bulursun.
- Kuvvet, topun zemine göre kayma yönünün tersinedir. Sayıyı bulduk; yönü de takımda tutmayı unutma!

**Sahne seg_04_sc2 (concept)**

> Ekran (text, title): Statik ve kinetik sürtünme
> Ekran (text, body): Statik: kayma eğilimine karşı koyar
- Duran topa hafifçe dokunduğunu düşün. Temas noktasında kayma eğilimi varsa statik sürtünme buna karşı koyabilir. Duran her cisimde mutlaka sürtünme olması gerekmez.
> Ekran (latex, body): 0\leq F_{\text{statik}}\leq k_{\text{s}}N
- Statik sürtünme, ihtiyaç kadar büyür; ancak bir üst sınırı vardır. Uygulanan kuvvet yeterince büyüdüğünde temas yüzeyleri kaymaya başlar.
> Ekran (text, body): Kinetik: yüzeyler birbirine göre kayarken
- Top zeminde kayarken ise kinetik sürtünme kaymaya karşı koyar. Topun yalnızca hareket ediyor olması kaydığını göstermez; kaymadan yuvarlanma farklıdır.
- Grafikte yükselen bölüm statik sürtünmeyi, düşüşten sonraki yatay bölüm ise kinetik sürtünmeyi temsil ediyor.
> Ekran (latex, body): k_{\text{s}}>k_{\text{k}}\quad\text{genellikle}
- Ön testte katsayıların sırasını ters düşünmek kolaydı. Genellikle statik katsayı daha büyüktür; yani kaymayı başlatmak, sürdürmekten daha zor olabilir.
- Ama bu, statik sürtünmenin her an kinetikten büyük olduğu anlamına gelmez. Statik kuvvet, üst sınırına kadar değişebilir.

**Sahne seg_04_sc3 (worked_example)**

> Ekran (text, title): Duvar ve üst üste cisimler
> Ekran (text, body): 1 kg top duvara yatay 40 N kuvvetle bastırılıyor. Statik katsayı 0,4. Top dengede kalır mı?
- Deniz, bir kilogramlık topu duvara yatay olarak kırk newtonla bastıralım. Statik sürtünme katsayısı sıfır virgül dört olsun. Topun kaymadan dengede kalıp kalamayacağını inceleyelim.
> Ekran (latex, work): N=40\,\mathrm{N}
- Yatay dengede duvarın tepki kuvveti, bastırma kuvvetine eşittir: kırk newton. Burada tepki, topun ağırlığına eşit değildir.
> Ekran (latex, work): mg=1\cdot 10=10\,\mathrm{N}
- Yer çekimi ivmesini yine on alırsak topun ağırlığı aşağı yönlü on newtondur. Denge için sürtünme yukarı yönlü on newton olmalıdır.
> Ekran (latex, work): F_{\text{statik,max}}=0{,}4\cdot 40=16\,\mathrm{N}
- Maksimum statik sürtünme ise on altı newton. Gereken on newton bu sınırı aşmıyor.
> Ekran (latex, work): F_{\text{statik}}=10\,\mathrm{N}\ \text{yukarı}
- Dolayısıyla top dengede kalabilir; gerçek sürtünme on altı değil, gereken on newtondur.
- Şimdi üst üste duran iki cisim düşün. Üstteki cismi yatayda hızlandıran tek kuvvet sürtünmeyse, kaymadan birlikte hareket için gereken kuvvet maksimum statik sürtünmeyi aşamaz.
> Ekran (latex, work): a_{\max}=k_{\text{s}}g
- Yatay yüzeyde üstteki cisme başka yatay kuvvet etki etmiyorsa maksimum ortak ivme, statik katsayı ile yer çekimi ivmesinin çarpımıdır. Daha büyük ivmede cisimler kayar.

**Sahne seg_04_sc4 (summary)**

> Ekran (text, title): Sürtünmeyi hatırla
> Ekran (text, body): Sürtünme, göreli harekete veya kayma eğilimine karşıdır.
- Sürtünme, yüzeyler arasındaki kaymaya veya kayma eğilimine karşıdır.
> Ekran (latex, body): F_{\text{kinetik}}=k_{\text{k}}N,\quad F_{\text{statik,max}}=k_{\text{s}}N
- Kinetik kuvveti ve statik kuvvetin üst sınırını katsayı ile tepkinin çarpımından bulursun.
- Statik sürtünme kayma yokken, kinetik sürtünme kayma varken etkindir. Statik katsayı genellikle daha büyüktür.
- Artık Newton yasalarının günlük hayattaki özel durum uygulamalarına geçebiliriz.

## seg_05 · c_ozel_durum_uygulamalari · detailed · hedef 115 sn · tema: —

**Sahne seg_05_sc0 (worked_example)**

> Ekran (text, title): İvmeli araçta asılı cisim
> Ekran (text, body): İleri hızlanan otobüsteki tutacak neden geriye sapar?
- Deniz, öğrendiğimiz yasalar asansörde ve hareketli araçlarda da iş başında. İleri hızlanan bir otobüste asılı tutacağı düşün. Otobüs hızlanırken tutacak neden geriye sapar?
- Tutacak, hareket durumunu koruma eğilimi nedeniyle otobüse göre geride kalır. Sanki otobüse yetişmeye çalışıyor!
> Ekran (text, work): İpin yatay kuvveti: ileriye
- İp eğildiğinde tutacağı ileri doğru da çeker. Böylece tutacak otobüsle birlikte ileri ivmelenir.
> Ekran (text, work): Net kuvvet sıfır değil; ivmeyle aynı yönde.
- Burada net kuvvetin sıfır olduğunu düşünmek kolaydır. Ama tutacak ivmelendiği için net kuvvet sıfır değildir; ileri yönlüdür.
- Sapma yönü ile net kuvvetin yönünü karıştırma: Biri geriye, diğeri ileriye.
> Ekran (latex, work): \tan\theta=\frac{a}{g}
- Sallanma yatıştığında düşeyle yapılan açının tanjantı, araç ivmesinin yer çekimi ivmesine oranıdır. İvme büyüdükçe sapma açısı da büyür.
> Ekran (text, work): Sapma, araç ivmesine zıt yönde.
- Sonuç: Tutacak ivmenin tersine sapar. İleri giden otobüs yavaşlarsa ivme geriye, sapma ise ileriye olur.
- Yönü bulurken hızlanma ve yavaşlamayı ayırt et.

**Sahne seg_05_sc1 (worked_example)**

> Ekran (text, title): Asansörde görünür ağırlık
> Ekran (text, body): Asansörde basküle çıkan kişinin ölçümü nasıl değişir?
- Şimdi asansörde bir basküle çıktığını düşün, Deniz. Baskülün gösterdiği değer, asansör ivmelendiğinde değişebilir. Sen sihirli biçimde değişmiyorsun!
> Ekran (text, work): Görünür ağırlık: baskülün uyguladığı kuvvet
- Görünür ağırlık, baskülün sana uyguladığı kuvvettir. Kütlen ve gerçek ağırlığın aynı kalır.
> Ekran (latex, work): a=0:\quad N=mg
- Asansör duruyorsa veya sabit hızla gidiyorsa ivme sıfırdır. Baskül kuvveti gerçek ağırlığına eşittir.
> Ekran (latex, work): \text{Yukarı ivme:}\quad N=mg+ma
- Yukarı hızlanırken veya aşağı inerken yavaşlarken ivme yukarıdır. Baskül kuvveti artar; gerçek ağırlığa kütle ile ivmenin çarpımı eklenir.
> Ekran (latex, work): \text{Aşağı ivme:}\quad N=mg-ma
- Yukarı çıkarken yavaşlarsan veya aşağı hızlanırsan ivme aşağıdır. Bu kez görünür ağırlık azalır.
> Ekran (text, aside): Artan baskül değeri, artan kütle demek değildir.
- Bir su kabının basküldeki kilogram gösterimi artarsa suyun kütlesi artmış olmaz. Artış, yukarı yönlü ivmeye işaret eder.
- Örneğin yukarı hızlanma bunu sağlar; aşağı sabit hızlı hareket ise sağlamaz.
> Ekran (text, work): Ölçümde değişimi belirleyen: ivmenin yönü
- Yani yalnızca hareket yönüne değil, ivmenin yönüne bak.
- Böylece baskülün ne göstereceğini güvenle yorumlayabilirsin.
