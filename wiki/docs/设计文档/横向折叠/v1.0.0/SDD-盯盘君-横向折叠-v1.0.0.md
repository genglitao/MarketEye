# SDD-盯盘君-横向折叠-v1.0.0

## 1. 文档概述

### 1.1 文档信息

| 字段 | 内容 |
| --- | --- |
| 项目名称 | 盯盘君 MarketEye |
| 文档版本 | v1.0.1 |
| 版本状态 | 未发布 |
| 创建日期 | 2026-12-01 |
| 更新日期 | 2026-12-01 |
| 基于需求 | PRD-盯盘君-横向折叠-v1.0.0（R-01~R-08，AC-01~AC-18） |

### 1.2 变更记录

| 版本 | 日期 | 变更人 | 变更类型 | 关联章节 | 变更内容 |
| --- | --- | --- | --- | --- | --- |
| v1.0.0 | 2026-12-01 | - | 新增 | — | 4 个悬浮窗（Panel/SView/BView/KlineWin）新增横向收起：统一 `cur_w()` 宽度出口（收起 = 把手宽，展开 = 原宽）+ `collapsed` 布尔状态 + `toggle_collapse()`（锚右边缘、落盘、几何/绘制重建）+ 收起态把手层（竖条 + 箭头，点击展开）；与既有上下折叠并存且可叠加；每窗独立配置键、旧配置兼容；KlineWin 因系统边框 + minsize + 画布随宽重算采用专用方案。D01~D07、T001~T008 |
| v1.0.1 | 2026-12-01 | - | 编码修正 / 需求补充 | §3.5 D05、§3.6 D06、§3.8 D08、§3.9、§4、§7 | ① D05 原写「press 短路直接展开」与 AC-16「收起态可拖动」在 Button-1 上冲突，改为 **drop 判位移**：按下记 `_collapse_press`，松手无位移（<4px）才展开、有位移则落盘位置，两需求兼顾；双击收起态直接展开避免竞态。② D06 系统边框窗有 Windows 硬最小宽（150% DPI 下约 180 物理 px），无法收窄到 HANDLE=36，改用 `_col_w` = max(HANDLE, 映射后 winfo 实测宽) 作实际收起宽，把手按实际宽绘制、x 补偿按实际宽，行为一致仅视觉稍宽。③ 主窗 cc 是 create_window 独立子画布，tag_raise 提不动，收起态须 `itemconfigure(cc_win, state="hidden")` 否则行名透出把手。④ 新增 D08「可见收起图标入口」回应 PRD R-08/F-02：展开态 4 窗各显示一个 `›` 图标（主窗占标题栏最右 padding、BView 占问号右侧空区、SView 定宽加槽让位 closed、K线窗工具栏右端 tk.Button），点击执行 `toggle_collapse()`，收起态隐藏；自绘三窗以 `tag_bind("cico", …)` + `return "break"` 命中，不与拖动 / 双击折叠冲突；幂等绘制在 `_draw_masks()` 之后 `tag_raise`，缩放实时跟随。T009~T012、AC-17/18。 |
| v1.0.1 | 2026-12-01 | - | 编码修正（配色） | §3.8.1 D08、§3.8.4、§7 | 图标原用 `t["sub"]` 灰蓝（#7E8BA1），深色标题栏上对比度太低、用户反馈「太不明显」。改为主题新增 `cico` 键亮蓝（深 #5B9EFF / 浅 #1F6FEB），与涨跌红绿、重点标记琥珀区分；SView/BView 图标字号由 `f_s`(7) 统一到 `COLLAPSE_ICON_SIZE`(11) 与大窗一致；K线窗按钮 `configure(fg/activeforeground=cico)`。自检 `[cico]`、冒烟 `smoke_cico.py` 仍全过，4 窗图标截图目视确认醒目。 |
| v1.0.1 | 2026-12-02 | - | 编码修正（遮挡+放大加粗） | §3.8.1 D08、§3.8.3、§3.8.4、§4、§7 | 用户反馈两问题：①主窗量能数字（238/↓-62）被 `›` 遮挡——根因是图标落点 `W−13−clock_w−(SLOT−4)` 落在量能右缘 `arx=W−13−clock_w−AMT_GAP_CLOCK` 内侧约 8px，图标热区压住数字尾部。改为 `_amt_region()` 的 `arx` 先让出 `px(COLLAPSE_ICON_SLOT)`、图标中心改 `W−13−clock_w−AMT_GAP_CLOCK−SLOT/2` 居中于新空档；实测 region 245→218 仍 L1 不降级，图标文字 bbox 377~390 与量能右缘 371 留 6px 净空。②图标不够醒目——字号 11→15、新增 `COLLAPSE_ICON_WEIGHT="bold"`、配色亮蓝→荧光青（深 #00D8FF / 浅 #00809C）。selftest `[cico]` 断言同步（字号≥15/加粗/新落点公式），冒烟 19 项全过，真实窄窗 337 逻辑像素截图目视确认量能完整、图标醒目不遮挡。 |

