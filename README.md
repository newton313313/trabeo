# Trabeo —— 橫樑與短豎的拉丁字型

![Trabeo family](samples/family.png)

**Trabeo** is a free display typeface built from beams and posts: one main style and six variants (Bolt, Step, Leaf, Star, Split, Line).
Each has 766 glyphs covering Latin, Western and Central European letters, Greek and common mathematical symbols.
Licensed under the [SIL Open Font License 1.1](OFL.txt). To install, download the `.ttf` files in [`fonts/`](fonts) and open them.
The rest of this file is in Traditional Chinese.

（本檔的相對路徑以這個資料夾為基準，在作者的電腦上是 `manim\projects\art\trabeo\`；指令的執行資料夾寫在每段前面。）

一套自製的拉丁／希臘／數學字型，靈感來自一張把同一個漢字畫成許多種造型的參考圖。
那張圖每一格各有一種處理筆畫的手法；這裡把手法拆出來，用在英文字母、歐陸字母、希臘字母和數學符號上。

- 主樣式 **Trabeo**（方筆），加上六款變體：**Bolt** 閃電、**Step** 階梯、**Leaf** 飄葉、**Star** 星焰、**Split** 剖縫、**Line** 格線。
- 每款都畫了同樣的 766 個字；另有空白字元和組合用重音，共 787 個碼位。
- 名稱取自拉丁文 trabs（樑）。2026-12-28 查過網路與本機字型清單，沒有找到同名字型。
- 版本 1.001（2026-12-28）。1.001 只加上授權文字，字形和 1.000 相同。

> **授權：SIL Open Font License 1.1**（使用者 2026-12-28 決定），全文在 `OFL.txt`。字型檔和產生它的程式都適用。
> 可以免費使用（包括商用）、修改、再散布；不能把字型檔單獨拿去賣；改作的字型也要用 OFL。沒有保留字型名稱。
>
> 參考圖（圖上標示 ©YINGSTAR｜文字歷史｜文字風景）只取造型手法，沒有描圖，字型裡也沒有放漢字。
> 圖只留在本機 `ref\`，已列入 `.gitignore`，不外傳也不上傳 GitHub。

## 一、資料夾

| 位置 | 內容 |
|---|---|
| `OFL.txt` | 授權全文 |
| `samples\` | 給 GitHub 頁面看的四張縮小樣張 |
| `fonts\` | 七款字型，各有 `.ttf`（安裝用）、`.otf`、`.woff2`（網頁用） |
| `plates\` | 21 張 3840×2160 樣張（不進 git，可重畫） |
| `codes\` | 全部程式：字形、字型產生、檢查、樣張 |
| `ref\` | 參考圖（只在本機） |

樣張：

| 檔名 `plates\trabeo_…_v1.png` | 內容 |
|---|---|
| `01_title`、`02_family`、`03_mapping` | 標題、七款並列、造型來源對照 |
| `04_base` … `10_line` | 每款一張：大字、字母表、希臘、重音、例句、數學、易混字 |
| `11_languages`、`12_languages_leaf` | 二十多種歐陸語言例句（主樣式、Leaf） |
| `13_math`、`14_math_line` | 希臘文例句與數學式（主樣式、Line） |
| `15_charset_base` … `21_charset_line` | 每款的字集總表 |

歐陸語言與數學：

![Languages](samples/languages.png)

![Mathematics](samples/math.png)

## 二、設計規則

**共同骨架（七款都一樣）：**

1. **橫筆是樑，直筆是柱。** 一個字先決定幾根樑、幾根柱，再決定接法。主樣式的柱寬 156、樑高 136（每 em 1000 單位；小寫是 142、116）。
2. **樑可以穿出柱外。** A、B、E、H、K、P、R 等字的樑在柱外多出一小段。
3. **字裡的白很小。** 字腔是窄的方孔，字才會粗而緊。
4. **高度固定：** 大寫 700、x 高 520、上伸 740、下伸 −200。數字等寬。
5. **形近字一定要分得開：**
   - I 有上下樑，l 有右下腳，1 有左上角與底樑；0 中間有一點，O 沒有。
   - ν 是兩筆直斜、左上出頭，v 是兩筆彎。υ 底部是圓的或切角的，u 右下有腳。
   - 方角的三款（Bolt、Step、Line）裡，拉丁字母用直角，希臘字母和 ∪ ∩ ⊂ ∈ ○ ⊕ 用切角，所以 σ 和 o、⊕ 和 ⊞ 不會混。

**七款只差在「筆畫怎麼收、怎麼折」：**

| 款式 | 柱 | 樑端 | 轉角 | 點 | 其他 |
|---|---|---|---|---|---|
| Trabeo 方筆 | 頂端斜切 | 平，微斜 | 一角大圓、一角小圓 | 圓 | |
| Bolt 閃電 | 在白縫處左右折一下 | 開成尖齒 | 直角／切角 | 斜方塊 | 整體右斜 0.22 |
| Step 階梯 | 粗細方塊左右錯開 | 多一塊方塊 | 直角／切角 | 兩塊錯開 | 斜筆是樓梯 |
| Leaf 飄葉 | 頂端是斜葉切口 | 左端圓苞、右端葉尖 | 圓 | 圓 | K k R 的腿是葉 |
| Star 星焰 | 收腰、兩端外張 | 彎成火焰尖 | 圓 | 五角星 | 筆畫較細 |
| Split 剖縫 | 頂端倒梯形，主柱剖一條縫 | 扇形 | 圓 | 倒梯形 | 最粗 |
| Line 格線 | 等粗細線 | 平 | 兩筆互相穿出，像井字 | 方 | 最細 |

程式裡的字形只寫「這裡一根樑、那裡一根柱、這裡一個轉角」，由 `codes\tb_engine.py` 依款式畫出來。所以七款的字一定共用骨架。

## 三、造型來源對照：哪一格 → 哪些字母／樣式

| 參考圖的哪一格 | 取了什麼手法 | 主樣式裡用在 | 整款使用 |
|---|---|---|---|
| 左上紅色粗方筆（照片）、深綠小格 | 粗橫樑、樑端出頭、短豎頂端斜切 | 全部字母的骨架；最明顯：H E A n h b k R | Trabeo |
| 示範的第一個：弧形短豎 | 直筆改成弧筆 | K k R V v X x Y y 7 4，A 的左腿 | Trabeo、Star、Split |
| 綠底白字的閃電格、示範的第二個 | 筆畫中段折一下、尖角、右斜 | N Z z 的斜筆 | **Bolt** |
| 牛皮紙的粗細方塊、示範的第三個 | 方塊一階一階錯開 | F T L Z Γ Σ Ξ 1 2 7 的樑端方塊 | **Step** |
| 深紅長體格（圓點、S 葉、圓圈迴轉） | 圓點起筆、葉形收筆、淚滴形圓圈 | i j 的圓點、r 的葉、Q 的尾巴、a 的圓肚 | **Leaf** |
| 紅色長方體（圓點與波浪）、幾何裝飾零件 | 波浪、倒三角、五角星、三角形 | ~ ñ ≈ 的波浪；! ' " 的倒三角；* ★；∇ Δ 與箭頭 | Leaf |
| 紅色彎頭、星形、火焰彎豎 | 星形的點、收腰外張的柱 | * ★ ☆ | **Star** |
| 左下剖縫、扇形弧筆 | 粗柱中間開一條縫、末端張成扇形 | M W m w 的中柱；C G S c 的彎端 | **Split** |
| 右下一組等粗線變體 | 等粗、筆畫互相穿出、樑的數目可變 | A 的雙橫樑、E 的四橫樑、0 的中點 | **Line** |

圖示版：

![Mapping](samples/mapping.png)

## 四、字集

| 區塊 | 內容 |
|---|---|
| ASCII | 95 個全部 |
| Latin-1 補充 | 全部 |
| Latin Extended-A | 全部，另加 Ș ș Ț ț ẞ ƒ Ẁ Ẃ Ẅ Ỳ Ẽ Ǎ Ǐ Ǒ Ǔ Ḥ Ṭ 等（含對應小寫） |
| 希臘 | 大小寫、單調重音（ά Ή ΐ ΰ …）、ς、變體 ϑ ϕ ϖ ϰ ϱ ϵ ϴ、Ϝ ϝ |
| 運算與關係 | ± ∓ × ÷ · ∘ ∗ ⊕ ⊖ ⊗ ⊘ ⊙ ⊞ ⊠；≤ ≥ ≪ ≫ ≠ ≈ ≅ ≃ ≡ ∼ ∝ ≺ ⪯ ≔ ≜ 與多數否定形 |
| 集合與邏輯 | ∈ ∉ ∋ ⊂ ⊆ ⊊ ∪ ∩ ⊔ ⊓ ∅ ∖ ∀ ∃ ∄ ∧ ∨ ¬ ⊢ ⊨ ⊤ ⊥ ∴ ∵ |
| 微積分與大型運算 | ∂ ∇ ∞ √ ∛ ∜ ∫ ∬ ∭ ∮ ∯ ∑ ∏ ∐ ⋀ ⋁ ⋂ ⋃ ⨀ ⨁ ⨂ ⨆ |
| 箭頭 | ← ↑ → ↓ ↔ ↕ 斜向四個、↦ ↩ ↪ ↠ ⇀ ⇌ ⇐ ⇒ ⇔ ⟵ ⟶ ⟹ ⟺ ⟼ 等 |
| 括號 | ⟨ ⟩ ⟦ ⟧ ⌈ ⌉ ⌊ ⌋ ‖ |
| 黑板粗體 | 𝔸–𝕐 全部大寫（ℂ ℍ ℕ ℙ ℚ ℝ ℤ 在其中）與 𝟙 |
| 上下標、分數 | ⁰–⁹ ₀–₉ ⁺ ⁻ ⁼ ⁽ ⁾，常用字母上下標；½ ⅓ ¼ ⅕ ⅙ ⅛ 系列 |
| 其他 | ℏ ℓ ℘ ℑ ℜ ℵ Å Ω ℧；引號、破折號、† ‡ • … ‰ ′ ″；€ £ ¥ ¢ ₩ ₫ ₹ ₺ ₽ ₿；© ® ™ № § ¶；幾何圖形與星形 |

重音字由 `codes\tb_marks.py` 依每個字的頂點與底部錨點自動組合。

OpenType 功能：

- `kern`：字母、數字、標點之間的字距，由字形輪廓量出來。
- `ccmp`、`mark`：沒有現成字的組合也能疊重音，例如 x + U+0302 → x̂。i、j 會自動去點。
- `ss01`–`ss06`：只在主字型 Trabeo 裡，依序切換成 Bolt、Step、Leaf、Star、Split、Line，全部 766 字都能換。

## 五、安裝

這台電腦在 2026-12-28 已裝好七款（目前使用者）。重建字型後或換一台電腦時，再裝一次：

1. 在 app 的 **Terminal 面板**裡執行，不要讓代理人用自己的工具執行。代理人的工具寫的是 app 私有的登錄檔副本，其他程式看不到。
2. 先切到 `manim\projects\art\trabeo\codes`，再執行：

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\install_fonts.ps1
```

