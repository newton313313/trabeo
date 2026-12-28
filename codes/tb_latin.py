# -*- coding: utf-8 -*-
"""Trabeo 的拉丁字母、數字、ASCII 與 Latin-1／Latin Extended-A 的特殊字母與符號。

每個函數收一個 Kit，把筆畫畫上去。x = 0 是最左那根柱的外緣；W 是最右那根柱的外緣；e 是樑的出頭。
"""
from tb_engine import ASC, AXIS, CAP, DSC, XH, area, ellipse, poly, rect, star, tmap

MID = lambda k: 1.2 if k.st.key == "base" else 1.0      # 剖縫的中柱寬一點，切開後兩半不會太細
G = {}                                          # 字 → (函數, case)


def g(chars, case="u"):
    def deco(fn):
        for ch in (chars if isinstance(chars, (list, tuple)) else [chars]):
            assert ch not in G, ch
            G[ch] = (fn, case)
        return fn
    return deco


# ================================================================ 大寫

@g("A")
def A(k):
    W, w, h = k.W(600), k.w, k.h
    k.slit_x = W / 2
    k.path([(w * .55 - (30 if k.st.key == "base" else 0), k.T), (W - w / 2, k.T), (W - w / 2, 0)], "L", "ff", bulge=0)
    k.leg(w * .40, 0, w * .5 + k.W(84), CAP - k.fh(.5), kind="S", main=True, solid=True)
    if k.st.key == "base":                       # 平行橫筆：兩道橫樑都出頭
        k.beam(-k.e * .1, W + k.e, 356, "e", "e", h=h * .70), k.beam(-k.e * .55, W + k.e, 180, "e", "e", h=h * .70)
    elif k.st.key == "line":
        k.beam(-k.e * .2, W + k.e, 330, "e", "e"), k.beam(-k.e * .2, W + k.e, 180, "e", "e")
    else:
        k.beam(-k.e * .2, W + k.e, 222, "e", "e")


@g("B")
def B(k):
    W, w = k.W(570), k.w
    k.post(w / 2, 0, CAP, "j", "j", main=True)
    W1 = W - 26
    k.path([(-k.e, k.T), (W1 - w / 2, k.T), (W1 - w / 2, k.M), (0, k.M)], "LS", "ej")
    k.path([(-k.e, k.M), (W - w / 2, k.M), (W - w / 2, k.B), (-k.e, k.B)], "SL", "ee")


@g("C")
def C_(k):
    k.term = "fan"
    W, w = k.W(540), k.w
    k.path([(W, k.T), (w / 2, k.T), (w / 2, k.B), (W, k.B)], "SL", "ff", main=1)


@g("D")
def D(k):
    W, w = k.W(590), k.w
    k.post(w / 2, 0, CAP, "j", "j", main=True)
    k.path([(-k.e, k.T), (W - w / 2, k.T), (W - w / 2, k.B), (-k.e, k.B)], "XX", "ee")


@g("E")
def E(k):
    W, w = k.W(500), k.w
    k.term = "block"
    k.post(w / 2, 0, CAP, "j", "j", main=True)
    if k.st.key in ("base", "line"):             # 四道平行橫樑
        h = k.fh(.77) if k.st.key == "base" else k.h
        a, b = h / 2, CAP - h / 2
        for i, d in enumerate((0, 60, 60, 0)):
            k.beam(-k.e, W - k.W(d), a + (b - a) * i / 3, "e", "e" if d else "f", h=h, row="m")
        return
    k.beam(-k.e, W, k.T, "e", "f")
    k.beam(-k.e, W - k.W(56), k.M, "e", "f")
    k.beam(-k.e, W, k.B, "e", "f")


@g("F")
def F(k):
    k.term = "block"
    W, w = k.W(490), k.w
    k.post(w / 2, 0, CAP, "j", "f", main=True)
    k.beam(-k.e, W, k.T, "e", "f")
    k.beam(-k.e, W - k.W(56), k.M - 14, "e", "f")


@g("G")
def G_(k):
    k.term = "fan"
    W, w = k.W(590), k.w
    k.path([(W - 14, k.T), (w / 2, k.T), (w / 2, k.B), (W - w * .5, k.B)], "SL", "fj", main=1)
    k.path([(k.W(290), k.M - 24), (W - w / 2, k.M - 24), (W - w / 2, 0)], "0", "ff")


@g("H")
def H(k):
    W, w = k.W(620), k.w
    k.slit_x = W / 2
    k.post(w / 2, 0, CAP, main=True)
    k.post(W - w / 2, 0, CAP)
    k.beam(-k.e, W + k.e, k.M, "e", "e")


@g("I")
def I(k):
    W, w = k.W(350), k.w
    k.post(W / 2, 0, CAP, "j", "j", main=True)
    k.beam(0, W, k.T, "e", "e")
    k.beam(0, W, k.B, "e", "e")


@g("J")
def J(k):
    k.term = "block"
    W, w = k.W(450), k.w
    k.path([(k.W(110), k.T), (W - w / 2, k.T), (W - w / 2, k.B), (w / 2 - 10, k.B), (w / 2 - 10, 262)], "0LL", "ff", main=1)


@g("K")
def K(k):
    W, w, h = k.W(590), k.w, k.h
    k.post(w / 2, 0, CAP, main=True)
    xj = w + k.W(66)
    if k.st.key == "line":
        k.beam(-k.e, xj + 60, k.M, "e", "j")
        k.diag(xj, k.M, W - w * .5, CAP), k.diag(W - w * .4, 0, xj, k.M)
        return
    k.beam(-k.e, xj + w * .4, k.M, "e", "j")
    k.leg(xj, k.M - h * .2, W - w * .56, CAP, kind="S")
    k.leg(W - w * .5, 0, xj, k.M + h * .2, kind="S")


@g("L")
def L(k):
    k.term = "block"
    W, w = k.W(470), k.w
    k.post(w / 2, 0, CAP, "f", "j", main=True)
    k.beam(-k.e, W, k.B, "e", "f")


@g("M")
def M(k):
    W, w = k.W(910), k.w
    k.slit_x = W / 2
    k.post(w / 2, 0, CAP, "j", "f", main=True)
    k.post(W / 2, 150, CAP, "j", "f", w=w * MID(k))
    k.slits = [(W / 2, 100, CAP + 9)]
    k.path([(-k.e, k.T), (W - w / 2, k.T), (W - w / 2, 0)], "L", "ef")


@g("N")
def N(k):
    W, w = k.W(740), k.w
    k.post(w / 2, 0, CAP, "j")
    k.post(W - w / 2, 0, CAP)
    k.bolt(W - w * .75, 0, w * .66, CAP, w * .74, main=True, j=98)
    if not k.bb:
        k.beam(-k.e, w * .7, k.T, "e", "j") if k.st.key in ("line", "step") else None


@g("O")
def O(k):
    W, w = k.W(620), k.w
    k.slit_x = W / 2
    k.path([(W - w / 2, k.T), (W - w / 2, k.B), (w / 2, k.B), (w / 2, k.T)], "LSLS", closed=True, main=2)


@g("P")
def P(k):
    W, w = k.W(560), k.w
    y = k.M - 40
    k.post(w / 2, 0, CAP, "j", "f", main=True)
    k.path([(-k.e, k.T), (W - w / 2, k.T), (W - w / 2, y), (-k.e, y)], "LS", "ee")


@g("Q")
def Q(k):
    O(k)
    W = k.W(620)
    if k.st.key in ("line", "step"):
        k.diag(W + 20, -110, W * .58, 190, k.fw(.8))
    else:
        k.leaf(W * .50, 176, W + 46, -120, k.fw(.98), cut=20 if k.st.key != "line" else 0, k0=.35)


