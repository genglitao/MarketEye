# -*- coding: utf-8 -*-
"""生成横向折叠预览图：展开态 / 收起态把手条并排对比。全程沙箱配置。"""
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
UIKIT_DIR = os.path.join(HERE, "..", "..", "..", "..", "盯盘君",
                         "折叠轮播", "v1.0.0", "scripts")
sys.path.insert(0, os.path.abspath(UIKIT_DIR))

from PIL import Image, ImageDraw
from PIL import ImageGrab
from uikit import Harness, fix_base, fix_quotes

OUT = os.path.join(os.path.dirname(os.path.dirname(HERE)), "preview_collapse.png")
# HERE=.../横向折叠/v1.0.0/scripts → dirname^2 = .../横向折叠/v1.0.0
OUT = os.path.join(os.path.abspath(os.path.join(HERE, "..")), "preview_collapse.png")

_pos = os.path.join(os.path.abspath(UIKIT_DIR), "_tc_position.json")
if os.path.exists(_pos):
    os.remove(_pos)

h = Harness(cfg=fix_base(), quotes=fix_quotes(), pos=(120, 90))
if h.app.folded:
    h.unfold()
    h.pump(0.5)
p = h.app
p.root.update()
time.sleep(0.2)

x, y = p.root.winfo_x(), p.root.winfo_y()
img_open = ImageGrab.grab(bbox=(x, y, x + p.W, y + p.cur_h()), all_screens=True)

p.toggle_collapse()
h.pump(0.5)
p.root.update()
x, y = p.root.winfo_x(), p.root.winfo_y()
img_closed = ImageGrab.grab(bbox=(x, y, x + p.cur_w(), y + p.cur_h()), all_screens=True)
p.toggle_collapse()
h.pump(0.3)
h.close()

# 拼接：左侧展开原图，右侧收起把手放大 2 倍（高度对齐展开态，避免整图过高）
scale = 2
closed_view = img_closed.crop((0, 0, img_closed.width,
                               min(img_closed.height, img_open.height)))
closed_big = closed_view.resize((closed_view.width * scale,
                                 closed_view.height * scale), Image.NEAREST)
pad = 16
title_h = 30
W = img_open.width + closed_big.width + pad * 3
H = max(img_open.height, closed_big.height) + title_h + pad * 2
canvas = Image.new("RGB", (W, H), (240, 243, 248))
d = ImageDraw.Draw(canvas)
d.text((pad, 8), "展开态", fill=(30, 36, 50))
d.text((img_open.width + pad * 2, 8), "横向收起（把手放大 2x）", fill=(30, 36, 50))
canvas.paste(img_open, (pad, title_h))
canvas.paste(closed_big, (img_open.width + pad * 2, title_h))
canvas.save(OUT)
print("saved", OUT, canvas.size)
