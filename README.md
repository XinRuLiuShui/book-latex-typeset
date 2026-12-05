# 古籍排版模板

双栏中文古籍排版：`ctexbook` + 自制版式包 `guji.sty`，附字体与 txt 转换脚本；
另有一份 **Typst 版模板**（`typst/`，试验中，编译只需一两秒）。

## 内容

| 文件 | 说明 |
|---|---|
| `guji.sty` | 版式：A4 双栏、页眉页脚、标题间距、字体切换 |
| `模板.tex` | 空白骨架，新书从这里开始 |
| `txt2tex.py` | 纯文本 `.txt` 一键转 `.tex`（自动分段、识别小节号） |
| `宋论.tex` | 示例：散文 |
| `离骚.tex` | 示例：韵文 |
| `fonts/` | 阿里巴巴普惠体（免费商用）、思源宋体（OFL）；华文隶书因授权原因不随仓库分发 |
| `typst/guji.typ` | Typst 版模板：封面、目录、双栏、篇名/小节 |
| `typst/tex2typ.py` | 把本模板生成的 `.tex` 转成 `.typ` |
| `typst/demo.typ` | Typst 最小示例 |
| `typst/世说新语.typ` | Typst 版整本示例（由 tex2typ.py 转换） |
| `codebook.py` | 把源码打包成可打印的代码本（行号、目录、横向排版） |
| `freertos/` | FreeRTOS 源码阅读本示例（9pt，纵向/横向，含 .tex 与 .pdf） |
| `使用手册.md` | 完整说明（Tectonic、模板、脚本、常见问题） |

## 快速开始

```bash
cp 模板.tex 新书.tex
# 改 \bookname、\chapter、\jie 和正文
tectonic -X compile 新书.tex
```

Overleaf：上传 `guji.sty`、`fonts/` 和 `.tex`，Compiler 选 **XeLaTeX**。

Typst 版：

```bash
cd typst
typst compile --font-path ../fonts demo.typ
```

## 文档

详细用法见 [使用手册.md](使用手册.md)。

## 字体授权

- 阿里巴巴普惠体：免费商用，可再分发；
- 思源宋体：SIL Open Font License 1.1；
- 华文隶书（SIMLI.TTF）为商业字体，未包含在仓库中。