@g("R")
def R(k):
    W, w = k.W(570), k.w
    y = k.M - 20
    k.post(w / 2, 0, CAP, "j", "f", main=True)
    k.path([(-k.e, k.T), (W - 20 - w / 2, k.T), (W - 20 - w / 2, y), (-k.e, y)], "LS", "ee")
    k.leg(W - w * .46, 0, W * .5 + 8, y - k.h * .1 if k.st.key != "line" else y, kind="S")


@g("S")
def S(k):
    k.term = "fan"
    W, w = k.W(540), k.w
    k.path([(W - 8, k.T), (w / 2, k.T), (w / 2, k.M), (W - w / 2, k.M), (W - w / 2, k.B), (0, k.B)], "LSSL", "ff", main=1)


@g("T")
def T(k):
    k.term = "block"
    W, w = k.W(560), k.w
    k.post(W / 2, 0, CAP + (46 if k.st.key in ("line", "base") else 0), "f" if k.st.key == "base" else "j", "f", main=True)
    k.beam(0, W, k.T)


@g("U")
def U(k):
    W, w = k.W(610), k.w
    k.slit_x = W / 2
    if k.st.key == "star":                       # U 形彎頭：兩端向外翻
        k.path([(-34, k.T), (w / 2, k.T), (w / 2, k.B), (W - w / 2, k.B), (W - w / 2, k.T), (W + 34, k.T)], "SLLS", "ff", main=1)
        return
    k.path([(w / 2, CAP), (w / 2, k.B), (W - w / 2, k.B), (W - w / 2, CAP)], "LS", main=0)


@g("V")
def V(k):
    W, w = k.W(620), k.w
    k.slit_x = W / 2
    f = 1 if k.st.key != "line" else 1
    k.leg(W / 2 - w * .06, 0, w * .5, CAP, w * .98, kind="J", main=True, solid=True)
    k.leg(W / 2 + w * .06, 0, W - w * .5, CAP, w * .98, kind="J", solid=True)


@g("W")
def W_(k):
    W, w = k.W(910), k.w
    k.slit_x = W / 2
    k.path([(w / 2, CAP), (w / 2, k.B), (W - w / 2, k.B), (W - w / 2, CAP)], "LS", main=0)
    k.post(W / 2, 0, 560, "f", "j", w=w * MID(k))
    k.slits = [(W / 2, -9, 600)]


@g("X")
def X(k):
    W, w = k.W(620), k.w
    k.slit_x = W / 2
    if k.st.key in ("base", "split"):            # 兩根弧形短豎背靠背
        m = CAP / 2
        for s in (1, -1):
            xo = W / 2 - s * (W / 2 - w * .5)
            xi = W / 2 - s * w * .16
            k.leg(xi, m - 30, xo, CAP, kind="S", main=(s == 1)), k.leg(xo, 0, xi, m + 30, kind="S", main=False)
        return
    k.diag(w * .5, 0, W - w * .5, CAP, main=False)
    k.diag(W - w * .5, 0, w * .5, CAP, main=True)


@g("Y")
def Y(k):
    W, w = k.W(600), k.w
    y = 250
    k.post(W / 2, 0, y + 60, "j", "f", main=True)
    k.leg(W / 2 - w * .08, y, w * .5, CAP, w * .98, kind="S")
    k.leg(W / 2 + w * .08, y, W - w * .5, CAP, w * .98, kind="S")
    if k.st.key in ("line", "step"):
        k.beam(W / 2 - k.W(130), W / 2 + k.W(130), y, "e", "e")
    if k.st.key == "leaf":
        k.add(ellipse(W / 2, y + 30, w * .5))


@g("Z")
def Z(k):
    k.term = "block"
    W, w = k.W(560), k.w
    k.beam(0, W, k.T, "f", "j")
    k.beam(0, W, k.B, "j", "f")
    k.bolt(w * .62, k.fh(.5), W - w * .62, CAP - k.fh(.5), w * 1.05, main=True, j=70)


# ================================================================ 小寫

def loop(k, cx, cy, rx, ry, w, h):
    """圓圈迴轉：外圓、內部淚滴形的小白（深紅長體那格左下的圈）。"""
    k.ops.append(("o", (ellipse(cx, cy, rx, ry), _tear(cx + rx * .10, cy, rx - w * .78, ry - h * .86))))


def _tear(cx, cy, rx, ry):
    from tb_engine import C, reverse, area as ar
    c = C(cx - rx, cy - ry * .1).c(cx - rx, cy + ry * .8, cx - rx * .1, cy + ry, cx + rx * 1.25, cy + ry * 1.0)
    c.c(cx + rx * 1.0, cy - ry * .2, cx + rx * .5, cy - ry * 1.05, cx - rx * .15, cy - ry * 1.05)
    c.c(cx - rx * .7, cy - ry * 1.05, cx - rx, cy - ry * .6, cx - rx, cy - ry * .1)
    return c.d if ar(c.d) < 0 else reverse(c.d)


@g("a", "l")
def a(k):
    W, w = k.W(450), k.w
    if k.st.key in ("base", "leaf"):
        W += 12
        k.path([(22, k.T), (W - w / 2, k.T), (W - w / 2, 0)], "L", "ff", main=1)
        H_ = k.M + k.h / 2
        k.add(rect(W * .43, H_ - k.fh(.82), W - w + 2, H_), rect(W * .43, 0, W - w + 2, k.fh(.74)))
        k.cut(ellipse(W * .43, H_ / 2, W * .43 - 1, H_ / 2 - 1))
        loop(k, W * .43, H_ / 2, W * .43, H_ / 2, w, k.h)
        k.add(rect(W - w, 0, W, H_))
        return
    k.path([(16, k.T), (W - w / 2, k.T), (W - w / 2, 0)], "L", "ff", main=1)
    k.path([(W - w / 2, k.M), (w / 2, k.M), (w / 2, k.B), (W - w / 2, k.B)], "SS", "jj")


@g("b", "l")
def b(k):
    W, w = k.W(460), k.w
    k.post(w / 2, 0, ASC, "f", "j", main=True)
    k.path([(0, k.T), (W - w / 2, k.T), (W - w / 2, k.B), (-k.e, k.B)], "LS", "je")


@g("c", "l")
def c(k):
    k.term = "fan"
    W, w = k.W(405), k.w
    k.path([(W, k.T), (w / 2, k.T), (w / 2, k.B), (W, k.B)], "SL", "ff", main=1)


@g("d", "l")
def d(k):
    W, w = k.W(460), k.w
    k.post(W - w / 2, 0, ASC, "f", "j", main=True)
    k.path([(W, k.T), (w / 2, k.T), (w / 2, k.B), (W + k.e, k.B)], "SL", "je")


@g("e", "l")
def e(k):
    W, w = k.W(450), k.w
    k.path([(w * .5, k.M), (W - w / 2, k.M), (W - w / 2, k.T), (w / 2, k.T), (w / 2, k.B), (W - 4, k.B)], "SLSL", "jf", main=3)


@g("f", "l")
def f(k):
    W, w = k.W(360), k.w
    x = k.e + 22 + w / 2
    k.path([(W, k.AT), (x, k.AT), (x, 0)], "L", "ff", main=1)
    k.beam(0, W - 22, k.T, "e", "e")


