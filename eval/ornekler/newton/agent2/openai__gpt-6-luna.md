# Senaryo (Agent 2): openai__gpt-6-luna

## seg_00 · tema: Futbol

Giriş: Bir futbol topuna vurduktan sonra, topa artık dokunmadığın hâlde neden bir süre hareket ettiğini hiç düşündün mü?

- **concept** (38 sn): Önce gündelik hareketten yola çıkarak eylemsizliği ve net kuvvet sıfırken hareket durumunun değişmediğini tanıtmak.
    - Net kuvvet sıfırsa cismin hızı değişmez: duran cisim durur, hareketli cisim sabit hızla ve doğrultuda ilerler.
    - Eylemsizlik, cismin mevcut hareket durumunu koruma eğilimidir.
    - Ön testteki karışıklığı düzelt: bu eğilimin adı kuvvet değil, eylemsizliktir.
    - _örnek:_ Topa vurduktan sonra hareketini sürdüren top, futbol temasıyla eylemsizliğe örnek olur.
    - _görsel:_ Bir futbol topunun önce duran, sonra sabit hızla ilerleyen iki hâlini ve topa etki eden net kuvvetin sıfır olduğunu gösteren basit şema.
- **worked_example** (42 sn): Kütlenin eylemsizlik ölçüsü olduğunu adım adım açıklamak ve iki cismin hareket durumunu değiştirme zorluğunu karşılaştırmak.
    - Eylemsizlik hem durgunluğu hem sabit hızlı hareketi koruma eğilimidir.
    - Kütle, eylemsizliğin ölçüsüdür; kütlesi büyük cisimlerin hareket durumunu değiştirmek daha zordur.
    - Karşılaştırırken aynı koşullarda hangi cismin hareketini değiştirmek için daha fazla zorlanacağını düşün.
    - _örnek:_ Aynı zeminde duran hafif bir top ile ağır bir yük gemisini harekete geçirmeyi karşılaştır; ağır olanın hareket durumunu değiştirmek daha zordur.
- **concept** (40 sn): Eylemsizliğin gündelik sonuçlarını ve ani frenlemede emniyet sistemlerinin rolünü açıklamak.
    - Motorları kapatılan yük gemisi eylemsizlik nedeniyle bir süre ilerlemeyi sürdürür.
    - Araç ani fren yaptığında yolcuların öne savrulması, hareket durumlarını koruma eğilimlerinden kaynaklanır.
    - Emniyet kemeri yolcuyu durduracak kuvveti sağlar; hava yastığı kuvveti daha geniş alana yayar ve durma süresini artırır.
    - _örnek:_ Ani fren yapan bir otomobilde emniyet kemerinin yolcunun ileri hareketini durdurmasına bak.
- **summary** (22 sn): Eylemsizliğin tanımını, kütleyle ilişkisini ve gündelik örneklerini kısa bir kontrolle pekiştirmek.
    - Net kuvvet sıfırsa hız değişmez; durgunluk veya sabit hızlı doğrusal hareket korunur.
    - Kütle büyüdükçe eylemsizlik artar.
    - Ön testte aranan kavram eylemsizliktir; kuvvet, hareket durumunu değiştiren etkileşimdir.

Geçiş: Net kuvvetin sıfır olduğu durumu eylemsizlikle açıkladık; şimdi net kuvvet sıfır değilse hareketin nasıl değiştiğine bakalım.

## seg_01 · tema: —

Giriş: Bir futbol topuna daha sert vurduğunda neden daha çok hızlandığını, ama aynı vuruşun ağır bir cisimde neden daha az değişim yarattığını düşünelim.

- **concept** (40 sn): Gündelik kuvvet-hareket sezgisinden başlayarak ikinci yasanın formülünü ve temel anlamını kurmak.
    - Net kuvvet, cisme etki eden kuvvetlerin bileşkesidir; net kuvvet varsa cisim ivme kazanır.
    - Newton'ın Temel Yasası: F_net = m·a.
    - İvme hızın değişimidir; hızlanma, yavaşlama veya yön değişikliği net kuvvetle ilişkilidir.
    - _örnek:_ Aynı futbol topuna daha büyük net kuvvet uygulandığında ivmesinin nasıl değişeceğini düşün.
- **worked_example** (55 sn): F_net = m·a bağıntısını adım adım kullanarak ivme bulmayı ve kuvvet-kütle ilişkisini karşılaştırmayla göstermeyi öğretmek.
    - Önce net kuvveti ve kütleyi belirle; ardından a = F_net/m ile hesapla.
    - Net kuvvet arttıkça aynı kütlede ivme artar; kütle arttıkça aynı net kuvvette ivme azalır.
    - Hesapta kuvvet ve kütleyi doğru birimleriyle kullan.
    - _örnek:_ 10 kg'lık bir cisme 20 N net kuvvet uygulanırsa a = 20/10 = 2 m/s² olur; aynı kuvvet 20 kg'lık cisme uygulanırsa ivme 1 m/s² olur.
