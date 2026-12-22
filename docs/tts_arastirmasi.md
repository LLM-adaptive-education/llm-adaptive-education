# TTS Araştırması — Türkçe ve Avatar Senkronu

Tarih: 2026-10-14 · Amaç: Faz 0'da denenecek TTS sağlayıcılarını belirlemek ve sağlayıcıdan bağımsız bir TTS katmanı tasarlamak

## Özet

- **Sağlayıcılar zamanlama verisi konusunda ikiye ayrılıyor.**
    - Bir grup kelime, karakter ya da viseme zamanlaması veriyor: Azure, ElevenLabs, Amazon Polly, Cartesia.
    - Diğerleri sadece ses dosyası döndürüyor: OpenAI ve Gemini TTS. Demoda kullandığımız Gemini ve Grok bu gruptaydı.
- **Sağlayıcıdan bağımsızlığı sağlayan fikir:** Zamanlamayı sağlayıcıya bağlı bir özellik olarak görmemek. Zamanlama vermeyen sağlayıcılar için ses dosyası üzerinde kendimiz **forced alignment** yapabiliriz. Böylece avatar her sağlayıcıda aynı veriyle çalışır.
- **Türkçenin avantajı:** Türkçe yazım büyük ölçüde sesletime denk geliyor. Kelime ya da karakter zamanlaması elimizdeyse, viseme'leri harflerden kural tabanlı olarak kendimiz türetebiliriz. Sağlayıcının viseme vermesi şart değil.
- **Doğrulanması gerekenler:** Aşağıdaki bilgilerin önemli bir kısmı genel dokümantasyondan geliyor. "Türkçede de çalışıyor mu" sorusu çoğu sağlayıcı için resmi olarak doğrulanamadı. Faz 0'daki kısa deneme bu yüzden şart.

## Sağlayıcı karşılaştırması

| Sağlayıcı | Türkçe | Zamanlama verisi | Notlar |
| --- | --- | --- | --- |
| **Azure Speech** | Var (ör. `tr-TR-EmelNeural`, `tr-TR-AhmetNeural`; ikincil kaynaklardan) | `WordBoundary` (kelime başlangıcı ve süresi) ve `VisemeReceived` (viseme ID) olayları | Avatar için en uygun aday görünüyor. Viseme ID ve blend shape'lerin desteklendiği diller ayrı bir listede; tr-TR'nin orada olduğu doğrulanmalı. SVG viseme çıktısı yalnızca en-US'de var. Container kurulumunda `WordBoundary` olayının gelmediği ve offset'in 0 döndüğü raporlar var, test edilmeli. |
| **ElevenLabs** | Var (Multilingual v2, v3) | `/with-timestamps` uç noktası karakter bazında başlangıç ve bitiş zamanı veriyor; akış (streaming) sürümü de var | Ses kalitesi yüksek. Timestamp uç noktasının Türkçe ve v3 ile çalıştığı resmi olarak doğrulanamadı. Karakter zamanlaması, Türkçe harf → viseme eşlemesi için ideal. |
| **Amazon Polly** | Var: Burcu (neural, 2024), Filiz (standart) | Speech marks: `word`, `viseme`, `sentence`, `ssml`. Türkçe için resmi fonem → viseme tablosu var | Burcu'nun viseme speech mark'larını desteklediği doğrulanmalı. Speech mark'lar ayrı bir istekle alınıyor (sesle aynı yanıtta değil). |
| **Cartesia (Sonic 3)** | Var (Sonic 3 ailesi, 42 dil) | `add_timestamps` ile kelime zamanlaması | Düşük gecikme odaklı. Kelime zamanlaması WebSocket/SSE akışında geliyor. Türkçede zamanlamanın çalıştığı doğrulanmalı. |
| **Google Cloud TTS (Chirp 3 HD)** | Doğrulanmalı | Sadece SSML `<mark>` etiketleri için zaman noktası (`enableTimePointing: SSML_MARK`) | Kelime zamanlaması için her kelimeye `<mark>` koymak gerekir. Chirp 3 HD'nin SSML ve mark desteği belirsiz. Avatar için zayıf aday. |
| **Gemini TTS** | Var | Yok | Doğal ses ve stil kontrolü (prompt ile ton). Demoda kullanıldı. Zamanlama için forced alignment gerekir. |
| **OpenAI (`gpt-4o-mini-tts`)** | Var | Yok | Prompt ile ton kontrolü. Zamanlama için forced alignment gerekir. |

