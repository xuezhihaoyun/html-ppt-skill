---
name: html-ppt
description: 用声明式 Deck JSON + 单一 Python 编译内核打造专业级 16:9 离线交互网页幻灯片与精确同步 PDF，用于正式汇报、律所内训、实务工作坊、课程与案件可视化。内置 6 套 Token 皮肤（TH-01~TH-06）、8 套可插拔动效（MO-00~MO-07）、25 个单 DOM 组件（含 LR/EC/DF 自动图布局）、单次 Chrome CDP 全页几何审计与原子级局部手术 CLI。
---

# HTML PPT 制作 Skill（v2 统一单 DOM 编译版）

## 一、触发条件

当用户要求制作或修改 HTML 幻灯片、浏览器演示稿、网页版 PPT、将 Markdown/Word/讲稿转为幻灯片、或对已生成的 HTML 幻灯片做局部删改/调序/换肤/排版优化时调用本 Skill。

---

## 二、核心架构（v2 统一单 DOM 管线 · 取代旧双通道割裂）

- **唯一真相源**：一份紧凑的声明式 `deck.json`（完全兼容旧版 `slides-example.json` 数组格式），AI 只需产出语义内容与组件选型，**禁止手写上千行 HTML/CSS 样板或心算 SVG 坐标**。
- **单一编译内核**：`scripts/htmlppt.py`（纯 Python，`<15 ms` 编译）正交注入 `TH-01..06` Token 皮肤 × `MO-00..07` 动效 × 25 个单 DOM 组件（含 `LR`/`DF` 自动分层布局）× SHA-256 资产池去重与体积门禁图片压缩。
- **内置单 DOM 轻量编排（零 iframe）**：生成产物自带 `G` 键目录（支持拖拽调序与删页并自动重排页码）、`E` 键原地改字/换图并导出干净新版 HTML、点击放大灯箱、深浅页零闪烁同步。
- **全页几何门禁 + 全景总览**：`scripts/export_and_verify.py` 通过单次 Chrome CDP 会话完成 **100% 全页溢出/越界/对比度/破图审计 + 精确 16:9 PDF 导出 + 离线全景拼图 `overview.jpg`**。

```bash
# 1. 校验 Deck JSON（字数/结构/去 AI 味套话）
python3 scripts/htmlppt.py validate <deck.json>

# 2. 一键编译 + 全页 CDP 审计 + 精确 16:9 PDF + 全景拼图 overview.jpg
python3 scripts/htmlppt.py build <deck.json> -o <deck.html> --verify --overview

# 3. 原子级局部手术（Gate 5，零手工改页码）
python3 scripts/htmlppt.py theme <deck.json> TH-05
python3 scripts/htmlppt.py motion <deck.json> MO-07
python3 scripts/htmlppt.py delete <deck.json> 7
python3 scripts/htmlppt.py reorder <deck.json> 12 5
python3 scripts/htmlppt.py patch <deck.json> 3 --json '{"title":"新标题"}'
```

> 历史遗留的通道 A Python 骨架（`templates/starter_singlefile.py`）与通道 B（`scripts/fill-slots.js` + `templates/merge_slides.py`）仍保留向后兼容，但**新项目一律默认走 `scripts/htmlppt.py`**。

---

## 三、6 步全可控 SOP（每步有门禁，不通过不进下一步）

### Gate 0 · 需求定调与正交选型（先对齐，不盲写）
1. **主题与受众**（客户 / 同事 / 法官 / 学员）、**时长与预期页数**、**现成材料与真实截图**。
2. **配色编号（`TH-01` ~ `TH-06`，详见 `references/style_presets.md`，由编译器自动注入 Token）**：
   - `TH-01` 暖白深蓝珊瑚红（默认主力） · `TH-02` 银灰雾白功能色 · `TH-03` 深蓝灰亮橙 · `TH-04` 冰白灰蓝柠檬黄 · `TH-05` 电影叙事纸墨风 · `TH-06` 深空作品集蓝。
3. **动效编号（`MO-00` ~ `MO-07`，详见 `references/motion_catalog.md`）**：
   - 默认 `MO-00`（纯静态）；按需选 `MO-01`~`MO-06` 或 `MO-07`（`data-beat` 节拍推进 + `S` 静态切换 + 休眠式粒子），均自动支持 `?static` 与 `@media print` 兜底。