### 1.3 技术选型

| 项 | 选择 | 理由 |
| --- | --- | --- |
| GUI | tkinter，沿用各窗既有范式（自绘 Canvas / 系统边框） | 不引入新范式，横向收起以「改几何 + 加绘制层」实现 |
| 宽度出口 | 每窗新增 `cur_w()`，与既有 `cur_h()` 对称 | 项目铁律：窗口几何必须走统一出口，写死尺寸会露透明键色（板块异动 v1.0.4 事故） |
| 配置存储 | `config.json` 顶层新增 3 键、`kline` 对象内新增 1 键 | 沿用 `load_json`/`save_json` 与 `save_kline_state`，缺键默认未收起 |
| 状态隔离 | `collapsed`（横向）与 `folded`（上下）两个独立布尔 | PRD R-03 两种折叠并存、可叠加；互不读写对方状态 |

### 1.4 设计目标

1. **几何单一出口**：任何设置 4 窗几何的地方（初始化 / toggle / 拖动 drop / 让位恢复 / 重置位置 / 展开联动）都用 `cur_w()` × `cur_h()`，杜绝写死宽度。
2. **两种折叠正交**：横向收起不改上下折叠状态，反之亦然；几何取两者之积（收起且折叠 = 把手宽 × 标题栏高的极小方块）。
3. **可恢复**：收起只改「窗口外框尺寸 + 显示把手层」，不销毁内容；展开后原内容、滚动位置、K线视图全部保留。
4. **向后兼容**：旧配置无新键时视为未收起，正常显示。
5. **入口直达但不侵入**：可见收起图标是 `toggle_collapse()` 的附加入口，只画 item + 绑 `tag_bind`，不改动既有拖动 / 双击 / 右键分流；图标随 `collapsed` 显隐，收起态不残留。

### 1.5 不在范围内

- 收起态展示行情内容（把手只做「点击展开」，不显示数据）。
- 收起动画（直接切换，无过渡）。
- 从左/从下收起（PRD 只要求向右收起成竖条）。
- 模态对话框（ConfirmBox/CustomDialog/InputBox/WatchlistDialog）与浮层（PopupMenu、各类 tip）不参与。

## 2. 系统架构

### 2.1 界面区块地图

回链 PRD §2.1。收起态是一个纯绘制层，覆盖在窗口最小化几何之上：

| 状态 | 自绘 Canvas 窗（Panel/SView/BView） | 系统边框窗（KlineWin） |
| --- | --- | --- |
| 展开态 | 原样：标题栏 + 内容 + 标题栏 `›` 收起图标 | 原样：系统标题栏 + 工具栏 + 三副图 + 工具栏右端 `›` 收起按钮 |
| 横向收起态 | 窗口 = 把手宽 × 原高；画布只画竖条把手（圆角底 + ｜/箭头），点画布即展开；图标随窗口收窄隐藏 | 窗口 = 把手宽 × 原高；工具栏与画布隐藏，叠加一个把手 Canvas，点即展开；图标随工具栏隐藏 |
| 收起 + 上下折叠 | 窗口 = 把手宽 × 标题栏高（极小方块），把手仍可点展开 | 不适用（K线窗无上下折叠） |

