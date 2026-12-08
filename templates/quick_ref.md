# HTML PPT v2 速查卡（统一编译 CLI 与快捷键）

> 完整规则与 6 步 SOP 以根目录 `SKILL.md` 为唯一真相源。

## 一、高频命令（v2 统一单 DOM 管线 · 推荐默认）

```bash
# 1. 校验 Deck JSON（字数 / 结构 / 去 AI 味套话）
python3 scripts/htmlppt.py validate <deck.json>

# 2. 一键编译 + 单次 CDP 全页几何审计 + 精确 16:9 PDF + 全景拼图 overview.jpg
python3 scripts/htmlppt.py build <deck.json> -o <讲稿>-v1-20261208.html --verify --overview

# 3. 单独运行第 3 层门禁（支持任意单文件 HTML）
python3 scripts/export_and_verify.py <deck.html> --overview --render 1,mid,last

# 4. Gate 5 原子级局部手术（页码与章节归属全自动同步）
python3 scripts/htmlppt.py theme   <deck.json> TH-05
python3 scripts/htmlppt.py motion  <deck.json> MO-07
python3 scripts/htmlppt.py delete  <deck.json> 7
python3 scripts/htmlppt.py reorder <deck.json> 12 5
python3 scripts/htmlppt.py patch   <deck.json> 3 --json '{"title":"修订后标题"}'
```

## 二、播放与内置单 DOM 编辑快捷键

| 按键 | 作用 |
| :--- | :--- |
| `→` / `Space` / `PageDown` | 下一拍 / 下一页 |
| `←` / `PageUp` | 上一拍 / 上一页 |
| `G` | 展开 / 收起左侧目录抽屉（支持搜索、**拖拽调序、删除页**并自动重排页码） |
| `E` | 开启 / 关闭原地编辑模式（点击文字原地改字、拖图换图、导出干净新版 HTML） |
| `S` | 动效 / 纯静态（全展开）一键切换 |
| `F` | 全屏切换 |
| `P` | 打印 / 存 16:9 PDF |
| `Home` / `End` | 跳首页 / 末页 |
| `Esc` | 关闭灯箱或目录抽屉 |
