# Hakem Rubriği

Tarih: 2026-11-26 · Amaç: Üretilen derslerin LLM hakemi ve elle etiketleme yapan kişiler tarafından aynı ölçütlerle puanlanması · Durum: taslak, onay bekliyor

Bu rubrik [degerlendirme_plani.md](degerlendirme_plani.md)'deki D3 (pedagojik rubrik ve sadakat), D5 (kişiselleştirme eşleştirmesi) ve D10a (ton tahmini) içindir. Hakem prompt'ları bu dokümandan türetilmiştir (`backend/src/tutor_eval/prompts/tr/`); bir ölçüt değişirse önce burası, sonra prompt güncellenir. Kodla ölçülenler (süre P28, ekran yazısı uzunluğu, LaTeX P40, segment sayısı P15…) burada yoktur.

## Genel kurallar

- Hakem modeli, puanladığı çıktıyı üreten modelle aynı aileden olamaz.
- Hakemler Claude Sonnet 5.5 ve Haiku 5.5'tir (karar, 3 Aralık); Claude Code oturumunda subagent'larla çalıştırılır. Yöntem, kayıt yeri ve şema hatalarının ele alınışı: [degerlendirme_plani.md](degerlendirme_plani.md), "Hakem çalıştırma yöntemi".
- Hakem ve insan, çıktının hangi modelden geldiğini görmez.
- Her puan bir gerekçeyle verilir; gerekçe metinden kısa bir alıntıya dayanır.
- Bir ölçüt o segment için geçerli değilse (ör. yanlış cevaplanan soru yoksa R5) puan verilmez: "uygulanamaz".
- Kalibrasyon: her görev için ~50 madde iki kişi tarafından bağımsız etiketlenir; uyum Krippendorff α ile ölçülür (α ≥ 0,667 değilse o metrik hakemle raporlanmaz). Etiketleyenler hakemin puanlarını görmez.

## 1. Sadakat (segment başına)

Girdi: konu bilgisi (`konu_bilgisi.md`) ve segmentin metni (seslendirme + ekran yazıları).

Segmentteki olgusal ifadeler (tanım, kural, formül, sayı, tarih, neden-sonuç) atomik ifadelere bölünür. Hitap, geçiş cümlesi, soru ve teşvik cümleleri ifade sayılmaz. Her ifade için:

| Etiket | Anlamı |
| --- | --- |
| destekleniyor | Konu bilgisinde açıkça ya da doğrudan çıkarılabilir biçimde var |
| çelişiyor | Konu bilgisiyle çelişiyor (yanlış bilgi) |
| kaynakta yok | Konu bilgisinde yok; doğru ya da yanlış olabilir (dış bilgi, P31) |

Metrikler: desteklenen oranı; çelişen ifade sayısı (en önemlisi); kaynakta olmayan oranı. Analoji ve ilgi alanı örneklerindeki kurgusal ayrıntılar (ör. "Deniz'in maçı") ifade sayılmaz; örneğin taşıdığı kavramsal iddia sayılır.

## 2. Pedagojik rubrik (segment başına, 1–5)

Girdi: segmentin metni (sahne sahne seslendirme ve ekran yazıları), planlanan derinlik ve alt kavramlar, öğrenci profili özeti, varsa öğrencinin ön testte yanlış yaptığı sorular.

