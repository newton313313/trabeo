# -*- coding: utf-8 -*-
"""Trabeo 的希臘字母、數學符號、黑板粗體、上下標、分數。"""
import unicodedata

import tb_latin as L
from tb_engine import ASC, AXIS, CAP, DSC, XH, C, ellipse, poly, rect, star, tmap
from tb_latin import mirror, xform

G = {}
_g = L.g


def g(chars, case="u"):
    def deco(fn):
        for ch in (chars if isinstance(chars, (list, tuple)) else [chars]):
            assert ch not in G and ch not in L.G, (ch, hex(ord(ch)))
            G[ch] = (fn, case)
        return fn
    return deco


def alias(dst, src, case=None):
    fn, c_ = {**L.G, **G}[src]
    assert dst not in G and dst not in L.G, dst
    G[dst] = (fn, case or c_)


ROUND = ("base", "leaf", "split", "star")

# ================================================================ 希臘大寫（和拉丁同形的直接沿用）
for a_, b_ in zip("\u0391\u0392\u0395\u0396\u0397\u0399\u039a\u039c\u039d\u039f\u03a1\u03a4\u03a5\u03a7", "ABEZHIKMNOPTYX"):
    alias(a_, b_)


@g("\u0393")                                     # Γ
def Gamma(k):
    W, w = k.W(480), k.w
    k.term = "block"
    k.post(w / 2, 0, CAP, "j", "f", main=True), k.beam(-k.e, W, k.T, "e", "f")


def _tri(k, W, H, t_, tb, inv=False, y0=0):
    """三角框：t_ 斜邊水平寬、tb 底樑厚。"""
    k.add(poly(0, y0, W, y0, W / 2 + t_ * .52, y0 + H, W / 2 - t_ * .52, y0 + H))
    s_ = (W / 2 - t_ * .52) / H                     # 外側斜率
    yi = y0 + tb
    xi = s_ * tb + t_
    half = W / 2 - xi
    if half > 8:
        k.cut(poly(xi, yi, W - xi, yi, W / 2, yi + half / s_))
    if inv:
        k.ops = [xform(op_, lambda x_, y_: (x_, 2 * y0 + H - y_)) for op_ in k.ops]


@g(["\u0394", "\u2206"])                         # Δ ∆
def Delta(k):
    _tri(k, k.W(680), CAP, k.w * 1.0, k.fh(.92))


@g("\u2207")                                     # ∇
def nabla(k):
    _tri(k, k.W(680), CAP, k.w * 1.0, k.fh(.92), inv=True)


@g(["\u0398", "\u03f4"])                         # Θ ϴ
def Theta(k):
    W, w = k.W(640), k.w
    k.path([(W - w / 2, k.T), (W - w / 2, k.B), (w / 2, k.B), (w / 2, k.T)], "XXXX", closed=True, main=2)
    k.slit_x = W / 2
    q_ = 26 if k.st.key != "line" else 60
    k.beam(w + q_, W - w - q_, CAP / 2, "e", "e", h=min(k.h, 118))


@g("\u039b")                                     # Λ
def Lambda(k):
    W, w = k.W(620), k.w
    k.leg(w * .5, 0, W / 2 - w * .06, CAP, w * .98, kind="r", main=True, solid=True)
    k.leg(W - w * .5, 0, W / 2 + w * .06, CAP, w * .98, kind="r", solid=True)
    k.slit_x = W / 2


@g("\u039e")                                     # Ξ：三道平行橫樑
def Xi(k):
    W = k.W(540)
    k.term = "block"
    k.slit_x = W / 2
    k.beam(0, W, k.T, "f", "f"), k.beam(k.W(60), W - k.W(60), k.M, "e", "e"), k.beam(0, W, k.B, "f", "f")


@g(["\u03a0"])                                   # Π
def Pi(k):
    W, w = k.W(620), k.w
    k.slit_x = W / 2
    k.post(w / 2, 0, CAP, "j", "f", main=True), k.post(W - w / 2, 0, CAP, "j", "f"), k.beam(-k.e - 10, W + k.e + 10, k.T, "e", "e")


def _sigma(k, W, y0, y1, w, h):
    ym = (y0 + y1) / 2
    k.beam(0, W, y1 - h / 2, "j", "f", h=h, row="t"), k.beam(0, W, y0 + h / 2, "j", "f", h=h, row="b")
    x1 = W * .50
    k.add(poly(0, y1 - h * .9, w * 1.06, y1 - h * .9, x1 + w * .42, ym, w * 1.06, y0 + h * .9, 0, y0 + h * .9, x1 - w * .66, ym))
    k.add(rect(0, y1 - h, w * 1.06, y1 - h * .5), rect(0, y0 + h * .5, w * 1.06, y0 + h))


@g("\u03a3")                                     # Σ
def Sigma(k):
    k.term = "block"
    _sigma(k, k.W(560), 0, CAP, k.w, k.h)
    k.slit_x = k.W(560) * .17                    # 剖縫避開折點，免得切出孤立的小三角


@g("\u03a6")                                     # Φ：一根中豎貫穿
def Phi(k):
    W, w = k.W(740), k.w
    a, b_ = 110, CAP - 110
    k.path([(W - w / 2, b_ - k.h / 2), (W - w / 2, a + k.h / 2), (w / 2, a + k.h / 2), (w / 2, b_ - k.h / 2)], "LSLS" if k.st.R else "XXXX", closed=True)
    k.post(W / 2, 0, CAP, "f", "f", main=True)


@g("\u03a8")                                     # Ψ
def Psi(k):
    W, w = k.W(760), k.w
    y_ = 200 + k.h / 2
    k.path([(w / 2, CAP), (w / 2, y_), (W - w / 2, y_), (W - w / 2, CAP)], "LS")
    k.post(W / 2, 0, CAP, "f", "f", main=True)


@g(["\u03a9", "\u2126"])                         # Ω
def Omega(k):
    W, w = k.W(680), k.w
    o_ = k.W(56)
    y_ = 150
    xs = o_ + w / 2
    k.slit_x = W / 2
    k.path([(xs, k.B), (xs, k.T), (W - xs, k.T), (W - xs, k.B)], "XX", "jj", main=0)
    k.beam(-10, xs + w / 2 + 22, k.B, "e", "e"), k.beam(W - xs - w / 2 - 22, W + 10, k.B, "e", "e")


@g("\u2127")                                     # ℧
def mho(k):
    Omega(k)
    k.ops = [xform(op_, lambda x_, y_: (x_, CAP - y_)) for op_ in k.ops]


@g("\u03dc")                                     # Ϝ digamma
def Digamma(k):
    L.F(k)


# ================================================================ 希臘小寫
for a_, b_ in zip("\u03bf", "o"):
    alias(a_, b_)


@g("\u03b1", "l")                                # α：單層，右柱上下都翹出去
def alpha(k):
    W, w, h = k.W(465), k.w, k.h
    k.path([(W, k.T), (w / 2, k.T), (w / 2, k.B), (W, k.B)], "XX", "jj") if False else None
    x_ = W - w / 2
    k.path([(x_, k.T), (w / 2, k.T), (w / 2, k.B), (x_, k.B)], "XX", "jj")
    if k.st.key in ("line",):
        k.diag(x_, k.h, W + 40, XH), k.diag(W + 66, 0, x_, k.h * 3)
    else:
        k.add(poly(x_ - w / 2, 0, x_ + w / 2, 0, x_ + w / 2, k.M, x_ + w / 2 + 62, XH, x_ - w / 2 + 40, XH, x_ - w / 2, k.M + 30))
        k.slit_x = x_
        k.beam(x_, W + 76, k.B, "j", "e")
    k.anchor["top"] = W / 2


@g("\u03b2", "l")                                # β
def beta(k):
    W, w = k.W(480), k.w
    k.path([(w / 2, DSC), (w / 2, k.AT), (W - 26 - w / 2, k.AT), (W - 26 - w / 2, 400), (w / 2, 400)], "XXS", "fj", main=0)
    k.path([(w, 400), (W - w / 2, 400), (W - w / 2, k.B), (w / 2, k.B)], "XX", "jj")


@g("\u03b3", "l")                                # γ
def gamma(k):
    W, w = k.W(480), k.w
    y_ = 90
    k.leg(W / 2 - w * .10, y_ - 60, w * .5, XH, w * .94, kind="S", solid=True)
    k.leg(W / 2 + w * .10, y_ - 60, W - w * .5, XH, w * .94, kind="S", solid=True)
    k.post(W / 2, DSC, y_ + 20, "j", "f", main=True)


@g("\u03b4", "l")                                # δ
def delta(k):
    W, w = k.W(465), k.w
    k.path([(W - w / 2, k.T - 30), (W - w / 2, k.B), (w / 2, k.B), (w / 2, k.T - 30)], "XXXS", closed=True, main=2)
    x_ = k.W(70)
    if k.st.key in ("line", "step", "bolt"):
        k.path([(W - 10, k.AT), (x_ + w / 2, k.AT), (x_ + w / 2, k.T - 30)], "0", "fj")
    else:
        k.beam(x_, W - 10, k.AT, "j", "f")
        k.add(poly(x_, ASC - k.h - 1, x_, ASC, x_ + w, ASC, x_ + w * 1.1, ASC - k.h, W - w * .3, k.T - 30, W - w * 1.4, k.T - 30))


