# Yeni konuların referans haritaları: inceleme raporu

Tarih: 3 Aralık 2026 · Kapsam: `topics/ipek_yolu`, `topics/turev`, `topics/isg_korunma` (`reference.json`; 26 Kasım taslağı, `git log`: d8333c8 ve 062dfc8). İlk üç konu (newton, fotosentez, kurtulus_savasi) 12 Kasım'da eklendi.

Bu rapor yalnızca öneri içerir; referans haritalara dokunulmadı. Son karar insan uzmanındır. Etiketler:

- **kesin hata:** kaynakla ya da kendi ilkeleriyle (`reference_notes.md`, P43) doğrudan çelişiyor.
- **öneri:** düzeltilirse harita iyileşir, ama mevcut hâli savunulabilir.
- **tartışmalı:** pedagojik ya da yorum farkı; uzmanın kararına bağlı.

## Nasıl incelendi

- Biçim: üç haritanın üçü de `tutor.schemas.ConceptMap` ile doğrulandı (API yok). Ek olarak:
    - `source_refs` içindeki bütün `chunk_id`'ler, `ingest_files` ile üretilen parçalarda var (geçersiz yok).
    - Ön koşul grafiğinde döngü yok.
    - Alt kavramı ana kavramına bağlayan ya da kendi alt kavramıyla ön koşul kuran kayıt yok.
- Puanlama: `score_concept_maps.py` her model için `alignments/<konu>/<model>.json` ister. Yeni konular için eşleştirme yok, bu yüzden betik çalıştırılmadı (zaten `scores.json` yazar). Puanlama için eşleştirme (hakem adımı) gerekir.
- Model karşılaştırması: `runs/eval/agent1/<konu>/<model>/r1..r3/02_concept_map.json`, 9 model, 3 tekrar. Ayrıntılı okuma için en güçlü altı model (Gemini 2.5 Flash, qwen4-max, gpt-6.1-terra, gpt-6-luna, deepseek-v4.1-flash, qwen3.8-flash) r1 ve r2. Yerel Qwen2.5 ve gemma çıktıları çok kısa (çoğu 2–5 ana, 4–12 alt kavram) olduğundan kanıt sayılmadı.

## Genel (üç konu için ortak)

| Ölçü | newton | fotosentez | kurtuluş | ipek_yolu | turev | isg_korunma |
| --- | --- | --- | --- | --- | --- | --- |
| ana / alt | 6 / 20 | 5 / 17 | 7 / 22 | 7 / 29 | 7 / 23 | 8 / 31 |
| ön koşul (alt başına) | 24 (1,2) | 16 (0,9) | 22 (1,0) | 9 (0,31) | 14 (0,61) | 8 (0,26) |
| ana kavramlar arası ön koşul | 10/24 | 4/16 | 13/22 | 4/9 | 11/14 | 3/8 |
| yan bağlantı | 4 | 5 | 7 | 8 | 8 | 10 |

- Sayı kuralları (3–8 ana, 2–5 alt) üçünde de sağlanıyor. `isg_korunma` 8 ana kavramla sınırda; `turev/c_yuksek_mertebe` 2 alt kavramla sınırda.
- **Ön koşullar belirgin biçimde seyrek (öneri).** Eski üç haritada alt kavram başına 0,9–1,2 ön koşul varken yeni üçünde 0,26–0,61. Hiçbir ön koşul kenarına bağlanmayan alt kavramlar: ipek 15/29, turev 7/23, isg 22/31. P44 çıkarımı ve P10 sıralaması ön koşullara dayandığı için bu konularda "bilinmeyen kavramın ön koşulu" mantığı neredeyse çalışmaz. Modeller aynı konularda daha çok kenar yazıyor (ör. isg qwen4-max 13–20, ipek gemini 12–27). Bu, ilke 3'ün ("yalnızca A bilinmeden B anlaşılamıyorsa") bilinçli sıkı uygulanmasından da gelebilir (tartışmalı); ama eski haritalarla aynı sıkılık değil, ön koşul doğruluğu/kapsaması metriklerinin konular arası karşılaştırılabilirliğini bozar.
- Yan bağlantılar hepsinde etiketli, kendine bağlanma yok. Yeni haritalar `uses` ve `example_of` türlerini ilk kez kullanıyor; `score_concept_maps.py` yalnızca `confused_with` ve `contrasts_with` bağlantılarını sayar, diğerleri puana girmez. Puana giren bağlantı sayısı: ipek 3, turev 4, isg 3.
- İsimlendirme: yeni haritaların alt kavram adları daha kısa (ortalama 3,4–3,7 kelime; eski 4,3–5,1) ve tanımları eski haritalara yakın uzunlukta (isg 158, ipek 157; turev 96 karakter, belirgin kısa). Üslup tutarlı.

