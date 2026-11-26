# Değerlendirme Metrikleri — Literatür ve Uygulama Raporu

Tarih: 2026-11-26 · Amaç: Benzer projelerde sistemin nasıl çalıştığını ve ne kadar iyi olduğunu ölçmek için kullanılan metrikleri bulmak; kullanıcı denemesinde ve sonrasında hangilerini uygulayacağımızı belirlemek

Bu rapor web araması ve sayfa okumayla hazırlandı. Kaynakların çoğu yalnızca özet düzeyinde okundu, tam metinleri okunmadı. Tam metinden doğrulanmamış sayılar "(özetten)" diye işaretli. Kaynağı bulunamayan iddialar "doğrulanmadı" diye yazıldı. Literatürden gelmeyen, bu proje için önerilen yöntemler "[öneri]" diye işaretli. 2026 tarihli arXiv makalelerinin hakem sürecinden geçip geçmediği kontrol edilmedi. Bağlantılar ayrıca açılıp kontrol edilmedi.

## İçindekiler

1. [Öğrenme çıktısı](#1-öğrenme-çıktısı)
2. [Otomatik üretilen çoktan seçmeli soruların kalitesi](#2-otomatik-üretilen-çoktan-seçmeli-soruların-kalitesi)
3. [Kavram haritası ve bilgi yapısı çıkarımı](#3-kavram-haritası-ve-bilgi-yapısı-çıkarımı)
4. [Üretilen öğretim içeriğinin kalitesi](#4-üretilen-öğretim-içeriğinin-kalitesi)
5. [Kişiselleştirme ve adaptasyonun etkisi](#5-kişiselleştirme-ve-adaptasyonun-etkisi)
6. [Kullanıcı deneyimi ve algı](#6-kullanıcı-deneyimi-ve-algı)
7. [Sistem metrikleri](#7-sistem-metrikleri)
8. [Benzer sistemlerin raporladıkları](#8-benzer-sistemlerin-raporladıkları)
9. [Tablo: metrik, aşama, veri, maliyet](#tablo-metrik-aşama-veri-maliyet)
10. [Bizim için öneri](#bizim-için-öneri-öncelik-sırasıyla)
11. [Kaynak listesi](#kaynak-listesi)
12. [Doğrulanamayan noktalar](#doğrulanamayan-ya-da-emin-olunmayan-noktalar)

---

## 1. Öğrenme çıktısı

**Hake'nin ortalama normalize kazancı ⟨g⟩**
- Formül: ⟨g⟩ = (son% − ön%) / (100 − ön%). Hake sınıf ortalamalarını kullanır.
- Hake (1998), 62 ders ve 6542 öğrenciyle çalıştı. Geleneksel derslerde ⟨g⟩ ≈ 0,23, etkileşimli derslerde ≈ 0,48 çıktı.
- Kaynak: Hake, "Interactive-engagement versus traditional methods…", *Am. J. Phys.* 66, 64, 1998. https://web.mit.edu/jrankin/www/Active_Learning/hake_active_phys.pdf
- Artısı: yaygın ve sezgisel.
- Sınırları:
    - Ön testi yüksek olan gruplar lehine yanlıdır. Nissen ve ark. (2018) 4551 öğrenci ve 89 derste g ile Cohen's d'nin farklı sonuçlara götürdüğünü gösterdi. https://arxiv.org/abs/1612.09180
    - Hake'nin kendisi de verisinin yüksek kazanç bildiren dersler lehine yanlı olabileceğini not eder (https://arxiv.org/pdf/physics/0106087).

**Normalize değişim c (Marx ve Cummings, 2007)**
- Öğrenci başına hesaplanır. Kazanç varsa en fazla olası kazanca, kayıp varsa en fazla olası kayba bölünür. Sonra sınıf ortalaması alınır.
- Ön testte ve son testte 0 ya da %100 alan öğrenciler dışarıda bırakılır (PhysPort).
- Küçük örneklemde öğrenci bazında raporlamaya uygundur.
- Kaynaklar: *Am. J. Phys.* 75(1), 87–91. https://www.per-central.org/items/detail.cfm?ID=5378 ve https://physport.org/expert/gain

**Etki büyüklüğü (eşleştirilmiş ölçüm)**
- Lakens (2013), tekrarlı ölçümde iki seçeneği ayırır:
    - d_z = ortalama fark / farkların SD'si
    - d_av: iki ölçümün SD ortalamasıyla hesaplanır
- Paketlerin "paired" seçeneği her zaman d_av hesaplamaz. Hangi d'nin raporlandığı açıkça yazılmalıdır.
- Kaynak: https://www.frontiersin.org/articles/10.3389/fpsyg.2013.00863/full
- Küçük örneklem düzeltmesi (Hedges g) ve Wilcoxon işaretli sıra testi standart uygulamadır. Ancak bunlar için ayrı bir kaynak doğrulanmadı.

**Tek gruplu ön test/son test deseni**
- Kontrol grubu yoksa iç geçerlilik tehditleri şunlardır: tarih, olgunlaşma, test etkisi (ön testin kendisi öğretir), ölçme aracı değişimi, ortalamaya dönüş.
- Ders kitapları bunu en zayıf yarı deneysel desen olarak nitelendirir.
- Kaynak: https://kpu.pressbooks.pub/psychmethods4e/chapter/one-group-designs/

**Benzer çalışmalardaki tasarımlar**
- **Kestin ve ark. (2025), *Scientific Reports*** (https://pmc.ncbi.nlm.nih.gov/articles/PMC12179260/):
    - Harvard'da, yaklaşık 194 öğrenciyle çapraz (crossover) RCT.
    - Medyan son test AI grubunda 4,5, sınıf grubunda 3,5. Medyan kazanç iki katın üzerinde.
    - Görevde geçen süre (time on task) de raporlanmış.
    - Cohen's d bulunamadı (doğrulanmadı).
- **Bastani ve ark. (2025), PNAS** (https://papers.ssrn.com/abstract=4895486):
    - Türkiye'de yaklaşık 1000 lise öğrencisi.
    - Pratikte GPT Base %48, GPT Tutor %127 daha yüksek puan aldı.
    - Yardımsız sınavda GPT Base kontrolün %17 altında kaldı. GPT Tutor kontrolle aynı düzeyde kaldı.
    - Ders: pratikteki performans öğrenme değildir. Bağımsız son test şarttır.
- **Leiker ve ark. (2023, AIED)** (https://arxiv.org/abs/2304.03784):
    - 83 yetişkin, RCT.
    - İki koşulda da ön→son artış anlamlı (p<.001). Koşullar arası fark yok (p=.80).

---

## 2. Otomatik üretilen çoktan seçmeli soruların kalitesi

**Klasik test kuramı (KTK) madde analizi**
- Güçlük p: doğru cevaplama oranı.
- Ayırt edicilik: madde–toplam puan nokta-çift serili korelasyonu, ya da üst/alt %27 farkı.
- Kaynak: https://testing.fsu.edu/sites/g/files/upcbnu2391/files/media/PDFs/ItemAnalysis.pdf
- Eşik değerler:
    - D ≥ 0,40 "çok iyi", 0,30–0,39 "iyi" bantları ders slaytlarından geliyor. Ebel'e atfı doğrulanmadı.
    - FSU rehberi: ≥0,3 iyi.

**Çeldirici etkinliği**
- Öğrencilerin %5'inden azının seçtiği çeldirici "işlevsiz" sayılır.
- Kaynak: Tarrant, Ware ve Mohammed (2009), *BMC Med. Educ.* 9:40. https://link.springer.com/content/pdf/10.1186/1472-6920-9-40.pdf

**IRT ile LLM soruları ve insan soruları karşılaştırması**
- **Bhandari, Liu, Kwak, Pardos (2024)**, *Computers & Education: AI* 7, 100284 (https://doaj.org/article/eac7a747885b4416ac405d13b03face0):
    - 207 kişi, cebir.
    - ChatGPT maddelerinin güçlüğü benzer, ayırt ediciliği biraz daha yüksek (atölye sürümünde 1,92'ye 1,54).
    - Tek boyutluluk bozulmamış.
- **Isley ve ark. (2025)** (https://arxiv.org/abs/2508.08314):
    - 91 sınıf, yaklaşık 1700 öğrenci.
    - IRT'ye göre AI soruları uzman sorularıyla benzer performans gösterdi.
    - Üretim yöntemi LLM'in kendi sorularını eleştirip düzelttiği bir döngü.
- **Kıyak ve Emekli'nin tıp eğitimi çalışmaları (Gazi, Türkiye):**
    - 2024 incelemesi: 23 çalışma, sonuçlar karışık; sınav öncesi insan incelemesi öneriliyor.
    - Sistematik derleme: medyan güçlük 0,67, ayırt edicilik 0,28 (özetten).
    - Kaynak: https://avesis.gazi.edu.tr/yayin/67413661-6be7-46d8-b18b-80e381f27a46/

**Madde yazım kusurları rubriği (Item-Writing Flaws, IWF; 19 ölçüt)**
- Moore, Nguyen, Chen ve Stamper (EC-TEL 2023) 200 soruyu inceledi. Kural tabanlı yöntem insanların bulduğu kusurların %91'ini yakaladı, GPT-4 ise %79'unu. https://arxiv.org/abs/2307.08161
- SAQUET (2024) aynı rubriği açık kaynak araç olarak otomatikleştiriyor. https://arxiv.org/abs/2405.20529v1
- Bizdeki karşılığı: 26 Kasım denemesinde "en uzun şık doğru cevap" bulgusu (21 sorunun 11'inde) bu listedeki kusurlardandır.

**Uzman rubriği ve cevaplanabilirlik kapısı**
- Scaria, Chenna ve Subramani (AIED 2024) Bloom düzeylerinde soru üretti ve hiyerarşik 9 maddelik bir rubrik kullandı.
- Soru "cevaplanabilir değil" ise değerlendirme orada durur.
- Bulgu: otomatik (LLM) değerlendirme insan değerlendirmesiyle aynı düzeyde değil.
- Kaynaklar: https://arxiv.org/abs/2408.04394 ve https://aclanthology.org/2024.bea-1.1.pdf (rubrik maddelerinin tam listesi doğrulanmadı).

**Çeldirici kalitesi (otomatik)**
- Raina ve ark. (2023) üç boyut kullanır: yanlışlık, inandırıcılık (bir okuduğunu anlama modelinin çeldiricilere verdiği olasılık kütlesi) ve çeşitlilik. https://aclanthology.org/2023.eval4nlp-1.2
- Çeldirici üretimi taraması (survey): https://arxiv.org/pdf/2402.01512

**Gerçek öğrenci verisi olmadan güçlük tahmini**
- SMART (Scarlatos ve ark., EMNLP 2025): IRT'ye hizalanmış simüle öğrenciler. https://arxiv.org/html/2507.05129v2
- Doğrudan metinden güçlük tahmini zayıf korelasyon verir. https://arxiv.org/abs/2601.09953v1
- Pilot öncesi kaba tarama olarak kullanılabilir. Doğrulama yerine geçmez.

**Paralel form eşdeğerliği**
- Ortalamaların eşdeğerliği için TOST (iki tek yönlü test) kullanılabilir. https://support.sas.com/documentation/cdl/en/statug/63962/HTML/default/statug_ttest_a0000000128.htm
- TOST'un paralel test formlarına uygulandığı bir kaynak bulunamadı.
- Ön/son formları öğrenciler arasında dönüşümlü vermek (counterbalancing) standart bir uygulamadır, ama kaynağı doğrulanmadı.

---

## 3. Kavram haritası ve bilgi yapısı çıkarımı

**Önerme (proposition) düzeyinde P/R/F1**
- Falke ve Gurevych (EMNLP 2017) haritayı önermeler kümesi olarak ele alır ve üç eşleştirme yöntemi kullanır:
    - Strict Match: kök bulma (stemming) sonrası tam eşleşme
    - METEOR: eş anlamlı ve kısmi eşleşmeye puan verir
    - ROUGE-2
- Temel çizgi (baseline) sonuçları: METEOR F1 0,17, ROUGE-2 F1 0,089, strict F1 0,001.
- Bu sonuç tam eşleşmenin pratikte işe yaramadığını gösteriyor.
- Kaynak: https://aclanthology.org/D17-1320

**LLM tabanlı çıkarım**
- Galletti, Blin ve Ilkou (LDK 2025): METEOR tabanlı F1 25,7 ve 28,5. Önceki çalışmalar %20'nin altında.
- Kaynak: https://aclanthology.org/2025.ldk-1.10

**Yumuşak (anlamsal) eşleştirme**
- Gömme (embedding) benzerlik eşiği taranarak P/R/F1 hesaplanabilir. Bir çalışmada τ ≈ 0,6'dan itibaren eşleşmeler güvenilir. https://arxiv.org/pdf/2509.00140
- Ya da bir LLM, iki üçlünün anlamsal olarak eşdeğer olup olmadığına karar verir, sonra P/R/F1 hesaplanır. https://arxiv.org/pdf/2505.24163
- BERTScore ile halüsinasyon ve eksiklik ölçümü: https://web3.arxiv.org/pdf/2502.05239

**Ön koşul ilişkisi çıkarımı**
- Kavram çiftleri üzerinde ikili sınıflandırma olarak ele alınır. Accuracy, F1 ve AUC raporlanır.
- LectureBank: 1352 ders dosyası, 208 etiketli konu. https://arxiv.org/pdf/1811.12181
- LLM gömmeleriyle kavram grafiği kurtarma: https://arxiv.org/pdf/2402.14293
- İnce ayarlı LLM ile ön koşul tespiti: Aytekin ve Saygın (2024), https://research.sabanciuniv.edu/id/eprint/49789/ (sayıları doğrulanmadı).

**Yapı metrikleri**
- Novak–Gowin yapısal puanlama:
    - geçerli önerme 1 puan
    - her hiyerarşi düzeyi 5 puan
    - her çapraz bağ 10 puan
    - her örnek 1 puan
- Kaynak: https://www.cambridge.org/core/books/art-of-educating-with-v-diagrams/scoring-criteria-for-concept-maps/3B0D1CE4A993A751BFC9B36461B5ECDF
- McClure, Sonak ve Suen (1999) altı puanlama yöntemini karşılaştırdı:
    - Puanlayıcılar arası güvenirlik r = .23 ile .76 arasında.
    - En güvenilir yöntem, önermeleri tek tek değerlendiren yöntemdi.
    - "Usta harita" (master map) benzerliği geçerlilik kanıtı olarak kullanıldı.
    - Kaynak: https://pure.psu.edu/en/publications/concept-map-assessment-of-classroom-learning-reliability-validity/

---

## 4. Üretilen öğretim içeriğinin kalitesi

**Olgusal kesinlik (FActScore; Min ve ark., EMNLP 2023)**
- Metin atomik olgulara bölünür. Güvenilir bir kaynakla desteklenen olguların yüzdesi hesaplanır.
- Otomatik tahminin hatası %2'nin altında.
- Kaynak: https://aclanthology.org/2023.emnlp-main.741

**Kaynağa sadakat (RAGAS; Es ve ark., 2023)**
- Faithfulness: cevaptaki ifadelerden bağlamla desteklenenlerin oranı (|V|/|S|).
- Answer relevance: cevaptan sorular üretilir, asıl soruyla benzerliği ölçülür.
- Context relevance: makalede bu ad kullanılır. Sonraki belgelerde "context precision" adıyla geçer.
- Kaynak: https://arxiv.org/abs/2309.15217
- Bizdeki karşılığı: Mod A'da konu anlatımı ve segment metinleri, yüklenen kaynağa karşı ölçülebilir. Mod B'de ise bulunan web sayfalarına karşı.

**LLM-as-judge güvenilirliği**
- Zheng ve ark. (NeurIPS 2023): GPT-4 yargıcı insanlarla %80'in üzerinde uyuşuyor, bu da insan–insan uyumu düzeyinde. Konum, uzunluk ve kendini kayırma yanlılıkları raporlanıyor. https://arxiv.org/abs/2306.05685
- G-Eval (Liu ve ark., EMNLP 2023): özetlemede insanla Spearman 0,514. https://arxiv.org/abs/2303.16634
- Panickssery, Bowman ve Feng (NeurIPS 2024): LLM'ler kendi ürettikleri metni kayırıyor. Kendini tanıma yeteneği ile bu yanlılık doğrusal ilişkili. https://arxiv.org/abs/2404.13076
- **Bizim için sonuç: üreten modelle yargıç model farklı olmalı.**
- Eğitimde uyum oranları rubriğe göre değişiyor:
    - Eğitim kaynakları için alaka etiketlerinde κ en fazla 0,65.
    - İkinci dil eğitiminde κ = 0,746.
    - Kaynak: https://arxiv.org/pdf/2607.08842 (özetten).
    - Bir ders planı çalışmasında öğretmen geri bildirimi rubrik puanlarından daha bilgilendirici bulundu. https://arxiv.org/pdf/2508.16659v1 (özetten)

**Pedagojik kalite rubrikleri**
- Maurya ve ark. (NAACL 2025) 8 boyut tanımlar: hata tespiti, hatanın yeri, cevabı açık etme, yönlendirme, uygulanabilirlik, tutarlılık, ton, insansılık. MRBench'te 192 diyalog ve 1596 yanıt var. https://arxiv.org/abs/2412.09416
- Not: bu çerçeve diyalog tutorları içindir. Bizim tek yönlü derse ancak kısmen uyar.
- Slide2Lecture/MAIC (Zhang-Li ve ark., 2024): üretilen anlatım metni 1–5 Likert ile puanlandı (Tone, Clarity, Supportive, Matching). Her slaytı 3 kitle işçisi (crowd annotator) puanladı, sistem insan metinleriyle karşılaştırıldı. https://arxiv.org/html/2409.07372

**Türkçe okunabilirlik**
- Ateşman (1997), Flesch formülünün Türkçe uyarlamasıdır:
    - Okunabilirlik = 198,825 − 40,175 × (hece/kelime) − 2,610 × (kelime/cümle)
    - Bantlar: 90–100 çok kolay, 70–89 kolay, 50–69 orta, 30–49 zor, 1–29 çok zor.
- Alternatifler: Bezirci–Yılmaz (2010) ve Çetinkaya–Uzun (2010). Aynı metne farklı düzey verebilirler.
- Kaynaklar: https://dergipark.org.tr/en/download/article-file/1942363 ve https://dergipark.org.tr/en/pub/deumffmd/article/492667

---

## 5. Kişiselleştirme ve adaptasyonun etkisi

**Ön test çıkarımının doğruluğu: "ek problem" yöntemi (ALEKS)**
- Matayoshi ve ark. (EDM 2024): her yerleştirme testine sonucu etkilemeyen, rastgele seçilmiş bir ek konu sorusu eklenir. Bu sorunun cevabı tahminin gerçek etiketidir.
- 116.276 değerlendirmede AUROC 0,889, nokta-çift serili korelasyon 0,682.
- Tahmin edilen bilgi durumuna göre doğru oranları:
    - "Biliyor" denenlerde 0,834
    - "Bilmiyor" denenlerde 0,084
    - "Belirsiz" denenlerde 0,422
- Kaynak: https://educationaldatamining.org/EDM2024/proceedings/2024.EDM-industry.61/index.html
- Bizim harita üzerindeki çıkarımımızın (P44) kuramsal akrabası bilgi uzayı kuramıdır (Knowledge Space Theory; Falmagne ve Doignon). Bu yöntem sistemimize doğrudan uyar.

**Bilgi izleme (knowledge tracing) metrikleri**
- AUC baskın metrik. Accuracy ve F1 eşiğe bağlı. Kalibrasyon için Brier skoru ve log-loss önerilir.
- Yalnızca maddelerin doğru cevaplanma oranını kullanan önemsiz bir model bile AUC 0,72'ye ulaşabiliyor.
- Kaynaklar: https://aclanthology.org/2026.aimecon-main.12.pdf ve https://educationaldatamining.org/EDM2025/proceedings/2025.EDM.industry-papers.46/index.html

**Kişiselleştirilmiş içeriğin değerlendirilmesi**
- Ortak tek bir metrik yok. Kullanılan yöntemler:
    - Uzman rubriğinde ayrı bir "Personalization Quality" boyutu (LectūraAgents). https://arxiv.org/pdf/2606.16428
    - LLM-yargıç döngüleri (GAIMA). https://journals.flvc.org/FLAIRS/article/view/141858
    - Kişiselleştirilmiş ve standart içerik karşılaştırması (PAGE, 2025): öğrenme çıktısı, ilgi, algılanan uygunluk, güven. https://arxiv.org/abs/2509.15068
- LLM değerlendirmeleri öğrencinin algısıyla örtüşmeyebilir. https://arxiv.org/pdf/2602.11650

**[öneri] Profil ayırt edilebilirliği testi**
- KT2 betiği (`backend/scripts/kt2_two_profiles.py`) zaten aynı konudan iki profile iki ders üretiyor.
- Kör bir yargıca (insan ya da farklı bir LLM) iki profil ve iki ders verilir: "Hangi ders hangi profile ait?" diye sorulur. Eşleştirme doğruluğu ölçülür.
- Ek olarak kodla iki şey ölçülebilir:
    - Atanan derinliğin içerikte karşılığı var mı: kavram başına süre ve kelime sayısı, "atla" denen kavramın içerikte geçmemesi.
    - İki ders arasındaki metin benzerliği.

---

## 6. Kullanıcı deneyimi ve algı

Türkçe uyarlaması olan ölçekler özellikle belirtildi.

| Ölçek | Ölçtüğü | Türkçe uyarlama | Kaynak |
|---|---|---|---|
| SUS (10 madde, 0–100) | Kullanılabilirlik. 68 civarı ortalama kabul edilir (Sauro). Bangor ve ark. (2009) sıfat ölçeği ekledi. | **SUS-TR**: Demirkol ve Şeneler (2018), 324 üniversite öğrencisi | https://uxpajournal.org/wp-content/uploads/sites/7/pdf/JUS_Bangor_May2009.pdf · https://dergipark.org.tr/download/article-file/570831 |
| Paas zihinsel çaba (1 madde, 9'lu) | Harcanan zihinsel çaba | Ayrı bir uyarlama bulunamadı (tek madde). Doğrulanmadı. | https://link.springer.com/article/10.1007/s11251-024-09692-6 |
| Leppink ve ark. (2013), 10 madde | İçsel, dışsal ve etkili (germane) bilişsel yük | **Var**: Türel ve Alpsülün (2025), n=221, α ≈ .93 | https://dergipark.org.tr/tr/pub/kefad/article/1600402 |
| Klepsch ve ark. (2017), 7 madde | Üç tür bilişsel yük | **Var**: Kapıcı ve Akçay (2025) | https://dergipark.org.tr/tr/pub/education/article/1516700 |
| NASA-TLX | İş yükü | Doğrudan bir Türkçe geçerlik-güvenirlik çalışması bulunamadı. Doğrulanmadı. | — |
| IMI (İçsel Güdülenme Envanteri) | İlgi/zevk, yeterlik, baskı vb. | **Var**: Çalışkur ve Demirhan (2013). Kısa form: Duman, Horzum ve Randler (2020) | https://dergipark.org.tr/tr/pub/usaksosbil/article/232593 · https://dergipark.org.tr/en/pub/pes/article/802000 |
| IMMS (Keller ARCS, 36 madde) | Öğretim materyaline yönelik motivasyon | **Var**: Kutu ve Sözbilir (2011). ÖMMÖ, 33 madde: Dinçer ve Doğanay (2016) | https://dergipark.org.tr/en/pub/ilkonline/article/260472 |
| Agent Persona Instrument (API; revize sürümü API-R) | Pedagojik ajan algısı: öğrenmeyi kolaylaştırma, güvenilirlik, insansılık, ilgi çekicilik | Türkçe uyarlama bulunamadı. Doğrulanmadı. | https://amybaylor.com/pubs/2005ticl/ · https://unpaywall.org/10.1016%2Fj.compedu.2018.07.005 |

**Avatar ve eğitim videosu bulguları**
- Netland ve ark. (2025), *Computers & Education* 224, 105164:
    - 447 katılımcı.
    - AI videolarıyla insan videoları arasında sınav sonucunda anlamlı fark yok.
    - Katılımcılar insan videolarından daha çok keyif aldı.
    - Katılımcılar ücretli çevrimiçi panelden geliyordu.
    - Kaynak: https://media-and-learning.eu/subject/artificial-intelligence/when-ai-took-over-my-teaching-videos-students-enjoyed-them-less-but-learned-the-same/
- Castro-Alonso ve ark. (2021) meta-analizi:
    - Pedagojik ajanların genel etkisi küçük (g+ = 0,20).
    - 2D ajanlar (g+ = 0,38) 3D ajanlardan (g+ = 0,11) daha etkili.
    - Ses ve hareket etkiyi düzenleyen (moderatör) değişken çıkmadı.
    - Bizim 2D avatar seçimimizle uyumlu.
    - Kaynak: https://research.birmingham.ac.uk/en/publications/effectiveness-of-multimedia-pedagogical-agents-predicted-by-diver/

---

## 7. Sistem metrikleri

**Maliyet ve süre raporlama örnekleri**
- Slayttan anlatımlı ders videosu (Holmberg, 2025):
    - Video saati başına 1 dolardan az.
    - Vurgu hizalamasında F1 %92'nin üzerinde (1000 slayt).
    - Kaynak: https://arxiv.org/abs/2505.02966
- Tutor CoPilot (Wang ve ark., 2024):
    - API maliyeti 388 tutor için 2 ayda 1419,66 dolar, yılda tutor başına yaklaşık 20 dolar.
    - Ustalaşma (mastery) oranı +4 yüzde puanı.
    - Kaynaklar: https://arxiv.org/abs/2410.03017 ve https://www.povertyactionlab.org/evaluation/human-ai-cooperation-improve-tutoring-united-states
- MAIC canlı kullanımı (2024):
    - 556 gönüllüden 214'ü dersleri tamamladı.
    - 3103 oturum, 49.267 LLM çağrısı raporlandı.
    - Kaynak: https://arxiv.org/html/2409.07372
    - Ayrıca sahne denetleyicisi için ajan seçim doğruluğu ölçüldü: her ayar için 100 rastgele çağrı elle etiketlendi.

**Hata ve yeniden deneme oranları**
- Benzer sistemlerin bunu standart biçimde raporladığına dair bir kaynak bulunamadı. Doğrulanmadı.

**TTS kalitesi**
- MOS, ITU-T P.800 ACR'ye göre 1–5 ölçekle ölçülür. Kaynak: https://www.itu.int/ITU-T/recommendations/rec.aspx?rec=12972
- Konuşma sentezi değerlendirme rehberi (2025): P.800'e atıf yapılmalı, protokolden sapmalar yazılmalı, farklı yöntemlerle elde edilmiş MOS değerleri karşılaştırılmamalı. https://arxiv.org/pdf/2503.03250v2
- Otomatik metrikler:
    - Anlaşılırlık: Whisper ile WER.
    - Konuşmacı benzerliği: WavLM ya da WeSpeaker gömmelerinin kosinüs benzerliği.
    - Tahmini MOS: UTMOS. Alan dışında tutarsız olabiliyor.
    - Kaynak: https://arxiv.org/pdf/2506.19441v2
- Konuşmacı benzerliği metriği, [tts_arastirmasi.md](tts_arastirmasi.md)'deki "voxcpm2 sesi sabitleyemiyor" sorununu sayıyla ölçmenin yoludur [öneri].

---

## 8. Benzer sistemlerin raporladıkları

- **Kestin ve ark. (2025):** ön/son test medyanları, kazanç oranı, görevde geçen süre, algı anketi.
- **Bastani ve ark. (2025):** pratik puanı ve yardımsız sınav puanı ayrı ayrı. Öğrencilerin kendi öğrenmelerini olduğundan iyi sandığı da raporlanmış.
- **LearnLM (Google, 2024):** yedi ölçüt seti (benchmark), öğretmen tercih çalışması, pedagojik özniteliklerde karşılaştırma. https://arxiv.org/abs/2407.12687v1
- **LearnLM (2024 sonu):** uzman tercih marjları; GPT-4o'ya +%31. https://arxiv.org/html/2412.16429
- **MAIC / Slide2Lecture:** Likert ile içerik kalitesi, ablasyon, 22 kişilik sınıf içi anket, çevrimiçi kayıt ve anket.
- **Isley ve ark. (2025), Bhandari ve ark. (2024):** sorularda IRT güçlük ve ayırt edicilik.
- **Netland ve ark. (2025), Leiker ve ark. (2023):** sınav puanı, keyif ve algı.
- **Tutor CoPilot (2024):** ustalaşma oranı ve maliyet.

---

## Tablo: metrik, aşama, veri, maliyet

| Metrik | Ne ölçer | Hangi aşama | Gereken veri | Maliyet/zorluk |
|---|---|---|---|---|
| ⟨g⟩, öğrenci bazında c, d_av/d_z, Wilcoxon | Öğrenme kazanımı | Ön/son test | Ön ve son test cevapları | Düşük |
| Kavram bazında kazanç matrisi | Hangi kavramda kazanım var | Ön/son test + planlayıcı | Soru–kavram eşlemesi (zaten var) | Düşük |
| Çıkarım doğruluğu (ek problem: AUROC, durum başına doğru oranı) | Haritadan çıkarımın doğruluğu | Ön test çıkarımı (P44) | Her öğrenciye 2–4 sınama sorusu | Orta |
| KTK p, nokta-çift serili, işlevsiz çeldirici | Soru kalitesi (ampirik) | Agent 1 testleri | Katılımcı cevapları (n küçük, sadece betimsel) | Düşük |
| IWF kural kontrolü + LLM | Madde yazım kusurları | Agent 1 testleri | Yalnızca sorular | Düşük–orta |
| Cevaplanabilirlik / tahmin edilebilirlik [öneri] | Soru kaynağa dayalı mı, ipucu sızdırıyor mu | Agent 1 testleri | Sorular + kaynak; farklı bir LLM'in soruları kaynakla ve kaynaksız çözmesi | Düşük |
| Paralel form eşdeğerliği (form başına p, TOST) | Ön ve son test aynı zorlukta mı | Agent 1 | Formları dönüşümlü veren pilot | Orta |
| Kavram haritası P/R/F1 (yumuşak eşleştirme), ön koşul kenarı F1, yapı metrikleri | Bilgi yapısı | Agent 1 | Referans haritalar (3 konu, `eval/concept_maps/`) | Düşük (mevcut) |
| Olgusal kesinlik / sadakat (FActScore/RAGAS benzeri) | Doğruluk, kaynağa bağlılık | Konu anlatımı, Agent 3 | Kaynak metin + yargıç LLM + insan örneklemi | Orta |
| Pedagojik rubrik (insan + LLM-yargıç, κ/α) | Açıklık, uygunluk, yapı | Agent 2/3 | 2 puanlayıcı + rubrik | Orta–yüksek |
| Ateşman okunabilirlik | Metin zorluğu | Agent 3 (`say.spoken`, ekran metni) | Metin | Düşük |
| Profil ayırt edilebilirliği + derinlik–içerik uyumu [öneri] | Kişiselleştirme gerçekten farklı ve uygun mu | Planlayıcı → Agent 2/3 | KT2 ders çiftleri | Düşük–orta |
| SUS-TR | Kullanılabilirlik | Tüm arayüz | Anket | Düşük |
| Paas (tek madde) / Leppink-TR | Bilişsel yük | Ders oynatma | Anket | Düşük |
| IMI kısa form / IMMS-TR (seçili alt boyutlar) | Motivasyon | Ders | Anket | Düşük |
| Avatar algısı (API-R'den seçili maddeler) | Sanal öğretmen algısı | Avatar | Anket (Türkçesi yok, çeviri gerekir) | Orta |
| MOS (ACR 1–5), WER, konuşmacı benzerliği | Ses kalitesi ve tutarlılığı | Medya (TTS) | Ses dosyaları; MOS için dinleyici | Düşük (otomatik) / orta (MOS) |
| Aşama başına gecikme, ders başına token/maliyet, yeniden deneme ve uyarı oranı | Sistem başarımı | Tüm pipeline | `runs/` kayıtları (`timings.json`, `llm_calls.jsonl`, `llm_warnings/`) | Düşük |

---

## Bizim için öneri (öncelik sırasıyla)

1. **Ön/son test kazanımı, öğrenci ve kavram bazında** (kodla otomatik)
    - Öğrenci başına c, grup için ⟨g⟩, d_av ve d_z, Wilcoxon işaretli sıra testi, bootstrap güven aralığı.
    - Hangi d'nin kullanıldığı açıkça yazılmalı.
    - Bastani ve ark.'nın gösterdiği gibi, son test yardımsız ve dersten ayrı yapılmalı. Akışımız buna zaten uyuyor.
2. **Ön test çıkarımının doğruluğu** (kodla otomatik; ek soru gerekir)
    - ALEKS'in ek problem yöntemi uygulanır. Her öğrenciye, çıkarımın "biliyor" ya da "bilmiyor" dediği kavramlardan, karara katılmayan 2–4 sınama sorusu sorulur.
    - Durum başına doğru oranı ve AUROC raporlanır.
    - Sistemin en özgün iddiasını doğrudan sınar.
3. **Soru kalitesi** (kodla otomatik, insan incelemesi küçük örneklemle)
    - Mevcut kodla kontrol edilen kurallara IWF ölçütlerinden kural tabanlı olanlar eklenir.
    - Farklı bir modelle cevaplanabilirlik testi yapılır: model soruyu kaynakla doğru çözebilmeli, kaynaksız çözme oranı düşük olmalı.
    - Pilottan sonra KTK p değerleri ve çeldirici seçim dağılımları yalnızca betimsel olarak raporlanır. p = 0 ya da 1 çıkan maddeler işaretlenir.
4. **İçeriğin doğruluğu ve kaynağa sadakati** (yarı otomatik)
    - Konu anlatımı ve segment metinleri atomik ifadelere bölünür. Üretimde kullanılmayan bir LLM, kaynakla desteklenen ifadelerin oranını hesaplar.
    - Yaklaşık 50 ifadelik bir alt örneklemi iki kişi elle etiketler. Yargıçla insan arasındaki uyum κ ya da Krippendorff α ile raporlanır. α ≥ 0,80 güvenilir, 0,667–0,80 arası yalnızca temkinli sonuç için uygundur. Kaynak: https://pmc.ncbi.nlm.nih.gov/articles/PMC6245899
5. **Kişiselleştirme ayırt edilebilirliği** [öneri] (kod + LLM ya da insan yargıç)
    - KT2 çiftlerinde kör profil eşleştirmesi yapılır.
    - Kodla derinlik–içerik uyumu ölçülür: "atla" denen kavramın geçmemesi, "detaylı" denen kavramın süre payı.
6. **SUS-TR** (anket, yaklaşık 2 dk)
    - Ortalama tek başına değil, Bangor ve ark.'nın sıfat ölçeği ve 68 referansıyla birlikte yorumlanır.
7. **Bilişsel yük ve motivasyon** (anket)
    - Bilişsel yük için Paas tek maddesi, gerekirse Leppink'in Türkçe formu.
    - Motivasyon için IMI'nin kısa Türkçe formu, ya da ilgi/zevk alt boyutu.
    - Avatar ve ses için 3–5 maddelik algı soruları (API-R'den uyarlanmış) ve bir açık uçlu soru.
8. **Sistem metrikleri** (kodla otomatik, `runs/` üzerinden)
    - Aşama başına süre, ders başına token ve maliyet.
    - Yeniden deneme oranı ve kural uyarısı oranı (ör. P28 kelime sayısı uyarıları).
9. **TTS** (otomatik + küçük dinleme testi)
    - Ders içi adımlar arasında konuşmacı gömmesi kosinüs benzerliği (ses tutarlılığı).
    - Whisper ile WER.
    - Katılımcılara 5–6 klip için ACR 1–5 MOS. MOS değeri diğer çalışmalarla karşılaştırılmaz.
10. **Kavram haritası değerlendirmesinin genişletilmesi** (kodla otomatik)
    - Mevcut karşılaştırmaya (`eval/concept_maps/`) yumuşak eşleştirmeyle P/R/F1, ön koşul kenarı F1'i ve yapı metrikleri eklenir: düzey sayısı, çapraz bağ sayısı.

**Küçük örneklemin sınırları**
- 5–10 kişiyle anlamlılık testlerinin gücü çok düşüktür. Anlamlı çıkmayan bir fark "fark yok" demek değildir. Leiker ve ark. da bunu vurgular.
- Kontrol grubu olmadığı için kazanım derse nedensel olarak bağlanamaz. Test etkisi, ortalamaya dönüş ve paralel formların eşdeğer olmaması alternatif açıklamalardır.
- n = 10 ile madde istatistikleri çok kararsızdır. Bir kişi %10 demektir. Bu yüzden %5'lik işlevsiz çeldirici eşiği anlamsızlaşır. IRT uygulanamaz.
- Anket ortalamaları betimsel olarak raporlanmalı, genellenmemelidir.
- Yapılabilecekler:
    - Etki büyüklüklerini güven aralığıyla vermek.
    - Öğrenci bazında ve kavram bazında betimsel tablolar.
    - Formları dönüşümlü vermek.
    - Katılımcı içi karşılaştırmalar. Ör. aynı kişide atlanan ve detaylı anlatılan kavramların kazanımı.
    - Bulguları "pilot" ve "uygulanabilirlik" (feasibility) çerçevesinde sunmak.

---

## Kaynak listesi

1. Hake, R. R. (1998). Interactive-engagement versus traditional methods. *Am. J. Phys.* 66, 64. https://web.mit.edu/jrankin/www/Active_Learning/hake_active_phys.pdf
2. Hake, R. R. (2001). Lessons from the physics-education reform effort. https://arxiv.org/pdf/physics/0106087
3. Marx, J. ve Cummings, K. (2007). Normalized change. *Am. J. Phys.* 75(1). https://www.per-central.org/items/detail.cfm?ID=5378
4. PhysPort. Normalized gain: What is it… https://physport.org/expert/gain
5. Nissen, Talbot, Thompson, Van Dusen (2018). A comparison of Hake's g and Cohen's d… *PRPER* 14. https://arxiv.org/abs/1612.09180
6. Lakens, D. (2013). Calculating and reporting effect sizes… *Front. Psychol.* https://www.frontiersin.org/articles/10.3389/fpsyg.2013.00863/full
7. One-Group Designs (Research Methods in Psychology, KPU). https://kpu.pressbooks.pub/psychmethods4e/chapter/one-group-designs/
8. Kestin ve ark. (2025). AI tutoring outperforms in-class active learning. *Sci. Rep.* https://pmc.ncbi.nlm.nih.gov/articles/PMC12179260/
9. Bastani, Bastani, Sungu, Ge, Kabakcı, Mariman (2025). Generative AI without guardrails can harm learning. *PNAS* 122(26). https://papers.ssrn.com/abstract=4895486
10. Leiker, Gyllen, Eldesouky, Cukurova (2023). Generative AI for learning: synthetic learning videos. AIED. https://arxiv.org/abs/2304.03784
11. Netland, von Dzengelevski, Tesch, Kwasnitschka (2025). Comparing human-made and AI-generated teaching videos. *Computers & Education* 224. https://doi.org/10.1016/j.compedu.2024.105164
12. Castro-Alonso ve ark. (2021). Effectiveness of multimedia pedagogical agents… meta-analysis. https://research.birmingham.ac.uk/en/publications/effectiveness-of-multimedia-pedagogical-agents-predicted-by-diver/
13. Tarrant, Ware, Mohammed (2009). Functioning and non-functioning distractors. *BMC Med. Educ.* 9:40. https://link.springer.com/content/pdf/10.1186/1472-6920-9-40.pdf
14. FSU. Item Analysis. https://testing.fsu.edu/sites/g/files/upcbnu2391/files/media/PDFs/ItemAnalysis.pdf
15. Bhandari, Liu, Kwak, Pardos (2024). Evaluating the psychometric properties of ChatGPT-generated questions. *C&E: AI* 7. https://doaj.org/article/eac7a747885b4416ac405d13b03face0
16. Isley ve ark. (2025). Assessing the Quality of AI-Generated Exams. https://arxiv.org/abs/2508.08314
17. Kıyak ve Emekli (2024). ChatGPT prompts for generating MCQs in medical education… https://avesis.gazi.edu.tr/yayin/67413661-6be7-46d8-b18b-80e381f27a46/
18. Moore, Nguyen, Chen, Stamper (2023). Assessing the Quality of MCQs Using GPT-4 and Rule-Based Methods. EC-TEL. https://arxiv.org/abs/2307.08161
19. Moore ve ark. (2024). SAQUET. https://arxiv.org/abs/2405.20529v1
20. Scaria, Chenna, Subramani (2024). Automated Educational Question Generation at Different Bloom's Levels. AIED. https://arxiv.org/abs/2408.04394
21. Raina ve ark. (2023). Assessing Distractors in Multiple-Choice Tests. Eval4NLP. https://aclanthology.org/2023.eval4nlp-1.2
22. Distractor Generation survey (2024). https://arxiv.org/pdf/2402.01512
23. Scarlatos ve ark. (2025). SMART. EMNLP. https://arxiv.org/html/2507.05129v2
24. Take Out Your Calculators… (2026). https://arxiv.org/abs/2601.09953v1
25. SAS. TOST Equivalence Test. https://support.sas.com/documentation/cdl/en/statug/63962/HTML/default/statug_ttest_a0000000128.htm
26. Falke ve Gurevych (2017). Bringing Structure into Summaries. EMNLP. https://aclanthology.org/D17-1320
27. Galletti, Blin, Ilkou (2025). Automated Concept Map Extraction from Text. LDK. https://aclanthology.org/2025.ldk-1.10
28. LLM-based zero-shot triple extraction (2025). https://arxiv.org/pdf/2509.00140
29. LKD-KGC (2025). https://arxiv.org/pdf/2505.24163
30. Li ve ark. (2018). LectureBank. https://arxiv.org/pdf/1811.12181
31. LLMs for Concept Graph Recovery (2024). https://arxiv.org/pdf/2402.14293
32. Novak ve Gowin puanlama ölçütleri (Cambridge). https://www.cambridge.org/core/books/art-of-educating-with-v-diagrams/scoring-criteria-for-concept-maps/3B0D1CE4A993A751BFC9B36461B5ECDF
33. McClure, Sonak, Suen (1999). Concept map assessment… reliability, validity. https://pure.psu.edu/en/publications/concept-map-assessment-of-classroom-learning-reliability-validity/
34. Min ve ark. (2023). FActScore. EMNLP. https://aclanthology.org/2023.emnlp-main.741
35. Es, James, Espinosa-Anke, Schockaert (2023). RAGAS. https://arxiv.org/abs/2309.15217
36. Zheng ve ark. (2023). Judging LLM-as-a-Judge. NeurIPS. https://arxiv.org/abs/2306.05685
37. Liu ve ark. (2023). G-Eval. EMNLP. https://arxiv.org/abs/2303.16634
38. Panickssery, Bowman, Feng (2024). LLM Evaluators Recognize and Favor Their Own Generations. NeurIPS. https://arxiv.org/abs/2404.13076
39. Maurya ve ark. (2025). Unifying AI Tutor Evaluation. NAACL. https://arxiv.org/abs/2412.09416
40. Zhang-Li ve ark. (2024). Awaking the Slides (Slide2Lecture). https://arxiv.org/html/2409.07372
41. Yu ve ark. (2024). From MOOC to MAIC. https://arxiv.org/abs/2409.03512
42. Jurenka ve ark. (2024). Towards Responsible Development of GenAI for Education (LearnLM). https://arxiv.org/abs/2407.12687
43. LearnLM: Improving Gemini for Learning (2024). https://arxiv.org/html/2412.16429
44. Ateşman (1997) formülü ve Türkçe formüller (DergiPark). https://dergipark.org.tr/en/download/article-file/1942363
45. Bezirci ve Yılmaz (2010). DEUFMD. https://dergipark.org.tr/en/pub/deumffmd/article/492667
46. Matayoshi, Cosyn, Lechuga, Uzun (2024). An Evaluation of a Placement Assessment for an Adaptive Learning System. EDM. https://educationaldatamining.org/EDM2024/proceedings/2024.EDM-industry.61/index.html
47. Knowledge tracing metrikleri (AIME-Con 2026). https://aclanthology.org/2026.aimecon-main.12.pdf
48. Practical Evaluation of Deep KT Models (Khan Academy, EDM 2025). https://educationaldatamining.org/EDM2025/proceedings/2025.EDM.industry-papers.46/index.html
49. Lim ve ark. (2025). Learning in Context (PAGE). https://arxiv.org/abs/2509.15068
50. LectūraAgents (2026). https://arxiv.org/pdf/2606.16428
51. Evaluating Personalized Content Using LLMs (FLAIRS). https://journals.flvc.org/FLAIRS/article/view/141858
52. Learner-Aware Design of LLM-Generated Feedback (2026). https://arxiv.org/pdf/2602.11650
53. Bangor, Kortum, Miller (2009). Determining What Individual SUS Scores Mean. *JUS*. https://uxpajournal.org/wp-content/uploads/sites/7/pdf/JUS_Bangor_May2009.pdf
54. Demirkol ve Şeneler (2018). SUS-TR. Uşak Üniv. SBD. https://dergipark.org.tr/download/article-file/570831
55. Paas (1992) ölçeğine atıf: https://link.springer.com/article/10.1007/s11251-024-09692-6
56. Türel ve Alpsülün (2025). Leppink bilişsel yük ölçeği Türkçe uyarlaması. https://dergipark.org.tr/tr/pub/kefad/article/1600402
57. Kapıcı ve Akçay (2025). Klepsch ölçeği Türkçe uyarlaması. https://dergipark.org.tr/tr/pub/education/article/1516700
58. Çalışkur ve Demirhan (2013). İçsel Güdülenme Envanteri. https://dergipark.org.tr/tr/pub/usaksosbil/article/232593
59. Duman, Horzum, Randler (2020). Kısa içsel motivasyon ölçeği. https://dergipark.org.tr/en/pub/pes/article/802000
60. Dinçer ve Doğanay (2016). ÖMMÖ (IMMS). https://dergipark.org.tr/en/pub/ilkonline/article/260472
61. Ryu ve Baylor (2005). Psychometric Structure of Pedagogical Agent Persona. https://amybaylor.com/pubs/2005ticl/
62. Schroeder, Romine, Craig (2018). API-R. *Computers & Education* 126. https://unpaywall.org/10.1016%2Fj.compedu.2018.07.005
63. ITU-T P.800 ailesi. https://www.itu.int/ITU-T/recommendations/rec.aspx?rec=12972
64. Speech synthesis evaluation guidelines (2025). https://arxiv.org/pdf/2503.03250v2
65. TTS otomatik metrikleri (WER, SIM, UTMOS) örneği. https://arxiv.org/pdf/2506.19441v2
66. Holmberg (2025). Generating Narrated Lecture Videos from Slides. https://arxiv.org/abs/2505.02966
67. Wang ve ark. (2024). Tutor CoPilot. https://arxiv.org/abs/2410.03017
68. J-PAL. Human-AI Cooperation to Improve Tutoring. https://www.povertyactionlab.org/evaluation/human-ai-cooperation-improve-tutoring-united-states
69. Krippendorff α eşikleri (PMC). https://pmc.ncbi.nlm.nih.gov/articles/PMC6245899

---

## Doğrulanamayan ya da emin olunmayan noktalar

- **Ayırt edicilik eşik bantları** (0,40 / 0,30 / 0,20): yalnızca ders slaytlarında bulundu. Ebel'e atfı doğrulanmadı.
- **Kestin ve ark. (2025) etki büyüklüğü:** bulunamadı. Medyan ve ortalama değerler kaynağa göre farklı (4,5'e 3,5 ve 4,4'e 3,6).
- **Bastani ve ark.'nın çalışmasının künyesi:** bazı kaynaklarda başlık "Generative AI can harm learning", PNAS sürümünde "…without guardrails…". Sayılar özetten alındı.
- **Scaria ve ark. (2024) rubriği:** 9 maddenin tam listesi doğrulanmadı. Yalnızca cevaplanabilirlik kapısı doğrulandı.
- **Kıyak ve Emekli'nin derleme sayıları** (medyan 0,67 / 0,28): arama özetinden alındı. Ayrıca Isley ve ark.'nın Kıyak ve Emekli'ye atfettiği "36 öğrenci, İngilizce öğretmenliği" çalışması doğrulanamadı.
- **NASA-TLX:** doğrudan bir Türkçe geçerlik-güvenirlik çalışması bulunamadı.
- **API ve API-R:** Türkçe uyarlama bulunamadı.
- **UEQ ve TAM:** Türkçe sürümleri aranmadı ya da bulunamadı.
- **SUS-TR:** Cronbach α değeri doğrulanmadı. Ortalamanın 68 olması Sauro'ya atfedilir, birincil kaynak okunmadı.
- **Türkçe uyarlamaların madde sayısı ve güvenirlik değerleri:** IMI, IMMS ve Leppink-TR için yalnızca özetler görüldü.
- **Wilcoxon, Hedges g ve dönüşümlü form verme:** standart uygulama olarak önerildi. Ayrı bir kaynakla doğrulanmadı.
- **Hata ve yeniden deneme oranları:** benzer sistemlerin bunları standart olarak raporladığına dair kaynak bulunamadı.
- **Yeni preprintler:** 2026 tarihli arXiv makalelerinin (2601–2609 numaralı) çoğu yalnızca özet düzeyinde görüldü. Hakem sürecinden geçip geçmedikleri kontrol edilmedi.
- **[öneri] işaretli yöntemler** literatürden değil, bu proje için önerilmiştir: profil ayırt edilebilirliği testi, kaynakla ve kaynaksız cevaplanabilirlik testi, konuşmacı benzerliğiyle ses tutarlılığı ölçümü.