@g("\u03b5", "l")                                # ε：三道短橫，左邊兩個小彎
def epsilon(k):
    W, w = k.W(400), k.w
    k.term = "fan"
    k.path([(W, k.T), (w / 2 + 12, k.T), (w / 2 + 12, k.M), (W - 56, k.M)], "XS", "fe", main=1)
    k.path([(W - 56, k.M), (w / 2 - 12, k.M), (w / 2 - 12, k.B), (W, k.B)], "SX", "jf")
    q_ = 40 if k.st.R else 64
    k.cut(poly(-30, k.M - q_, w * .44, k.M, -30, k.M + q_)) if k.st.key != "line" else None
    k.slit_x = w / 2 + 14


def _tail(k, W, xr, kk="S"):
    """ζ ξ ς 的尾巴：底樑右端轉下去勾回來。"""
    w = k.w
    k.path([(W * .45, k.B), (W - w / 2, k.B), (W - w / 2, k.D), (xr, k.D)], "XX", "jf")


@g("\u03b6", "l")                                # ζ
def zeta(k):
    W, w = k.W(420), k.w
    k.beam(10, W - 6, k.AT, "f", "j")
    d = {"line": 9, "star": w * .24}.get(k.st.key, 0)
    k.leg(w / 2 + (d if k.st.key == "line" else 0), 250, W - w * .55 - d, ASC - k.fh(.5), kind="S", solid=True)
    k.path([(w / 2, 260), (w / 2, k.B), (W * .6, k.B)], "X", "jj", main=0)
    _tail(k, W, W * .36)


@g("\u03b7", "l")                                # η
def eta(k):
    W, w = k.W(455), k.w
    k.post(w / 2, 0, XH, "j", "f", main=True)
    k.path([(-k.e, k.T), (W - w / 2, k.T), (W - w / 2, DSC)], "X", "ef")


@g("\u03b8", "l")                                # θ
def theta(k):
    W, w = k.W(470), k.w
    k.path([(W - w / 2, k.AT), (W - w / 2, k.B), (w / 2, k.B), (w / 2, k.AT)], "XXXX", closed=True, main=2)
    k.beam(w / 2, W - w / 2, (k.AT + k.B) / 2, "j", "j", h=k.fh(.86))


@g("\u03b9", "l")                                # ι
def iota(k):
    w = k.w
    k.path([(w / 2, XH), (w / 2, k.B), (w + k.W(74), k.B)], "X", "ff", main=0)
    k.anchor["top"] = w / 2


alias("\u03ba", "\u0138")


@g("\u03bb", "l")                                # λ
def lam(k):
    W, w = k.W(500), k.w
    k.leg(W - w * .5, 0, w * .62, ASC, kind="S", solid=k.st.key != "leaf", main=True)
    lf = k.st.key == "leaf"
    k.leg(w * .5, 0, W * .5 - w * (.2 if lf else .06), 312 if lf else 352, w * .94, kind="r", solid=True)


@g(["\u03bc", "\u00b5"], "l")                    # μ µ
def mu(k):
    W, w = k.W(455), k.w
    k.post(w / 2, DSC, XH, "f", "f", main=True)
    k.beam(w / 2, W - w / 2, k.B, "j", "j")
    k.post(W - w / 2, 0, XH, "f", "j")
    k.beam(W - w / 2, W + k.e, k.B, "j", "e")


@g("\u03bd", "l")                                # ν：兩筆直斜、左上出頭（v 是兩筆彎）
def nu(k):
    W, w = k.W(480), k.w
    x_ = W / 2
    k.diag(x_ - w * .06, 0, w * .5, XH, w * .92), k.diag(x_ + w * .06, 0, W - w * .5, XH, w * .92)
    k.beam(-k.e, w * .6, k.T, "e", "j")
    k.slit_x = x_


@g("\u03be", "l")                                # ξ
def xi(k):
    W, w = k.W(430), k.w
    ym = 410
    k.path([(W - 10, k.AT), (w / 2 + 14, k.AT), (w / 2 + 14, ym), (W - 40, ym)], "XS", "fe")
    k.path([(W - 60, ym), (w / 2, ym), (w / 2, k.B), (W * .6, k.B)], "SX", "jj", main=1)
    _tail(k, W, W * .36)


@g("\u03c0", "l")                                # π
def pi(k):
    W, w = k.W(560), k.w
    x0, x1 = k.W(46) + w / 2, W - k.W(80) - w / 2
    k.post(x0, 0, XH, "j", "f", main=True)
    k.path([(x1, k.T), (x1, k.B), (W + 6, k.B)], "X", "je")
    k.beam(-10, W + 10, k.T, "e", "e")


@g("\u03c1", "l")                                # ρ
def rho(k):
    W, w = k.W(460), k.w
    k.path([(w / 2, DSC), (w / 2, k.T), (W - w / 2, k.T), (W - w / 2, k.B), (w / 2, k.B)], "XXX", "fj", main=0)


@g("\u03c3", "l")                                # σ
def sigma(k):
    W, w = k.W(455), k.w
    k.path([(W - w / 2, k.T), (W - w / 2, k.B), (w / 2, k.B), (w / 2, k.T)], "0XXX", closed=True, main=2)
    k.beam(W / 2, W + k.W(92), k.T, "j", "f")
    k.anchor["top"] = W / 2


@g("\u03c2", "l")                                # ς
def fsigma(k):
    W, w = k.W(420), k.w
    k.term = "fan"
    k.path([(W, k.T), (w / 2, k.T), (w / 2, k.B), (W * .6, k.B)], "XX", "fj", main=1)
    _tail(k, W, W * .36)


@g("\u03c4", "l")                                # τ
def tau(k):
    W, w = k.W(440), k.w
    x_ = W / 2 - 14
    k.path([(x_, k.T), (x_, k.B), (x_ + w / 2 + k.W(74), k.B)], "X", "jf", main=0)
    k.beam(0, W, k.T, "e", "e")


@g("\u03c5", "l")                                # υ
def upsilon(k):
    W, w = k.W(455), k.w
    k.path([(w / 2, XH), (w / 2, k.B), (W - w / 2, k.B), (W - w / 2, XH)], "XX", "ff", main=0)
    k.beam(-k.e, w / 2, k.T - 0, "e", "j") if k.st.key in ("base", "line") else None
    k.slit_x = W / 2


@g("\u03d5", "l")                                # ϕ：直的，中豎貫穿
def phi_s(k):
    W, w = k.W(640), k.w
    k.path([(W - w / 2, k.T), (W - w / 2, k.B), (w / 2, k.B), (w / 2, k.T)], "XSXS", closed=True)
    k.post(W / 2, DSC, ASC, "f", "f", main=True)


@g("\u03c6", "l")                                # φ：開口的一筆繞圈
def phi(k):
    W, w = k.W(640), k.w
    k.path([(k.W(200), k.T), (w / 2, k.T), (w / 2, k.B), (W - w / 2, k.B), (W - w / 2, k.T), (W / 2, k.T), (W / 2, DSC)], "SXXXX", "ff", main=5)
    k.anchor["top"] = W / 2


@g("\u03c7", "l")                                # χ
def chi(k):
    W, w = k.W(500), k.w
    y0 = DSC
    H_ = XH - y0
    if k.st.key in ("base", "split", "star", "leaf"):
        m_ = y0 + H_ / 2
        for s_ in (1, -1):
            xo, xi_ = W / 2 - s_ * (W / 2 - w * .5), W / 2 - s_ * w * .14
            k.leg(xi_, m_ - 30, xo, XH, w * .94, kind="S", solid=True), k.leg(xo, y0, xi_, m_ + 30, w * .94, kind="S", solid=True)
    else:
        k.diag(w * .5, y0, W - w * .5, XH, w * .9), k.diag(W - w * .5, y0, w * .5, XH, w * .9)
    k.slit_x = W / 2


@g("\u03c8", "l")                                # ψ
def psi(k):
    W, w = k.W(680), k.w
    k.path([(w / 2, XH), (w / 2, k.B), (W - w / 2, k.B), (W - w / 2, XH)], "XS", "ff")
    k.post(W / 2, DSC, ASC - 60, "f", "f", main=True)


def _omega(k, bar):
    W, w = k.W(730), k.w
    q_ = k.W(66)
    if not bar:
        k.path([(w + q_, k.T), (w / 2, k.T), (w / 2, k.B), (W - w / 2, k.B), (W - w / 2, k.T), (W - w - q_, k.T)], "XXXX", "ff", main=1)
    else:
        k.path([(w / 2 + 20, k.T), (w / 2, k.T), (w / 2, k.B), (W - w / 2, k.B), (W - w / 2, k.T), (W - w / 2 - 20, k.T)][1:5], "XX", "jj", main=0)
        k.beam(-k.e, W + k.e, k.T, "e", "e")
    k.post(W / 2, 0, 330, "f", "j")
    k.slit_x = W / 2