---

## 1. İpek Yolu (7 ana, 29 alt)

**Biçim:** geçerli. Ana kavram kaynak parçaları (`source_refs`) alt kavramların birleşimiyle birebir değil (5 ana kavramda fazladan parça var), zararsız.

**Kurallar:** sayılar tamam; ön koşullar döngüsüz ve yönleri genelde anlamlı; 8 bağlantının hepsi etiketli.

### Bulgular

1. **`c_istikrarsizlik` tanımında kaynakta olmayan nedensellik (kesin hata, düşük şiddet).** Tanım "Ming Hanedanlığı'nın tutumu ticareti azalttı" diyor. Kaynak Ming'den yalnızca "yabancı egemenliği (Moğol kökenlileri) sona erdirdi" diye söz ediyor; ticareti azalttığı yazmıyor. Kaynaktaki nedenler: Tang sonrası iç istikrarsızlık, Moğol çöküşü, Song döneminde yeni pazarlar ve Arap gümrük vergileri. Öneri: Ming ifadesini çıkar. (P30: olgular kaynağa dayanır.)
2. **`c_turkler` konumu ve içeriği (öneri).** "Günümüz" ana kavramı altında ama ilk cümle tarihsel ("Türk uygarlıklarının ekonomik kaynağı", ch_004); ikinci cümle (Bakü-Tiflis-Kars) `c_yeniden_canlanma`'daki Trans-Asya demir yolu içeriğiyle aynı konu. Bir model "modern ulaşım projeleri" yazarsa (9 modelin hepsi böyle bir alt kavram yazıyor) eşleştirme iki referans kavrama çatallanır; bu da kapsama ve birebir uyumu bulandırır. Öneri: `c_turkler`'i `c_yeniden_canlanma` ile birleştir ya da Bakü-Tiflis-Kars'ı yalnızca birinde tut.
3. **`c_kervansaray` kavram değil olgu (öneri).** "Türkiye'deki 11 kervansaray restore edildi" bir sayı/liste; tek soruyla ölçülebilir ama kavramsal ağırlığı düşük. Notlarda "11 hanın adları ayrı kavram yapılmadı" deniyor, fakat kendi alt kavramı yapıldı. Hiçbir model ayrı yazmadı. Önerilen: `c_turizm_miras`'ın tanımına al. Ön koşulu (`c_anadolu_guzergah → c_kervansaray`) da zayıf: kervansaray restorasyonunu anlamak için Anadolu güzergâhını bilmek gerekmez (tartışmalı).
4. **Bizans/Sasani etkisi referansta yok (tartışmalı).** Kaynak (ch_006–007): Roma–Pers savaşları Bizans–Sasani ticaretini engelledi; Bizans, 7. yüzyıldan sonra Doğu mallarının ana aktarma yeri oldu. Referansta bu ikisinin yeri yok (`c_roma_part` yalnızca Augustus barışı). Kanıt: yalnızca qwen4-max (r1 ve r2, "Roma-Part Barışı ve Bizans-Sasani Engeli/Savaşları") yazıyor; öteki modeller yazmıyor. Zayıf-orta işaret; uzman, kaynağın bu kısmının ders için gerekli olup olmadığına karar versin.
5. **Baharatın kullanım alanları (tartışmalı, düşük).** Kaynak (ch_022) baharatın ilaç, anestezi, parfüm vb. kullanımını anlatıyor. Referansta baharat yalnızca `c_mallar` listesinde geçiyor. Gemini (r1, r2), qwen3.8-flash ve qwen4-max r2 bunu ayrı alt kavram yazıyor. Birkaç model aynı şeyi yazıyor ama kaynakta tek cümle; bırakmak da savunulabilir.
6. **Ön koşullar seyrek (öneri).** 29 alt kavramın 15'i hiçbir kenarda yok. Kenarların çoğu kronoloji değil mantık (ör. `c_aracilar → c_deniz_yollari`, `c_salgin_yayilma → c_veba → c_veba_ticaret` iyi). Eksik olabilecekler: `c_ipek_deger`/`c_mallar` ile `c_gumruk`/`c_deniz_yollari` arası, ya da salgın ana kavramının ticaret ana kavramına bağı (`c_veba_ticaret` ticaretin ne olduğunu varsayar). Tartışmalı; uzman eklemek isterse ilke 3'e göre sıkı davransın.
7. **Zayıf yan bağlantı (öneri).** `c_budizm → c_turizm_miras` ("Japonya'dan turist gelmesi") `related` ama bilgi değeri düşük ve sırayı etkilemiyor; kaldırılabilir. Karıştırılır bağlantıları (`c_ipek_deger ↔ c_mallar`, `c_aracilar ↔ c_kervan_deve`) kaynağın kendi uyarılarına dayanıyor; doğru.
8. **`c_rotalar` tanımı belirsizliği düşürüyor (öneri).** Kaynak "güney rotası için benzer tarif yok, veri kesin değildir" diyor; tanım güney rotasını kesin gibi yazıyor.