### Açık kaynak seçenekler (değerlendirilecek)

| Model | Türkçe | Notlar |
| --- | --- | --- |
| **Piper** | Var (hazır Türkçe sesler) | Çok hafif, CPU'da çalışır, ses klonlama yok. Hızlı ve ucuz bir fallback olarak uygun. |
| **XTTS-v2** | Var (model kartından doğrulanmalı) | Ses klonlama destekli. Lisansı kontrol edilmeli. |
| **F5-TTS (Türkçe fine-tune)** | Topluluk modeli | Ses klonlama güçlü; ağırlıklar CC-BY-NC-4.0 (ticari olmayan). Akademik proje için sorun değil ama not edilmeli. |
| **FreyaTTS** | Sadece Türkçe | 2026 tarihli bir arXiv raporu, XTTS-v2 ve F5-TTS'ten daha düşük hata oranı iddia ediyor. Tek ses, klonlama yok. İddialar bağımsız olarak doğrulanmamış. |

Açık kaynak modellerin hiçbiri zamanlama vermiyor. Hepsinde forced alignment gerekir.

## Zamanlama vermeyen sağlayıcılar için: forced alignment

Elimizde hem metin (seslendirdiğimiz metin) hem ses olduğu için, kelimelerin seste nerede geçtiğini sonradan hesaplayabiliriz:

