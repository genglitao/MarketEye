# -*- coding: utf-8 -*-
"""横向折叠 编码冒烟：4 个悬浮窗收起/展开、把手层、几何、两态正交、拖动落盘。

复用 折叠轮播/uikit.py 的 Harness（假行情 + 真实 UI 线程 + CONFIG 沙箱），
全程不碰用户真实配置。运行：python smoke_collapse.py
"""
import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
UIKIT_DIR = os.path.join(HERE, "..", "..", "..", "..", "盯盘君",
                         "折叠轮播", "v1.0.0", "scripts")
sys.path.insert(0, os.path.abspath(UIKIT_DIR))

from PIL import ImageGrab
import uikit
from uikit import Harness, fix_base, fix_quotes, count_near

OUT = os.path.join(HERE, "smoke_collapse.png")
FAILS = []


def check(name, cond, detail=""):
    print(f"[{'OK' if cond else '!!'}] {name} {detail}")
    if not cond:
        FAILS.append(name)


# 清掉沙箱残留位置文件（内含折叠态，会让被测窗直接折叠启动）
_pos_leftover = os.path.join(os.path.abspath(UIKIT_DIR), "_tc_position.json")
if os.path.exists(_pos_leftover):
    os.remove(_pos_leftover)
cfg = fix_base()
cfg["sview_on"] = True
cfg["block_on"] = True
h = Harness(cfg=cfg, quotes=fix_quotes(), pos=(260, 110))
if h.app.folded:
    h.unfold()
    h.pump(0.5)
h.pump(0.4)

# 确保 SView / BView 两个子窗已创建（开关默认按 cfg 起，缺则显式开）
if h.app.sview is None:
    h.app.toggle_sview(True)
    h.pump(0.6)
if getattr(h.app, "bw_view", None) is None:
    h.app.toggle_block(True)
    h.pump(0.6)
h.pump(0.3)


def subviews():
    """收集 app 上所有已创建的悬浮窗实例（含主窗）。"""
    out = {"panel": h.app}
    for attr in ("sview", "bw_view"):
        v = getattr(h.app, attr, None)
        if v is not None:
            out[attr] = v
    return out


views = subviews()
print("已创建悬浮窗:", {k: type(v).__name__ for k, v in views.items()})

# ---- ① 主窗收起：几何宽=把手宽、把手层存在、截图 ----
p = h.app
w_expanded = p.root.winfo_width()
p.toggle_collapse()
h.pump(0.5)
w_collapsed = p.root.winfo_width()
check("主窗收起宽=把手宽", w_collapsed == p.HANDLE,
      f"{w_expanded}→{w_collapsed}, HANDLE={p.HANDLE}")
check("主窗收起把手层存在",
      len(p.cv.find_withtag("collapse")) > 0)
# 收起态截图
x, y = p.root.winfo_x(), p.root.winfo_y()
img = ImageGrab.grab(bbox=(x, y, x + p.HANDLE, y + p.cur_h()), all_screens=True)
img.save(OUT)
# 把手底色（head 深蓝）应占多数，非透明键色
head_px = count_near(img, "#1D2431", tol=20)
check("把手可见(head 色为主)", head_px > 30, f"head px={head_px}")

# ---- ② 主窗展开：宽恢复、把手层清空 ----
p.toggle_collapse()
h.pump(0.5)
check("主窗展开宽恢复", p.root.winfo_width() == w_expanded,
      f"{p.root.winfo_width()} vs {w_expanded}")
check("主窗展开把手层清空",
      len(p.cv.find_withtag("collapse")) == 0)

# ---- ③ 两态正交：收起 + 上下折叠 = 把手宽 × 标题栏高 ----
p.toggle_fold()                      # 上下折叠
h.pump(0.3)
p.toggle_collapse()                  # 再收起
h.pump(0.4)
check("收起+折叠两态叠加(宽=把手,高=标题栏)",
      p.root.winfo_width() == p.HANDLE and abs(p.root.winfo_height() - p.head_h) <= 2,
      f"w={p.root.winfo_width()} h={p.root.winfo_height()} head={p.head_h}")
# 还原
p.toggle_collapse()
p.toggle_fold()
h.pump(0.4)