| # | Ölçüt | Kural | 1 | 3 | 5 |
| --- | --- | --- | --- | --- | --- |
| R1 | **Açıklık** | P27, P32 | Anlatım karışık; terimler açıklanmadan kullanılıyor; uzun ve iç içe cümleler | Genelde anlaşılır; bazı terimler ya da adımlar açıklanmadan geçiyor | Kısa cümleler; her yeni terim açıklanıyor; mantık adım adım izleniyor |
| R2 | **Sezgi → tanım → örnek** | P23 | Doğrudan soyut tanımla başlıyor, bağlam ya da "neden önemli" yok | Bağlam var ama yüzeysel ya da tanımdan sonra geliyor | Önce sezgi ya da gündelik bağlam, sonra tanım, sonra örnek |
| R3 | **Örneklerin niteliği** | P22, P26 | Örnek yok ya da kavramı açıklamıyor; ilgi alanı zorla bağlanmış | Örnek var ama yüzeysel; çözümlü örnek gereken yerde eksik adımlı | Örnek kavramı açıklıyor; gereken yerde adım adım çözüm; ilgi alanı yalnızca uyduğu yerde |
| R4 | **Düzeye ve derinliğe uygunluk** | P11, P19 | Öğrencinin yaşı/eğitimine ya da planlanan derinliğe uymuyor (ör. "recap" için uzun anlatım, ortaokula üniversite dili) | Kısmen uygun | Dil, ayrıntı düzeyi ve derinlik profile ve plana uygun |
| R5 | **Yanlış cevaplara dönüş** (yalnızca yanlış soru varsa) | P25 | Öğrencinin yanlış yaptığı sorular ele alınmıyor | Değiniliyor ama neden yanıldığı açıklanmıyor | Olası yanılgı açıklanıyor ve doğrusu gösteriliyor |
| R6 | **Kapsam disiplini** | P15, P20 | Planda olmayan kavramlar anlatılıyor ya da önceki segmentlerin konusu baştan anlatılıyor | Küçük taşmalar var | Yalnızca planlanan alt kavramlar; önceki segmentlere kısa göndermeler |
| R7 | **Ekran ile ses uyumu** | P21, P24 | Ekran yazısı konuşmanın aynısı ya da konuşmayla ilgisiz | Kısmen tekrar ya da kısmen kopuk | Ekranda anahtar ifade, formül ve maddeler; açıklama seslendirmede; vurgu konuşmayla eş zamanlı |

Ders düzeyinde (bütün segmentler birlikte, ayrı bir puan):

| # | Ölçüt | Kural | 1 | 3 | 5 |
| --- | --- | --- | --- | --- | --- |
| L1 | **Akış ve bağlantı** | P10, P27 | Segmentler kopuk; her segment yeniden selamlıyor ya da sıra mantıksız | Geçişler var ama zayıf | Segmentler birbirine bağlanıyor; selamlama yalnızca başta; sıra mantıklı |
| L2 | **Ton tutarlılığı** | P27 | Ton segmentten segmente değişiyor ya da seçilen tona uymuyor | Çoğunlukla uyuyor | Baştan sona seçilen tonda |

## 3. Ton tahmini (segment başına)

Girdi: yalnızca segmentin seslendirme metni; ton söylenmez. Hakem üç tondan birini seçer: samimi ve esprili, samimi ama ciddi, resmi. Ayrıca kararından ne kadar emin olduğunu (düşük / orta / yüksek) ve gerekçesini yazar.

Metrik: doğru tahmin oranı (şans %33) ve karışıklık matrisi (ör. "samimi ama ciddi" ile "resmi" karışıyor mu).

## 4. Kişiselleştirme eşleştirmesi (ders çifti başına)

Girdi: aynı konudan iki ders (A, B; sıraları rastgele) ve iki öğrenci profili (1, 2). Hakem hangi dersin hangi öğrenci için hazırlandığını seçer ve gerekçesini yazar. Profillerde ad ve rumuz gizlenir (seslendirmedeki hitaptan eşleştirme yapılmasın).

Metrik: doğru eşleştirme oranı (şans %50).

## 5. Çözücü (cevaplanabilirlik, D2)

Hakem değil, çözücüdür; puanlamaz. Çözücü Claude Haiku 5.5'tir (karar, 3 Aralık), hakemle aynı yöntemle çalıştırılır. Girdi: soru ve şıklar; "kaynaklı" koşulda ayrıca konu bilgisi. Çözücü bir şık seçer. Metrik: kaynaklı ve kaynaksız doğru oranı; kaynaksız oranın şans düzeyinden farkı.

## Açık noktalar

- R4 için "öğrencinin düzeyi" profildeki yaş aralığı ve eğitimden okunur; ön test sonucu planlanan derinliğe zaten yansımıştır.
- Rubrik puanlarının ders başına nasıl birleştirileceği (ortalama mı, en düşük mü) kalibrasyondan sonra kararlaştırılır.
