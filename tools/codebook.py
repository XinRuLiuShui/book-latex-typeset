#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
codebook.py —— 把源码打包成便于打印阅读的 PDF（LaTeX）

用法：
    python3 codebook.py 文件1.c 文件2.h ... -o 输出.tex -t "标题"
    python3 codebook.py ... --size 12        # 12pt（默认 7.5pt）
    tectonic -X compile 输出.tex

特点：
    · 等宽字体、行号在左，7.5pt 时一页约 96 行，12pt 时约 56 行；
    · 页眉显示当前文件名，右上角页码；
    · 开头自动生成文件目录；
    · 文件之间连续排，不另起空白页。
"""
import argparse
import datetime
from pathlib import Path

PREAMBLE = r"""\documentclass[UTF8,a4paper,10pt,twoside]{ctexart}
\usepackage[@GEOM@]{geometry}
\usepackage{fancyhdr}
\usepackage{listings}
\usepackage{xcolor}
\usepackage[hidelinks]{hyperref}
@MONO@

\pagestyle{fancy}
\fancyhf{}
\fancyhead[LE,RO]{\small\thepage}
\fancyhead[RE,LO]{\small\ttfamily\leftmark}
\renewcommand{\headrulewidth}{0.2pt}

\lstset{
    basicstyle=\ttfamily\fontsize{@FS@}{@BS@}\selectfont,
    numbers=left,
    numberstyle=\tiny\color{gray},
    numbersep=5pt,
    columns=fullflexible,
    keepspaces=true,
    breaklines=true,
    breakatwhitespace=true,
    tabsize=4,
    showstringspaces=false,
    frame=none,
    aboveskip=4pt,
    belowskip=6pt,
    xleftmargin=12pt,
    lineskip=@LSK@pt,
}

\setcounter{tocdepth}{1}

% 目录条目加点线
\makeatletter
\renewcommand*\l@section{\@dottedtocline{1}{0em}{0em}}
\renewcommand{\@pnumwidth}{2.5em}
\renewcommand{\@tocrmarg}{3em}
\makeatother
"""


def esc(s):
    tr = {'\\': r'\textbackslash{}', '_': r'\_', '%': r'\%', '#': r'\#', '&': r'\&',
          '$': r'\$', '{': r'\{', '}': r'\}', '^': r'\textasciicircum{}',
          '~': r'\textasciitilde{}'}
    return ''.join(tr.get(c, c) for c in s)


def main():
    ap = argparse.ArgumentParser(description='源码 → 可打印的 LaTeX')
    ap.add_argument('files', nargs='+')
    ap.add_argument('-o', '--output', default='codebook.tex')
    ap.add_argument('-t', '--title', default='源码阅读本')
    ap.add_argument('-s', '--subtitle', default='')
    ap.add_argument('--size', type=float, default=7.5, help='代码字号 pt（默认 7.5）')
    ap.add_argument('--inner', type=float, default=20, help='装订侧边距 mm（默认 20）')
    ap.add_argument('--outer', type=float, default=10, help='外侧边距 mm（默认 10）')
    ap.add_argument('--mono-file', default='', help='等宽字体文件，如 fonts/JetBrainsMono-Regular.ttf')
    ap.add_argument('--landscape', action='store_true', help='横向 A4')
    a = ap.parse_args()

    fs = a.size
    bs = fs * 1.15          # 名义行距；ctex 会按 1.5 倍排，靠 lineskip 压回来
    lsk = -0.48 * fs        # 抵消 ctex 的 1.5 倍行距，保持 ~1.05 倍

    paths = [Path(f) for f in a.files]
    missing = [str(p) for p in paths if not p.is_file()]
    if missing:
        raise SystemExit('找不到文件：' + ', '.join(missing))

    fsstr = f'{fs:g}'
    bsstr = f'{bs:g}'
    lskstr = f'{lsk:.2f}'
    geom = ('%stop=12mm,bottom=10mm,inner=%gmm,outer=%gmm,headheight=9pt,headsep=5mm'
            % ('landscape,' if a.landscape else '', a.inner, a.outer))
    mono = ''
    if a.mono_file:
        mp = Path(a.mono_file)
        mono = (r'\setmonofont{%s}[Path=%s/,Extension=%s]'
                % (mp.stem, mp.parent.as_posix() or '.', mp.suffix))
    preamble = (PREAMBLE.replace('@GEOM@', geom).replace('@MONO@', mono)
                        .replace('@FS@', fsstr)
                        .replace('@BS@', bsstr)
                        .replace('@LSK@', lskstr))

    out = [preamble, r'\begin{document}',
           r'\fontsize{%s}{%s}\selectfont' % (fsstr, bsstr),
           r'\renewcommand{\normalsize}{\fontsize{%s}{%s}\selectfont}' % (fsstr, bsstr),
           '']
    out += [r'\begin{center}',
            r'{\Huge\bfseries %s\par}' % a.title,
            r'\vspace{8mm}']
    if a.subtitle:
        out += [r'{\large %s\par}' % a.subtitle, r'\vspace{6mm}']
    out += [r'{\small 生成于 %s\par}' % datetime.date.today().isoformat(),
            r'\end{center}',
            r'\tableofcontents',
            r'\clearpage',
            '']

    for p in paths:
        text = p.read_text(encoding='utf-8', errors='replace')
        if text.endswith('\n'):
            text = text[:-1]
        n = text.count('\n') + 1
        name = p.name
        out += [r'\markboth{%s}{%s}' % (esc(name), esc(name)),
                r'\section*{\ttfamily %s\quad\small(%d 行)}' % (esc(name), n),
                r'\addcontentsline{toc}{section}{%s}' % esc(name),
                r'\begin{lstlisting}']
        out.append(text)
        out += [r'\end{lstlisting}', '']

    out.append(r'\end{document}')
    Path(a.output).write_text('\n'.join(out) + '\n', encoding='utf-8')
    total = sum(p.read_text(encoding='utf-8', errors='replace').count('\n') + 1 for p in paths)
    print(f'已写出 {a.output}：{len(paths)} 个文件，约 {total} 行，{fsstr}pt')


if __name__ == '__main__':
    main()
