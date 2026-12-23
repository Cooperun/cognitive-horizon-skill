# Cognitive Horizon Skill · 认知边界开源本地版

> **过去我们用 AI 寻找答案，现在让 AI 帮你打破「不知道自己不知道」的盲区——每天早 9 点，给自己一次必然的知识偶遇。**
>
> *A zero-config, privacy-first Agent Skill that pairs your local AI workflow with a daily, depth-adaptive cross-disciplinary learning brief (70% focused depth + 30% serendipitous cross-domain discovery).*

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](./LICENSE)
[![Live Showcase](https://img.shields.io/badge/Live%20Showcase-read.byronkit.com-0071E3)](https://read.byronkit.com)
[![Compatible](https://img.shields.io/badge/Agents-Claude%20Code%20%7C%20Codex%20%7C%20Cursor%20%7C%20Trae%20%7C%20OpenClaw%20%7C%20WorkBuddy%20%7C%20%E8%B1%86%E5%8C%85%E5%B7%A5%E4%BD%9C%20%26%20More-1D1D1F)](#支持的本地与桌面-ai-智能体)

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

## 一键接入 Prompt（推荐 · 30 秒零手工配置）

**不需要 `git clone`，也不需要手改任何 JSON！** 直接复制下面这段提示词，发给你的 **Claude Code / Codex / Cursor**，或国内主流智能体（如 **Trae / WorkBuddy / 豆包工作 / OpenClaw / Qoder / Kimi** 等任何支持 `SKILL.md` 或记忆体系的 AI 助手）：

```text
请帮我下载并启用开源仓库 https://github.com/Cooperun/cognitive-horizon-skill（包含 SKILL.md 与内置单篇早报模板 templates/article.template.html）。

安装完成后，请直接进入首次交互式初始化，不要让我手动复制或编辑任何 JSON 文件：
1. 先用简短的一句话向我确认：是否允许你以只读方式自动扫描我近期的本地 AI 会话主题（以及可选的工作区 README / 笔记标题），并严格遵守隐私黑名单（绝不读取 .env、密钥、~/.ssh、密码或我排除的私密目录）；
2. 顺便问我有没有「想学但完全不知从何入手」的零基础新领域，以及习惯每天几点看（默认早 09:00）；
3. 等我回复确认后，请自动完成只读扫描与本地概念脱敏、帮我生成本地持久化配置 profile.json，严格使用仓库内置的 templates/article.template.html 模板按「70% 主线深化 + 30% 跨界偶遇」立刻生成第 1 期本地图文早报（含术语划词弹窗、1 个原生交互微实验、3 题随堂自测、学习反馈复制和 A4 早报打印版），并在完成后问我是否需要配置每天早 9 点自动运行。
```

---

## 为什么几乎零人工介入？

```text
  ① 发一段 Prompt         ──▶  AI 自动下载并安装 SKILL.md
          │
          ▼
  ② 回一句授权            ──▶  哪怕只回「可以，你帮我扫」，AI 自动只读扫描近期会话主题、
                                本地脱敏提炼概念并自动生成 profile.json（零手改 JSON）
          │
          ▼
  ③ 每天早 9 点收本地早报  ──▶  自动增量扫描新会话 + 结合你粘贴的 3 题小测反馈动态校准难度，
                                按 70% 主线深化 + 30% 跨界偶遇持续进化
```

---

## 为什么做这个 Skill？

推荐算法只会不断投喂你已经知道的观点，而学术论文和厚重教材又让人望而却步。**Cognitive Horizon（认知边界）** 基于维果茨基的 **最近发展区（ZPD, Zone of Proximal Development）** 理念，结合 **70% 主线深化 + 30% 跨界惊喜偶遇** 的黄金配比，让你本地的 AI Agent 每天自动为你生成一篇：

- **零门槛读得懂**：用生活故事与视觉类比讲透底层原理，不设硬性篇幅限制，按主题深度自然讲透；
- **行间虚线词条**：轻点陌生术语即刻弹出大白话比喻卡片，不跳页、不打断阅读心流；
- **可亲手把玩**：内嵌 1 个原生交互微实验（滑块/开关直观看穿反直觉机制）；
- **读完验真懂**：文末附 3 道情境选择题与可一键复制的学习反馈，贴回给 AI 自动调难；
- **内置杂志级单篇模板（告别丑网页）**：仓库直接内嵌零外部依赖的 [`templates/article.template.html`](./templates/article.template.html)，自带 680px 呼吸排版、日/夜双主题、视口防溢出划词弹层、苹果风交互实验控件、JSON 自动驱动的 3 题随堂小测与 A4 早报打印，AI 只需填内容槽位，彻底告别不同 AI 临场手写丑 CSS；
- **100% 隐私不出本机**：只读扫描授权的近期会话标题与摘要，在本地脱敏为抽象概念，绝不上传原文、源码或密钥。

---

## 支持的本地与桌面 AI 智能体

本 Skill 遵循通用 `SKILL.md` 规范，开箱兼容海内外主流本地/桌面 AI 智能体与个人记忆助手：

- **国际主流**：Claude Code、Codex（CLI / App）、Cursor
- **国内主流**：**Trae、WorkBuddy、豆包工作、OpenClaw、Qoder、Kimi**，以及**任何支持标准 `SKILL.md` 或个人记忆体系的 AI 助手**

> 若你使用的是以内置记忆为主的对话型智能体（如豆包工作、Kimi 等，不具备本地目录扫描权限），Skill 会自动回退为「基于内置记忆 + 1 轮极简问答」完成初始化，同样开箱即用。

---

## 隐私与安全护栏

本 Skill 将 **「隐私不出本机（Privacy Stays Local）」** 作为第一原则：

1. **首次明确授权 + 只读摘要**：仅经你确认后，只读扫描近期本地 AI 会话主题或授权目录的标题与 `README.md`；
2. **强制黑名单（Denylist）**：自动屏蔽 `.env*`、`*.pem`、`*.key`、`~/.ssh`、`~/.aws`、`*secret*`、`*token*` 及任何你排除的私密文件夹；
3. **强制概念脱敏**：所有本机线索在进入联网检索或文章正文前，必须提炼为 3～5 个抽象学科概念，绝不泄露私有项目名、本地路径或原始聊天记录。

---

<details>
<summary>进阶参考：手动安装与配置格式说明（常规用户无需操作）</summary>

本仓库遵循通用 `SKILL.md` 规范。如果你更习惯手动安装：
- **本地 CLI / IDE 智能体**（Claude Code / Codex / Cursor / Trae / OpenClaw / Qoder 等）：克隆整个仓库后，将 `SKILL.md` 与 `templates/article.template.html` 一起放入对应工具的 Skills 目录（例如 `~/.claude/skills/cognitive-horizon/`、`~/.codex/skills/cognitive-horizon/`、`.cursor/skills/cognitive-horizon/` 或各工具工作区技能目录）；
- **桌面/对话型国内智能体**（WorkBuddy / 豆包工作 / Kimi 等）：若支持导入技能文件直接导入 `SKILL.md`，或将其粘贴至自定义指令 / 个人知识库即可生效。

```bash
git clone https://github.com/Cooperun/cognitive-horizon-skill.git
```

仓库中的 [`profile.example.json`](./profile.example.json) **由 AI 在首次交互初始化时自动生成并随每日增量扫描自动维护，仅作字段结构参考，无需手动复制或编辑。**

</details>

---

## 开源免费本地版 vs 深度定制旗舰站

- **线上旗舰示范站**：[https://read.byronkit.com](https://read.byronkit.com)（包含 5 期跨学科示范长文、原生交互微实验、A4 早报打印与日/夜双主题体验）。
- **开源免费（本仓库）**：完整包含零配置本地 Agent Skill，复制一段 Prompt 即可免费在自己电脑上跑通本地基础版；
- **深度定制（可选）**：如果你不想折腾版面设计、每篇专属交互微实验、独立域名与云端自动化托管，或希望为零基础学习者定制一整套 30 天专属学科阶梯，欢迎来信交流：`read@byronkit.com`。

---

## License

MIT License © 2026 Cooperun. See [LICENSE](./LICENSE).
