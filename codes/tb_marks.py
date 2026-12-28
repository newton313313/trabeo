# -*- coding: utf-8 -*-
"""Trabeo 的附加記號：單獨的記號、組合用記號（U+0300–），以及「基本字母＋記號」的自動組合。

記號一律畫在原點：x 以 0 為中心；上方記號 y 從 0 往上，下方記號 y 從 0 往下。
"""
import unicodedata

import tb_latin as L
import tb_math as M
from tb_latin import xform
from tb_engine import CAP, XH, C, STYLES, Kit, ellipse, poly, rect, star, tmap

ALLG = {**L.G, **M.G}
ABOVE = {"\u0300": "grave", "\u0301": "acute", "\u0302": "circ", "\u0303": "tilde", "\u0304": "macron", "\u0306": "breve",
         "\u0307": "dot", "\u0308": "diaer", "\u030a": "ring", "\u030b": "dacute", "\u030c": "caron", "\u0312": "tcomma"}
BELOW = {"\u0323": "dotb", "\u0326": "commab", "\u0327": "cedilla", "\u0328": "ogonek", "\u0331": "macronb", "\u032d": "circb"}
SPACING = {"\u00b4": "acute", "\u02c6": "circ", "\u02c7": "caron", "\u02d8": "breve", "\u02d9": "dot", "\u02da": "ring", "\u02dc": "tilde",
           "\u02dd": "dacute", "\u00a8": "diaer", "\u00af": "macron", "\u02db": "ogonek", "\u00b8": "cedilla", "\u0384": "tonos", "\u0385": "dtonos"}


def draw(k, kind, s=1.0):
    """把記號畫進 k。s 是大小（大寫上方壓扁一點）。"""
    st = k.st
    t = {"line": 52, "star": 66}.get(st.key, 78)            # 筆寬
    H = 132 * s
    key = st.key
    if kind in ("acute", "tonos"):
        if kind == "tonos":
            k.add(poly(-34, 0, 24, 0, 62, 158 * s, -34, 158 * s)) if key != "line" else k.add(poly(-26, 0, 26, 0, 44, 158 * s, -8, 158 * s))
        elif key in ("leaf", "star"):
            k.add(C(-74, 0).c(-20, 6, 60, 40 * s, 104, H + 18).c(50, H + 14, -20, H * .95, -74, 0).d)
        else:                                               # 草字頭的斜切短豎
            k.add(poly(-66, 0, -66 + t * .95, 0, 74, H, 74 - t * 1.15, H))
    elif kind == "grave":
        draw(k, "acute", s)
        k.ops = [xform(op_, lambda x, y: (-x, y)) for op_ in k.ops]
    elif kind in ("circ", "caron"):
        w = 132
        q = t * .92
        d = poly(-w, 0, -w + q * 1.25, 0, 0, H - q * .72, w - q * 1.25, 0, w, 0, q * .62, H, -q * .62, H)
        if kind == "caron":
            d = tmap(d, lambda x, y: (x, H - y))
        k.add(d)
    elif kind == "circb":
        draw(k, "circ", .8)
        k.ops = [xform(op_, lambda x, y: (x, y - 160)) for op_ in k.ops]
    elif kind == "tilde":
        k.wave(-148, 148, 62 * s, 34 * s, t * .92 if key != "line" else t)
    elif kind == "macron":
        k.add(rect(-138, 26 * s, 138, 26 * s + t * .86))
    elif kind == "macronb":
        k.add(rect(-138, -60 - t * .86, 138, -60))
    elif kind == "breve":
        if key in ("base", "leaf", "split", "star"):
            a, b = 134, 128 * s
            q = t * .92
            k.add(C(-a, b).arc(0, b, a, b, 180, 360).l(a - q, b).arc(0, b, a - q, b - q * .92, 0, -180).d)
        else:
            q = t * .9
            k.add(rect(-130, 0, -130 + q, H), rect(130 - q, 0, 130, H), rect(-130, 0, 130, q))
    elif kind == "dot":
        k.dot(0, 64 * s, 62 * (.94 if s < 1 else 1))
    elif kind == "dotb":
        k.dot(0, -112, 58)
    elif kind == "diaer":
        r = 58 * (.94 if s < 1 else 1)
        k.dot(-92, 62 * s, r), k.dot(92, 62 * s, r)
    elif kind == "ring":
        r = 92 * (.92 if s < 1 else 1)
        k.ring(0, r - 6, r, r, min(t * .72, 52))
    elif kind == "dacute":
        q = t * .84
        for x in (-72, 72):
            k.add(poly(x - 58, 0, x - 58 + q * .95, 0, x + 66, H, x + 66 - q * 1.15, H))
    elif kind == "dtonos":
        k.dot(-142, 50 * s, 48), k.dot(142, 50 * s, 48)
        k.add(poly(-34, 0, 22, 0, 60, 165 * s, -34, 165 * s)) if key != "line" else k.add(poly(-26, 0, 26, 0, 44, 165 * s, -8, 165 * s))
    elif kind == "tcomma":                                  # ģ 的倒逗號
        r = 56
        k.add(poly(-r, 0, r, 0, r, 96, r * .3, 96, r * .95, 176 * s, r * .05, 176 * s, -r, 90))
    elif kind == "commab":
        r = 56
        k.add(poly(-r, -56, r, -56, r, -150, r * .05, -236, -r * .95, -236, -r * .3, -152, -r, -152))
    elif kind == "cedilla":
        q = t * .8
        if key in ("base", "leaf", "split", "star"):
            k.add(rect(-q * .5, -60, q * .5, 6))
            k.add(C(-q * .5, -52).l(20, -52).arc(20, -134, 88, 82, 90, -90).l(-100, -216, -100, -216 + q * .86, 16, -216 + q * .86)
                  .arc(16, -134, 88 - q, 82 - q * .86, -90, 90).l(-q * .5, -52 - q * .86).d)
        else:
            k.add(rect(-q * .5, -60, q * .5, 6), rect(-q * .5, -52 - q * .8, 100, -52), rect(100 - q, -216, 100, -52), rect(-100, -216, 100, -216 + q * .8))
    elif kind == "ogonek":
        q = t * .84
        if key in ("base", "leaf", "split", "star"):
            k.add(C(-6, 8).c(-96, -40, -112, -205, 40, -205).l(96, -205, 96, -205 + q * .8, 52, -205 + q * .8).c(-20, -205 + q * .8, -20, -60, 60, 8).d)
        else:
            k.add(rect(-70, -205, -70 + q, 8), rect(-70, -205, 90, -205 + q * .8))
    elif kind == "capostrophe":                             # ď ľ ť Ľ 的撇
        r = 50
        k.add(poly(-r, 0, r * .3, 0, r * 1.15, 210, -r * .25, 210)) if key != "line" else k.add(poly(-40, 0, 12, 0, 40, 210, -12, 210))
    else:
        raise KeyError(kind)


