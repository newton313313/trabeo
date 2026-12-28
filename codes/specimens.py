# -*- coding: utf-8 -*-
"""樣張：用 fonts\\ 裡真正的字型檔（Pillow）畫，字距用和字型同一份資料。

    python specimens.py                    全部畫到 plates\\（已經有的檔不重畫、不覆蓋）
    python specimens.py --out 資料夾 名稱…  只畫幾張，存到別處（試畫用）
    python specimens.py --list             列出名稱
各張互不相干，用多個程序同時畫。
"""
import sys
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import trabeo_font as tf  # noqa: E402

VER = "v1"
W, H = 3840, 2160
ZH = r"C:\Windows\Fonts\msjhbd.ttc"
PAL = {   # 底、字、強調
    "base": ("#F3EBDD", "#8E1B1F", "#1C1A19"),
    "bolt": ("#1F6B45", "#F6F3E6", "#F2C230"),
    "step": ("#C9A878", "#1D1A17", "#8E1B1F"),
    "leaf": ("#5E1220", "#F4E3CB", "#E8A13A"),
    "star": ("#C8232C", "#FBF3E4", "#F7C948"),
    "split": ("#1C2B33", "#EFE6D2", "#E0673A"),
    "line": ("#0F1A2B", "#DCE8F2", "#F2B84B"),
}
NAME = {k: s.family for k, s in tf.STYLES.items()}
ZHN = {"base": "方筆", "bolt": "閃電", "step": "階梯", "leaf": "飄葉", "star": "星焰", "split": "剖縫", "line": "格線"}
KEYS = list(ZHN)


@lru_cache(None)
def font(key, size):
    p = ZH if key == "zh" else str(tf.font_path(key))
    return ImageFont.truetype(p, int(size), layout_engine=ImageFont.Layout.BASIC)


@lru_cache(None)
def kern(key):
    return tf.kerning(key)


def layout(text, key, size):
    """回傳 [(字, x)] 和總寬。字型內建的 kern 表只管 ASCII，這裡逐字放、用完整的字距。"""
    f = font(key, size)
    if key == "zh":
        return [(text, 0)], f.getlength(text)
    K, x, out = kern(key), 0.0, []
    for i, c in enumerate(text):
        if i:
            x += K.get((text[i - 1], c), 0) * size / 1000
        out.append((c, x))
        x += f.getlength(c)
    return out, x


def put(dr, x, y, text, key, size, fill, anchor="l"):
    """基線在 y。anchor：l 左、m 中、r 右。回傳右端。"""
    seq, w = layout(text, key, size)
    x -= {"l": 0, "m": w / 2, "r": w}[anchor]
    for c, dx in seq:
        if c != " ":
            assert key == "zh" or ord(c) in CMAP(), f"字型沒有 {c} U+{ord(c):04X}"
            dr.text((x + dx, y), c, font=font(key, size), fill=fill, anchor="ls")
    return x + w


@lru_cache(None)
def CMAP():
    from fontTools.ttLib import TTFont
    return frozenset(TTFont(tf.font_path("base")).getBestCmap())


def fit(text, key, width, most):
    return min(most, 1000 * width / layout(text, key, 1000)[1])


def canvas(bg):
    im = Image.new("RGB", (W, H), bg)
    return im, ImageDraw.Draw(im)


def title():
    im, dr = canvas(PAL["base"][0])
    ink, red = PAL["base"][2], PAL["base"][1]
    s = fit("Trabeo", "base", W - 400, 1300)
    put(dr, W / 2, 930, "Trabeo", "base", s, red, "m")
    t = "Βeams & posts · ÀÉÎÕÜ · αβγδ · ∀ε∃δ".replace("Β", "B")
    put(dr, W / 2, 1230, t, "base", fit(t, "base", W - 640, 190), ink, "m")
    n = len(KEYS) - 1
    cw = (W - 320) / n
    for i, k in enumerate(KEYS[1:]):
        x = 160 + cw * i
        bg, fg, ac = PAL[k]
        dr.rectangle([x + 12, 1420, x + cw - 12, 1960], fill=bg)
        put(dr, x + cw / 2, 1730, "Rg", k, 290, fg, "m")
        put(dr, x + cw / 2, 1880, NAME[k][7:], k, 92, ac, "m")
    put(dr, 172, 2070, "ASCII · Latin-1 · Latin Extended-A · Greek · Mathematics", "base", 52, ink)
    put(dr, W - 172, 2070, "七種樣式，同一副骨架", "zh", 52, ink, "r")
    return im


