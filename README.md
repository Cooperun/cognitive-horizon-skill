# Cognitive Horizon Skill · 认知边界开源本地版

> **过去我们用 AI 寻找答案，现在让 AI 帮你打破「不知道自己不知道」的盲区——每天早 9 点，给自己一次必然的知识偶遇。**
>
> *An open-source, privacy-first Agent Skill that pairs your local AI workflow with a daily 8-minute cross-disciplinary learning brief (70% focused depth + 30% serendipitous cross-domain discovery).*

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](./LICENSE)
[![Live Showcase](https://img.shields.io/badge/Live%20Showcase-read.byronkit.com-0071E3)](https://read.byronkit.com)
[![Compatible](https://img.shields.io/badge/Agents-Claude%20Code%20%7C%20Codex%20%7C%20Cursor%20%7C%20Orca-1D1D1F)](#支持的本地-ai-工具)

<p align="center">
  <a href="https://read.byronkit.com">
    <img src="./docs/images/hero-dark.png" alt="认知边界 · 旗舰暗黑首屏预览" width="100%">
  </a>
  <br>
  <em>旗舰示范站实景预览 — 体验全部 5 期跨学科长文与原生交互微实验：<a href="https://read.byronkit.com">read.byronkit.com</a></em>
</p>

---

## 效果预览 · Live Showcase

| 苹果浅色画廊 · 5 期跨学科示范刊物 | 最近发展区（ZPD）· 150 粒子认知演进 |
| :---: | :---: |
| [![浅色期刊画廊](./docs/images/archive-light.png)](https://read.byronkit.com/#archive) | [![最近发展区粒子演进](./docs/images/scrolly-zpd-dark.png)](https://read.byronkit.com/#story) |
| **直达样刊**：打开即见 5 期跨学科图文长文与分类筛选 | **70/30 配比**：从舒适区向最近发展区每天稳步拓展半步 |

| 互动微实验 · 克隆体操控实时模拟器（暗色） | 互动微实验 · Roofline 算力墙与带宽墙（浅色） |
| :---: | :---: |
| [![克隆体操控模拟器](./docs/images/microlab-clone-dark.png)](https://read.byronkit.com/articles/2026-12-23-why-rankings-lie/) | [![Roofline 屋顶图滑块](./docs/images/microlab-roofline-light.png)](https://read.byronkit.com/articles/2026-12-20-roofline-and-llm-speed-wall/) |
| 亲手拖动剪刀克隆体数量，直观验证 Nash Averaging 克隆不变性 | 拖动 Batch Size 看工作点从红色显存带宽斜坡爬上蓝色算力屋顶 |

---

## 为什么做这个 Skill？

推荐算法只会不断投喂你已经知道的观点，而学术论文和厚重教材又让人望而却步。**Cognitive Horizon（认知边界）** 基于维果茨基的 **最近发展区（ZPD, Zone of Proximal Development）** 理念，结合 **70% 主线深化 + 30% 跨界惊喜偶遇** 的黄金配比，让你本地的 AI Agent 每天自动为你生成一篇：

- **零门槛读得懂**：用生活故事与视觉类比讲透底层原理（约 8 分钟读完）；
- **可亲手把玩**：内嵌 1 个原生交互微实验（滑块/开关直观看穿反直觉机制）；
- **读完验真懂**：文末附 3 道情境选择题与可一键复制的学习反馈，回流给本地 AI 动态校准明早难度；
- **100% 隐私不出本机**：只读扫描你显式授权的白名单目录标题，在本地脱敏为抽象概念，绝不上传原文、源码或密钥。

---

## 支持的本地 AI 工具

本 Skill 遵循标准 `SKILL.md` 规范，开箱兼容以下本地 AI Agent 环境：

- **Claude Code**
- **Codex CLI / Codex App**
- **Cursor**
- **Orca**

---

## 3 步快速搭建你的本地基础版（约 10 分钟）

### 第 1 步：获取本开源 Skill

```bash
git clone https://github.com/Cooperun/cognitive-horizon-skill.git
```

将 `SKILL.md` 安装到你所使用 AI 工具的 Skills 目录（例如 `~/.claude/skills/cognitive-horizon/SKILL.md`、`~/.codex/skills/cognitive-horizon/SKILL.md`、`.cursor/skills/cognitive-horizon/SKILL.md` 或 Orca Skills 目录）。

### 第 2 步：初始化你的个人配置文件

复制脱敏模板并按需修改你的背景、白名单目录或想从零入门的新领域：

```bash
cp profile.example.json profile.json
```

> 在 `profile.json` 中，你可以自由开启 `local_radar`（只读扫描你的笔记标题/项目 README），也可以配置 `zero_foundation_tracks`（零基础 30 天破冰阶梯）。

### 第 3 步：让你的本地 AI 生成第一期本地早报

在你的 AI Agent 中直接对话：

> 「使用 `cognitive-horizon` skill，读取我的 `profile.json`，为我生成今天的第 1 期认知早报（本地 Markdown + 单文件 HTML 简版）。」

生成后直接在浏览器打开本地 HTML 即可阅读、操作交互微实验并完成 3 题随堂小测；答完点击「复制今日学习反馈」发回给 AI，系统就会写入 `learning-log.md` 并自动校准明早选题！

---

## 隐私与安全护栏

本 Skill 将 **「隐私不出本机（Privacy Stays Local）」** 作为第一原则：

1. **显式白名单（Allowlist Only）**：仅只读扫描你在 `profile.json` 中主动列出的笔记标题或 `README.md` 摘要；
2. **强制黑名单（Denylist）**：自动屏蔽 `.env*`、`*.pem`、`*.key`、`~/.ssh`、`~/.aws`、`*secret*`、`*token*` 及任何私密文件夹；
3. **强制概念脱敏**：所有本机线索在进入联网检索或文章正文前，必须提炼为 3～5 个抽象学科概念，绝不泄露私有项目名、本地路径或原始聊天记录。

---

## 开源免费本地版 vs 深度定制旗舰站

- **线上旗舰示范站**：[https://read.byronkit.com](https://read.byronkit.com)（包含 5 期跨学科示范长文、原生交互微实验、A4 早报打印与日/夜双主题体验）。
- **开源免费（本仓库）**：完整包含通用的本地 Agent Skill 与配置模板，方便喜欢自己动手的极客免费搭起本地基础版；
- **深度定制（可选）**：如果你不想折腾版面设计、专属交互微实验、独立域名与云端自动化托管，或希望为零基础学习者定制一整套 30 天专属学科阶梯，欢迎来信交流：`read@byronkit.com`。

---

## License

MIT License © 2026 Cooperun. See [LICENSE](./LICENSE).
