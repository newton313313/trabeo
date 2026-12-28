# -*- coding: utf-8 -*-
"""寫出七個字族（TTF、OTF、WOFF2）到 ../fonts。七個樣式平行跑。
在 codes 裡執行：python build_fonts.py            全部
                 python build_fonts.py base line   只做指定的樣式"""
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))


def warm(key):
    """第一階段：算外框、存快取、做外框檢查。"""
    import trabeo_font as tf
    tf.load_cache(key)
    tf.check([key])


def job(key):
    import trabeo_font as tf
    t = time.time()
    for k in list(tf.STYLES) if key == "base" else [key]:
        tf.load_cache(k)
    ps = tf.build_font(key)
    return key, [(p.name, p.stat().st_size // 1024) for p in ps], time.time() - t


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    import trabeo_font as tf
    keys = sys.argv[1:] or list(tf.STYLES)
    t0 = time.time()
    with ProcessPoolExecutor(max_workers=6) as ex:
        list(ex.map(warm, tf.STYLES if "base" in keys else keys))
        print(f"外框 {time.time() - t0:.1f} s")
        for k, ps, t in ex.map(job, keys):
            print(f"{k:6s} {t:5.1f} s ", "  ".join(f"{n} {s} KB" for n, s in ps))
    print(f"共 {time.time() - t0:.1f} s")
