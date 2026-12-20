# SJTU & Academic LaTeX Templates Skill

一个**跨平台、零本机路径依赖**的 AI Agent Skill（适用于 Google Antigravity / Claude Code / Codex / Cursor 等支持 `SKILL.md` 的助手），内置 **43 个**精选开源 LaTeX / Typst 模板索引（覆盖**上海交通大学全套学位/开题/中期/实验/课程报告/Beamer**，以及 **arXiv、CVPR、ACL、ICLR、IEEE、ACM、数学建模、技术报告、ElegantLaTeX、Eisvogel、简历**）。

仓库本身仅约 **50 KB**（不含模板本体）：在任意新电脑安装后，调用任意模板时会自动按需从 GitHub 浅克隆并缓存到本地，第二次使用即离线秒开。

---

## 一行安装（任意电脑）

### Windows (PowerShell)
```powershell
git clone https://github.com/eryuesan/sjtu-latex-templates-skill.git "$HOME\.agents\skills\latex-templates"
```

### macOS / Linux
```bash
git clone https://github.com/eryuesan/sjtu-latex-templates-skill.git ~/.agents/skills/latex-templates
```

安装完成后，在任意新对话里直接对 Agent 说即可触发：
- 「用交大实验报告模板帮我在当前目录新建一个物理实验项目」
- 「帮我用 CVPR / arXiv / ElegantPaper 模板初始化一篇新论文」
- 「用交大开题报告 / SJTUBeamer 模板创建项目并编译成 PDF」
- 「更新一下我本地缓存的 LaTeX 模板」

---

## 命令行直接使用

```bash
# 查看当前解析出的本地模板缓存目录
python scripts/manage_templates.py where

# 列出全部 43 个模板及本地缓存状态（CACHED / REMOTE）
python scripts/manage_templates.py list

# 按中英文关键词搜索
python scripts/manage_templates.py search 实验报告
python scripts/manage_templates.py search cvpr

# 基于任意模板创建干净的新项目（本地未缓存时自动按需 git clone，自动剥离 .git）
python scripts/manage_templates.py init sjtu-report ./my-lab-report

# 更新已缓存的模板（加 --all 可一次性把 43 个模板全部缓存离线）
python scripts/manage_templates.py sync
python scripts/manage_templates.py sync --all
```

### 模板缓存目录解析规则
按以下优先级自动定位，无需硬编码路径：
1. `--store <path>` 参数
2. `LATEX_TEMPLATES_DIR` 环境变量
3. `~/Documents/LaTeX-Templates`（Windows / macOS / Linux 默认位置）
4. `~/.local/share/latex-templates`（兜底）

---

## 收录模板一览（43 个）

### 1. 上海交通大学（SJTU）专属（14 个）
| ID | 名称 | 编译器 | 上游仓库 |
| :--- | :--- | :--- | :--- |
| `sjtu-thesis` | 上海交通大学学位论文模板 (SJTUThesis) | `xelatex` | [sjtug/SJTUThesis](https://github.com/sjtug/SJTUThesis) |
| `sjtu-tex` | 上海交通大学 TeX 宏包集 (SJTUTeX) | `xelatex` | [sjtug/SJTUTeX](https://github.com/sjtug/SJTUTeX) |
| `sjtu-beamer` | 上海交通大学官方 Beamer 幻灯片 | `xelatex` | [sjtug/SJTUBeamer](https://github.com/sjtug/SJTUBeamer) |
| `sjtu-beamer-min` | 交大极简 Beamer 幻灯片 | `xelatex` | [LogCreative/SJTUBeamermin](https://github.com/LogCreative/SJTUBeamermin) |
| `sjtu-ji-beamer` | 交大密院 Beamer 模板 (UM-SJTU JI) | `xelatex` | [tc-imba/ji-beamer-template](https://github.com/tc-imba/ji-beamer-template) |
| `sjtu-report` | 交大课程与实验报告模板 (SJTUReport) | `xelatex` | [ShabbyGayBar/SJTUReport](https://github.com/ShabbyGayBar/SJTUReport) |
| `sjtu-report-mini` | 交大极简中文报告模板 | `xelatex` | [zhliuworks/SJTU-Report-mini](https://github.com/zhliuworks/SJTU-Report-mini) |
| `sjtu-term-paper` | 交大课程大作业模板 (多作者) | `xelatex` | [pengzhenghao/SJTU-TermPaper](https://github.com/pengzhenghao/SJTU-TermPaper) |
| `sjtu-course-template` | 交大通用课程模板 | `xelatex` | [Jiazhen-Lei/SJTU_Course_Template_Latex](https://github.com/Jiazhen-Lei/SJTU_Course_Template_Latex) |
| `sjtu-cs-report` | 交大电院/CS 中英双语报告模板 | `xelatex` | [jayin92/report-template](https://github.com/jayin92/report-template) |
| `sjtu-grad-proposal` | 交大研究生开题/中期/进展报告 | `xelatex` | [NemoYuan2008/SJTU-Thesis-Proposal](https://github.com/NemoYuan2008/SJTU-Thesis-Proposal) |
| `sjtu-bachelor-proposal` | 交大本科毕设开题报告 | `xelatex` | [zh1-z/SJTU-Bachelor-Thesis-Proposal-Latex-Template](https://github.com/zh1-z/SJTU-Bachelor-Thesis-Proposal-Latex-Template) |
| `sjtu-bachelor-midterm` | 交大本科毕设中期检查报告 | `xelatex` | [zh1-z/SJTU-Bachelor-Thesis-Midterm-Latex-Template](https://github.com/zh1-z/SJTU-Bachelor-Thesis-Midterm-Latex-Template) |
| `sjtu-modern-typst` | 交大现代实验报告 (Typst) | `typst` | [StellarLane/modern-sjtu-report](https://github.com/StellarLane/modern-sjtu-report) |

### 2. 学术论文、顶会与 arXiv 预印本（10 个）
`arxiv-style` · `arxiv-twocol` · `arxiv-tex` · `cvpr-author-kit` · `cvpr-modular` · `acl-style-files` · `iclr-master` · `ieee-enhanced` · `acm-enhanced` · `minimal-paper`

### 3. 实验报告与通用课程报告（7 个）
`general-eng-lab` · `pku-exp-report` · `whucs-lab` · `uestc-report` · `seu-report` · `physics-exp-ref` · `eisvogel-pandoc`

### 4. 技术报告、工作论文、笔记与书籍（6 个）
`industry-tech-report` · `elegant-paper` · `elegant-note` · `elegant-book` · `tufte-latex` · `kaobook`

### 5. 数学建模竞赛、幻灯片、简历与其他学位参考（6 个）
`cumcm-thesis` · `gmcm-thesis` · `metropolis-beamer` · `awesome-cv` · `thuthesis-ref` · `ustcthesis-ref`

完整元数据与上游地址见 [catalog.json](./catalog.json)。

---

## License
本仓库中的 Skill 指令、索引清单与管理脚本采用 MIT License 开源；所有被引用的上游 LaTeX/Typst 模板版权与协议归各自原作者及组织所有。
