# -*- coding: utf-8 -*-
"""Trabeo 字型引擎：幾何小積木、七種樣式、畫筆 Kit。

字形函數只說「這裡一根樑、那裡一根柱、這裡轉角、那裡一撇」（語意筆畫），
每種樣式自己決定樑端怎麼切、柱身怎麼折、撇怎麼甩，所以同一套骨架能長出七種手法。

座標：1000 單位一個 em，y 向上。外框一律由直線與二次曲線組成（TrueType 原生，OTF 時無損升成三次）。
"""
from __future__ import annotations

import math
from dataclasses import dataclass

CAP, XH, ASC, DSC = 700, 520, 740, -200
AXIS = 345                                   # 數學符號的軸線


# ================================================================ 樣式

@dataclass(frozen=True)
class Style:
    key: str
    family: str
    zh: str
    W: float            # 大寫柱寬
    H: float            # 大寫樑厚
    w: float            # 小寫柱寬
    h: float            # 小寫樑厚
    e: float            # 樑伸出柱外多少（出頭）
    R: float            # 大轉角的內半徑
    r: float            # 小轉角的外半徑
    cond: float = 1.0   # 寬度倍數
    shear: float = 0.0  # 整體右斜（tan）
    over: float = 0.0   # 轉角處兩筆互相穿出多少（格線）
    slit: float = 0.0   # 中縫寬
    space: float = 250
    sb: float = 50      # 直柱旁的字距
    tag: str = ""       # OpenType 樣式組


STYLES = {s.key: s for s in [
    Style("base", "Trabeo", "方筆", 156, 136, 142, 116, 42, 52, 40, sb=62),
    Style("bolt", "Trabeo Bolt", "閃電", 140, 118, 126, 102, 34, 0, 0, shear=.22, sb=62, tag="ss01"),
    Style("step", "Trabeo Step", "階梯", 176, 96, 156, 82, 40, 0, 0, cond=1.03, sb=64, tag="ss02"),
    Style("leaf", "Trabeo Leaf", "飄葉", 142, 112, 130, 100, 26, 84, 60, sb=58, tag="ss03"),
    Style("star", "Trabeo Star", "星焰", 104, 96, 96, 86, 34, 60, 44, cond=.88, space=220, sb=58, tag="ss04"),
    Style("split", "Trabeo Split", "剖縫", 176, 118, 162, 102, 30, 66, 50, cond=1.07, slit=26, sb=60, tag="ss05"),
    Style("line", "Trabeo Line", "格線", 66, 66, 62, 62, 46, 0, 0, over=44, sb=66, tag="ss06"),
]}


# ================================================================ 輪廓：[(x, y), ("L", p) | ("Q", c, p), ...]

class C:
    """輪廓小工具：m 起點、l 直線、q 二次曲線、c 三次曲線（拆成二次）、arc 橢圓弧。"""

    def __init__(self, x, y):
        self.d = [(float(x), float(y))]

    @property
    def p(self):
        return self.d[-1] if len(self.d) == 1 else self.d[-1][-1]

    def l(self, *xy):
        for i in range(0, len(xy), 2):
            self.d.append(("L", (float(xy[i]), float(xy[i + 1]))))
        return self

    def q(self, cx, cy, x, y):
        self.d.append(("Q", (float(cx), float(cy)), (float(x), float(y))))
        return self

    def c(self, x1, y1, x2, y2, x3, y3, n=4):
        P = [self.p, (x1, y1), (x2, y2), (x3, y3)]
        for i in range(n):
            a, b = i / n, (i + 1) / n
            pa, pb = _cub(P, a), _cub(P, b)
            da, db = _dcub(P, a), _dcub(P, b)
            k = (b - a) / 2                              # 二次控制點 ≈ 端點沿切線走半段，兩邊取平均
            cx = (pa[0] + da[0] * k / 1 + pb[0] - db[0] * k / 1) / 2
            cy = (pa[1] + da[1] * k / 1 + pb[1] - db[1] * k / 1) / 2
            self.q(cx, cy, *pb)
        return self

    def arc(self, cx, cy, rx, ry, a0, a1):
        """從目前點（應等於 a0 處）畫到 a1（度）。"""
        n = max(1, math.ceil(abs(a1 - a0) / 45 - 1e-9))
        da = math.radians((a1 - a0) / n)
        k = 1 / math.cos(da / 2)
        t = math.radians(a0)
        for _ in range(n):
            m = t + da / 2
            t += da
            self.q(cx + rx * k * math.cos(m), cy + ry * k * math.sin(m), cx + rx * math.cos(t), cy + ry * math.sin(t))
        return self


def _cub(P, t):
    u = 1 - t
    return tuple(u ** 3 * P[0][i] + 3 * u * u * t * P[1][i] + 3 * u * t * t * P[2][i] + t ** 3 * P[3][i] for i in (0, 1))


def _dcub(P, t):
    u = 1 - t
    return tuple(3 * (u * u * (P[1][i] - P[0][i]) + 2 * u * t * (P[2][i] - P[1][i]) + t * t * (P[3][i] - P[2][i]))
                 for i in (0, 1))


