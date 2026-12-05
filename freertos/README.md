# FreeRTOS 源码阅读本

用 `codebook.py` 把 FreeRTOS 内核源码排成便于打印阅读的 PDF：等宽字体、左侧行号、
页眉文件名、点线目录、双面外侧页码。

## 源码

- FreeRTOS-Kernel **v11.3.3**（`FreeRTOS/FreeRTOS-Kernel`，MIT 许可，见 `LICENSE.md`）
- 只选了内核核心文件、公共头文件和一个移植层（`GCC/ARM_CM4F`）+ `heap_4.c`；
  `examples/`、其他几十个 port、`croutine.c`、MPU 相关头文件均未收录。

## 文件

| 文件 | 内容 | 页数 |
|---|---|---|
| `FreeRTOS-第一轮-9pt` | `list.c` `queue.c` `port.c` 及相关头文件 | 98 |
| `FreeRTOS-第二轮-9pt` | `tasks.c` + `FreeRTOS.h` `task.h` | 216 |
| `FreeRTOS-全部-9pt` | 以上 + `timers` `event_groups` `stream_buffer` `heap_4` | 461 |
| `…-横` | 对应的横向 A4 版（每行更长、页数约多 40%） | 138 / 306 / 651 |

版式：9pt、JetBrains Mono、A4、双面（奇数页页码在右、偶数页在左，内边距 20mm 便于装订）。

## 复现

```bash
git clone --depth 1 https://github.com/FreeRTOS/FreeRTOS-Kernel.git

python3 ../codebook.py \
  FreeRTOS-Kernel/list.c FreeRTOS-Kernel/queue.c \
  FreeRTOS-Kernel/portable/GCC/ARM_CM4F/port.c \
  -o codebook.tex -t "FreeRTOS 源码阅读本" \
  --size 9 --mono-file fonts/JetBrainsMono-Regular.ttf

tectonic -X compile codebook.tex
```

`.tex` 里已经内嵌了源码，可直接编译；需要 `tectonic` 和 JetBrains Mono 字体
（官方开源，OFL 许可）。

## 许可

FreeRTOS 内核为 MIT 许可，版权归 Amazon.com, Inc. 或其关联公司所有，
完整文本见 `LICENSE.md`。本目录只是排版结果，源码内容未做修改。
