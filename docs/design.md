# Frontend Tasarımı — Pedagojik Araştırma ve Tema Önerisi

Tarih: 2026-10-15 · Amaç: Frontend'in görsel yönünü ve ekran davranışlarını öğrenme araştırmalarına dayandırmak

Durum: **Kabul edildi ve uygulandı (27 Ekim).** Öneri [proje_a_sistem_tasarimi.md](proje_a_sistem_tasarimi.md) içindeki **Alınan kararlar** bölümüne "Arayüz tasarımı" olarak girdi. Açık sorulara verilen cevaplar aşağıda, ilgili maddelerin altında. Segment sonu duraklaması ve avatar v1 (gerçek çizim) henüz uygulanmadı.

## Özet

- **Uygulama bir oyun ya da kurs kataloğu değil, kişisel bir öğretmen.** Kullanıcılar 13–30+ yaş arası, kendi dersini kendisi isteyen kişiler. Bağı kuran şeyler: tanıma testi, kullanıcının kendi kaynağı, ona özel ders ve kavram bazında gelişim.
- **Tasarımın üç işi var:**
    1. Ders sırasında öğrenmenin önünden çekilmek (gereksiz bilişsel yükü azaltmak).
    2. Ders dışındaki ekranlarda sıcak ve kişisel hissettirmek.
    3. İki bekleme ekranını ve iki testi kaygı yaratmayan anlara dönüştürmek.
- **Öneri: "Sıcak çalışma masası".** Uygulama iki katmandan oluşur ve bu katmanların dili bilinçli olarak farklıdır:
    - **Çerçeve** (ders dışındaki ekranlar): sıcak ve kişisel.
    - **Sahne** (ders): nötr ve sade.
- **Kanıtın gücü değişken.** Multimedya ilkeleri ve seductive details sonuçları güçlü; yazı tipi ve geri sayım sayacı konusundaki kanıt zayıf ya da karışık. Zayıf kanıta dayanan maddeler aşağıda işaretli.

## Uygulamadaki ekranlar

Mevcut frontend'de router yok; tek sayfa var: [App.tsx](../frontend/src/App.tsx). Bu sayfa örnek dersi hazırlatıp `LessonPlayer` ile oynatan bir geliştirme sayfası. Sistem akışına göre gereken ekranlar şunlar:

| # | Ekran | İçerik ve kurallar | Backend |
| --- | --- | --- | --- |
| 1 | Tanıma testi | Bir kez yapılır, sonra düzenlenebilir. 10 soru, hedef süre 2–3 dk (bkz. Modül 3) | Var: `POST/GET/PUT /learners` |
| 2 | Konu ve kaynak girişi | Mod A: konu adı, dosya (en fazla 20 MB), "sadece verilen kaynaklar" seçeneği. Mod B: yalnızca konu | Mod A var: `POST /topics` · Mod B Faz 2'de |
| 3 | Konu hazırlığı | SSE ile gelen ilerleme olayları ve bulunan kavramlar | Var: `GET /jobs/{id}/events`, `GET /topics/{id}` |
| 4 | Ön test | En fazla 5 dk, çoktan seçmeli. **Sonuç öğrenciye gösterilmez** | Var: `GET /topics/{id}/pre-test`, `POST …/answers` |
| 5 | Ders hazırlığı | 1. segment hazır olunca ders başlar | Planlayıcı ve yazıcı Faz 2'de |
| 6 | Ders oynatıcı | Sahne, sağ altta avatar, sadece durdur ve devam ettir | Var (`LessonPlayer`) |
| 7 | Son test | Ön testle aynı biçim, paralel form | Faz 2 |
| 8 | Sonuç | Kavram bazında ön test ↔ son test karşılaştırması | Faz 2 |

Muhtemelen gerekecek ama dokümanda tanımlı olmayan ekranlar:
- Karşılama
- Ana sayfa (yeni ders, geçmiş dersler)
- Profil düzenleme (tanıma testi formu yeniden kullanılabilir)
- Hata ve boş durumlar
- Faz 4 kullanıcı denemesi için kısa anket

## Araştırma bulguları

### Multimedya öğrenme ilkeleri (Mayer)

İlkeler, bilişsel yük türüne göre üç grupta toplanıyor:
- **Gereksiz yükü azaltanlar:** coherence, signaling, redundancy, contiguity.
- **Asıl yükü yönetenler:** segmenting, pre-training, modality.
- **Derin işlemeyi destekleyenler:** personalization, voice, image.