### Modellerle karşılaştırma

- İskelet büyük ölçüde örtüşüyor: güzergâh ve doğa, ticaret ve organizasyon, tarihsel dönemler, kültür/din/teknik, hastalıklar, günümüz. Referanstaki "yükseliş" ve "gerileme" ayrımı yerine modellerin çoğu tek "tarihsel gelişim" ana kavramı kuruyor; referansın iki ana kavramı daha ayrıntılı ve kaynağın konu konu akışına uygun (savunulabilir).
- Modellerin ortak yazıp referansta olmayan kavram bulunmadı (yukarıdaki 4 ve 5 zayıf istisnalar). Tersine, referanstaki `c_kervansaray`, `c_turkler`, `c_zorlu_doga` ile `c_guvenlik` kadar ince ayrımı hiçbir model yapmıyor: referans, modellerden çok daha ayrıntılı (29 alt; modeller 14–28). Birebir uyum düşük çıkacak; bu hata değil, ayrıntı düzeyi farkı.

---

## 2. Türev (7 ana, 23 alt)

**Biçim:** geçerli. Kaynak lise düzeyine indirilmiş; harita çok değişkenli türevi içermiyor (doğru).

**Kurallar:** sayılar tamam; döngü yok; 8 bağlantı etiketli.

### Bulgular

1. **Bağlantı `c_zincir → c_kurallar` (kesin hata, mantık).** Alt kavramı kendi ana kavramına `uses` ile bağlıyor; anlamsız (ana kavram zaten alt kavramı içerir). Açıklama sin(x²) ve ln(x)·eˣ örneğini anlatıyor; amaç büyük olasılıkla `c_zincir ↔ c_carpim` (ya da `c_temel_turevler`) bağlantısıydı. Şema buna izin veriyor, bu yüzden hata yakalanmadı. Yeni haritalar arasında bu türden tek bağlantı bu.
2. **Aynı çift için iki bağlantı (öneri).** `c_mutlak_deger → c_turevli_surekli` (`contrasts_with`) ve `c_turevli_surekli → c_mutlak_deger` (`confused_with`) aynı ikili. Puanlama ikisini de sayar. Tek bağlantı bırak (kaynağın yanlış anlama uyarısı olduğundan `confused_with` yeterli).
3. **`c_sabit_toplam ↔ c_carpim` karıştırılır bağlantısı kaynak dışı (tartışmalı).** `reference_notes.md` bunu "kaynak açıkça uyarmıyor, yaygın yanılgı olarak eklendi" diye belirtiyor. İlke 4 karıştırılır bağlantılarının önce kaynağın kendi uyarılarından alınmasını söylüyor; bu bağlantı puana girdiği için kaynakta uyarısı olmayan bir yanılgıyı yazmayan modeller cezalanır. Öneri: kaldır, ya da `related` yap.
4. **Zayıf ön koşullar (tartışmalı).**
    - `c_kuvvet_kurali → c_sabit_toplam`: toplama kuralını anlamak için kuvvet kuralını bilmek gerekmez (örnek polinom olsa da).
    - `c_temel_turevler → c_carpim` ve `→ c_zincir`: çarpma/zincir kuralının ifadesi temel türevleri gerektirmiyor; kaynağın örneği yalnızca uyguluyor.
    - `c_carpim → c_bolum`: kaynak bölme kuralını çarpmadan türetmiyor.
    Bunlar "sunum sırası" gibi duruyor; ilke 3 (kronoloji ön koşul değildir) ile gerilim var.
