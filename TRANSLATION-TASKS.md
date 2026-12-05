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

## 批次總覽

| 批次 | 檔案數 | 位元組數 |
|---|---:|---:|
| 1 | 7 | 52,131 |
| 2 | 9 | 52,130 |
| 3 | 7 | 52,121 |
| 4 | 8 | 52,117 |
| 5 | 7 | 52,062 |
| 6 | 8 | 52,050 |
| 合計 | 46 | 312,611 |

## 批次 1（7 個檔案，52,131 位元組）

| 狀態 | 檔案（`src-en/` → `docs/`） | 位元組 |
|---|---|---:|
| [ ] | `asf/events.md` | 111 |
| [ ] | `file-format/configurations.md` | 1,213 |
| [ ] | `file-format/data-pages/compression.md` | 3,374 |
| [ ] | `file-format/extensibility.md` | 337 |
| [ ] | `file-format/nestedencoding.md` | 692 |
| [ ] | `file-format/types/logicaltypes.md` | 46,258 |
| [ ] | `learning-resources/presentations/index.md` | 146 |

## 批次 2（9 個檔案，52,130 位元組）

| 狀態 | 檔案（`src-en/` → `docs/`） | 位元組 |
|---|---|---:|
| [ ] | `asf/sponsor.md` | 114 |
| [ ] | `contribution-guidelines/sub-projects.md` | 1,553 |
| [ ] | `file-format/data-pages/alpencoding.md` | 22,445 |
| [ ] | `file-format/data-pages/index.md` | 1,050 |
| [ ] | `file-format/nulls.md` | 335 |
| [ ] | `file-format/types/variantshredding.md` | 22,576 |
| [ ] | `learning-resources/blog-posts/index.md` | 537 |
| [ ] | `learning-resources/index.md` | 139 |
| [ ] | `overview/index.md` | 3,381 |

## 批次 3（7 個檔案，52,121 位元組）

| 狀態 | 檔案（`src-en/` → `docs/`） | 位元組 |
|---|---|---:|
| [ ] | `asf/license.md` | 101 |
| [ ] | `concepts/index.md` | 1,311 |
| [ ] | `file-format/data-pages/encodings.md` | 19,897 |
| [ ] | `file-format/implementationstatus.md` | 29,417 |
| [ ] | `file-format/types/index.md` | 792 |
| [ ] | `learning-resources/presentations/hadoop-summit-2014.md` | 385 |
| [ ] | `learning-resources/presentations/strata-2013.md` | 218 |

## 批次 4（8 個檔案，52,117 位元組）

| 狀態 | 檔案（`src-en/` → `docs/`） | 位元組 |
|---|---|---:|
| [ ] | `asf/donate.md` | 116 |
| [ ] | `asf/index.md` | 153 |
| [ ] | `contribution-guidelines/building.md` | 368 |
| [ ] | `contribution-guidelines/contributing.md` | 9,566 |
| [ ] | `file-format/binaryprotocolextensions.md` | 9,328 |
| [ ] | `file-format/metadata.md` | 879 |
| [ ] | `file-format/versions.md` | 30,450 |
| [ ] | `overview/motivation.md` | 1,257 |

## 批次 5（7 個檔案，52,062 位元組）

| 狀態 | 檔案（`src-en/` → `docs/`） | 位元組 |
|---|---|---:|
| [ ] | `asf/security.md` | 2,276 |
| [ ] | `file-format/bloomfilter.md` | 14,180 |
| [ ] | `file-format/data-pages/checksumming.md` | 391 |
| [ ] | `file-format/data-pages/columnchunks.md` | 932 |
| [ ] | `file-format/data-pages/encryption.md` | 29,502 |
| [ ] | `file-format/pageindex.md` | 4,518 |
| [ ] | `learning-resources/presentations/conf-2014-parquet-summit-twitter.md` | 263 |

## 批次 6（8 個檔案，52,050 位元組）

| 狀態 | 檔案（`src-en/` → `docs/`） | 位元組 |
|---|---|---:|
| [ ] | `contribution-guidelines/index.md` | 210 |
| [ ] | `contribution-guidelines/releasing.md` | 11,239 |
| [ ] | `file-format/data-pages/errorrecovery.md` | 938 |
| [ ] | `file-format/index.md` | 1,337 |
| [ ] | `file-format/types/geospatial.md` | 7,953 |
| [ ] | `file-format/types/variantencoding.md` | 29,542 |
| [ ] | `index.md` | 446 |
| [ ] | `learning-resources/presentations/spark-summit-2020.md` | 385 |

## 不需翻譯的檔案

圖片原樣複製到 `docs/images/`，不屬於任何批次。

| 檔案 | 位元組 |
|---|---:|
| `images/FileLayout.gif` | 43,589 |
| `images/FileLayoutBloomFilter1.png` | 44,025 |
| `images/FileLayoutBloomFilter2.png` | 34,018 |
| `images/FileLayoutEncryptionEF.png` | 81,119 |
| `images/FileLayoutEncryptionPF.png` | 79,304 |
| `images/FileMetaData.svg` | 256,692 |
| `images/PageHeader.svg` | 211,015 |
| `images/PageIndexLayout.png` | 7,442 |