| İlke | Söylediği | Bizdeki karşılığı |
| --- | --- | --- |
| Coherence | Derse hizmet etmeyen kelime, görsel ve sesi çıkar; arka plan müziği koyma | Sahnede süs, dekor ve müzik yok |
| Signaling | Önemli olanı ok, vurgu gibi ipuçlarıyla işaretle | Odak, doğru ve hata vurguları yalnızca derste işaret için kullanılır |
| Redundancy | Sesli anlatım varken aynı metni ekranda tam yazma | Altyazı varsayılanda kapalı olmalı (bkz. Açık sorular) |
| Spatial contiguity | İlgili kelime ve görseli yan yana koy | Region layout zaten bunu sağlıyor; etiketler görselin yanında durur |
| Segmenting | Dersi öğrencinin hızında ilerleyen parçalara böl | Kavram başına segment yapısı buna uygun; segment sonu duraklaması düşünülebilir |
| Pre-training | Ana kavramların adlarını önceden tanıt | Konu hazırlığı ekranında bulunan kavram adları gösterilir |
| Personalization | Resmi değil, sohbet dilinde konuş | Arayüz metinleri rumuzla hitap eder ve sohbet dilinde yazılır |

### Duygusal tasarım

- Um ve Plass'ın çalışmalarında sıcak, doygun renkler ve yuvarlak, insansı formlar olumlu duygu, daha fazla çaba ve daha iyi kavrama ile ilişkili bulundu.
- **Koşul:** Renk öğrenmeyle ilgisiz, dekoratif bir resimde kullanılırsa dikkat yönlendirme etkisi faydalı olmuyor. Ayrıca bu çalışmalarda renk genellikle şekil ve yüz gibi öğelerle birlikte değiştirildiği için etkisi tek başına ölçülemiyor.
- **Sonuç:** Sıcaklık çerçeveye verilir, sahne nötr kalır.

### Seductive details

- İlgi çekici ama konuyla ilgisiz öğeler öğrenmeyi düşürüyor.
- Rey (2012) meta-analizi orta düzeyde olumsuz etki buldu. Sundararajan ve Adesope (2020) bunu 58 çalışmada g = −0.33 olarak ölçtü.
- Açıklamada en güçlü bulunan mekanizma dikkatin dağılması. Dikkat kontrolü zayıf olan öğrenciler daha çok etkileniyor.
- **Sonuç:** Sahneye maskot, dekoratif illüstrasyon ya da konfeti girmez.

### Avatar (pedagojik ajan)

- **Image principle:** Eğitmenin ya da ajanın ekranda görünmesi tek başına öğrenmeyi artırmıyor.
- **Embodiment:** Bakış, yüz ifadesi ve jest gibi insan benzeri davranışlar hem ajanın algılanışını hem öğrenilenin aktarımını iyileştiriyor (Mayer ve DaPra 2012). Davis (2018) meta-analizinde jest yapan ajanlar daha yüksek persona puanı ve öğrenme sonucu verdi.
- **Uncanny valley:** Gerçeğe yakın ama tam gerçek olmayan yüzler rahatsızlık yaratıyor ve dikkati dağıtıyor. Doğal davranan çizgi karakterler iyi çalışıyor. Detaylı görsel ama katı hareket güvenilirliği düşürüyor.
- **Persona etkisi:** Ajanın öğrenmeye doğrudan etkisi küçük, motivasyona etkisi büyük.
- **Sonuçlar:**
    - Avatar orta düzeyde stilize, 2D bir karakter olur; gerçekçi bir insan yüzü olmaz.
    - Öncelik çizimin detayında değil, davranışta: dudak senkronu, göz kırpma, içeriğe bakış.
    - Avatar bütün akışta aynı rehberdir. Tanıma testini o sorar, bekleme ekranında o konuşur. Derste küçük kalır ve sağ alttaki yerinden çıkmaz.

### Ses

- Craig ve Schroeder (2017) modern bir TTS sesinin öğrenme ve güvenilirlikte insan sesiyle aynı düzeyde değerlendirildiğini buldu. Eski TTS motorlarına dayanan "voice effect" bulguları bu nedenle sorgulanıyor.
- Not: Bu çalışmanın ayrıntılarını büyük ölçüde bir TTS satıcısının blogundan aldık.
- **Sonuç:** TTS yeterli. Sesin karakteri avatarla uyumlu olmalı (Modül 7).

### Ön test

