# 2026-12 GitHub「AI PPT」生态调研

数据取自 GitHub REST API（`search/repositories` + `repos/{owner}/{repo}`），
抓取时间 **2026-12-05**。星数是当时的快照，会变。

## 一、按实现路线分两派

### A. 原生 PPTX 派（输出可编辑的 .pptx）

| 仓库 | ★ | 许可证 | 语言 | 做法 |
| --- | ---: | --- | --- | --- |
| [hugohe3/ppt-master](https://github.com/hugohe3/ppt-master) | 82.4k | MIT | Python | 文档/主题 → 逐页 SVG → 转成 DrawingML 形状与文本，支持母版、图表、动画、旁白 |
| [icip-cas/PPTAgent](https://github.com/icip-cas/PPTAgent) | 5.3k | MIT | Python | EMNLP 2025 论文框架：先选模板、生成大纲，再「反思」迭代页面 |
| [veasion/AiPPT](https://github.com/veasion/AiPPT) | 1.9k | GPL-3.0 | JavaScript | 主题/文件/网址 → PPT，支持原生图表、动画、3D 与自定义模板 |
| [SmartSchoolAI/ai-to-pptx](https://github.com/SmartSchoolAI/ai-to-pptx) | 1.5k | GPL-3.0 | TypeScript | DeepSeek 出大纲 + 模板套用，前后端开源 |

### B. HTML / Web 幻灯片派（视觉更花，PPTX 多为导出或截图）

| 仓库 | ★ | 许可证 | 语言 | 做法 |
| --- | ---: | --- | --- | --- |
| [zarazhangrui/frontend-slides](https://github.com/zarazhangrui/frontend-slides) | 33.8k | MIT | JavaScript | 让 coding agent 用前端能力写 web slides |
| [op7418/guizang-ppt-skill](https://github.com/op7418/guizang-ppt-skill) | 30.9k | AGPL-3.0 | HTML | 杂志感 / 瑞士排版风格，含配图 prompt 与封面 |
| [presenton/presenton](https://github.com/presenton/presenton) | 12.2k | Apache-2.0 | TypeScript | 自托管服务 + API，导出 PPTX/PDF，带 MCP |
| [chuspeeism/dashi-ppt-skill](https://github.com/chuspeeism/dashi-ppt-skill) | 11.5k | AGPL-3.0 | JavaScript | 12 套主题，浏览器内直接改字，导出 HTML/PDF/PPTX |
| [pipipi-pikachu/PPTist](https://github.com/pipipi-pikachu/PPTist) | 9.5k | AGPL-3.0 | Vue | 在线 PPT 编辑器，支持 AIPPT 与 PPTX 导入导出 |
| [lewislulu/html-ppt-skill](https://github.com/lewislulu/html-ppt-skill) | 9.3k | MIT | HTML | 24 主题 / 31 版式的 HTML 演示 skill |
| [OpenDCAI/Paper2Any](https://github.com/OpenDCAI/Paper2Any) | 2.8k | — | Python | 论文 → 图表 / 技术路线图 / 幻灯片 |
| [arcsin1/oh-my-ppt](https://github.com/arcsin1/oh-my-ppt) | 2.8k | Apache-2.0 | TypeScript | 本地优先、离线可用的 HTML 幻灯片 |

## 二、结论

1. **星数最高的是原生派**（ppt-master 82k），说明真实办公场景里「同事能打开接着改」
   比「好看但改不动」重要得多。
2. **HTML 派数量多、迭代快**，视觉上限高，但交付物是网页或截图；
   一旦对方要求 `.pptx`，就得走导出，版式与字体往往走样。
3. **普遍偏重**：ppt-master 的 skill 目录里光脚本就有几十个（SVG 压缩、坐标精简、
   模板注入、批检），安装门槛与调试成本都不低；多数项目默认绑定某个模型或平台。

## 三、本项目取什么、不取什么

**取**

- 原生可编辑：只用 DrawingML 形状 / 文本框 / 表格，不贴图（对应 A 派的核心主张）。
- 先定规格再动笔：页数、受众、一句话结论确认后才排版（借 ppt-master 的 spec gate 思路）。
- 逐页自检 + 出图回看：把「排版翻车」变成可自动发现的错误。
- 字体、颜色、间距先定令牌（token），再逐页复用，避免每页各写一套。

**不取**

- SVG → PPTX 的转换层：能力强但复杂，出问题时排查成本高；直接调 python-pptx 更可控。
- 模型/平台绑定：本仓库只依赖 python-pptx 与 LibreOffice，谁生成的代码都能进来。
- 完整性校验、赞助商页这类与产出无关的机制。

**定位**：一个约 500 行、两个脚本、没有服务端的最小闭环——
**生成 → 质检 → 出图 → 交付**，可以整段塞进任何 agent 的工作流里。
