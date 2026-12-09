# Hakem Rubriği

Tarih: 2026-11-26 · Amaç: Üretilen derslerin LLM hakemi ve elle etiketleme yapan kişiler tarafından aynı ölçütlerle puanlanması · Durum: taslak, onay bekliyor

Bu rubrik [degerlendirme_plani.md](degerlendirme_plani.md)'deki D3 (sadakat, kontrol listeleri, ikili karşılaştırma) ve D10a (ton tahmini) içindir. Hakem prompt'ları bu dokümandan türetilmiştir (`backend/src/tutor_eval/prompts/tr/`); bir ölçüt değişirse önce burası, sonra prompt güncellenir. Kodla ölçülenler (süre P28, ekran yazısı uzunluğu, LaTeX P40, segment sayısı P15…) burada yoktur.

## Genel kurallar

- Hakem modeli, puanladığı çıktıyı üreten modelle aynı aileden olamaz.
- Hakemler Claude Sonnet 5.5 ve Haiku 5.5'tir (karar, 3 Aralık); Claude Code oturumunda subagent'larla çalıştırılır. Yöntem, kayıt yeri ve şema hatalarının ele alınışı: [degerlendirme_plani.md](degerlendirme_plani.md), "Hakem çalıştırma yöntemi".
- Hakem ve insan, çıktının hangi modelden geldiğini görmez.
- Her puan bir gerekçeyle verilir; gerekçe metinden kısa bir alıntıya dayanır.
- Bir soru o çıktı için geçerli değilse (ör. yanlış cevaplanan soru yoksa K9) cevap "uygulanamaz"dır.
- Hakem seçimi (kalibrasyon sonucu, 4 Aralık): sadakat aşama 1, ders ve senaryo kontrol listeleri, ton: Haiku; segment kontrol listesi, segment karşılaştırması, sadakat aşama 2: Sonnet. Senaryo karşılaştırması 6 Aralık'ta kota nedeniyle Haiku'ya geçti (Haiku–Sonnet α 0,69). Hakemle raporlanmayan segment maddeleri: K1, K3, K13 (insanla α < 0,667) ve K12 (hata yakalama %60). İkili karşılaştırma eşiğin hemen altında (α 0,65) olduğu hâlde raporlanır; gerekçe ve rakamlar: [degerlendirme_plani.md](degerlendirme_plani.md), "Kalibrasyon sonucu".
- Kalibrasyon (karar, 4 Aralık): bilinen hata ekleme (doğru cevabı bilinen bozuk segmentler; yakalama ≥ %80, yanlış alarm ≤ %10) ve tek kişinin ~30 ikili karşılaştırma ile ~30 segment kontrol listesini etiketlemesi (insan–hakem uyumu Krippendorff α ≥ 0,667). Eşiği geçmeyen metrik ya da madde hakemle raporlanmaz. Etiketleyen hakemin puanlarını görmez. Ayrıntı: [degerlendirme_plani.md](degerlendirme_plani.md), "Hakem kalibrasyonu".

## 1. Sadakat (segment başına, iki aşama)

Girdi: konu bilgisi (`konu_bilgisi.md`) ve segmentin metni (seslendirme + ekran yazıları).

**Aşama 1 (Haiku):** Segmentteki olgusal ifadeler (tanım, kural, formül, sayı, tarih, neden-sonuç) atomik ifadelere bölünür. Hitap, geçiş cümlesi, soru ve teşvik cümleleri ifade sayılmaz. Her ifade için:

| Etiket | Anlamı |
| --- | --- |
| destekleniyor | Konu bilgisinde açıkça ya da doğrudan çıkarılabilir biçimde var |
| çelişiyor | Konu bilgisiyle çelişiyor (yanlış bilgi) |
| kaynakta yok | Konu bilgisinde yok; doğru ya da yanlış olabilir (dış bilgi, P31) |

**Aşama 2 (Sonnet):** Aşama 1'de "çelişiyor" denen her ifade, konu bilgisi ve segmentle birlikte yeniden kontrol edilir; son etiket Sonnet'inkidir. Aşama 1'in yanlış alarm oranı (Sonnet'in "çelişmiyor" dediği oran) ayrıca raporlanır.

Metrikler: çelişen ifade sayısı (en önemlisi); desteklenen oranı; kaynakta olmayan oranı. Analoji ve ilgi alanı örneklerindeki kurgusal ayrıntılar (ör. "Deniz'in maçı") ifade sayılmaz; örneğin taşıdığı kavramsal iddia sayılır.