5. **Eksik gerçek ön koşullar (öneri).**
    - `c_ninci_turev → c_hiz_ivme`: ivme konumun ikinci türevidir; bağlantı `example_of` ama ön koşul yok (bağlantılar sıra belirlemez). Şu an `c_hiz_ivme` yalnızca `c_anlik_degisim`'e bağlı.
    - `c_turev_fonksiyonu → c_kuvvet_kurali`/kurallar ana kavramı: "türev alma" kavramı kuralların varsaydığı şey.
6. **`c_zincir` tanımı kaynakta olmayan bilgiyle tamamlanmış (tartışmalı).** Kaynakta "Eğer … ise" koşulu dönüştürme sırasında kaybolmuş (`kaynak.md` "Bilinen kusur"). Referans h(g(x)) yazımını dış bilgiyle tamamlıyor. Model çıktılarıyla puanlamayı etkilemez ama "referans yalnızca kaynağa dayanır" iddiasına not düşülmeli.
7. **Granülerlik (tartışmalı).** `c_ustel_log` dört formülü (eˣ, aˣ, ln, log) tek alt kavram yapıyor, "tek soruyla ölçülebilir" ilkesi açısından geniş; ama modellerin hepsi de aynı şekilde tek alt kavram yazıyor, bu nedenle uyum sorunu çıkarmaz. Ters yönde, `c_d_gosterim`/`c_newton_gosterim` (Euler gösterimi, nokta gösterimi) düşük değerli bilgiyi ayrı kavram yapıyor.
8. **`c_turevli_surekli` tanımı (öneri, düşük).** Kaynağın basamak fonksiyonu örneği kendi içinde dağınık (sağ limit 0, sol limit +∞ diyor); referans bunu "soldan limit yok" diye özetliyor. Doğru ama okuyan için kaynaktan farklı görünür.

### Modellerle karşılaştırma

- Referansla uyumlu: modellerin hepsi gösterimleri dört alt kavram yazıyor; süreklilik–türevlenebilme ve yüksek mertebeden türevler aynı biçimde. Modellerde yüksek tutarlılık, referans iskeletini destekliyor.
- Ayrıntı farkı: referans "Temel fonksiyonların türevleri" ve "Kurallar"ı ayrı ana kavram yapıyor (Gemini, luna ve deepseek tek ana kavram altında topluyor); referans çarpma ve bölmeyi ayrı alt kavram yapıyor (luna, deepseek, qwen3.8 birleştiriyor). `c_teget_egim` ile `c_anlik_degisim`'i ayrı yazıyor (qwen4-max, luna, qwen3.8 birleştiriyor). Bu, ayrıntı düzeyinde "birebir uyumu" düşürür.
- Referansta olmayan ortak kavram: belirgin yok. Zayıf: gpt-6.1-terra (r1, r2) "doğrusal yaklaşım"ı teğetle birlikte ayrı alt kavram yapıyor; referans yalnızca tanımda söylüyor (tartışmalı, düşük).

---

## 3. İSG'de korunma yöntemleri (8 ana, 31 alt)

**Biçim:** geçerli. `ch_020` (künye) hiçbir kavramda yok, doğru.

