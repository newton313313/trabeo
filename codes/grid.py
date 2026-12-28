# -*- coding: utf-8 -*-
"""把整套字元排成格子檢查。用法：python grid.py 樣式 範圍 輸出.png；範圍：latin greek math 或直接給字串。"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parent))
import trabeo_font as tf  # noqa: E402
from preview import draw_text  # noqa: E402


def pick(name):
    o = lambda a, b: [c for c in tf.CHARSET if a <= ord(c) <= b]
    return {"ascii": o(33, 126), "latin": o(0xA1, 0x24F) + o(0x1E00, 0x1EFF), "greek": o(0x370, 0x3FF),
            "math": [c for c in tf.CHARSET if ord(c) > 0x1EFF or 0x250 <= ord(c) < 0x370 or 0x400 <= ord(c) < 0x1E00]}.get(name, list(name))


def grid(key, chars, path, cell=104, cols=18, size=62):
    q = 2
    rows = -(-len(chars) // cols)
    im = Image.new("RGB", (cols * cell * q, rows * cell * q), (250, 247, 240))
    dr = ImageDraw.Draw(im)
    f = ImageFont.truetype(r"C:\Windows\Fonts\consola.ttf", 11 * q)
    err = []
    for i, ch in enumerate(chars):
        x, y = i % cols * cell * q, i // cols * cell * q
        dr.rectangle([x, y, x + cell * q, y + cell * q], outline=(222, 216, 205))
        dr.text((x + 6, y + 3), "%04X" % ord(ch), font=f, fill=(150, 60, 50))
        try:
            adv = tf.outline(ch, key)[1]
            s = min(size, (cell - 8) * 1000 / max(adv, 1))
            draw_text(im, x + (cell * q - adv * s * q / 1000) / 2, y + cell * q * .74, ch, key, s * q)
        except Exception as e:
            err.append((hex(ord(ch)), repr(e)))
    im.save(path)
    return err


if __name__ == "__main__":
    k, n, p = sys.argv[1:4]
    for e in grid(k, pick(n), p):
        print(e)