@g("\u03c9", "l")                                # ω：兩端向內勾（和 w 分開）
def omega(k):
    _omega(k, False)


@g("\u03d6", "l")                                # ϖ
def varpi(k):
    _omega(k, True)


@g("\u03d1", "l")                                # ϑ
def vartheta(k):
    W, w = k.W(520), k.w
    xr = W - k.W(50) - w / 2
    k.path([(w / 2 - 6, 330), (w / 2 - 6, k.B), (xr, k.B), (xr, k.AT), (k.W(150) + w / 2 - 20, k.AT), (k.W(150) + w / 2 - 20, 370), (W + 14, 370)], "XXXXS", "fe", main=2)


@g("\u03f5", "l")                                # ϵ
def lunate(k):
    W, w = k.W(405), k.w
    k.path([(W, k.T), (w / 2, k.T), (w / 2, k.B), (W, k.B)], "XX", "ee", main=1)
    k.beam(w / 2, W - 6, k.M, "j", "e", h=k.fh(.86))


@g("\u03f1", "l")                                # ϱ
def varrho(k):
    W, w = k.W(460), k.w
    k.path([(W - 10, k.D), (w / 2, k.D), (w / 2, k.T), (W - w / 2, k.T), (W - w / 2, k.B), (w / 2, k.B)], "XXXX", "fj", main=1)


@g("\u03f0", "l")                                # ϰ
def varkappa(k):
    W, w = k.W(560), k.w
    L.x(k)
    i_ = len(k.ops)
    k.ops = [xform(op_, lambda x_, y_: (x_ + 50, y_)) for op_ in k.ops]
    k.slit_x = k.W(480) / 2 + 50
    k.beam(0, 50 + w * .6, k.B, "f", "j"), k.beam(50 + k.W(480) - w * .6, 100 + k.W(480), k.T, "j", "f")


@g("\u03dd", "l")                                # ϝ
def digamma(k):
    W, w = k.W(400), k.w
    k.path([(W, k.T), (w / 2, k.T), (w / 2, DSC)], "X", "ff", main=1), k.beam(w / 2, W - 50, k.B + 60, "j", "f")


@g("\u037e", "l")                                # 希臘問號
def gquestion(k):
    L.semicolon(k)


alias("\u0387", "\u00b7")

# ================================================================ 運算符號（case m：k.h 是符號筆寬）
OW = 500                                         # 一般運算符號的寬度


def _hb(k, x0, x1, y, h=None):
    k.beam(x0, x1, y, "e", "e", h=k.h if h is None else h, row="m")


def _vb(k, x, y0, y1, w=None):
    w = k.w if w is None else w
    k.add(rect(x - w / 2, y0, x + w / 2, y1))


def _tok(k):                                     # 關係符號的筆寬：密一點時細一點
    return min(k.h, 90)


@g("+", "m")
def plus(k):
    _hb(k, 0, OW, AXIS), _vb(k, OW / 2, AXIS - OW / 2, AXIS + OW / 2)


@g("\u2212", "m")
def minus(k):
    _hb(k, 0, OW, AXIS)


@g("\u00b1", "m")
def pm(k):
    y_ = AXIS + 66
    _hb(k, 0, OW, y_), _vb(k, OW / 2, y_ - 215, y_ + 235), _hb(k, 0, OW, AXIS - 262)


@g("\u2213", "m")
def mp(k):
    y_ = AXIS - 66
    _hb(k, 0, OW, y_), _vb(k, OW / 2, y_ - 235, y_ + 215), _hb(k, 0, OW, AXIS + 262)


def _x(k, cx, cy, r_, t_):
    q_ = t_ * .7071
    k.add(poly(cx - r_, cy - r_ + q_, cx - r_ + q_, cy - r_, cx + r_, cy + r_ - q_, cx + r_ - q_, cy + r_))
    k.add(poly(cx + r_ - q_, cy - r_, cx + r_, cy - r_ + q_, cx - r_ + q_, cy + r_, cx - r_, cy + r_ - q_))


@g("\u00d7", "m")
def times(k):
    _x(k, 215, AXIS, 215, k.h * 1.05)


@g("\u00f7", "m")
def divide(k):
    _hb(k, 0, OW, AXIS)
    q_ = min(66, k.fh(.72))
    k.dot(OW / 2, AXIS + 190, q_), k.dot(OW / 2, AXIS - 190, q_)


@g("\u2217", "m")
def astop(k):
    if k.st.key == "line":
        L.asterisk(k)
        k.ops = [xform(op_, lambda x_, y_: (x_, y_ - (CAP - 150) + AXIS)) for op_ in k.ops]
    else:
        k.add(star(170, AXIS - 8, 178))


@g("\u2218", "m")
def compose_(k):
    k.ring(130, AXIS, 130, 130, min(k.h, 74))


@g("\u2219", "m")
def bulletop(k):
    k.dot(80, AXIS, 80)


def _circled(k, R=300):
    t_ = min(k.h, 84)
    k.ring(R, AXIS, R, R, t_)
    return R, t_


@g("\u2295", "m")
def oplus(k):
    R, t_ = _circled(k)
    k.add(rect(t_ * .6, AXIS - t_ / 2, 2 * R - t_ * .6, AXIS + t_ / 2), rect(R - t_ / 2, AXIS - R + t_ * .6, R + t_ / 2, AXIS + R - t_ * .6))


@g("\u2296", "m")
def ominus(k):
    R, t_ = _circled(k)
    k.add(rect(t_ * .6, AXIS - t_ / 2, 2 * R - t_ * .6, AXIS + t_ / 2))


@g("\u2297", "m")
def otimes(k):
    R, t_ = _circled(k)
    _x(k, R, AXIS, (R - t_ * .55) * (.7071 if k.st.key in ROUND else .86) + t_ * .22, t_)


@g("\u2298", "m")
def oslash_(k):
    R, t_ = _circled(k)
    r_ = (R - t_ * .55) * (.7071 if k.st.key in ROUND else .86) + t_ * .22
    q_ = t_ * .7071
    k.add(poly(R - r_, AXIS - r_ + q_, R - r_ + q_, AXIS - r_, R + r_, AXIS + r_ - q_, R + r_ - q_, AXIS + r_))


@g("\u2299", "m")
def odot(k):
    R, t_ = _circled(k)
    k.dot(R, AXIS, 82)


def _box(k, R=270):
    t_ = min(k.h, 84)
    k.add(rect(0, AXIS - R, t_, AXIS + R), rect(2 * R - t_, AXIS - R, 2 * R, AXIS + R), rect(0, AXIS - R, 2 * R, AXIS - R + t_), rect(0, AXIS + R - t_, 2 * R, AXIS + R))
    return R, t_


@g(["\u25a1", "\u25fb"], "m")
def square(k):
    _box(k)


@g("\u229e", "m")
def boxplus(k):
    R, t_ = _box(k)
    k.add(rect(0, AXIS - t_ / 2, 2 * R, AXIS + t_ / 2), rect(R - t_ / 2, AXIS - R, R + t_ / 2, AXIS + R))


@g("\u22a0", "m")
def boxtimes(k):
    R, t_ = _box(k)
    _x(k, R, AXIS, R - t_ * .3, t_)


@g(["\u25a0", "\u220e"], "m")
def bsquare(k):
    k.add(rect(0, AXIS - 250, 500, AXIS + 250))


@g("\u25c7", "m")
def diamond(k):
    k.add(poly(280, AXIS - 300, 560, AXIS, 280, AXIS + 300, 0, AXIS))
    t_ = min(k.h, 84) * 1.42
    k.cut(poly(280, AXIS - 300 + t_, 560 - t_ * .93, AXIS, 280, AXIS + 300 - t_, t_ * .93, AXIS))


@g("\u25c6", "m")
def bdiamond(k):
    k.add(poly(280, AXIS - 300, 560, AXIS, 280, AXIS + 300, 0, AXIS))


@g("\u25b3", "m")
def tri_up(k):
    _tri(k, 620, 540, min(k.w, 90) * 1.25, min(k.h, 84), y0=AXIS - 270)


@g("\u25bd", "m")
def tri_dn(k):
    _tri(k, 620, 540, min(k.w, 90) * 1.25, min(k.h, 84), y0=AXIS - 270, inv=True)


@g("\u25b2", "m")
def btri_up(k):
    k.add(poly(0, AXIS - 260, 600, AXIS - 260, 300, AXIS + 260))


@g("\u25bc", "m")
def btri_dn(k):
    k.add(poly(0, AXIS + 260, 300, AXIS - 260, 600, AXIS + 260))


@g(["\u22b2", "\u25c1"], "m")
def tri_l(k):
    _tri(k, 560, 520, min(k.w, 90) * 1.25, min(k.h, 84), y0=0)
    k.ops = [xform(op_, lambda x_, y_: (520 - y_, AXIS - 280 + x_)) for op_ in k.ops]


@g(["\u22b3", "\u25b7"], "m")
def tri_r(k):
    tri_l(k)
    mirror(k, 520)