- **concept** (40 sn): SI birimlerini ve kuvvet-ivme vektörlerinin yön ilişkisini açıklayarak ön testteki yön yanılgısını düzeltmek.
    - SI birimleri: kütle kg, ivme m/s², kuvvet N; 1 N = 1 kg·m/s².
    - Net kuvvet ve ivme aynı yöndedir; zıt yönlü oldukları iddiası yanlıştır.
    - Kuvvet ve ivme yönü olan vektörel büyüklüklerdir.
    - _örnek:_ Net kuvvet sağa doğruysa ivme de sağa doğrudur; cisim o anda sola gidiyor olsa bile yavaşlayabilir.
    - _görsel:_ Sağa yönelen net kuvvet ve ivme oklarını, sola yönelen mevcut hız oku ile birlikte gösteren küçük yön şeması.
- **worked_example** (48 sn): Net kuvvet-ivme grafiğinin eğimini adım adım yorumlayarak kütlenin nasıl bulunduğunu öğretmek.
    - Grafikte yatay eksen ivme a, düşey eksen net kuvvet F_net ise doğrunun eğimi F/a'dır.
    - F_net = m·a olduğundan eğim m kütlesini verir; hız vermez.
    - Ön testteki hatayı düzelt: doğru grafiğin eğimi kütledir.
    - _örnek:_ Grafikte a = 2 m/s² iken F_net = 10 N ise eğim 10/2 = 5 kg olur.
- **summary** (32 sn): Formülü, yön kuralını, birimleri ve grafik eğiminin anlamını bir arada toparlamak.
    - F_net = m·a; a = F_net/m.
    - Net kuvvet ve ivme aynı yönlüdür; ivme kuvvetle doğru, kütleyle ters orantılıdır.
    - F_net-a grafiğinin eğimi kütleyi verir: m = F_net/a.

Geçiş: Net kuvvet ile ivme arasındaki ilişkiyi kurduk; sırada, cisimlerin birbirine uyguladığı kuvvet çiftlerine bakalım.

## seg_02 · tema: Futbol

Giriş: Bir futbol topu yere çarptığında top yere kuvvet uygular; peki yerde topa ne olur?

- **concept** (42 sn): İki cisim etkileşirken oluşan eşit ve zıt kuvvet çiftini adım adım tanımlamak.
    - Bir cisim diğerine kuvvet uyguladığında, diğer cisim de ilkine kuvvet uygular.
    - Etki ve tepki kuvvetleri eşit büyüklükte, zıt yönlü ve farklı cisimler üzerindedir.
    - Kuvvet çiftini belirlerken her kuvvetin hangi cisme etki ettiğini açıkça adlandır.
    - _örnek:_ Top yere kuvvet uygular; yer de topa eşit büyüklükte ve zıt yönde kuvvet uygular.
    - _görsel:_ Top ve zemin üzerinde ayrı ayrı çizilmiş, eşit uzunlukta ve zıt yönlü kuvvet okları.
- **concept** (35 sn): Etki-tepki çiftlerinin farklı gündelik ve teknolojik hareketlerde nasıl görüldüğünü örneklerle açıklamak.
    - Sandığı iterken sandık da ele ters yönde kuvvet uygular; yere çarpan top tepki kuvvetiyle seker.
    - Balondan hava bir yönde çıkarken balon ters yönde hareket eder.
    - Roketler ve dronlar, dışarı itilen gaz ya da hava ile ters yöndeki hareket arasındaki etkileşimden yararlanır.
    - _örnek:_ Havası bir yönden çıkan şişirilmiş balonun ters yönde ilerlemesini gözlemle.
- **worked_example** (48 sn): Etki-tepki kuvvetlerinin birbirini dengelemediğini cisimleri ayrı ayrı inceleyerek göstermek ve ön test yanılgısını düzeltmek.
    - Topun yere uyguladığı kuvvet yerde; yerin topa uyguladığı kuvvet toptadır.
    - Farklı cisimlerde olduklarından bu kuvvetler tek bir cismin net kuvvetinde birbirini götürmez.
    - Ön testteki yanılgının doğrusu: etki ve tepki aynı cisim üzerinde değil, farklı cisimler üzerinde etki eder.
    - _örnek:_ Top için yalnızca topa etki eden kuvvetleri, yer için yalnızca yere etki eden kuvvetleri ayrı ayrı listele; iki etki-tepki okunu aynı cisimde toplama.
