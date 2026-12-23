# Cognitive Horizon · 认知边界开源本地个人阅读站

> 每天早 9 点，让本地 AI 按「70% 主线深化 + 30% 跨界偶遇」为你生成一座轻量级个人深度阅读站，打破「不知道自己不知道」的盲区。

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](./LICENSE)
[![Zero Deps](https://img.shields.io/badge/Build-Python%203%20Stdlib%20Only-30D158)](#手动运行目录结构与隐私护栏)
[![Live Showcase](https://img.shields.io/badge/Live%20Showcase-read.byronkit.com-0071E3)](https://read.byronkit.com)

<p align="center">
  <img src="./docs/images/local-home-preview.png" alt="认知边界 · 开源本地轻量个人阅读首页预览" width="100%">
  <br>
  <em>零依赖纯 Python 3 编译生成的轻量化个人杂志首页：一屏见文章、日/夜双主题、零外部 CDN</em>
</p>

## 一键接入 Prompt（3 秒开用）

复制下面这一句话发给你的 AI 助手即可：

```text
帮我克隆 https://github.com/Cooperun/cognitive-horizon-skill ，阅读其中的 SKILL.md，按首次交互初始化流程带我跑通我的个人每日认知阅读站。
```

- **开箱兼容**：**Claude Code、Codex、Cursor、Trae、WorkBuddy、豆包工作、OpenClaw、Qoder、Kimi** 及任何支持 `SKILL.md` 或个人记忆的智能体。
- **无需手写约束**：隐私黑名单、1 轮零手工 JSON 初始化、五幕杂志深写、视觉图解规范与本地构建命令均已完整内置在 [`SKILL.md`](./SKILL.md) 中。

## 核心体验

- **零依赖 Python 3 静态引擎**：无需 `npm` 或 `pip`，0.1 秒编译输出轻量化个人首页 + 旗舰文章阅读器（悬浮目录、阅读进度条、日/夜双主题、A4 早报打印与 `index.md` / `rss.xml`）。
- **隐私不出本机，零手工维护配置**：首次 1 轮极简确认后自动只读扫描近期会话主题，在本地脱敏为抽象概念并自动维护 `profile.json`，绝不上传原文、源码或密钥。
- **五幕杂志深写，按主题深度讲透**：不设硬性字数或时长限制，拒绝干瘪摘要；配行间虚线词条轻点展开大白话卡片、3 题随堂自测与一键复制学习反馈。
- **自由丰富的视觉表达与实时微实验**：遵循「形态服务于表达」的双主题 SVG 规范并由校验器自动拦截荧光硬编码色与发光滤镜，搭配可亲手拨动变量的实时交互微实验。
- **干净起步，封面宁缺毋滥**：`content/articles/` 默认为空、从你的专属 Issue #001 开始（范例隔离在 `examples/sample-article/`）；无封面图时优雅切换纯排版卡片，绝不硬画丑 SVG 封面。

## 效果预览

| 轻量化苹果画廊（浅色） | 70/30 最近发展区拓展 |
| :---: | :---: |
| [![浅色画廊](./docs/images/archive-light.png)](https://read.byronkit.com/#archive) | [![最近发展区演进](./docs/images/scrolly-zpd-dark.png)](https://read.byronkit.com/#story) |

| 实时交互微实验 · 克隆体操控（暗色） | 实时交互微实验 · Roofline 屋顶图（浅色） |
| :---: | :---: |
| [![克隆体操控模拟器](./docs/images/microlab-clone-dark.png)](https://read.byronkit.com/articles/2026-12-23-why-rankings-lie/) | [![Roofline 屋顶图滑块](./docs/images/microlab-roofline-light.png)](https://read.byronkit.com/articles/2026-12-20-roofline-and-llm-speed-wall/) |

<details>
<summary>查看线上旗舰示范站首屏预览（read.byronkit.com）</summary>

<p align="center">
  <a href="https://read.byronkit.com"><img src="./docs/images/hero-dark.png" alt="认知边界 · 旗舰示范站预览" width="100%"></a>
</p>

</details>

<details id="手动运行目录结构与隐私护栏">
<summary>手动运行命令、仓库结构与隐私护栏细节</summary>

```bash
git clone https://github.com/Cooperun/cognitive-horizon-skill.git && cd cognitive-horizon-skill
python3 scripts/new_article.py validate --build   # 校验并编译 dist/（纯 Python 3 标准库）
python3 -m http.server -d dist 8787               # 浏览器打开 http://127.0.0.1:8787/
```

```text
cognitive-horizon-skill/
├── LICENSE                # MIT 开源协议
├── SKILL.md               # AI 全流程工作规范（初始化 / 隐私护栏 / 五幕深写 / 图解与构建）
├── site.json              # 站名（name / short_name）、副标（tagline）与分类配置
├── profile.example.json   # 认知画像结构参考（由 AI 自动维护，无需手改）
├── scripts/               # build.py + new_article.py（零依赖校验与构建引擎）
├── templates/             # styles.css + app.js（轻量首页 + 旗舰双主题文章阅读器）
├── content/articles/      # 你的专属文章目录（默认干净为空，从 Issue #001 开始）
├── examples/sample-article/ # 只读格式参考范例（严禁混入用户站点）
└── docs/images/           # README 展示截图
```

- **隐私红线**：首次明确授权 + 仅只读摘要；自动屏蔽 `.env*`、`*.pem`、`*.key`、`~/.ssh`、`~/.aws`、`*secret*`、`*token*`；联网检索与成稿前强制提炼为 3–5 个抽象学科概念，零私密原文泄露。

</details>

## 开源本地版 vs 深度定制

- **开源免费（本仓库）**：完整包含零依赖静态引擎、轻量首页、旗舰阅读器与本地 Agent Skill，复制一句话即可自建。
- **线上示范与深度定制**：体验 5 期示范站请访问 [read.byronkit.com](https://read.byronkit.com)；如需独立域名、云端托管、定制视觉或零基础 30 天专属学科阶梯，欢迎来信：`read@byronkit.com`。

MIT License © 2026 Cooperun · [LICENSE](./LICENSE)