# ---- ④ 收起态可拖动 + 落盘位置 ----
p.toggle_collapse()                  # 收起
h.pump(0.3)
old_x, old_y = p.root.winfo_x(), p.root.winfo_y()
p._collapse_press = True             # 模拟按下
p._sx, p._sy = old_x + 5, old_y + 5
p._wx, p._wy = old_x, old_y
p._moved = True
p._last_pos = (old_x + 60, old_y + 30)
p.on_release(None)                   # 拖完落盘（视为有位移）
h.pump(0.4)
saved_pos = json.load(open(uikit._POS if hasattr(uikit, "_POS") else
                           os.path.join(os.path.abspath(UIKIT_DIR), "_tc_position.json"),
                           encoding="utf-8"))
check("收起态拖动落盘位置", saved_pos.get("x") == old_x + 60
      and saved_pos.get("y") == old_y + 30,
      f"pos={saved_pos}")
p.toggle_collapse()                  # 展开
h.pump(0.3)

# ---- ⑤ 子悬浮窗（SView/BView）收起/展开 ----
for attr, v in views.items():
    if attr == "panel" or v is None:
        continue
    if not hasattr(v, "cur_w") or not hasattr(v, "toggle_collapse"):
        continue
    w0 = v.win.winfo_width()
    v.toggle_collapse()
    h.pump(0.35)
    w1 = v.win.winfo_width()
    handles = len(v.cv.find_withtag("collapse"))
    check(f"{attr} 收起宽=把手 + 把手层", w1 == v.HANDLE and handles > 0,
          f"{w0}→{w1}, handles={handles}")
    v.toggle_collapse()
    h.pump(0.35)
    check(f"{attr} 展开宽恢复 + 把手清空",
          v.win.winfo_width() == w0 and len(v.cv.find_withtag("collapse")) == 0,
          f"{v.win.winfo_width()} vs {w0}")

# ---- ⑥ KlineWin 专用收起：pack 切换、w 保护、展开三图重排 ----
tk_mod = h.app.root.tk
mod = sys.modules.get("ticker_under_test")
if mod is None:
    mod = h.tk
# stub 掉网络请求，避免冒烟卡在取数
old_req = mod.KlineWin.request
mod.KlineWin.request = lambda self: None
try:
    kw = mod.KlineWin(h.app, "sz300750", "宁德时代")
    h.pump(0.4)
    w_open = kw.winfo_width() if hasattr(kw, "winfo_width") else kw.win.winfo_width()
    kw.win.update()
    w_open = kw.win.winfo_width()
    tb_vis = kw.tb.winfo_ismapped()
    cv_vis = kw.cv.winfo_ismapped()
    kw.toggle_collapse()               # 收起
    h.pump(0.4)
    kw.win.update()
    w_col = kw.win.winfo_width()
    check("K线窗收起宽=系统下限把手 + 工具条/画布隐藏",
          w_col == kw._col_w and w_col < w_open // 3
          and not kw.tb.winfo_ismapped()
          and not kw.cv.winfo_ismapped() and kw.handle_cv is not None,
          f"{w_open}→{w_col}, _col_w={kw._col_w}, HANDLE(目标)={kw.HANDLE}")
    # 记忆宽未被 HANDLE 覆盖（save_state 用记忆值）
    state_before = json.load(open(uikit.cfg_path(), encoding="utf-8"))
    kw.save_state()
    state_after = json.load(open(uikit.cfg_path(), encoding="utf-8"))
    saved_w = state_after.get("kline", {}).get("w")
    check("K线窗收起态保存不丢记忆宽",
          saved_w is not None and saved_w >= 640,
          f"kline.w={saved_w}")
    kw.toggle_collapse()               # 展开
    h.pump(0.5)
    kw.win.update()
    check("K线窗展开宽恢复 + 工具条/画布重现",
          kw.win.winfo_width() == w_open and kw.tb.winfo_ismapped()
          and kw.cv.winfo_ismapped() and kw.handle_cv is None,
          f"{kw.win.winfo_width()} vs {w_open}")
    kw.close()
finally:
    mod.KlineWin.request = old_req

h.close()
print("=" * 46)
print("冒烟结果:", "全部通过" if not FAILS else f"失败 {FAILS}")
sys.exit(0 if not FAILS else 1)
