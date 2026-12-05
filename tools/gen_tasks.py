#!/usr/bin/env python3
"""Write TRANSLATION-TASKS.md: every src-en/*.md with its byte size, grouped
into batches of roughly equal total size for parallel translators.

Greedy longest-processing-time packing: files are sorted by size (largest
first) and each goes to the currently lightest batch, so no file is ever
split across batches.

Usage: gen_tasks.py [--batches 6] [--src src-en] [--out TRANSLATION-TASKS.md]
"""
from __future__ import annotations

import argparse
from pathlib import Path

HEADER = """\
# 翻譯工作分批清單

本檔由 `tools/gen_tasks.py` 依 `src-en/` 的檔案大小自動產生（位元組數）。
每個檔案只屬於一個批次，不拆檔。大小是原文位元組數，**不等於**翻譯工作量：
`file-format/implementationstatus.md` 與 `file-format/versions.md` 以資料表格為主，
可翻譯的文字遠少於位元組數所顯示的。

## 每位翻譯者都要遵守

- 讀 `src-en/<path>`，把譯文寫到 `docs/<path>`（路徑相同，覆蓋目前的英文副本）。
- front matter：翻譯 `title`、`linkTitle`、`description`；`weight` 不變。
- 每個標題後的 `{#anchor}` 原樣保留；程式碼、識別字、URL、Thrift 定義不翻譯。
- 台灣用語、繁體字；技術名詞首次出現寫「中文譯名（English term）」，不確定就保留英文。
- 巢狀清單用 4 個空白縮排。
- 不要修改 `src-en/`、`mkdocs.yml`（導覽列會自動依 `linkTitle` 產生）與路徑。
- 完成後在專案根目錄執行 `python tools/gen_nav.py && mkdocs build`，不應出現新的警告
  （已知的唯一警告是上游原文的 `#fast-rounding`）。
- 圖片（見文末）不需要翻譯。
"""


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--batches", type=int, default=6)
    ap.add_argument("--src", type=Path, default=Path("src-en"))
    ap.add_argument("--out", type=Path, default=Path("TRANSLATION-TASKS.md"))
    a = ap.parse_args()

    files = sorted(((p.stat().st_size, p.relative_to(a.src).as_posix())
                    for p in a.src.rglob("*.md")), key=lambda t: (-t[0], t[1]))
    bins: list[list[tuple[int, str]]] = [[] for _ in range(a.batches)]
    totals = [0] * a.batches
    for size, path in files:
        i = totals.index(min(totals))
        bins[i].append((size, path))
        totals[i] += size
    # present the heaviest batch first, files in path order inside a batch
    order = sorted(range(a.batches), key=lambda i: -totals[i])

    out = [HEADER, "## 批次總覽", "",
           "| 批次 | 檔案數 | 位元組數 |", "|---|---:|---:|"]
    for n, i in enumerate(order, 1):
        out.append(f"| {n} | {len(bins[i])} | {totals[i]:,} |")
    out.append(f"| 合計 | {len(files)} | {sum(totals):,} |")
    out.append("")
    for n, i in enumerate(order, 1):
        out += [f"## 批次 {n}（{len(bins[i])} 個檔案，{totals[i]:,} 位元組）", "",
                "| 狀態 | 檔案（`src-en/` → `docs/`） | 位元組 |", "|---|---|---:|"]
        for size, path in sorted(bins[i], key=lambda t: t[1]):
            out.append(f"| [ ] | `{path}` | {size:,} |")
        out.append("")
    imgs = sorted(p for p in a.src.rglob("*") if p.is_file() and p.suffix != ".md")
    out += ["## 不需翻譯的檔案", "",
            "圖片原樣複製到 `docs/images/`，不屬於任何批次。", "",
            "| 檔案 | 位元組 |", "|---|---:|"]
    for p in imgs:
        out.append(f"| `{p.relative_to(a.src).as_posix()}` | {p.stat().st_size:,} |")
    out.append("")
    a.out.write_text("\n".join(out))
    print("batches:", [(len(bins[i]), totals[i]) for i in order])


if __name__ == "__main__":
    main()
