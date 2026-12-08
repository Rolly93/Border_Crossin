"""Ícono de XBorder (se dibuja aquí: no hay archivos de imagen que mantener)."""

from PIL import Image, ImageDraw, ImageFont


def make_image(size: int = 256) -> Image.Image:
    image = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)
    draw.rounded_rectangle((0, 0, size - 1, size - 1), radius=size // 5, fill=(18, 94, 168, 255))
    try:
        font = ImageFont.truetype("arialbd.ttf", int(size * 0.46))
    except OSError:
        font = ImageFont.load_default()
    box = draw.textbbox((0, 0), "XB", font=font)
    width, height = box[2] - box[0], box[3] - box[1]
    draw.text(((size - width) / 2 - box[0], (size - height) / 2 - box[1]), "XB", font=font, fill="white")
    return image


def save_ico(path: str) -> None:
    make_image(256).save(path, sizes=[(16, 16), (24, 24), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)])


if __name__ == "__main__":
    import sys

    save_ico(sys.argv[1])
