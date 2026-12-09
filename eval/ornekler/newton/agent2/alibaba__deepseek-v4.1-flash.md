# Senaryo (Agent 2): alibaba__deepseek-v4.1-flash

## seg_00 · tema: futbol

Giriş: Bir futbol maçında topa vurduğunda ne olur? Ya da ani bir fren yaptığında vücudun neden öne doğru savrulur?

- **concept** (40 sn): Eylemsizlik kavramını günlük hayattan bir örnekle sezdirmek ve tanımını vermek.
    - Net kuvvet sıfırsa cisim duruyorsa durmaya devam eder, hareket ediyorsa sabit hızla hareketini sürdürür.
    - Bu duruma eylemsizlik denir.
    - Eylemsizlik, cismin mevcut hareket durumunu koruma eğilimidir.
    - _örnek:_ Futbol topu yerde dururken kendiliğinden hareket etmez; ancak ona vurursan (net kuvvet uygularsan) hareket eder.
    - _görsel:_ Bir futbol topu ve onu durdurmaya çalışan bir oyuncu; topun hareketsizliği ve hareketi arasındaki farkı gösteren bir görsel.
- **concept** (40 sn): Kütlenin eylemsizliğin ölçüsü olduğunu açıklamak ve ön testteki hatayı düzeltmek.
    - Bir cismin kütlesi, o cismin eylemsizliğinin bir ölçüsüdür.
    - Kütle büyükse hareket durumunu değiştirmek zorlaşır.
    - Kuvvet, eylemsizlik değil; eylemsizliği yenmek için gereken etkidir.
    - _örnek:_ Ağır bir futbolcu ile hafif bir futbolcuya aynı kuvveti uygularsan, hafif olan daha kolay hızlanır.
- **worked_example** (70 sn): Eylemsizliği günlük hayattan bir örnekle adım adım çözümlemek.
    - Otobüs ani fren yaptığında yolcuların öne savrulması eylemsizliktir.
    - Emniyet kemeri ve hava yastığı bu etkiyi azaltır.
    - Hava yastığı kuvveti geniş alana yayar, durma süresini artırır.
    - _örnek:_ Fren yapan bir otobüste ayakta duran bir yolcu, otobüs dururken kendi hareketini sürdürmek ister ve öne savrulur.
    - _görsel:_ Fren yapan bir otobüs ve içindeki yolcunun öne savrulması; emniyet kemeri ve hava yastığının devreye girişi.

Geçiş: Peki bir cismin hareketini değiştirmek için gereken kuvvet ile kütlesi arasında nasıl bir ilişki var? İşte burada Newton'ın İkinci Yasası devreye giriyor.

## seg_01 · tema: —

Giriş: Futbol topuna vurduğunda top neden hızlanır? Ya da aynı kuvvetle ağır ve hafif toplara vurduğunda neden farklı hızlanırlar?

- **concept** (40 sn): Newton'ın İkinci Yasası'nın tanımını ve formülünü vermek.
    - Net kuvvet etkisindeki cisimler ivmeli hareket yapar.
    - F_net = m · a formülü ile ifade edilir.
    - Net kuvvet, kütle ve ivmenin çarpımına eşittir.
    - _örnek:_ Futbol topuna 10 N kuvvet uygulandığında, topun kütlesi 0,5 kg ise ivmesi 20 m/s² olur.
    - _görsel:_ Bir futbol topuna kuvvet uygulayan ayak ve topun ivmelenmesini gösteren oklar.
- **concept** (40 sn): Kütle ve ivme arasındaki ilişkiyi açıklamak; ön testteki hatayı düzeltmek.
    - İvme, net kuvvetle doğru orantılıdır.
    - İvme, kütleyle ters orantılıdır.
    - Net kuvvet ve ivme her zaman aynı yönlüdür (zıt yönlü değildir).
    - _örnek:_ Aynı kuvvetle ağır ve hafif bir futbol topuna vurulduğunda hafif top daha çok ivme kazanır.
