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

Bütün dokümanların listesi ve yazım kuralları: [docs/README.md](docs/README.md).

- [Sistem tasarımı ve 1. dönem planı](docs/sistem_tasarimi.md): kararlar, mimari, roadmap (tek doğruluk kaynağı)
- [Pedagoji kuralları](docs/pedagoji_kurallari.md): üretilen derslerin uyduğu kurallar (P1–P44)
- [Deneme bulguları](docs/deneme_bulgulari.md): gerçek LLM denemelerinde görülen sorunlar
- [Değerlendirme metrikleri](docs/degerlendirme_metrikleri.md): literatür ve öncelik sırası

## Ekip

Berat, Yunus
