PY ?= python3

.PHONY: help doctor test demo check preview clean

help:
	@echo "make doctor   环境体检（依赖 / 字体 / 渲染 / 端到端）"
	@echo "make test     单元测试"
	@echo "make demo     生成示例 out/demo.pptx"
	@echo "make check    质检 out/demo.pptx"
	@echo "make preview  渲染逐页 PNG 到 out/preview/"

doctor:
	@./bin/ppt-doctor

test:
	@$(PY) -m unittest discover -s tests -v

demo:
	@$(PY) examples/demo.py out/demo.pptx

check: demo
	@$(PY) deckkit.py out/demo.pptx

preview: demo
	@./bin/ppt2png out/demo.pptx out/preview 110

clean:
	@rm -rf out rendered __pycache__ tests/__pycache__