**图标落点（4 窗各不同，避让既有元素）**：

| 窗口 | 图标位置 | 避让依据 |
| --- | --- | --- |
| Panel 主窗 | 标题栏最右、时钟左侧的空白带（`clock` 左缘 − `px(18)` 一带） | 时钟 `anchor=e` 贴右缘 `W−px(13)`；成交额 `arx` 已扣时钟宽，图标落在成交额与时钟之间的空隙，不与轮播 / 成交额 / 标题文字重叠 |
| BView 板块异动 | 标题栏问号右侧（`_qi_box` 右缘 + `px(10)`） | 问号在标题文字右，问号右侧到 `mark/cnt` 之间有空档；`mark/cnt` 靠右缘 `W−px(14)` 且 `mark` 动态左移，图标占中段空档 |
| SView 盘面速览 | 单行右端、`closed` 段左侧 | 定宽 `W` 按最坏样本算；在 `W` 计算里预留一个图标槽（`+ 图标宽 + 间距`），`closed` 仍贴右，图标落其左侧新增槽内 |
| KlineWin | 工具栏最右（`画线▾` 按钮之后） | `tbi` 用 `side="left"` 排布，新增按钮 `side="right"` 挂 `tb` 外层，不占 `tbi` 实测宽 → 不触发 `_check_tb_width` 降级链 |

### 2.2 状态机

```mermaid
stateDiagram-v2
    [*] --> 展开: 加载配置 collapsed=false
    [*] --> 收起: 加载配置 collapsed=true
    展开 --> 收起: toggle_collapse（右键/把手旁入口）
    收起 --> 展开: toggle_collapse（点把手/右键）
    展开 --> 上下折叠: toggle_fold（双击标题栏/右键，既有）
    上下折叠 --> 展开: toggle_fold
    收起 --> 收起折叠: toggle_fold（两态叠加）
    收起折叠 --> 收起: toggle_fold
    note right of 收起折叠
        几何 = cur_w() × cur_h()
        = 把手宽 × 标题栏高
    end note
```

### 2.3 分层职责

- **状态层**：每窗一个 `collapsed` 布尔实例属性，启动时从配置读（`bool(cfg.get(key, False))`）。
- **几何层**：`cur_w()` 唯一宽度出口；修所有 `geometry(...)` 调用点。
- **绘制层**：收起态用独立 tag（`tag="collapse"`）画把手层，展开态 `delete("collapse")`；不重建内容 item。
- **交互层**：收起态把「点击 / 拖动 / 双击」重新分流——点击 = 展开、拖动 = 移动窗口、双击标题栏（自绘窗头像）仍=上下折叠。

## 3. 详细设计

### 3.1 数据模型（D01）

`config.json` 新增键（其余不动）：

| 键 | 类型 | 默认 | 所属窗 | 说明 |
| --- | --- | --- | --- | --- |
| `main_collapsed` | 布尔 | false | Panel 主窗 | true = 主窗横向收起 |
| `sview_collapsed` | 布尔 | false | SView | true = 盘面速览横向收起 |
| `block_collapsed` | 布尔 | false | BView | true = 板块异动横向收起 |
| `kline.collapsed` | 布尔 | false | KlineWin | true = K线窗横向收起（存于 `kline` 对象内，随 `save_kline_state` 写回） |

四键均缺省视为 false，`bool(...)` 兼容任意真值；旧配置零迁移。与既有 `folded` / `block_folded` 分属不同键，互不覆盖。

### 3.2 宽度出口 `cur_w()`（D02）

