#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
lvshi2tex.py —— 《吕氏春秋》纯文本 → guji.sty 模板 .tex

用法：
    python3 lvshi2tex.py 吕氏春秋.txt
    python3 lvshi2tex.py 吕氏春秋.txt -o 吕氏春秋.tex -b 呂氏春秋

文本格式（本脚本针对的结构）：
    · 开头「封面/目录」及目录中的卷名列表 → 整段跳过；
    · 「孟春纪」「有始览」「士容论」这类行   → \\chapter{…}（26 卷）
    · 「【孟春】」这类行                     → \\jie{孟春}（160 篇）
    · 其余非空行                            → 正文段落

原文照录：异体字、缺字（私用区）、<黄享> 之类的拼字标记一律原样保留，
不做替换，也不提示。
"""
import argparse
import re
import sys
from pathlib import Path

ESCAPE = {'\\': r'\textbackslash{}', '%': r'\%', '#': r'\#', '&': r'\&',
          '$': r'\$', '_': r'\_', '{': r'\{', '}': r'\}', '~': r'\textasciitilde{}',
          '^': r'\textasciicircum{}'}

CHAPTER_RE = re.compile(r'.{2,8}[纪覽览論论]')
SECTION_RE = re.compile(r'【(.+)】')


def read_text(path):
    raw = Path(path).read_bytes()
    for enc in ('utf-8-sig', 'utf-8', 'gb18030', 'big5'):
        try:
            return raw.decode(enc)
        except UnicodeDecodeError:
            continue
    sys.exit('无法识别文件编码')


def tex_escape(s):
    return ''.join(ESCAPE.get(c, c) for c in s)


def find_body(lines):
    """跳过封面与目录：从第一个【篇名】往前找最近的卷名，其后的内容才是正文"""
    first_sec = next((i for i, l in enumerate(lines) if SECTION_RE.fullmatch(l)), None)
    if first_sec is None:
        sys.exit('没找到【篇名】行，请确认文本格式')
    for i in range(first_sec - 1, -1, -1):
        if CHAPTER_RE.fullmatch(lines[i]):
            return i
    return first_sec


def main():
    ap = argparse.ArgumentParser(description='《吕氏春秋》txt → guji 模板 tex')
    ap.add_argument('input')
    ap.add_argument('-o', '--output', help='输出 .tex（默认与输入同名）')
    ap.add_argument('-b', '--book', default='吕氏春秋', help='页眉书名')
    a = ap.parse_args()

    lines = [l.strip() for l in read_text(a.input).replace('\r\n', '\n').split('\n')]
    lines = [l for l in lines if l]

    start = find_body(lines)
    body = lines[start:]
    if start:
        print(f'已跳过开头 {start} 行（封面/目录）', file=sys.stderr)

    out = [r'\documentclass[UTF8, a4paper, oneside, 12pt, twocolumn]{ctexbook}',
           '',
           r'\newcommand{\bookname}{%s}' % tex_escape(a.book),
           r'\usepackage{guji}',
           '',
           r'\begin{document}',
           '']

    nchap = njie = npara = 0
    for line in body:
        m = SECTION_RE.fullmatch(line)
        if m:
            out += ['', r'\jie{%s}' % tex_escape(m.group(1)), '']
            njie += 1
        elif CHAPTER_RE.fullmatch(line) and len(line) <= 10:
            out += ['', r'\chapter{%s}' % tex_escape(line), '']
            nchap += 1
        else:
            out += [tex_escape(line), '']
            npara += 1

    out.append(r'\end{document}')
    dst = Path(a.output) if a.output else Path(a.input).with_suffix('.tex')
    dst.write_text('\n'.join(out) + '\n', encoding='utf-8')

    print(f'已写出 {dst}')
    print(f'卷 {nchap} · 篇 {njie} · 段 {npara}')


if __name__ == '__main__':
    main()