@g("g", "l")
def g_(k):
    W, w = k.W(460), k.w
    k.path([(W + k.e, k.T), (w / 2, k.T), (w / 2, k.B), (W, k.B)], "SL", "ej")
    k.path([(W - w / 2, XH), (W - w / 2, k.D), (12, k.D)], "L", "jf", main=0)


@g("h", "l")
def h(k):
    W, w = k.W(455), k.w
    k.post(w / 2, 0, ASC, main=True)
    k.path([(0, k.T), (W - w / 2, k.T), (W - w / 2, 0)], "L", "jf")


def _stem(k, y0, dot):
    w = k.w
    k.post(w / 2, y0, XH, "j", "f" if y0 == 0 else "j", main=True)
    k.beam(-k.e - 8, w / 2, k.T, "e", "j")
    if dot:
        k.dot(w / 2, XH + 62 + 72, 72)
    k.anchor["top"] = w / 2


@g("i", "l")
def i(k):
    _stem(k, 0, True)


@g("\u0131", "l")
def idotless(k):
    _stem(k, 0, False)


def _j(k, dot):
    w = k.w
    k.path([(w / 2, XH), (w / 2, k.D), (-k.W(128), k.D)], "L", "jf", main=0)
    k.beam(-k.e - 8, w / 2, k.T, "e", "j")
    if dot:
        k.dot(w / 2, XH + 62 + 72, 72)
    k.anchor["top"] = w / 2
    k.lsb = 8


@g("j", "l")
def j(k):
    _j(k, True)


@g("\u0237", "l")
def jdotless(k):
    _j(k, False)


def _k(k, H):
    W, w, h_ = k.W(450), k.w, k.h
    k.post(w / 2, 0, H, main=True)
    xj = w + k.W(40)
    if k.st.key == "line":
        k.beam(0, xj + 30, k.M, "j", "j")
        k.diag(xj, k.M, W - w * .5, XH), k.diag(W - w * .4, 0, xj, k.M)
        return
    k.beam(0 if H > XH else -k.e, xj + w * .4, k.M, "j" if H > XH else "e", "j")
    k.leg(xj, k.M - h_ * .2, W - w * .55, XH, kind="S")
    k.leg(W - w * .5, 0, xj, k.M + h_ * .2, kind="S")


@g("k", "l")
def k_(k):
    _k(k, ASC)


@g("\u0138", "l")
def kra(k):
    _k(k, XH)


@g("l", "l")
def l(k):
    w = k.w
    k.path([(w / 2, ASC), (w / 2, k.B), (w + k.W(74), k.B)], "L", "ff", main=0)
    k.anchor["top"] = w / 2


@g("m", "l")
def m(k):
    W, w = k.W(775), k.w
    k.slit_x = W / 2
    k.post(w / 2, 0, XH, "j", "f", main=True)
    k.post(W / 2, 0, XH, "j", "f", w=w * MID(k))
    k.path([(-k.e, k.T), (W - w / 2, k.T), (W - w / 2, 0)], "L", "ef")
    k.slits = [(W / 2, -9, XH + 9)]


@g("n", "l")
def n(k):
    W, w = k.W(455), k.w
    k.post(w / 2, 0, XH, "j", "f", main=True)
    k.path([(-k.e, k.T), (W - w / 2, k.T), (W - w / 2, 0)], "L", "ef")


@g("o", "l")
def o(k):
    W, w = k.W(455), k.w
    k.slit_x = W / 2
    k.path([(W - w / 2, k.T), (W - w / 2, k.B), (w / 2, k.B), (w / 2, k.T)], "LSLS", closed=True, main=2)


@g("p", "l")
def p(k):
    W, w = k.W(460), k.w
    k.post(w / 2, DSC, XH, "j", "f", main=True)
    k.path([(-k.e, k.T), (W - w / 2, k.T), (W - w / 2, k.B), (0, k.B)], "LS", "ej")


@g("q", "l")
def q(k):
    W, w = k.W(460), k.w
    k.post(W - w / 2, DSC, XH, "j", "f", main=True)
    k.path([(W + k.e, k.T), (w / 2, k.T), (w / 2, k.B), (W, k.B)], "SL", "ej")


@g("r", "l")
def r(k):
    W, w = k.W(345), k.w
    k.post(w / 2, 0, XH, "j", "f", main=True)
    if k.st.key == "base":                       # S 形飄筆
        k.beam(-k.e, w, k.T, "e", "j")
        k.leaf(w * .55, k.T - 4, W + 22, XH + 34, k.h * 1.22, k0=.75, tilt=.5)
    elif k.st.key == "leaf":
        k.beam(-k.e, w, k.T, "e", "j")
        k.leaf(w * .5, k.T - 8, W + 34, XH + 60, k.h * 1.4, k0=.7, tilt=.5)
    else:
        k.beam(-k.e, W, k.T, "e", "f")


@g("s", "l")
def s(k):
    W, w = k.W(420), k.w
    k.path([(W - 6, k.T), (w / 2, k.T), (w / 2, k.M), (W - w / 2, k.M), (W - w / 2, k.B), (0, k.B)], "SSSS", "ff", main=1)


@g("t", "l")
def t(k):
    W, w = k.W(355), k.w
    x = k.e + 20 + w / 2
    k.path([(x, 690), (x, k.B), (W, k.B)], "L", "ff", main=0)
    k.beam(0, W - 14, k.T, "e", "e")
    k.anchor["top"] = x


@g("u", "l")
def u(k):
    W, w = k.W(455), k.w
    k.path([(w / 2, XH), (w / 2, k.B), (W - w / 2, k.B)], "L", "fj")
    k.post(W - w / 2, 0, XH, "f", "j", main=True)
    k.beam(W - w / 2, W + k.e, k.B, "j", "e")


@g("v", "l")
def v(k):
    W, w = k.W(480), k.w
    k.slit_x = W / 2
    k.leg(W / 2 - w * .06, 0, w * .5, XH, w * .96, kind="J", main=True, solid=True)
    k.leg(W / 2 + w * .06, 0, W - w * .5, XH, w * .96, kind="J", solid=True)


@g("w", "l")
def w_(k):
    W, w = k.W(750), k.w
    k.slit_x = W / 2
    k.path([(w / 2, XH), (w / 2, k.B), (W - w / 2, k.B), (W - w / 2, XH)], "LS", main=0)
    k.post(W / 2, 0, 430, "f", "j", w=w * MID(k))
    k.slits = [(W / 2, -9, 470)]


@g("x", "l")
def x(k):
    W, w = k.W(480), k.w
    k.slit_x = W / 2
    if k.st.key in ("base", "split"):
        m_ = XH / 2
        for s_ in (1, -1):
            xo = W / 2 - s_ * (W / 2 - w * .5)
            xi = W / 2 - s_ * w * .16
            k.leg(xi, m_ - 26, xo, XH, kind="S", main=(s_ == 1)), k.leg(xo, 0, xi, m_ + 26, kind="S")
        return
    k.diag(w * .5, 0, W - w * .5, XH)
    k.diag(W - w * .5, 0, w * .5, XH, main=True)


@g("y", "l")
def y(k):
    W, w = k.W(460), k.w
    k.path([(w / 2, XH), (w / 2, k.B), (W - w / 2, k.B)], "L", "fj")
    if k.st.key in ("line", "step", "bolt"):
        k.path([(W - w / 2, XH), (W - w / 2, k.D), (k.W(60), k.D)], "0", "ff", main=0)
    else:
        k.post(W - w / 2, 60, XH, "f", "j", main=True)
        k.leg(w * .62, DSC, W - w / 2, 62, w * (.945 if k.st.key == "star" else 1), kind="S")