- **concept** (30 sn): Kuvvet, kütle ve ivmenin birimlerini ve vektörel büyüklük olduklarını belirtmek.
    - Kütle birimi kilogram (kg), ivme birimi metre/saniye kare (m/s²), kuvvet birimi Newton (N)'dır.
    - Kuvvet ve ivme vektörel büyüklüklerdir, aynı yönlüdür.
    - _örnek:_ 5 N'luk kuvvet, 2 kg'lık cisme 2,5 m/s² ivme kazandırır.
- **concept** (45 sn): Net kuvvet-ivme grafiğinin eğiminin kütleyi verdiğini açıklamak ve ön testteki hatayı düzeltmek.
    - Net kuvvet-ivme grafiği orijinden geçen bir doğrudur.
    - Doğrunun eğimi kütleyi verir: tanα = F/a = m.
    - Grafiğin eğimi hızı değil, kütleyi temsil eder.
    - _örnek:_ Bir deneyde net kuvvet-ivme grafiği çizildiğinde, eğim 2 kg çıkıyorsa cismin kütlesi 2 kg'dır.
    - _görsel:_ Net kuvvet-ivme grafiği; yatay eksende ivme, düşey eksende net kuvvet, eğim kütleyi gösteriyor.
- **worked_example** (50 sn): İkinci yasayı kullanarak adım adım bir problem çözmek.
    - Verilenler: kütle 2 kg, net kuvvet 10 N.
    - Formül: F_net = m · a → a = F_net / m.
    - Hesaplama: a = 10 / 2 = 5 m/s².
    - _örnek:_ 2 kg kütleli bir futbol topuna 10 N kuvvet uygulanırsa ivmesi 5 m/s² olur.

Geçiş: Peki bir cisim diğerine kuvvet uyguladığında, diğer cisim de ona bir kuvvet uygular mı? İşte Newton'ın Üçüncü Yasası tam da bunu açıklar.

## seg_02 · tema: futbol

Giriş: Bir futbolcu topa vurduğunda ayağı topa kuvvet uygular; peki top da ayağına kuvvet uygular mı?

- **concept** (40 sn): Etki-tepki kuvvetlerinin tanımını ve özelliklerini açıklamak.
    - İki cisim etkileştiğinde, biri diğerine etki, diğeri de ona tepki uygular.
    - Etki ve tepki eşit büyüklükte, zıt yönlü ve farklı cisimler üzerindedir.
    - F_etki = -F_tepki.
    - _örnek:_ Futbolcu topa vurduğunda ayağı topa kuvvet uygular (etki), top da ayağına eşit ve zıt yönde kuvvet uygular (tepki).
    - _görsel:_ Bir futbolcunun ayağı ve top arasındaki etki-tepki kuvvetlerini gösteren oklar.
- **concept** (40 sn): Etki-tepki kuvvetlerinin bileşkesinin sıfır olmadığını, ön testteki hatayı düzelterek açıklamak.
    - Etki ve tepki kuvvetleri farklı cisimler üzerinde olduğu için birbirini dengelemez.
    - Bileşkeleri sıfır değildir; her kuvvet kendi cisminde ivme oluşturabilir.
    - Ön testteki 'aynı cisim üzerinde etki eder' ifadesi yanlıştır.
    - _örnek:_ Futbolcu topa vurduğunda top hızlanırken, futbolcunun ayağı da geriye doğru bir kuvvet hisseder; bu iki kuvvet farklı cisimler üzerindedir.
- **worked_example** (70 sn): Etki-tepki yasasını günlük hayattan örneklerle adım adım incelemek.
    - Sandığı iterken sandık da elimize zıt yönde kuvvet uygular.
    - Top yere çarptığında yer topa tepki uygular, top seker.
    - Balonun havası çıkarken balon ters yönde hareket eder; roketler de aynı prensiple çalışır.
    - _örnek:_ Şişirilmiş bir balonun ağzı açıldığında hava bir yöne çıkar, balon ters yöne gider.
    - _görsel:_ Havası boşalan bir balon ve zıt yönde hareketi; ayrıca bir roketin fırlatılışı.

Geçiş: Peki bir sistemdeki tüm kuvvetleri nasıl gösterebiliriz ve bu kuvvetlerden yararlanarak ivmeyi nasıl buluruz? İşte kuvvet diyagramları tam da bunun için var.

