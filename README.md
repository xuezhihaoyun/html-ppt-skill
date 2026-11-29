<div align="center">

# 🎨 HTML PPT Skill

**用 Markdown 与零依赖 HTML 打造专业级离线网页幻灯片**

*1600 × 900 固定舞台 · iframe 页级隔离 · 12 套视觉预设 · 19 个标准组件 · 法律可视化 · 单文件离线分享*

<p>
  <img src="https://img.shields.io/badge/stage-1600×900%2016:9-1E3A5F?style=flat-square" alt="stage">
  <img src="https://img.shields.io/badge/presets-12%20视觉预设%20·%2019%20组件-2B6CB0?style=flat-square" alt="presets">
  <img src="https://img.shields.io/badge/output-零依赖单文件%20HTML-2F855A?style=flat-square" alt="output">
  <img src="https://img.shields.io/badge/editor-交互式拖拽编排器-B7791F?style=flat-square" alt="editor">
  <img src="https://img.shields.io/badge/license-MIT-4A5568?style=flat-square" alt="license">
</p>

[制作流程](#制作流程) · [核心能力](#核心能力) · [快速开始](#快速开始) · [播放控制](#播放控制) · [稳定性交付标准](#稳定性交付标准) · [目录结构](#目录结构)

</div>

---

> [!TIP]
> 专为**正式汇报、培训课程、法律实务分享与案件可视化**设计：不依赖外链 CSS/JS/字体，本地图片自动转 Base64 内嵌，最终交付一个双击即开的离线 HTML 单文件。

---

## 制作流程

```mermaid
flowchart LR
    A["📝 Markdown 逐页大纲"] --> B["🎨 选定视觉预设<br/>与内容组件"]
    B --> C["🧱 生成逐页 HTML<br/>iframe 隔离样式"]
    C --> D["🔗 merge_slides.py<br/>图片转 Base64 合并"]
    D --> E["📦 output/all_slides.html<br/>离线单文件交付"]
    E -. "按需拖拽调页" .-> F["🎛️ create_deck_editor.py<br/>交互式编排器"]
```

---

## 核心能力

| 维度 | 能力说明 |
| :--- | :--- |
| 📐 **版式绝对稳定** | 固定 `1600 × 900` 舞台按窗口等比缩放，逐页采用 `iframe` 隔离，杜绝跨页样式污染与错位 |
| 🎨 **专业视觉体系** | 内置 **12 套视觉预设** 与 **19 个标准内容组件**，内容过多优先拆页，拒绝缩字硬塞 |
| ⚖️ **法律可视化原生支持** | 专设法律关系图、证据链与法律判断流程模板（详见 `references/legal_visualization.md`） |
| 📦 **零依赖离线分享** | 本地图片自动内嵌 Base64，不引入外部 CDN，不残留本机绝对路径，任意浏览器打开即播 |
| 🎛️ **编排器与局部修改** | 内置交互式编排器支持拖拽换页、删页与轻量改字；修改已有合并版遵循**局部修改协议**，不重建未点名页面 |

---

## 快速开始

```bash
# 1. 按 SKILL.md 整理逐页 Markdown 大纲，并从 references/component_catalog.md 挑选组件
# 2. 基于 templates/page_skeleton.html 生成 output/slide_01.html ...，并将 templates/navigation.js 放入同目录

# 3. 合并为离线单文件（图片自动转 Base64 内嵌）
python3 templates/merge_slides.py

# 4. （可选）生成可拖拽换页的交互式编排版
python3 templates/create_deck_editor.py output/all_slides.html
```

---

## 播放控制

| 按键 / 手势 | 功能 |
| :---: | :--- |
| `→` / `Space` | 下一页 |
| `←` | 上一页 |
| `Home` / `End` | 跳转首页 / 末页 |
| `F` | 进入或退出全屏 |
| 左右滑动 | 触摸屏设备翻页 |

---

## 稳定性交付标准

> [!IMPORTANT]
> - 默认交付物为 `output/all_slides.html`；核心展示严禁依赖外部 CSS、JS、CDN 字体或外部图片链接。
> - HTML 源码中不得残留 `/Users/...`、`C:\...` 等本机绝对路径。
> - 单页信息超载时必须拆页，不得靠强行缩小字号塞入。
> - 修订既有合并版时严格遵循局部修改协议，保持未点名页面原样不动。

---

<details>
<summary><strong>📂 目录结构（点击展开）</strong></summary>

```text
html-ppt-skill/
├── SKILL.md                          # 完整流程、设计规范与验收规则
├── README.md                         # 项目说明
├── references/
│   ├── component_catalog.md          # 19 个标准内容组件目录
│   ├── design_guide.md               # 排版、留白与信息密度规范
│   ├── legal_visualization.md        # 法律关系图、证据链与判断流程规范
│   └── style_presets.md              # 12 套视觉预设定义
└── templates/
    ├── page_skeleton.html            # 1600×900 单页骨架
    ├── navigation.js                 # 翻页、全屏与进度控制脚本
    ├── merge_slides.py               # 单文件合并＋Base64 内嵌脚本
    ├── create_deck_editor.py         # 交互式编排器生成器
    ├── deck_editor.html              # 编排器界面模板
    ├── component_gallery.html        # 组件预览画廊
    └── quick_ref.md                  # 速查卡
```

</details>

---

## License

MIT © [xuezhihaoyun](https://github.com/xuezhihaoyun)
