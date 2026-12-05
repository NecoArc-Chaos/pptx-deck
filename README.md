# pptx-deck

**用代码写出可编辑的 PowerPoint，并在交付前自己检查版面。**

[![CI](https://github.com/NecoArc-Chaos/pptx-deck/actions/workflows/ci.yml/badge.svg)](https://github.com/NecoArc-Chaos/pptx-deck/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-0F6E5C.svg)](LICENSE)
[![Python](https://img.shields.io/badge/python-3.10%2B-3776AB.svg)](https://www.python.org/)
![Lines](https://img.shields.io/badge/core-%7E450%20lines-lightgrey)

约 450 行核心库 + 两个脚本，没有任何服务端、模型绑定或模板商店。
输出的是真正的 DrawingML 形状、文本框和表格——同事拿到手可以直接改字、改色、改布局。

![示例封面](docs/assets/slide-1.png)

## 它解决什么

AI 生成的 PPT 常见三种翻车：

| 症状 | 这里怎么办 |
| --- | --- |
| 中文字体在别人电脑上变成宋体 | `set_font()` 同时写 `latin` / `ea` / `cs` 三个 typeface |
| 文字撑破文本框、压到边距外 | 按真实字形度量预排，`autofit` 自动缩字号；`qa()` 交付前报警 |
| 生成完没人看过，打开才发现错位 | `ppt2png` 一条命令出逐页 PNG，按图复核 |

## 安装

```bash
git clone https://github.com/NecoArc-Chaos/pptx-deck.git
cd pptx-deck
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

# 渲染链路（可选，但强烈建议）
sudo apt install libreoffice-impress poppler-utils fonts-noto-cjk fonts-liberation

make doctor     # 四项体检：依赖 / 字体 / 渲染 / 端到端
```

`ppt-doctor` 全绿即可开工；macOS 用 `brew install --cask libreoffice poppler`，字体装思源黑体。

## 三分钟上手

```bash
make demo       # 生成 out/demo.pptx
make check      # 质检：越界 / 文字溢出
make preview    # 出图：out/preview/slide-1.png ...
```

写一页：

```python
import deckkit as dk

prs = dk.new_deck()                       # 16:9，13.333 × 7.5 in
s = dk.add_slide(prs)

dk.add_text(s, "每页只讲一个结论", 0.9, 0.55, 11.5, 0.8, size=32, bold=True)
dk.add_bar(s, 0.9, 1.38, 0.9, 0.05, "0F6E5C")            # 标题下的强调短线
dk.add_text(s, "一句话说明这页在讲什么。", 0.9, 1.7, 6.4, 0.6, size=18, color="5C5C66")
dk.add_bullets(s, ["要点一", "要点二", "要点三"], 0.9, 2.5, 6.4, 3.0, size=18)
dk.add_table(s, [["指标", "数值"], ["示例", "42"]], 7.8, 2.5, 4.6, 1.8, size=14)

prs.save("out/deck.pptx")
```

字号不用自己猜：`add_text` / `add_bullets` 默认 `autofit=True`，会按实际字形把字号缩到刚好放得下。

## API

| 函数 | 说明 |
| --- | --- |
| `new_deck(w=13.333, h=7.5)` | 新建演示文稿 |
| `add_slide(prs, background=None)` | 加一页空白版式，可指定底色 |
| `add_text(slide, text, x, y, w, h, ...)` | 文本框，支持换行、对齐、行距、自动缩字号 |
| `add_bullets(slide, items, x, y, w, h, ...)` | 项目符号，带悬挂缩进 |
| `add_table(slide, data, x, y, w, h, ...)` | 表格，统一浅色样式，可自定义列宽 |
| `add_bar(slide, x, y, w, h, color)` | 纯色矩形：色条、分隔线、色块 |
| `add_picture(slide, path, x, y, w, h, mode)` | 插图，`cover` 裁切不变形 / `contain` 完整放入 |
| `set_font(run, name, size, bold, color)` | 三字体一致写入 |
| `fit_size(text, w, h, max_pt)` | 求不溢出的最大字号 |
| `wrap_lines(text, w, size)` / `text_height_in(...)` | 模拟换行、算高度（英寸） |
| `qa(path)` | 返回问题列表；命令行 `python deckkit.py x.pptx` |

坐标单位一律是**英寸**，原点在左上角。

## 版式基线（16:9）

- 左右边距 0.9 in；标题基线 y≈0.55，标题 30–34 pt 加粗
- 标题下 0.05 in 高、0.9 in 宽的强调短线，比整页色块克制
- 正文区从 y≈1.75 起，底部留 0.6 in 以上；单页要点不超过 5 条
- 三色足够：正文 `1B1B1F`、次要 `5C5C66`、强调 `0F6E5C`，背景近白 `FBFAF7`
- 两栏 6.4 / 5.2 in，沟槽 0.5 in；三栏各 3.3 in，间距 0.7 in

![示例要点页](docs/assets/slide-2.png)

## 已知坑

1. **必须调 `soffice.bin`，不要调 `soffice` 包装脚本**。容器 / proot 环境下包装脚本会因 `/proc` 探测失败直接退出；`bin/` 里的脚本已按 `soffice.bin` 优先查找。
2. **首次转换要预热**。全新 profile 第一次可能返回非零且不出文件，脚本会自动预热并重试三次。
3. **中文必须写 `ea`/`cs`**。`run.font.name` 只写 `<a:latin>`，中文会掉回主题的东亚字体。
4. **渲染值比测量值略宽**。LibreOffice 会在中英文、标点之间加细微间距，留 5–8% 余量。
5. **一次只跑一个转换**。并发会抢同一个 profile 导致空输出，脚本用 `flock` 串行化。
6. **别用 `--convert-to png`**。Impress 对多页 PPTX 只导第一页，正确姿势是 PPTX→PDF→`pdftoppm`。

## 目录

```
pptx-deck/
├── deckkit.py            # 核心库：度量 / 生成 / 质检
├── bin/
│   ├── ppt2pdf           # PPTX → PDF
│   ├── ppt2png           # PPTX → 逐页 PNG（预热 + 重试 + 锁）
│   ├── ppt-doctor        # 环境体检
│   └── _render.sh        # 公共渲染函数
├── examples/demo.py      # 4 页示例
├── tests/                # 单元测试（不依赖 LibreOffice）
├── skill/SKILL.md        # 给 Agent 用的技能说明
└── docs/survey.md        # 2026-12 GitHub「AI PPT」生态调研
```

## 和同类项目的关系

2026-12 的调研结论写在 [`docs/survey.md`](docs/survey.md)：原生派星数最高
（[ppt-master](https://github.com/hugohe3/ppt-master) 82.4k），HTML 派项目更多、视觉更花。
本项目取原生派的核心主张——**可编辑、先定规格、逐页自检**——但砍掉 SVG 转换层与模型绑定，
只留 `python-pptx` 一条直路，方便嵌进任何 agent 流程。

## License

MIT。示例排版与配色可随意取用。