@g("\u25cb", "m")
def circ(k):
    k.ring(290, AXIS, 290, 290, min(k.h, 84))


@g("\u25cf", "m")
def bcirc(k):
    k.add(ellipse(270, AXIS, 270))


# ---------------------------------------------------------------- 關係
def _neg(k, W, y0=AXIS - 300, y1=AXIS + 300, lean=130):
    """否定斜線：周圍挖白，斜線最後畫。"""
    c_ = W / 2
    t_ = min(k.h, 90) * .92
    g_ = 20 if k.st.key != "line" else 16
    k.cut(poly(c_ - lean - t_ / 2 - g_, y0, c_ - lean + t_ / 2 + g_, y0, c_ + lean + t_ / 2 + g_, y1, c_ + lean - t_ / 2 - g_, y1))
    k.add(poly(c_ - lean - t_ / 2, y0, c_ - lean + t_ / 2, y0, c_ + lean + t_ / 2, y1, c_ + lean - t_ / 2, y1))


def _bars(k, n, W=OW, gap=None, y=AXIS, t_=None):
    t_ = _tok(k) if t_ is None else t_
    gap = {2: 176, 3: 164}.get(n, 150) if gap is None else gap
    for i_ in range(n):
        _hb(k, 0, W, y + gap * (i_ - (n - 1) / 2), t_)


@g("=", "m")
def eq(k):
    _bars(k, 2)


@g("\u2260", "m")
def ne(k):
    _bars(k, 2), _neg(k, OW)


@g("\u2261", "m")
def equiv(k):
    _bars(k, 3)


@g("\u2262", "m")
def nequiv(k):
    _bars(k, 3), _neg(k, OW, AXIS - 340, AXIS + 340)


def _lt(k, W=480, y=AXIS, H=420, t_=None, x0=0):
    """小於：兩筆斜樑。t_ 是垂直厚度。"""
    t_ = k.h * 1.15 if t_ is None else t_
    a, b_ = y - H / 2, y + H / 2
    k.add(poly(x0, y - t_ * .5, x0 + W, a, x0 + W, a + t_, x0 + t_ * 1.1, y, x0 + W, b_ - t_, x0 + W, b_, x0, y + t_ * .5))


@g("<", "m")
def lt(k):
    _lt(k)


@g(">", "m")
def gt(k):
    _lt(k), mirror(k, 480)


def _le(k):
    t_ = _tok(k)
    _lt(k, 480, AXIS + 76, 380, t_ * 1.12), _hb(k, 0, 480, AXIS - 226, t_)


@g(["\u2264"], "m")
def le(k):
    _le(k)


@g(["\u2265"], "m")
def ge(k):
    _le(k), mirror(k, 480)


@g("\u2a7d", "m")
def leslant(k):
    t_ = _tok(k)
    _lt(k, 480, AXIS + 76, 360, t_ * 1.12)
    k.add(poly(0, AXIS - 60, 0, AXIS - 60 - t_ * 1.1, 480, AXIS - 236 - t_ * 1.1 + 6, 480, AXIS - 236 + 6))


@g("\u2a7e", "m")
def geslant(k):
    leslant(k), mirror(k, 480)


@g("\u226e", "m")
def nlt(k):
    _lt(k), _neg(k, 480)


@g("\u226f", "m")
def ngt(k):
    _lt(k), mirror(k, 480), _neg(k, 480)


@g("\u2270", "m")
def nle(k):
    _le(k), _neg(k, 480, AXIS - 350, AXIS + 330)


@g("\u2271", "m")
def nge(k):
    _le(k), mirror(k, 480), _neg(k, 480, AXIS - 350, AXIS + 330)


@g("\u226a", "m")
def ll(k):
    _lt(k, 330, t_=k.h * 1.2), _lt(k, 330, t_=k.h * 1.2, x0=275)


@g("\u226b", "m")
def gg(k):
    ll(k), mirror(k, 605)


def _sim(k, y=AXIS, h=None, W=OW, amp=None):
    h = _tok(k) if h is None else h
    k.wave(0, W, y, 62 if amp is None else amp, h)


@g(["~", "\u223c"], "m")
def sim(k):
    _sim(k, h=k.h * 1.08, amp=70)


@g("\u2241", "m")
def nsim(k):
    _sim(k, h=k.h * 1.08, amp=70), _neg(k, OW)


@g("\u2248", "m")
def approx(k):
    _sim(k, AXIS + 105), _sim(k, AXIS - 105)


@g("\u2249", "m")
def napprox(k):
    approx(k), _neg(k, OW, AXIS - 330, AXIS + 330)


@g("\u2243", "m")
def simeq(k):
    _sim(k, AXIS + 92), _hb(k, 0, OW, AXIS - 136, _tok(k))


@g("\u2245", "m")
def cong(k):
    t_ = min(_tok(k), 82)
    _sim(k, AXIS + 172, t_, amp=54), _hb(k, 0, OW, AXIS - 24, t_), _hb(k, 0, OW, AXIS - 176, t_)


@g("\u224d", "m")
def asymp(k):
    t_ = _tok(k)
    for s_ in (1, -1):
        y0 = AXIS + s_ * 200
        y1 = AXIS + s_ * 62
        c_ = C(0, y0).c(120, y1 - s_ * 20, OW - 120, y1 - s_ * 20, OW, y0)
        c_.l(OW, y0 + s_ * t_).c(OW - 120, y1 + s_ * (t_ * 1.0 - 20), 120, y1 + s_ * (t_ * 1.0 - 20), 0, y0 + s_ * t_)
        k.add(c_.d)


@g("\u2250", "m")
def doteq(k):
    _bars(k, 2, y=AXIS - 30), k.dot(OW / 2, AXIS + 220, 58)


@g("\u225c", "m")
def triangleq(k):
    _bars(k, 2, gap=160, y=AXIS - 90)
    k.add(poly(OW / 2 - 150, AXIS + 84, OW / 2 + 150, AXIS + 84, OW / 2, AXIS + 370))
    k.cut(poly(OW / 2 - 60, AXIS + 136, OW / 2 + 60, AXIS + 136, OW / 2, AXIS + 254))


@g("\u225f", "m")
def questeq(k):
    _bars(k, 2, gap=160, y=AXIS - 100)
    i_ = len(k.ops)
    small(k, "?", .48, OW / 2, AXIS + 74)


@g("\u2254", "m")
def coloneq(k):
    q_ = min(62, k.fh(.66))
    k.dot(q_, AXIS + 105, q_, "p"), k.dot(q_, AXIS - 105, q_, "p")
    i_ = len(k.ops)
    _bars(k, 2, W=460)
    k.ops[i_:] = [xform(op_, lambda x_, y_: (x_ + 2 * q_ + 66, y_)) for op_ in k.ops[i_:]]


@g("\u221d", "m")
def propto(k):
    from tb_engine import ribbon
    t_ = _tok(k)
    if k.st.key in ROUND:
        f_ = lambda t: t_
        a_ = 160
        for s_ in (1, -1):
            k.add(ribbon([(570, AXIS + s_ * a_), (430, AXIS + s_ * a_), (380, AXIS - s_ * a_), (200, AXIS - s_ * a_)], f_, n=12))
        k.add(ribbon([(201, AXIS - a_), (-15, AXIS - a_), (-15, AXIS + a_), (201, AXIS + a_)], f_, n=12))
    else:
        k.add(rect(0, AXIS - 175, t_, AXIS + 175), rect(0, AXIS - 175, 260, AXIS - 175 + t_), rect(0, AXIS + 175 - t_, 260, AXIS + 175))
        for s_ in (1, -1):
            k.add(poly(250 - t_ * .2, AXIS - s_ * 175, 250 + t_ * .75, AXIS - s_ * 175, 480, AXIS + s_ * 175, 480 - t_ * .95, AXIS + s_ * 175))
            k.add(rect(440, min(AXIS + s_ * 175, AXIS + s_ * (175 - t_)), 560, max(AXIS + s_ * 175, AXIS + s_ * (175 - t_))))


def _prec(k, eqv=False):
    t_ = _tok(k)
    W = 480
    y_ = AXIS + (76 if eqv else 0)
    H = 190 if eqv else 220
    for s_ in (1, -1):
        c_ = C(0, y_ + s_ * t_ * .42).c(200, y_ + s_ * t_ * .5, W - 90, y_ + s_ * (H * .5), W - t_ * .55, y_ + s_ * H)
        c_.l(W + t_ * .45, y_ + s_ * H).c(W, y_ + s_ * H * .25, 260, y_ - s_ * t_ * .42, 0, y_ - s_ * t_ * .42)
        k.add(c_.d)
    if eqv:
        _hb(k, 0, W, AXIS - 236, t_)


@g("\u227a", "m")
def prec(k):
    _prec(k)


@g("\u227b", "m")
def succ(k):
    _prec(k), mirror(k, 480)


@g("\u2aaf", "m")
def preceq(k):
    _prec(k, True)


@g("\u2ab0", "m")
def succeq(k):
    _prec(k, True), mirror(k, 480)


