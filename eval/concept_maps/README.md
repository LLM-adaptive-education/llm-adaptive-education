# Kavram haritası değerlendirmesi

Agent 1'in ürettiği kavram haritasını, elle hazırlanmış referans haritayla karşılaştırır.

## Klasör yapısı

```
eval/concept_maps/topics/<konu>/
├── source.txt          # konunun kaynak metni (bütün modellere aynı kaynak verilir)
├── topic.txt           # konu adı, tek satır (ör. "Newton'ın hareket yasaları")
└── reference.json      # referans harita (karşılaştırmada kullanılan)
```

Referans haritaların nasıl hazırlandığı ve sınırları: [reference_notes.md](reference_notes.md).

- `<konu>` klasör adı küçük harf ve Türkçe karakter içermez (ör. `newton`, `hucre_bolunmesi`).
- Kaynak düz metindir (`.txt`, UTF-8). PDF kullanılmaz.
- Model çıktıları git'e girmez: `runs/eval/<konu>/<model>/<tekrar>/`.