def poly(*xy):
    return C(xy[0], xy[1]).l(*xy[2:]).d


def rect(x0, y0, x1, y1):
    return poly(x0, y0, x1, y0, x1, y1, x0, y1)


def ellipse(cx, cy, rx, ry=None):
    ry = rx if ry is None else ry
    return C(cx + rx, cy).arc(cx, cy, rx, ry, 0, 360).d


def star(cx, cy, r, inner=.42, n=5, rot=90):
    pts = []
    for i in range(2 * n):
        a = math.radians(rot + 180 * i / n)
        k = r if i % 2 == 0 else r * inner
        pts += [cx + k * math.cos(a), cy + k * math.sin(a)]
    return poly(*pts)


def tmap(d, f):
    """對整個輪廓套座標變換 f(x, y) → (x, y)（仿射才能保持曲線正確）。"""
    return [f(*d[0])] + [(s[0],) + tuple(f(*p) for p in s[1:]) for s in d[1:]]


def reverse(d):
    pts, segs = [d[0]], []
    for s in d[1:]:
        segs.append(s)
        pts.append(s[-1])
    out = [pts[-1]]
    for i in range(len(segs) - 1, -1, -1):
        out.append(("L", pts[i]) if segs[i][0] == "L" else ("Q", segs[i][1], pts[i]))
    return out


def flatten(d, n=8):
    out = [d[0]]
    for s in d[1:]:
        if s[0] == "L":
            out.append(s[1])
        else:
            a, c, b = out[-1], s[1], s[2]
            for i in range(1, n + 1):
                t = i / n
                u = 1 - t
                out.append((u * u * a[0] + 2 * u * t * c[0] + t * t * b[0], u * u * a[1] + 2 * u * t * c[1] + t * t * b[1]))
    return out


def area(d):
    p = flatten(d)
    return .5 * sum(p[i - 1][0] * p[i][1] - p[i][0] * p[i - 1][1] for i in range(len(p)))


def ribbon(P, width, n=6, cap0=None, cap1=None):
    """沿三次曲線 P 的變寬筆畫；width(t) 是該處全寬。
    兩側各取 n + 1 個偏移點，用通過這些點的平滑三次曲線（Catmull–Rom，切線連續）連起來。"""
    L, R = [], []
    for i in range(n + 1):
        t = i / n
        p, d = _cub(P, t), _dcub(P, min(max(t, 1e-3), 1 - 1e-3))
        m = math.hypot(*d) or 1
        nx, ny, w = -d[1] / m, d[0] / m, width(t) / 2
        L.append((p[0] + nx * w, p[1] + ny * w)), R.append((p[0] - nx * w, p[1] - ny * w))

    def smooth(c, Q):
        ds = [max(1e-6, math.hypot(b[0] - a[0], b[1] - a[1])) for a, b in zip(Q, Q[1:])]
        T = [[0, 0] for _ in Q]                  # 對弧長的切向量
        for i in range(1, len(Q) - 1):
            a, b = ds[i - 1], ds[i]
            for q in (0, 1):
                T[i][q] = ((Q[i][q] - Q[i - 1][q]) / a * b + (Q[i + 1][q] - Q[i][q]) / b * a) / (a + b)
        for q in (0, 1):
            T[0][q] = 2 * (Q[1][q] - Q[0][q]) / ds[0] - T[1][q]
            T[-1][q] = 2 * (Q[-1][q] - Q[-2][q]) / ds[-1] - T[-2][q]
        for i, e in enumerate(ds):
            a, b = Q[i], Q[i + 1]
            c.c(a[0] + T[i][0] * e / 3, a[1] + T[i][1] * e / 3, b[0] - T[i + 1][0] * e / 3, b[1] - T[i + 1][1] * e / 3, *b, n=2)
    c = C(*L[0])
    smooth(c, L)
    c.l(*R[-1])
    smooth(c, R[::-1])
    return c.d


# ================================================================ 畫筆