每个悬浮窗新增统一方法（对称既有 `cur_h()`）：

| 窗口 | `cur_h()` 现状 | 新增 `cur_w()` |
| --- | --- | --- |
| Panel | 无独立 `cur_h()`，折叠时 `self.H=self.head_h`（`build()` 内） | `return self.HANDLE if self.collapsed else self.W`；同时把 `build()` 折叠分支的宽度也接入 |
| SView | 无 `cur_h()`，高度恒 `self.H` | `return self.HANDLE if self.collapsed else self.W`（高度分支恒 `self.H`） |
| BView | `cur_h()` 已有（`ticker.pyw / BView.cur_h()`） | `return self.HANDLE if self.collapsed else self.W`，与 `cur_h()` 并列 |
| KlineWin | 无（系统边框，尺寸走 state） | `return self.HANDLE if self.collapsed else self.w`（`self.w` = 记忆的展开宽，物理像素） |

`HANDLE` = 把手宽常量（`HANDLE_W = 24` 逻辑像素，走 `px()`），4 窗共用同一视觉宽度。KlineWin 因系统边框用物理像素，单独换算。

### 3.3 收起切换 `toggle_collapse()`（D03）

4 窗同构流程（KlineWin 绘制部分例外，见 D06）：

1. 翻转 `self.collapsed`。
2. 落盘对应配置键（KlineWin 走 `save_kline_state`）。
3. **锚右边缘重算 x**：展开 → 收起时 `x += 原宽 − HANDLE`；收起 → 展开时 `x -= 原宽 − HANDLE`（保持窗口右边缘不动，符合 PRD「向右收起」的心智）。x 钳制到 `[0, 屏幕宽 − cur_w()]`。
4. geometry 用 `cur_w() × cur_h()`（不是 `self.W × self.H`）。
5. 绘制层：收起则建把手（D04），展开则 `delete("collapse")` 恢复原内容。
6. 收起时收掉本窗浮层（tip / 指标说明），避免浮层悬在把手旁。

### 3.4 把手绘制（D04）

自绘 Canvas 三窗（Panel/SView/BView）收起态：

- 在画布最上层画一个覆盖可见区的圆角竖条（`tag="collapse"`），底色取主题 `head`，描边 `line`。
- 竖条中部画箭头字符：收起态显示「›」的反向语义——实际绘「‹」表示「点此向左展开」（PRD R-05 箭头自洽：指向展开后窗口铺开的方向）。字体走 `px()` 缩放的正点数。
- 高度 = `cur_h()`；当同时折叠时高度只有标题栏高，箭头居中仍可点。
- 展开只 `delete("collapse")`，原内容 item 未动，滚动位置 / 列表 / marquee 全部保留。

配色跟随主题（深浅各取 `head`/`line`/`text`），不新增主题键。

### 3.5 交互分流（D05）

| 事件 | 展开态 | 收起态 |
| --- | --- | --- |
| 单击画布 | 原行为（拖动起点 / 行点击） | 直接 `toggle_collapse()` 展开；不再进入拖动 |
| 拖动（B1-Motion） | 移动窗口 | 仍可移动窗口（PRD AC-16）；用 `cur_w()×cur_h()` 落几何 |
| 松手（ButtonRelease） | 落盘位置 | 落盘位置（用 `cur_w()×cur_h()`） |
| 双击标题栏 | 上下折叠（既有，不变） | 自绘窗头像区双击仍上下折叠（与收起叠加）；K线窗无此语义 |
| 右键菜单 | 新增「向右收起 / 展开」项（既有上下折叠项保留） | 同左，标签变「向右展开」 |

- 自绘三窗的 `press()` 开头加收起态短路：`if self.collapsed: self.toggle_collapse(); return`，避免首击被当成拖动起点。
- 右键菜单入口：Panel 用 `tk.Menu`（`_build_menu`，`ticker.pyw:3093`）加一项；SView/BView 用 `PopupMenu`（`menu()`）加一项。菜单标签按 `collapsed` 动态切换「向右收起 / 向右展开」。
- 双击仍只认标题栏（`e.y <= HEAD`），与横向收起互不触发。