- **summary** (22 sn): Etki-tepki kuvvet çiftlerini tanıma ve net kuvvet hesabında cisimleri ayrı ele alma kuralını pekiştirmek.
    - Etki-tepki: eşit büyüklük, zıt yön, farklı cisimler.
    - Farklı cisimlerde oldukları için birbirlerini dengelemezler.
    - Kuvvet diyagramı çizerken her cisim için kuvvetleri ayrı göster.

Geçiş: Etki-tepki kuvvetlerinin ayrı cisimlerde olduğunu gördük; şimdi kuvvetleri cisimlere göre düzenleyip sistemlerde ivmeyi bulalım.

## seg_03 · tema: —

Giriş: Birbirine iple bağlı iki cismi çekerken, hangi kuvvetlerin tüm sistemi hızlandırdığını bulmak için önce kuvvetleri görünür hâle getirelim.

- **concept** (28 sn): Serbest cisim diyagramının neyi gösterdiğini tanıtıp kuvvet analizini düzenli hâle getirmek.
    - Diyagramda seçilen cisme veya sistemdeki her cisme etki eden kuvvetler gösterilir.
    - Kuvvetlerin yönü, uygulama noktası ve varsa büyüklüğü belirtilir.
    - Etki-tepki kuvvetlerini farklı cisimlerin diyagramlarına yerleştir.
    - _örnek:_ İple bağlı iki cismi ayrı kutular olarak çizip her birine etki eden kuvvetleri oklarla göster.
    - _görsel:_ İple bağlı iki cismin ayrı serbest cisim diyagramları ve tüm sistemi çevreleyen dış kuvvet oku.
- **worked_example** (53 sn): İple bağlı cisimlerden oluşan sisteme net kuvvet ve toplam kütle üzerinden temel yasayı adım adım uygulamak.
    - Sistem olarak iki cismi birlikte ele al; ip gerilmesi sistem içi kuvvettir ve toplam sistem hesabında iç kuvvetler olarak değerlendirilir.
    - Dış net kuvvet 15 N, toplam kütle 2 + 3 = 5 kg olduğundan a = 15/5 = 3 m/s².
    - Ön testteki 1 m/s² yanlıştır; toplam kütleyi kullanarak doğru ivme 3 m/s² bulunur.
    - _örnek:_ Sürtünmesiz düzlemde 2 kg ve 3 kg cisimler iple bağlıyken 15 N dış kuvvet uygulanır: a = F_net/m_toplam = 15/5 = 3 m/s².
- **concept** (32 sn): Bulunan ivmenin hızla ilişkisini ayırt ederek ivme yönünden hız değişimini yorumlamak.
    - İvme hızdaki değişim oranıdır; hızın kendisini veya yönünü tek başına vermez.
    - İvme ve hız aynı yöndeyse cisim hızlanır; zıt yöndeyse yavaşlar.
    - İvme yönünü net kuvvetten, hızın yönünü ise hareket bilgisinden ayrı belirle.
    - _örnek:_ Sağa giden bir cisme sola doğru ivme etki ederse cisim önce yavaşlar.

Geçiş: Sistem için kuvvetleri ayırmayı öğrendik; şimdi bu kuvvetlerden birini, sürtünmeyi, daha yakından inceleyelim.

## seg_04 · tema: Futbol

Giriş: Bir futbol topu çimde yuvarlanırken yavaşlar; pürüzsüz zeminde ise daha uzun süre gider—bu farkta sürtünmenin payı var.

- **concept** (30 sn): Sürtünmenin hareket veya hareket etme eğilimine göre yönünü gündelik sezgiyle tanıtmak.
    - Sürtünme, temas eden yüzeyler arasındaki etkileşimden doğar.
    - Hareket eden cisimde sürtünme hareket yönünün tersinedir; durgun cisimde hareket etme eğilimine karşı koyar.
    - Sürtünme her durumda hareketi engellese de yönü belirlerken gerçek hareketi veya hareket etme eğilimini esas al.
    - _örnek:_ Çimde yuvarlanan futbol topuna hareket yönünün tersine sürtünme etki eder.
- **worked_example** (42 sn): Sürtünme kuvvetinin büyüklüğünü normal kuvvet ve katsayıyla hesaplamayı adım adım göstermek.
    - Kinetik sürtünme için F_s = k·N bağıntısını kullan.
    - Yatay düzlemde normal kuvvet N çoğu durumda ağırlık mg'ye eşittir; özel durumlarda normal kuvvet ayrıca bulunmalıdır.
    - Önce N'yi belirle, sonra uygun sürtünme katsayısıyla çarp.
    - _örnek:_ Yatay zeminde N = 20 N ve k = 0,2 ise kinetik sürtünme F_s = 0,2·20 = 4 N olur.
    - _görsel:_ Yatay düzlemde cisme etki eden ağırlık, normal kuvvet ve harekete zıt sürtünme okları.