@g("z", "l")
def z(k):
    W, w = k.W(425), k.w
    k.beam(0, W, k.T, "f", "j")
    k.beam(0, W, k.B, "j", "f")
    k.bolt(w * .62, k.fh(.5), W - w * .62, XH - k.fh(.5), w * 1.05, main=True, j=44)


# ================================================================ 數字（等寬）

@g("0", "d")
def n0(k):
    W, w = k.W(540), k.w
    k.path([(W - w / 2, k.T), (W - w / 2, k.B), (w / 2, k.B), (w / 2, k.T)], "LLLL", closed=True, main=2)
    c_ = W - 2 * w
    q = min(c_ * .23, 42)
    if k.st.key == "split":
        k.slit_x = -999
    if k.st.key in ("base", "leaf"):
        k.dot(W / 2, CAP / 2, q * 1.12)
    elif k.st.key == "star":
        k.add(star(W / 2, CAP / 2, q * 1.9))
    else:
        k.add(rect(W / 2 - q, CAP / 2 - q * 1.5, W / 2 + q, CAP / 2 + q * 1.5))


@g("1", "d")
def n1(k):
    k.term = "block"
    W, w = k.W(430), k.w
    x_ = W / 2 + 6
    k.post(x_, 0, CAP, "j", "j", main=True)
    k.beam(0, W, k.B)
    k.beam(k.W(12), x_, k.T - 34 if k.st.key != "base" else k.T, "f", "j")


@g("2", "d")
def n2(k):
    k.term = "block"
    W, w = k.W(530), k.w
    k.path([(6, k.T), (W - w / 2, k.T), (W - w / 2, k.M), (w / 2, k.M), (w / 2, k.B), (W, k.B)], "LSL0", "ff", main=3)


@g("3", "d")
def n3(k):
    W, w = k.W(530), k.w
    k.path([(6, k.T), (W - 14 - w / 2, k.T), (W - 14 - w / 2, k.M), (k.W(120), k.M)], "LS", "ff")
    k.path([(k.W(120), k.M), (W - w / 2, k.M), (W - w / 2, k.B), (0, k.B)], "SL", "ff", main=1)


@g("4", "d")
def n4(k):
    W, w = k.W(560), k.w
    y_ = 214
    xr = W - w * .5 - k.W(44)
    k.post(xr, 0, CAP if k.st.key not in ("base", "leaf") else 520, "f", "f", main=True)
    k.leg(w * .5, y_, w * .5 + k.W(92), CAP, kind="S")
    k.beam(0, W, y_, "j", "e")


@g("5", "d")
def n5(k):
    W, w = k.W(530), k.w
    k.path([(W - 14, k.T), (w / 2 + 6, k.T), (w / 2 + 6, k.M + 10), (W - w / 2, k.M + 10), (W - w / 2, k.B), (0, k.B)], "00LL", "ff", main=1)


@g("6", "d")
def n6(k):
    W, w = k.W(540), k.w
    k.path([(W - 24, k.T), (w / 2, k.T), (w / 2, k.B), (W - w / 2, k.B), (W - w / 2, k.M + 14), (w / 2, k.M + 14)], "LLLL", "fj", main=1)


@g("7", "d")
def n7(k):
    k.term = "block"
    W, w = k.W(520), k.w
    k.beam(0, W, k.T, "f", "j")
    k.leg(k.W(150) + w * .3, 0, W - w * .5, CAP - k.fh(.5), kind="S", main=True)


@g("8", "d")
def n8(k):
    W, w = k.W(550), k.w
    k.slit_x = W / 2
    i_ = 16
    k.path([(W - i_ - w / 2, k.T), (W - i_ - w / 2, k.M + 4), (i_ + w / 2, k.M + 4), (i_ + w / 2, k.T)], "LSSL", closed=True, main=2)
    k.path([(W - w / 2, k.M + 4), (W - w / 2, k.B), (w / 2, k.B), (w / 2, k.M + 4)], "SLLS", closed=True, main=2)


@g("9", "d")
def n9(k):
    W, w = k.W(540), k.w
    k.path([(24, k.B), (W - w / 2, k.B), (W - w / 2, k.T), (w / 2, k.T), (w / 2, k.M - 14), (W - w / 2, k.M - 14)], "LLLL", "fj", main=1)


# ================================================================ 標點

PR = 72                                          # 句點半徑


def pr(k):
    return PR if k.st.key not in ("line", "star") else (52 if k.st.key == "line" else 60)


@g(".", "l")
def period(k):
    q_ = pr(k)
    k.dot(q_, q_, q_, "p")


def _tail(k, x, y, s=1.0):
    """逗號：方點下拖一筆斜撇。(x, y) 是點的中心。"""
    q_ = pr(k) * s
    if k.st.key == "leaf":
        k.dot(x, y, q_, "p")
        k.leaf(x + q_ * .8, y + q_ * .5, x - q_ * 1.1, y - q_ * 2.3, q_ * 1.1, tilt=-.1)
        return
    if k.st.key == "line":
        k.add(poly(x - q_ * .8, y + q_ * .8, x - q_ * .8 + 6, y - q_ * .8, x - q_ * 1.5, y - q_ * 2.5, x - q_ * .3, y - q_ * 2.5, x + q_ * .8, y - q_ * .8, x + q_ * .8, y + q_ * .8))
        return
    k.add(poly(x - q_, y - q_, x - q_ * .3, y - q_, x - q_ * 1.0, y - q_ * 2.35, x - q_ * .1, y - q_ * 2.35, x + q_, y - q_ * .7, x + q_, y + q_, x - q_, y + q_))


@g(",", "l")
def comma(k):
    _tail(k, pr(k), pr(k))


@g(":", "l")
def colon(k):
    q_ = pr(k)
    k.dot(q_, q_, q_, "p"), k.dot(q_, XH - q_ - 20, q_, "p")


@g(";", "l")
def semicolon(k):
    q_ = pr(k)
    _tail(k, q_, q_), k.dot(q_, XH - q_ - 20, q_, "p")


@g("\u2026", "l")
def ellipsis(k):
    q_ = pr(k) * .92
    for i_ in range(3):
        k.dot(q_ + i_ * 270, q_, q_, "p")


@g(["\u00b7", "\u22c5"], "l")
def middot(k):
    q_ = pr(k)
    k.dot(q_, AXIS, q_, "p")


def _wedge(k, x, y0, y1, top, bot, up=True):
    """倒三角（驚嘆號）：y1 端寬 top、y0 端寬 bot。"""
    a_, b_ = top / 2, bot / 2
    if k.st.key == "line":
        a_ = b_ = 33
    k.add(poly(x - b_, y0, x + b_, y0, x + a_, y1, x - a_, y1))


@g("!", "u")
def excl(k):
    q_ = pr(k)
    x_ = 96
    _wedge(k, x_, 200, CAP, 192, 66)
    k.dot(x_, q_, q_, "i" if k.st.key == "star" else "p")


@g("\u00a1", "u")
def iexcl(k):
    q_ = pr(k)
    x_ = 96
    _wedge(k, x_, DSC + 20, XH - 200, 66, 192)
    k.dot(x_, XH - q_, q_, "p")


def _q(k):
    W, w = k.W(480), k.w
    q_ = pr(k)
    k.path([(6, k.T), (W - w / 2, k.T), (W - w / 2, k.M + 10), (W / 2 - 20, k.M + 10), (W / 2 - 20, 200)], "LSS", "ff")
    k.dot(W / 2 - 20, q_, q_, "p")


@g("?", "u")
def quest(k):
    _q(k)


