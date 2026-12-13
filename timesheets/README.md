# 每日时间记录表

一页 A4 记录 24 小时，按 15 或 10 分钟一格，仿柳比歇夫时间统计法。

| 文件 | 说明 |
|---|---|
| `timesheet.pdf` | 15 分钟一格，行高 10.2mm |
| `timesheet-10.pdf` | 10 分钟一格，行高 6.7mm |
| `timesheet.typ` / `timesheet-10.typ` | 源文件 |

版面：四个时段（00–06 / 06–12 / 12–18 / 18–24），每行「时间 | 事项」，
页眉日期、星期、天气。

重新生成：

```bash
typst compile timesheet.typ
typst compile timesheet-10.typ
```

切换粒度改 `#let slot-min = 15`（或 10），行高改 `row-h`。