def mark_kit(key, kind, s=1.0):
    k = Kit(STYLES[key], "m")
    k.slit_x = -999
    draw(k, kind, s)
    return k


# ---------------------------------------------------------------- 記號在字母上的水平位置
def _slice_center(tf, cons, y0, y1):
    import numpy as np
    a, b = tf.profiles(cons, y0, y1, 10)
    m = ~np.isnan(a)
    if not m.any():
        x0, _, x1, _ = tf.bounds(cons)
        return (x0 + x1) / 2
    return (np.nanmin(a[m]) + np.nanmax(b[m])) / 2


DOTLESS = {"i": "\u0131", "j": "\u0237"}
FLAT = set("bdhkl")
TOPC = {"L": "post", "l": "post", "J": "right", "h": "post", "k": "post", "b": "post"}
OVER = {"A": .55, "G": .52}


def anchors(tf, base, k, cons):
    """基本字母的錨點：上方 (x, y)、下方 (x, y)、反尾 (x, y)。k 是畫好的 Kit。"""
    x0, y0, x1, y1 = tf.bounds(cons)
    if "top" in k.anchor:
        ax = k.anchor["top"]
    elif TOPC.get(base) == "post":
        ax = k.w / 2 + 14
    elif TOPC.get(base) == "right":
        ax = x1 - k.w / 2 - 40
    else:
        r = x1 - (k.e if base in "duguqy" else 0)
        l_ = x0 + (k.e if base in "nmprBDEFHKPRbhk" else 0)
        ax = (l_ + r) / 2
    if base in "r":
        ax -= 6
    if base == "\u03c5":
        ax = (x0 + x1) / 2 + k.e / 2
    ay = y1
    bx = ax
    if base in ("r", "f", "P", "F", "T", "Y", "\u0393"):
        bx = {"T": (x0 + x1) / 2, "Y": (x0 + x1) / 2}.get(base, k.w / 2)
    elif base in ("L", "l", "k", "K", "h", "b"):
        bx = (x0 + x1) / 2
    ox = {"i": k.w * .55, "I": (x0 + x1) / 2 + 20}.get(base, x1 - 74 - (k.e if base in "duA" else 0))
    if base in ("E", "e"):
        ox = x1 - 120
    if base in ("O", "o", "U"):
        ox = (x0 + x1) / 2 + 40
    return dict(top=(ax, ay), bot=(bx, min(0, y0) if base not in "gjpqy" else y0), ogo=(ox, 0))


