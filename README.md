# LLM Adaptive Education — Proje A: Kişiselleştirilmiş Video Eğitmen

Bir konu veya kaynaktan öğrenciye özel ders üreten sistem. Öğrenci önce kısa bir ön test çözer. Sistem bu testin sonucuna, öğrencinin ilgi alanlarına ve konunun kavram haritasına göre bir ders hazırlar. Ders JSON olarak üretilir ve tarayıcıda avatarlı, sesli olarak oynatılır. Ders bitince kısa bir son test yapılır.

## Akış

kaynak / konu → kavram haritası → ön test ve son test → kişiye özel ders planı → ders JSON'u → tarayıcıda ders → son test

## Repo yapısı

- `backend/` — Python üretim hattı ve API (FastAPI)
- `frontend/` — tarayıcıdaki ders motoru, test ekranları ve avatar (TypeScript)
- `shared/` — JSON Schema dosyaları ve örnek ders JSON'ları
- `docs/` — tasarım dokümanları

## Kurulum

```bash
cp .env.example .env      # anahtarlar boşsa sağlayıcılar mock modunda çalışır
make install
make test && make lint
make dev-backend          # http://localhost:8000/health
make dev-frontend         # http://localhost:5173
```

## Üretim / pilot kurulumu

```bash
cp .env.example .env      # anahtarları ve SITE_ADDRESS'i (alan adı) doldurun
docker compose -f docker-compose.prod.yml up -d --build
```

Caddy frontend'i sunar, `/api` isteklerini backend'e yönlendirir; alan adı verilirse otomatik HTTPS alır. Backend tek süreç çalışır (iş kuyruğu bellekte). Dersler `runs` volume'unda kalıcıdır.

Agent'larla çalışırken önce [CLAUDE.md](CLAUDE.md) okunur.

## Dokümanlar

- [Sistem tasarımı ve 1. dönem planı](docs/proje_a_sistem_tasarimi.md)
- [Demo incelemesi — önceki demodan aktarılabilecekler](docs/demo_incelemesi.md)
- [TTS araştırması — Türkçe ve avatar senkronu](docs/tts_arastirmasi.md)

## Ekip

Berat, Yunus