@g("\u2226", "m")
def nparallel(k):
    L.dvbar(k)
    _neg(k, k.w * 1.24 + 90, AXIS - 260, AXIS + 230, 150)


@g("\u2224", "m")
def nmid(k):
    L.vbar(k)
    _neg(k, k.fw(.72), AXIS - 200, AXIS + 180, 130)


@g(["\u22a5", "\u27c2"], "m")
def perp(k):
    _vb(k, 260, 60, 680), _hb(k, 0, 520, 60 + k.h / 2)


@g("\u22a4", "m")
def top(k):
    _vb(k, 260, 60, 680), _hb(k, 0, 520, 680 - k.h / 2)


def _turn(k, n_):
    x_ = k.w / 2
    for i_ in range(n_):
        _vb(k, x_ + i_ * (k.w + 66), 60, 680)
    x1 = x_ + (n_ - 1) * (k.w + 66)
    return x1


@g("\u22a2", "m")
def vdash(k):
    x1 = _turn(k, 1)
    _hb(k, x1, 480, 370)


@g("\u22a3", "m")
def dashv(k):
    vdash(k), mirror(k, 480)


@g("\u22a8", "m")
def models(k):
    x1 = _turn(k, 1)
    _hb(k, x1, 480, 370 + 88, _tok(k)), _hb(k, x1, 480, 370 - 88, _tok(k))


@g("\u22a9", "m")
def forces(k):
    x1 = _turn(k, 2)
    _hb(k, x1, 600, 370)


# ---------------------------------------------------------------- 集合、邏輯
def _cup(k, W=520, H=500, y0=95, kind="u", w=None, h=None):
    w = k.w if w is None else w
    h = k.h if h is None else h
    r_ = "XX" if kind == "u" else "00"
    k.path([(w / 2, y0 + H), (w / 2, y0 + h / 2), (W - w / 2, y0 + h / 2), (W - w / 2, y0 + H)], r_, "jj", w=w, h=h) if kind != "u" or k.st.key not in ROUND else None
    if kind == "u" and k.st.key in ROUND:
        R_ = W / 2
        c_ = C(0, y0 + H).l(0, y0 + R_).arc(R_, y0 + R_, R_, R_, 180, 360).l(W, y0 + H, W - w, y0 + H, W - w, y0 + R_)
        c_.arc(R_, y0 + R_, R_ - w, R_ - h, 0, -180).l(w, y0 + H)
        k.add(c_.d)


def _flip(k, y, i0=0):
    k.ops[i0:] = [xform(op_, lambda x_, y_: (x_, 2 * y - y_)) for op_ in k.ops[i0:]]


@g("\u222a", "m")
def cup(k):
    _cup(k)


@g("\u2229", "m")
def cap(k):
    _cup(k), _flip(k, AXIS)


@g("\u2294", "m")
def sqcup(k):
    _cup(k, kind="s")


@g("\u2293", "m")
def sqcap(k):
    _cup(k, kind="s"), _flip(k, AXIS)


def _subset(k, eqv=False, y=None, H=None, t_=None):
    t_ = _tok(k) if t_ is None else t_
    W = 520
    H = (360 if eqv else 440) if H is None else H
    y = (AXIS + 84 if eqv else AXIS) if y is None else y
    a, b_ = y - H / 2, y + H / 2
    if k.st.key in ROUND:
        R_ = H / 2
        c_ = C(W, b_).l(R_, b_).arc(R_, y, R_, R_, 90, 270).l(W, a, W, a + t_, R_, a + t_)
        c_.arc(R_, y, R_ - t_ * 1.05, R_ - t_, 270, 90).l(W, b_ - t_)
        k.add(c_.d)
    else:
        q_ = 92
        k.add(poly(W, b_, q_, b_, 0, b_ - q_, 0, a + q_, q_, a, W, a, W, a + t_, q_ + t_ * .42, a + t_, t_, a + q_ + t_ * .42,
                   t_, b_ - q_ - t_ * .42, q_ + t_ * .42, b_ - t_, W, b_ - t_))
    if eqv:
        _hb(k, 0, W, AXIS - 236, t_)
    return y


@g("\u2282", "m")
def subset(k):
    _subset(k)


@g("\u2283", "m")
def supset(k):
    _subset(k), mirror(k, 520)


@g("\u2286", "m")
def subseteq(k):
    _subset(k, True)


@g("\u2287", "m")
def supseteq(k):
    _subset(k, True), mirror(k, 520)


@g("\u2284", "m")
def nsubset(k):
    _subset(k), _neg(k, 520, AXIS - 320, AXIS + 320)


@g("\u2285", "m")
def nsupset(k):
    _subset(k), mirror(k, 520), _neg(k, 520, AXIS - 320, AXIS + 320)


@g("\u2288", "m")
def nsubseteq(k):
    _subset(k, True), _neg(k, 520, AXIS - 340, AXIS + 340)


@g("\u2289", "m")
def nsupseteq(k):
    _subset(k, True), mirror(k, 520), _neg(k, 520, AXIS - 340, AXIS + 340)


@g("\u228a", "m")
def subsetneq(k):
    _subset(k, True, y=AXIS + 110, H=340)
    t_ = _tok(k)
    x_ = 260
    s_ = 62
    k.cut(poly(x_ - s_ - t_ * .4 - 14, AXIS - 330, x_ - s_ + t_ * .4 + 14, AXIS - 330, x_ + s_ + t_ * .4 + 14, AXIS - 142, x_ + s_ - t_ * .4 - 14, AXIS - 142))
    k.add(poly(x_ - s_ - t_ * .4, AXIS - 330, x_ - s_ + t_ * .4, AXIS - 330, x_ + s_ + t_ * .4, AXIS - 142, x_ + s_ - t_ * .4, AXIS - 142))


@g("\u228b", "m")
def supsetneq(k):
    _subset(k, True, y=AXIS + 110, H=340), mirror(k, 520)
    t_ = _tok(k)
    x_ = 260
    s_ = 62
    k.cut(poly(x_ - s_ - t_ * .4 - 14, AXIS - 330, x_ - s_ + t_ * .4 + 14, AXIS - 330, x_ + s_ + t_ * .4 + 14, AXIS - 142, x_ + s_ - t_ * .4 - 14, AXIS - 142))
    k.add(poly(x_ - s_ - t_ * .4, AXIS - 330, x_ - s_ + t_ * .4, AXIS - 330, x_ + s_ + t_ * .4, AXIS - 142, x_ + s_ - t_ * .4, AXIS - 142))


def _in(k):
    y = _subset(k, y=AXIS, H=500)
    _hb(k, _tok(k) * .5, 520, AXIS, _tok(k))


@g("\u2208", "m")
def elem(k):
    _in(k)


@g("\u2209", "m")
def notin(k):
    _in(k), _neg(k, 520, AXIS - 340, AXIS + 340)


@g("\u220b", "m")
def ni(k):
    _in(k), mirror(k, 520)


@g("\u220c", "m")
def notni(k):
    _in(k), mirror(k, 520), _neg(k, 520, AXIS - 340, AXIS + 340)


@g("\u2205", "m")
def empty(k):
    t_ = min(k.h, 90)
    R_ = 270
    k.ring(R_, AXIS, R_, R_, t_)
    k.diag(R_ - 230, AXIS - 340, R_ + 230, AXIS + 340, t_ * .95, knock=0.001) if False else k.add(poly(R_ - 230 - t_ / 2, AXIS - 340, R_ - 230 + t_ / 2, AXIS - 340, R_ + 230 + t_ / 2, AXIS + 340, R_ + 230 - t_ / 2, AXIS + 340))


@g("\u2201")
def complement(k):
    W, w = k.W(420), k.fw(.8)
    k.path([(W - w / 2, 540), (W - w / 2, k.T), (w / 2, k.T), (w / 2, k.B), (W - w / 2, k.B), (W - w / 2, 160)], "XXXX", "jj", w=w)


@g("\u2200")
def forall(k):
    L.V(k)
    W = k.W(620)
    k.beam(W * .16, W * .84, 440, "j", "j", h=k.fh(.8))
    k.slit_x = -999


@g("\u2203")
def exists(k):
    W, w = k.W(480), k.w
    k.post(W - w / 2, 0, CAP, "j", "j", main=True)
    k.beam(0, W, k.T, "f", "j"), k.beam(50, W, k.M, "f", "j"), k.beam(0, W, k.B, "f", "j")
    k.slit_x = -999


@g("\u2204")
def nexists(k):
    exists(k)
    _neg(k, k.W(480), -90, CAP + 90, 130)


def _wedge(k, W=540, H=500, y0=95, w=None):
    w = k.w * 1.12 if w is None else w
    k.add(poly(0, y0, w, y0, W / 2, y0 + H * .70, W - w, y0, W, y0, W / 2 + w * .5, y0 + H, W / 2 - w * .5, y0 + H))


@g("\u2227", "m")
def wedge(k):
    _wedge(k)


@g("\u2228", "m")
def vee(k):
    _wedge(k), _flip(k, AXIS)