**Kurallar:** sayılar tamam (8 ana: üst sınır); döngü yok; 10 bağlantının hepsi etiketli (5'i `example_of`).

### Bulgular

1. **Aynı bilgi üç alt kavrama bölünmüş (öneri, ilke 2'ye aykırı).** "KKD hiyerarşinin son basamağıdır, toplu korunma yetmediğinde devreye girer" bilgisi üç yerde:
    - `c_oncelik`: "önce toplu, sonra KKD";
    - `c_kkd_son_hat`: "KKD son basamak, son savunma hattı";
    - `c_kkd_ne_zaman`: "kaynakta müdahale edilemiyorsa ya da risk hâlâ yüksekse".
   Kaynak (ch_017, ch_019) bunu tek ana mesaj olarak veriyor. Üçü de kardeşlerinden bağımsız bilinemez; bir öğrenci biri doğruysa öteki ikisini de bilir. `reference_notes.md` ilke 2 ("aynı bilgi iki alt kavrama bölünmez") ile çelişiyor. Öneri: ikiye indir (ör. `c_oncelik` + `c_kkd_ne_zaman`) ya da `c_kkd_son_hat` ile `c_kkd_ne_zaman`'ı birleştir.
2. **Birden fazla fikri toplayan alt kavramlar (öneri).**
    - `c_depolama_etiket`: kaynağın dört ayrı kutusunu (depolama ve taşıma, uyarı ve etiketleme, kişisel hijyen ve duş/göz yıkama, eğitim ve acil durum) tek alt kavram yapıyor.
    - `c_maruziyet`: maruziyet izleme/ölçüm ile daha az tehlikeli kimyasalla değiştirme (ikame) iki ayrı fikir. Haritanın kendi bağlantısı bunu ele veriyor (`c_maruziyet → c_ikame`, `example_of`: ikame örneği).
    - `c_maruziyet_suresi`: süre sınırlama/mola/rotasyon ile sağlık gözetimi birlikte.
    - `c_elektrik_organizasyon`: yetkili kişi, LOTO, çalışma izni, pano erişimi, acil müdahale eğitimi birlikte.
   "Tek soruyla ölçülebilir ve kardeşlerinden bağımsız bilinebilir" (P43) ilkesine göre bölünebilir. Öte yandan modellerin çoğu bunları da birleştiriyor (qwen4-max "Maruziyet izleme, etiketleme ve acil durum hazırlığı"), yani tek tek bölmek uyumu düşürebilir.
3. **Hiyerarşinin sıralama ilkesi ayrı kavram değil (öneri; modellerle destekli).** `c_hiyerarsi` yalnızca dört basamağı alt kavram yapıyor; "önlemler en etkiliden en az etkiliye sıralanır ve çoğu zaman birleştirilir" ilkesi yalnızca ana kavramın tanımında. Dört modelin (incelenen r1 ve r2 çalıştırmalarında yedi çalıştırma) bu ayrı alt kavram olarak yazmış olduğu görüldü: gpt-6.1-terra r1/r2 ("Öncelik ve birlikte kullanım", "Kontrol önlemlerinin sıralanması"), gpt-6-luna r1 ("Önlemleri sıralama ve birleştirme"), qwen4-max r1/r2 ("Kontrol hiyerarşisinin basamakları"), Gemini r2 ("Hiyerarşi ilkesi"). Kaynak (ch_003) bunu ayrıca vurguluyor. Referansın en açık eksiği bu; ekleme önerilir.
4. **Ön koşul kapsaması tutarsız (öneri).** `c_toplu_tanim → c_kimyasal_toz` var ama aynı mantık `c_patlama`, `c_yangin`, `c_gurultu_titresim`, `c_mekanik_elektrik` için yok. Ya hepsine ya hiçbirine. `c_hiyerarsi` ile ortam bölümleri arasında da ön koşul yok (yalnızca `example_of`, sırayı belirlemez); kaynak mühendislik/idari ayrımını bu bölümlerde kullanıyor. Genel olarak 31 alt kavramın 22'si hiçbir ön koşul kenarında değil.
5. **`c_gurultu_etki → c_gurultu_azaltma` (tartışmalı).** Gürültünün etkilerini bilmeden azaltma önlemlerini anlamak mümkün; ilke 3'e göre ön koşul sayılmayabilir.
6. **Karıştırılır bağlantısı kaynak dışı (tartışmalı).** `c_oncelik → c_kkd_ne_zaman` ("KKD ilk ve yeterli sanılır"). Kaynak bu yanılgıyı açıkça yazmıyor, yalnızca önceliği söylüyor (notlarda "kaynağın ana mesajı" deniyor). Makine koruyucusu yanılgısı ise kaynakta açıkça var, o doğru (`example_of` olarak; "karıştırılır" yok, yanılgı tanımda).
7. **`c_kkd_ne_zaman` tanımı tam cümle değil (kesin hata, biçim).** "Ortam koşulları … müdahale edilemiyorsa ya da … risk hâlâ yüksekse." Başlıksız okununca yüklemi yok; tanımdan ders/soru üretilirken zayıf girdi. Küçük düzeltme.
8. **`c_mekanik_elektrik` karma ana kavram (tartışmalı; modellerle destekli).** "Yüksekte çalışma, makine, elektrik" üç ayrı tehlikeyi 8 ana kavram sınırı için gruplamış (notlarda kabul edilmiş). Başlık çok uzun. Destek: gpt-6.1-terra (r1, r2) ve qwen4-max (r1, r2) neredeyse aynı gruplamayı yapıyor; "kimyasal+toz+patlama" ve "gürültü+titreşim" gruplamaları da en güçlü modellerle örtüşüyor. Yani gruplama makul; yangının ayrı ana kavram olması da gpt-6.1-terra ile uyumlu. Not: gruplama eşleştirmede ana kavram düzeyini etkiler, ayrıca belgelenmiş.
9. **`c_hiyerarsi`'de KKD basamağı yok (tartışmalı).** Kaynak beş basamağı sıralıyor; KKD ayrı ana kavramda. Doğru bir seçim olabilir ama "hiyerarşiyi sırala" sorusu iki ana kavrama yayılır; madde 3'teki sıralama alt kavramı bunu çözer.

### Modellerle karşılaştırma

- Referans, kaynağın bölüm düzenine en yakın harita; modeller çok daha az alt kavram yazıyor (çoğu 10–25; referans 31). Birçok model bertaraf ile ikameyi birleştiriyor (qwen4-max, gpt-6.1-terra, gpt-6-luna, Gemini r2); referans ayrı yazıyor ve kaynak da ayrı madde olarak veriyor, o yüzden bu fark referansın hatası değil.
- Zayıf çalıştırmalar (deepseek r1: 2 ana/6 alt, gpt-6-luna r1: 3 ana, yerel Qwen) kavram haritası kurallarının (3–8 ana, 2–5 alt) altında kalıyor; referans için kanıt değil.
- Referansta olmayıp birden çok modelin yazdığı kavram: madde 3 (hiyerarşinin sıralama ilkesi). İkincil: Gemini'nin "İSG korunma önlemlerinin önemi" (ch_001, kaynakta tek cümle; referans bunu "konunun kendisi köktür" kuralıyla bırakmış, doğru).

---

## En önemli üç bulgu (konu başına)

**İpek Yolu**
1. `c_istikrarsizlik` tanımındaki "Ming'in tutumu ticareti azalttı" kaynakta yok; çıkarılmalı (kesin hata, düşük şiddet).
2. `c_turkler` günümüz altında tarihsel bilgi taşıyor ve `c_yeniden_canlanma` ile (Trans-Asya/Bakü-Tiflis-Kars) örtüşüyor; ayrıca `c_kervansaray` kavram değil olgu. İkisi birleştirilirse eşleştirme belirsizliği azalır (öneri).
3. Ön koşullar çok seyrek (15/29 alt kavram hiçbir kenarda yok); Bizans/Sasani rolü yalnızca qwen4-max'te var, referansta eksik olabilir (tartışmalı).

**Türev**
1. `c_zincir → c_kurallar` bağlantısı alt kavramı kendi ana kavramına bağlıyor; muhtemelen `c_zincir ↔ c_carpim` demek istenmişti (kesin hata, mantık).
2. Ön koşulların bir kısmı sunum sırası gibi (`c_kuvvet_kurali → c_sabit_toplam`, `c_temel_turevler → c_carpim/c_zincir`, `c_carpim → c_bolum`), gerçek ön koşullar eksik (`c_ninci_turev → c_hiz_ivme`, `c_turev_fonksiyonu → kurallar`) (tartışmalı/öneri).
3. Puana giren bağlantılar kusurlu: aynı çift için iki bağlantı, ve `c_sabit_toplam ↔ c_carpim` karıştırılır bağlantısı kaynakta uyarısı olmayan bir yanılgıya dayanıyor (öneri). Modellerle ana iskelet uyumlu; belirgin eksik kavram yok.

**İSG korunma yöntemleri**
1. "KKD son basamak / önce toplu korunma" bilgisi üç alt kavrama bölünmüş (`c_oncelik`, `c_kkd_son_hat`, `c_kkd_ne_zaman`); haritanın kendi ilke 2'sine aykırı (öneri).
2. Hiyerarşinin sıralama/birleştirme ilkesi için alt kavram yok; 4 modelin (terra, luna, qwen4-max, Gemini) çalıştırmalarında var; en güçlü "referans eksik" işareti (öneri).
3. Birkaç alt kavram birden çok fikri topluyor (`c_depolama_etiket` dört kutu, `c_maruziyet` izleme + ikame, `c_maruziyet_suresi`, `c_elektrik_organizasyon`); ön koşullar tutarsız (22/31 alt kavram kenarsız, toplu korunma tanımı yalnızca kimyasal bölüme bağlı). Gruplama (8 ana) ise en güçlü modellerle örtüşüyor, savunulabilir.
