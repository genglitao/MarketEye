# -*- coding: utf-8 -*-
"""横向折叠 v1.0.1 / D08 可见收起图标 编码冒烟。

覆盖：4 窗展开态图标 item 存在、tag 绑定回调直调触发横向收起、点击图标
不误触窗口拖动 / 双击折叠 / 行点击、收起态图标被裁出可视区、K线窗按钮。
复用 折叠轮播/uikit.py 的 Harness（假行情 + 真实 UI 线程 + CONFIG 沙箱），
全程不碰用户真实配置。运行：python smoke_cico.py
"""
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
UIKIT_DIR = os.path.join(HERE, "..", "..", "..", "..", "盯盘君",
                         "折叠轮播", "v1.0.0", "scripts")
sys.path.insert(0, os.path.abspath(UIKIT_DIR))

from uikit import Harness, fix_base, fix_quotes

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
if h.app.sview is None:
    h.app.toggle_sview(True)
    h.pump(0.6)
if getattr(h.app, "bw_view", None) is None:
    h.app.toggle_block(True)
    h.pump(0.6)
h.pump(0.3)

p = h.app
sv = p.sview
bv = p.bw_view
mod = sys.modules.get("ticker_under_test") or h.tk

# ---- ① 展开态：自绘三窗图标 item 存在（tag=collapse_icon，热区+文字） ----
for name, v, cv in (("主窗", p, p.cv), ("盘面速览", sv, sv.cv), ("板块异动", bv, bv.cv)):
    n = len(cv.find_withtag("collapse_icon"))
    check(f"{name} 展开态图标 item 存在", n >= 2, f"count={n}")

# ---- ② tag 绑定：图标命中回调直调能收起，且不误触拖动/双击折叠 ----
# 主窗：记录收起前 pos 与折叠态，调用图标回调（等价点图标，事件被 break）
# 注意锚点取 self.pos 而非 root.winfo_x()——Harness 里两者可能不同步，
# toggle_collapse 一律以 self.pos 为锚（既有行为，右键菜单同路径）。
pos_x0 = p.pos["x"]
W_before = p.W
folded0 = p.folded
p._last_pos = None                     # 拖动标志：点图标不应进入拖动
p._on_collapse_icon(None)              # 直接走图标命中回调
h.pump(0.45)
check("主窗点图标→横向收起", p.collapsed and p.root.winfo_width() == p.HANDLE,
      f"collapsed={p.collapsed} w={p.root.winfo_width()} HANDLE={p.HANDLE}")
check("主窗点图标不进入拖动(未写 _last_pos)", p._last_pos is None,
      f"_last_pos={p._last_pos}")
check("主窗点图标锚右边缘补偿(=W−HANDLE)",
      abs(p.pos["x"] - (pos_x0 + W_before - p.HANDLE)) <= 2
      or p.pos["x"] == 0,
      f"pos.x {pos_x0}→{p.pos['x']}, W−HANDLE={W_before - p.HANDLE}")
check("主窗点图标不触发上下折叠", p.folded == folded0,
      f"folded {folded0}→{p.folded}")
# 收起态图标 item：主窗 build 走早返回，图标被 delete（隐藏）
n_col = len(p.cv.find_withtag("collapse_icon"))
check("主窗收起态图标隐藏", n_col == 0, f"count={n_col}")
p._on_collapse_icon(None)              # 再点（收起态图标已无，用回调模拟把手展开）
h.pump(0.45)
check("主窗展开恢复", not p.collapsed and p.root.winfo_width() > p.HANDLE,
      f"w={p.root.winfo_width()}")

# 板块异动：图标回调触发收起，且折叠态/位置不被误触
x0, y0 = bv.win.winfo_x(), bv.win.winfo_y()
folded0 = bv.folded
bv._on_collapse_icon(None)
h.pump(0.4)
check("板块异动点图标→横向收起", bv.collapsed and bv.win.winfo_width() == bv.HANDLE,
      f"w={bv.win.winfo_width()} HANDLE={bv.HANDLE}")
check("板块异动点图标不触发上下折叠", bv.folded == folded0)
bv._on_collapse_icon(None)
h.pump(0.4)
check("板块异动展开恢复", not bv.collapsed and bv.win.winfo_width() == bv.W)

# 盘面速览：图标回调触发收起
sv._on_collapse_icon(None)
h.pump(0.4)
check("盘面速览点图标→横向收起", sv.collapsed and sv.win.winfo_width() == sv.HANDLE,
      f"w={sv.win.winfo_width()} HANDLE={sv.HANDLE}")
sv._on_collapse_icon(None)
h.pump(0.4)
check("盘面速览展开恢复", not sv.collapsed and sv.win.winfo_width() == sv.W)

# ---- ③ tag_bind 注册校验：<Button-1> 绑定确实挂在 collapse_icon tag 上 ----
try:
    binds = p.cv.tag_bind("collapse_icon", "<Button-1>")
    check("主窗图标 tag_bind 已注册", bool(binds), f"{binds}")
except Exception as ex:
    check("主窗图标 tag_bind 已注册", False, repr(ex))

# ---- ④ K线窗按钮：工具栏右端按钮存在，收起随工具栏隐藏 ----
old_req = mod.KlineWin.request
mod.KlineWin.request = lambda self: None
try:
    kw = mod.KlineWin(h.app, "sz300750", "宁德时代")
    h.pump(0.4)
    kw.win.update()
    has_btn = hasattr(kw, "btn_collapse") and kw.btn_collapse.winfo_ismapped()
    check("K线窗工具栏收起按钮存在且可见", has_btn)
    kw.toggle_collapse()
    h.pump(0.4)
    check("K线窗收起时按钮随工具栏隐藏",
          not kw.btn_collapse.winfo_ismapped() and not kw.tb.winfo_ismapped())
    kw.toggle_collapse()
    h.pump(0.5)
    check("K线窗展开后按钮重现", kw.btn_collapse.winfo_ismapped())
    kw.close()
finally:
    mod.KlineWin.request = old_req

h.close()
print("=" * 46)
print("冒烟结果:", "全部通过" if not FAILS else f"失败 {FAILS}")
sys.exit(0 if not FAILS else 1)