- **Pretesting effect** (Richland, Kornell ve Kao 2009): Ders öncesinde yanlış cevaplanan sorular bile sonraki öğrenmeyi artırıyor. Etki yalnızca yanlış cevaplanan sorular analiz edildiğinde de görüldü.
- **Sonuç:** Ön test sınav gibi değil, ısınma gibi sunulur. Örnek metin: "Bilmemen normal; tahmin etmek de öğrenmene yardım eder." Bu çerçeve "sonuç gösterilmez" kararıyla da uyumlu.

### Görünür süre sayacı

- Görünür bir sayaç bazı çalışmalarda kaygıyı azalttı, bazılarında kaygısı yüksek öğrencilerin süreli testte daha kötü sonuç aldığı görüldü. Performansa etkisi belirsiz.
- Öğrencilere sayaç türünü seçtirmek performansı değiştirmedi ama daha kapsayıcı bir ortam sağladı. Blackboard sayacı gizleme seçeneğini kaygıyı azaltmak için ekledi.
- **Kanıt zayıf ve karışık.**
- **Sonuç:** Saniye saniye geri sayan bir sayaç yerine "Soru 3/8" gibi ilerleme gösterilir. 5 dakika bir rehber olarak kalır.

### Bekleme ekranları

- **Labor illusion / operational transparency** (Buell ve Norton 2011): Yapılan işi görünür kılmak hizmetin algılanan değerini artırıyor. Gerçek işe karşılık gelmeyen sahte gecikmeler ise fark edildiğinde güveni bozuyor.
- Bu konu bizim için kritik: Konu hazırlığı neredeyse her derste öğrencinin gözü önünde çalışıyor (Mimari kararlar, madde 2).
- **Sonuç:**
    - Bekleme ekranında yalnızca SSE'den gelen gerçek aşamalar gösterilir.
    - Bulunan kavramlar ekrana tek tek düşer. Bu aynı zamanda pre-training ilkesini karşılar.
    - Uydurma ilerleme çubuğu kullanılmaz.
- **Güncelleme (27 Ekim, kullanıcı kararı):** Bekleme ekranında asıl amaç kullanıcıyı sıkmamak; gerçek aşamaları göstermek şart değil. Konu hazırlığında ve ilk bölüm beklenirken avatar birkaç saniyede bir hazır yazılmış bir cümle söyler (profilden kişisel cümle, sırada ne olduğu, kısa ipuçları). Konu hazırlığında isteğe bağlı bir ısınma sorusu sorulur ("{konu} deyince aklına ilk ne geliyor?"); cevap kaydedilmez. Uydurma ilerleme çubuğu ya da süre iddiası yine kullanılmaz.

### Sonuç ekranı ve geri bildirim

- Öğrenciyi görevin gerekleri ve kendi gelişimiyle değerlendirmek, başkalarıyla kıyaslamaktan daha uyumlu süreçler ve sonuçlarla ilişkili bulundu (Butler 2005).
- Kişinin kendi önceki haliyle kıyas olumlu duyguyu artırıp ustalık hedefine yönlendiriyor. Başkalarıyla kıyas olumsuz duyguyu ve performans hedeflerini artırıyor. Bu sonuçlar duygu ve hedeflerle ilgili; öğrenme kazanımına etkisinin kanıtı daha zayıf.
- Hattie ve Timperley'nin modeli üç soru soruyor: Nereye gidiyorum? Ne durumdayım? Sırada ne var?
- **Sonuçlar:**
    - Sonuç ekranında kavram bazında ön test ile son test kıyaslanır ve her kavram için "sırada ne var" önerisi gösterilir.
    - Yüzdelik dilim, sıralama, puan tablosu, seri (streak), XP ve rozet kullanılmaz.

### Açık ve koyu tema

- Piepenbrock ve arkadaşlarının çalışmalarında açık zeminde koyu yazı, görme keskinliği ve metin düzeltme görevlerinde her yaşta daha iyi sonuç verdi. Fark küçük puntoda büyüyor.
- Katılımcılar bu farkı algılamadı. Yorgunluk ölçümlerinde fark çıkmadı.
- Katarakt gibi bazı görme durumlarında koyu tema faydalı olabilir.
- **Sonuç:** Varsayılan tema açık olur. Koyu tema bir seçenek olarak sunulur.

### Yazı tipi

