#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
txt2tex.py —— 把纯文本古籍转成 guji.sty 模板可编译的 .tex

用法：
    python3 txt2tex.py 输入.txt
    python3 txt2tex.py 输入.txt -o 宋论.tex -b 宋論 -c 太祖
    python3 txt2tex.py 输入.txt --verse          # 韵文：每个非空行单独成段

识别规则：
    · 整行只有中文数字（一、二、十一……）        → \\jie{一}
    · 整行是「卷X …」「第X篇 …」之类               → \\chapter{…}
    · 整行与 -c 给出的篇名完全相同                 → \\chapter{…}
    · 空行分段；同一段内的折行自动接上              （--verse 时例外）
    · 段首的全角空格自动删掉，缩进交给模板
"""
import argparse
import re
import sys
from pathlib import Path

NUM = '一二三四五六七八九十百千〇零壹貳參肆伍陸柒捌玖拾'
ESCAPE = {'\\': r'\textbackslash{}', '%': r'\%', '#': r'\#', '&': r'\&',
          '$': r'\$', '_': r'\_', '{': r'\{', '}': r'\}', '~': r'\textasciitilde{}',
          '^': r'\textasciicircum{}'}


def read_text(path):
    raw = Path(path).read_bytes()
    for enc in ('utf-8-sig', 'utf-8', 'gb18030', 'big5'):
        try:
            return raw.decode(enc)
        except UnicodeDecodeError:
            continue
    sys.exit('无法识别文件编码，请先转成 UTF-8')


def tex_escape(s):
    return ''.join(ESCAPE.get(c, c) for c in s)


def main():
    ap = argparse.ArgumentParser(description='纯文本 → guji 模板 .tex')
    ap.add_argument('input', help='输入的 .txt')
    ap.add_argument('-o', '--output', help='输出的 .tex（默认与输入同名）')
    ap.add_argument('-b', '--book', default='書名', help='页眉书名')
    ap.add_argument('-a', '--author', help='在第一篇标题下加作者名（可选）')
    ap.add_argument('-c', '--chapter', action='append', default=[],
                    help='整行等于此文字的算篇名，可重复指定')
    ap.add_argument('--chapter-regex',
                    default=r'^(?:卷|第)[%s0-9]+[卷篇章回節节][　 ]*.*$' % NUM,
                    help='用正则指定篇名行')
    ap.add_argument('--verse', action='store_true',
                    help='韵文模式：每个非空行单独成段')
    ap.add_argument('--join', action='store_true',
                    help='散文模式：同一段内的折行合成一行（默认自动判断）')
    ap.add_argument('-q', '--quiet', action='store_true')
    a = ap.parse_args()

    text = read_text(a.input)
    pua = sorted({c for c in text if 0xE000 <= ord(c) <= 0xF8FF})
    if pua:
        print('警告：文本含私用区字符 %s，字体会显示为空白，需人工核对原文'
              % ' '.join('U+%04X' % ord(c) for c in pua), file=sys.stderr)
    lines = [l.strip() for l in text.replace('\r\n', '\n').replace('\r', '\n').split('\n')]
    while lines and not lines[-1]:
        lines.pop()
    chap_re = re.compile(a.chapter_regex)
    chapters = set(a.chapter)

    # 自动判断：一行一段（韵文/已分段）还是段内折行相接
    nonblank = [l for l in lines if l.strip()]
    blanks = len(lines) - len(nonblank)
    if a.verse:
        per_line, mode = True, '韵文模式：每行一段'
    elif a.join:
        per_line, mode = False, '散文模式：空行分段，折行相接'
    else:
        ends = sum(1 for l in nonblank
                   if re.search(r'[。！？…；：「」『』）】]$', l.strip()))
        if blanks == 0 and nonblank and ends > 0.6 * len(nonblank):
            per_line, mode = True, '自动判断：无空行且每行自成一句，按一行一段处理'
        else:
            per_line, mode = False, '自动判断：按空行分段，段内折行相接'

    blocks = []          # (kind, text)：kind = para / jie / chapter
    buf = []

    def flush():
        if buf:
            blocks.append(('para', ''.join(buf)))
            buf.clear()

    for line in lines:
        t = line.strip('　 \t')
        if not t:
            flush()
            continue
        if re.fullmatch(r'[%s]{1,4}' % NUM, t):
            flush()
            blocks.append(('jie', t))
        elif t in chapters or chap_re.match(t):
            flush()
            blocks.append(('chapter', t))
        else:
            if per_line:
                flush()
                blocks.append(('para', t))
            else:
                # 折行：中文之间直接相接；英文/数字之间留一个空格
                if buf and re.match(r'[A-Za-z0-9]', buf[-1][-1:]) and re.match(r'[A-Za-z0-9]', t[:1]):
                    buf.append(' ' + t)
                else:
                    buf.append(t)
    flush()

    out = [r'\documentclass[UTF8, a4paper, oneside, 12pt, twocolumn]{ctexbook}',
           '',
           r'\newcommand{\bookname}{%s}' % tex_escape(a.book),
           r'\usepackage{guji}',
           '',
           r'\begin{document}',
           '']
    nchap = njie = npara = 0
    for kind, t in blocks:
        if kind == 'chapter':
            if a.author and nchap == 0:
                out += ['', r'\chapter[%s]{%s\\[0.4em]{\fontsize{14pt}{20pt}\selectfont %s}}'
                        % (tex_escape(t), tex_escape(t), tex_escape(a.author)), '']
            else:
                out += ['', r'\chapter{%s}' % tex_escape(t), '']
            nchap += 1
        elif kind == 'jie':
            out += ['', r'\jie{%s}' % tex_escape(t), '']
            njie += 1
        else:
            out += [tex_escape(t), '']
            npara += 1
    out.append(r'\end{document}')

    dst = Path(a.output) if a.output else Path(a.input).with_suffix('.tex')
    dst.write_text('\n'.join(out) + '\n', encoding='utf-8')

    if not a.quiet:
        print(f'已写出 {dst}')
        print(mode)
        print(f'段落 {npara} · 小节 {njie} · 篇名 {nchap}')
        heads = [t for k, t in blocks if k in ('chapter', 'jie')]
        if heads:
            shown = '、'.join(heads[:20]) + ('…' if len(heads) > 20 else '')
            print('识别到的标题：' + shown)
        print('若篇名没识别出来，用 -c 篇名 指定（可重复）；韵文加 --verse。')


if __name__ == '__main__':
    main()