@g("\u00bf", "u")
def iquest(k):
    _q(k)
    W = k.W(480)
    k.ops = [(s_, tmap(d_, lambda x_, y_: (W - x_, XH - y_)) if s_ != "o" else d_) for s_, d_ in k.ops]


def _tick(k, x):
    _wedge(k, x, CAP - 230, CAP, 128, 62)


@g("'", "u")
def apos(k):
    _tick(k, 64)


@g('"', "u")
def quote(k):
    _tick(k, 64), _tick(k, 64 + 178)


@g("\u2032", "u")
def prime(k):
    k.diag(30, CAP - 250, 120, CAP, 86)


@g("\u2033", "u")
def dprime(k):
    k.diag(30, CAP - 250, 120, CAP, 82), k.diag(190, CAP - 250, 280, CAP, 82)


@g("\u2034", "u")
def tprime(k):
    for i_ in range(3):
        k.diag(30 + 160 * i_, CAP - 250, 120 + 160 * i_, CAP, 82)


def _qt(k, xs, y, turn=False, flip=False):
    n0_ = len(k.ops)
    q_ = pr(k) * .98
    for x_ in xs:
        _tail(k, x_, y, .98)
    if turn or flip:
        cx = sum(xs) / len(xs)
        cy = y - q_ * .7
        fx = (lambda p_: (2 * cx - p_[0], 2 * cy - p_[1])) if turn else (lambda p_: (2 * cx - p_[0], p_[1]))
        k.ops[n0_:] = [(s_, tmap(d_, lambda x_, y_: fx((x_, y_)))) for s_, d_ in k.ops[n0_:]]


@g("\u2019", "u")
def rsq(k):
    _qt(k, [72], CAP - pr(k))


@g("\u2018", "u")
def lsq(k):
    _qt(k, [72], CAP - pr(k), turn=True)


@g("\u201b", "u")
def revsq(k):
    _qt(k, [72], CAP - pr(k), flip=True)


@g("\u201d", "u")
def rdq(k):
    _qt(k, [72, 262], CAP - pr(k))


@g("\u201c", "u")
def ldq(k):
    _qt(k, [72, 262], CAP - pr(k), turn=True)


@g("\u201f", "u")
def revdq(k):
    _qt(k, [72, 262], CAP - pr(k), flip=True)


@g("\u201a", "l")
def sbq(k):
    _qt(k, [72], pr(k))


@g("\u201e", "l")
def dbq(k):
    _qt(k, [72, 262], pr(k))


def _dash(k, W, y=250):
    k.beam(0, W, y, "e", "e", row="m")


@g(["-", "\u2010", "\u2011"], "l")
def hyphen(k):
    _dash(k, 270)


@g(["\u2013", "\u2012"], "l")
def endash(k):
    _dash(k, 500)


@g(["\u2014", "\u2015"], "l")
def emdash(k):
    _dash(k, 900)


@g("_", "l")
def under(k):
    k.add(rect(0, -150, 500, -150 + k.fh(.8)))
    k.lsb = k.rsb = 0


PTOP, PBOT = 780, -140


def _paren(k, W=230):
    w = k.w
    y0, y1 = PBOT, PTOP
    if k.st.key in ("base", "leaf", "split", "star"):
        ks = k.st.key
        t_ = {"star": .5}.get(ks, .62)
        c = __import__("tb_engine").C(W, y1)
        c.c(W - 150, y1 - 140, 0 + 0, y1 - 270, 0, (y0 + y1) / 2).c(0, y0 + 270, W - 150, y0 + 140, W, y0)
        c.l(W + 0, y0)
        c.c(W - 60, y0 + 200, w * .98, y0 + 300, w * .98, (y0 + y1) / 2).c(w * .98, y1 - 300, W - 60, y1 - 200, W, y1)
        k.add(c.d)
    else:
        q_ = 170
        k.diag(W - w * .5, y0, w * .5, y0 + q_), k.diag(w * .5, y1 - q_, W - w * .5, y1)
        k.add(rect(0, y0 + q_ - 1, w, y1 - q_ + 1))


def xform(op, f):
    """對一個 op 套座標變換（o 是環、p 是縮小的字，裡面是輪廓 list）。"""
    s_, d_ = op
    if s_ in "op":
        return s_, type(d_)(tmap(q_, f) for q_ in d_)
    return s_, tmap(d_, f)


def mirror(k, W, i0=0):
    k.ops[i0:] = [xform(op_, lambda x_, y_: (W - x_, y_)) for op_ in k.ops[i0:]]


@g("(", "l")
def lpar(k):
    _paren(k)


@g(")", "l")
def rpar(k):
    _paren(k), mirror(k, 230)


def _brk(k, top=True, bot=True, W=250, y0=PBOT, y1=PTOP):
    w, h_ = k.fw(.9), k.fh(.92)
    k.add(rect(0, y0, w, y1))
    if top:
        k.add(poly(0, y1 - h_, W - 16, y1 - h_, W, y1, 0, y1))
    if bot:
        k.add(poly(0, y0, W, y0, W - 16, y0 + h_, 0, y0 + h_))


@g("[", "l")
def lbrk(k):
    _brk(k)


@g("]", "l")
def rbrk(k):
    _brk(k), mirror(k, 250)


@g("\u2308", "l")
def lceil(k):
    _brk(k, bot=False)


@g("\u2309", "l")
def rceil(k):
    _brk(k, bot=False), mirror(k, 250)


@g("\u230a", "l")
def lfloor(k):
    _brk(k, top=False)


@g("\u230b", "l")
def rfloor(k):
    _brk(k, top=False), mirror(k, 250)


def _brace(k):
    w, h_ = k.fw(.9), k.fh(.9)
    W, x0 = 300, 90
    ym = (PTOP + PBOT) / 2
    k.path([(W, PTOP - h_ / 2), (x0 + w / 2, PTOP - h_ / 2), (x0 + w / 2, PBOT + h_ / 2), (W, PBOT + h_ / 2)], "SS", "jj", w=w, h=h_)
    k.add(poly(0, ym, x0 + 10, ym - 86, x0 + 10, ym + 86))


@g("{", "l")
def lbrc(k):
    _brace(k)


@g("}", "l")
def rbrc(k):
    _brace(k), mirror(k, 300)


def _ang(k, x0, W=210, w=None):
    w = k.fw(.86) if w is None else w
    ym = (PTOP + PBOT) / 2
    k.add(poly(x0, ym, x0 + W - w, PBOT, x0 + W, PBOT, x0 + w, ym, x0 + W, PTOP, x0 + W - w, PTOP))


@g("\u27e8", "l")
def langle(k):
    _ang(k, 0, 250)


@g("\u27e9", "l")
def rangle(k):
    _ang(k, 0, 250), mirror(k, 250)


@g("\u27e6", "l")
def lwbrk(k):
    w = k.fw(.5)
    _brk(k, W=290)
    k.ops.clear()
    h_ = k.fh(.8)
    k.add(rect(0, PBOT, w, PTOP), rect(w + 62, PBOT, 2 * w + 62, PTOP), rect(0, PTOP - h_, 310, PTOP), rect(0, PBOT, 310, PBOT + h_))


@g("\u27e7", "l")
def rwbrk(k):
    lwbrk(k), mirror(k, 310)


@g(["|", "\u2223"], "l")
def vbar(k):
    k.add(rect(0, PBOT, k.fw(.72), PTOP))


@g("\u00a6", "l")
def brokenbar(k):
    w = k.fw(.72)
    k.add(rect(0, PBOT, w, 270), rect(0, 370, w, PTOP))