3. 它只裝給目前使用者，不需要管理員，最後會列出 Windows 看得到的 Trabeo 字型。
4. 解除安裝：同一行最後加 ` -Remove`。
5. 換新版時腳本會先移除舊版再裝。不要直接把新檔蓋過舊檔：DirectWrite 會說「找不到檔案」，Word、瀏覽器、ManimGL 都用不了那一款（2026-12-28 遇過，移除再裝就好）。

也可以在檔案總管裡全選 `fonts\*.ttf`，按右鍵選「安裝」。

## 六、使用

**ManimGL，已安裝：**

```python
Text("Zwölf Boxkämpfer", font="Trabeo")
Text("∮ F·dr = ∬ ∇×F·dS", font="Trabeo Line")
```

**ManimGL，不安裝：** 在場景檔開頭登記，只對這次執行有效。例子見 `codes\demo_manimgl.py`。

```python
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "art" / "trabeo" / "codes"))   # 從 projects\<計畫>\codes\scenes\ 算起
import trabeo_font
trabeo_font.register("base", "line")       # 只登記要用的款式：base bolt step leaf star split line
```

- 臨時登記很慢：manimpango 每多登記一款，每段新文字約多 3 秒。算過的文字會從快取讀。已安裝的字型沒有這個問題（實測每段約 0.1 秒，和 Arial 一樣），`register` 也會自動略過它們；剛重建、還沒重新安裝時用 `register("base", force=True)`。
- 字型改版後，ManimGL 會繼續用快取裡的舊字形。這時要跑 `manimgl --clear-cache`。
- `Text` 不能直接開 `ss01`。要變體就直接用該款的字型名稱。
- 複雜的數學式仍建議用 `Tex`。這套字型沒有 LaTeX 用的數學表。