- **worked_example** (45 sn): Statik ve kinetik sürtünmeyi karşılaştırmak, maksimum statik sürtünmeyi açıklamak ve ön testteki katsayı yanılgısını düzeltmek.
    - Durgun cisimde statik sürtünme, hareket ettirmeye çalışan kuvvete eşit ve zıt yönde değişir; üst sınırı F_smax = k_s·N'dir.
    - Hareketli cisimde kinetik sürtünme F_s = k_k·N olarak modellenir.
    - Genellikle k_s > k_k; ön testteki k_s < k_k seçimi yanlıştır.
    - _örnek:_ Duran bir kutuyu itiş önce statik sürtünmeyle dengelenir; yeterince büyük itişle kutu hareket edince kinetik sürtünme devreye girer.
- **worked_example** (50 sn): Düşey duvara bastırılan cisim ve üst üste cisimlerde sürtünme analizinin nasıl kurulacağını adım adım planlamak.
    - Düşey duvara yatay F kuvvetiyle bastırılan cisimde normal kuvvet N = F olur; sürtünme cismin aşağı kayma eğilimine karşı koyabilir.
    - Üst üste cisimlerde temas sürtünmesi, cisimlerin birlikte hareket etmesini sağlayabilir.
    - Birlikte hareket için her cismi ve sistemi ayrı incele; gereken sürtünmeyi sistemin sağlayabileceği sınırla karşılaştır.
    - _örnek:_ Duvara bastırılan cismin aşağı kaymaması için yukarı yönlü statik sürtünmenin ağırlığı dengelemesi gerekir.
- **summary** (28 sn): Sürtünmenin yönünü, büyüklüğünü ve statik-kinetik ayrımını kısa bir kontrolle toparlamak.
    - Sürtünme hareketi veya hareket etme eğilimini engeller; F_s = k·N.
    - Statik sürtünme durgun cisimde, kinetik sürtünme hareketli cisimde etkilidir.
    - Genellikle k_s > k_k; özel sistemlerde normal kuvveti ve her cismin kuvvetlerini ayrı belirle.

Geçiş: Sürtünmeyi kuvvet denklemine katmayı öğrendik; şimdi ivmeli araç ve asansör örneklerinde kuvvet analizini uygulayalım.

## seg_05 · tema: —

Giriş: Otobüs hızlanınca tutacağın geriye sallanması ve asansörde baskül değerinin değişmesi, ivmenin günlük hayattaki iki görünür sonucudur.

- **worked_example** (52 sn): İvmeli araçta asılı cismin sapma yönünü ve açı bağıntısını adım adım açıklayıp ön testteki yön yanılgısını düzeltmek.
    - Araç hızlanırken asılı cisim geriye, araç yavaşlarken ileriye sapar.
    - Sapma, araç ivmesinin yönünün tersine doğrudur; tutacağa etkiyen kuvvetleri ve ivmeyi sıfır varsayma.
    - Açı için tanθ = a/g bağıntısı kullanılır; a araç ivmesinin, g yer çekimi ivmesinin büyüklüğüdür.
    - _örnek:_ Otobüs ileri yönde hızlanıyorsa asılı tutacak geriye sapar; araç ivmesi ile sapma yönü zıttır.
    - _görsel:_ İleri yönde ivmelenen araçta asılı cismin geriye sapmasını ve tanθ = a/g üçgenini gösteren şema.
- **worked_example** (50 sn): Asansör ivmesinin görünür ağırlığı nasıl değiştirdiğini yönlere göre ayırmak ve ön testteki baskül yanılgısını düzeltmek.
    - Yukarı ivmede T = mg + ma; görünür ağırlık artar.
    - Aşağı ivmede T = mg − ma; görünür ağırlık azalır; dururken veya sabit hızda T = mg.
    - Ön testte 500 g'den 600 g'ye artış için asansör yukarı yönde hızlanmalıdır; aşağı yönde sabit hız görünür ağırlığı değiştirmez.
    - _örnek:_ Baskül değeri artıyorsa net ivme yukarı yönlüdür; asansör yukarı hızlanıyor veya aşağı yavaşlıyor olabilir.
- **summary** (20 sn): Araç ve asansör örneklerinde belirleyici olanın hız değil ivme yönü olduğunu pekiştirmek.
    - Asılı cismin sapma yönü araç ivmesinin tersidir ve tanθ = a/g ile ilişkilidir.
    - Görünür ağırlık yukarı ivmede artar, aşağı ivmede azalır.
    - Sabit hızda ivme sıfır olduğundan görünür ağırlık gerçek ağırlığa eşittir.