class Kit:
    """一個字的畫布。case：u 大寫、l 小寫、d 數字、m 運算符號。"""

    def __init__(self, st: Style, case="u", bb=False):
        self.st, self.case, self.bb = st, case, bb
        self.ops = []                            # [("+", 輪廓) | ("-", 輪廓)]，照順序做
        self.slit_x = None
        self.anchor = {}                         # 附加記號的錨點覆寫
        self.lsb = self.rsb = None               # 左右字距覆寫
        self.term = "flat"                       # 主樣式的自由端：flat 平、block 階梯方塊、fan 扇形下彎
        self.slits = []                          # 主樣式裡個別字母的中縫 [(x, y0, y1)]
        self.adv = None                          # 固定字寬
        self.setcase(case)

    def setcase(self, case):
        st = self.st
        if case in "u":
            self.w, self.h, self.Ht = st.W, st.H, CAP
        elif case == "d":
            self.w, self.h, self.Ht = st.W * .97, st.H * .97, CAP
        elif case == "l":
            self.w, self.h, self.Ht = st.w, st.h, XH
        else:
            k = .8 if st.key not in ("line", "star") else 1.0
            self.w, self.h, self.Ht = st.h * k, st.h * k, XH
        self.T, self.B = self.Ht - self.h / 2, self.h / 2
        self.M = (self.T + self.B) / 2
        self.AT = ASC - self.h / 2               # 上伸部的樑
        self.D = DSC + self.h / 2                # 下伸部的樑
        self.e = st.e

    def fw(self, f):
        """柱寬的 f 倍；細線樣式設下限，免得小零件細到看不見。"""
        return max(self.w * f, {"line": 54, "star": 50}.get(self.st.key, 0))

    def fh(self, f):
        return max(self.h * f, {"line": 54, "star": 50}.get(self.st.key, 0))

    def W(self, x):
        return x * self.st.cond

    # -------------------------------------------------------- 基本
    def add(self, *ds):
        for d in ds:
            self.ops.append(("+", d))

    def cut(self, *ds):
        for d in ds:
            self.ops.append(("-", d))

    # -------------------------------------------------------- 樑
    def beam(self, x0, x1, y, l="f", r="f", h=None, row=None):
        """橫筆，x0–x1 是外緣，y 是中心。端點：f 自由端（依樣式處理）、e 出頭短端、j 接在柱裡。"""
        st = self.st
        h = self.h if h is None else h
        a, b = y - h / 2, y + h / 2
        if row is None:
            row = "t" if y > self.M + 60 else "b" if y < self.M - 60 else "m"
        k = st.key
        big = x1 - x0 > 2.0 * h
        if k == "base" and not (self.term == "fan" and row == "t" and big and "f" in l + r):
            s = 9
            sl, sr = (0 if l == "j" else s), (0 if r == "j" else s)
            self.add(poly(x0, a, x1 - sr, a, x1, b, x0 + sl, b))
            if self.term == "block" and big and row != "m":
                q, dr = .44 * self.w, .46 * h
                for ok, xe, sd in ((r == "f", x1, 1), (l == "f", x0, -1)):
                    if ok:                       # 牛皮紙那格的方塊：樑端多出一階
                        if row == "t":
                            self.add(poly(xe - sd * q, a - dr, xe - (9 if sd > 0 else 0), a - dr, xe - (5 if sd > 0 else 0), b - 1, xe - sd * q, b - 1))
                        else:
                            self.add(poly(xe - sd * q, b + dr, xe + (0 if sd > 0 else 9), b + dr, xe - (5 if sd > 0 else 0), a + 1, xe - sd * q, a + 1))
            return
        if k == "split" and (l != "f" and r != "f"):
            self.add(rect(x0, a, x1, b))
            return
        if k == "bolt":
            sl = 0 if l == "j" else (30 if l == "f" else 14)
            sr = 0 if r == "j" else (34 if r == "f" else 14)
            c = [x0 - sl, a, x1 - sr, a]
            if r == "f" and big:                 # 右端：上尖＋一個小鋸齒
                c += [x1 - sr + 26, y - 2, x1 - sr + 4, y + 6, x1 + 22, b]
            else:
                c += [x1 + sr * .5, b]
            if l == "f" and big:                 # 左端：下尖＋小鋸齒
                c += [x0 + sl, b, x0 + sl - 24, y + 2, x0 + sl - 4, y - 6]
            else:
                c += [x0 + sl, b]
            self.add(poly(*c))
            return
        if k == "step":
            self.add(rect(x0, a, x1, b))
            q = .62 * self.w
            dr = .42 * h
            if r == "f" and big:
                self.add(rect(x1 - q, a - dr, x1, b) if row != "b" else rect(x1 - q, a, x1, b + dr))
            if l == "f" and big:
                self.add(rect(x0, a - dr, x0 + q, b) if row == "t" and r == "j" else rect(x0, a, x0 + q, b + dr))
            return
        if k == "leaf":
            c0, c1 = x0, x1
            if l == "f" and big:
                rr = h * .68
                self.add(ellipse(x0 + rr, y, rr))
                c0 = x0 + rr
            if r == "f" and big:                 # 右端：葉尖向上飄
                t = min(1.3 * h, .6 * (x1 - x0))
                c = C(c0, a).l(x1 - t, a).c(x1 - t * .45, a, x1 - t * .2, a + h * .5, x1 + 8, b + h * .34)
                c.c(x1 - t * .35, b + h * .22, x1 - t * .6, b, x1 - t, b)
                self.add(c.l(c0, b).d)
            elif r == "e" or l == "e":
                s = .5 * h
                c = C(x0 + (s if l == "e" else 0), a)
                if r == "e":
                    c.l(x1 - s, a).arc(x1 - s, y, s, s, -90, 90)
                else:
                    c.l(x1, a, x1, b)
                if l == "e":
                    c.l(x0 + s, b).arc(x0 + s, y, s, s, 90, 270)
                else:
                    c.l(x0, b)
                self.add(c.d)
            else:
                self.add(rect(c0, a, x1, b))
            return
        if k == "star":
            c0, c1 = x0, x1
            t = min(.95 * h, .4 * (x1 - x0))
            up = 1 if row == "b" else -1
            ln = h * .78
            for side, ok in ((1, r == "f" and big), (-1, l == "f" and big)):
                if not ok:
                    continue
                xe = x1 if side == 1 else x0

                def X(v):
                    return xe - side * v
                hi, lo = (b, a) if up == 1 else (a, b)      # hi：角長出去的那一側
                c = C(X(t), lo).c(X(t * .4), lo, X(0), lo + up * h * .25, X(-10), hi + up * ln)
                c.c(X(t * .28), hi + up * ln * .35, X(t * .6), hi, X(t), hi)
                self.add(c.d)
                if side == 1:
                    c1 = x1 - t + 1
                else:
                    c0 = x0 + t - 1
            self.add(rect(c0, a, c1, b))
            return
        if k in ("split", "base"):               # 自由端向下彎成扇形弧筆
            c0, c1 = x0, x1
            R = h + 34
            for side, ok in ((1, r == "f" and big), (-1, l == "f" and big)):
                if not ok:
                    continue
                xe = x1 if side == 1 else x0
                if row == "b":                   # 底樑不彎，斜切
                    c = poly(xe - side * 60, a, xe - side * 0, a, xe - side * 26, b, xe - side * 60, b)
                    self.add(c)
                    xx = xe - side * 59
                else:
                    cx, cy = xe - side * R, b - R
                    a0, a1 = (90, 8) if side == 1 else (90, 172)
                    ri = R - h
                    co = C(cx, b).arc(cx, cy, R, R, a0, a1)
                    t = math.radians(a1)
                    co.l(cx + ri * math.cos(t) - side * 6, cy + ri * math.sin(t) - 4)
                    co.arc(cx, cy, ri, ri, a1, a0)
                    self.add(co.d)
                    xx = cx + side
                if side == 1:
                    c1 = xx
                else:
                    c0 = xx
            self.add(rect(c0, a, c1, b))
            return
        self.add(rect(x0, a, x1, b))             # line

    # -------------------------------------------------------- 柱
    def kinks(self, y0, y1):
        """柱身在哪些高度折一下：各樑之間的白縫中央。"""
        if self.Ht == CAP and y1 <= CAP + 80:
            ys = [(self.B + self.M) / 2, (self.M + self.T) / 2]
        else:
            ys = [(self.D + self.B) / 2, (self.B + self.M) / 2, (self.M + self.T) / 2, (self.T + self.AT) / 2 + 20]
        g = 62
        return [y for y in ys if y0 + g < y < y1 - g]

    def post(self, x, y0, y1, t="f", b="f", w=None, main=False, bulge=0):
        """直筆，x 是中心，y0–y1 是外緣。main 是主柱（剖縫、黑板粗體的空心開在這裡）。bulge=±1：星焰樣式裡向外鼓。"""
        st = self.st
        k = st.key
        w = self.w if w is None else w
        if main and not self.bb:
            self.slit_x = x if self.slit_x is None else self.slit_x
        if main and self.bb:
            wall = w * .3 if w > 100 else 50
            wb = 2 * wall + 54
            x += (wb - w) / 2 * (self.bb if self.bb in (1, -1) else 1)
            self._post(x, y0, y1, t, b, wb, 0)
            m = min(self.h * .5, 60)
            self.late(rect(x - 27, y0 + m, x + 27, y1 - m))
            return
        self._post(x, y0, y1, t, b, w, bulge)

    def late(self, d):
        """最後才挖的洞（黑板粗體的空心）。"""
        self.ops.append(("~", d))

    def _post(self, x, y0, y1, t, b, w, bulge):
        k = self.st.key
        L, R = x - w / 2, x + w / 2
        tall = y1 - y0 > 1.3 * w
        if k == "base":
            s = 36 if t == "f" else 0            # 柱頭斜切：左低右高
            self.add(poly(L, y0, R, y0, R, y1, L, y1 - s))
        elif k == "bolt":
            st_ = 44 if t == "f" else 0
            sb = 44 if b == "f" else 0
            ks = self.kinks(y0, y1)
            d, v = 13, 15
            sg = 1 if len(ks) % 2 else -1
            le, ri = [], []
            off = sg * d if ks else 0
            pr, pl = [(R + (0 if b != "f" else off), y0 + sb * .9)], [(L + (0 if b != "f" else off), y0)]
            cur = -d if ks else 0
            c0 = 0 if b == "x" else cur
            pl, pr = [(L + c0, y0)], [(R + c0, y0 + sb)]
            for y in ks:
                pl += [(L + cur, y - v), (L - cur, y + v)]
                pr += [(R + cur, y - v), (R - cur, y + v)]
                cur = -cur
            cur = 0 if t == "x" else cur
            pl.append((L + cur, y1 - st_))
            pr.append((R + cur, y1))
            pts = pl + pr[::-1]
            self.add(poly(*[c for p in pts for c in p]))
        elif k == "step":
            ks = self.kinks(y0, y1)
            cur = 1
            ys = [y0] + ks + [y1]
            for i in range(len(ys) - 1):         # 粗塊、細塊交替，左右錯開
                a, b_ = ys[i], ys[i + 1]
                if not ks or (i == 0 and b == "x") or (i == len(ys) - 2 and t == "x"):   # 接切角的那一塊用全寬
                    self.add(rect(L, a, R, b_))
                elif (len(ys) - 2 - i) % 2 == 0:
                    self.add(rect(L, a, R - .17 * w, b_))
                else:
                    self.add(rect(L + .17 * w, a, R, b_))
        elif k == "leaf":
            if t == "f" and tall:                # 柱頭是一片斜葉的切口
                c = C(L, y0)
                if b == "f":
                    c.l(R, y0)
                else:
                    c.l(R, y0)
                c.l(R, y1 - 20).c(R, y1 + 10, R - w * .25, y1 + 6, R - w * .45, y1 - 12)
                c.c(L + w * .3, y1 - 34, L + w * .1, y1 - 44, L, y1 - 66)
                self.add(c.d)
            else:
                self.add(rect(L, y0, R, y1))
        elif k == "star":
            fl = w * .30                         # 兩端張開、腰身收細：火焰形
            wt, wb = (w / 2 + {"f": fl, "c": 0}.get(q_, fl * .6) for q_ in (t, b))
            wm = w / 2 * .84
            if not tall:
                self.add(rect(L, y0, R, y1))
                return
            ym = (y0 + y1) / 2 + .06 * (y1 - y0)
            bx = bulge * .30 * w
            m1, m2 = x + wm + bx, x - wm + bx
            ct, cb = (wt if t == "c" else wm * .98), (wb if b == "c" else wm * .98)
            lo, hi = ym - y0, y1 - ym
            c = C(x - wb, y0).l(x + wb, y0)
            c.c(x + cb, y0 + .32 * lo, m1, ym - .4 * lo, m1, ym, n=3)
            c.c(m1, ym + .4 * hi, x + ct, y1 - .32 * hi, x + wt, y1, n=3)
            c.l(x - wt, y1 - (20 if t == "f" else 0))
            c.c(x - ct, y1 - .32 * hi, m2, ym + .4 * hi, m2, ym, n=3)
            c.c(m2, ym - .4 * lo, x - cb, y0 + .32 * lo, x - wb, y0, n=3)
            self.add(c.d)
        elif k == "split":
            if t == "f" and tall:                # 柱頭倒梯形
                s, d = 26, 86
                self.add(poly(L, y0, R, y0, R, y1 - d, R + s, y1, L - s, y1, L, y1 - d))
            else:
                self.add(rect(L, y0, R, y1))
        else:
            self.add(rect(L, y0, R, y1))

    # -------------------------------------------------------- 橫直折線（帶轉角）
    def path(self, pts, r="", ends="ff", closed=False, main=None, bulge=None, w=None, h=None):
        """沿橫、直線段走的一筆。pts 是中心線折點；r 是每個轉角的圓法：L 大圓、S 小圓、0 方角。
        開放路徑的端點座標：橫段用外緣 x、直段用外緣 y。main 是主柱段的編號（0 起算）。"""
        st = self.st
        w = self.w if w is None else w
        h = self.h if h is None else h
        n = len(pts)
        nseg = n if closed else n - 1
        cor = {}
        idx = list(range(n)) if closed else list(range(1, n - 1))
        r = (r + "0" * n)[:len(idx)]
        P = lambda i: pts[i % n]

        def seglen(i):
            a, b = P(i), P(i + 1)
            return abs(a[0] - b[0]) + abs(a[1] - b[1])
        near = {main % n, (main + 1) % n} if self.bb and main is not None else ()
        for code, i in zip(r, idx):
            if i % n in near:                    # 黑板粗體：主柱兩端改方角，空心才能從頭開到尾
                code = "0"
            p, a, b = P(i), P(i - 1), P(i + 1)
            hz, vt = (a, b) if abs(a[1] - p[1]) < 1e-6 else (b, a)     # 橫鄰、直鄰
            sx = 1 if p[0] > hz[0] else -1
            sy = 1 if p[1] > vt[1] else -1
            lv, lh = abs(vt[1] - p[1]), abs(hz[0] - p[0])
            Rx = Ry = 0
            chamfer = code == "X" and not st.R
            code = "L" if code == "X" else code
            if chamfer:                          # 方角樣式的「切角」：希臘字母、∪ ⊂ ∈、D 用，和方角的字分開
                Rx, Ry = w + 58, h + 58
                Ry, Rx = min(Ry, (lv + h) / 2 - 2), min(Rx, (lh + w) / 2 - 2)
                if Ry < h + 8 or Rx < w + 8:
                    Rx = Ry = min(h, w) * .66
            elif code == "L" and st.R:
                Rx, Ry = w + st.R, h + st.R
                Ry = min(Ry, (lv + h) / 2)
                Rx = min(Rx, (lh + w) / 2 + 10)
                if Ry < h + 8 or Rx < w + 8:
                    Rx = Ry = min(st.r * 1.7, h * .92, w * .92)
            elif code in "SL" and st.r:
                Rx = Ry = min(st.r, h * .9, w * .9)
            cor[i % n] = (p, sx, sy, Rx, Ry, chamfer)
        for i in range(nseg):
            a, b = P(i), P(i + 1)
            horiz = abs(a[1] - b[1]) < 1e-6
            ca, cb = cor.get(i % n), cor.get((i + 1) % n)
            ea = "c" if ca else ends[0]
            eb = "c" if cb else ends[1]
            if horiz:
                (x0, e0, c0), (x1, e1, c1) = sorted([(a[0], ea, ca), (b[0], eb, cb)], key=lambda t: t[0])

                def lim(x, e, c, side):
                    if e != "c":
                        return x, e
                    if c[3] == 0:
                        return x + side * (w / 2 + (st.over if st.over else 0)), "j"
                    if c[3] <= w and c[4] <= h:
                        return x - side * w / 2, "j"
                    return x + side * (w / 2 - c[3] - 1 * 0) - side * -1, "j"
                X0, e0 = lim(x0, e0, c0, -1)
                X1, e1 = lim(x1, e1, c1, 1)
                self.beam(X0, X1, a[1], e0, e1, h=h)
            else:
                (y0, e0, c0), (y1, e1, c1) = sorted([(a[1], ea, ca), (b[1], eb, cb)], key=lambda t: t[0])

                def lim(y, e, c, side):
                    if e != "c":
                        return y, e
                    if c[4] == 0:
                        return y + side * (h / 2 + (st.over if st.over else 0)), "c"
                    if c[3] <= w and c[4] <= h:
                        return y - side * h / 2, "c"
                    return y + side * (h / 2 - c[4]) + side, "x" if c[5] else "c"
                Y0, e0 = lim(y0, e0, c0, -1)
                Y1, e1 = lim(y1, e1, c1, 1)
                bg = 0
                if ca and cb:
                    bg = ca[1] if ca[1] == cb[1] else 0
                self.post(a[0], Y0, Y1, e1, e0, w=w, main=(main == i), bulge=bg)
        for p, sx, sy, Rx, Ry, chamfer in cor.values():
            if Rx == 0:
                continue
            ox, oy = p[0] + sx * w / 2, p[1] + sy * h / 2           # 外角
            ix, iy = p[0] - sx * w / 2, p[1] - sy * h / 2           # 內角
            cx, cy = ox - sx * Rx, oy - sy * Ry
            a0, a1 = (90 if sy > 0 else 270), (0 if sx > 0 else 180)
            if a0 == 270 and a1 == 0:
                a1 = 360
            if chamfer:
                if Rx <= w:
                    self.add(poly(ix, oy, cx, oy, ox, cy, ox, iy, ix, iy))
                else:
                    self.add(poly(cx, oy, ox, cy, ix, cy, cx, iy))
            elif Rx <= w and Ry <= h:
                self.add(C(ix, oy).l(cx, oy).arc(cx, cy, Rx, Ry, a0, a1).l(ox, iy, ix, iy).d)
            else:
                c = C(cx, oy).arc(cx, cy, Rx, Ry, a0, a1).l(ix, cy)
                rx, ry = Rx - w, Ry - h
                if rx > 3 and ry > 3:
                    c.arc(cx, cy, rx, ry, a1, a0)
                else:
                    c.l(ix, iy, cx, iy)
                self.add(c.d)

    # -------------------------------------------------------- 斜筆、撇、閃電、葉
    def diag(self, x0, y0, x1, y1, w=None, main=False, j=None, knock=0):
        """斜筆：下端中心 (x0, y0)、上端中心 (x1, y1)，水平寬 w，兩端平切。"""
        w = self.w if w is None else w
        k = self.st.key
        dx, dy = x1 - x0, y1 - y0
        if k == "line":                          # 等線：水平寬換算成垂直於筆畫的粗細
            w = max(w, 54) * math.hypot(1, dx / dy)
        if main and self.bb:
            w = max(w * 1.15, 150 if w > 100 else 158)
        if knock:
            g = knock
            self.cut(poly(x0 - w / 2 - g, y0, x0 + w / 2 + g, y0, x1 + w / 2 + g, y1, x1 - w / 2 - g, y1))
        if k == "bolt" and dy > 260 and not knock and not (main and self.bb):
            self.bolt(x0, y0, x1, y1, w * .92)
        elif k == "step" and dy > 200 and not knock and not (main and self.bb):
            w *= .84
            n = max(3, round(dy / 130), math.ceil(abs(dx) / (w * .66)) + 1)
            for i in range(n):                   # 樓梯
                xa = x0 + dx * i / (n - 1)
                self.add(rect(xa - w / 2, y0 + dy * i / n - (10 if i else 0), xa + w / 2, y0 + dy * (i + 1) / n))
        elif k == "star" and dy > 200 and not (main and self.bb):
            a, b, m = w * .72, w * .72, w * .42
            xm, ym = (x0 + x1) / 2, (y0 + y1) / 2
            c = C(x0 - a, y0).l(x0 + a, y0).q(xm + m - dx * .05, ym - dy * .12, xm + m, ym).q(xm + m + dx * .05, ym + dy * .12, x1 + b, y1)
            c.l(x1 - b, y1).q(xm - m + dx * .05, ym + dy * .12, xm - m, ym).q(xm - m - dx * .05, ym - dy * .12, x0 - a, y0)
            self.add(c.d)
        else:
            self.add(poly(x0 - w / 2, y0, x0 + w / 2, y0, x1 + w / 2, y1, x1 - w / 2, y1))
        if main and self.bb:
            f = 50 / dy
            g = 25
            X0, Y0, X1, Y1 = x0 + dx * f, y0 + 50, x1 - dx * f, y1 - 50
            self.late(poly(X0 - g, Y0, X0 + g, Y0, X1 + g, Y1, X1 - g, Y1))

    def bolt(self, x0, y0, x1, y1, w=None, main=False, j=None):
        """閃電筆：兩段斜筆在中間錯開，錯開處露出尖角。"""
        w = self.w if w is None else w
        if main and self.bb:
            return self.diag(x0, y0, x1, y1, w, main=True)
        if self.st.key in ("step", "star", "line", "split", "leaf"):
            return self.leg(x0, y0, x1, y1, w) if self.st.key == "leaf" else self.diag(x0, y0, x1, y1, w)
        dx, dy = x1 - x0, y1 - y0
        xm, ym = (x0 + x1) / 2, (y0 + y1) / 2
        d = 1 if dx > 0 else -1
        j = max(26, .3 * w) if j is None else j
        o = .085 * dy
        self.add(poly(x1 - w / 2, y1, x1 + w / 2, y1, xm - d * j + w / 2, ym - o, xm - d * j - w / 2, ym - o))
        self.add(poly(xm + d * j - w / 2, ym + o, xm + d * j + w / 2, ym + o, x0 + w / 2, y0, x0 - w / 2, y0))

    def leg(self, x0, y0, x1, y1, w=None, kind="S", main=False, solid=False):
        """弧筆（撇、弧形短豎）：下端 (x0, y0)、上端 (x1, y1)。kind：S 兩端都直；J 上直下甩；r 上甩下直。"""
        w = self.w if w is None else w
        k = self.st.key
        dx, dy = x1 - x0, y1 - y0
        if main and self.bb:
            return self.diag(x0, y0, x1, y1, w, main=True)
        if k in ("bolt", "step"):
            if k == "bolt" and dy <= 260 and abs(dx) > 40:
                return self.bolt(x0, y0, x1, y1, w * .9, j=16)
            return self.diag(x0, y0, x1, y1, w)
        if k == "line":
            return self.diag(x0, y0, x1, y1, w)
        if k == "leaf" and not solid:            # S 形葉：中段最胖，末端收尖
            P = [(x1, y1), (x1 - .02 * dx, y1 - .55 * dy), (x0 + .10 * dx, y0 + .42 * dy), (x0 - .12 * dx, y0)]
            c = C(x1 - w / 2, y1).l(x1 + w / 2, y1)
            c.c(x1 + w * .56, y1 - .5 * dy, x0 + w * .75 + .2 * dx, y0 + .22 * dy, x0 - w * .5 - .1 * dx * 0, y0)
            c.c(x0 - w * .1, y0 + .28 * dy, x1 - w * .62, y1 - .62 * dy, x1 - w / 2, y1)
            if dx < 0:                           # 往右下的撇：鏡射
                c = C(x1 + w / 2, y1).l(x1 - w / 2, y1)
                c.c(x1 - w * .56, y1 - .5 * dy, x0 - w * .75 + .2 * dx, y0 + .22 * dy, x0 + w * .5, y0)
                c.c(x0 + w * .1, y0 + .28 * dy, x1 + w * .62, y1 - .62 * dy, x1 + w / 2, y1)
            self.add(c.d)
            return
        a, b = {"S": ((0, .52), (0, .48)), "J": ((0, .62), (.30, .22)), "r": ((-.30, .22), (0, .62))}[kind]
        c1 = (x1 + a[0] * dx, y1 - a[1] * dy)
        c2 = (x0 + b[0] * dx, y0 + b[1] * dy)
        wt = wb = w / 2
        if k == "star":
            wt, wb = w * .72, w * .5
        c = C(x1 - wt, y1).c(c1[0] - w * .47, c1[1], c2[0] - w * .47, c2[1], x0 - wb, y0)
        c.l(x0 + wb, y0).c(c2[0] + w * .47, c2[1], c1[0] + w * .47, c1[1], x1 + wt, y1)
        self.add(c.d)

    def leaf(self, x0, y0, x1, y1, w=None, cut=0, tilt=.55, k0=.0):
        """S 形飄筆：兩端尖、中段胖，(x0, y0) → (x1, y1)。cut 是周圍挖開的白邊。k0：起筆端的寬度比例。"""
        w = self.w if w is None else w
        dx, dy = x1 - x0, y1 - y0
        P = [(x0, y0), (x0 + tilt * dx, y0 + .02 * dy), (x1 - tilt * dx, y1 - .02 * dy), (x1, y1)]
        if self.st.key == "bolt":
            (xa, ya), (xb, yb) = ((x0, y0), (x1, y1)) if y0 < y1 else ((x1, y1), (x0, y0))
            if yb - ya > 60:
                self.bolt(xa, ya, xb, yb, w * .8, j=18)
            else:
                self.add(poly(x0, y0 - w * .4, x1, y1 - w * .1, x1 + 20, y1 + w * .5, x0, y0 + w * .4))
            return
        f = lambda t: w * max(1e-3, (k0 * (1 - t) ** 2 + (1 - k0 * (1 - t) ** 2) * math.sin(math.pi * min(1, max(0, t))) ** .85))
        if self.st.key == "line":
            f = lambda t: w
        if cut:
            self.cut(ribbon(P, lambda t: f(t) + 2 * cut, n=4))
        self.add(ribbon(P, f, n=4))

    def wave(self, x0, x1, y, amp, h=None):
        """波浪筆（~、á 上的波浪、∼ ≈）。"""
        h = self.h if h is None else h
        L = x1 - x0
        k = self.st.key
        if k == "bolt":
            q = L / 4
            a = amp * .9
            t = h / 2
            up = [(x0, y - a), (x0 + q * 1.1, y + a), (x0 + q * 2.35, y - a * .35), (x1, y + a)]
            lo = [(x1, y + a - 0), (x1 - q * 1.1, y - a), (x1 - q * 2.35, y + a * .35), (x0, y - a)]
            self.add(poly(*[c for p in [(x0 - 6, y - a - t * .2), (x0 + q, y + a + t * .5), (x0 + 2.2 * q, y + t * .3), (x1 - q * .2, y + a + t),
                                        (x1 + 6, y + a + t * .2), (x1 - q, y - a - t * .5), (x1 - 2.2 * q, y - t * .3), (x0 + q * .2, y - a - t)] for c in p]))
            return
        if k == "step":
            m = x0 + L / 2
            self.add(rect(x0, y - h / 2 - amp * .1, x0 + L * .30, y + h / 2 + amp * .55), rect(x0, y - h / 2 + amp * .55, m + h * .35, y + h / 2 + amp * .55),
                     rect(m - h * .35, y - h / 2 - amp * .55, x1, y + h / 2 - amp * .55), rect(x1 - L * .30, y - h / 2 - amp * .55, x1, y + h / 2 + amp * .1))
            return
        P = [(x0, y - amp * .75), (x0 + .36 * L, y + 2.15 * amp), (x1 - .36 * L, y - 2.15 * amp), (x1, y + amp * .75)]
        f = (lambda t: h * (.42 + .58 * math.sin(math.pi * min(1, max(0, t))) ** .8)) if k != "line" else (lambda t: h)
        self.add(ribbon(P, f))

    # -------------------------------------------------------- 點
    def dot(self, x, y, r, kind="i"):
        """點：i 用在字母上的點（圓點、星、倒梯形…），p 用在標點（方點）。r 是半徑級的大小。"""
        k = self.st.key
        if kind == "p":
            if k == "leaf":
                self.add(ellipse(x, y, r * 1.08))
            elif k == "bolt":
                self.add(poly(x - r - 6, y - r, x + r - 10, y - r, x + r + 6, y + r, x - r + 10, y + r))
            elif k == "star":
                self.add(ellipse(x, y, r * 1.0))
            elif k == "line":
                self.add(rect(x - r * .8, y - r * .8, x + r * .8, y + r * .8))
            elif k == "split":
                self.add(poly(x - r * .8, y - r, x + r * .8, y - r, x + r * 1.15, y + r, x - r * 1.15, y + r))
            elif k == "step":
                self.add(rect(x - r, y - r, x + r, y + r))
            else:
                self.add(poly(x - r, y - r, x + r, y - r, x + r, y + r, x - r, y + r * .72))
            return
        if k in ("base", "leaf"):
            self.add(ellipse(x, y, r))
        elif k == "bolt":
            self.add(poly(x - r * 1.02, y - r * .9, x + r * .78, y - r * .9, x + r * 1.02, y + r, x - r * .78, y + r))
        elif k == "step":
            self.add(rect(x - r, y - r * .9, x + r * .7, y + r * .05), rect(x - r * .7, y - r * .05, x + r, y + r * .9))
        elif k == "star":
            self.add(star(x, y - r * .06, r * 1.32))
        elif k == "split":
            self.add(poly(x - r * .55, y - r, x + r * .55, y - r, x + r * 1.3, y + r, x - r * 1.3, y + r))
        else:
            self.add(rect(x - r * .8, y - r * .8, x + r * .8, y + r * .8))

    def ring(self, x, y, rx, ry, w=None, h=None):
        """橢圓環（°、ring、⊕）。"""
        w = self.w if w is None else w
        h = w if h is None else h
        if self.st.key in ("step", "line", "bolt"):
            c = .3
            def oct_(a, b):
                q = c * min(a, b)
                return poly(x - a + q, y - b, x + a - q, y - b, x + a, y - b + q, x + a, y + b - q, x + a - q, y + b, x - a + q, y + b, x - a, y + b - q, x - a, y - b + q)
            o = oct_(rx, ry)
            i = oct_(rx - w, ry - h)
        else:
            o, i = ellipse(x, y, rx, ry), ellipse(x, y, rx - w, ry - h)
        if area(o) < 0:
            o = reverse(o)
        i = i if area(i) < 0 else reverse(i)
        self.ops.append(("o", (o, i)))