GAP = 48


def split_marks(ch):
    """字 → (基本字母, [記號])，用 Unicode 正規分解（遞迴）。"""
    d = unicodedata.normalize("NFD", ch)
    return d[0], list(d[1:])


def compose(ch, key, raw, unpath, op, topath):
    """單獨記號、組合記號、或有記號的字母。回傳（算字距用的輪廓, 全部輪廓, Kit）。"""
    import trabeo_font as tf
    st = STYLES[key]
    if ch in SPACING:
        k = mark_kit(key, SPACING[ch])
        cons = unpath(tf.evaluate(k))
        if SPACING[ch] not in ("ogonek", "cedilla"):
            cons = [tmap(d, lambda x, y: (x, y + XH + GAP)) for d in cons]
        k.lsb = k.rsb = 40
        return cons, cons, k
    base, marks = split_marks(ch)
    if not marks:
        raise KeyError(hex(ord(ch)))
    case = ALLG[base][1]
    upper = case == "u"
    b2 = DOTLESS.get(base, base) if any(m in ABOVE for m in marks) else base
    path, k = raw(b2, key)
    cons = unpath(path)
    an = anchors(tf, base, k, cons)
    greek = 0x370 <= ord(base) < 0x400
    body = list(cons)
    kinds = [ABOVE.get(m) or BELOW.get(m) for m in marks]
    if greek:
        kinds = ["tonos" if x == "acute" else x for x in kinds]
        if set(kinds) == {"diaer", "tonos"}:
            kinds = ["dtonos"]
    s = .82 if upper else 1.0
    extra = []
    x0, y0, x1, y1 = tf.bounds(cons)
    for kind in kinds:
        dx, dy = 0.0, 0.0
        if kind == "tonos" and upper:                       # Ά Έ …：在左上角，算進字寬
            dx, dy = x0 - 84, CAP - 158
            mk = mark_kit(key, "tonos", 1.0)
            m = [tmap(d, lambda x, y: (x + dx, y + dy)) for d in unpath(tf.evaluate(mk))]
            body += m
            extra += m
            continue
        if base == "g" and kind == "cedilla":
            kind = "tcomma"
        elif kind == "cedilla" and base in "KkLlNnRrG":
            kind = "commab"                                 # 拉脫維亞文：下逗號
        elif kind == "caron" and base in "dlLt":
            kind = "capostrophe"
        mk = mark_kit(key, kind, s)
        mc = unpath(tf.evaluate(mk))
        if kind == "capostrophe":
            xr = {"d": x1, "l": x1, "t": k.anchor.get("top", 0) + k.w / 2, "L": k.w + 40}[base]
            if base == "l":
                xr = k.w
            dx = xr + 78 + (4 if base != "L" else 40)
            dy = {"L": CAP - 214, "t": 560}.get(base, 740 - 214)
            m = [tmap(d, lambda x, y: (x + dx, y + dy)) for d in mc]
            extra += m
            body += m
            continue
        if kind in ("commab", "dotb", "macronb", "circb"):
            dx, dy = an["bot"]
            dy = min(0, dy)
        elif kind == "cedilla":
            dx, dy = an["bot"][0] + 4, 0
        elif kind == "ogonek":
            dx, dy = an["ogo"]
        else:
            dx = an["top"][0]
            top = y1 if base not in ("t",) else XH + 40
            dy = top + (GAP if not upper else 38)
            if any(q in ("dot", "diaer", "ring", "macron") for q in [kind]) and len(kinds) > 1 and extra:
                dy = tf.bounds(extra)[3] + 26
        m = [tmap(d, lambda x, y: (x + dx, y + dy)) for d in mc]
        extra += m
    allp = op(path, tf._glyph_path(extra), False)
    return body, unpath(allp), k


LATIN1 = [chr(c) for c in range(0xA1, 0x100) if c != 0xAD]
EXTA = [chr(c) for c in range(0x100, 0x180)]
MORE = list("\u212b\u0218\u0219\u021a\u021b\u01cd\u01ce\u01cf\u01d0\u01d1\u01d2\u01d3\u01d4\u1e80\u1e81\u1e82\u1e83\u1e84\u1e85\u1ef2\u1ef3\u1ebc\u1ebd\u1e24\u1e25\u1e6c\u1e6d")
GREEK = list("\u0386\u0388\u0389\u038a\u038c\u038e\u038f\u0390\u03aa\u03ab\u03ac\u03ad\u03ae\u03af\u03b0\u03ca\u03cb\u03cc\u03cd\u03ce\u1fbf"[:-1])
