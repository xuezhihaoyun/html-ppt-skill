# HTML PPT Skill

![stage](https://img.shields.io/badge/stage-1600×900%2016:9-1E3A5F?style=flat-square) ![presets](https://img.shields.io/badge/v2-6%20皮肤%20×%208%20动效%20×%2025%20组件-2B6CB0?style=flat-square) ![output](https://img.shields.io/badge/output-零依赖单文件%20HTML%20%2B%2016:9%20PDF-2F855A?style=flat-square) ![license](https://img.shields.io/badge/license-MIT-4A5568?style=flat-square)

用声明式 Deck JSON 和单一 Python 编译内核制作 16:9 离线网页幻灯片与同步 PDF，适用于正式汇报、培训课程、法律实务分享与案件可视化。本地图片按 SHA-256 去重并经体积门禁优化后内嵌，最终交付断网可用的单文件 HTML 与精确 16:9 PDF。

## 制作流程（v2 统一单 DOM 管线）

```mermaid
flowchart LR
    A["整理大纲 / deck.json"] --> B["htmlppt.py validate<br/>字数与去AI味校验"]
    B --> C["htmlppt.py build<br/>6皮肤 × 8动效 × 25组件"]
    C --> D["单文件离线 HTML<br/>内置 G 排序 / E 原地编辑"]
    D --> E["export_and_verify.py<br/>单次 CDP 全页审计 + 16:9 PDF"]
    E -. "按需局部手术" .-> F["patch / reorder / delete / theme"]
```

## 核心特性

| 方面 | 说明 |
| :--- | :--- |
| 统一单 DOM 内核 | `scripts/htmlppt.py`（纯 Python，毫秒级编译）输出单 DOM `<section class="slide">`，淘汰多页 `iframe` 内存开销与重复样板 |
| 正交皮肤与动效 | 内置 6 套 CSS Token 皮肤（`TH-01`~`TH-06`）× 8 套可插拔动效（`MO-00`~`MO-07`，均支持 `?static` / `S` / `@media print` 全展开兜底） |
| 25 个组件与法律自动布局 | 兼容旧版 19 个刚性组件并内置封面/章节/交互对比/图片网格/尾页；`DF`（决策流）与 `LR`（法律关系图）支持拓扑自动布局，无需手算 `x, y` |
| 单次 CDP 全页门禁 | `scripts/export_and_verify.py` 在同一次 Chrome CDP 会话中完成 100% 全页溢出、越界、WCAG 对比度、破图检测与精确 16:9 PDF 导出，支持生成全景拼图 `overview.jpg` |
| 离线资产与原子手术 | SHA-256 资产池去重 + 体积门禁压缩（零外链、零本机绝对路径残留）；提供 `patch` / `reorder` / `delete` / `theme` / `motion` 原子命令行，页码全自动同步 |

## 快速开始

```bash
# 1. 校验 Deck JSON（完全兼容 scripts/slides-example.json 数组格式）
python3 scripts/htmlppt.py validate scripts/slides-example.json

# 2. 一键编译 + 单次 CDP 全页审计 + 精确 16:9 PDF + 全景拼图 overview.jpg
python3 scripts/htmlppt.py build scripts/slides-example.json -o output/demo.html --verify --overview

# 3. Gate 5 原子级局部手术（页码与章节归属自动同步）
python3 scripts/htmlppt.py theme   deck.json TH-05
python3 scripts/htmlppt.py motion  deck.json MO-07
python3 scripts/htmlppt.py reorder deck.json 6 4
python3 scripts/htmlppt.py delete  deck.json 2
python3 scripts/htmlppt.py patch   deck.json 3 --json '{"title":"修订后标题"}'
```

## 播放与内置编辑控制

| 按键 / 手势 | 功能 |
| :---: | :--- |
| `→` / `Space` / `PageDown` | 下一拍 / 下一页 |
| `←` / `PageUp` | 上一拍 / 上一页 |
| `G` | 展开目录抽屉（支持搜索、拖拽调序、删页并自动重排页码） |
| `E` | 开启原地编辑（点击改字、拖图替换、导出干净新版 HTML） |
| `S` | 动效 / 纯静态（全展开）一键切换 |
| `F` / `P` | 全屏 / 打印存 16:9 PDF |
| `Home` / `End` | 首页 / 末页 |

<details>
<summary>目录结构</summary>

```text
html-ppt-skill/
├── SKILL.md
├── README.md
├── scripts/
│   ├── htmlppt.py                      # v2 统一单 DOM 编译器与原子手术 CLI
│   ├── export_and_verify.py            # 第 3 层门禁：单次 CDP 全页审计 + 16:9 PDF + overview.jpg
│   ├── validate-slides.js              # 历史 Node 校验脚本（向后兼容）
│   ├── fill-slots.js                   # 历史 Node 生成脚本（向后兼容）
│   └── slides-example.json             # 输入示例
├── references/
│   ├── component_catalog.md
│   ├── design_guide.md
│   ├── legal_visualization.md
│   ├── motion_catalog.md
│   └── style_presets.md
└── templates/
    ├── theme_editorial_navy_coral.css
    ├── starter_singlefile.py
    ├── slots/manifest.json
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
