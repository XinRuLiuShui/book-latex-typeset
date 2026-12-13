import argparse
from pathlib import Path

from pypdf import PdfReader, PdfWriter

# 当前脚本所在目录
BASE_DIR = Path(__file__).parent


def main():
    ap = argparse.ArgumentParser(description='合并 PDF（默认为奇数页文档补一页空白）')
    ap.add_argument('pdfs', nargs='*',
                    help='要合并的 PDF，按给出顺序合并；不写则合并本目录全部 PDF')
    ap.add_argument('-o', '--output', default='合并后的古籍.pdf', help='输出文件名')
    a = ap.parse_args()

    OUTPUT_FILE = Path(a.output) if a.pdfs else BASE_DIR / a.output

    if a.pdfs:
        # 命令行给出的路径相对当前目录解析
        pdf_files = [Path(p) for p in a.pdfs]
    else:
        pdf_files = sorted(BASE_DIR.glob('*.pdf'), key=lambda p: p.name)

    writer = PdfWriter()
    page_cursor = 0

    for pdf_file in pdf_files:
        if pdf_file.resolve() == OUTPUT_FILE.resolve():
            continue

        reader = PdfReader(str(pdf_file))
        page_count = len(reader.pages)

        print(f'正在处理：{pdf_file.name}，共 {page_count} 页')

        # 添加原 PDF 的所有页面
        start_page = page_cursor
        for page in reader.pages:
            writer.add_page(page)
        page_cursor += page_count

        # 目录书签指向该文档第一页
        writer.add_outline_item(title=pdf_file.stem, page_number=start_page)

        # 如果页数为奇数，在末尾增加空白页
        if page_count % 2 == 1:
            last_page = reader.pages[-1]

            writer.add_blank_page(
                width=float(last_page.mediabox.width),
                height=float(last_page.mediabox.height)
            )
            page_cursor += 1

            print('  -> 奇数页，已补充一页空白页')
        else:
            print('  -> 偶数页，无需补充')

    # 保存合并结果
    with open(OUTPUT_FILE, 'wb') as f:
        writer.write(f)

    print('\n合并完成！')
    print(f'输出文件：{OUTPUT_FILE}')
    print(f'总页数：{page_cursor}')


if __name__ == '__main__':
    main()