## seg_03 · tema: —

Giriş: Bir futbol takımının sahada nasıl dizildiğini düşün: her oyuncunun yeri ve görevi bellidir. Kuvvet diyagramları da tıpkı bir taktik tahtası gibi, kuvvetlerin nerede ve nasıl etki ettiğini gösterir.

- **concept** (30 sn): Serbest cisim diyagramının ne olduğunu ve önemini açıklamak.
    - Serbest cisim diyagramı, bir cisme etki eden tüm kuvvetleri gösterir.
    - Kuvvetlerin yönü, büyüklüğü ve uygulama noktası belirtilir.
    - Karmaşık sistemlerde kuvvet analizini kolaylaştırır.
    - _örnek:_ Bir futbol topuna etki eden yerçekimi, hava direnci ve tekme kuvveti bir serbest cisim diyagramında gösterilebilir.
    - _görsel:_ Bir futbol topu üzerinde gösterilen kuvvet okları: yerçekimi aşağı, tekme kuvveti ileri, hava direnci geri.
- **worked_example** (50 sn): Sistemler için temel yasayı kullanarak ivme hesaplamayı adım adım göstermek; ön testteki hatayı düzeltmek.
    - Sistemin toplam kütlesi m_toplam = 2 kg + 3 kg = 5 kg.
    - Net kuvvet 15 N'dir.
    - İvme a = F_net / m_toplam = 15 / 5 = 3 m/s².
    - Ön testte 1 m/s² seçilmiş; doğrusu 3 m/s² olmalı.
    - _örnek:_ Sürtünmesiz yatay düzlemde 2 kg ve 3 kg'lık cisimler 15 N'luk kuvvetle çekilirse sistemin ivmesi 3 m/s² olur.
- **concept** (35 sn): İvme ve hız arasındaki ilişkiyi açıklamak.
    - İvme, hızdaki değişim oranıdır; hızın kendisini vermez.
    - İvme ile hız aynı yönlüyse cisim hızlanır.
    - İvme ile hız zıt yönlüyse cisim yavaşlar.
    - _örnek:_ Futbol topu yukarı fırlatıldığında hız yukarı, ivme aşağı olduğu için top yavaşlar.

Geçiş: Şimdiye kadar kuvvetlerin hareketi nasıl değiştirdiğini gördük; peki sürtünme kuvveti bu tabloda nerede? Bir sonraki segmentte sürtünmeyi inceleyeceğiz.

## seg_04 · tema: futbol

Giriş: Halı sahada top sürerken neden bir süre sonra top yavaşlar? Ya da kayarak yaptığın müdahalede neden yere sürtünürsün?

- **concept** (30 sn): Sürtünme kuvvetinin tanımını ve yönünü açıklamak.
    - Sürtünme kuvveti, hareket eden veya hareket etmeye çalışan cisme zıt yönde etki eder.
    - Yüzeyler arasındaki etkileşimden kaynaklanır.
    - _örnek:_ Futbol topu çimende yuvarlanırken sürtünme kuvveti hareket yönünün tersinedir.
    - _görsel:_ Çimende yuvarlanan bir futbol topu ve topa zıt yönde etki eden sürtünme kuvveti oku.
- **worked_example** (45 sn): Sürtünme kuvvetinin büyüklüğünü hesaplamayı adım adım göstermek.
    - Sürtünme kuvveti F_s = k · N formülüyle hesaplanır.
    - N, zeminin cisme uyguladığı tepki kuvvetidir; yatay zeminde N = m · g.
    - Örnek: k = 0,2, m = 10 kg, g = 10 m/s² → N = 100 N, F_s = 0,2 · 100 = 20 N.
    - _örnek:_ 10 kg'lık bir futbol topu (veya kızak) çimende kayarken sürtünme katsayısı 0,2 ise sürtünme kuvveti 20 N olur.
