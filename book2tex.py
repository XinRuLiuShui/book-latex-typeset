#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
book2tex.py —— 古籍纯文本 → guji.sty 模板 .tex（通用版）

用法：
    python3 book2tex.py 淮南子.txt -b 淮南子
    python3 book2tex.py 吕氏春秋.txt -b 吕氏春秋 --section
    python3 book2tex.py 世说新语.txt -b 世說新語 --short

参数：
    -o 输出.tex     指定输出文件（默认与输入同名）
    -b 书名         页眉书名（同时是封面标题）
    --section       把「【篇名】」这样的行转成 \\jie{篇名}（吕氏春秋用）
    --suffix 字符   卷名的结尾字，默认「纪览论训略篇章」；
                    如「孟春纪」「原道训」「要略」都以这些字结尾
    --short         另一种篇名规则：短行（默认 ≤8 字、无标点）即篇名，
                    适用于「德行」「言语」这类门类名（世说新语）

自动处理：
    · 跳过开头的「目录/封面」及目录里的卷名列表（从正文第一段往前找最近的卷名）；
    · 卷名行 → \\chapter{}；【篇名】行（开启 --section 时）→ \\jie{}；
    · 其余非空行 → 正文段落，一段一行；
    · 正文前自动生成封面（\\gujicover）和目录（\\gujitoc，不占页码）；
    · 原文照录，异体字、缺字、拼字标记都不做处理。
"""
import argparse
import re
import sys
from pathlib import Path

ESCAPE = {'\\': r'\textbackslash{}', '%': r'\%', '#': r'\#', '&': r'\&',
          '$': r'\$', '_': r'\_', '{': r'\{', '}': r'\}', '~': r'\textasciitilde{}',
          '^': r'\textasciicircum{}'}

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


def main():
    ap = argparse.ArgumentParser(description='古籍 txt → guji 模板 tex')
    ap.add_argument('input')
    ap.add_argument('-o', '--output', help='输出 .tex（默认与输入同名）')
    ap.add_argument('-b', '--book', default='書名', help='页眉书名')
    ap.add_argument('--section', action='store_true', help='识别【篇名】为 \\jie')
    ap.add_argument('--suffix', default='纪覽览論论训訓略篇章',
                    help='卷名结尾字（默认：纪览论训略篇章）')
    ap.add_argument('--short', action='store_true',
                    help='用「短行即篇名」识别（如世说新语的德行、言语…）')
    ap.add_argument('--no-toc', action='store_true', help='不生成目录（默认生成）')
    ap.add_argument('--short-max', type=int, default=8,
                    help='--short 模式下的篇名最大字数（默认 8）')
    a = ap.parse_args()

    lines = [l.strip() for l in read_text(a.input).replace('\r\n', '\n').split('\n')]
    lines = [l for l in lines if l]

    chap_re = re.compile(r'.{1,10}[%s]' % a.suffix)

    def is_chapter(line):
        if a.short:
            return len(line) <= a.short_max and not re.search(r'[，。！？；：、“”‘’「」『』（）]', line)
        return bool(chap_re.fullmatch(line))

    # 正文起点：
    # 1) 在开头附近找最长的一段连续短行——那就是目录；
    # 2) 从目录所在位置往后找第一个长段落；
    # 3) 从该段落往前回退到最近的篇名，就是正文开头的那一篇。
    best_len, best_run_start = 0, 0
    run_start = run_len = 0
    for i, l in enumerate(lines):
        if len(l) <= 8:
            if run_len == 0:
                run_start = i
            run_len += 1
            if run_len > best_len and run_start < 0.2 * len(lines):
                best_len, best_run_start = run_len, run_start
        else:
            run_len = 0
    scan_from = best_run_start if best_len >= 10 else 0

    first_para = next((i for i in range(scan_from, len(lines)) if len(lines[i]) > 20), None)
    if first_para is None:
        sys.exit('没找到正文字段，请确认文本格式')
    start = first_para
    for i in range(first_para - 1, scan_from - 1, -1):
        if is_chapter(lines[i]):
            start = i
            break
    if start:
        print(f'已跳过开头 {start} 行（封面/目录）', file=sys.stderr)

    out = [r'\documentclass[UTF8, a4paper, oneside, 12pt, twocolumn]{ctexbook}',
           '',
           r'\newcommand{\bookname}{%s}' % tex_escape(a.book)]
    out += [r'\usepackage{guji}',
            '',
            r'\begin{document}',
            '',
            r'\gujicover', '']
    if not a.no_toc:
        out += [r'\gujitoc', '']

    nchap = njie = npara = 0
    for line in lines[start:]:
        if a.section and SECTION_RE.fullmatch(line):
            out += ['', r'\jie{%s}' % tex_escape(SECTION_RE.fullmatch(line).group(1)), '']
            njie += 1
        elif is_chapter(line):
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
