# -*- coding: utf-8 -*-
"""字型檔的機械檢查（讀 ../fonts 裡的檔案，不看程式的中間結果）。在 codes 裡執行：python check_fonts.py

1. 必備字集每個碼位都有字形，而且不是空的
2. 輪廓方向：依巢狀深度，外框順時針、洞逆時針（TrueType）；OTF 相反
3. 沒有重疊或自交（聯集面積＝帶號面積）、沒有碎屑輪廓
4. 字寬、左側空隙、上下界與 hmtx、OS/2 一致
5. TTF、OTF、WOFF2 都能用 fontTools 重開，碼位表相同，TTF 與 OTF 的字形邊界相同
6. Pillow 逐字渲染：有墨、不是 .notdef 方框
7. 易混字兩兩比對：重疊率夠低
8. 有上方記號的字母：記號和字身是分開的
"""
import sys
import unicodedata
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import trabeo_font as tf  # noqa: E402

R = lambda a, b: [chr(c) for c in range(a, b + 1)]
REQUIRED = {
    "ASCII": R(0x21, 0x7E),
    "Latin-1": [c for c in R(0xA1, 0xFF) if c != "\u00ad"],
    "Latin Extended-A": R(0x100, 0x17F),
    "其他拉丁": list("ȘșȚțẞȷƒ"),
    "希臘大寫": [c for c in R(0x391, 0x3A9) if c != "\u03a2"],
    "希臘小寫": R(0x3B1, 0x3C9),
    "希臘重音": list("ΆΈΉΊΌΎΏΪΫάέήίόύώϊϋΐΰ΄΅·"),
    "希臘變體": list("ϑϕϵϖϱϰ"),
    "運算": list("+−±∓×÷·⋅∗∘•⊕⊖⊗⊘⊙†‡∖"),
    "關係": list("=≠<>≤≥≪≫≈≃≅∼≡∝≺≻⊥∥∣⊢⊨≔"),
    "集合": list("∈∉∋⊂⊃⊆⊇⊄⊊∪∩∅∖"),
    "邏輯": list("∀∃∄¬∧∨⊤⊥∴∵□"),
    "箭頭": list("←↑→↓↔↕↖↗↘↙⇐⇑⇒⇓⇔↦↪↩⟶⟵⟹⟺⇌"),
    "大型": list("∑∏∐∫∬∭∮⋃⋂⋀⋁⨁⨂"),
    "其他數學": list("∂∇∞√∛∜ℏℓ℘ℜℑℵ∠°′″∆µΩ⋯⋮⋱"),
    "括號": list("()[]{}⟨⟩⌈⌉⌊⌋‖|⟦⟧"),
    "黑板粗體": list("ℝℂℤℕℚℙℍ𝔸𝔹𝔻𝔼𝔽𝔾𝕀𝕁𝕂𝕃𝕄𝕆𝕊𝕋𝕌𝕍𝕎𝕏𝕐𝟙"),
    "上標": list("⁰¹²³⁴⁵⁶⁷⁸⁹⁺⁻⁼⁽⁾ⁿⁱ"),
    "下標": list("₀₁₂₃₄₅₆₇₈₉₊₋₌₍₎ₐₑᵢⱼₖₘₙₓ"),
    "分數": list("½⅓⅔¼¾⅛"),
    "引號破折號": list("‘’‚“”„‹›«»–—…"),
    "貨幣": list("$¢£¥€¤₩₹₺₽₿"),
}
CONFUSE = ["Il", "I1", "l1", "O0", "o0", "Oo", "S5", "Z2", "B8", "G6", "aα", "uυ", "uμ", "vν", "vγ", "rν", "wω", "pρ", "nη", "oσ",
           "xχ", "Bβ", "ßβ", "kκ", "tτ", "εϵ", "∈ϵ", "φϕ", "θϑ", "ΣΕ", "∑Σ", "∏Π", "ΔΛ", "ΘO", "Φϕ", "ςc", "ςζ", "ζξ", "yγ", "qg", "8Θ", "0Θ",
           "∅Ø", "|l", "×x", "∂6", "∂δ", "CG", "UV", "XΧ"[:1] + "K", "NM", "ΩU", "ℕN", "ℝR", "ℤZ", "ℂC", "ℚQ", "ÐD", "łl", "ŁL", "ıi", "ĦH", "ŋn", "DO", "D0", "Oo", "∪⊔", "∩⊓", "⋃⨆", "⊕⊞", "⊗⊠", "○□", "⊂⊏", "∈E", "€E", "£E", "ΘO", "∂a", "ωw", "θ8", "ιl", "ηn", "Ππ", "∏Π", "ℓl", "µu"]