- **Lexend:** Kanıtı 20 ilkokul öğrencisiyle yapılmış, yazı tipinin yapımcılarıyla bağlantılı küçük bir çalışma.
- **Atkinson Hyperlegible:** Dayanağı çoğunlukla harflerin birbirinden ayırt edilmesine yönelik tasarım gerekçesi ve az gören kullanıcılardan alınan geri bildirim. Yayımlanmış bir etkinlik çalışması bulunamadı.
- **Kanıt zayıf.**
- **Sonuç:** Seçim okunaklılık ve Türkçe karakter desteği (ğ, ş, ı, İ, ç, ö, ü) üzerinden yapılır ve kısa bir okuma denemesiyle doğrulanır. Formüller KaTeX ile basılır.

## Tasarım önerisi: "Sıcak çalışma masası"

### Çerçeve (ders dışındaki ekranlar)

- **Renk:** Sıcak, kırık beyaz bir kâğıt zemini ve tek bir sıcak vurgu rengi (amber ya da kiremit tonu).
- **Form:** Yumuşak köşeler, bol boşluk, sakin ve düzenli bir yerleşim.
- **Dil:** Sohbet dilinde, rumuzla hitap eden metinler. Örnek: "Merhaba Deniz, bugün ne öğrenelim?" Metinler `i18n/` içinde durur.
- **Avatar:** Akışın rehberi; tanıma testinde, bekleme ekranında ve sonuç ekranında görünür.
- **Sınır:** Odak, doğru ve hata renkleri çerçevede bu anlamlarla kullanılmaz.

### Sahne (ders)

- **Görünüm:** Nötr bir tahta. Süs, dekor ve müzik yok.
- **Vurgular:** Odak, doğru ve hata renkleri yalnızca burada kullanılır. Her vurguda renge ek olarak bir simge ya da şekil farkı bulunur, çünkü renk tek başına yeterli değil (WCAG 1.4.1).
- **Avatar:** Küçük, sağ altta sabit; dudak senkronu, göz kırpma ve içeriğe bakış davranışları var.
- **Yazı boyutu:** 16:9 sahnede büyük punto kullanılır; küçük puntoda okunaklılık düşüyor.

### Ekran bazında ilkeler

| Ekran | İlke |
| --- | --- |
| Tanıma testi | Her ekranda tek soru, avatar soruyor, ilerleme görünür, 2–3 dk hissi |
| Konu girişi | Mod A ve Mod B net ayrılır; "sadece verilen kaynaklar" seçeneği sade bir açıklamayla sunulur |
| Konu hazırlığı | Gerçek SSE aşamaları ve tek tek düşen kavram adları; sahte ilerleme yok |
| Ön test | "Isınma" çerçevesi, geri sayım yok, "Soru 3/8" ilerlemesi, açık bir "Bilmiyorum" seçeneği (bkz. Açık sorular) |
| Ders hazırlığı | Kısa tutulur; dersin konu başlıkları gösterilir |
| Ders | Sade sahne, kavram adıyla segment başlığı ("Konu 2/5: …"), sadece durdur ve devam ettir |
| Son test | Ön testle aynı biçim |
| Sonuç | Kavram bazında ön test → son test, "sırada ne var" önerisi; kıyas ve puan tablosu yok |

### Bütün ekranlarda tutarlılık

- Kavram adları kişinin ilerleme birimidir ve her yerde aynı biçimde görünür: konu hazırlığı → segment başlığı → sonuç ekranı.
- Avatarın kişiliği ve sesi bütün akışta aynıdır.

## Açık sorular

Bu kararlar kullanıcı ve ekip tarafından verilir. Kabul edilenler [proje_a_sistem_tasarimi.md](proje_a_sistem_tasarimi.md) içine yazılır.

- **Altyazı:**
    - Mevcut oynatıcı konuşmayı tam metin altyazı olarak gösteriyor; bu redundancy ilkesiyle çelişiyor.
    - Öneri: varsayılan kapalı, erişilebilirlik için açılabilir.
    - **Uygulandı:** varsayılan kapalı; oynatıcıdaki "Altyazı" düğmesiyle açılır, seçim tarayıcıda hatırlanır.
- **Segment sonu duraklaması:**
    - Her kavramın sonunda "Devam" ile kısa bir duraklama, segmenting ilkesine uyuyor.
    - "Sadece durdurma ve devam ettirme" kararıyla çelişmiyor gibi görünüyor ama dokümana yazılmalı.
    - **Henüz karar yok;** uygulanmadı.
- **"Bilmiyorum" seçeneği:**
    - Şemada `option_index: null` zaten var ("boş bırakıldı").
    - Açık bir buton tahmin gürültüsünü ve kaygıyı azaltır, planlayıcıya daha temiz bir sinyal verir.
    - **Uygulandı:** her soruda "Bilmiyorum" var; cevap `option_index: null` olarak gider.
