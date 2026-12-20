---
name: latex-templates
description: >-
  Portable manager for SJTU and academic LaTeX/Typst templates (theses, proposals,
  midterms, course/lab reports, Beamer slides, arXiv/CVPR/ACL/ICLR/IEEE/ACM papers,
  technical reports, ElegantLaTeX, CUMCM/GMCM modeling, and CVs). Automatically uses
  locally cached templates when available or fetches them on demand from GitHub on any
  machine. Use whenever the user asks to create, draft, initialize, find, or update a
  LaTeX paper, experiment/lab report (实验报告/试验报告), course report (课程报告/大作业),
  thesis (学位论文/开题/中期), Beamer presentation, or CV.
---

# Portable LaTeX Templates Skill (SJTU + Academic Collection)

This skill is **machine-independent**: its manifest ([catalog.json](./catalog.json)) and
cross-platform manager ([scripts/manage_templates.py](./scripts/manage_templates.py)) live
inside the skill directory with **no hardcoded user or OS paths**.

## How Template Storage Works Across Machines
`scripts/manage_templates.py` resolves the local template cache directory automatically:
1. `--store <path>` flag (if explicitly passed)
2. `LATEX_TEMPLATES_DIR` environment variable (if set)
3. `~/Documents/LaTeX-Templates` (Windows / macOS / Linux default)
4. `~/.local/share/latex-templates` (fallback if `~/Documents` does not exist)

**On-demand portability**:
- If a template is already cached locally, `init` copies it offline immediately.
- On a new machine where the cache is empty, `init` automatically performs a shallow
  `git clone --depth 1` of that single template into the cache first, then creates a clean
  project copy without `.git`.
- Never edit cached templates in place; always instantiate a copy into the user's target
  working directory.

## Defaults
- **Affiliation preference**: When the user asks for an experiment report, course report,
  thesis, proposal, midterm, or Beamer slides without specifying another institution or
  venue, prefer `01-sjtu` templates first.

## Workflow

Run all commands using the path of `scripts/manage_templates.py` relative to this skill's
directory (substitute `<skill_dir>` with the directory containing this `SKILL.md`).

### 1. Discover or Search Templates
```bash
python "<skill_dir>/scripts/manage_templates.py" list
python "<skill_dir>/scripts/manage_templates.py" search <keyword>
```
Pass `--json` when structured output is preferred.

Quick ID reference:
- **SJTU 日常报告/作业**: `sjtu-report`, `sjtu-report-mini`, `sjtu-term-paper`, `sjtu-cs-report`, `sjtu-course-template`
- **SJTU 学位与开题/中期**: `sjtu-thesis`, `sjtu-grad-proposal`, `sjtu-bachelor-proposal`, `sjtu-bachelor-midterm`, `sjtu-tex`
- **SJTU 幻灯片 / Typst**: `sjtu-beamer`, `sjtu-beamer-min`, `sjtu-ji-beamer`, `sjtu-modern-typst`
- **学术投稿 / 预印本**: `arxiv-style`, `arxiv-twocol`, `arxiv-tex`, `cvpr-author-kit`, `cvpr-modular`, `acl-style-files`, `iclr-master`, `ieee-enhanced`, `acm-enhanced`, `minimal-paper`
- **通用实验与物理实验参考**: `general-eng-lab`, `pku-exp-report`, `physics-exp-ref`, `whucs-lab`, `eisvogel-pandoc`
- **技术报告 / 笔记 / 书籍**: `industry-tech-report`, `elegant-paper`, `elegant-note`, `elegant-book`, `tufte-latex`, `kaobook`
- **数模 / 通用 PPT / 简历**: `cumcm-thesis`, `gmcm-thesis`, `metropolis-beamer`, `awesome-cv`

### 2. Initialize a Clean New Project
```bash
python "<skill_dir>/scripts/manage_templates.py" init <template_id> "<target_dir>"
```
Pass `--force` only with user approval when `<target_dir>` already exists.

### 3. Customize & Compile
1. Inspect the primary `.tex` or `.typ` entry file reported by `init` (and the template's
   README if present).
2. Fill in title, course/experiment name, author/student ID/school, and date.
3. Compile inside `<target_dir>` using the template's engine (verify local TeX tools are
   installed first):
   - Chinese / SJTU / XeLaTeX templates: `latexmk -xelatex -interaction=nonstopmode <entry.tex>`
   - English conference / arXiv templates: `latexmk -pdf -interaction=nonstopmode <entry.tex>`
   - Typst templates (`sjtu-modern-typst`): `typst compile <entry.typ>`
   - Pandoc templates (`eisvogel-pandoc`): `pandoc input.md -o output.pdf --template eisvogel --pdf-engine=xelatex`
4. Confirm the PDF built cleanly (or inspect `.log` and fix missing packages/fonts).

### 4. Sync or Pre-download All Templates (Optional on New Machines)
```bash
# Pull updates for already-cached templates
python "<skill_dir>/scripts/manage_templates.py" sync

# Download all 43 templates onto a fresh machine for full offline use
python "<skill_dir>/scripts/manage_templates.py" sync --all
```