**Pillow：**

```python
ImageFont.truetype("fonts/TrabeoBolt-Regular.ttf", 120)
```

**網頁：**

```css
@font-face { font-family: Trabeo; src: url(fonts/Trabeo-Regular.woff2); }
h1 { font-family: Trabeo; font-feature-settings: "ss03"; }   /* 飄葉 */
```

**combkit（1.303.0 起）：** `combkit.trabeo_text`（排字、SVG、登記）與 `combkit.draw.trabeo_draw`（不經過 Pango 的字、七款之間變形）。
字形程式改過之後，在 `projects\combkit` 裡執行 `python tools/sync_from_trabeo.py`。

## 七、重建與檢查

在 `codes\` 裡執行：

| 指令 | 做什麼 | 時間 |
|---|---|---|
| `python build_fonts.py [款式…]` | 重新產生 `fonts\` 的 21 個檔（會覆蓋） | 約 35 秒 |
| `python check_fonts.py` | 機械檢查 | 約 11 秒 |
| `python check_shaping.py` | HarfBuzz 與 OTS 測試。要另建虛擬環境，做法寫在檔案開頭 | 幾秒 |
| `python specimens.py` | 畫樣張，已有的檔不覆蓋。改版時把 `VER` 改成 `v2` | 約 25 秒 |
| `python specimens.py --out <資料夾> 05 13` | 試畫其中幾張到別處 | |
| `python preview.py base,line "文字" 輸出.png 200` | 不產生字型就先看輪廓 | |
| `python grid.py leaf greek 輸出.png` | 看一款的某個區塊（ascii、latin、greek、math） | |

只用 Anaconda base 原有的套件（fontTools、skia-pathops、numpy、Pillow）。**不要為這個計畫在 base 裡裝任何東西。**

程式分工：`tb_engine.py` 筆畫引擎與七款的收筆；`tb_latin.py` 拉丁字母、數字、標點、貨幣；`tb_math.py` 希臘與數學；
`tb_marks.py` 重音；`trabeo_font.py` 字集、字距、產生字型、`register()`。

## 八、檢查結果（2026-12-28，版本 1.001）

**機械檢查，七款全部通過：**

- 787 個碼位都在；766 個字都有非空的外框，外框方向、重疊、碎片、寬度正常；TTF、OTF、WOFF2 內容一致，fontTools 可以重開。
- Pillow 把每個字實際畫出來過。
- 重音沒有壓到字身。易混字兩兩比對的重疊率都不超過 0.90，i 和 í 另外只比上半部。
- HarfBuzz：字距有作用（To、LT、P. 收緊，HH、nn 為 0），TTF 和 OTF 一致；組合重音位置正確；`ss01`–`ss06` 各換掉全部 766 個字。
- OTS（瀏覽器用的字型檢查器）：21 個檔都接受。
- ManimGL 的 `Text`：七款都建立過文字並畫出來核對；`demo_manimgl.py`（主樣式與 Line）正式渲染過 720p。

**用眼睛看過：** 七款的 ASCII、希臘、數學與重音字表，以及全部 21 張樣張。

**沒有檢查：**

- 已用 `install_fonts.ps1` 安裝，Windows 字型清單看得到七款；但還沒在 Word、瀏覽器、Illustrator 等軟體裡實際打字試過。
- 沒有在別台電腦上安裝過（安裝、移除、換新版在這台 Windows 11 都執行過）。
- 沒有印出來看過，也沒試過 macOS、Linux。

## 九、已知限制

- 沒有西里爾字母、越南文、多調希臘文（ἀ ᾳ …）。
- 沒有花體、哥德體、小寫黑板粗體的數學字母（ℒ 𝔤 𝕜 …），也沒有 ≲ ⊎ ⋊ ⇝ 這類較少用的符號。
- 沒有 OpenType MATH 表，所以不能當 XeTeX／Word 的數學字型。∑、∫ 和括號只有一種大小。
- 上下標與分數是縮小的字，小字級時筆畫偏細。Line 最明顯。
- 每款只有一個粗細，沒有真正的斜體。Bolt 本身就是右斜的。
- 沒有做 hinting，螢幕上 16 px 以下會糊。這是標題用的字型，不適合長篇內文。
- 組合用重音一個字只能疊一個，不支援疊兩層。
- 切到 `ss01`–`ss06` 時，字距沿用主樣式的寬度設計，沒有重新計算。要精確字距就用該款自己的字型檔。
- Bolt 的 Đ/D、S/5 是全部易混字裡最接近的（重疊率 0.90、0.88），小字級時要留意。
- 各國語言例句只檢查了字形，沒有請母語者看過重音的習慣位置。
