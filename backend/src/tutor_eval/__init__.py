"""Değerlendirme paketi (docs/degerlendirme_plani.md).

`tutor`'un aşamalarını ve sağlayıcılarını kütüphane olarak kullanır; `tutor` bu paketi içe
aktarmaz. Ölçülen kod, uygulamanın kullandığı kodun kendisidir.

- `generate`: üretim. Bütün modellerle çıktı üretir, `runs/eval/` altına yazar.
- (sonra) değerlendirme: `runs/eval/`'i okuyup puanlar; üretimden bağımsız çalışır.
"""
