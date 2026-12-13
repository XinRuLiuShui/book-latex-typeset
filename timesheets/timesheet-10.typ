// 每日时间记录 —— 一页 24 小时
// 修改下面的 slot-min 可以切换 15 分钟 / 10 分钟一格
#let slot-min = 10

// ================= 页面 =================
#set page(paper: "a4", margin: (x: 10mm, y: 9mm))
#set text(font: ("Noto Sans CJK SC",), size: 8pt, lang: "zh")
#set par(leading: 0.4em)

#let per = int(60 / slot-min)
#let row-h = if slot-min == 15 { 10.2mm } else { 6.7mm }
#let n = 6 * per                  // 每个时间段的格数
#let two(x) = if x < 10 { "0" + str(x) } else { str(x) }

// 一个 6 小时的时间段
#let block(h0) = {
  let rows = (("时间", "事项"),)
  for h in range(6) {
    for i in range(per) {
      rows.push((
        [#text(size: 6.5pt, fill: luma(70))[#two(h0 + h):#two(i * slot-min)]],
        "",
      ))
    }
  }
  [
    #align(center)[#text(size: 9pt, weight: "bold")[#two(h0) — #two(h0 + 6)]]
    #v(1mm)
    #table(
      columns: (12mm, 32.5mm),
      rows: (5.5mm,) + (row-h,) * n,
      stroke: 0.55pt + luma(60),
      fill: (x, y) => if y >= 1 and calc.odd(calc.quo(y - 1, per)) { luma(235) } else { white },
      align: center + horizon,
      inset: (x: 0.4mm, y: 0mm),
      ..rows.flatten(),
    )
  ]
}

// ================= 页眉 =================
#align(center)[#text(size: 16pt, weight: "bold")[每日时间记录]]
#v(2mm)
#grid(
  columns: (1fr, 1fr, 1fr),
  align: center,
  [#text(size: 10pt)[日期：] #box(width: 22mm, stroke: (bottom: 0.6pt))[]],
  [#text(size: 10pt)[星期：] #box(width: 22mm, stroke: (bottom: 0.6pt))[]],
  [#text(size: 10pt)[天气：] #box(width: 22mm, stroke: (bottom: 0.6pt))[]],
)
#v(2.5mm)

// ================= 24 小时 =================
#grid(
  columns: (1fr, 1fr, 1fr, 1fr),
  column-gutter: 4mm,
  block(0), block(6), block(12), block(18),
)
