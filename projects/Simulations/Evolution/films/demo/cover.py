"""Print a title plate from the same five drawings as the film."""

from evolution.constants import NAMES
from PIL import Image, ImageChops, ImageDraw

from . import MEDIA
from .layout import font
from .plates import (
    INK,
    PAPER,
    SIZE,
    _baleen,
    _ember,
    _lance,
    _oracle,
    _paper,
    _Press,
    _shoal,
    plate,
)

SPECIMENS = (
    ((409, 349, 579, -4), (652, 158, 379, -5), (716, 538, 417, 6)),
    ((830, 1405, 1348, 4),),
    ((1546, 353, 1127, 1.5),),
    ((2340, 1390, 1244, -6),),
    ((2637, 366, 867, -3),),
)


def title_sheet():
    canvas = Image.new("RGB", SIZE, PAPER)
    pen = ImageDraw.Draw(canvas)
    face = font("display", 292)
    pen.text((1600, 878), "Evolution Lab", font=face, anchor="mm", fill=INK)
    for side in (-1, 1):
        a, b = 1600 + side * 1028, 1600 + side * 1430
        pen.line((a, 904, b, 904), fill=INK, width=3)
        pen.ellipse((a - 8, 896, a + 8, 912), fill=INK)
        pen.polygon(
            (
                (b + side * 8, 904),
                (b - side * 40, 896),
                (b - side * 69, 904),
                (b - side * 40, 912),
            ),
            fill=INK,
        )
    for k, draw in enumerate((_shoal, _lance, _baleen, _oracle, _ember)):
        artist = _Press(k)
        draw(artist)
        raw = artist.sheet
        if k in (3, 4):
            raw = raw.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
        ink = ImageChops.difference(raw, Image.new("RGB", raw.size, PAPER))
        box = ink.getbbox()
        shape = raw.crop(box)
        shape.putalpha(ink.crop(box).convert("L").point(lambda x: 255 if x else 0))
        for x, y, width, degrees in SPECIMENS[k]:
            dims = width, round(width * shape.height / shape.width)
            image = shape.resize(dims, Image.Resampling.LANCZOS).rotate(
                degrees, Image.Resampling.BICUBIC, expand=True
            )
            at = x - image.width // 2, y - image.height // 2
            canvas.paste(image, at, image.getchannel("A"))
    return _paper(3, canvas)


def main():
    MEDIA.mkdir(parents=True, exist_ok=True)
    title_sheet().save(MEDIA / "cover.png")
    plates = MEDIA / "plates"
    plates.mkdir(exist_ok=True)
    for kind, name in enumerate(NAMES):
        plate(kind).save(plates / f"{name}.png")


if __name__ == "__main__":
    main()
