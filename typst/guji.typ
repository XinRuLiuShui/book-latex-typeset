// ==================================================================
//  古籍排版模板（Typst 版）
//  编译：typst compile --font-path /home/cien/Downloads/鬼谷子/排版模板/fonts 書名.typ
//        （字体未装进系统，需用 --font-path 指向 fonts/）
//  ------------------------------------------------------------------
//  用法：
//    #import "guji.typ": *
//    #show: guji.with(book: "世說新語")
//    #guji-cover()
//    #guji-toc()
//    #chapter("德行")[
//      正文段落……
//    ]
//    #jie("一")        // 篇内小节
// ==================================================================

// 栏目间距、字号、页边距都可以在 guji(...) 的参数里改
#let gutter = 1cm

#let guji-book = state("guji-book", "書名")
#let guji-body = state("guji-body", false)   // 正文开始后为 true

#let guji(
  book: "書名",
  font: ("Alibaba PuHuiTi 2.0", "Noto Serif CJK TC", "Liberation Serif"),
  body-size: 15pt,
  chapter-size: 22pt,
  jie-size: 14pt,
  margin: (top: 2.5cm, bottom: 2.5cm, left: 1.5cm, right: 1.5cm),
  body,
) = {
  guji-book.update(book)
  set text(font: font, size: body-size, lang: "zh")
  set par(first-line-indent: (amount: 2em, all: true), justify: true, leading: 0.65em)
  set page(
    paper: "a4",
    margin: margin,
    numbering: "一",
    header: context {
      set align(center)
      text(size: 10.5pt, guji-book.get())
      v(-0.55em)
      line(length: 100%, stroke: 0.4pt)
    },
    footer: context align(center)[#text(size: 10.5pt)[第#numbering("一", counter(page).get().first())页]],
    background: context {
      if guji-body.get() {
        // 篇名所在页的栏线要从标题下方开始，避免穿过通栏标题
        let p = here().page()
        let has-title = query(<guji-chap>).any(it => it.location().page() == p)
        let y = if has-title { 1.2cm } else { 0cm }
        place(
          center + horizon,
          dy: y / 2,
          line(length: 24.7cm - y, angle: 90deg, stroke: 0.4pt),
        )
      }
    },
  )

  // 篇名：通栏居中；小节：栏内居中，上下留白相等
  show heading.where(level: 1): it => block(
    width: 100%, above: 0pt, below: 1.4em,
    align(center)[#text(size: chapter-size, it.body)],
  )
  show heading.where(level: 2): it => block(
    width: 100%, above: 0.8em, below: 0.8em,
    align(center)[#text(size: jie-size, it.body)],
  )

  body
}

// 封面：只有书名，纸面正中；无页眉页脚、不编页码
#let guji-cover(title: none) = page(header: none, footer: none, numbering: none)[
  #context align(center + horizon)[
    #text(size: 40pt, if title == none { guji-book.get() } else { title })
  ]
]

// 目录：不显示页眉页脚、不编页码；结束后正文从第一页开始
#let guji-toc() = {
  page(header: none, footer: none, numbering: none)[
    set par(first-line-indent: 0pt)
    #align(center)[#text(size: 22pt, "目錄")]
    #v(1em)
    #outline(title: none, depth: 2)
  ]
  guji-body.update(true)
  counter(page).update(1)
}

// 一篇：通栏篇名 + 双栏正文（跨页自动续排）
#let chapter(title, body) = {
  pagebreak(weak: true)
  [#heading(level: 1, outlined: true)[#title] <guji-chap>]
  columns(2, gutter: gutter, body)
}

// 篇内小节
#let jie(label) = heading(level: 2, outlined: true)[#label]