@g(["\u2016", "\u2225"], "l")
def dvbar(k):
    w = k.fw(.62)
    k.add(rect(0, PBOT, w, PTOP), rect(w + 90, PBOT, 2 * w + 90, PTOP))


@g(["/", "\u2215"], "l")
def slash(k):
    k.diag(k.w * .4, -110, 330, 760, k.fw(.84))
    k.lsb = k.rsb = 14


@g("\u2044", "d")
def fracslash(k):
    k.diag(k.w * .3, 0, 330, CAP, k.fw(.56))
    k.lsb = k.rsb = -40


@g(["\\", "\u2216"], "l")
def bslash(k):
    k.diag(330, -110, k.w * .4, 760, k.fw(.84))
    k.lsb = k.rsb = 14


@g("*", "u")
def asterisk(k):
    if k.st.key == "line":
        for a_, b_ in ((0, 1), (.87, .5), (.87, -.5)):
            x_, y_ = 130, CAP - 150
            r_, t_ = 145, 27
            k.add(poly(x_ - r_ * a_ - t_ * b_, y_ - r_ * b_ + t_ * a_, x_ - r_ * a_ + t_ * b_, y_ - r_ * b_ - t_ * a_, x_ + r_ * a_ + t_ * b_, y_ + r_ * b_ - t_ * a_, x_ + r_ * a_ - t_ * b_, y_ + r_ * b_ + t_ * a_))
        return
    k.add(star(170, CAP - 160, 180))


@g("#", "d")
def hash_(k):
    W = k.W(620)
    w = k.fw(.72)
    h_ = k.fh(.78)
    for x_ in (W * .30, W * .66):
        k.add(poly(x_ - w / 2, 0, x_ + w / 2, 0, x_ + w / 2 + 26, CAP, x_ - w / 2 + 26, CAP))
    k.beam(0, W, 236, "e", "e", h=h_), k.beam(14, W + 14, 472, "e", "e", h=h_)


def _S_small(k):
    """沿用 S 但矮一點，給 $ 用。"""
    S(k)


@g("$", "u")
def dollar(k):
    S(k)
    W = k.W(540)
    w = k.fw(.62)
    k.add(rect(W / 2 - w / 2, CAP - 10, W / 2 + w / 2, CAP + 95), rect(W / 2 - w / 2, -95, W / 2 + w / 2, 10))


@g("%", "d")
def percent(k):
    pct(k, 1)


def pct(k, n_):
    w = min(k.w, 100)
    q_ = min(k.h, 80)
    a_, b_ = 150, 165
    k.ring(a_, CAP - b_, a_, b_, w * .92, q_)
    for i_ in range(n_):
        k.ring(560 + a_ - 10 + i_ * 330, b_, a_, b_, w * .92, q_)
    k.diag(222, 0, 480, CAP, w * .8)


@g("\u2030", "d")
def permille(k):
    pct(k, 2)


@g("&", "u")
def amp(k):
    W, w = k.W(610), k.w
    k.path([(k.W(400), k.T), (w / 2 + 16, k.T), (w / 2 + 16, k.M), (W, k.M)], "LS", "fe")
    k.path([(w, k.M), (w / 2, k.M), (w / 2, k.B), (W - w * .5 - 40, k.B), (W - w * .5 - 40, k.M + 150)], "SLL", "jf", main=1)


@g("@", "u")
def at(k):
    W = k.W(760)
    w, h_ = min(k.fw(.62), 96), min(k.fh(.66), 80)
    y0, y1 = -110, 640
    k.path([(W * .84, y0 + h_ / 2), (w / 2, y0 + h_ / 2), (w / 2, y1 - h_ / 2), (W - w / 2, y1 - h_ / 2), (W - w / 2, 96 + h_ / 2), (W * .70, 96 + h_ / 2)], "LLLS", "jj", w=w, h=h_)
    xr = W * .70
    k.path([(xr, 470 - h_ / 2), (W * .27 + w / 2, 470 - h_ / 2), (W * .27 + w / 2, 96 + h_ / 2), (xr, 96 + h_ / 2)], "LL", "jj", w=w, h=h_)
    k.add(rect(xr - w, 96, xr, 470))


@g("^", "u")
def caret(k):
    w = k.fw(.8)
    k.add(poly(0, 430, w, 430, 200, 590, 400 - w, 430, 400, 430, 200 + w * .5, CAP + 20, 200 - w * .5, CAP + 20))


@g("`", "u")
def grave_(k):
    k.diag(150, CAP - 150, 50, CAP + 10, 110)


@g("\u2022", "l")
def bullet(k):
    k.dot(105, AXIS, 105, "p" if k.st.key in ("step",) else "i")


@g("\u2023", "l")
def tribullet(k):
    k.add(poly(0, AXIS - 125, 215, AXIS, 0, AXIS + 125))


@g(["\u2020"], "u")
def dagger(k):
    W = 380
    k.post(W / 2, -110, CAP, w=k.fw(.84)), k.beam(0, W, 500, "e", "e", h=k.fh(.9))


@g(["\u2021"], "u")
def ddagger(k):
    W = 380
    k.post(W / 2, -110, CAP, w=k.fw(.84)), k.beam(0, W, 520, "e", "e", h=k.fh(.84)), k.beam(0, W, 120, "e", "e", h=k.fh(.84))


def _chev(k, x0, y0=90, y1=450, W=210, w=None):
    w = k.fw(.86) if w is None else w
    ym = (y0 + y1) / 2
    k.add(poly(x0, ym, x0 + W - w, y0, x0 + W, y0, x0 + w, ym, x0 + W, y1, x0 + W - w, y1))


@g("\u2039", "l")
def lsaq(k):
    _chev(k, 0)


@g("\u203a", "l")
def rsaq(k):
    _chev(k, 0), mirror(k, 210)


@g("\u00ab", "l")
def laq(k):
    _chev(k, 0), _chev(k, 185)


@g("\u00bb", "l")
def raq(k):
    laq(k), mirror(k, 395)


# ================================================================ 特殊拉丁字母

@g("\u00c6")                                     # Æ
def AE(k):
    W, w, h_ = k.W(860), k.w, k.h
    xs = k.W(470)
    k.post(xs, 0, CAP, "j", "j", main=True)
    k.leg(w * .42, 0, w * .5 + k.W(110), CAP - h_ * .5)
    k.beam(w * .55, W, k.T), k.beam(0, xs, 222, "e", "j")
    k.beam(xs, W - k.W(50), k.M, "j", "f"), k.beam(xs, W, k.B, "j", "f")


@g("\u00e6", "l")                                # æ
def ae(k):
    W, w = k.W(730), k.w
    xm = W / 2
    k.path([(16, k.T), (xm, k.T)], "", "fj")
    k.path([(xm, k.M), (w / 2, k.M), (w / 2, k.B), (xm, k.B)], "SS", "jj")
    k.path([(xm, k.M), (W - w / 2, k.M), (W - w / 2, k.T), (xm, k.T)], "SL", "jj")
    k.post(xm, 0, XH, "j", "j", main=True)
    k.beam(xm, W - 4, k.B, "j", "f")


@g("\u0152")                                     # Œ
def OE(k):
    W, w = k.W(890), k.w
    xs = k.W(500)
    k.path([(xs, k.T), (w / 2, k.T), (w / 2, k.B), (xs, k.B)], "LL", "jj")
    k.post(xs, 0, CAP, "j", "j", main=True)
    k.beam(xs, W, k.T, "j", "f"), k.beam(xs, W - k.W(50), k.M, "j", "f"), k.beam(xs, W, k.B, "j", "f")