def tops(gs, name, y0=520):
    """字形在 y0 以上的部分（x 高 520，所以剩下點和重音），左右置中後畫成點陣。"""
    from PIL import Image, ImageDraw
    im = Image.new("1", (600, 500))
    cs = [P for P in contours(gs, name) if P[:, 1].min() > y0 - 40]
    if cs:
        xm = (min(P[:, 0].min() for P in cs) + max(P[:, 0].max() for P in cs)) / 2
        for P in cs:
            ImageDraw.Draw(im).polygon([(x - xm + 300, 1000 - y) for x, y in P], fill=1)
    return np.array(im)


def contours(gs, name):
    from fontTools.pens.recordingPen import DecomposingRecordingPen
    p = DecomposingRecordingPen(gs)
    gs[name].draw(p)
    out, cur = [], []
    for op, a in p.value:
        if op == "moveTo":
            cur = [a[0]]
        elif op == "lineTo":
            cur.append(a[0])
        elif op == "qCurveTo":
            pts = [cur[-1]] + list(a)
            for i in range(1, len(pts) - 1):
                c = pts[i]
                e = pts[i + 1] if i == len(pts) - 2 else ((c[0] + pts[i + 1][0]) / 2, (c[1] + pts[i + 1][1]) / 2)
                b = cur[-1]
                for t in (.25, .5, .75, 1):
                    u = 1 - t
                    cur.append(tuple(u * u * b[j] + 2 * u * t * c[j] + t * t * e[j] for j in (0, 1)))
        elif op == "curveTo":
            b, (c1, c2, e) = cur[-1], a
            for t in (.25, .5, .75, 1):
                u = 1 - t
                cur.append(tuple(u ** 3 * b[j] + 3 * u * u * t * c1[j] + 3 * u * t * t * c2[j] + t ** 3 * e[j] for j in (0, 1)))
        else:
            out.append(np.array(cur, float))
    return out


def sarea(P):
    x, y = P[:, 0], P[:, 1]
    return .5 * float(np.sum(x * np.roll(y, -1) - np.roll(x, -1) * y))


def inside(p, P):
    A, B = P, np.roll(P, -1, axis=0)
    m = (A[:, 1] > p[1]) != (B[:, 1] > p[1])
    if not m.any():
        return False
    x = A[m, 0] + (p[1] - A[m, 1]) / (B[m, 1] - A[m, 1]) * (B[m, 0] - A[m, 0])
    return int((x > p[0]).sum()) % 2 == 1