### 3.6 KlineWin 专用方案（D06）

KlineWin 是系统边框窗口，`minsize(px(640), px(480))`（`ticker.pyw:6872`），且画布 `<Configure>` 会随宽度变化重排三图（`_on_configure`/`_layout`）。直接用「画布裁成竖条」会把三图挤变形。方案：

- **尺寸**：收起时不改系统 minsize 的既有值语义，改用一个「记忆宽 `self.w`」——展开态 `self.w` = 当前窗口物理宽（`_save_geom` 已记 `w`）；收起时 geometry 设 `HANDLE × 当前高`（需在收起期间临时把 minsize 降到 `HANDLE × 最小高`，展开后恢复原 minsize）。
- **内容隐藏**：收起时 `toolbar.pack_forget()` 与 `cv.pack_forget()`，新建/显示一个把手 Canvas（画法同 D04，物理像素）覆盖客户区；展开时反操作——`pack` 回工具栏与画布，`_layout()` + `draw_all()` 重排重绘（三图按记忆宽恢复，不错位）。
- **锚右边缘**：同 D03，x 补偿 `self.w − HANDLE`（均物理像素），钳制 same。
- **落盘**：`collapsed` 随 `save_kline_state` 写入 `kline.collapsed`；收起期间 `_save_geom` 不得把 `w` 写成 HANDLE（否则展开丢原宽）——收起态跳过 `_save_geom` 的 w 更新，只更新 x/y。
- **关闭 / 切代码**：收起态仍可正常关闭（`WM_DELETE_WINDOW` 不变）；`switch_code` 在收起态只更新数据不重排画布，展开后统一绘制。
- **右键**：`_on_menu_draw`（画线菜单）前置判据保持；折叠入口走系统菜单或把手 Canvas 的右键，不侵入画线菜单。

### 3.7 几何出口改造清单（D07）

**硬约束**：以下所有设置几何处，把写死的 `self.W`/`self.H` 改为 `cur_w()`/`cur_h()`。漏一处就会出现「收起态被某路径撑回全宽 → 露出透明键色 / 内容错位」（板块异动 v1.0.4 同类事故）。

| 窗口 | 需改造的 geometry 位置（`ticker.pyw` 行号，编码时以实际为准） |
| --- | --- |
| SView | 初始化 `:5208`、`_yield_tick():5420`、`drop():5978`、`reset_pos():6004` |
| BView | 初始化 `:6075`、`toggle_fold():6568`、`drop():6600`、`reset_pos():6637`、`_yield_tick` 恢复、`toggle_collapse` 新增处 |
| Panel | `apply_geometry():3585`、`on_drag():4023`、`on_release():4050`、`_reassert_pos():4176`；`build()` 内 `self.H` 折叠分支需与 `cur_h()` 对齐 |
| KlineWin | 初始化 `:6876`、`_restore_pos`（`:6900`）、`_save_geom` 收起态跳过 w、`toggle_collapse` 新增处 |

编码后逐一核对：用 grep 定位 4 个类内所有 `geometry(` 与 `self.W`/`self.H` 赋值，确认几何调用点无遗漏。

### 3.8 可见收起图标入口（D08）

回应 PRD R-08 / F-02 / AC-17~AC-18。4 窗展开态各显示一个 `›` 图标，点击执行 `toggle_collapse()`；收起态隐藏，由把手承担展开入口。

#### 3.8.1 常量与绘制约定

