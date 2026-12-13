#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
xiyou2tex.py —— 《西游记探幽》（西游真诠·西游原旨合刊）→ guji 模板 .tex

用法：
    python3 xiyou2tex.py 输入.txt -o 西游记探幽.tex

处理规则：
    · 从「前言」开始，跳过开头作者简介/题字；
    · 跳过书内自带的「目录」块（我们自己生成目录）；
    · 前言、各家序跋、读法、原旨歌、本末、附录、后记 → \\chapter；
    · 回目「第X回 …」→ \\jie{第X回\\\\对句}（14pt 一行放得下）；
    · 前言与原旨歌里的「一」「二」…、附录里的「1.…」→ \\jie；
    · 「* * *」分隔行丢弃；
    · 其余行 → 段落；
    · 半角 , : ; ! ? 在中文语境中转成全角；
    · 到「后记」为止，之后的「已出版书目」「封底」丢弃。
"""
import argparse
import re
import sys
from pathlib import Path

ESCAPE = {'\\': r'\textbackslash{}', '%': r'\%', '#': r'\#', '&': r'\&',
          '$': r'\$', '_': r'\_', '{': r'\{', '}': r'\}', '~': r'\textasciitilde{}',
          '^': r'\textasciicircum{}'}

CN = '一二三四五六七八九十百千零〇'
HUI_RE = re.compile(r'^(第[%s]+回?)\s+(.+)$' % CN)
NUM_RE = re.compile(r'^[%s]{1,3}$' % CN)
APP_RE = re.compile(r'^\d+\.')

CHAPTERS = {
    '前言',
    '西游真诠·西游原旨',
    '《西游真诠》序',
    '重刊《西游原旨》序',
    '悟元子注《西游》原旨序',
    '栖云山悟元道人《西游原旨》叙',
    '悟元子《西游原旨》序',
    '《西游原旨》序',
    '《西游原旨》再序',
    '长春演道主教真人丘祖本末',
    '《西游原旨》读法',
    '西游原旨歌',
    '读《西游原旨》跋',
    '西游原旨跋',
    '重刊西游原旨跋',
    '附录 《西游记》序言汇录',
    '后记',
}

# 中文标点语境：汉字 + 全角标点/引号/书名号
CTX = r'[一-鿿㐀-䶿　-〿＀-￯“”‘’「」『』《》〈〉、。]'
FULL = {',': '，', ':': '：', ';': '；', '!': '！', '?': '？'}


def read_text(path):
    raw = Path(path).read_bytes()
    for enc in ('utf-8-sig', 'utf-8', 'gb18030', 'big5'):
        try:
            return raw.decode(enc)
        except UnicodeDecodeError:
            continue
    sys.exit('无法识别文件编码')


def fix_punct(s):
    """中文字符旁的半角 , : ; ! ? 转全角"""
    for _ in range(2):
        s = re.sub(r'(?<=%s)([,:;!?])' % CTX, lambda m: FULL[m.group(1)], s)
        s = re.sub(r'([,:;!?])(?=%s)' % CTX, lambda m: FULL[m.group(1)], s)
    return s


def tex_escape(s):
    return ''.join(ESCAPE.get(c, c) for c in s)


def main():
    ap = argparse.ArgumentParser(description='《西游记探幽》txt → guji 模板 tex')
    ap.add_argument('input')
    ap.add_argument('-o', '--output', default='西游记探幽.tex')
    ap.add_argument('-b', '--book', default='西游记探幽')
    a = ap.parse_args()

    raw = [l.strip() for l in read_text(a.input).replace('\r\n', '\n').split('\n')]
    lines = [l for l in raw if l]

    # 起点：前言
    if '前言' not in lines:
        sys.exit('没找到「前言」')
    i_start = lines.index('前言')

    # 跳过书内目录：从「目录」到正文标题（后面几行有「诠解」）
    i_toc = next((i for i in range(i_start, len(lines)) if lines[i] == '目录'), None)
    body = None
    if i_toc is not None:
        for j in range(i_toc, len(lines) - 4):
            if lines[j] == '西游真诠·西游原旨' and any('诠解' in x for x in lines[j:j + 5]):
                body = j
                break
    if body is None:
        sys.exit('没找到正文起点（西游真诠·西游原旨）')

    seq = lines[i_start:i_toc] + lines[body:]

    # 到「后记」为止
    i_after = next((i for i, l in enumerate(seq) if l == '后记'), None)
    if i_after is not None:
        # 后记正文一直保留到「已出版书目」
        end = next((i for i in range(i_after, len(seq)) if seq[i] in ('已出版书目', '封底')), len(seq))
        seq = seq[:end]

    out = [r'\documentclass[UTF8, a4paper, oneside, 12pt, twocolumn]{ctexbook}',
           '',
           r'\newcommand{\bookname}{%s}' % tex_escape(a.book),
           r'\usepackage{guji}',
           '',
           r'\begin{document}',
           '',
           r'\gujicover', '',
           r'\gujitoc', '']

    nchap = njie = npara = 0
    for line in seq:
        if line == '* * *':
            continue
        if line in CHAPTERS:
            out += ['', r'\chapter{%s}' % tex_escape(line), '']
            nchap += 1
        elif HUI_RE.match(line) and len(line) <= 30:
            num, title = HUI_RE.match(line).groups()
            if not num.endswith('回'):
                num += '回'   # 原文有两处漏了「回」字
            # 两个半句之间的空格换成 \quad（xeCJK 会吞掉 CJK 之间的 ASCII 空格）
            title = re.sub(r'\s+', r'\\quad ', tex_escape(fix_punct(title)))
            out += ['', r'\jie{%s\\%s}' % (tex_escape(num), title), '']
            njie += 1
        elif NUM_RE.match(line) or (APP_RE.match(line) and len(line) <= 20):
            out += ['', r'\jie{%s}' % tex_escape(line), '']
            njie += 1
        else:
            out += [tex_escape(fix_punct(line)), '']
            npara += 1

    out.append(r'\end{document}')
    Path(a.output).write_text('\n'.join(out) + '\n', encoding='utf-8')

    print(f'已写出 {a.output}')
    print(f'章 {nchap} · 节 {njie} · 段 {npara}')


if __name__ == '__main__':
    main()
