# 術語表

本譯文各頁統一使用下列譯法。翻譯或校對時請以本表為準；表中沒有的詞，請保留英文原文，不要自創譯名。

「首次出現」指**每一頁**中、內文第一次出現該詞的地方（標題、連結文字、括號內、圖片替代文字不算）。
該處以括號附上對照詞，之後的出現則只用主要譯法。

## 核心結構

這幾個詞是 Parquet 檔案結構的名稱，全站必須用同一個譯法。

| 英文 | 譯法 | 首次出現時 |
|---|---|---|
| row group | 列群組 | 列群組（row group） |
| column chunk | 欄區塊 | 欄區塊（column chunk） |
| page | 頁 | 頁（page） |
| data page | 資料頁 | 資料頁（data page） |
| dictionary page | 字典頁 | 字典頁（dictionary page） |
| page header | 頁標頭 | 頁標頭（page header） |
| page type | 頁型別 | 頁型別（page type） |
| footer | footer | footer（檔尾） |
| page index、column index、offset index | 保留英文，不加註 | — |
| metadata | 中繼資料 | —（不要求加註） |
| schema | 結構描述 | 結構描述（schema） |

註：

- 「頁面」只用於網站的頁面（例如「發行頁面」「下載頁面」「實作狀態頁面」），**不**用來指 Parquet 的 page。
- 「中繼資料」是唯一的譯法，不使用「詮釋資料」「元資料」「後設資料」。
- 標題中已經帶有英文括號的（例如「資料頁大小（Data Page Size）」）保持原樣；標題不要求加註。
- 規格中作為名稱使用的 `Data Page V2`、`Data Page Header`、`Dictionary Page` 等（連結文字、表格的模組名稱、版面圖）
  是格式／結構體的名稱，保留英文原文。

## 層級

| 英文 | 譯法 | 首次出現時 |
|---|---|---|
| repetition level | 保留英文 | repetition level（重複層級） |
| definition level | 保留英文 | definition level（定義層級） |

## 位元組順序

| 英文 | 譯法 | 首次出現時 |
|---|---|---|
| little-endian | 小端序 | 小端序（little-endian） |
| big-endian | 大端序 | 大端序（big-endian） |

不使用「小端」「小端式」「大端式」「小尾序」等其他寫法。

## 保留英文

下列詞彙一律保留英文，不翻譯：

- **Bloom filter**（不譯為「光暈過濾器」或「布隆過濾器」。樂詞網的「光暈過濾器」把這個以人名命名的結構誤譯成了光暈）。
- Variant、shredding、Thrift、varint、zigzag、nonce、ALP，以及各 Delta 編碼的名稱。
- 列舉值與型別的識別字（例如 `BYTE_ARRAY`、`RLE_DICTIONARY`、`FileMetaData`）。
- 活動與出版品名稱（例如 Hadoop Summit 2014）。

## 括號與空白

- 括號使用全形（）；中文與英文、數字之間各留一個半形空白（例如「列群組 1」「Parquet 檔案」）。
- 已經用中文表達的詞，不要再把英文單獨掛在後面重複一次；每一頁只在首次出現時加註。