- 文件头新增常量：`COLLAPSE_ICON = "›"`（图标字形，Unicode U+203A）、`COLLAPSE_ICON_SIZE = 15`（字号点数，2026-12-02 由 11 放大）、`COLLAPSE_ICON_WEIGHT = "bold"`（加粗，2026-12-02）、`COLLAPSE_ICON_SLOT = 18`（图标占宽 + 右留白，逻辑像素）。
- 颜色取主题 `t["cico"]`（荧光青：深 #00D8FF / 浅 #00809C；与涨跌红绿、重点标记琥珀区分，深色标题栏上最醒目）。原设计用 `t["sub"]` 灰蓝→亮蓝（2026-12-01）→荧光青+放大加粗（2026-12-02 用户两次反馈「不够明显」），`cico` 主题键沿用。
- 图标文字用 canvas `create_text`，统一打 tag `collapse_icon`；自绘三窗的命中热区用同 tag 的透明 `create_rectangle`（`fill=t["head"]` 与标题栏同色、`outline=""`、`stipple` 不用），保证命中区与视觉一致。
- 图标方向与把手反向自洽：展开态 `›`（向右收起）、收起态把手 `‹`（向左展开，既有 `HANDLE_ARROW`）。

#### 3.8.2 各窗落点与绘制

| 窗口 | 方法 | 落点坐标（画布单位） | 显隐 |
| --- | --- | --- | --- |
| Panel | 新增 `Panel._draw_collapse_icon()` | `x = self.W − self.px(13) − clock_w − self.px(AMT_GAP_CLOCK) − self.px(COLLAPSE_ICON_SLOT)/2`、`y = self.head_h/2`；`clock_w` 复用 `_amt_region()` 同源测量。2026-12-02 前为 `−px(SLOT−4)`，落在量能块内侧压住数字，改为量能右缘先让出 SLOT、图标居中新空档（同步改 `_amt_region()` 的 `arx` 减 `px(SLOT)`） | `build()` 内在 `_draw_masks()` 之后调用；收起态 `build()` 走早返回分支不画 |
| SView | 在 `_layout()` 加图标 item | `x = self.W − pad − self.px(COLLAPSE_ICON_SLOT − 4)`、`y = self.H//2`；`self.W` 计算式加 `pad + px(COLLAPSE_ICON_SLOT)` 一段 | 收起态窗口只有 `HANDLE` 宽，图标被裁掉；`_draw_handle()` 已隐藏原内容 |
| BView | 新增 `BView._draw_collapse_icon()` | `x = self._qi_box[1] + self.px(10)`、`y = self.HEAD/2` | `build_items()` 末尾调用；收起态仍画在标题栏但窗口裁窄后不可见，命中在收起态被 `press` 短路吞掉 |
| KlineWin | `_build_toolbar()` 加 `tk.Button` | `pack(side="right", padx=px(6))` 挂 `tb`（非 `tbi`） | 收起态 `toolbar.pack_forget()` 随之隐藏；展开态 `pack` 回来 |

> KlineWin 图标用标准 `tk.Button`（command=`toggle_collapse`），复用 `mk_btn` 同款配色，天然不参与画线菜单 / 画布拖动；不加入 `_check_tb_width()` 的降级对象集合。

#### 3.8.3 交互分流（不与既有手势冲突）

- 自绘三窗：图标 item 用 `tag_bind("collapse_icon", "<Button-1>", lambda e: (self.toggle_collapse(), "break")[1])`。Canvas 的 tag 绑定优先于画布级 `<Button-1>`（`on_press`/`press`），回调返回 `"break"` 阻断事件继续传播 → 不会进入窗口拖动 / 缩放判定、不会触发双击折叠的第一击。
- 因点击图标时 `toggle_collapse()` 会重建画布（`_rebuild`/`build`），图标 item id 随之失效；绘制必须在每次 `build()` 末尾重建，命中绑定同步重绑（复用 `_bind_canvas` 之外的 tag 绑定入口）。
- 收起态：窗口宽度仅 `HANDLE`，图标即使残留也在可视区外；自绘窗 `on_press`/`press` 既有收起态短路（D05）保证点画布 = 展开，不与图标逻辑打架。
- KlineWin：`tk.Button` 的 `command` 与系统边框窗口的拖动 / 菜单天然隔离，无需额外命中判定。