## 2. Kontrol listeleri (evet / hayır / uygulanamaz)

1–5 puanlı rubrik (R1–R7, L1–L2) 3 Aralık'ta evet/hayır sorularına çevrildi: mutlak puanlar hakemde kararsızdır ve insanlar arası uyumu düşüktür; evet/hayır soruları hem hakem hem insan için daha tutarlıdır. Her soru eski rubrik ölçütüne ve bir P kuralına bağlıdır. "Uygulanamaz" yalnızca soruda yazılı durumda verilir. Hakem her "hayır" için metinden kısa bir alıntıyla gerekçe yazar.

Metrik: model başına her maddenin "evet" oranı (uygulanamazlar hariç) ve bütün maddelerin ortalaması.

### 2a. Segment (Agent 3, segment başına)

Girdi: segmentin metni (sahne sahne seslendirme ve ekran yazıları), segmentin planı (ana kavram, alt kavramlar ve derinlikleri), önceki segmentlerin kavramları, öğrenci profili özeti (ad ve rumuz gizli), varsa öğrencinin ön testte yanlış yaptığı sorular.

| # | Soru | Eski | Kural |
| --- | --- | --- | --- |
| K1 | Her yeni terim ilk geçtiği yerde açıklanıyor mu? | R1 | P32 |
| K2 | Anlamayı zorlaştıran uzun ya da iç içe cümlelerden kaçınılmış mı? | R1 | P27 |
| K3 | Tanım verilmeden önce sezgi ya da gündelik bir bağlam veriliyor mu? | R2 | P23 |
| K4 | Kavramı gerçekten açıklayan en az bir somut örnek var mı? | R3 | P22 |
| K5 | Adım adım çözümlü örnek var mı? (yalnızca `detailed` derinlikte; değilse uygulanamaz) | R3 | P26 |
| K6 | İlgi alanı kavrama doğal biçimde bağlanmış mı? (ilgi alanı kullanılmadıysa uygulanamaz) | R3 | P12 |
| K7 | Dil öğrencinin yaşına ve eğitim düzeyine uygun mu? | R4 | P11 |
| K8 | Uzunluk ve ayrıntı planlanan derinliğe uygun mu (`recap` kısa hatırlatma, `standard` normal, `detailed` ayrıntılı)? | R4 | P11, P19 |
| K9 | Öğrencinin yanlış yaptığı sorulardaki konu ele alınıyor mu? (yanlış soru yoksa uygulanamaz) | R5 | P25 |
| K10 | Yanlış cevabın neden yanlış olduğu açıklanıyor mu? (yanlış soru yoksa uygulanamaz) | R5 | P25 |
| K11 | Yalnızca planlanan alt kavramlar mı anlatılıyor (planda olmayan kavram anlatılmıyor)? | R6 | P15 |
| K12 | Önceki segmentlerin konusu baştan anlatılmaktan kaçınılmış mı (kısa gönderme serbest)? | R6 | P20 |
| K13 | Ekran yazıları seslendirmenin kelimesi kelimesine tekrarı olmaktan kaçınıyor mu? | R7 | P21 |
| K14 | Ekran yazıları o anki konuşmayla ilgili mi? | R7 | P24 |

Bütün sorular "evet" iyi olacak biçimde yazılmıştır. Bilgi doğruluğu burada sorulmaz; sadakatte ölçülür.

### 2b. Ders (Agent 3, ders başına)

Girdi: dersin bütün segmentleri sırayla ve öğrencinin seçtiği ton.

| # | Soru | Eski | Kural |
| --- | --- | --- | --- |
| D1 | Segmentler arasında geçiş var mı (bir sonraki segment öncekine bağlanıyor)? | L1 | P10, P27 |
| D2 | Selamlama yalnızca ilk segmentte mi? | L1 | P27 |
| D3 | Ton baştan sona aynı mı? | L2 | P27 |
| D4 | Ton öğrencinin seçtiği tona uyuyor mu? | L2 | P27 |

### 2c. Senaryo (Agent 2, ders başına; yalnızca r1 tekrarları)

Girdi: senaryo (segmentler, slaytlar: tür, amaç, ana noktalar, örnek, görsel fikri), ders planı, öğrenci profili özeti, öğrencinin yanlış yaptığı sorular.