def family():
    im, dr = canvas("#F3EBDD")
    y0, row = 70, (H - 140) / 7
    for i, k in enumerate(KEYS):
        bg, fg, ac = PAL[k]
        dr.rectangle([0, i * H / 7, W, (i + 1) * H / 7], fill=bg)
        y = i * H / 7
        put(dr, 90, y + 116, NAME[k], k, 84, ac)
        put(dr, 90, y + 212, ZHN[k], "zh", 60, fg)
        row1 = "Sphinx of black quartz, judge my vow 0123456789"
        put(dr, 780, y + 146, row1, k, fit(row1, k, W - 860, 118), fg)
        row2 = "ÀÇĐĘŁÑØŞŸŽßþ ΓΔΘΛΞΣΦΨΩ αβγδεζηθλμξπρςσφψω ∀∃∈∑∫√∞≤≠⊕ℝℂ"
        put(dr, 780, y + 268, row2, k, fit(row2, k, W - 860, 88), fg)
    return im


BLOCKS = [("ASCII", lambda u: u < 0x7F), ("Latin-1", lambda u: 0xA0 <= u < 0x100),
          ("Latin Extended-A +", lambda u: 0x100 <= u < 0x250 or 0x1E00 <= u < 0x1F00),
          ("Greek", lambda u: 0x370 <= u < 0x400)]