#### 3.8.4 缩放与主题跟随

- 主窗横向缩放走 `_resize_live()`：末尾重画图标（`self.cv.coords` + 透明热区 `coords` 同步），或统一由 `draw_amt()`/`draw_marq()` 之后的轻量重排补一句；坐标仍走 `px()`，`clock_w` 用同一字体度量，缩放后不漂移。
- 换肤（`_rebuild`）走 `build()` 全量重建，图标自动按新主题 `t["cico"]` 重绘。
- BView / SView 定宽或按内容布局，无横向自由缩放，图标随 `build()` 重建即可。

#### 3.8.5 与成交额 / 轮播让位的边界

- 主窗图标占「成交额右缘 `arx` 与时钟左缘之间」的空隙；当 `show_amount` 开且区块降到 L2（清空）时该空隙仍在，图标不依赖成交额是否渲染。
- 极端窄窗（拖到 `MIN_W=230`）时 `arx` 可能为负、空隙不足：图标落点 `x` 钳制到 `≥ self.px(30)`，避免压到标题文字；宽度不足以容纳图标 + 时钟时图标仍绘制在标题文字右侧，宁可与成交额占位重叠也不越出窗口（命中优先）。

### 3.9 任务清单

| 任务 | 内容 | 验证 |
| --- | --- | --- |
| T001 | 常量 `HANDLE_W` + 4 配置键读取（含 `load_kline_state` 读 `collapsed`） | selftest 纯函数：缺键默认 false |
| T002 | 4 窗新增 `cur_w()`；改造 D07 清单内所有 geometry 调用点 | selftest `cur_w()` 展开/收起两态；grep 无遗漏 |
| T003 | 自绘三窗 `toggle_collapse()` + 把手绘制层（D04） | GUI 冒烟：收起态截图把手、展开恢复内容 |
| T004 | 自绘三窗交互分流（D05）：press 短路、菜单项、双击不触发 | 冒烟：点把手展开、右键两入口、双击仍上下折叠 |
| T005 | KlineWin 专用方案（D06）：临时 minsize、内容隐藏、w 保护、落盘 | 冒烟：收起/展开三图不错位、w 不丢 |
| T006 | 4 窗收起态拖动仍有效、落盘位置正确 | 冒烟：收起态拖动 → 展开位置连续 |
| T007 | selftest 新增 `[collapse]` 段（几何映射 + 配置兼容 + 两态正交） | `--selftest` 全过 |
| T008 | 文档同步 README / wiki.md；预览截图 | 行尾检查 + 冒烟脚本全过 |
| T009 | 常量 `COLLAPSE_ICON` / `COLLAPSE_ICON_SIZE` / `COLLAPSE_ICON_SLOT`；4 窗图标绘制（Panel/BView 新增 `_draw_collapse_icon`、SView `_layout` 加 item + 定宽让位、KlineWin `_build_toolbar` 加按钮） | 截图：4 窗展开态均见 `›`，收起态不可见 |
| T010 | 自绘三窗 `tag_bind("collapse_icon", "<Button-1>", …)` + `return "break"`；KlineWin `command` | 冒烟：点图标收起、不触发拖动 / 双击折叠 / 行点击 |
| T011 | 主窗 `_resize_live()` 末尾图标重排；换肤全量重建自动跟随 | 冒烟：缩放后图标不漂移、换肤后配色正确 |
| T012 | selftest 新增 `[cico]` 段（常量 / 落点公式 / 缺口钳制）；GUI 冒烟脚本 `smoke_cico.py` | `--selftest` 全过 + 冒烟全过 |

## 4. 代码位置