@g("\u0153", "l")                                # œ
def oe(k):
    W, w = k.W(750), k.w
    xm = W / 2
    k.path([(xm, k.T), (w / 2, k.T), (w / 2, k.B), (xm, k.B)], "LL", "jj")
    k.path([(xm, k.M), (W - w / 2, k.M), (W - w / 2, k.T), (xm, k.T)], "SL", "jj")
    k.post(xm, 0, XH, "j", "j", main=True)
    k.beam(xm, W - 4, k.B, "j", "f")


@g("\u00df", "l")                                # ß
def eszett(k):
    W, w = k.W(500), k.w
    k.path([(w / 2, 0), (w / 2, k.AT), (W - 34 - w / 2, k.AT), (W - 34 - w / 2, 400), (k.W(230), 400)], "LLS", "fj", main=0)
    k.path([(k.W(230), 400), (W - w / 2, 400), (W - w / 2, k.B), (k.W(210), k.B)], "LL", "jf")


@g("\u1e9e")                                     # ẞ
def ESZETT(k):
    W, w = k.W(610), k.w
    k.path([(w / 2, 0), (w / 2, k.T), (W - w * .2, k.T)], "L", "fj", main=0)
    k.diag(W * .55, 420, W - w * .62, CAP - k.fh(.5), w * .95) if k.st.key != "bolt" else k.bolt(W * .55, 390, W - w * .62, CAP - k.fh(.5), w * .9, j=20)
    k.path([(W * .45, 400), (W - w / 2, 400), (W - w / 2, k.B), (k.W(240), k.B)], "LL", "jf")


@g(["\u00d0", "\u0110"])                         # Ð Đ
def ETH(k):
    D(k)
    k.beam(-k.e - 58, k.w + k.W(126), k.M, "e", "e")


@g("\u00f0", "l")                                # ð
def eth(k):
    W, w = k.W(465), k.w
    k.path([(W - w / 2, k.T - 20), (W - w / 2, k.B), (w / 2, k.B), (w / 2, k.T - 20)], "LLLL", closed=True, main=2)
    k.post(W - w / 2, 300, 560, "j", "j")
    k.diag(W - w / 2, 540, W * .34, ASC + 20, w * .95) if k.st.key not in ("bolt", "step") else k.add(poly(W - w, 540, W, 540, W * .34 + w / 2, ASC + 20, W * .34 - w / 2, ASC + 20))
    k.beam(W * .22, W + 26, 640, "e", "e", h=k.fh(.6))


@g("\u00de")                                     # Þ
def THORN(k):
    W, w = k.W(560), k.w
    k.post(w / 2, 0, CAP, "f", "f", main=True)
    k.path([(0, 560 - k.h / 2), (W - w / 2, 560 - k.h / 2), (W - w / 2, 130 + k.h / 2), (0, 130 + k.h / 2)], "LL", "jj")


@g("\u00fe", "l")                                # þ
def thorn(k):
    W, w = k.W(460), k.w
    k.post(w / 2, DSC, ASC, "f", "f", main=True)
    k.path([(0, k.T), (W - w / 2, k.T), (W - w / 2, k.B), (0, k.B)], "LL", "jj")


def _slashed(k, W, H, base):
    base(k)
    w = min(k.fw(.56), 80)
    y0, y1 = -46, H + 46
    x0, x1 = W * .5 - W * .40, W * .5 + W * .40
    g_ = 20 if k.st.key != "line" else 0
    if g_:
        k.cut(poly(x0 - w / 2 - g_, y0, x0 + w / 2 + g_, y0, x1 + w / 2 + g_, y1, x1 - w / 2 - g_, y1))
    k.add(poly(x0 - w / 2, y0, x0 + w / 2, y0, x1 + w / 2, y1, x1 - w / 2, y1))
    if k.st.key == "split":
        k.slit_x = -999


@g("\u00d8")
def OSLASH(k):
    _slashed(k, k.W(620), CAP, O)


@g("\u00f8", "l")
def oslash(k):
    _slashed(k, k.W(455), XH, o)


@g("\u0126")                                     # Ħ
def HBAR(k):
    W, w = k.W(620), k.w
    k.post(w / 2, 0, CAP), k.post(W - w / 2, 0, CAP)
    k.beam(0, W, 280, "j", "j", h=k.fh(.9)), k.beam(-k.e - 10, W + k.e + 10, 520, "e", "e", h=k.fh(.8))


@g("\u0127", "l")                                # ħ
def hbar(k):
    h(k)
    k.beam(-k.e - 16, k.w + k.W(120), 632, "e", "e", h=k.fh(.7))


@g("\u0166")                                     # Ŧ
def TBAR(k):
    T(k)
    k.beam(k.W(100), k.W(460), 320, "e", "e", h=k.fh(.9))


@g("\u0167", "l")                                # ŧ
def tbar(k):
    t(k)
    k.beam(0, k.W(355) - 14, 262, "e", "e", h=k.fh(.8))


@g("\u0111", "l")                                # đ
def dbar(k):
    d(k)
    k.beam(k.W(180), k.W(460) + k.e + 16, 632, "e", "e", h=k.fh(.7))


def _lbar(k, cx, y, s=1.0):
    q_ = 128 * s
    w = k.fw(.62)
    t_ = k.h * .46
    k.add(poly(cx - q_, y - 92 - t_, cx + q_, y + 92 - t_ * .9, cx + q_, y + 92 + t_, cx - q_, y - 92 + t_ * .9))


@g("\u0141")                                     # Ł
def LSLASH(k):
    L(k)
    _lbar(k, k.w / 2 + 24, 370, 1.35)


@g("\u0142", "l")                                # ł
def lslash(k):
    w = k.w
    k.path([(w / 2, ASC), (w / 2, k.B), (w + k.W(74), k.B)], "L", "ff", main=0)
    _lbar(k, w / 2, 410)


@g("\u014a")                                     # Ŋ
def ENG(k):
    W, w = k.W(640), k.w
    k.post(w / 2, 0, CAP, "j", "f", main=True)
    k.path([(-k.e, k.T), (W - w / 2, k.T), (W - w / 2, k.D + 30), (W * .42, k.D + 30)], "LL", "ef")


@g("\u014b", "l")                                # ŋ
def eng(k):
    W, w = k.W(455), k.w
    k.post(w / 2, 0, XH, "j", "f", main=True)
    k.path([(-k.e, k.T), (W - w / 2, k.T), (W - w / 2, k.D), (W * .36, k.D)], "LL", "ef")


@g("\u017f", "l")                                # ſ
def longs(k):
    W, w = k.W(330), k.w
    x_ = w / 2 + 20
    k.path([(W, k.AT), (x_, k.AT), (x_, 0)], "L", "ff", main=1)
    k.beam(-12, x_, k.T, "e", "j")


@g("\u013f")                                     # Ŀ
def LDOT(k):
    L(k)
    k.dot(k.W(470) - pr(k) - 20, 400, pr(k), "p")


@g("\u0140", "l")                                # ŀ
def ldot(k):
    l(k)
    k.dot(k.w + 62 + pr(k), 370, pr(k), "p")


def _shift(k, dx, fn):
    i0 = len(k.ops)
    fn(k)
    k.ops[i0:] = [xform(op_, lambda x_, y_: (x_ + dx, y_)) for op_ in k.ops[i0:]]


@g("\u0132")                                     # Ĳ
def IJ(k):
    I(k)
    _shift(k, k.W(350) + 70, J)


@g("\u0133", "l")                                # ĳ
def ij(k):
    i(k)
    _shift(k, k.w + k.W(128) + 96, j)


