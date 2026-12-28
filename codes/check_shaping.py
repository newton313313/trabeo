# -*- coding: utf-8 -*-
"""用真正的排版引擎（HarfBuzz）和瀏覽器用的字型檢查器（OTS）測試字型檔。

需要 uharfbuzz 和 opentype-sanitizer；這兩個套件「不要」裝進 Anaconda base，另建一個虛擬環境再裝：
    python -m venv <暫存資料夾>\\venv
    <暫存資料夾>\\venv\\Scripts\\python -m pip install uharfbuzz fonttools brotli opentype-sanitizer
在 codes\\ 裡執行： <暫存資料夾>\\venv\\Scripts\\python check_shaping.py [Trabeo-Regular …]
"""
import sys
from pathlib import Path

import uharfbuzz as hb
from fontTools.ttLib import TTFont

FONTS = Path(__file__).resolve().parents[1] / "fonts"
sys.stdout.reconfigure(encoding="utf-8")
bad = []


def ok(cond, msg):
    if not cond:
        bad.append(msg)


def shape(font, text, **feat):
    b = hb.Buffer()
    b.add_str(text)
    b.guess_segment_properties()
    hb.shape(font, b, {k: bool(v) for k, v in feat.items()})
    names = [i.codepoint for i in b.glyph_infos]
    pos = [(p.x_advance, p.x_offset, p.y_offset) for p in b.glyph_positions]
    return names, pos


def load(path):
    return hb.Font(hb.Face(hb.Blob.from_file_path(str(path))))


def bounds(tt, gid):
    from fontTools.pens.boundsPen import BoundsPen
    gs = tt.getGlyphSet()
    p = BoundsPen(gs)
    gs[tt.getGlyphName(gid)].draw(p)
    return p.bounds


ONLY = sys.argv[1:]                              # 只測這幾個檔名（方便同時開好幾個程序）
for path in sorted(FONTS.glob("*.ttf")):
    if ONLY and path.stem not in ONLY:
        continue
    f, tt = load(path), TTFont(path)
    main = path.stem == "Trabeo-Regular"
    cm = tt.getBestCmap()
    # 1. 字距：會碰在一起開口的一對要變窄，而且 OTF 和 TTF 的結果一樣
    o = load(path.with_suffix(".otf"))
    ks = {}
    for t in ("AV", "To", "LT", "Ty", "VA", "P.", "nn", "HH", "Γα", "Πn"):
        w1 = sum(p[0] for p in shape(f, t)[1])
        w0 = sum(p[0] for p in shape(f, t, kern=0)[1])
        w2 = sum(p[0] for p in shape(o, t)[1])
        ks[t] = w1 - w0
        ok(abs(w1 - w2) <= 1, f"{path.stem} {t}: TTF 和 OTF 的字距不同 {w1} {w2}")
    ok(sum(ks[t] < 0 for t in ("AV", "To", "LT", "Ty", "P.")) >= 4, f"{path.stem}: 字距沒有作用 {ks}")
    ok(ks["HH"] == ks["nn"] == 0, f"{path.stem}: HH、nn 不該有字距 {ks}")
    # 2. 組合用重音：分解寫法和現成字的位置要一樣
    for base, mk, pre in (("e", "\u0301", "é"), ("i", "\u0301", "í"), ("A", "\u030a", "Å"), ("c", "\u0327", "ç"), ("x", "\u0302", None),
                          ("Q", "\u0304", None), ("j", "\u030c", "ǰ"), ("α", "\u0301", "ά"), ("∇", "\u0303", None)):
        n, p = shape(f, base + mk)
        if pre and ord(pre) in cm:
            ok(len(n) == 1, f"{path.stem}: {base}+U+{ord(mk):04X} 沒有合成 {n}")
            continue
        ok(len(n) == 2 and p[1][0] == 0, f"{path.stem}: {base}+U+{ord(mk):04X} → {n} {p}")
        if len(n) != 2 or base == "∇":
            continue
        bb, mb = bounds(tt, n[0]), bounds(tt, n[1])
        x = p[0][0] + p[1][1] + (mb[0] + mb[2]) / 2
        cx = (bb[0] + bb[2]) / 2
        if "Bolt" in path.stem:                  # 右斜的樣式：重音本來就該跟著斜線往右
            cx += .22 * ((mb[1] + mb[3]) / 2 + p[1][2] - (bb[1] + bb[3]) / 2)
        ok(abs(x - cx) < 100, f"{path.stem}: {base}+U+{ord(mk):04X} 重音水平位置偏 {x - cx:.0f}")
        ok(mb[1] + p[1][2] > bb[3] - (100 if base == "j" else 0), f"{path.stem}: {base}+U+{ord(mk):04X} 重音壓到字")
        if base == "j":
            ok(n[0] != tt.getGlyphID(cm[ord("j")]), f"{path.stem}: j 加重音時點沒有拿掉")
    # 3. 樣式切換
    if main:
        text = [chr(u) for u in cm if u > 32]
        base_ = {c: shape(f, c)[0] for c in text}
        for i in range(1, 7):
            tag = f"ss{i:02d}"
            ch = [c for c in text if shape(f, c, **{tag: 1})[0] != base_[c]]
            same = [c for c in text if c not in ch]
            print(f"    {tag}: 換掉 {len(ch)}/{len(text)} 個字；沒換的 {''.join(c for c in same if c.isprintable())[:40]!r}")
            ok(len(ch) >= len(text) - 40, f"{tag} 只換了 {len(ch)} 字")
            w = [p[0] for p in shape(f, "Hamburg", **{tag: 1})[1]]
            ok(all(x > 100 for x in w), f"{tag} 寬度不對 {w}")
    print(f"{path.stem:22s} 字距 {ks}")

try:
    import ots
except ImportError:
    print("沒有 opentype-sanitizer，OTS 檢查略過")
else:
    n = 0
    for p in sorted(FONTS.iterdir()):
        if (not ONLY or p.stem in ONLY) and p.suffix in (".ttf", ".otf", ".woff2"):
            r = ots.sanitize(str(p), capture_output=True)
            n += 1
            ok(r.returncode == 0, f"OTS {p.name}: {r.stderr.decode(errors='replace')[:300]}")
    print(f"OTS 檢查了 {n} 個檔")
print("\n".join(bad) if bad else "全部通過")
sys.exit(bool(bad))