def job(key):
    import pathops
    from fontTools.ttLib import TTFont
    from PIL import Image, ImageDraw, ImageFont
    bad, st = [], tf.STYLES[key]
    p = tf.font_path(key)
    f = TTFont(str(p))
    o = TTFont(str(tf.font_path(key, ext="otf")))
    w = TTFont(str(tf.font_path(key, ext="woff2")))
    cm = f.getBestCmap()
    if not (cm == w.getBestCmap() and sorted(cm) == sorted(o.getBestCmap())):
        bad.append("TTF／OTF／WOFF2 的碼位表不同")
    for grp, chars in REQUIRED.items():
        miss = [c for c in chars if ord(c) not in cm]
        if miss:
            bad.append(f"{grp} 缺 {''.join(miss)}")
    gs, os_ = f.getGlyphSet(), o.getGlyphSet()
    inv = {v: k for k, v in f.getReverseGlyphMap().items()}
    names = [n for n in f.getGlyphOrder() if n not in ("space", ".notdef")]
    hm, os2 = f["hmtx"].metrics, f["OS/2"]
    om = {}
    for u, n in cm.items():
        om[n] = o.getBestCmap()[u]
    oorder, forder = o.getGlyphOrder(), f.getGlyphOrder()
    for i, n in enumerate(forder):
        if n in ("space", ".notdef"):
            continue
        C = contours(gs, n)
        if not C:
            bad.append(f"{n} 是空的")
            continue
        S = [sarea(P) for P in C]
        for j, P in enumerate(C):
            q = P[0] * .5 + P[1] * .5
            depth = sum(inside(q, Q) for m, Q in enumerate(C) if m != j)
            if (S[j] < 0) != (depth % 2 == 0):
                bad.append(f"{n} 第 {j} 個輪廓方向不對")
            if abs(S[j]) < 60:
                bad.append(f"{n} 有碎屑輪廓（面積 {S[j]:.0f}）")
        path = pathops.Path()
        for P in C:
            path.moveTo(*P[0])
            for q in P[1:]:
                path.lineTo(*q)
            path.close()
        path.simplify(fix_winding=True)
        if abs(abs(sum(S)) - abs(path.area)) > 60 + .004 * abs(path.area):
            bad.append(f"{n} 有重疊或自交：{abs(sum(S)):.0f} 對 {abs(path.area):.0f}")
        A = np.vstack(C)
        adv, lsb = hm[n]
        g = f["glyf"][n]
        if lsb != g.xMin:
            bad.append(f"{n} lsb 不符")
        if g.yMax > os2.usWinAscent or g.yMin < -os2.usWinDescent:
            bad.append(f"{n} 超出 Win 上下界")
        D = contours(os_, oorder[i])
        E = np.vstack(D)
        if np.abs(np.r_[A.min(0) - E.min(0), A.max(0) - E.max(0)]).max() > 1.5:
            bad.append(f"{n} OTF 邊界不同")
        if o["hmtx"].metrics[oorder[i]][0] != adv:
            bad.append(f"{n} OTF 字寬不同")
        if sum(map(sarea, D)) < 0:
            bad.append(f"{n} OTF 外框方向不對")
    # Pillow
    F = ImageFont.truetype(str(p), 100)
    comb = {ord(c) for c in tf.COMBINING}

    def bmp(c, size=(190, 150)):
        im = Image.new("L", size)
        ImageDraw.Draw(im).text((30, 10), c, font=F, fill=255)
        return np.asarray(im) > 127
    nd = bmp("\u4e00")
    k = 0
    for u in cm:
        if u in (32, 0xA0) or u in comb:
            continue
        B = bmp(chr(u))
        k += 1
        if B.sum() < 12:
            bad.append(f"U+{u:04X} Pillow 沒有墨")
        elif (B == nd).all():
            bad.append(f"U+{u:04X} Pillow 畫成 .notdef")

    def norm(c):                                           # 對齊左上角再比
        B = bmp(c)
        y, x = np.nonzero(B)
        q = np.zeros((150, 190), bool)
        q[y, x - x.min()] = True
        return q
    pairs = []
    for a, b in CONFUSE:
        if ord(a) not in cm or ord(b) not in cm:
            continue
        A_, B_ = norm(a), norm(b)
        iou = (A_ & B_).sum() / (A_ | B_).sum()
        pairs.append((iou, a + b))
        if iou > .90:
            bad.append(f"易混：{a} {b} 重疊率 {iou:.2f}")
    for a, b in ("ií", "ìi", "ïí", "jȷ"):                  # 只差在上面的點和重音：只比 x 高以上的部分
        g1, g2 = (tops(gs, cm[ord(c)]) for c in (a, b))
        if (g1 & g2).sum() > .75 * max(1, (g1 | g2).sum()):
            bad.append(f"易混：{a} {b} 的點和重音太像")
    for u in cm:                                           # 記號和字身分開
        c = chr(u)
        d = unicodedata.normalize("NFD", c)
        if len(d) == 2 and d[1] in "\u0300\u0301\u0302\u0303\u0304\u0306\u0307\u0308\u030a\u030b\u030c" and u < 0x2000:
            if d[0] in "dtlL" and d[1] == "\u030c":
                continue
            ys = [P[:, 1].min() for P in contours(gs, cm[u])]
            base = contours(gs, cm[ord({"i": "ı", "j": "ȷ"}.get(d[0], d[0]))])
            top = max(P[:, 1].max() for P in base)
            if u in (0x385, 0x386, 0x388, 0x389, 0x38A, 0x38C, 0x38E, 0x38F):
                continue
            if d[0] in "t":
                continue
            if max(ys) < top + 15:
                bad.append(f"{c} 的記號離字身太近（{max(ys):.0f} 對 {top:.0f}）")
    pairs.sort(reverse=True)
    return key, len(names), len(cm), k, bad, pairs[:5]


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    fail = 0
    with ProcessPoolExecutor(max_workers=7) as ex:
        for key, n, c, k, bad, pr in ex.map(job, tf.STYLES):
            print(f"{tf.STYLES[key].family:13s} {n} 字形、{c} 碼位、Pillow 渲染 {k} 字；最像的："
                  + "  ".join(f"{b} {a:.2f}" for a, b in pr) + ("  通過" if not bad else f"  {len(bad)} 個問題"))
            for b in bad[:14]:
                print("    ", b)
            fail += len(bad)
    print("全部通過" if not fail else f"共 {fail} 個問題")
    sys.exit(bool(fail))