- **MMS forced aligner** (Meta, torchaudio'da `MMS_FA`): 1000'den fazla dil. Türkçe Latin alfabesi kullandığı için uygun. Lisansı (CC-BY-NC-4.0) kontrol edilmeli.
- **WhisperX:** Whisper + wav2vec2 tabanlı hizalama. Türkçe için Türkçe bir wav2vec2 modeli seçmek gerekir.
- **Montreal Forced Aligner:** Klasik yöntem. 2024 tarihli bir karşılaştırmada (İngilizce veriyle) WhisperX ve MMS'ten daha iyi sonuç vermiş.
- **Basit yedek:** OpenAI forumunda önerildiği gibi, üretilen sesi kelime zamanlamalı bir STT modelinden (örneğin Whisper) geçirmek.

Bu adım `media` aşamasında, TTS'ten hemen sonra çalışır ve sonuç cache'lenir.

## Önerilen TTS katmanı tasarımı

Demodaki `TTS_PROVIDER` yaklaşımının genişletilmiş hali:

```
TTSClient (ortak arayüz)
  synthesize(text, voice, language, style?) → TTSResult

TTSResult
  audio: bytes + format (sample rate, codec)
  word_timings: [{word, start_ms, end_ms}] | None    ← sağlayıcı veriyorsa
  char_timings: [{char, start_ms, end_ms}] | None    ← ör. ElevenLabs
  visemes:      [{viseme_id, start_ms}]    | None    ← ör. Azure, Polly

media aşaması
  1. TTSClient.synthesize(...)                          (seçili sağlayıcı)
  2. word_timings yoksa → forced alignment ile hesapla   (sağlayıcıdan bağımsız)
  3. visemes yoksa → Türkçe harf → viseme kuralıyla türet
  4. normalize et → BuiltLesson'daki ortak format
  5. cache'e yaz: anahtar = sha1(sağlayıcı | model | ses | stil | metin)
```

Bu tasarımın kuralları:

- **Seçim yapılandırmayla:** Sağlayıcı yapılandırmadan seçilir (`TTS_PROVIDER=azure|elevenlabs|polly|cartesia|gemini|openai|piper`). Dil ve avatara göre ses eşlemesi ayrı bir yapılandırma dosyasındadır.
- **Motor sağlayıcıyı bilmez:** Avatar ve player sadece normalize edilmiş `word_timings` ve `visemes` alanlarını okur. Sağlayıcı değişince frontend'de hiçbir şey değişmez.
- **Stil talimatı sağlayıcıya göre:** Gemini ve OpenAI gibi prompt ile ton alanlar talimatı alır. Düz okuyucu sağlayıcılara talimat eklenmez, yoksa talimatı da seslendirirler (demoda Grok'ta yaşanan sorun).
- **Mock ve fallback:** Anahtar yoksa sahte bir sağlayıcı (sabit süreli sessizlik + tahmini zamanlama) kullanılır. Çalışma anında bir sağlayıcı hata verirse yapılandırmadaki sıradaki sağlayıcıya geçilir.

## Faz 0 deneme planı

1. **Kısa liste:** Azure, ElevenLabs, Amazon Polly, Cartesia (zamanlama verenler) + Gemini veya OpenAI (zamanlama vermeyen, alignment testi için) + Piper (açık kaynak fallback).
2. **Deneme seti:** 10 Türkçe cümle. İçinde sayılar, terimler, özel isimler ve uzun bileşik kelimeler olsun (örn. "Fotosentezde klorofil, ışık enerjisini kimyasal enerjiye dönüştürür.").
3. **Her sağlayıcı için ölçülecekler:**
    - Doğallık: ikimiz 1–5 arası puan veririz.
    - Telaffuz hataları.
    - Zamanlama verisinin gelip gelmediği ve doğruluğu (birkaç cümlede elle kontrol).
    - Gecikme: ilk ses baytına kadar geçen süre.
    - Birim fiyat: sağlayıcının güncel fiyat sayfasından.
4. **Alignment testi:** Zamanlama vermeyen bir sağlayıcının sesi üzerinde MMS veya WhisperX ile kelime zamanlaması çıkarılır. Sonuç, zamanlama veren bir sağlayıcının verisiyle karşılaştırılır.
5. **Karar:** Varsayılan sağlayıcı, bir yedek sağlayıcı ve alignment yöntemi seçilir.

## Karar: EVREN `voxcpm2` (26 Ekim)

EVREN (SSYZ) kendi API'sinde bir TTS modeli sunuyor: `voxcpm2`, OpenAI uyumlu `/v1/audio/speech` uç noktası. EVREN anahtarımız olduğu için ilk denemeyi onunla yaptık ve varsayılan TTS sağlayıcısı olarak seçtik (LLM için Gemini kullanılıyor).

- **Ses kalitesi:** Dinleyerek değerlendirdik, Türkçe doğal ve anlaşılır.
- **Telaffuz:** Üretilen ses EVREN'in `qwen3-asr-1.7b` modeliyle geri yazıya çevrildi; metin harfi harfine aynı çıktı ("ö", "ü", "ş", "ı" dahil).
- **Gecikme:** 7–17 kelimelik cümlelerde istek 0,6–2,2 sn sürdü.
- **Konuşma hızı:** Örnek dersteki seslendirme cümleleriyle ölçüldü. Ortalama 2,1 kelime/sn (cümleye göre 1,75–2,5). `words_per_second` buna göre 2,1 yapıldı. 27 Ekim'de KT2 derslerinin gerçek sesiyle (EVREN `voxcpm2`, 2020 kelime, 905 sn) yeniden ölçüldü: 2,23 kelime/sn; değer 2,2 yapıldı.
- **Biçim:** WAV (48 kHz, mono) ve MP3 destekleniyor. Şimdilik WAV kullanılıyor; süre dosyadan okunuyor. 10 dakikalık bir ders yaklaşık 55 MB tutar; pilot öncesinde MP3'e geçilmeli.
- **Zamanlama verisi:** Yok. ASR modeli de kelime zamanlaması vermiyor (`verbose_json` desteklenmiyor). Forced alignment eklenene kadar kelime zamanlamaları ses süresinden, kelime uzunluklarıyla orantılı tahmin ediliyor.
- **Ses sabit değil (27 Ekim):** API yalnızca `voice="default"` kabul ediyor ve referans ses (ses klonlama) parametresi yok; denenen `prompt_wav`/`prompt_text`, `ref_audio`, `reference_audio`, `speaker_wav` sessizce yok sayıldı. Model konuşmacıyı metne göre seçtiği için her adım farklı bir sesle okunabiliyor (KT2 dersinde 53 parçada ses perdesi 99–286 Hz: erkek ve kadın sesi karışık). EVREN tarafında sabitleme yolu olmadığı doğrulandı. Şimdilik bu haliyle devam ediliyor; sabit ses sunan bir API'ye sonra geçilecek.
- **Ücretsizlik:** Model bilgisinde `free_until: 2026-11-01` yazıyor.
- **Açık kalanlar:** Sabit sesli sağlayıcıya geçiş, kota ve yedek sağlayıcı.

## Ek sağlayıcı: OpenAI (18 Aralık)

`TTS_PROVIDER=openai` ile seçilebilir (`providers/tts/openai_tts.py`); varsayılan EVREN olarak kaldı.

- **Model:** `OPENAI_TTS_MODEL` (varsayılan `gpt-4o-mini-tts`). İsteğe bağlı ton talimatı `OPENAI_TTS_INSTRUCTIONS`; boşsa gönderilmez (talimat almayan `tts-1` gibi modeller için boş bırakılmalı).
- **Biçim:** Ses ham PCM olarak istenir (24 kHz, 16 bit, mono) ve WAV'a kodda sarılır; süre bayt sayısından kesin hesaplanır.
- **Ses sabit:** Aynı `voice` her adımda aynı sesle okur. Avatara göre ses `providers/tts/voices.json` dosyasındadır (kadın `marin`, erkek `cedar`); `TTS_VOICE` verilirse bütün avatarlar o sesle konuşur.
- **Henüz ölçülmedi:** Türkçe telaffuz, konuşma hızı (`words_per_second` EVREN'e göre 2,2) ve gecikme. Gerçek API ile denenmedi.

## Kaynaklar

- [Azure — Get facial position with viseme](https://docs.azure.cn/en-us/ai-services/speech-service/how-to-speech-synthesis-viseme)
- [Azure Q&A — WordBoundary event not called with Neural TTS container](https://learn.microsoft.com/en-us/answers/questions/1613851/wordboundary-event-not-called-when-using-neural-te)
- [Azure Q&A — WordBoundary offset always zero](https://learn.microsoft.com/en-sg/answers/questions/1651510/azure-text-to-speech-wordboundary-event-always-ret)
- [Azure tr-TR Emel voice (ikincil kaynak)](https://json2video.com/ai-voices/azure/voices/tr-tr-emelneural)
- [ElevenLabs — Streaming with timestamps](https://elevenlabs.io/docs/api-reference/streaming-with-timestamps)
- [ElevenLabs — Turkish](https://elevenlabs.io/languages/turkish)
- [ElevenLabs Turkish TTS (Segmind, ikincil kaynak)](https://www.segmind.com/pixelflows/elevenlabs-turkish-tts-api)
- [Amazon Polly — Speech mark types](https://docs.aws.amazon.com/polly/latest/dg/using-speechmarks.html)
- [Amazon Polly — Turkish (tr-TR) phoneme/viseme table](https://docs.aws.amazon.com/en_en/polly/latest/dg/ph-table-turkish.html)
- [Amazon Polly — Neural Turkish voice Burcu](https://aws.amazon.com/about-aws/whats-new/2024/02/amazon-polly-neural-turkish-voice-burcu)
- [Cartesia — TTS SSE API](https://docs.cartesia.ai/2026-03-01/api-reference/tts/sse.md)
- [Cartesia — Models](https://docs.cartesia.ai/build-with-sonic/models)
- [LiveKit — Cartesia TTS](https://docs.livekit.io/agents/models/tts/cartesia/)
- [Google Cloud TTS — text.synthesize (v1beta1, timepoints)](https://docs.cloud.google.com/text-to-speech/docs/reference/rest/v1beta1/text/synthesize)
- [Google Cloud TTS — Chirp 3: HD voices](https://docs.cloud.google.com/text-to-speech/docs/chirp3-hd)
- [Google forum — Chirp3 HD markup limitations](https://discuss.google.dev/t/chirp3-hd-voices-dont-support-markup-field-in-long-audio-synthesis/185977)
- [Google Cloud — Gemini-TTS](https://docs.cloud.google.com/text-to-speech/docs/gemini-tts)
- [OpenAI — gpt-4o-mini-tts](https://developers.openai.com/api/docs/models/gpt-4o-mini-tts)
- [OpenAI forum — TTS timestamps](https://community.openai.com/t/openai-tts-transcription-time-stamps/1257285)
- [Piper Turkish voices (tts.ai)](https://tts.ai/voices/piper/?lang=tr)
- [F5-TTS Turkish (Hugging Face)](https://huggingface.co/marduk-ra/F5-TTS-Turkish)
- [FreyaTTS (arXiv)](https://arxiv.org/pdf/2607.09530)
- [MMS-FA multilingual forced aligner](https://huggingface.co/chordai/mms-fa-aligner-coreml)
- [Comparison of modern ASR methods for forced alignment (arXiv 2406.19363)](https://arxiv.org/pdf/2406.19363)
- [WhisperX word-level timestamps tutorial](https://gotranscript.com/public/master-word-level-timestamping-with-whisperx-a-comprehensive-tutorial)
