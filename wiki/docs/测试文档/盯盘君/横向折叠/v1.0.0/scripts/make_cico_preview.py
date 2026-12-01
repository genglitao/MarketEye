# -*- coding: utf-8 -*-
"""生成收起图标预览：4 个悬浮窗展开态（含 › 图标）实际截图堆叠。沙箱配置。"""
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
UIKIT_DIR = os.path.join(HERE, "..", "..", "..", "..", "盯盘君",
                         "折叠轮播", "v1.0.0", "scripts")
sys.path.insert(0, os.path.abspath(UIKIT_DIR))

from PIL import Image, ImageDraw, ImageGrab
from uikit import Harness, fix_base, fix_quotes

OUT = os.path.join(os.path.abspath(os.path.join(HERE, "..")), "preview_cico.png")

_pos = os.path.join(os.path.abspath(UIKIT_DIR), "_tc_position.json")
if os.path.exists(_pos):
    os.remove(_pos)

cfg = fix_base()
cfg["sview_on"] = True
cfg["block_on"] = True
h = Harness(cfg=cfg, quotes=fix_quotes(), pos=(120, 90))
if h.app.folded:
    h.unfold()
    h.pump(0.5)
p = h.app
p.root.update()
if p.sview is None:
    p.toggle_sview(True)
    p.pump(0.6)
if getattr(p, "bw_view", None) is None:
    p.toggle_block(True)
    p.pump(0.6)
h.pump(0.5)

shots = []
for label, win in (("主窗", p.root), ("盘面速览", p.sview.win), ("板块异动", p.bw_view.win)):
    win.update()
    time.sleep(0.15)
    x, y = win.winfo_x(), win.winfo_y()
    w = win.winfo_width()
    hh = min(win.winfo_height(), 90)  # 只截标题栏 + 少量内容
    img = ImageGrab.grab(bbox=(x, y, x + w, y + hh), all_screens=True)
    shots.append((label, img))

mod = sys.modules.get("ticker_under_test") or h.tk
old_req = mod.KlineWin.request
mod.KlineWin.request = lambda self: None
try:
    kw = mod.KlineWin(p, "sz300750", "宁德时代")
    h.pump(0.4)
    kw.win.update()
    time.sleep(0.15)
    x, y = kw.win.winfo_x(), kw.win.winfo_y()
    w = kw.win.winfo_width()
    img = ImageGrab.grab(bbox=(x, y, x + w, y + 45), all_screens=True)
    shots.append(("K线窗工具栏", img))
    kw.close()
finally:
    mod.KlineWin.request = old_req
h.close()

pad = 20
title_h = 26
gap = 14
W = max(s.width for _, s in shots) + pad * 2
H = sum(s.height + title_h + gap for _, s in shots) + pad
canvas = Image.new("RGB", (W, H), (240, 243, 248))
d = ImageDraw.Draw(canvas)
y = pad
for label, img in shots:
    d.text((pad, y), label, fill=(30, 36, 50))
    y += title_h
    canvas.paste(img, (pad, y))
    y += img.height + gap
canvas.save(OUT)
print("saved", OUT, canvas.size)