@g("\u0149", "l")                                # ŉ
def napos(k):
    _qt(k, [66], CAP - pr(k))
    _shift(k, 150 + k.e + 48, n)


@g("\u0192", "l")                                # ƒ
def florin(k):
    W, w = k.W(420), k.w
    x_ = k.W(130) + w / 2
    k.path([(W, k.AT), (x_, k.AT), (x_, k.D), (0, k.D)], "LL", "ff", main=1)
    k.beam(k.W(40), W - 30, k.T - 40, "e", "e")


# ================================================================ Latin-1 符號、貨幣

@g("\u00a2", "l")
def cent(k):
    W, w = k.W(420), k.w
    c(k)
    q_ = w * .62
    x_ = W * .60
    k.add(rect(x_ - q_ / 2, XH - 6, x_ + q_ / 2, XH + 90), rect(x_ - q_ / 2, -90, x_ + q_ / 2, 6))


@g("\u00a3", "d")
def pound(k):
    W, w = k.W(540), k.w
    x_ = k.W(80) + w / 2
    k.path([(W - 20, k.T), (x_, k.T), (x_, k.B)], "X", "fj", main=1)
    k.beam(0, W - k.W(90), k.M - 10, "e", "e"), k.beam(0, W, k.B, "e", "f")


@g("\u00a4", "d")
def currency(k):
    r_, c_ = 170, 250
    w = min(k.fw(.74), 100)
    for a_, b_ in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
        x_, y_ = c_ + a_ * 100, AXIS + b_ * 100
        X_, Y_ = c_ + a_ * 225, AXIS + b_ * 225
        q_ = w * .5
        k.add(poly(x_ - a_ * 0 + q_ * b_, y_ - q_ * a_, X_ + q_ * b_, Y_ - q_ * a_, X_ - q_ * b_, Y_ + q_ * a_, x_ - q_ * b_, y_ + q_ * a_))
    k.ring(c_, AXIS, r_, r_, w, w * .9)


@g("\u00a5", "d")
def yen(k):
    W, w = k.W(600), k.w
    Y(k)
    k.beam(k.W(90), W - k.W(90), 246, "e", "e", h=k.fh(.72)), k.beam(k.W(90), W - k.W(90), 96, "e", "e", h=k.fh(.72))


@g("\u20ac", "d")
def euro(k):
    W, w = k.W(570), k.w
    x_ = k.W(60)
    k.path([(W, k.T), (x_ + w / 2, k.T), (x_ + w / 2, k.B), (W, k.B)], "XX", "ff", main=1)
    q_ = k.fh(.62)
    k.beam(0, W - k.W(110), 424, "e", "e", h=q_), k.beam(0, W - k.W(110), 276, "e", "e", h=q_)


@g("\u20a9", "d")                                # ₩
def won(k):
    W_(k)
    k.beam(-40, k.W(910) + 40, 330, "e", "e", h=k.fh(.7))


@g("\u20b9", "d")                                # ₹
def rupee(k):
    W, w = k.W(530), k.w
    h_ = k.fh(.86)
    k.beam(0, W, CAP - h_ / 2, "e", "e", h=h_)
    k.beam(0, W, 500, "e", "e", h=h_ * .86)
    k.path([(k.W(40), CAP - h_ / 2), (W - k.W(60) - w / 2, CAP - h_ / 2), (W - k.W(60) - w / 2, 350), (k.W(20), 350)], "LL", "je", h=h_)
    k.diag(W - w * .6, 0, k.W(140), 350, w * .95) if k.st.key not in ("bolt",) else k.bolt(W - w * .6, 0, k.W(140), 350, w * .9, j=18)


@g("\u20ba", "d")                                # ₺
def lira(k):
    W, w = k.W(520), k.w
    x_ = k.W(100) + w / 2
    k.path([(x_, CAP), (x_, k.B), (W - w / 2, k.B), (W - w / 2, 300)], "LL", "ff", main=0)
    t_ = k.h * .34
    for y_ in (330, 480):
        k.add(poly(0, y_ - 40 - t_, k.W(400), y_ + 70 - t_, k.W(400), y_ + 70 + t_, 0, y_ - 40 + t_))


@g("\u20bd", "d")                                # ₽
def ruble(k):
    W, w = k.W(600), k.w
    x_ = k.W(70)
    k.post(x_ + w / 2, 0, CAP, "j", "f", main=True)
    k.path([(x_, k.T), (W - w / 2, k.T), (W - w / 2, k.M - 6), (0, k.M - 6)], "LL", "je")
    k.beam(0, W - k.W(150), 150, "e", "e", h=k.fh(.8))


@g("\u20bf", "d")                                # ₿
def bitcoin(k):
    B(k)
    q_ = k.fw(.5)
    for x_ in (k.W(210), k.W(350)):
        k.add(rect(x_ - q_ / 2, CAP - 10, x_ + q_ / 2, CAP + 90), rect(x_ - q_ / 2, -90, x_ + q_ / 2, 10))


@g("\u20ab", "l")                                # ₫
def dong(k):
    dbar(k)
    k.beam(20, k.W(460), -110, "e", "e", h=k.fh(.7))


@g("\u00a7", "u")
def section(k):
    W, w = k.W(470), k.fw(.86)
    h_ = min(k.fh(.8), 92)
    ys = [780 - h_ / 2, 520, 180, -80 + h_ / 2]
    k.path([(W - 10, ys[0]), (w / 2, ys[0]), (w / 2, ys[1]), (W - w / 2, ys[1]), (W - w / 2, ys[2] + 0)], "LSL", "fj", w=w, h=h_)
    k.path([(w / 2, ys[1]), (w / 2, ys[2]), (W - w / 2, ys[2]), (W - w / 2, ys[3]), (10, ys[3])], "LSL", "jf", w=w, h=h_)


@g("\u00b6", "u")
def pilcrow(k):
    W, w = k.W(560), k.fw(.74)
    x1, x2 = W - w / 2 - 20, W - w * 1.5 - 90
    k.add(rect(x1 - w / 2, -110, x1 + w / 2, CAP), rect(x2 - w / 2, -110, x2 + w / 2, CAP))
    k.beam(x2, W, CAP - k.h * .35, "j", "e", h=k.fh(.7))
    R_ = (CAP - 300) / 2
    c_ = __import__("tb_engine").C(x2, 300).l(x2, CAP).l(x2 - 30, CAP)
    if k.st.key in ("base", "leaf", "split", "star"):
        c_.arc(x2 - 30, 300 + R_, R_, R_, 90, 270)
    else:
        c_.l(x2 - 30 - R_ * .7, CAP, x2 - 30 - R_, CAP - R_ * .35, x2 - 30 - R_, 300 + R_ * .35, x2 - 30 - R_ * .7, 300)
    k.add(c_.d)


@g("\u00ac", "m")
def notsign(k):
    k.path([(0, AXIS + 80), (520 - k.w / 2, AXIS + 80), (520 - k.w / 2, AXIS - 150)], "0", "ej")


@g("\u00b0", "u")
def degree(k):
    q_ = min(k.fw(.56), 78)
    k.ring(140, CAP - 130, 140, 140, q_, q_)


@g("\u22c6", "m")
def sstar(k):
    k.add(star(170, AXIS, 175))


@g("\u2605", "u")
def bstar(k):
    k.add(star(330, 330, 350))


@g("\u2606", "u")
def wstar(k):
    k.add(star(330, 330, 350))
    k.cut(star(330, 330, 205))


@g("\u2726", "u")
def star4(k):
    k.add(star(300, 350, 350, .34, 4))