@g("\u2234", "m")
def therefore(k):
    q_ = min(k.fh(.74), 68)
    k.dot(q_, AXIS - 150, q_, "p"), k.dot(q_ + 330, AXIS - 150, q_, "p"), k.dot(q_ + 165, AXIS + 150, q_, "p")


@g("\u2235", "m")
def because(k):
    q_ = min(k.fh(.74), 68)
    k.dot(q_, AXIS + 150, q_, "p"), k.dot(q_ + 330, AXIS + 150, q_, "p"), k.dot(q_ + 165, AXIS - 150, q_, "p")


# ---------------------------------------------------------------- 箭頭：箭頭是倒三角零件轉向
def _head(k, x, y, d, L_=190, H_=190):
    """實心三角箭頭，尖端在 (x, y)，朝 d = r l u d。"""
    if d in "lr":
        s_ = 1 if d == "r" else -1
        k.add(poly(x, y, x - s_ * L_, y + H_, x - s_ * L_, y - H_))
    else:
        s_ = 1 if d == "u" else -1
        k.add(poly(x, y, x - H_, y - s_ * L_, x + H_, y - s_ * L_))


def _harrow(k, W, y=AXIS, r=True, l_=False, t_=None, hh=185, hl=190):
    t_ = k.fh(.92) if t_ is None else t_
    k.add(rect(hl * .8 if l_ else 0, y - t_ / 2, W - (hl * .8 if r else 0), y + t_ / 2))
    if r:
        _head(k, W, y, "r", hl, hh)
    if l_:
        _head(k, 0, y, "l", hl, hh)


@g("\u2192", "m")
def rarr(k):
    _harrow(k, 660)


@g("\u2190", "m")
def larr(k):
    _harrow(k, 660, r=False, l_=True)


@g("\u2194", "m")
def lrarr(k):
    _harrow(k, 760, l_=True)


@g("\u27f6", "m")
def lrarrow(k):
    _harrow(k, 980)


@g("\u27f5", "m")
def llarrow(k):
    _harrow(k, 980, r=False, l_=True)


@g("\u27f7", "m")
def llrarrow(k):
    _harrow(k, 1080, l_=True)


@g("\u219b", "m")
def nrarr(k):
    _harrow(k, 660)
    _neg(k, 480, AXIS - 200, AXIS + 200, 70)


@g("\u219a", "m")
def nlarr(k):
    _harrow(k, 660, r=False, l_=True)
    _neg(k, 860, AXIS - 200, AXIS + 200, 70)


def _varrow(k, y0, y1, up, dn):
    t_ = k.fw(.92)
    k.add(rect(185 - t_ / 2, y0 + (150 if dn else 0), 185 + t_ / 2, y1 - (150 if up else 0)))
    if up:
        _head(k, 185, y1, "u", 190, 185)
    if dn:
        _head(k, 185, y0, "d", 190, 185)


@g("\u2191", "m")
def uarr(k):
    _varrow(k, 0, CAP, True, False)


@g("\u2193", "m")
def darr(k):
    _varrow(k, 0, CAP, False, True)


@g("\u2195", "m")
def udarr(k):
    _varrow(k, -60, CAP + 60, True, True)


def _darrow(k, sx, sy):
    """斜箭頭：先畫右上，再翻。"""
    t_ = k.fh(.92) * .7071
    k.add(poly(0, t_, t_, 0, 400 + t_ / 2, 400 - t_ / 2, 400 - t_ / 2, 400 + t_ / 2))
    k.add(poly(520, 520, 210, 520, 520, 210))
    k.ops = [xform(op_, lambda x_, y_: (x_ if sx > 0 else 520 - x_, (y_ if sy > 0 else 520 - y_) + AXIS - 260)) for op_ in k.ops]


for ch_, sx_, sy_ in (("\u2197", 1, 1), ("\u2198", 1, -1), ("\u2199", -1, -1), ("\u2196", -1, 1)):
    g(ch_, "m")(lambda k, sx=sx_, sy=sy_: _darrow(k, sx, sy))


def _dbl(k, W, r=True, l_=False):
    t_ = min(k.fh(.8), 72)
    q_ = 88
    a = 215
    x0, x1 = (150 if l_ else 0), W - (150 if r else 0)
    k.add(rect(x0, AXIS + q_ - t_ / 2, x1, AXIS + q_ + t_ / 2), rect(x0, AXIS - q_ - t_ / 2, x1, AXIS - q_ + t_ / 2))
    w = t_ * 1.7
    if r:
        k.add(poly(W, AXIS, W - a - w * .1, AXIS + a + 30, W - a - w, AXIS + a + 30, W - w, AXIS, W - a - w, AXIS - a - 30, W - a - w * .1, AXIS - a - 30))
        k.cut(poly(W - w, AXIS, W - w - q_ + 0, AXIS + q_ - t_ / 2, 200, AXIS + q_ - t_ / 2, 200, AXIS - q_ + t_ / 2, W - w - q_, AXIS - q_ + t_ / 2)) if False else None
    if l_:
        k.add(poly(0, AXIS, a + w * .1, AXIS + a + 30, a + w, AXIS + a + 30, w, AXIS, a + w, AXIS - a - 30, a + w * .1, AXIS - a - 30))


@g("\u21d2", "m")
def rArr(k):
    _dbl(k, 700)


@g("\u21d0", "m")
def lArr(k):
    _dbl(k, 700, False, True)


@g("\u21d4", "m")
def iff(k):
    _dbl(k, 820, True, True)


@g("\u27f9", "m")
def rArrl(k):
    _dbl(k, 1000)


@g("\u27f8", "m")
def lArrl(k):
    _dbl(k, 1000, False, True)


@g("\u27fa", "m")
def iffl(k):
    _dbl(k, 1120, True, True)


@g("\u21d1", "m")
def uArr(k):
    _dbl(k, 700)
    k.ops = [xform(op_, lambda x_, y_: (AXIS - y_ + 245, x_)) for op_ in k.ops]


@g("\u21d3", "m")
def dArr(k):
    _dbl(k, 700)
    k.ops = [xform(op_, lambda x_, y_: (y_ - AXIS + 245, 700 - x_)) for op_ in k.ops]


@g("\u21cf", "m")
def nrArr(k):
    _dbl(k, 700), _neg(k, 480, AXIS - 260, AXIS + 260, 90)


@g("\u21a6", "m")
def mapsto(k):
    _harrow(k, 660), k.add(rect(0, AXIS - 170, k.fw(.9), AXIS + 170))


@g("\u27fc", "m")
def lmapsto(k):
    _harrow(k, 980), k.add(rect(0, AXIS - 170, k.fw(.9), AXIS + 170))


@g("\u21aa", "m")
def hookr(k):
    t_ = k.fh(.92)
    _harrow(k, 760)
    k.cut(rect(-10, AXIS - t_, 150, AXIS + t_))
    R_ = 125
    y_ = AXIS - t_ / 2 + R_
    c_ = C(151, AXIS - t_ / 2).l(R_, AXIS - t_ / 2)
    if k.st.key in ROUND:
        c_.arc(R_, y_, R_, R_, 270, 90).l(R_ + 60, y_ + R_, R_ + 60, y_ + R_ - t_ * .8, R_, y_ + R_ - t_ * .8).arc(R_, y_, R_ - t_ * .8, R_ - t_ * .8, 90, 270)
        k.ops[-1:] = k.ops[-1:]
        c_.l(R_, AXIS + t_ / 2, 151, AXIS + t_ / 2)
        k.add(c_.d)
    else:
        k.add(rect(0, AXIS - t_ / 2, 151, AXIS + t_ / 2), rect(0, AXIS - t_ / 2, t_ * .9, AXIS + 230), rect(0, AXIS + 230 - t_ * .85, 190, AXIS + 230))


@g("\u21a9", "m")
def hookl(k):
    hookr(k), mirror(k, 760)


@g("\u21a0", "m")
def twohead(k):
    _harrow(k, 780), _head(k, 610, AXIS, "r", 190, 185)


@g("\u21cc", "m")
def equilib(k):
    t_ = min(k.fh(.84), 76)
    for s_ in (1, -1):
        y_ = AXIS + s_ * 72
        k.add(rect(0, y_ - t_ / 2, 680, y_ + t_ / 2))
        X_ = (lambda x_: x_) if s_ > 0 else (lambda x_: 680 - x_)
        k.add(poly(X_(700), y_ - s_ * t_ / 2, X_(470), y_ - s_ * t_ / 2, X_(470), y_ + s_ * 185))


@g("\u21c0", "m")
def harpoon(k):
    t_ = k.fh(.92)
    k.add(rect(0, AXIS - t_ / 2, 600, AXIS + t_ / 2), poly(680, AXIS - t_ / 2, 440, AXIS - t_ / 2, 440, AXIS + 185))


# ================================================================ 大型運算子
BT, BB_ = 800, -120                              # 大型運算子的上下緣


@g("\u2211")                                     # ∑
def bigsum(k):
    k.term = "block"
    _sigma(k, k.W(660), BB_, BT, k.fw(.96), k.fh(.94))