- **Yazı tipi:** Türkçe karakter desteği ve kısa bir okuma denemesiyle seçilecek.
    - **Uygulandı:** Atkinson Hyperlegible Next (değişken, `@fontsource-variable`, Türkçe karakterleri içerir). Okuma denemesi kullanıcı denemesinde yapılacak.
- **Vurgu rengi:** Amber mi, kiremit mi? Kontrast oranları (WCAG AA) ile birlikte denenecek.
    - **Uygulandı:** kiremit (`#b4532a`; beyaz yazıyla AA'yı geçer, amber geçmez). Koyu temada `#e3916a`.

## Kaynaklar

- Mayer'in ilkeleri: [Dartmouth özeti](https://services.dartmouth.edu/TDClient/1806/Portal/KB/PrintArticle?ID=171655) · [Mayer 2020](https://ugc.futurelearn.com/uploads/files/7d/d6/7dd6188d-c343-4311-b064-ac98d2c95abc/Multimedia_Principles._R._E._Mayer__2020.pdf)
- Pedagojik ajanlar: [Davis vd. 2021, ETHE](https://educationaltechnologyjournal.springeropen.com/articles/10.1186/s41239-021-00256-z) · [Cambridge Handbook, sosyal ipuçları](https://www.cambridge.org/core/books/abs/cambridge-handbook-of-multimedia-learning/principles-based-on-social-cues-in-multimedia-learning/093C1CDE75CF486DACD4CABC325ABE47)
- Uncanny valley ve avatar görünümü: [CARLA, Adelaide](https://digital.library.adelaide.edu.au/items/17daf5c2-968d-48a3-a7fc-2efca92f3515) · [Drexel tezi](https://researchdiscovery.drexel.edu/esploro/outputs/doctoral/Designing-for-connection-how-visual-fidelity/991022170154604721) · [Didask derlemesi](https://didask.com/en/post/agents-virtuels-pedagogiques-reellement-efficaces-pour-vos-formations)
- Ön test etkisi: [Richland, Kornell ve Kao 2009](https://learninglab.uchicago.edu/Pre-Testing_files/RichlandKornellKao.pdf)
- Labor illusion: [Buell ve Norton, HBS](https://ideas.repec.org/p/hbs/wpaper/14-034.html) · [Kellogg, operational transparency](https://www.kellogg.northwestern.edu/faculty/bray/doc/transparency/transparency.pdf)
- Duygusal tasarım: [Heidig, Müller ve Reichelt](https://nschwartz.yourweb.csuchico.edu/EMOTIONAL%20DESIGN%20IN%20MULTIMEDIA%20LEARNING%20HEIDIG%20MULLER%20REICHELT.pdf) · [Learning Scientists, renk](https://www.learningscientists.org/blog/2019/10/31-1) · [Frontiers 2024](https://www.frontiersin.org/journals/psychology/articles/10.3389/fpsyg.2024.1393113/pdf)
- Seductive details: [Wikipedia özeti](https://en.wikipedia.org/wiki/Seductive_details) · [Learning Scientists](https://www.learningscientists.org/blog/2019/6/20-1)
- Süre sayacı: [SIGCSE 2023](https://sigcse2023.sigcse.org/details/sigcse-ts-2023-papers/55/Providing-a-Choice-of-Time-Trackers-on-Online-Assessments) · [MDPI 2025](https://www.mdpi.com/2254-9625/15/12/243) · [Blackboard](https://help.blackboard.com/node/42961)
- Geri bildirim: [Butler 2005](https://www.pedocs.de/volltexte/2013/5790/pdf/UntWiss_2005_2_Butler_Zielorientiertes_Modell_Feedbackverfahren.pdf) · [Sosyal ve zamansal kıyas, Mannheim](https://madoc.bib.uni-mannheim.de/63891/) · [BERA, Hattie ve Timperley](https://www.bera.ac.uk/blog/how-to-optimise-the-use-of-hattie-and-timperleys-feedback-levels-for-student-learning)
- Açık ve koyu tema: [NN/g](https://www.nngroup.com/articles/dark-mode/)
- Ses: [ReadSpeaker (satıcı kaynağı)](https://www.readspeaker.com/blog/elearning-voice) · [Voice effect, 2022](https://www.doi.org/10.1007/s10639-022-11255-6)
- Yazı tipi: [Lexend](https://lexend.com/) · [Atkinson Hyperlegible](https://www.allaboutvision.com/conditions/blindness-low-vision/atkinson-hyperlegible-typeface)