| # | Soru | Kural |
| --- | --- | --- |
| S1 | Her segmentte slayt sırası sezgi/bağlam → tanım → örnek düzenine uyuyor mu? | P23 |
| S2 | Öğrencinin yanlış yaptığı her soru en az bir slaytta hedefleniyor mu? (yanlış soru yoksa uygulanamaz) | P25 |
| S3 | Slaytlar yalnızca planın o segment için verdiği alt kavramları mı kapsıyor? | P15 |
| S4 | Slayt sayısı ve ayrıntı segmentin derinliğine uygun mu? | P11 |
| S5 | Öğrenme tercihi slayt türlerine yansıyor mu? | P19 |
| S6 | İlgi alanı temaları yalnızca kavrama uyduğu yerde mi kullanılmış? | P12 |
| S7 | Senaryo içerik yazmaktan kaçınıyor mu (slaytlar kısa tarif, hazır seslendirme metni değil)? | P18 |

## 3. İkili karşılaştırma (Agent 2 ve Agent 3)

Girdi: aynı yuvadan iki çıktı (A ve B; sıraları rastgele), öğrenci profili özeti (ad ve rumuz gizli), plan ve öğrencinin yanlış yaptığı sorular. Agent 3'te yuva = konu × profil × segment (çıktı segment metni); Agent 2'de yuva = konu × profil (çıktı senaryonun tamamı).

Soru: "Hangisi bu öğrenciye konuyu daha iyi öğretir?" Cevap: `A`, `B` ya da `tie` (berabere; yalnızca gerçekten fark yoksa), emin olma düzeyi ve en fazla dört cümlelik gerekçe. Hakem gerekçesinde kararı en çok belirleyen yönü (açıklık, örnekler, düzeye uygunluk, yanlış cevaplara dönüş, kapsam, ekran–ses uyumu) belirtir. Bilgi doğruluğu da hesaba katılır ama sadakat ayrıca ölçülür.

- Uzunluk kayırması: hakeme "daha uzun olan daha iyi demek değildir; planlanan derinliğe ve süreye uygunluk önemlidir" denir; kazananın uzunluk farkıyla ilişkisi raporlanır.
- Sıra etkisi: çiftlerin ~%20'si ters sırayla yeniden sorulur; iki cevap tutarsızsa ikisi de berabere sayılır.
- Analiz: Bradley–Terry (beraberlik yarım galibiyet), bootstrap güven aralığı; konu türü ve profil kırılımı.

## 4. Ton tahmini (segment başına, örneklem)

Girdi: yalnızca segmentin seslendirme metni; ton söylenmez. Hakem (Haiku) üç tondan birini seçer: samimi ve esprili, samimi ama ciddi, resmi. Ayrıca kararından ne kadar emin olduğunu (düşük / orta / yüksek) ve gerekçesini yazar. Örneklem: her model × ton için 6 segment.

Metrik: doğru tahmin oranı (şans %33) ve karışıklık matrisi (ör. "samimi ama ciddi" ile "resmi" karışıyor mu). Doğru cevap bilindiği için insan etiketi gerekmez.

Kişiselleştirme eşleştirmesi (iki ders, iki profil) 3 Aralık'ta çıkarıldı: profiller çok farklı olduğu için her model tavana yakın çıkar (bkz. degerlendirme_plani.md, D5).

## 5. Çözücü (cevaplanabilirlik, D2)

Hakem değil, çözücüdür; puanlamaz. Çözücü Claude Haiku 5.5'tir (karar, 3 Aralık), hakemle aynı yöntemle çalıştırılır. Girdi: soru ve şıklar; "kaynaklı" koşulda ayrıca konu bilgisi. Çözücü bir şık seçer. Metrik: kaynaklı ve kaynaksız doğru oranı; kaynaksız oranın şans düzeyinden farkı.

## Açık noktalar

- K7 için "öğrencinin düzeyi" profildeki yaş aralığı ve eğitimden okunur; ön test sonucu planlanan derinliğe zaten yansımıştır.
- Kontrol listesi maddelerinden kalibrasyonda eşiği (hata yakalama ya da insanla α) geçemeyenler raporlanmaz; kalan maddelerin ortalaması model başına tek sayı olarak verilir. Segmentte (4 Aralık) bunlar K1, K3, K12, K13; K2, K7, K14'te neredeyse bütün cevaplar "evet" olduğundan α anlamsız, uyum yüzdesi verilir.
- Prompt'lar (`tutor_eval/prompts/tr/judge_*.md`) ve şemalar (`tutor_eval/judge/models.py`) 3 Aralık kararına göre yeniden yazıldı; şemanın anlatamadığı kurallar (hangi maddede "uygulanamaz" verilebilir, kanıt zorunluluğu) `tutor_eval/judge/checks.py`'de. Eski `judge_rubric` ve `judge_profile_match` kaldırıldı.
