---
name: pptx-deck
description: >-
  用代码生成、渲染并质检原生可编辑的 PPTX 演示文稿（PPT、幻灯片、slides、汇报材料、路演稿、课件）。
  当用户要求做 PPT、生成演示文稿、把文档/大纲转成幻灯片、修改或检查已有 pptx、
  或需要出图复核版面时使用。基于 python-pptx + LibreOffice，无模型绑定。
compatibility: 需要 python3 + pip；渲染需要 LibreOffice 与 poppler；建议安装 fonts-noto-cjk
---

# pptx-deck 工作流

先把仓库放到本地并确认环境，再动手写内容。

```bash
git clone https://github.com/NecoArc-Chaos/pptx-deck.git   # 或使用已有副本
cd pptx-deck
pip install -r requirements.txt
make doctor            # 四项体检，全绿再开工
```

记 `REPO` 为仓库根目录的绝对路径，下文相对路径都基于它。

## 流程：写内容 → 生成 → 质检 → 出图 → 交付

1. **先定规格，别急着排版**。确认四件事：受众、页数、每页一句话结论、是否需要表格/图。
   规格没定就写代码，几乎必然重排。
2. **写 `build_xxx.py`**，`sys.path.insert(0, REPO)` 后 `import deckkit as dk`。
   文本一律用 `add_text` / `add_bullets` 的默认 `autofit=True`，不要手填字号去赌。
3. **静态质检**：`python deckkit.py out/xxx.pptx`，必须无 FAIL（越界、文字溢出）。
4. **渲染回看**：`./bin/ppt2png out/xxx.pptx out/preview 110`，逐页看图。
   检查压边、孤字成行、对比度、留白是否均匀。改一次、看一次，别看都没看就交付。
5. **交付**：给出 `.pptx` 路径 + 预览图，说明页数与文件位置。

## 模板

```python
import sys; sys.path.insert(0, REPO)
import deckkit as dk

prs = dk.new_deck()                       # 16:9，13.333 × 7.5 in
s = dk.add_slide(prs)
dk.add_text(s, "结论式标题", 0.9, 0.55, 11.5, 0.8, size=32, bold=True, color="1B1B1F")
dk.add_bar(s, 0.9, 1.38, 0.9, 0.05, "0F6E5C")
dk.add_text(s, "一句话说明这页在讲什么。", 0.9, 1.7, 6.4, 0.6, size=18, color="5C5C66")
dk.add_bullets(s, ["要点一", "要点二", "要点三"], 0.9, 2.5, 6.4, 3.0, size=18)
dk.add_table(s, [["指标", "数值"], ["示例", "42"]], 7.8, 2.5, 4.6, 1.8, size=14)
prs.save("out/deck.pptx")
```

坐标单位是英寸，原点左上角。

## 版式基线

- 边距 0.9 in；标题 30–34 pt 加粗，正文 16–20 pt；单页要点 ≤ 5 条
- 三色足够：正文 `1B1B1F`、次要 `5C5C66`、强调 `0F6E5C`，背景近白 `FBFAF7`
- 两栏 6.4 / 5.2 in 留 0.5 in 沟槽；三栏各 3.3 in 间距 0.7 in
- 底部留白 ≥ 0.6 in，别让内容压到页脚

## 必须记住的坑

1. **调 `soffice.bin`，不是 `soffice`**：容器 / proot 下包装脚本会因 `/proc` 探测失败直接退出；`bin/ppt2png` 已处理。
2. **首次转换要预热**：脚本自动 `--terminate_after_init` 预热并重试三次，仍失败看 `/tmp/lo-convert.log`。
3. **中文要写 `ea` / `cs` 字体**：用 `dk.set_font()`，只写 `run.font.name` 会让 PowerPoint 回退宋体。
4. **渲染比测量略宽**：中英文/标点间会有细微间距，留 5–8% 余量。
5. **一次只跑一个转换**：脚本用 `flock` 串行化，并发会抢 profile 导致空输出。
6. **不要用 `--convert-to png`**：只能导第一页，走 PDF + `pdftoppm`。

## 交付前检查

- [ ] `deckkit.py` 无 FAIL
- [ ] 预览图逐页看过，无压边、无溢出、无孤字
- [ ] 每页一个结论，字号层级分明（标题 / 正文 / 注释）
- [ ] 文件名与页数在回复里说清楚
