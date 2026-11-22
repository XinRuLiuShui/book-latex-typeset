# 古籍排版模板

双栏中文古籍排版：`ctexbook` + 自制版式包 `guji.sty`，附字体与 txt 转换脚本。

## 内容

| 文件 | 说明 |
|---|---|
| `guji.sty` | 版式：A4 双栏、页眉页脚、标题间距、字体切换 |
| `模板.tex` | 空白骨架，新书从这里开始 |
| `txt2tex.py` | 纯文本 `.txt` 一键转 `.tex`（自动分段、识别小节号） |
| `宋论.tex` | 示例：散文 |
| `离骚.tex` | 示例：韵文 |
| `fonts/` | 阿里巴巴普惠体（免费商用）、思源宋体（OFL）；华文隶书因授权原因不随仓库分发 |
| `使用手册.md` | 完整说明（Tectonic、模板、脚本、常见问题） |

## 快速开始

```bash
cp 模板.tex 新书.tex
# 改 \bookname、\chapter、\jie 和正文
tectonic -X compile 新书.tex
```

Overleaf：上传 `guji.sty`、`fonts/` 和 `.tex`，Compiler 选 **XeLaTeX**。

## 文档

详细用法见 [使用手册.md](使用手册.md)。

## 字体授权

- 阿里巴巴普惠体：免费商用，可再分发；
- 思源宋体：SIL Open Font License 1.1；
- 华文隶书（SIMLI.TTF）为商业字体，未包含在仓库中。
