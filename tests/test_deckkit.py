"""deckkit 的回归测试：不依赖 LibreOffice，纯 python 可跑。

    python -m unittest discover -s tests -v
"""
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import deckkit as dk
from pptx.oxml.ns import qn


class MeasureTest(unittest.TestCase):
    def test_width_grows_with_size_and_length(self):
        a = dk.text_width_in("测试", 20)
        self.assertGreater(dk.text_width_in("测试", 40), a)
        self.assertGreater(dk.text_width_in("测试测试", 20), a)

    def test_cjk_is_about_one_em(self):
        # 中文接近全角：10 字 @20pt ≈ 10 × 20/72 in
        w = dk.text_width_in("一二三四五六七八九十", 20)
        self.assertAlmostEqual(w, 200 / 72, delta=0.15)

    def test_wrap_respects_width(self):
        text = "这是一段需要换行的中文文本，用来验证每一行都不会超出给定的宽度限制。"
        width = 3.0
        lines = dk.wrap_lines(text, width, 18)
        self.assertGreater(len(lines), 1)
        for line in lines:
            self.assertLessEqual(dk.text_width_in(line, 18), width + 0.02)

    def test_wrap_breaks_long_latin_token(self):
        lines = dk.wrap_lines("A" * 200, 2.0, 18)
        self.assertGreater(len(lines), 3)
        for line in lines:
            self.assertLessEqual(dk.text_width_in(line, 18), 2.0 + 0.02)

    def test_height_scales_with_lines(self):
        h1 = dk.text_height_in("短", 6, 18)
        h4 = dk.text_height_in("长" * 80, 3, 18)
        self.assertGreater(h4, h1)

    def test_fit_size_shrinks_to_fit(self):
        text = "很长的一段文字" * 12
        size = dk.fit_size(text, 4.0, 1.0, max_pt=40)
        self.assertLess(size, 40)
        self.assertGreaterEqual(size, 10)
        self.assertLessEqual(dk.text_height_in(text, 4.0, size), 1.0)

    def test_fit_size_keeps_max_when_roomy(self):
        self.assertEqual(dk.fit_size("短标题", 8, 1.5, max_pt=32), 32)


class FontTest(unittest.TestCase):
    def test_run_gets_latin_ea_cs(self):
        prs = dk.new_deck()
        s = dk.add_slide(prs)
        box = dk.add_text(s, "中文 English", 1, 1, 5, 1, size=20)
        rPr = box.text_frame.paragraphs[0].runs[0].font._rPr
        for tag in ("a:latin", "a:ea", "a:cs"):
            el = rPr.find(qn(tag))
            self.assertIsNotNone(el, f"缺少 {tag}")
            self.assertEqual(el.get("typeface"), "Noto Sans CJK SC")


class BuildTest(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())

    def test_deck_size_and_qaset(self):
        prs = dk.new_deck()
        self.assertAlmostEqual(prs.slide_width / 914400, 13.333, places=2)
        s = dk.add_slide(prs)
        dk.add_text(s, "标题", 1, 1, 6, 0.8, size=30, bold=True)
        dk.add_bullets(s, ["甲", "乙", "丙"], 1, 2, 6, 2, size=18)
        dk.add_table(s, [["A", "B"], ["1", "2"]], 1, 4.5, 6, 1.2, size=14)
        path = self.tmp / "ok.pptx"
        prs.save(path)
        self.assertEqual(dk.qa(path), [])

    def test_qa_detects_overflow(self):
        prs = dk.new_deck()
        s = dk.add_slide(prs)
        dk.add_text(s, "溢出测试：" + "很长的文字，" * 6, 1, 1, 3, 0.8, size=20, autofit=False)
        path = self.tmp / "bad.pptx"
        prs.save(path)
        issues = dk.qa(path)
        self.assertTrue(any(i.kind == "文字溢出" for i in issues), issues)

    def test_qa_detects_out_of_bounds(self):
        prs = dk.new_deck()
        s = dk.add_slide(prs)
        dk.add_text(s, "越界", 12.5, 7.0, 3, 1, size=20, autofit=False)
        path = self.tmp / "oob.pptx"
        prs.save(path)
        self.assertTrue(any(i.kind == "越界" for i in dk.qa(path)))

    def test_autofit_never_overflows(self):
        prs = dk.new_deck()
        s = dk.add_slide(prs)
        long_text = "自动收缩字号应当保证这段文字完整落在框内。" * 4
        dk.add_text(s, long_text, 1, 1, 4.0, 1.6, size=28)
        path = self.tmp / "fit.pptx"
        prs.save(path)
        self.assertEqual(dk.qa(path), [])


if __name__ == "__main__":
    unittest.main()
