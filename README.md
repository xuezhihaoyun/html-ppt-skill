# HTML PPT Skill

![stage](https://img.shields.io/badge/stage-1600×900%2016:9-1E3A5F?style=flat-square) ![presets](https://img.shields.io/badge/presets-12%20套视觉预设%20·%2019%20个组件-2B6CB0?style=flat-square) ![output](https://img.shields.io/badge/output-零依赖单文件%20HTML-2F855A?style=flat-square) ![license](https://img.shields.io/badge/license-MIT-4A5568?style=flat-square)

用 Markdown 和零依赖 HTML 制作网页幻灯片，适用于正式汇报、培训课程、法律实务分享与案件可视化。本地图片自动转为 Base64 内嵌，最终交付一个离线可打开的单文件 `output/all_slides.html`。

## 制作流程

```mermaid
flowchart LR
    A["整理 Markdown 逐页大纲"] --> B["选视觉预设与内容组件"]
    B --> C["生成逐页 HTML<br/>iframe 隔离样式"]
    C --> D["merge_slides.py<br/>合并并内嵌图片"]
    D --> E["output/all_slides.html<br/>离线单文件"]
    E -. "按需调整页序" .-> F["create_deck_editor.py<br/>交互式编排器"]
```

## 核心特性

| 方面 | 说明 |
| :--- | :--- |
| 舞台与隔离 | 固定 `1600 × 900` 舞台按窗口等比缩放；逐页使用 `iframe` 隔离，避免跨页样式互相污染 |
| 预设与组件 | 内置 12 套视觉预设和 19 个标准内容组件；单页放不下时拆页，不靠缩小字号硬塞 |
| 法律可视化 | 支持法律关系图、证据链与法律判断流程，细则见 `references/legal_visualization.md` |
| 离线交付 | 不依赖外链 CSS、JS、CDN 字体或外部图片；不残留 `/Users/...`、`C:\...` 等本机路径 |
| 编排与局部修改 | 提供可拖拽换页、删页与轻量改字的交互编排器；改已有合并版时遵循局部修改协议，不动未点名页面 |

## 快速开始

1. 按 `SKILL.md` 整理逐页 Markdown 大纲，从 `references/component_catalog.md` 选择页面组件。
2. 复制 `templates/page_skeleton.html` 生成 `output/slide_01.html` 等页面，将 `templates/navigation.js` 放在同目录。
3. 运行合并与编排脚本：

```bash
# 合并为离线单文件（图片自动转 Base64）
python3 templates/merge_slides.py

# 可选：生成可拖拽调页的交互式编排版
python3 templates/create_deck_editor.py output/all_slides.html
```

## 播放控制

| 按键 / 手势 | 功能 |
| :---: | :--- |
| `→` / `Space` | 下一页 |
| `←` | 上一页 |
| `Home` / `End` | 首页 / 末页 |
| `F` | 进入或退出全屏 |
| 左右滑动 | 触摸设备翻页 |

<details>
<summary>目录结构</summary>

```text
html-ppt-skill/
├── SKILL.md
├── README.md
├── references/
│   ├── component_catalog.md
│   ├── design_guide.md
│   ├── legal_visualization.md
│   └── style_presets.md
└── templates/
    ├── page_skeleton.html
    ├── navigation.js
    ├── merge_slides.py
    ├── create_deck_editor.py
    ├── deck_editor.html
    ├── component_gallery.html
    └── quick_ref.md
```

</details>

完整规范与验收规则见 [SKILL.md](./SKILL.md)。

## License

MIT © [xuezhihaoyun](https://github.com/xuezhihaoyun)