| 关注点 | 源码位置 |
| --- | --- |
| 常量区 | `ticker.pyw` 文件头（SV_H/BW_* 附近，新增 `HANDLE_W`、`COLLAPSE_ICON`、`COLLAPSE_ICON_SIZE`、`COLLAPSE_ICON_SLOT`） |
| 配置读写 | `ticker.pyw / load_json()` `save_json()`（`:322`/`:330`）、`load_kline_state()` `save_kline_state()`（`:1450`/`:1485`） |
| 宽度出口 | `ticker.pyw / Panel.cur_w()` `SView.cur_w()` `BView.cur_w()`（新增）、`BView.cur_h()`（`:6099`，对称参考） |
| 收起切换 | `ticker.pyw / {Panel,SView,BView,KlineWin}.toggle_collapse()`（新增） |
| 把手绘制 | `ticker.pyw / {Panel,SView,BView,KlineWin}._draw_handle()`（新增） |
| 几何改造 | `ticker.pyw` D07 清单各行 |
| 菜单入口 | `ticker.pyw / Panel._build_menu()`（`:3093`）、`SView.menu()`（`:5983`）、`BView.menu()`（`:6604`）、`KlineWin._on_menu_draw()`（`:9331`） |
| 可见收起图标 | `ticker.pyw / Panel._draw_collapse_icon()`（新增）、`BView._draw_collapse_icon()`（新增）、`SView._layout()`（图标 item）、`KlineWin._build_toolbar()`（按钮）；主窗重排 `Panel._resize_live()`；常量区（新增） |
| selftest | `ticker.pyw / selftest()` 新增 `[collapse]`、`[cico]` 段 |

## 5. 依赖关系

- 依赖既有「颜色键透明 + 圆角自绘」方案（README「实现备注」，禁止 `SetWindowRgn`）。
- 依赖既有折叠实现作为对称参考：`BView.cur_h()/toggle_fold()`、主窗 `toggle_fold()`。
- 依赖既有 `PopupMenu` 组件（自绘三窗菜单）与 `tk.Menu`（主窗、K线窗）。
- 不新增第三方依赖，不新增配置文件。

## 6. 错误处理

| 场景 | 处理 |
| --- | --- |
| 配置写入失败（磁盘只读等） | `try/except` 捕获后 `app._dbg()` 记日志，不阻断收起动作（延续 `toggle_fold` 同款） |
| 收起态 K线窗 `_save_geom` | 跳过 w 更新，避免记忆宽被 HANDLE 覆盖 |
| 收起态让位恢复（`_yield_tick`） | 用 `cur_w()×cur_h()` 重建几何，不让把手层被撑开露键色 |
| K线窗 minsize 限制 | 收起期间临时下调，展开恢复；异常时兜底回原值 |

## 7. 验收对照

| PRD 验收 | 设计落点 |
| --- | --- |
| AC-01~AC-08 四窗收起/展开 | D02/D03/D04/D06：各窗 `toggle_collapse` + 把手 + KlineWin 专用 |
| AC-09~AC-10 两入口并存、双击不变 | D05：菜单加项不删旧项；双击仍只认标题栏 |
| AC-11 几何：把手宽、高度不变 | D02/D03：`cur_w()` 收起= HANDLE，`cur_h()` 不动 |
| AC-12 箭头自洽 | D04：收起态绘「‹」指向展开方向 |
| AC-13 各窗独立 | D01：四键独立 |
| AC-14~AC-15 持久化 / 旧配置兼容 | D01：落盘 + 缺省 false |
| AC-16 收起态可拖动 | D05/D07：拖动用 `cur_w()×cur_h()` |
| AC-17 图标可见 / 随主题 / 4 窗落点 | D08：4 窗各画 `›`（15pt 加粗），`t["cico"]` 荧光青醒目，落点避让既有元素（§2.1 落点表；主窗量能右缘让出 SLOT 防遮挡，2026-12-02） |
| AC-18 点图标收起、不触发拖动 / 双击 / 行点击、收起态隐藏 | D08.3：`tag_bind("collapse_icon", "<Button-1>", …)` + `return "break"`；收起态图标裁出可视区 / 隐藏 |