@g("\u220f")                                     # ∏
def bigprod(k):
    W, w = k.W(740), k.fw(.92)
    k.add(rect(70, BB_, 70 + w, BT), rect(W - 70 - w, BB_, W - 70, BT))
    h = k.fh(.9)
    k.beam(0, W, BT - h / 2, "e", "e", h=h, row="t")
    k.beam(20, 120 + w, BB_ + h * .4, "e", "e", h=h * .8, row="m"), k.beam(W - 120 - w, W - 20, BB_ + h * .4, "e", "e", h=h * .8, row="m")
    k.slit_x = W / 2


@g("\u2210")                                     # ∐
def bigcoprod(k):
    bigprod(k), _flip(k, (BT + BB_) / 2)


def _int(k, x=0.0, W=None):
    """積分號：S 形葉加兩端圓點／方勾。"""
    W, w = k.W(400) if W is None else W, k.fw(.86)
    y0, y1 = -210, 860
    h = k.fh(.82)
    xm = x + W / 2
    if k.st.key in ("bolt", "step", "line"):
        q_ = 46
        k.path([(x + W, y1 - h / 2), (xm + (q_ if k.st.key == "bolt" else 0) * 0 + 0, y1 - h / 2), (xm, y0 + h / 2), (x, y0 + h / 2)], "00", "ff", w=w, h=h)
        return
    R_ = W / 2 - w * .15
    c_ = C(xm - w / 2, 325)
    c_.c(xm - w / 2, 560, xm - w / 2 - 6, y1, x + W - 52, y1)
    c_.c(x + W - 20, y1, x + W, y1 - 30, x + W, y1 - 66)
    c_.c(x + W, y1 - 110, x + W - 90, y1 - 120, x + W - 88, y1 - h * .72)
    c_.c(xm + w / 2 + 4, y1 - h * .8, xm + w / 2, 560, xm + w / 2, 325)
    c_.c(xm + w / 2, 90, xm + w / 2 + 6, y0, x + 52, y0)
    c_.c(x + 20, y0, x, y0 + 30, x, y0 + 66)
    c_.c(x, y0 + 110, x + 90, y0 + 120, x + 88, y0 + h * .72)
    c_.c(xm - w / 2 - 4, y0 + h * .8, xm - w / 2, 90, xm - w / 2, 325)
    k.add(c_.d)


def _ints(k, n_, ring=False):
    W = k.W(400) if n_ == 1 else 300
    w = k.fw(.86)
    s_ = W / 2 + w / 2 + 34
    for i_ in range(n_):
        _int(k, i_ * s_, W)
    k.slit_x = -999
    if ring:
        cx = (W + (n_ - 1) * s_) / 2
        k.ring(cx, 325, 175 + (n_ - 1) * s_ / 2, 150, min(k.fw(.5), 66), min(k.fh(.5), 62))
    k.lsb = k.rsb = 20


@g("\u222b")
def integral(k):
    _ints(k, 1)


@g("\u222c")
def iint(k):
    _ints(k, 2)


@g("\u222d")
def iiint(k):
    _ints(k, 3)


@g("\u222e")
def oint(k):
    _ints(k, 1, True)


@g("\u222f")
def oiint(k):
    _ints(k, 2, True)


def _big(k):
    return dict(W=k.W(700), H=BT - BB_, y0=BB_, w=k.fw(.84), h=k.fh(.92))


@g("\u22c3")
def bigcup(k):
    k.slit_x = -999
    _cup(k, **_big(k))


@g("\u22c2")
def bigcap(k):
    k.slit_x = -999
    _cup(k, **_big(k)), _flip(k, (BT + BB_) / 2)


@g("\u2a06")
def bigsqcup(k):
    k.slit_x = -999
    _cup(k, kind="s", **_big(k))


@g("\u22c0")
def bigwedge(k):
    k.slit_x = -999
    _wedge(k, k.W(720), BT - BB_, BB_, k.w)


@g("\u22c1")
def bigvee(k):
    bigwedge(k), _flip(k, (BT + BB_) / 2)


def _bigo(k):
    k.slit_x = -999
    R_, c_ = (BT - BB_) / 2, (BT + BB_) / 2
    t_ = min(k.fw(.74), 112)
    k.ring(R_, c_, R_, R_, t_)
    return R_, c_, t_


@g("\u2a01")
def bigoplus(k):
    R_, c_, t_ = _bigo(k)
    k.add(rect(t_ * .6, c_ - t_ / 2, 2 * R_ - t_ * .6, c_ + t_ / 2), rect(R_ - t_ / 2, c_ - R_ + t_ * .6, R_ + t_ / 2, c_ + R_ - t_ * .6))


@g("\u2a02")
def bigotimes(k):
    R_, c_, t_ = _bigo(k)
    _x(k, R_, c_, (R_ - t_ * .55) * (.7071 if k.st.key in ROUND else .86) + t_ * .22, t_)


@g("\u2a00")
def bigodot(k):
    R_, c_, t_ = _bigo(k)
    k.dot(R_, c_, 120)


# ================================================================ 其他數學字母、雜項
@g("\u2202", "u")                                # ∂
def partial(k):
    W, w = k.W(530), k.w
    y_ = 330
    k.path([(k.W(56), k.T + 20), (W - w / 2, k.T + 20), (W - w / 2, k.B), (w / 2, k.B), (w / 2, y_), (W - w / 2, y_)], "XXXX", "fj", main=1)


@g("\u221e", "m")                                # ∞
def infinity(k):
    t_ = min(k.h * 1.02, 96)
    if k.st.key in ROUND:
        a, b_ = 205, 178
        for x_ in (a, 3 * a - t_ * .9):
            k.ring(x_, AXIS, a, b_, t_, t_ * .92)
    else:
        W, H_ = 720, 170
        k.add(rect(0, AXIS - H_, t_, AXIS + H_), rect(W - t_, AXIS - H_, W, AXIS + H_))
        for s_ in (1, -1):
            k.add(rect(0, min(AXIS + s_ * H_, AXIS + s_ * (H_ - t_ * .9)), 270, max(AXIS + s_ * H_, AXIS + s_ * (H_ - t_ * .9))))
            k.add(rect(W - 270, min(AXIS + s_ * H_, AXIS + s_ * (H_ - t_ * .9)), W, max(AXIS + s_ * H_, AXIS + s_ * (H_ - t_ * .9))))
            k.add(poly(250 - t_ * .1, AXIS - s_ * H_, 250 + t_, AXIS - s_ * H_, W - 250 + t_ * .1, AXIS + s_ * H_, W - 250 - t_, AXIS + s_ * H_))


def _root(k, deg=None):
    w = k.fw(.80)
    h = k.fh(.78)
    W = 640
    y1 = 830
    k.add(poly(0, 380, 40, 380 + h, 40 + w * 1.30, 380 + h, 285, 178, 285 - w * .10, -40, 285 - w * .95, -40, 60, 380))
    k.add(poly(285 - w * .95, -40, 285 + w * .02, -40, 430 + w * .25, y1, 430 - w * .62, y1))
    k.add(poly(400, y1 - h, W, y1 - h, W, y1, 400, y1))
    k.rsb = 0
    if deg:
        small(k, deg, .50, 118, 545)


@g("\u221a")
def sqrt(k):
    _root(k)


@g("\u221b")
def cbrt(k):
    _root(k, "3")


@g("\u221c")
def fort(k):
    _root(k, "4")


@g("\u210f", "l")                                # ℏ
def planck(k):
    L.h(k)
    w = k.fw(.5)
    x0, x1 = -k.e - 24, k.w + k.W(140)
    t_ = k.h * .36
    k.add(poly(x0, 580 - t_, x1, 676 - t_, x1, 676 + t_, x0, 580 + t_))


@g("\u2113", "l")                                # ℓ：一筆繞圈
def ell(k):
    W, w = k.W(400), k.fw(.84)
    h = k.fh(.86)
    a = k.W(80) + w / 2
    k.path([(0, 230), (a, 230)], "", "ej", h=h) if False else None
    k.path([(W, h / 2), (a, h / 2), (a, ASC - h / 2), (W - w / 2 - 20, ASC - h / 2), (W - w / 2 - 20, 300), (0, 300)], "XXXX", "fe", w=w, h=h, main=1)


@g("\u2118", "l")                                # ℘
def weier(k):
    W, w = k.W(580), k.fw(.8)
    h = k.fh(.84)
    k.path([(k.W(70), XH), (k.W(70) - 0, XH - 1)], "", "jj") if False else None
    xl = w / 2 + k.W(110)
    k.path([(xl - w * .1, k.D + 160 - h * .4), (xl - w * .1, XH - h / 2), (W - w / 2, XH - h / 2), (W - w / 2, 60 + h / 2), (xl + w, 60 + h / 2)], "XXX", "ff", w=w, h=h, main=0)
    k.ring(w * .5 + 60, k.D + 60, w * .5 + 60, 100, w * .72, h * .7)