- **concept** (50 sn): Statik ve kinetik sürtünme arasındaki farkı ve katsayı ilişkisini açıklamak; ön testteki hatayı düzeltmek.
    - Statik sürtünme duran cisme etki eder, değeri uygulanan kuvvete eşittir; maksimum değeri F_smax = k_s · N'dir.
    - Kinetik sürtünme hareket halindeki cisme etki eder ve genellikle sabittir: F_s = k_k · N.
    - Genellikle statik sürtünme katsayısı kinetik sürtünme katsayısından büyüktür: k_s > k_k. Ön testte k_s < k_k seçilmiş; doğrusu k_s > k_k'dır.
    - _örnek:_ Duran bir futbol topunu harekete geçirmek için daha fazla kuvvet gerekir; hareket ettikten sonra daha az kuvvetle itmeye devam edebilirsin.
- **concept** (40 sn): Özel sürtünme uygulamalarını örneklerle açıklamak.
    - Düşey duvara bastırılan cisimde tepki kuvveti N = F'dir; sürtünme F_s = k · N ile hesaplanır.
    - Üst üste cisimlerde birlikte hareketi sağlayan sürtünme kuvvetidir; maksimum ivmeyi bu kuvvet belirler.
    - _örnek:_ Futbol ayakkabılarının çimende kaymaması için sürtünme kuvveti yeterli olmalıdır; aksi halde kayarsın.
- **worked_example** (45 sn): Düşey duvara bastırılan cismin sürtünmesini adım adım analiz etmek.
    - Düşey duvara F = 50 N ile bastırılan cismin ağırlığı 20 N, k = 0,5 olsun.
    - N = F = 50 N olduğundan sürtünme kuvveti F_s = k · N = 0,5 · 50 = 25 N olur.
    - Sürtünme kuvveti (25 N) ağırlığa (20 N) eşit veya büyük olduğundan cisim dengede kalır (kaymaz).
    - _örnek:_ Duvara bastırılan bir futbol topu veya kutu, yeterli sürtünme varsa düşmez.

Geçiş: Şimdi sürtünmeyi de hesaba kattık; peki ivmeli hareket eden bir araçta ya da asansörde cisimlerin ağırlığı neden değişir gibi görünür? Bir sonraki segmentte bu özel durumları inceleyeceğiz.

## seg_05 · tema: —

Giriş: Otobüs hızlanırken tutacaklar neden geriye doğru sallanır? Ya da asansörde tartı neden bazen fazla bazen az gösterir?

- **concept** (40 sn): İvmeli araç içindeki cisimlerin sapma açısını açıklamak; ön testteki hatayı düzeltmek.
    - İvmeli araçta asılı cisim, düşeyle θ açısı yapacak şekilde sapar.
    - tanθ = a / g ilişkisi geçerlidir.
    - Araç hızlanıyorsa cisim geriye, yavaşlıyorsa ileriye sapar.
    - Ön testte 'net kuvvet etki etmez' denmiş; aslında ivme ile sapma yönü zıttır.
    - _örnek:_ Futbol takımını taşıyan otobüs hızlanırken tutacaklar geriye sallanır.
    - _görsel:_ Hızlanan bir otobüs ve içindeki asılı tutacağın düşeyle yaptığı açıyı gösteren bir çizim.
- **worked_example** (40 sn): Asansörde görünür ağırlığı adım adım hesaplamak; ön testteki hatayı düzeltmek.
    - Asansör yukarı ivmeleniyorsa görünür ağırlık artar: T = mg + ma.
    - Aşağı ivmeleniyorsa azalır: T = mg - ma.
    - Örnek: mg = 5 N, ma = 2 N, yukarı ivme → T = 5 + 2 = 7 N (artar).
    - Ön testte 500 g'lık suyun 600 g ölçülmesi için asansörün yukarı yönde hızlanması gerekir; 'aşağı yönde sabit hızlı' yanlıştır.
    - _örnek:_ Asansör yukarı hızlanırken basküldeki suyun ağırlığı artar; aşağı hızlanırken azalır.
- **summary** (35 sn): Özel durum uygulamalarını özetlemek.
    - İvmeli araçta sapma açısı tanθ = a/g ile bulunur.
    - Asansörde görünür ağırlık T = mg ± ma ile hesaplanır.
    - İvme yukarı yönlüyse ağırlık artar, aşağı yönlüyse azalır.
