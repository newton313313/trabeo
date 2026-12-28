# -*- coding: utf-8 -*-
"""Trabeo 字型家族：一套骨架、七種手法（2026-12-28）。

    base  → Trabeo         方筆（主樣式）
    bolt  → Trabeo Bolt    閃電（主樣式的 ss01）
    step  → Trabeo Step    階梯（ss02）
    leaf  → Trabeo Leaf    飄葉（ss03）
    star  → Trabeo Star    星焰（ss04）
    split → Trabeo Split   剖縫（ss05）
    line  → Trabeo Line    格線（ss06）

主要函數：
    outline(ch, key)        一個字 → (輪廓 list, 字寬)
    build_font(key, dir)    寫出一個字族的 TTF、OTF、WOFF2
    register(*keys)         讓 ManimGL（Pango）在本程序看得到；回傳 {鍵: 字族名稱}
    check()                 自我測試（檔案層級的檢查在 check_fonts.py）

模組：tb_engine（幾何與樣式）、tb_latin（拉丁）、tb_math（希臘、數學）、tb_marks（附加記號）。
只用 numpy、skia-pathops、fontTools。
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np  # noqa: E402

import tb_engine as eng  # noqa: E402
import tb_latin  # noqa: E402
from tb_engine import ASC, CAP, DSC, STYLES, XH, Kit, area, flatten, reverse, tmap  # noqa: E402

VERSION = "1.001"
G = dict(tb_latin.G)
import tb_math  # noqa: E402
import tb_marks  # noqa: E402

G.update(tb_math.G)

# 全部字元：直接畫的 ＋ 自動組合的
CHARSET = sorted(set(G) | set(tb_marks.SPACING) | {c for c in tb_marks.LATIN1 + tb_marks.EXTA + tb_marks.MORE + tb_marks.GREEK})


# ================================================================ 輪廓布林運算

def _path(ds):
    import pathops
    p = pathops.Path()
    p.fillType = pathops.FillType.WINDING
    for d in ds:
        if area(d) < 0:
            d = reverse(d)
        p.moveTo(*d[0])
        for s in d[1:]:
            if s[0] == "L":
                p.lineTo(*s[1])
            else:
                p.quadTo(*s[1], *s[2])
        p.close()
    p.simplify(fix_winding=True, keep_starting_points=False, clockwise=True)
    return p


def _glyph_path(ds):
    """已經成形的字（外框＋洞，方向相反）→ 路徑，不重排方向。"""
    import pathops
    p = pathops.Path()
    p.fillType = pathops.FillType.WINDING
    for d in ds:
        p.moveTo(*d[0])
        for s in d[1:]:
            p.lineTo(*s[1]) if s[0] == "L" else p.quadTo(*s[1], *s[2])
        p.close()
    return p


def _op(a, b, minus):
    import pathops
    if a is None:
        return b
    return pathops.op(a, b, pathops.PathOp.DIFFERENCE if minus else pathops.PathOp.UNION,
                      fix_winding=True, keep_starting_points=False, clockwise=True)


def _unpath(p):
    """pathops.Path → 輪廓 list（TrueType：外框順時針）。"""
    if p is None:
        return []
    from pathops import PathVerb as V
    out, cur = [], None
    for verb, pts in p:
        if verb == V.MOVE:
            cur = [tuple(pts[0])]
        elif verb == V.LINE:
            cur.append(("L", tuple(pts[0])))
        elif verb == V.QUAD:
            cur.append(("Q", tuple(pts[0]), tuple(pts[1])))
        elif verb == V.CLOSE:
            if cur and len(cur) > 2:
                out.append(cur)
            cur = None
        else:
            raise ValueError(verb)
    return out


def _clean(d):
    """取整數、去掉重複點與共線點、丟掉碎屑。"""
    r = lambda p: (int(round(p[0])), int(round(p[1])))
    out = [r(d[0])]
    for s in d[1:]:
        e = r(s[-1])
        last = out[-1] if len(out) == 1 else out[-1][-1]
        if s[0] == "Q":
            c = r(s[1])
            if e == last:
                continue
            crs = abs((c[0] - last[0]) * (e[1] - last[1]) - (c[1] - last[1]) * (e[0] - last[0]))
            if crs < 1.0 * math.hypot(e[0] - last[0], e[1] - last[1]):
                out.append(("L", e))
            else:
                out.append(("Q", c, e))
        elif e != last:
            out.append(("L", e))
    if len(out) > 2 and out[-1][0] == "L" and out[-1][-1] == out[0]:
        out.pop()
    # 共線的直線點合併
    ch = True
    while ch and len(out) > 3:
        ch = False
        for i in range(1, len(out)):
            if out[i][0] != "L":
                continue
            nx = out[(i + 1) % len(out)]
            if i + 1 < len(out) and nx[0] != "L":
                continue
            a = out[i - 1][-1] if i > 1 else out[0]
            b = out[i][1]
            c = nx[1] if i + 1 < len(out) else out[0]
            crs = abs((b[0] - a[0]) * (c[1] - b[1]) - (b[1] - a[1]) * (c[0] - b[0]))
            dot = (b[0] - a[0]) * (c[0] - b[0]) + (b[1] - a[1]) * (c[1] - b[1])
            if crs <= .7 * math.hypot(c[0] - a[0], c[1] - a[1]) and dot > 0:
                out.pop(i)
                ch = True
                break
    return out if len(out) >= 3 and abs(area(out)) > 90 else None


def bounds(cons):
    P = np.array([p for d in cons for p in flatten(d)], float)
    return P[:, 0].min(), P[:, 1].min(), P[:, 0].max(), P[:, 1].max()


def _slittable(ch):
    """剖縫只切字母、數字和字母型的符號；標點、括號、運算符號不切。"""
    import unicodedata
    return bool(ch) and (unicodedata.category(ch)[0] in "LN" or ch in "&$£€¥₹₺₽₿¢§∂ƒ")


def evaluate(k: Kit):
    """把 Kit 裡的加、減、環依順序做完；剖縫最後切；黑板粗體的空心更後。"""
    cur, buf, sign = None, [], "+"

    def flush():
        nonlocal cur, buf
        if buf:
            cur = _op(cur, _path(buf), sign == "-") if not (cur is None and sign == "-") else cur
        buf = []
    late = []
    for s, d in k.ops:
        if s == "~":
            late.append(d)
            continue
        if s == "p":                                  # 縮小的字：先自己成形（含洞）再併入
            flush()
            cur = _op(cur, _glyph_path(d), False)
            continue
        if s == "o":
            flush()
            cur = _op(cur, _op(_path([d[0]]), _path([d[1]]), True), False)
            continue
        if s != sign:
            flush()
            sign = s
        buf.append(d)
    flush()
    if k.st.slit and k.slit_x != -999 and not k.bb and _slittable(getattr(k, "ch", "")):
        cons = _unpath(cur)
        x0, y0, x1, y1 = bounds(cons)
        x = k.slit_x if k.slit_x is not None else (x0 + x1) / 2
        s = k.st.slit / 2
        cur = _op(cur, _path([eng.rect(x - s, y0 - 9, x + s, y1 + 9)]), True)
    if k.slits and k.st.key == "base" and not k.bb:
        cur = _op(cur, _path([eng.rect(x - 12, a, x + 12, b) for x, a, b in k.slits]), True)
    if late:
        cur = _op(cur, _path(late), True)
    return cur


# ================================================================ 字距：量左右輪廓

DEPTH = 130


def profiles(cons, y0, y1, step=20):
    """每一條水平線上最左、最右的墨。沒有墨的地方是 nan。"""
    ys = np.arange(y0 + step / 2, y1, step)
    A, B = [], []
    for d in cons:
        P = np.array(flatten(d), float)
        A.append(P), B.append(np.roll(P, -1, axis=0))
    A, B = np.vstack(A), np.vstack(B)
    up = (A[:, 1][None] <= ys[:, None]) != (B[:, 1][None] <= ys[:, None])      # 每條水平線穿過哪些邊
    dy = B[:, 1] - A[:, 1]
    t = (ys[:, None] - A[:, 1][None]) / np.where(dy == 0, 1, dy)[None]
    x = A[:, 0][None] + t * (B[:, 0] - A[:, 0])[None]
    L = np.where(up, x, np.inf).min(axis=1)
    R = np.where(up, x, -np.inf).max(axis=1)
    L[~np.isfinite(L)], R[~np.isfinite(R)] = np.nan, np.nan
    return L, R


def _zone(ch, case, y0, y1):
    if case in "ud":
        return 0, CAP
    if case == "l":
        return 0, XH
    return max(y0, 0), max(min(y1, CAP), y0 + 60)


_CACHE = {}


def home():
    """(字型資料夾, 外框快取資料夾)。原版寫在 ../fonts、codes/_cache；收進別的套件（combkit）時沒有 ../fonts，改寫到使用者的 ~/.cache。"""
    here = Path(__file__).resolve().parent
    if (here.parent / "fonts").is_dir():
        return here.parent / "fonts", here / "_cache"
    d = Path.home() / ".cache" / f"trabeo_{VERSION}"
    return d, d / "_cache"


def _stamp():
    """程式碼的指紋：任何一個模組改了，外框快取就作廢。"""
    import hashlib
    h = hashlib.sha1()
    for p in sorted(Path(__file__).resolve().parent.glob("tb_*.py")) + [Path(__file__).resolve()]:
        h.update(p.read_bytes())
    return h.hexdigest()[:12]


def load_cache(key):
    """讀（沒有就算並存）一個樣式的全部外框，存在 home() 的快取資料夾。"""
    import pickle
    d = home()[1]
    p = d / f"{key}_{_stamp()}.pkl"
    if p.exists():
        _CACHE.update(pickle.loads(p.read_bytes()))
        return
    for ch in CHARSET:
        outline(ch, key)
    d.mkdir(parents=True, exist_ok=True)
    for old in d.glob(f"{key}_*.pkl"):
        old.unlink()
    p.write_bytes(pickle.dumps({k: v for k, v in _CACHE.items() if k[1] == key}))


def _raw(ch, key, bb=False):
    """未加附加記號的字：(路徑, Kit)。"""
    fn, case = G[ch]
    k = Kit(STYLES[key], case, bb)
    k.ch = ch
    fn(k)
    return evaluate(k), k


def outline(ch, key="base"):
    """字 → (輪廓 list〔已平移、右斜、取整數〕, 字寬)。"""
    if (ch, key) in _CACHE:
        return _CACHE[(ch, key)]
    st = STYLES[key]
    if ch in (" ", "\u00a0"):
        return [], int(st.space)
    if ch in G:
        path, k = _raw(ch, key)
        body = _unpath(path)
        cons = body
    else:
        body, cons, k = tb_marks.compose(ch, key, _raw, _unpath, _op, _path)
    res = _finish(ch, body, cons, k, st)
    _CACHE[(ch, key)] = res
    return res


def upright(ch):
    """右斜的樣式裡保持直立的字：箭頭（↑ 斜了會像 ↗）。"""
    return 0x2190 <= ord(ch) <= 0x21FF or 0x27F0 <= ord(ch) <= 0x27FF


def _finish(ch, body, cons, k, st):
    x0, y0, x1, y1 = bounds(body)
    z0, z1 = _zone(ch, k.case, y0, y1)
    L, R = profiles(body, z0, z1)
    dl = np.minimum(np.where(np.isnan(L), DEPTH, L - x0), DEPTH)
    dr = np.minimum(np.where(np.isnan(R), DEPTH, x1 - R), DEPTH)
    # 出頭的樑端算「襯線」：深度平均乘 0.6 還回來
    lsb = k.lsb if k.lsb is not None else max(6, st.sb - .45 * dl.mean())
    rsb = k.rsb if k.rsb is not None else max(6, st.sb - .45 * dr.mean())
    adv = lsb + (x1 - x0) + rsb
    if k.case == "d" and ch in "0123456789":      # 數字等寬
        W = k.W(540) + 2 * st.sb
        lsb += (W - adv) / 2
        adv = W
    if k.adv is not None:
        lsb += (k.adv - adv) / 2
        adv = k.adv
    dx = lsb - x0
    sh = 0 if upright(ch) else st.shear
    sy = 200 if sh else 0                          # 右斜以 y=200 為軸，字寬不變
    out = []
    for d in cons:
        d = tmap(d, lambda x, y: (x + dx + sh * (y - sy), y))
        d = _clean(d)
        if d:
            out.append(d)
    k.dx = dx
    return out, int(round(adv))


# ================================================================ 字型檔

ASCENT, DESCENT = 960, -300
COMBINING = {**tb_marks.ABOVE, **tb_marks.BELOW}
ALTS = ["bolt", "step", "leaf", "star", "split", "line"]        # → ss01 … ss06
SSNAME = {"bolt": "Bolt", "step": "Step", "leaf": "Leaf", "star": "Star", "split": "Split", "line": "Line"}


def gname(ch):
    if ch == " ":
        return "space"
    c = ord(ch)
    return "uni%04X" % c if c < 0x10000 else "u%05X" % c


def mark_outline(cp, key):
    """組合用記號：原點就是錨點，字寬 0。"""
    st = STYLES[key]
    k = tb_marks.mark_kit(key, COMBINING[cp])
    sh = st.shear
    out = [_clean(tmap(d, lambda x, y: (x + sh * y, y))) for d in _unpath(evaluate(k))]
    return [d for d in out if d]


def base_anchor(ch, key):
    """字母的上、下錨點（已含字距平移與右斜）。"""
    path, k = _raw(ch, key)
    body = _unpath(path)
    _finish(ch, body, body, k, STYLES[key])
    an = tb_marks.anchors(sys.modules[__name__], ch, k, body)
    sh = STYLES[key].shear
    f = lambda x, y: (int(round(x + k.dx + sh * (y - (200 if sh else 0)))), int(round(y)))
    return f(an["top"][0], an["top"][1] + tb_marks.GAP), f(an["bot"][0], 0)


def _letters():
    import unicodedata
    return [c for c in CHARSET if unicodedata.category(c) in ("Lu", "Ll") and ord(c) < 0x2000 and not 0x1D00 <= ord(c) < 0x1E00]


def kerning(key):
    """量每一對字之間的白，太空的拉近、快碰到的推開。回傳 {(左, 右): 值}（只留 |值| ≥ 10）。"""
    chars = _letters() + list("0123456789.,:;'\"-()[]/!?") + list("\u2018\u2019\u201c\u201d\u2013\u2014\u00ab\u00bb\u2039\u203a")
    ys = (-240, 940)
    PL, PR, low = [], [], []
    for ch in chars:
        cons, adv = outline(ch, key)
        L, R = profiles(cons, *ys)
        PL.append(L), PR.append(adv - R)
        low.append(ch.islower() and not ch in "bdfhklt")
    PL, PR = np.array(PL), np.array(PR)
    rows = np.arange(ys[0] + 10, ys[1], 20)
    CAPG = 265.0

    def blur(P):
        Q = np.where(np.isnan(P), 1e4, P)
        o = Q.copy()
        for s in (1, 2):
            o[:, s:] = np.minimum(o[:, s:], Q[:, :-s])
            o[:, :-s] = np.minimum(o[:, :-s], Q[:, s:])
        return o
    BL = blur(PL)
    QL, QR = np.where(np.isnan(PL), 1e4, PL), np.where(np.isnan(PR), 1e4, PR)
    g0 = 2 * STYLES[key].sb
    zl, zu = (rows > 0) & (rows < XH), (rows > 0) & (rows < CAP)
    low = np.array(low)
    isd = np.array([c.isdigit() for c in chars])
    out = {}
    iH, in_ = chars.index("H"), chars.index("n")         # 以 HH、nn 的白為準：這兩對的字距是 0
    gu = np.minimum(QR[iH] + QL[iH], CAPG)[zu].mean()
    gl = np.minimum(QR[in_] + QL[in_], CAPG)[zl].mean()
    for i, a in enumerate(chars):
        gap = np.minimum(QR[i][None] + QL, CAPG)
        dmin = (QR[i][None] + BL).min(axis=1)
        m = np.where(low | low[i], gap[:, zl].mean(1), gap[:, zu].mean(1))
        v = np.clip(.62 * (np.where(low | low[i], gl, gu) - m), -110, 0)
        floor = .72 * g0 if key == "line" else .56 * g0
        v = np.where(dmin + v < floor, np.clip(floor - dmin, None, 60), v)
        v[isd & isd[i]] = 0
        for j in np.nonzero(np.abs(v) >= 10)[0]:
            out[(a, chars[j])] = int(round(v[j] / 2) * 2)
    return out


def _feature_text(key, order_set, alts):
    """OpenType 特性（fea 語法）：ccmp、kern、mark、ss01–ss06。"""
    from collections import defaultdict
    kern = kerning(key)
    rows, cols = defaultdict(dict), defaultdict(dict)
    for (a, b), v in kern.items():
        rows[a][b] = v
        cols[b][a] = v
    lc, rc = defaultdict(list), defaultdict(list)
    for a, d in rows.items():
        lc[tuple(sorted(d.items()))].append(a)
    for b, d in cols.items():
        rc[tuple(sorted(d.items()))].append(b)
    t = ["languagesystem DFLT dflt;", "languagesystem latn dflt;", "languagesystem grek dflt;", "languagesystem math dflt;"]
    above = [gname(c) for c in tb_marks.ABOVE]
    t.append(f"@ABOVE = [{' '.join(above)}];")
    t.append("feature ccmp { sub uni0069' @ABOVE by uni0131; sub uni006A' @ABOVE by uni0237; } ccmp;")
    for i, k in enumerate(ALTS if alts else [], 1):
        t.append(f"feature ss{i:02d} {{ featureNames {{ name \"{SSNAME[k]}\"; }};")
        t += [f"  sub {gname(c)} by {gname(c)}.ss{i:02d};" for c in CHARSET]
        t.append(f"}} ss{i:02d};")
    LN = {a: f"@L{i}" for i, (d, a_) in enumerate(lc.items()) for a in a_}
    RN = {b: f"@R{i}" for i, (d, b_) in enumerate(rc.items()) for b in b_}
    for i, a_ in enumerate(lc.values()):
        t.append(f"@L{i} = [{' '.join(map(gname, a_))}];")
    for i, b_ in enumerate(rc.values()):
        t.append(f"@R{i} = [{' '.join(map(gname, b_))}];")
    t.append("feature kern {")
    done = set()
    for (a, b), v in kern.items():
        q = (LN[a], RN[b])
        if q not in done:
            done.add(q)
            t.append(f"  pos {q[0]} {q[1]} {v};")
    t.append("} kern;")
    for c in tb_marks.ABOVE:
        t.append(f"markClass {gname(c)} <anchor 0 0> @TOP;")
    for c in tb_marks.BELOW:
        t.append(f"markClass {gname(c)} <anchor 0 0> @BOT;")
    t.append("feature mark {")
    import unicodedata
    for c in _letters():
        if c in G and len(unicodedata.normalize("NFD", c)) == 1:
            (x, y), (u, v) = base_anchor(c, key)
            t.append(f"  pos base {gname(c)} <anchor {x} {y}> mark @TOP <anchor {u} {v}> mark @BOT;")
    t.append("} mark;")
    t.append("table GDEF { GlyphClassDef , , [%s], ; } GDEF;" % " ".join(gname(c) for c in COMBINING))
    return "\n".join(t), kern


def _tt(cons):
    from fontTools.pens.ttGlyphPen import TTGlyphPen
    pen = TTGlyphPen(None)
    for d in cons:
        pen.moveTo(d[0])
        for s in d[1:]:
            pen.lineTo(s[1]) if s[0] == "L" else pen.qCurveTo(s[1], s[2])
        pen.closePath()
    return pen.glyph()


def _cff(cons, adv):
    from fontTools.pens.t2CharStringPen import T2CharStringPen
    pen = T2CharStringPen(adv, None)
    for d in cons:
        d = reverse(d)                                    # PostScript 慣例：外框逆時針
        pen.moveTo(d[0])
        p = d[0]
        for s in d[1:]:
            if s[0] == "L":
                pen.lineTo(s[1])
            else:
                c, e = s[1], s[2]
                pen.curveTo((p[0] + (c[0] - p[0]) * 2 / 3, p[1] + (c[1] - p[1]) * 2 / 3),
                            (e[0] + (c[0] - e[0]) * 2 / 3, e[1] + (c[1] - e[1]) * 2 / 3), e)
            p = s[-1]
        pen.closePath()
    return pen.getCharString()


def _now():
    from fontTools.misc.timeTools import timestampNow
    return timestampNow()


def font_path(key, folder=None, ext="ttf"):
    folder = Path(folder) if folder else home()[0]
    return folder / f"{STYLES[key].family.replace(' ', '')}-Regular.{ext}"


def build_font(key, folder=None, exts=("ttf", "otf", "woff2")):
    """寫出一個字族的字型檔。主樣式另外含六組替換字 ss01–ss06。"""
    from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
    from fontTools.fontBuilder import FontBuilder
    from fontTools.ttLib import newTable
    st = STYLES[key]
    shapes = {".notdef": ([[(60, 0), ("L", (60, 700)), ("L", (500, 700)), ("L", (500, 0))],
                           [(130, 70), ("L", (430, 70)), ("L", (430, 630)), ("L", (130, 630))]], 560), "space": ([], int(st.space))}
    cmap = {32: "space", 0xA0: "space"}
    for ch in CHARSET:
        shapes[gname(ch)] = outline(ch, key)
        cmap[ord(ch)] = gname(ch)
    cmap[0xAD] = gname("-")
    for c in COMBINING:
        shapes[gname(c)] = (mark_outline(c, key), 0)
        cmap[ord(c)] = gname(c)
    if key == "base":
        for i, k in enumerate(ALTS, 1):
            for ch in CHARSET:
                shapes[f"{gname(ch)}.ss{i:02d}"] = outline(ch, k)
    order = list(shapes)
    fea, kern = _feature_text(key, order, key == "base")
    ps = st.family.replace(" ", "") + "-Regular"
    names = {"familyName": st.family, "styleName": "Regular", "uniqueFontIdentifier": f"{ps};{VERSION}",
             "fullName": f"{st.family} Regular", "psName": ps, "version": f"Version {VERSION}",
             "designer": "Trabeo type project", "description": "Trabeo: post-and-beam display typeface family with Latin, Greek and mathematics.",
             "copyright": "Copyright 2026 The Trabeo Project Authors (https://github.com/newton313313/trabeo)",
             "licenseDescription": "This Font Software is licensed under the SIL Open Font License, Version 1.1. "
                                   "This license is available with a FAQ at: https://openfontlicense.org",
             "licenseInfoURL": "https://openfontlicense.org"}
    bs = [bounds(c) for c, _ in shapes.values() if c]
    ymin, ymax = min(b[1] for b in bs), max(b[3] for b in bs)
    done = []
    for flavour in ("ttf", "otf"):
        if flavour == "otf" and "otf" not in exts:
            continue
        fb = FontBuilder(1000, isTTF=flavour == "ttf")
        fb.setupGlyphOrder(order)
        fb.setupCharacterMap(cmap)
        lsb = {n: (int(bounds(c)[0]) if c else 0) for n, (c, _) in shapes.items()}
        if flavour == "ttf":
            fb.setupGlyf({n: _tt(c) for n, (c, _) in shapes.items()})
        else:
            fb.setupCFF(ps, {"FullName": st.family, "FamilyName": st.family, "Weight": "Regular", "version": VERSION},
                        {n: _cff(c, a) for n, (c, a) in shapes.items()}, {})
        if flavour == "ttf":
            for n in order:
                g = fb.font["glyf"][n]
                g.recalcBounds(fb.font["glyf"])
                lsb[n] = getattr(g, "xMin", 0) if g.numberOfContours else 0
        fb.setupHorizontalMetrics({n: (int(a), lsb[n]) for n, (c, a) in shapes.items()})
        fb.setupHorizontalHeader(ascent=ASCENT, descent=DESCENT)
        fb.setupNameTable(names)
        fb.setupOS2(sTypoAscender=ASCENT, sTypoDescender=DESCENT, sTypoLineGap=0, usWinAscent=int(max(ASCENT, math.ceil(ymax))),
                    usWinDescent=int(max(-DESCENT, math.ceil(-ymin))), sxHeight=XH, sCapHeight=CAP, achVendID="NONE", fsType=0,
                    fsSelection=(1 << 6) | (1 << 7), version=4, usWeightClass=400, xAvgCharWidth=560,
                    ulCodePageRange1=1 | 2 | 8 | 16 | 128)                  # 1252、1250、1253、1254、1257
        fb.font["OS/2"].recalcUnicodeRanges(fb.font)
        fb.setupPost(underlinePosition=-150, underlineThickness=int(st.h * .6), keepGlyphNames=flavour == "otf")
        fb.setupHead(unitsPerEm=1000, created=_now(), modified=_now())
        fb.font["head"].fontRevision = float(VERSION)
        addOpenTypeFeaturesFromString(fb.font, fea)
        if flavour == "ttf":
            asc = [(a, b, v) for (a, b), v in kern.items() if ord(a) < 128 and ord(b) < 128]
            from fontTools.ttLib.tables._k_e_r_n import KernTable_format_0
            t = newTable("kern")                                  # 舊式 kern 表：Pillow 基本排版用（只放 ASCII）
            t.version = 0
            s = KernTable_format_0()
            s.version, s.coverage, s.apple = 0, 1, False
            s.tupleIndex = None
            s.kernTable = {(gname(a), gname(b)): v for a, b, v in asc}
            t.kernTables = [s]
            fb.font["kern"] = t
            gasp = newTable("gasp")
            gasp.version, gasp.gaspRange = 1, {0xFFFF: 0x000A}
            fb.font["gasp"] = gasp
        p = font_path(key, folder, flavour)
        p.parent.mkdir(parents=True, exist_ok=True)
        fb.save(str(p))
        done.append(p)
        if flavour == "ttf" and "woff2" in exts:
            from fontTools.ttLib import TTFont
            f = TTFont(str(p))
            f.flavor = "woff2"
            f.save(str(font_path(key, folder, "woff2")))
            done.append(font_path(key, folder, "woff2"))
    return done


def register(*keys, folder=None, force=False):
    """讓本程序的 Pango（ManimGL 的 Text）看得到字型，不必先安裝到 Windows；回傳 {鍵: 字族名稱}。
    register("base", "line") 只登記需要的款式；不給就是七款全部。
    manimpango 每多登記一個字型，每一段「新的」文字就多花約 3 秒（算過的會存進 ManimGL 的快取），所以用幾款就登記幾款。
    已經安裝到 Windows 的款式不用登記，直接略過；剛重建、還沒重新安裝時用 force=True 強迫用檔案。"""
    import manimpango
    out = {}
    have = () if force else set(manimpango.list_fonts())
    for k in keys or STYLES:
        out[k] = STYLES[k].family
        if out[k] in have:
            continue
        p = font_path(k, folder)
        if not p.exists():
            build_font(k, folder, ("ttf",))
        manimpango.register_font(str(p))
    return out


def check(keys=None):
    """外框層級的自我測試。"""
    n = 0
    for key in keys or STYLES:
        for ch in CHARSET:
            cons, adv = outline(ch, key)
            assert cons, (key, ch)
            assert 40 <= adv <= 1500, (key, ch, adv)
            x0, y0, x1, y1 = bounds(cons)
            assert y0 >= DESCENT - 40 and y1 <= ASCENT + 60, (key, ch, y0, y1)
            assert any(area(d) < 0 for d in cons), (key, ch, "沒有順時針外框")
            n += 1
        for ch in "HEITZLnmuhxz":                                 # 站在基線上
            assert abs(bounds(outline(ch, key)[0])[1]) < 2 + STYLES[key].over, (key, ch)
        assert len({outline(c, key)[1] for c in "0123456789"}) == 1, (key, "數字不等寬")
    print(f"外框檢查通過：{n} 個字形")


if __name__ == "__main__":
    check()
