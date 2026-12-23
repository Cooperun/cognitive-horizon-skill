# Cognitive Horizon Skill · 认知边界开源本地个人阅读站

> **过去我们用 AI 寻找答案，现在让 AI 帮你打破「不知道自己不知道」的盲区——每天早 9 点，给自己一次必然的知识偶遇。**
>
> *A zero-config, privacy-first Agent Skill + zero-dependency Python 3 static reading site engine (lightweight Apple Newsroom homepage + flagship article reader) that pairs your local AI workflow with a daily, depth-adaptive cross-disciplinary learning brief (70% focused depth + 30% serendipitous cross-domain discovery).*

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](./LICENSE)
[![Zero Deps](https://img.shields.io/badge/Build-Python%203%20Stdlib%20Only-30D158)](#30-秒本地直接跑出成品)
[![Live Showcase](https://img.shields.io/badge/Live%20Showcase-read.byronkit.com-0071E3)](https://read.byronkit.com)
[![Compatible](https://img.shields.io/badge/Agents-Claude%20Code%20%7C%20Codex%20%7C%20Cursor%20%7C%20Trae%20%7C%20OpenClaw%20%7C%20WorkBuddy%20%7C%20%E8%B1%86%E5%8C%85%E5%B7%A5%E4%BD%9C%20%26%20More-1D1D1F)](#支持的本地与桌面-ai-智能体)

<p align="center">
  <img src="./docs/images/local-home-preview.png" alt="认知边界 · 开源本地轻量个人阅读首页实景预览" width="100%">
  <br>
  <em>开源版自带效果预览 — 克隆后运行一行 Python 3 命令即可生成的轻量化个人杂志首页（一屏见文章、亮/暗双主题、零外部依赖）</em>
</p>

<details>
<summary>查看线上旗舰示范站预览（read.byronkit.com）</summary>

<p align="center">
  <a href="https://read.byronkit.com">
    <img src="./docs/images/hero-dark.png" alt="认知边界 · 旗舰示范站预览" width="100%">
  </a>
  <br>
  <em>旗舰示范站实景预览 — 体验全部 5 期跨学科长文与原生交互微实验：<a href="https://read.byronkit.com">read.byronkit.com</a></em>
</p>

</details>

---

## 直接复用同款高颜值引擎：轻量首页 + 旗舰文章阅读器

本开源仓库不是一个空壳提示词，而是**直接把真实网站的文章阅读器与纯 Python 3 静态站构建引擎完整打包开源**——零 `npm`、零 `pip`、零外部 CDN，拉下来运行一行命令 0.1 秒即刻生成你自己的多期个人杂志站！

- **首页轻量化，打开一屏见文章**：砍掉一切重型宣传模块，只保留极简毛玻璃顶栏、克制的个人刊头（已收录期数 / 覆盖领域 / 阅读最新一期）+ 滑动分段分类筛选 + `1 大主推 + 2×2` 苹果画廊卡片；
- **文章页 100% 旗舰原汁原味**：毛玻璃顶栏与丝滑阅读进度条、宽屏静谧悬浮目录（Scroll Spy）、`680px` 舒适单栏排版、亮/暗双主题一键切换、行间虚线词条轻点展开大白话卡片、双主题内联中文 SVG 图解、原生交互微实验框架（内置创刊示范实验并支持 AI 扩展新实验）、随堂三题前置与一键复制学习反馈、文末上一篇/下一篇继续阅读，以及精致的 A4 早报打印版；
- **100% 干净起步，范例隔离不污染**：用户的 `content/articles/` 默认为空，从你的专属 **Issue #001** 干净开始；完整创刊示范文章隔离存放在只读参考目录 `examples/sample-article/`（仅作格式范例，绝不混入你的个人站！）；
- **封面宁缺毋滥，优雅纯排版兜底**：有生图工具或高清 CC 配图时呈现完整图文大卡；无图时自动切换为出版物级纯排版杂志卡片与无封面文章页，绝不硬画丑 SVG 或塞灰色占位框！

---

## 效果预览 · Live Showcase

| 苹果浅色画廊 · 跨学科期刊卡片 | 最近发展区（ZPD）· 70/30 认知拓展 |
| :---: | :---: |
| [![浅色期刊画廊](./docs/images/archive-light.png)](https://read.byronkit.com/#archive) | [![最近发展区粒子演进](./docs/images/scrolly-zpd-dark.png)](https://read.byronkit.com/#story) |
| **一屏见文章**：轻量化个人首页直接复用同款画廊与分段筛选 | **70/30 配比**：从舒适区向最近发展区每天稳步拓展半步 |

| 互动微实验 · 克隆体操控实时模拟器（仓库内置） | 互动微实验 · Roofline 算力墙与带宽墙（浅色） |
| :---: | :---: |
| [![克隆体操控模拟器](./docs/images/microlab-clone-dark.png)](https://read.byronkit.com/articles/2026-12-23-why-rankings-lie/) | [![Roofline 屋顶图滑块](./docs/images/microlab-roofline-light.png)](https://read.byronkit.com/articles/2026-12-20-roofline-and-llm-speed-wall/) |
| 亲手拖动剪刀克隆体数量，直观验证 Nash Averaging 克隆不变性 | 拖动 Batch Size 看工作点从红色显存带宽斜坡爬上蓝色算力屋顶 |

---

## 一键接入 Prompt（推荐 · 30 秒零手工配置）

**不需要手改任何 JSON，也不需要折腾前端环境！** 直接复制下面这段提示词，发给你的 **Claude Code / Codex / Cursor**，或国内主流智能体（如 **Trae / WorkBuddy / 豆包工作 / OpenClaw / Qoder / Kimi** 等任何支持 `SKILL.md` 或记忆体系的 AI 助手）：

```text
请帮我克隆开源模板仓库 https://github.com/Cooperun/cognitive-horizon-skill（内置 SKILL.md、纯 Python 3 静态站引擎 scripts/build.py、轻量化个人杂志首页与旗舰文章阅读器模板 templates/，以及只读参考范例 examples/sample-article/）。

克隆完成后，请严格按 SKILL.md 进入首次交互式初始化，不要让我手动复制或编辑任何 JSON 文件，也严禁把 examples/sample-article/ 复制或发布到我的 content/articles/：
1. 先用简短的一句话向我确认：是否允许你以只读方式自动扫描我近期的本地 AI 会话主题（以及可选的工作区 README / 笔记标题），并严格遵守隐私黑名单（绝不读取 .env、密钥、~/.ssh、密码或我排除的私密目录）；
2. 顺便问我有没有「想学但完全不知从何入手」的零基础新领域、希望个人阅读站叫什么名字（默认「我的认知边界」），以及习惯每天几点看（默认早 09:00）；
3. 等我回复确认后，请自动完成只读扫描与本地概念脱敏，自动生成 profile.json 并更新 site.json，按「70% 主线深化 + 30% 跨界偶遇」与 SKILL.md 的五幕杂志写作规范及示范文章质感把原理真正讲透（不设硬性字数限制，但严禁写成简短提纲或快餐摘要），在 content/articles/ 下写入我的专属第 1 期文章（封面严格遵守生图/合法实拍/无图则留白纯排版原则，严禁手写 SVG 当封面；正文含行间 [[词条]]、双主题 SVG 原理图解、1 个原生交互微实验、3 题随堂自测与核实来源），运行 python3 scripts/new_article.py validate --build 编译出本地个人阅读站 dist/，并告诉我如何用 python3 -m http.server -d dist 8787 在浏览器打开阅读，最后问我是否需要配置每天早 9 点自动运行。
```

---

## 30 秒本地直接跑出成品

如果你只是想立刻在自己电脑上体验这套模板（无需安装任何依赖，仅需系统自带 Python 3）：

```bash
git clone https://github.com/Cooperun/cognitive-horizon-skill.git
cd cognitive-horizon-skill

# 方式 A：直接验证并编译干净起步的个人站（从你的 Issue #001 开始）
python3 scripts/new_article.py validate --build

# 方式 B：或想先预览参考范例（复制到临时目录，绝不污染你的 content/articles/）：
# mkdir -p /tmp/ch-demo && cp -R examples/sample-article /tmp/ch-demo/2026-12-23-why-rankings-lie && python3 scripts/build.py --articles-dir /tmp/ch-demo --output-dir /tmp/ch-preview

# 启动本地静态预览服务器，浏览器打开 http://127.0.0.1:8787/
python3 -m http.server -d dist 8787
```

---

## 为什么几乎零人工介入？

```text
  ① 发一段 Prompt         ──▶  AI 自动克隆仓库并读取 SKILL.md
          │
          ▼
  ② 回一句授权            ──▶  哪怕只回「可以，你帮我扫」，AI 自动只读扫描近期会话主题、
                                本地脱敏提炼概念并自动生成 profile.json & 更新 site.json（零手改 JSON）
          │
          ▼
  ③ 每天早 9 点本地成刊    ──▶  自动增量扫描新会话 + 结合你粘贴的 3 题小测反馈动态校准难度，
                                写入 content/articles/ 并运行 build.py 刷新你的专属个人阅读站
```

---

## 核心特性一览

- **零门槛且真正讲透（五幕杂志叙事）**：以反直觉故事切入、手算直觉推演、跨学科 2–3 个真实世界映射与边界反思层层展开，不设硬性篇幅限制，按主题深度自然讲透（绝不写成干瘪摘要），并按实际字数动态估算阅读时长；
- **杂志级双主题视觉图解与自动校验**：遵循「形态服务于表达」的自由可视化原则，结合 85/15 出版物配色克制与柔底语义变量体系，`new_article.py validate` 自动拦截荧光硬编码色与发光滤镜，让每张 SVG 原理图解形态丰富、亮/暗模式均清透耐看；
- **行间虚线词条**：正文 `[[词条]]` 自动渲染为柔和虚线下划线，轻点即刻展开大白话比喻卡片，不跳页、不打断阅读心流；
- **可亲手把玩的实时交互微实验**：完整保留原生交互微实验引擎（内置 5 套示范实验，且支持 AI 在 `article.json` 的 `microlabs` 字段自由设计随变量实时响应的动态视觉微实验）；
- **读完验真懂**：文末「随堂三题」前置在参考资料之前，答完自动生成结构化学习反馈，一键复制贴回给 AI 自动调难；
- **零依赖秒级静态引擎**：纯 Python 3 标准库（`scripts/build.py` + `scripts/new_article.py`）编译输出轻量化个人首页、旗舰文章页、每篇纯净 `index.md`、`rss.xml`、`llms.txt` 与 A4 早报打印排版；
- **100% 隐私不出本机**：只读扫描授权的近期会话标题与摘要，在本地脱敏为抽象概念，绝不上传原文、源码或密钥。

---

## 仓库目录结构

```text
cognitive-horizon-skill/
├── LICENSE                         # MIT 开源协议
├── SKILL.md                        # AI 智能体全流程工作规范（Phase 0 交互初始化 → 采编 → 一键构建）
├── site.json                       # 个人阅读站站名（name / short_name）、副标（tagline）与默认分类配置
├── profile.example.json            # 认知画像结构参考（由 AI 自动生成与维护，无需手改）
├── scripts/
│   ├── build.py                    # 零依赖 Python 3 静态站构建引擎（输出至 dist/）
│   └── new_article.py              # 新文章脚手架、完整性校验与一键构建工具
├── templates/
│   ├── styles.css                  # 轻量化个人杂志首页 + 旗舰双主题文章阅读器 + A4 打印样式
│   └── app.js                      # 亮/暗切换、目录 Scroll Spy、划词卡片、交互微实验、随堂小测与分段筛选
├── content/
│   └── articles/                   # 你的专属文章目录（默认干净为空，从 Issue #001 开始）
├── examples/
│   └── sample-article/             # 只读格式参考范例（不参与构建，严禁混入用户站点）
└── docs/
    └── images/                     # README 效果展示截图
```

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

## 开源免费本地版 vs 深度定制旗舰站

- **线上旗舰示范站**：[https://read.byronkit.com](https://read.byronkit.com)（包含 5 期跨学科示范长文、原生交互微实验、A4 早报打印与日/夜双主题体验）。
- **开源免费（本仓库）**：完整包含零依赖静态站构建引擎、轻量化个人首页、旗舰文章阅读器与零配置本地 Agent Skill，复制一段 Prompt 即可在自己电脑上跑通；
- **深度定制（可选）**：如果你希望拥有专属独立域名、云端全自动定时发布、定制品牌视觉与每篇专属深度交互实验，或为零基础学习者定制整套 30 天学科阶梯，欢迎来信交流：`read@byronkit.com`。

---

## License

MIT License © 2026 Cooperun. See [LICENSE](./LICENSE).
