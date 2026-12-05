"""示例：4 页演示，覆盖标题页、要点页、分栏步骤、表格。

    python examples/demo.py out/demo.pptx
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import deckkit as dk
from pptx.enum.text import PP_ALIGN

INK, MUTED, ACCENT = "1B1B1F", "5C5C66", "0F6E5C"

prs = dk.new_deck()

# ---- 1 封面 -------------------------------------------------------------
s = dk.add_slide(prs)
dk.add_bar(s, 0, 0, 13.333, 0.18, ACCENT)
dk.add_text(s, "PPT 制作环境已就绪", 1.0, 2.25, 9.6, 1.5, size=54, bold=True, color=INK)
dk.add_text(s, "python-pptx 生成 · LibreOffice 渲染 · 自动排版检查", 1.0, 3.9, 9.6, 0.6,
            size=20, color=MUTED)
dk.add_bar(s, 1.0, 4.75, 1.6, 0.06, ACCENT)
dk.add_text(s, "初始化报告 · 2025", 1.0, 5.05, 6, 0.4, size=13, color=MUTED)

# ---- 2 能力清单（两栏） -------------------------------------------------
s = dk.add_slide(prs)
dk.add_text(s, "环境包含什么", 0.9, 0.55, 8, 0.75, size=32, bold=True, color=INK)
dk.add_bar(s, 0.9, 1.32, 0.9, 0.05, ACCENT)
dk.add_bullets(s, [
    "python-pptx：以代码生成 .pptx，元素可编辑",
    "Pillow + 思源黑体：按真实字形度量预估换行",
    "LibreOffice Impress：无头模式导出 PDF",
    "Poppler：PDF 逐页转 PNG，用于回看版面",
], 0.9, 1.75, 6.6, 3.5, size=19, color=INK, gap=14)

dk.add_bullets(s, [
    "deckkit.fit_size：自动挑选不溢出的字号",
    "deckkit.qa：报告越界形状与文字溢出",
    "ppt2png：一条命令拿到逐页预览图",
    "字体齐全：中文、西文、Emoji 均可渲染",
], 7.5, 1.75, 5.0, 3.5, size=16, color=MUTED, gap=14, bullet_color=ACCENT)

# ---- 3 三步流程 ---------------------------------------------------------
s = dk.add_slide(prs)
dk.add_text(s, "推荐工作流", 0.9, 0.55, 8, 0.75, size=32, bold=True, color=INK)
steps = [
    ("01", "写内容", "先定大纲与每页一句话结论，再写代码排版。"),
    ("02", "排版生成", "deckkit 负责几何、字号与中英混排。"),
    ("03", "质检回看", "ppt2png 渲染成图，qa 检查溢出后逐页复核。"),
]
for i, (num, title, desc) in enumerate(steps):
    x = 0.9 + i * 4.0
    dk.add_text(s, num, x, 2.0, 1.2, 0.6, size=15, bold=True, color=ACCENT, autofit=False)
    dk.add_bar(s, x, 2.62, 3.3, 0.03, "D8D5CE")
    dk.add_text(s, title, x, 2.8, 3.3, 0.55, size=23, bold=True, color=INK)
    dk.add_text(s, desc, x, 3.45, 3.35, 1.6, size=15, color=MUTED, line_spacing=1.25)

# ---- 4 表格 -------------------------------------------------------------
s = dk.add_slide(prs)
dk.add_text(s, "自检结果", 0.9, 0.55, 8, 0.75, size=32, bold=True, color=INK)
dk.add_table(s, [["组件", "版本", "状态"],
                 ["Python", "3.12", "可用"],
                 ["python-pptx", "1.0.2", "可用"],
                 ["LibreOffice", "24.2", "可用"],
                 ["Poppler", "24.02", "可用"]], 0.9, 1.6, 9.4, 3.2, size=15)

out = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("out/demo.pptx")
out.parent.mkdir(parents=True, exist_ok=True)
prs.save(out)
print(f"saved {out}")
