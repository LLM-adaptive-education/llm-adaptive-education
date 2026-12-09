"""Avatarın katmanlarını üretir: görsel üreticiyle (ör. Nano Banana) hazırlanmış, aynı karakterin
hizalı resimlerinden ana resmi ve ağız/göz yamalarını çıkarır.

Girdi klasöründe şu adlar beklenir (hepsi aynı boyutta, şeffaf arka planlı, hizalı):
    base.png (ağız kapalı, gözler açık) · mouth_mbp · mouth_small · mouth_a · mouth_e · mouth_o ·
    mouth_u · eyes_half · eyes_closed

Çıktı (frontend/src/components/Avatar/assets/<karakter>/): `base.webp` ve her ağız/göz hali
için `<ad>.webp`. Yamalar ana resimle aynı boyuttadır; yalnızca yumuşak kenarlı bir elipsin içi
görünür, dışı şeffaftır. Böylece tarayıcıda üst üste konup birinin görünürlüğü açılarak
ağız ya da göz değiştirilir.

Kullanım (backend/ klasöründen):
    uv run python scripts/build_avatar_sprites.py <karakter> <girdi_klasörü>
Bölgeler (CHARACTERS) her karakterin 2048×2048 kaynağında ölçüldü; yeni karakterde ağız ve
göz bölgesini ölçüp buraya eklemek gerekir.
"""

import argparse
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFilter

OUT = Path(__file__).resolve().parents[2] / "frontend" / "src" / "components" / "Avatar" / "assets"

# Kaynak koordinatları (2048×2048): ağız ve göz yamalarının elips merkezi ve yarıçapları,
# avatarda görünen kare (baş ve omuzlar).
CHARACTERS = {
    "female": {
        "mouth": {"cx": 1035, "cy": 1035, "rx": 205, "ry": 125},
        "eyes": {"cx": 1054, "cy": 731, "rx": 285, "ry": 150},
        "crop": (380, 170, 1600, 1390),
    },
    # Sakal ve bıyık ağızla birlikte değiştiği için ağız yaması daha geniş ve bıyığı kapsar.
    "male": {
        "mouth": {"cx": 1025, "cy": 1045, "rx": 225, "ry": 140},
        "eyes": {"cx": 1025, "cy": 735, "rx": 290, "ry": 125},
        "crop": (450, 230, 1600, 1380),
    },
}
SIZE = 512

MOUTHS = ["mouth_mbp", "mouth_small", "mouth_a", "mouth_e", "mouth_o", "mouth_u"]
EYE_STATES = ["eyes_half", "eyes_closed"]


def ellipse_mask(
    size: tuple[int, int], cx: int, cy: int, rx: int, ry: int, feather: int
) -> Image.Image:
    """İçi dolu, kenarı `feather` piksel boyunca yumuşayan elips maskesi."""
    mask = Image.new("L", size, 0)
    inner = (cx - rx + feather, cy - ry + feather, cx + rx - feather, cy + ry - feather)
    ImageDraw.Draw(mask).ellipse(inner, fill=255)
    return mask.filter(ImageFilter.GaussianBlur(feather / 2))


def clean_alpha(im: Image.Image) -> Image.Image:
    """Arka plan silmeden kalan başıboş yarı saydam pikselleri temizler: karakterin ana
    gövdesinin dışında kalan alfa sıfırlanır."""
    alpha = im.getchannel("A")
    body = alpha.point(lambda v: 255 if v > 128 else 0).filter(ImageFilter.MinFilter(9))
    # Gövdeyi kenar yumuşaklığını kapsayacak kadar genişlet.
    body = body.filter(ImageFilter.MaxFilter(25))
    alpha = ImageChops.multiply(alpha, body)
    # Kenarı ~2 piksel içeri al: arka plan silmenin saç çevresinde bıraktığı açık renkli hale gider.
    im.putalpha(alpha.filter(ImageFilter.MinFilter(5)))
    return im


def finish(im: Image.Image, crop: tuple[int, int, int, int]) -> Image.Image:
    return im.crop(crop).resize((SIZE, SIZE), Image.Resampling.LANCZOS)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("character", choices=sorted(CHARACTERS))
    parser.add_argument("src", type=Path)
    args = parser.parse_args()
    cfg = CHARACTERS[args.character]
    out = OUT / args.character
    out.mkdir(parents=True, exist_ok=True)

    base = clean_alpha(Image.open(args.src / "base.png").convert("RGBA"))
    finish(base, cfg["crop"]).save(out / "base.webp", quality=88, method=6)

    for names, region, feather in ((MOUTHS, cfg["mouth"], 50), (EYE_STATES, cfg["eyes"], 40)):
        mask = ellipse_mask(base.size, feather=feather, **region)
        for name in names:
            im = Image.open(args.src / f"{name}.png").convert("RGBA")
            # Yamanın alfası: elips maskesi × karakterin kendi alfası (saç kenarı vb. için).
            im.putalpha(ImageChops.multiply(mask, im.getchannel("A")))
            finish(im, cfg["crop"]).save(out / f"{name}.webp", quality=88, method=6)
    print(f"yazıldı: {out}")


if __name__ == "__main__":
    main()
