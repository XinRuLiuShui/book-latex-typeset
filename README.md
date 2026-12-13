# 古籍排版

双栏中文古籍排版：LaTeX（`ctexbook` + `guji.sty`）与 Typst 两个实现，
附字体、txt 转换脚本、代码本、PDF 合并和时间记录表。

## 目录结构

```
古籍排版/
├── latex/        LaTeX 版：guji.sty、模板、示例书稿、fonts/
├── typst/        Typst 版：guji.typ、demo、世说新语示例、tex2typ.py
├── tools/        txt2tex.py / book2tex.py / merge.py / codebook.py
├── freertos/     FreeRTOS 源码阅读本（codebook.py 生成）
├── timesheets/   每日时间记录表（Typst）
├── docs/         说明.md、使用手册.md、备份/
└── .venv/        merge.py 用的虚拟环境（不纳入版本控制）
```

## 快速开始

### LaTeX（书稿）

```bash
cd latex
cp 模板.tex 新书.tex          # 改 \bookname、\chapter、\jie 和正文
tectonic -X compile 新书.tex
```

Overleaf：上传 `latex/guji.sty`、`latex/fonts/` 和 `.tex`，Compiler 选 **XeLaTeX**。

### Typst（书稿）

```bash
cd typst
typst compile --font-path ../latex/fonts demo.typ
```

### 脚本

```bash
# 纯文本 → LaTeX
python3 tools/txt2tex.py 书.txt -b 書名 -c 篇名
python3 tools/book2tex.py 书.txt -b 書名 --section

# .tex → .typ
python3 typst/tex2typ.py latex/世说新语.tex -o typst/世说新语.typ

# 合并 PDF（需要 .venv）
.venv/bin/python tools/merge.py latex/吕氏春秋.pdf latex/淮南子.pdf \
    latex/世说新语.pdf -o 三书合集.pdf

# 代码本
python3 tools/codebook.py 文件1.c 文件2.h -o 代码本.tex -t 标题 --size 9
```

### 时间记录表

```bash
cd timesheets
typst compile timesheet.typ        # 15 分钟一格
typst compile timesheet-10.typ     # 10 分钟一格
```

## 文档

- `docs/说明.md`：速查；
- `docs/使用手册.md`：完整说明（环境、模板、脚本、常见问题）；
- `docs/备份/`：早期版式备份。

## 字体

- 阿里巴巴普惠体：免费商用；
- 思源宋体：SIL OFL；
- 华文隶书（SIMLI.TTF）为商业字体，不随仓库分发。
