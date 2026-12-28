# -*- coding: utf-8 -*-
"""快速預覽（直接畫輪廓，不必先輸出字型）。用法：python preview.py 樣式 "文字|第二行" 輸出.png [字級]"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))
import trabeo_font as tf  # noqa: E402


def draw_text(im, x, y, text, key, size, fill=(20, 20, 20), bg=(250, 247, 240)):
    dr = ImageDraw.Draw(im)
    s = size / 1000
    for ch in text:
        cons, adv = tf.outline(ch, key)
        for d in sorted(cons, key=lambda d: -abs(tf.area(d))):
            pts = [(x + px * s, y - py * s) for px, py in tf.flatten(d)]
            dr.polygon(pts, fill=fill if tf.area(d) < 0 else bg)
        x += adv * s
    return x


def sheet(rows, path, size=120, W=None):
    """rows = [(樣式, 文字)]"""
    q = 3
    ws = [sum(tf.outline(c, k)[1] for c in t) * size / 1000 for k, t in rows]
    W = int(W or max(ws) + 60)
    lh = int(size * 1.36)
    im = Image.new("RGB", (W * q, (lh * len(rows) + 20) * q), (250, 247, 240))
    for i, (k, t) in enumerate(rows):
        draw_text(im, 30 * q, (lh * i + 10 + size * 1.0) * q, t, k, size * q)
    im.resize((W, lh * len(rows) + 20), Image.LANCZOS).save(path)


if __name__ == "__main__":
    ks, text, out = sys.argv[1:4]
    size = int(sys.argv[4]) if len(sys.argv) > 4 else 120
    ks = list(tf.STYLES) if ks == "all" else ks.split(",")
    sheet([(k, t) for k in ks for t in text.split("|")], out, size)
