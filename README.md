# Apache Parquet 文件（非官方繁體中文翻譯）

本儲存庫是 [Apache Parquet 官方文件](https://parquet.apache.org/docs/)的**非官方**繁體中文（台灣）翻譯，
以 GitHub Pages 發佈：<https://iblislin.github.io/parquet-docs-zh-TW/>

## 聲明

- 本專案**與 Apache Software Foundation（ASF）及 Apache Parquet 專案無任何隸屬關係，亦未經其贊助或背書**。
- Apache Parquet、Parquet 及 Parquet 標誌（logo）為 Apache Software Foundation 的商標。本站不使用 Parquet 標誌。
- 翻譯若與原文有出入，一律以[官方原文](https://parquet.apache.org/docs/)為準。每個頁面的頁尾都附有該頁的原文連結。
- **本翻譯由 AI 工具（Claude）協助產生**，可能有錯誤或不精確之處；技術細節請以英文原文為準。發現錯誤歡迎開 issue。
- 原文為 © Apache Software Foundation，依 [Apache License 2.0](LICENSE) 授權；本翻譯為其衍生作品，同樣以 Apache License 2.0 散布。
  修改內容（翻譯、將 Hugo shortcode 展開等）與上游版本請見 [NOTICE](NOTICE) 與 [upstream.json](upstream.json)。

## 上游來源

| 來源 | 分支 / commit |
|---|---|
| [apache/parquet-site](https://github.com/apache/parquet-site)（`content/en/docs/`） | `production` @ `ef2bde53d3101f1ce614f4e4d8768f4284763170` |
| [apache/parquet-format](https://github.com/apache/parquet-format)（規格全文） | `ec90dd4661ff1c4d77f06b5b5232c5aedf68ffc5`（即 parquet-site 以 submodule `assets/parquet-format` 固定的版本） |

官方網站上許多頁面只是一個 Hugo shortcode，內容取自 parquet-format；本專案已把這些規格全文直接展開到各頁中。

## 儲存庫結構

| 路徑 | 用途 |
|---|---|
| `src-en/` | 英文原文（由工具從上游產生，**不要手動修改**） |
| `docs/` | 繁體中文譯文，路徑與 `src-en/` 完全相同；MkDocs 從這裡建置網站。尚未翻譯的頁面暫時是英文原文的副本 |
| `SLUG-MAPPING.md` | 上游路徑（含空白與大小寫）對應到本專案路徑的對照表，以及各頁的官方網址 |
| `TRANSLATION-TASKS.md` | 翻譯工作分批清單 |
| [`GLOSSARY.md`](GLOSSARY.md) | 術語表：各頁統一使用的譯法（翻譯前請先閱讀） |
| `tools/build_src_en.py` | 從上游兩個儲存庫產生 `src-en/` |
| `tools/gen_nav.py` | 依 `docs/` 各頁 front matter 的 `weight` 與 `linkTitle` 重新產生 `mkdocs.yml` 的 `nav` |
| `overrides/partials/copyright.html` | 每頁頁尾的「非官方翻譯」聲明與原文連結 |
| `.github/workflows/pages.yml` | 建置並部署到 GitHub Pages |
| `upstream.json` | 目前所根據的上游 commit |

## 翻譯時的注意事項

- 譯文放在 `docs/` 內與 `src-en/` 相同的路徑，只翻譯文字，不更動路徑。
- front matter 的 `title`、`linkTitle`、`description` 要翻譯，`weight` 不要改。導覽列標題取自 `linkTitle`，不必另外修改 `mkdocs.yml`。
- **每個標題後面的 `{#anchor}` 必須原樣保留**（例如 `### Supported Encodings {#supported-encodings}`）。
  頁面之間的連結靠它定位，標題翻成中文後若沒有它，連結會失效。
- 程式碼、欄位名稱、檔案路徑、URL 與 Thrift 定義不翻譯；程式碼區塊內的註解可視情況翻譯。
- 技術名詞第一次出現時，建議以「中文譯名（English term）」呈現；不確定的詞彙保留英文原文，不要自創譯名。
  Parquet 結構名稱（row group、column chunk、page、footer 等）與 metadata、schema 等詞的統一譯法，一律依[術語表](GLOSSARY.md)。
- 巢狀清單請用 4 個空白縮排（本站使用的 Python-Markdown 不認 2～3 個空白的巢狀縮排）。

## 在本機預覽

```bash
python3 -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt
python tools/gen_nav.py      # 依 docs/ 重新產生導覽列
mkdocs serve                 # http://127.0.0.1:8000/
```

`mkdocs build` 會檢查內部連結與錨點。目前唯一的警告來自上游原文：`alpencoding.md` 中的 `#fast-rounding`
連結指向不存在的錨點（官方網站同樣如此），保持原樣。

## 如何跟進上游更新

```bash
# 1. 取得上游，並把 parquet-format 切到 parquet-site 所固定的 commit
git clone --depth 1 --branch production https://github.com/apache/parquet-site.git /tmp/parquet-site
PIN=$(git -C /tmp/parquet-site ls-tree HEAD assets/parquet-format | awk '{print $3}')
git clone https://github.com/apache/parquet-format.git /tmp/parquet-format
git -C /tmp/parquet-format checkout "$PIN"

# 2. 重新產生英文原文（會改寫 src-en/、SLUG-MAPPING.md、upstream.json）
python tools/build_src_en.py --site /tmp/parquet-site --format /tmp/parquet-format --out . \
  --site-sha "$(git -C /tmp/parquet-site rev-parse HEAD)" --format-sha "$PIN"

# 3. 看哪些英文頁面變了，只重譯那些頁面
git diff --stat -- src-en/
```

之後：

1. 依 `git diff src-en/` 更新 `docs/` 中對應的譯文（新增的頁面先複製英文原文，再翻譯）。
2. 同步更新 `NOTICE` 與本檔「上游來源」中的 commit。
3. 執行 `python tools/gen_nav.py && mkdocs build`，確認沒有新的警告。

`tools/build_src_en.py` 需要 PyYAML（已列在 `requirements.txt`）。

## 授權

[Apache License 2.0](LICENSE)，與上游相同。詳見 [NOTICE](NOTICE)。