def charset(key):
    bg, fg, ac = PAL[key]
    im, dr = canvas(bg)
    put(dr, 80, 116, f"{NAME[key]}  {len(tf.CHARSET)} glyphs", key, 80, ac)
    put(dr, W - 80, 112, "字集總表：ASCII・西歐・中東歐・希臘・標點貨幣・數學", "zh", 48, fg, "r")
    rest = list(tf.CHARSET)
    order = []
    for _, f in BLOCKS:
        order += [c for c in rest if f(ord(c))]
    order += [c for c in rest if c not in set(order)]
    cols = 38
    rows = -(-len(order) // cols)
    cw, ch = (W - 120) / cols, (H - 200) / rows
    grid = tuple(int(int(bg[i:i + 2], 16) * .82 + int(fg[i:i + 2], 16) * .18) for i in (1, 3, 5))
    for i in range(cols + 1):
        dr.line([60 + i * cw, 160, 60 + i * cw, 160 + rows * ch], fill=grid, width=2)
    for j in range(rows + 1):
        dr.line([60, 160 + j * ch, W - 60, 160 + j * ch], fill=grid, width=2)
    s = 58
    for n, c in enumerate(order):
        x, y = 60 + (n % cols + .5) * cw, 160 + (n // cols) * ch
        w = layout(c, key, s)[1]
        put(dr, x, y + ch * .68, c, key, s if w < cw - 8 else s * (cw - 8) / w, fg, "m")
    return im


SHOW = {   # 大字、段落、數學、說明
    "base": ("Hamburg", "The heavy beam rests on a slant-topped post.", "∑ₙ 1/n² = π²/6", "粗橫樑、短豎斜切、樑端出頭；a r Q ~ 帶葉與波"),
    "bolt": ("Kinetic", "Zigzag stems lean right and snap in the middle.", "∮ E·dℓ = −∂Φ/∂t", "綠底閃電格：柱身折一下，樑端開成尖齒，整體右斜"),
    "step": ("Brickwork", "Thick block, thin block, then one step sideways.", "f : ℤ → ℤ/nℤ", "牛皮紙方塊格：粗細方塊錯開相接，斜筆變成樓梯"),
    "leaf": ("Vineleaf", "Round buds, drifting leaves, a ring that turns.", "ψ(x,t) = A·eⁱᵏˣ", "深紅長體格：圓點起筆、S 葉收尾，樑端是花苞"),
    "star": ("Firefly", "Jiji, Mimi & Fifi: a star sits on every i and j.", "‖x+y‖ ≤ ‖x‖+‖y‖", "紅色星與火焰格：i j 的點是星，柱子收腰、兩端外張"),
    "split": ("Bamboo", "One bright slit runs down through the main post.", "G/ker φ ≅ im φ", "左下剖縫格：主柱從中剖開，樑端成扇形"),
    "line": ("Lattice", "Every stroke is one weight, crossing at the corner.", "A ∩ (B ∪ C) ⊂ ℝⁿ", "右下等粗線格：筆畫在轉角穿出，像井字窗格"),
}


def show(key):
    bg, fg, ac = PAL[key]
    big, para, math_, zh = SHOW[key]
    im, dr = canvas(bg)
    put(dr, 140, 190, NAME[key], key, 110, ac)
    put(dr, W - 140, 186, zh, "zh", 56, fg, "r")
    s = fit(big, key, W - 280, 760)
    put(dr, W / 2, 870, big, key, s, fg, "m")
    for i, t in enumerate(("ABCDEFGHIJKLMNOPQRSTUVWXYZ", "abcdefghijklmnopqrstuvwxyz", "0123456789 &@#%€£$ !?¿¡ «»“”")):
        put(dr, 140, 1200 + i * 180, t, key, fit("ABCDEFGHIJKLMNOPQRSTUVWXYZ", key, 2350, 160), fg)
    put(dr, 2700, 1200, "ΑΒΓΔΘΛΞΣΦΨΩ", key, fit("ΑΒΓΔΘΛΞΣΦΨΩ", key, W - 2840, 130), ac)
    put(dr, 2700, 1380, "αβγδεζηθλμξπςσφψω", key, fit("αβγδεζηθλμξπςσφψω", key, W - 2840, 130), ac)
    put(dr, 2700, 1560, "ÅçęłñøšűžßþÐ", key, fit("ÅçęłñøšűžßþÐ", key, W - 2840, 130), ac)
    put(dr, 140, 1790, para, key, fit(para, key, W - 280, 150), fg)
    put(dr, 140, 2010, math_, key, 170, ac)
    put(dr, W - 140, 2010, "I l 1 | O 0 | ν v | υ u", key, 130, fg, "r")
    return im


LANG = [
    ("Français", "Portez ce vieux whisky au juge blond : çà, où, Noël, naïf, cœur."),
    ("Deutsch", "Zwölf Boxkämpfer jagen Viktor über den großen Deich. STRAẞE"),
    ("Español", "El pingüino hizo kilómetros bajo la lluvia; ¿añoraba? ¡Sí!"),
    ("Português", "À noite, vovó vê o ímã cair: ação, maçã, pôr, três."),
    ("Italiano", "Pranzo d’acqua fa volti sghembi: perché, così, più, là."),
    ("Nederlands", "Pa’s wijze lynx bezag vroom het fikse aquaduct. Ĳssel, één"),
    ("Svenska", "Flygande bäckasiner söka hwila på mjuka tuvor."),
    ("Dansk · Norsk", "Høj bly gom vandt fræk sexquiz på wc. Ærø, Østerås"),
    ("Íslenska", "Kæmi ný öxi hér, ykist þjófum nú bæði víl og ádrepa."),
    ("Polski", "Pchnąć w tę łódź jeża lub ośm skrzyń fig."),
    ("Čeština", "Příliš žluťoučký kůň úpěl ďábelské ódy."),
    ("Slovenčina", "Kŕdeľ ďatľov učí koňa žrať kôru. Ĺ, ŕ, ť"),
    ("Magyar", "Árvíztűrő tükörfúrógép."),
    ("Română", "Muzicologă în bej vând whisky și tequila, preț fix."),
    ("Türkçe", "Pijamalı hasta yağız şoföre çabucak güvendi. İIıi"),
    ("Hrvatski", "Gojazni đačić s biciklom drži hmelj u džepu nošnje."),
    ("Latviešu", "Glāžšķūņa rūķīši dzērumā čiepj Baha vākus. Ģ ģ"),
    ("Lietuvių", "Įlinkdama špaga pragręžė apvalų arbūzą. Ėjo ųžuolas"),
    ("Eesti · Suomi", "Põdur Zagrebi tšellomängija garaažis. Törkylempi äyräs"),
    ("Esperanto", "Eĥoŝanĝo ĉiuĵaŭde."),
    ("Cymraeg · Malti", "Ŵyth tŷ a gŵr; ġurdien ħdax żagħżugħ"),
]


def lang(key="base"):
    bg, fg, ac = PAL[key]
    im, dr = canvas(bg)
    put(dr, 120, 170, "Europe, in one frame", key, 120, ac)
    put(dr, W - 120, 166, "歐陸語言例句（各國慣用的測試句或其節錄）", "zh", 54, PAL[key][2], "r")
    n = len(LANG)
    for i, (l, t) in enumerate(LANG):
        y = 300 + i * (H - 370) / n
        put(dr, 860, y + 50, l, key, 54, ac if key != "base" else PAL[key][2], "r")
        put(dr, 930, y + 50, t, key, 84, fg)
    return im


# ---------------------------------------------------------------- 簡單的數學排版
class M:
    """一段式子：寬、上高、下深、畫法。"""

    def __init__(self, w, up, dn, draw):
        self.w, self.up, self.dn, self.draw = w, up, dn, draw


def T(text, key, s):
    w = layout(text, key, s)[1]
    return M(w, .74 * s, .2 * s, lambda dr, x, y, c: put(dr, x, y, text, key, s, c))


def row(*ms, gap=0):
    def draw(dr, x, y, c):
        for m in ms:
            m.draw(dr, x, y, c)
            x += m.w + gap
    return M(sum(m.w for m in ms) + gap * (len(ms) - 1), max(m.up for m in ms), max(m.dn for m in ms), draw)


def frac(a, b, s):
    w, ax, t = max(a.w, b.w) + .2 * s, .30 * s, .085 * s

    def draw(dr, x, y, c):
        dr.rectangle([x + .04 * s, y - ax - t / 2, x + w - .04 * s, y - ax + t / 2], fill=c)
        a.draw(dr, x + (w - a.w) / 2, y - ax - .16 * s - a.dn, c)
        b.draw(dr, x + (w - b.w) / 2, y - ax + .14 * s + b.up, c)
    return M(w, ax + .16 * s + a.up + a.dn, .14 * s - ax + b.up + b.dn, draw)


def big(sym, lo, hi, key, s):
    o = T(sym, key, s * 1.5)
    w = max(o.w, lo.w, hi.w)

    def draw(dr, x, y, c):
        o.draw(dr, x + (w - o.w) / 2, y + .2 * s, c)
        lo.draw(dr, x + (w - lo.w) / 2, y + .62 * s + lo.up, c)
        hi.draw(dr, x + (w - hi.w) / 2, y - 1.06 * s - hi.dn, c)
    return M(w, 1.06 * s + hi.up + hi.dn, .62 * s + lo.up + lo.dn, draw)


def scr(m, up=None, dn=None, s=100):
    """上標、下標（任意內容）。"""
    w = max(up.w if up else 0, dn.w if dn else 0)

    def draw(dr, x, y, c):
        m.draw(dr, x, y, c)
        if up:
            up.draw(dr, x + m.w, y - .42 * s, c)
        if dn:
            dn.draw(dr, x + m.w, y + .22 * s, c)
    return M(m.w + w + .04 * s, max(m.up, .42 * s + up.up if up else 0), max(m.dn, .22 * s + dn.dn if dn else 0), draw)


def formulas(k, s):
    t = lambda x, q=1.0: T(x, k, s * q)
    q = .58
    return [
        row(t("ζ(s) = "), big("∑", t("n=1", q), t("∞", q), k, s), t(" "), frac(t("1"), scr(t("n"), t("s", q), s=s), s),
            t(" = "), big("∏", t("p", q), t(" ", q), k, s), t(" "), frac(t("1"), row(t("1 − "), scr(t("p"), t("−s", q), s=s)), s)),
        row(big("∫", t("−∞", q), t("+∞", q), k, s), t(" "), scr(t("e"), t("−x²", q), s=s), t(" dx = √π")),
        row(frac(t("∂ψ"), t("∂t"), s), t(" = "), frac(t("iℏ"), t("2m"), s), t(" ∇²ψ − "), frac(t("i"), t("ℏ"), s), t(" V ψ")),
        row(t("∀ε > 0 ∃δ > 0 : |x − a| < δ ⇒ |ƒ(x) − L| < ε")),
        row(big("∮", t("∂Σ", q), t(" ", q), k, s), t(" F·dr = "), big("∬", t("Σ", q), t(" ", q), k, s), t(" (∇ × F)·dS")),
        row(t("Aut(ℚ(√2, √3)/ℚ) ≅ ℤ/2 ⊕ ℤ/2")),
        row(t("x = "), frac(t("−b ± √(b² − 4ac)"), t("2a"), s)),
        row(t("⟨φₘ, φₙ⟩ = δₘₙ ,  |⟨ƒ, g⟩| ≤ ‖ƒ‖ ‖g‖")),
    ]


def math_plate(key="base"):
    bg, fg, ac = PAL[key]
    im, dr = canvas(bg)
    put(dr, 120, 170, "∀ mathematics ∃ letters", key, 120, ac)
    put(dr, W - 120, 166, "希臘文與數學式（分式與上下限由樣張程式排位，字都是字型裡的字）", "zh", 50, PAL[key][2] if key == "base" else fg, "r")
    ms = formulas(key, 120)
    xs = (120, 2010)
    for i, m in enumerate(ms):
        c, r = i % 2, i // 2
        y = [450, 800, 1080, 1440][r]
        s = 120
        lim = 1780 if c == 0 else W - 2010 - 100
        if m.w > lim:
            m = formulas(key, 120 * lim / m.w)[i]
        m.draw(dr, xs[c], y, fg)
    y = 1650
    put(dr, 120, y + 60, "Ταχίστη αλώπηξ βαφής ψημένη γη, δρασκελίζει υπέρ νωθρού κυνός.", key, 106, ac)
    put(dr, 120, y + 190, "Ξεσκεπάζω την ψυχοφθόρα βδελυγμία. ΐ ΰ Ά Έ Ή Ί Ό Ύ Ώ · ϑ ϕ ϖ ϰ ϱ ϵ ς", key, 96, ac)
    put(dr, 120, y + 310, "≤≥≪≫≠≈≅≡∼∝≺⪯⊂⊆⊊∈∉∪∩∖∅∧∨¬⊢⊨⊤⊥⊕⊗⊙⊞→↦⇒⇔↪↠⇌⟶∞∂∇∫∬∭∮√∛", key, 92, fg)
    put(dr, 120, y + 430, "ℂℍℕℙℚℝℤ𝔸𝔼𝔽𝕂𝕊𝕋𝟙 ℏℓ℘ℑℜℵ ⟨⟩⟦⟧⌈⌉⌊⌋‖ x⁰¹²³⁴ⁿ⁺⁻ a₀₁₂₃ᵢⱼₖ ½⅓¾⅞ ′″‴ ★☆∎", key, 92, fg)
    return im


MAPPING = [   # 樣式、樣字、來源格、取了什麼
    ("base", "HEAnR", "左上紅字照片、深綠小格", "粗橫樑、短豎頂端斜切、樑端出頭 → 全部字的骨架"),
    ("base", "KVXy7", "示範第一個：弧形短豎", "弧筆 → K k R V v X x Y y 7 4 A 左腿"),
    ("base", "NZz", "綠底閃電格", "閃電斜筆 → N Z z"),
    ("base", "FTLΓΞ", "牛皮紙方塊格", "樑端多一塊方塊 → F T L Z Γ Σ Ξ 1 2 7"),
    ("base", "MWmw", "左下剖縫格", "中柱剖一條縫 → M W m w"),
    ("base", "ijrQ~*", "深紅長體格、幾何零件", "圓點、葉、波浪、星 → i j r Q ~ *"),
    ("bolt", "Hkmz", "綠底閃電格＋示範第二個", "全字母折柱、尖齒樑端、右斜 → Bolt"),
    ("step", "Hkmz", "牛皮紙格＋示範第三個", "粗細方塊錯開、樓梯斜筆 → Step"),
    ("leaf", "CEkz", "深紅長體格", "花苞起筆、S 葉收筆 → Leaf"),
    ("star", "Hijn", "紅色星與火焰格", "星點、收腰火焰柱 → Star"),
    ("split", "HEkn", "左下剖縫、扇形弧筆", "主柱剖縫、扇形樑端 → Split"),
    ("line", "AEOn", "右下等粗線變體", "等粗、轉角穿出成井字 → Line"),
]


def mapping():
    im, dr = canvas("#F3EBDD")
    put(dr, 120, 170, "From grid to glyph", "base", 120, PAL["base"][1])
    put(dr, W - 120, 166, "造型來源對照：哪一格的手法，用在哪些字", "zh", 56, "#1C1A19", "r")
    cw, rh = (W - 240) / 2, (H - 290) / 6
    for i, (k, g, src, use) in enumerate(MAPPING):
        x, y = 120 + (i // 6) * cw, 250 + (i % 6) * rh
        bg, fg, ac = PAL[k]
        dr.rectangle([x, y, x + 700, y + rh - 22], fill=bg)
        put(dr, x + 350, y + rh * .66, g, k, fit(g, k, 620, 200), fg, "m")
        put(dr, x + 740, y + rh * .30, src, "zh", 46, PAL["base"][1])
        for j, line in enumerate(use.split(" → ")):
            put(dr, x + 740, y + rh * .30 + 78 * (j + 1), ("→ " if j else "") + line, "zh", 40, "#1C1A19")
    return im


PLATES = {"01_title": title, "02_family": family, "03_mapping": mapping}
for _i, _k in enumerate(KEYS):
    PLATES[f"{4 + _i:02d}_{_k}"] = (show, _k)
PLATES.update({"11_languages": lang, "12_languages_leaf": (lang, "leaf"), "13_math": math_plate, "14_math_line": (math_plate, "line")})
for _i, _k in enumerate(KEYS):
    PLATES[f"{15 + _i:02d}_charset_{_k}"] = (charset, _k)


def make(name, out):
    f = PLATES[name]
    im = f[0](f[1]) if isinstance(f, tuple) else f()
    p = Path(out) / f"trabeo_{name}_{VER}.png"
    im.save(p)
    return p.name


def main():
    a = sys.argv[1:]
    if "--list" in a:
        return print("\n".join(PLATES))
    out, test = HERE.parent / "plates", False
    if "--out" in a:
        i = a.index("--out")
        out, test = Path(a[i + 1]), True
        del a[i:i + 2]
    out.mkdir(parents=True, exist_ok=True)
    names = [n for n in PLATES if not a or n in a or any(n.startswith(x) for x in a)]
    if not test:
        names = [n for n in names if not (out / f"trabeo_{n}_{VER}.png").exists()]
    with ProcessPoolExecutor(7) as ex:
        for r in ex.map(make, names, [str(out)] * len(names)):
            print(r)


if __name__ == "__main__":
    main()