> **门禁**：`TH-xx` 与 `MO-xx` 未定前，不写 `deck.json`。

### Gate 1 · Markdown 大纲与页序确认
- 产出结构化 Markdown 大纲：章节划分、每页标题、核心要点、组件编号（从 25 个内置组件中选择）、对应截图路径。
- 涉及案件关系、证据链、判断流程时，选用 `LR` / `EC` / `DF`（**`LR`/`DF` 只需声明节点与边，无需手算 `x, y`**）。
- **门禁**：停下来请用户确认大纲与页序；未确认不进入生成。

### Gate 2 · 3 页样页定版（防批量返工）
- 先用 `htmlppt.py build --verify --overview` 编译 3 页样页（封面 + 1 张核心内容页 + 1 张章节过渡页），让用户通过 `overview.jpg` 目检视觉基调。
- **门禁**：用户认可后再扩充全量 `deck.json`。

### Gate 3 · 全量生成与审美 / 去 AI 味硬约束
- **25 个内置组件**：
  - 叙事与交互类：`COVER`、`SECTION_DARK`、`SECTION_LIGHT`、`TOGGLE_COMPARE`、`IMG_GRID`（`IMG-1..6`）、`THANKS`
  - 结构化内容类：`C2`、`C3`、`C4`、`T1`、`T2`、`T3`、`FH`、`FV`、`BA`、`ST`、`QT`、`IL`、`KV`、`TI`、`IT`、`PG`
  - 法律可视化三件套：`EC`（证据链）、`DF`（决策流，自动拓扑布局）、`LR`（法律关系图，自动布局）
- **审美七条硬规矩**（全文见 `references/design_guide.md`）：
  1. 去掉 `.lead` 灰色废话副标题，主标题本身说清观点。
  2. 一页一个视觉重心 + 呼吸感；内容超载必须拆页，严禁缩小字号硬塞。
  3. 点缀色克制（≤15% 面积），深色章节页不叠杂乱水印。
  4. 结构可视化优先于纯文字条；前后对比优先用 `BA` 或 `TOGGLE_COMPARE`。
  5. **去 AI 味文案**：禁用「赋能、抓手、闭环、一站式、让工具回归工具」（`validate` 自动告警）。
  6. 图文 100% 强绑定，真实截图由编译器自动按 SHA-256 去重并做体积门禁优化。
  7. 深浅页零闪烁 + 右下角单一页码。

### Gate 4 · 单次 CDP 全页几何门禁与 16:9 PDF 交付（强制）
```bash
python3 scripts/htmlppt.py build <deck.json> -o <标题>-<版本>-<日期>.html --verify --overview
```
自动完成：
1. 静态零外链检查（0 本机绝对路径、0 外部 CDN）；
2. **100% 全页 Chrome CDP DOM 审计**（精确检出每页 `OVERFLOW_Y/X` 像素、`OUT_OF_BOUNDS`、`LOW_CONTRAST`、`BROKEN_IMAGE`）；
3. 同一次会话导出精确 `16.667×9.375 in`（16:9）PDF，PyMuPDF 核对页数一致且 0 空白页；
4. 生成离线全景拼图 `overview.jpg` 供快速全局目检。
- **门禁**：出现任何 CDP 溢出/越界/低对比度/破图或页数不一致，**严禁交付**，按精确像素诊断修改 `deck.json` 后重跑。

### Gate 5 · 局部手术模式 & 版本保护（迭代铁律）
1. **版本保护**：大改版（如 v2 → v3）**严禁覆盖旧版**，正式交付按「`<封面标题>-<版本号>-<YYYYMMDD>.html/.pdf`」命名，HTML 与 PDF 同步更新。
2. **原子级局部手术**：删页、调序、换肤、改单页文字一律使用 `htmlppt.py delete / reorder / theme / motion / patch`，再重新 `build --verify`，总页数、页脚 `n / total` 与章节归属 100% 自动同步，零手工改号风险。

---

## 四、资源与稳定性红线

- **离线零依赖**：禁止外部 CSS/JS/CDN 字体/外链图片；本地图片由资产池自动内嵌并去重。
- **本地视频不内嵌**：避免单文件体积失控，优先用关键帧截图。
- **先备份再大改**：对已有成品或 Skill 模板做结构级调整前，先做备份。
