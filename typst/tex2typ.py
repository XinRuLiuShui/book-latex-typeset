#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
tex2typ.py —— 把 guji 模板生成的 .tex 书稿转成 Typst

用法：
    python3 tex2typ.py 世说新语.tex -o 世说新语.typ

规则：
    · \\chapter{X} → #chapter("X")[ … ]
    · \\jie{X}     → #jie("X")
    · 其余非空行   → 段落
    · 自动转义 Typst 标记字符
"""
import argparse
import re
from pathlib import Path

MARKUP = set('#*_$@<>~`[]')


def typ_escape(s):
    out = []
    for c in s:
        if c in MARKUP:
            out.append('\\' + c)
        else:
            out.append(c)
    return ''.join(out)


def unlatex(s):
    # 还原 book2tex.py 转义过的 LaTeX 特殊字符
    return (s.replace(r'\%', '%').replace(r'\&', '&').replace(r'\_', '_')
             .replace(r'\#', '#').replace(r'\$', '$')
             .replace(r'\{', '{').replace(r'\}', '}'))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('input')
    ap.add_argument('-o', '--output', required=True)
    ap.add_argument('-b', '--book', default=None)
    a = ap.parse_args()

    src = Path(a.input).read_text(encoding='utf-8')
    m = re.search(r'\\newcommand\{\\bookname\}\{([^}]*)\}', src)
    book = a.book or (m.group(1) if m else '書名')
    body = src.split(r'\begin{document}', 1)[1].split(r'\end{document}', 1)[0]

    out = ['#import "guji.typ": *', '',
           '#show: guji.with(book: "%s")' % typ_escape(unlatex(book)), '',
           '#guji-cover()', '#guji-toc()', '']

    in_chapter = False
    for line in body.split('\n'):
        t = line.strip()
        if not t or t.startswith('%'):
            continue
        if t in (r'\gujicover', r'\gujitoc', r'\tableofcontents'):
            continue
        mc = re.fullmatch(r'\\chapter\{(.+)\}', t)
        if mc:
            if in_chapter:
                out += [']', '']
            title = typ_escape(unlatex(mc.group(1)))
            out += ['#chapter("%s")[' % title, '']
            in_chapter = True
            continue
        mj = re.fullmatch(r'\\jie\{(.+)\}', t)
        if mj:
            out += ['#jie("%s")' % typ_escape(unlatex(mj.group(1))), '']
            continue
        out += [typ_escape(unlatex(t)), '']

    if in_chapter:
        out += [']']

    Path(a.output).write_text('\n'.join(out) + '\n', encoding='utf-8')
    print(f'已写出 {a.output}')


if __name__ == '__main__':
    main()