@g("\u211c")                                     # ℜ
def Re(k):
    W, w = k.W(660), k.fw(.9)
    k.leg(w * .5, 0, k.W(150) + w * .5, CAP - 60, w, kind="S")
    k.path([(0, 560), (0, k.T), (W - w * .9, k.T), (W - w * .9, k.M), (k.W(150), k.M)][1:], "LL", "fj", w=w)
    k.leg(W - w * .5, 0, W * .58, k.M, w, kind="S")
    k.leaf(W - w * .7, 30, W + 70, 90, k.fh(.8), k0=.6)


@g("\u2111")                                     # ℑ
def Im(k):
    W, w = k.W(560), k.fw(.92)
    xs = W - w * .5 - 40
    k.path([(w / 2 + 10, 400), (w / 2 + 10, k.T), (xs, k.T), (xs, k.B), (0, k.B)], "LLL", "ff", w=w, main=2)
    k.leaf(xs - 40, k.T - 22, W + 70, CAP + 50, k.fh(.95), k0=.9)
    k.slit_x = -999


@g("\u2135")                                     # ℵ
def aleph(k):
    W, w = k.W(660), k.fw(.92)
    k.diag(W - w * .6, 0, w * .6, CAP, w * 1.05)
    k.leg(W * .66, 210, W - w * .5, CAP, w * .84, kind="S", solid=True)
    k.leg(w * .5, 0, W * .34, 500, w * .84, kind="S", solid=True)
    k.slit_x = -999


@g("\u2220", "m")
def angle(k):
    k.add(rect(0, 60, 560, 60 + k.h), poly(0, 60, k.w * 1.35, 60, 470, 560, 470 - k.w * 1.35, 560))


@g("\u2221", "m")
def mangle(k):
    angle(k)
    t_ = k.fh(.8)
    c_ = C(400, 30).arc(0, 60, 402, 402, 0, 0) if False else None
    from tb_engine import ribbon
    k.add(ribbon([(420, 10), (430, 140), (400, 260), (330, 370)], lambda t: t_, n=6))


@g("\u221f", "m")
def rangle_(k):
    k.add(rect(0, 60, 500, 60 + k.h), rect(0, 60, k.w, 560))


@g("\u22ef", "m")
def cdots(k):
    q_ = L.pr(k) * .92
    for i_ in range(3):
        k.dot(q_ + i_ * 270, AXIS, q_, "p")


@g("\u22ee", "m")
def vdots(k):
    q_ = L.pr(k) * .92
    for i_ in range(3):
        k.dot(q_, AXIS + (i_ - 1) * 260, q_, "p")


@g("\u22f1", "m")
def ddots(k):
    q_ = L.pr(k) * .92
    for i_ in range(3):
        k.dot(q_ + i_ * 230, AXIS - (i_ - 1) * 230, q_, "p")


# ================================================================ 小字：上標、下標、©、序數、分數
def small(k, ch, s_, cx, y0, fat=1.0, left=None):
    """把字 ch 縮成 s_ 倍放在 (cx 置中 或 left 靠左, 基線 y0)。回傳寬度。"""
    import trabeo_font as tf
    from tb_engine import Kit
    fn, case = {**L.G, **G}[ch]
    q_ = Kit(k.st, case)
    q_.ch = ch
    fn(q_)
    path = tf.evaluate(q_)
    cons = tf._unpath(path)
    x0, _, x1, _ = tf.bounds(cons)
    ox = (cx - (x0 + x1) / 2 * s_) if left is None else left - x0 * s_
    outer = [d for d in cons]
    k.ops.append(("p", [tmap(d, lambda x_, y_: (x_ * s_ + ox, y_ * s_ + y0)) for d in outer]))
    return (x1 - x0) * s_


SUPER = {"\u2070": "0", "\u00b9": "1", "\u00b2": "2", "\u00b3": "3", "\u2074": "4", "\u2075": "5", "\u2076": "6", "\u2077": "7",
         "\u2078": "8", "\u2079": "9", "\u207a": "+", "\u207b": "\u2212", "\u207c": "=", "\u207d": "(", "\u207e": ")",
         "\u207f": "n", "\u2071": "i", "\u1d40": "T", "\u1d43": "a", "\u1d47": "b", "\u1d9c": "c", "\u1d48": "d", "\u1d49": "e",
         "\u1da0": "f", "\u1d4d": "g", "\u02b0": "h", "\u02b2": "j", "\u1d4f": "k", "\u02e1": "l", "\u1d50": "m", "\u1d52": "o",
         "\u1d56": "p", "\u02b3": "r", "\u02e2": "s", "\u1d57": "t", "\u1d58": "u", "\u1d5b": "v", "\u02b7": "w", "\u02e3": "x",
         "\u02b8": "y", "\u1dbb": "z"}
SUB = {**{chr(0x2080 + i_): str(i_) for i_ in range(10)}, "\u208a": "+", "\u208b": "\u2212", "\u208c": "=", "\u208d": "(", "\u208e": ")",
       "\u2090": "a", "\u2091": "e", "\u2092": "o", "\u2093": "x", "\u2095": "h", "\u2096": "k", "\u2097": "l", "\u2098": "m",
       "\u2099": "n", "\u209a": "p", "\u209b": "s", "\u209c": "t", "\u1d62": "i", "\u1d63": "r", "\u1d64": "u", "\u1d65": "v", "\u2c7c": "j",
       "\u1d66": "\u03b2", "\u1d67": "\u03b3", "\u1d68": "\u03c1", "\u1d69": "\u03c6", "\u1d6a": "\u03c7"}
SS = .60
for tab, dy in ((SUPER, 340), (SUB, -150)):
    for ch_, src_ in tab.items():
        def _f(k, src=src_, dy=dy):
            small(k, src, SS, 0, dy + (0 if src not in "+\u2212=" else 10))
            k.slit_x = -999
            k.lsb = k.rsb = 26
        g(ch_, "u")(_f)


def _ord(k, ch):
    w_ = small(k, ch, .60, 0, 388)
    k.add(rect(-w_ / 2, 250, w_ / 2, 250 + k.fh(.5)))
    k.slit_x = -999


g("\u00aa", "u")(lambda k: _ord(k, "a"))
g("\u00ba", "u")(lambda k: _ord(k, "o"))


def _circ(k, ch, s_, R_=360, y=330, dy=0):
    k.slit_x = -999
    k.ring(R_, y, R_, R_, 62, 62)
    small(k, ch, s_, R_, y - CAP * s_ / 2 + dy)


g("\u00a9", "u")(lambda k: _circ(k, "C", .54))
g("\u00ae", "u")(lambda k: _circ(k, "R", .52))
g("\u2117", "u")(lambda k: _circ(k, "P", .52))


def _pair(k, a, b_, s_=.5, y=350, gap=26):
    k.slit_x = -999
    w_ = small(k, a, s_, 0, y, left=0)
    small(k, b_, s_, 0, y, left=w_ + gap)


g("\u2122", "u")(lambda k: _pair(k, "T", "M"))
g("\u2120", "u")(lambda k: _pair(k, "S", "M"))


@g("\u2116")                                     # №
def numero(k):
    k.slit_x = -999
    w_ = small(k, "N", 1.0, 0, 0, left=0)
    o_ = small(k, "o", .72, 0, 300, left=w_ + 40)
    k.add(rect(w_ + 40, 130, w_ + 40 + o_, 130 + k.fh(.7)))


def _frac(k, a, b_):
    k.slit_x = -999
    s_ = .56
    w_ = small(k, a, s_, 0, CAP - CAP * s_ + 10, left=0)
    t_ = min(k.fw(.52), 80)
    x_ = w_ + 24
    k.add(poly(x_ - 60, 0, x_ - 60 + t_, 0, x_ + 200, CAP, x_ + 200 - t_, CAP))
    small(k, b_, s_, 0, -10, left=x_ + 118)


for ch_, a_, b_ in (("\u00bd", "1", "2"), ("\u00bc", "1", "4"), ("\u00be", "3", "4"), ("\u2153", "1", "3"), ("\u2154", "2", "3"),
                    ("\u2155", "1", "5"), ("\u2156", "2", "5"), ("\u2157", "3", "5"), ("\u2158", "4", "5"), ("\u2159", "1", "6"),
                    ("\u215a", "5", "6"), ("\u215b", "1", "8"), ("\u215c", "3", "8"), ("\u215d", "5", "8"), ("\u215e", "7", "8")):
    g(ch_, "d")(lambda k, a=a_, b=b_: _frac(k, a, b))

# ================================================================ 黑板粗體：主柱中空
BBMAP = {"C": 0x2102, "H": 0x210D, "N": 0x2115, "P": 0x2119, "Q": 0x211A, "R": 0x211D, "Z": 0x2124}
BB = {}
for i_ in range(26):
    c_ = chr(65 + i_)
    BB[chr(BBMAP.get(c_, 0x1D538 + i_))] = c_
BB["\U0001d7d9"] = "1"


def _bbf(k, src):
    k.bb = -1 if src == "J" else 1
    fn, case = L.G[src]
    fn(k)


for ch_, src_ in BB.items():
    g(ch_, "u")(lambda k, src=src_: _bbf(k, src))


CHARS = sorted(G)
