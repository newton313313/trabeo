# -*- coding: utf-8 -*-
"""ManimGL 用法示範（不必安裝字型）。在 codes\\ 裡執行：
    manimgl demo_manimgl.py TrabeoDemo -w -m
第一次約要一分鐘（manimpango 處理臨時登記的字型很慢），之後文字會從快取讀。
"""
import sys
from pathlib import Path

from manimlib import *

sys.path.insert(0, str(Path(__file__).resolve().parent))
import trabeo_font  # noqa: E402

ROWS = (
    ("base", "Trabeo — AVATAR To Type 0O1Il"),
    ("base", "Zwölf Boxkämpfer · Łódź · Příliš žluťoučký"),
    ("base", "∀ε&gt;0 ∃δ&gt;0 : |x−a|&lt;δ ⇒ |ƒ(x)−ƒ(a)|&lt;ε"),
    ("line", "Line  A ∩ B ⊂ ℝⁿ,  ∮ F·dr = ∬ ∇×F·dS"),
)
trabeo_font.register("base", "line")                 # 只讓這個程序看得到這兩款；已安裝的話不用寫


class TrabeoDemo(Scene):
    def construct(self):
        rows = VGroup(*[MarkupText(t, font=trabeo_font.STYLES[k].family, font_size=40) for k, t in ROWS])
        rows.arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        self.play(FadeIn(rows), run_time=0.5)
        self.wait(0.5)
