---
title: "實作狀態"
linkTitle: "實作狀態"
weight: 8
---

本頁摘要了各個 Parquet 實作（implementation）所支援的功能。

*注意*：如果您發現資訊過時，歡迎提出 issue 或送出 pull request，協助我們提高本頁的準確度。

### 圖例 {#legend}
每個方格中的值代表：
* ✅：支援。若僅部分支援，會加上註腳。若有資料，會在提供該功能的版本上附上發行說明的連結。
* ❌：不支援
* (R)：僅支援讀取
* (W)：僅支援寫入
* （空白）：無資料

### 實作 {#implementations}
* [arrow](https://github.com/apache/arrow/tree/main/cpp/src/parquet) (C++)
* [parquet-java](https://github.com/apache/parquet-java) (Java)
* [arrow-go](https://github.com/apache/arrow-go/tree/main/parquet) (Go)
* [arrow-rs](https://github.com/apache/arrow-rs/blob/main/parquet/README.md) (Rust)
* [ClickHouse](https://github.com/ClickHouse/ClickHouse/tree/master/src/Processors/Formats/Impl/Parquet) (C++)
* [cudf](https://github.com/rapidsai/cudf) (cuDF C++)
* [hyparquet](https://github.com/hyparam/hyparquet) (JavaScript)
* [duckdb](https://github.com/duckdb/duckdb) (C++)
* [polars](https://github.com/pola-rs/polars) (Rust)
* [DataHaskell](https://github.com/DataHaskell/dataframe) (Haskell)
* [Hardwood](https://github.com/hardwood-hq/hardwood) (Java)

<!-- Data driven table, see /layouts/shortcodes -->
### 實體型別（Physical Types） {#physical-types}

實體型別由 [parquet.thrift 中的 `enum Type`](https://github.com/apache/parquet-format/blob/master/src/main/thrift/parquet.thrift#L32) 定義。

| 資料型別 | arrow | parquet-java | arrow-go | arrow-rs | ClickHouse | cudf | hyparquet | duckdb | polars | DataHaskell | Hardwood |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| BOOLEAN | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| INT32 | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| INT64 | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| INT96 [<sup>1</sup>](#note-physical-types-0) | ✅ | ✅ | ✅ | ✅ | (R) [(2)](#note-physical-types-1) | ✅ | (R) | (R) | (R) | (R) | (R) |
| FLOAT | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| DOUBLE | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| BYTE_ARRAY | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| FIXED_LEN_BYTE_ARRAY | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | (R) | (R) | ✅ |

**註腳：**

<span id="note-physical-types-0">(1)</span>&nbsp;此型別已棄用，但截至 2024 年，目前產生的 parquet 檔案中仍相當常見

<span id="note-physical-types-1">(2)</span>&nbsp;讀取為 DateTime64(9)；INT96 從不寫入。

### 邏輯型別（Logical Types） {#logical-types}

邏輯型別由 [parquet.thrift 中的 `union LogicalType`](https://github.com/apache/parquet-format/blob/master/src/main/thrift/parquet.thrift#L471) 定義，並在 [LogicalTypes.md](https://github.com/apache/parquet-format/blob/master/LogicalTypes.md) 中說明。

| 資料型別 | arrow | parquet-java | arrow-go | arrow-rs | ClickHouse | cudf | hyparquet | duckdb | polars | DataHaskell | Hardwood |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| STRING | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| ENUM | ❌ | ✅ | ✅ | ✅ [(1)](#note-logical-types-0) | ✅ [(2)](#note-logical-types-1) | (R) [(3)](#note-logical-types-2) | ✅ | ✅ | (R) | (R) [(3)](#note-logical-types-2) | ✅ |
| UUID | ❌ | ✅ | ✅ | ✅ [(1)](#note-logical-types-0) | ✅ | (R) [(1)](#note-logical-types-0) | ✅ | ✅ | (R) | ❌ | ✅ |
| 8、16、32、64 位元有號與無號 INT | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | (R) [(4)](#note-logical-types-3) | ✅ |
| DECIMAL (INT32) | ✅ | ✅ | ✅ | ✅ | (R) [(5)](#note-logical-types-4) | ✅ | ✅ | ✅ | (R) | (R) [(6)](#note-logical-types-5) | ✅ |
| DECIMAL (INT64) | ✅ | ✅ | ✅ | ✅ | (R) [(5)](#note-logical-types-4) | ✅ | ✅ | ✅ | (R) | (R) [(6)](#note-logical-types-5) | ✅ |
| DECIMAL (BYTE_ARRAY) | ✅ | ✅ | ✅ | ✅ | (R) [(5)](#note-logical-types-4) | ✅ | ✅ | (R) | (R) | ❌ | ✅ |
| DECIMAL (FIXED_LEN_BYTE_ARRAY) | ✅ | ✅ | ✅ | ✅ | ✅ [(7)](#note-logical-types-6) | ✅ | ✅ | ✅ | ✅ | ❌ | ✅ |
| FLOAT16 <span class="format-version">([2023](https://github.com/apache/parquet-format/releases/tag/apache-parquet-format-2.10.0))</span> | [✅](https://arrow.apache.org/release/15.0.0.html) | ✅ [(1)](#note-logical-types-0) | [✅](https://github.com/apache/arrow-go/releases/tag/v18.4.0) | [✅](https://github.com/apache/arrow-rs/releases/tag/49.0.0) | (R) [(8)](#note-logical-types-7) | (R) [(1)](#note-logical-types-0) | ✅ | [✅](https://github.com/duckdb/duckdb/releases/tag/v1.3.0) | ✅ | ❌ | ✅ |
| DATE | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | (R) [(9)](#note-logical-types-8) | ✅ |
| TIME (INT32) | ✅ | ✅ | ✅ | ✅ | (R) [(10)](#note-logical-types-9) | ✅ | ✅ | ✅ | (R) | (R) [(9)](#note-logical-types-8) | ✅ |
| TIME (INT64) | ✅ | ✅ | ✅ | ✅ | (R) [(10)](#note-logical-types-9) | ✅ | ✅ | ✅ | ✅ | (R) [(9)](#note-logical-types-8) | ✅ |
| TIMESTAMP (INT64) | ✅ | ✅ | ✅ | ✅ | ✅ [(11)](#note-logical-types-10) | ✅ | ✅ | ✅ | ✅ | ✅ [(12)](#note-logical-types-11) | ✅ |
| INTERVAL | ✅ | ✅ [(1)](#note-logical-types-0) | ✅ | ✅ | ❌ [(13)](#note-logical-types-12) | ❌ | ✅ | ✅ | (R) | ❌ | ✅ |
| JSON | [✅](https://arrow.apache.org/release/18.0.0.html) | ✅ [(1)](#note-logical-types-0) | ✅ | ✅ [(1)](#note-logical-types-0) | ✅ [(14)](#note-logical-types-13) | (R) [(15)](#note-logical-types-14) | ✅ | ✅ | ❌ | (R) [(15)](#note-logical-types-14) | ✅ |
| BSON | ❌ | ✅ [(1)](#note-logical-types-0) | ✅ | ✅ [(1)](#note-logical-types-0) | (R) [(16)](#note-logical-types-15) | ❌ | ❌ | ❌ | ❌ | ❌ | ✅ |
| [VARIANT](https://github.com/apache/parquet-format/blob/master/VariantEncoding.md) <span class="format-version">([2025](https://github.com/apache/parquet-format/releases/tag/apache-parquet-format-2.12.0))</span> |  | [✅](https://github.com/apache/parquet-java/releases/tag/apache-parquet-1.16.0) | [✅](https://github.com/apache/arrow-go/releases/tag/v18.4.0) | [✅](https://github.com/apache/arrow-rs/releases/tag/56.0.0) | [(R)](https://github.com/ClickHouse/ClickHouse/releases/tag/v26.10.2.103-stable) [(17)](#note-logical-types-16) | [(R)](https://github.com/NVIDIA/cudf/releases/tag/v26.06.00) [(18)](#note-logical-types-17) | [✅](https://github.com/hyparam/hyparquet/releases/tag/v1.24.0) | [✅](https://github.com/duckdb/duckdb/releases/tag/v1.4.0) | ❌ | ❌ | (R) [(19)](#note-logical-types-18) |
| [GEOMETRY](https://github.com/apache/parquet-format/blob/master/Geospatial.md#logical-types) <span class="format-version">([2025](https://github.com/apache/parquet-format/releases/tag/apache-parquet-format-2.11.0))</span> | [✅](https://arrow.apache.org/release/21.0.0.html) | [✅](https://github.com/apache/parquet-java/releases/tag/apache-parquet-1.16.0) | ❌ | [✅](https://github.com/apache/arrow-rs/releases/tag/57.0.0) | ❌ [(20)](#note-logical-types-19) | ❌ | [✅](https://github.com/hyparam/hyparquet/releases/tag/v1.19.0) | [✅](https://github.com/duckdb/duckdb/releases/tag/v1.4.0) | (R) | ❌ | ✅ [(21)](#note-logical-types-20) |
| [GEOGRAPHY](https://github.com/apache/parquet-format/blob/master/Geospatial.md#logical-types) <span class="format-version">([2025](https://github.com/apache/parquet-format/releases/tag/apache-parquet-format-2.11.0))</span> | [✅](https://arrow.apache.org/release/21.0.0.html) | [✅](https://github.com/apache/parquet-java/releases/tag/apache-parquet-1.16.0) | ❌ | [✅](https://github.com/apache/arrow-rs/releases/tag/57.0.0) | ❌ [(20)](#note-logical-types-19) | ❌ | [✅](https://github.com/hyparam/hyparquet/releases/tag/v1.19.0) | [✅](https://github.com/duckdb/duckdb/releases/tag/v1.4.0) | (R) | ❌ | ✅ [(21)](#note-logical-types-20) |
| FILE <span class="format-version">([2026](https://github.com/apache/parquet-format/releases/tag/apache-parquet-format-2.14.0))</span> | ❌ | ❌ | ❌ | [✅](https://github.com/apache/arrow-rs/releases/tag/60.0.0) | [✅](https://github.com/ClickHouse/ClickHouse/releases/tag/v26.10.2.103-stable) [(22)](#note-logical-types-21) | ❌ | [✅](https://github.com/hyparam/hyparquet/releases/tag/v1.32.0) | ❌ | ❌ | ❌ | ✅ |
| LIST | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | (R) | ✅ |
| MAP | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | (R) | ❌ | ✅ |
| UNKNOWN（永遠為 null） | ✅ | ✅ | ✅ | ✅ | (R) | ✅ | ✅ | ✅ | ✅ | ❌ | ✅ |

**註腳：**

<span id="note-logical-types-0">(1)</span>&nbsp;僅支援使用其標註的實體型別

<span id="note-logical-types-1">(2)</span>&nbsp;讀取為 String；ClickHouse 的 Enum8/Enum16 會寫為 ENUM。

<span id="note-logical-types-2">(3)</span>&nbsp;讀回時為一般字串；不會呈現 ENUM 標註。

<span id="note-logical-types-3">(4)</span>&nbsp;僅支援有號整數；無號標註會被讀取為相同寬度的有號值。

<span id="note-logical-types-4">(5)</span>&nbsp;Decimal 一律寫為 FIXED_LEN_BYTE_ARRAY。

<span id="note-logical-types-5">(6)</span>&nbsp;讀取時 Decimal 會轉換為 Double，因此超過 15 位數的精度會遺失。

<span id="note-logical-types-6">(7)</span>&nbsp;精度最高可達 76 位數。

<span id="note-logical-types-7">(8)</span>&nbsp;讀取為 Float32。

<span id="note-logical-types-8">(9)</span>&nbsp;以原始的 INT32/INT64 值呈現；不會套用 DATE/TIME 標註。

<span id="note-logical-types-9">(10)</span>&nbsp;讀取為 DateTime64；若明確要求，則讀取為 Time64；ClickHouse 的 Time/Time64 無法寫入。

<span id="note-logical-types-10">(11)</span>&nbsp;毫秒、微秒與奈秒。

<span id="note-logical-types-11">(12)</span>&nbsp;可讀取毫秒、微秒與奈秒；寫入器一律輸出微秒。

<span id="note-logical-types-12">(13)</span>&nbsp;讀取為原始的 FixedString(12) 位元組。

<span id="note-logical-types-13">(14)</span>&nbsp;預設讀取為 JSON 資料型別，或讀取為 String。

<span id="note-logical-types-14">(15)</span>&nbsp;讀回時為一般字串；不會呈現 JSON 標註。

<span id="note-logical-types-15">(16)</span>&nbsp;讀取為 String 欄位中的原始位元組。

<span id="note-logical-types-16">(17)</span>&nbsp;讀取為 Dynamic，若明確要求則讀取為 JSON；不支援 shredded variant。

<span id="note-logical-types-17">(18)</span>&nbsp;讀取為 metadata/value 位元組清單，並呈現 shredded 的有型別子項目；實驗性的擷取僅支援未 shredded 的值。

<span id="note-logical-types-18">(19)</span>&nbsp;未 shredded 與已 shredded 的 variant 皆可讀取。

<span id="note-logical-types-19">(20)</span>&nbsp;改為支援 GeoParquet（"geo" 鍵值中繼資料）；可讀取 WKB 與 WKT，寫入為 WKB。

<span id="note-logical-types-20">(21)</span>&nbsp;讀取地理空間統計資料，但不寫入。

<span id="note-logical-types-21">(22)</span>&nbsp;讀取為具名的 Tuple；當 output_format_parquet_write_file_logical_type = 1 時，會從帶有 FILE 欄位名稱的 Tuple 寫入。

### 編碼（Encodings） {#encodings}

編碼由 [parquet.thrift 中的 `enum Encoding`](https://github.com/apache/parquet-format/blob/master/src/main/thrift/parquet.thrift#L566) 定義，並在 [Encodings.md](https://github.com/apache/parquet-format/blob/master/Encodings.md) 中說明。

| 編碼 | arrow | parquet-java | arrow-go | arrow-rs | ClickHouse | cudf | hyparquet | duckdb | polars | DataHaskell | Hardwood |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| PLAIN | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| PLAIN_DICTIONARY | ✅ | ✅ | ✅ | ✅ | (R) | ✅ | ✅ | (R) | (R) | (R) | (R) |
| RLE_DICTIONARY | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | (R) | ✅ |
| RLE | ✅ | ✅ | ✅ | ✅ | ✅ [(1)](#note-encodings-0) | ✅ | ✅ | ✅ | (R) | ✅ [(2)](#note-encodings-1) | ✅ [(1)](#note-encodings-0) |
| BIT_PACKED（已棄用） | ✅ | ✅ | ✅ | ❌ [(3)](#note-encodings-2) | ❌ | (R) | ✅ | ❌ | ❌ | ❌ | (R) |
| DELTA_BINARY_PACKED | ✅ | ✅ | ✅ | ✅ | (R) | ✅ | ✅ | [✅](https://github.com/duckdb/duckdb/releases/tag/v1.2.0) | (R) | ❌ | ✅ |
| DELTA_LENGTH_BYTE_ARRAY | ✅ | ✅ | ✅ | ✅ | (R) | ✅ | ✅ | ✅ | (R) | ❌ | ✅ |
| DELTA_BYTE_ARRAY | ✅ | ✅ | ✅ | ✅ | (R) | ✅ | ✅ | ✅ | (R) | ❌ | ✅ |
| BYTE_STREAM_SPLIT <span class="format-version">([2020](https://github.com/apache/parquet-format/releases/tag/apache-parquet-format-2.8.0))</span> | [✅](https://arrow.apache.org/release/16.0.0.html) | ✅ | [✅](https://arrow.apache.org/release/18.0.0.html) | [✅](https://github.com/apache/arrow-rs/releases/tag/52.2.0) | (R) | ✅ | ✅ | ✅ | (R) | ❌ | ✅ |
| ALP <span class="format-version">([2026](https://github.com/apache/parquet-format/releases/tag/apache-parquet-format-2.14.0))</span> | ❌ | ❌ | ❌ | [✅](https://github.com/apache/arrow-rs/releases/tag/60.0.0) | ❌ | ❌ | [✅](https://github.com/hyparam/hyparquet/releases/tag/v1.32.0) | ❌ | ❌ | ❌ | ✅ |
| [BYTE_STREAM_SPLIT（額外型別）](https://github.com/apache/parquet-format/commit/e517ac4dbe08d518eb5c2e58576d4c711973db94) <span class="format-version">([2024](https://github.com/apache/parquet-format/releases/tag/apache-parquet-format-2.11.0))</span> | [✅](https://arrow.apache.org/release/16.0.0.html) | ✅ | [✅](https://arrow.apache.org/release/18.0.0.html) | [✅](https://github.com/apache/arrow-rs/releases/tag/53.0.0) | (R) | [✅](https://github.com/NVIDIA/cudf/releases/tag/v24.06.00) | ✅ | ❌ | ❌ | ❌ | ✅ |

**註腳：**

<span id="note-encodings-0">(1)</span>&nbsp;僅為 repetition level（重複層級）與 definition level（定義層級）寫入；RLE 編碼的 BOOLEAN 值可讀取。

<span id="note-encodings-1">(2)</span>&nbsp;用於 repetition level 與 definition level。

<span id="note-encodings-2">(3)</span>&nbsp;部分支援讀取，但僅限位元寬度為 0 的層級資料。

### 壓縮編解碼器（Compression Codecs） {#compressions}

壓縮方式由 [parquet.thrift 中的 `enum CompressionCodec`](https://github.com/apache/parquet-format/blob/master/src/main/thrift/parquet.thrift#L642) 定義，並在 [Compression.md](https://github.com/apache/parquet-format/blob/master/Compression.md) 中說明。

| 壓縮方式 | arrow | parquet-java | arrow-go | arrow-rs | ClickHouse | cudf | hyparquet | duckdb | polars | DataHaskell | Hardwood |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| UNCOMPRESSED | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| BROTLI | ✅ | ✅ | ✅ | ✅ | ✅ | (R) | (R) | ✅ | ✅ | ❌ | ✅ |
| GZIP | ✅ | ✅ | ✅ | ✅ | ✅ | [✅](https://github.com/NVIDIA/cudf/releases/tag/v26.10.00) | (R) | ✅ | ✅ | (R) | ✅ |
| LZ4（已棄用） | ✅ | ❌ | ❌ | ✅ | (R) [(1)](#note-compressions-0) | ❌ | (R) | ❌ | ❌ | ❌ | (R) [(2)](#note-compressions-1) |
| LZ4_RAW | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | (R) | ✅ | ✅ | ❌ | ✅ |
| LZO | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ | (R) | ❌ | ❌ |
| SNAPPY | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| ZSTD | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | (R) | ✅ | ✅ | (R) | ✅ |

**註腳：**

<span id="note-compressions-0">(1)</span>&nbsp;同時可讀取 Hadoop 封裝格式與原始的 LZ4 區塊；寫入則改用 LZ4_RAW。

<span id="note-compressions-1">(2)</span>&nbsp;同時可讀取 Hadoop 封裝格式與原始的 LZ4 區塊。

### 其他格式層級功能 {#format-features}

| 功能 | arrow | parquet-java | arrow-go | arrow-rs | ClickHouse | cudf | hyparquet | duckdb | polars | DataHaskell | Hardwood |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| [基於 xxHash 的 bloom filter](https://github.com/apache/parquet-format/blob/master/BloomFilter.md) <span class="format-version">([2019](https://github.com/apache/parquet-format/releases/tag/apache-parquet-format-2.7.0))</span> | [✅](https://arrow.apache.org/release/15.0.0.html) | ✅ | [✅](https://github.com/apache/arrow-go/releases/tag/v18.3.0) | ✅ | ✅ | [(R)](https://github.com/NVIDIA/cudf/releases/tag/v25.06.00) | ✅ | ✅ | ❌ | ❌ | ✅ |
| Bloom filter 長度 [<sup>1</sup>](#note-format-features-0) | [✅](https://arrow.apache.org/release/15.0.0.html) | ✅ | [✅](https://github.com/apache/arrow-go/releases/tag/v18.3.0) | ✅ | ✅ | (R) | ✅ | ✅ | ❌ | ❌ | ✅ |
| 統計資料 min_value、max_value | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ❌ | ✅ |
| [Page index](https://github.com/apache/parquet-format/blob/master/PageIndex.md) <span class="format-version">([2018](https://github.com/apache/parquet-format/releases/tag/apache-parquet-format-2.4.0))</span> | [✅](https://arrow.apache.org/release/20.0.0.html) | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | (R) | (R) | ❌ | ✅ |
| Page CRC32 核對和 | [✅](https://arrow.apache.org/release/15.0.0.html) | ✅ | ❌ | ✅ | ✅ | ❌ | ❌ | (R) | (R) | ❌ | ✅ |
| [Modular encryption](https://github.com/apache/parquet-format/blob/master/Encryption.md) <span class="format-version">([2019](https://github.com/apache/parquet-format/releases/tag/apache-parquet-format-2.7.0))</span> | ✅ | ✅ | ✅ | [✅](https://github.com/apache/arrow-rs/releases/tag/55.0.0)<sup>[R](https://github.com/apache/arrow-rs/releases/tag/54.3.0)</sup> | ❌ | ❌ | ❌ | ✅ [(2)](#note-format-features-1) | ❌ | ❌ | ❌ |
| 大小統計資料 <span class="format-version">([2023](https://github.com/apache/parquet-format/releases/tag/apache-parquet-format-2.10.0))</span> [<sup>3</sup>](#note-format-features-2) | [✅](https://arrow.apache.org/release/19.0.0.html) | ✅ | (R) | ✅ | ✅ | ✅ | (R) | (R) | (R) | ❌ | ✅ |
| 資料頁（data page） V2 [<sup>4</sup>](#note-format-features-3) | ✅ | ✅ | ✅ | ✅ | (R) | ✅ | ✅ | ✅ | (R) | (R) | ✅ |

**註腳：**

<span id="note-format-features-0">(1)</span>&nbsp;位於 parquet.thrift：ColumnMetaData->bloom_filter_length

<span id="note-format-features-1">(2)</span>&nbsp;部分支援

<span id="note-format-features-2">(3)</span>&nbsp;位於 parquet.thrift：ColumnMetaData->size_statistics

<span id="note-format-features-3">(4)</span>&nbsp;位於 parquet.thrift：DataPageHeaderV2

### 高階資料 API 的 Parquet 功能用法 {#api-features}

| 功能 | arrow | parquet-java | arrow-go | arrow-rs | ClickHouse | cudf | hyparquet | duckdb | polars | DataHaskell | Hardwood |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Parquet 摘要檔案 [<sup>1</sup>](#note-api-features-0) | ✅ | ✅ | ❌ | ❌ | ❌ | (W) | ❌ | ❌ | ❌ | ❌ | ❌ |
| 列群組（row group）「Sorting column」中繼資料 [<sup>2</sup>](#note-api-features-1) | ✅ | ❌ | ✅ | ✅ | ❌ | (W) | ❌ | (R) | (R) | ❌ | (W) |
| 使用統計資料進行列群組 pruning | ❌ | ✅ | ✅ [(3)](#note-api-features-2) | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ❌ | ✅ |
| 使用 bloom filter 進行列群組 pruning | ❌ | ✅ | ✅ [(3)](#note-api-features-2) | ✅ | ✅ | [✅](https://github.com/NVIDIA/cudf/releases/tag/v25.06.00) | [✅](https://github.com/hyparam/hyparquet/releases/tag/v1.26.0) | ✅ | ❌ | ❌ | ✅ |
| 使用字典頁（dictionary page）進行列群組 pruning [<sup>4</sup>](#note-api-features-3) |  | ✅ |  |  |  | [✅](https://github.com/NVIDIA/cudf/releases/tag/v25.12.00) [(5)](#note-api-features-4) |  |  |  |  | ✅ |
| 僅讀取指定欄位 | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| 使用統計資料進行 Page pruning | ❌ | ✅ | ✅ [(3)](#note-api-features-2) | ✅ | ✅ | [✅](https://github.com/NVIDIA/cudf/releases/tag/v25.08.00) [(5)](#note-api-features-4) | ✅ | ❌ | ❌ | ❌ | ✅ |
| 使用 row survival mask 進行 Page pruning [<sup>6</sup>](#note-api-features-5) |  | ✅ |  | ✅ |  | [✅](https://github.com/NVIDIA/cudf/releases/tag/v25.08.00) [(5)](#note-api-features-4) |  |  | ✅ [(7)](#note-api-features-6) |  | ✅ [(8)](#note-api-features-7) |
| 選擇性頁（page）讀取 [<sup>9</sup>](#note-api-features-8) |  | ✅ |  | ✅ |  | ✅ [(5)](#note-api-features-4) |  |  |  |  | ✅ |
| Late Materialization [<sup>10</sup>](#note-api-features-9) |  |  |  | ✅ |  | [✅](https://github.com/NVIDIA/cudf/releases/tag/v25.08.00) [(5)](#note-api-features-4) |  | ✅ | ✅ [(7)](#note-api-features-6) |  | ❌ |
| 由呼叫端驅動的 parquet 掃描 [<sup>11</sup>](#note-api-features-10) |  |  |  | ✅ |  | [✅](https://github.com/NVIDIA/cudf/releases/tag/v25.08.00) [(5)](#note-api-features-4) |  |  |  |  | ❌ |

**註腳：**

<span id="note-api-features-0">(1)</span>&nbsp;名為 _metadata 的檔案，會彙整多個 parquet 檔案的 footer（檔尾）。

<span id="note-api-features-1">(2)</span>&nbsp;位於 parquet.thrift：RowGroup->sorting_columns

<span id="note-api-features-2">(3)</span>&nbsp;部分支援

<span id="note-api-features-3">(4)</span>&nbsp;當欄位字典證明謂詞不可能符合時，略過該列群組。

<span id="note-api-features-4">(5)</span>&nbsp;由實驗性的 [cuDF Hybrid Scan API](https://docs.nvidia.com/cudf/latest/libcudf/api_docs/io_readers/#_CPPv4N4cudf2io7parquet12experimental18hybrid_scan_readerE)（[多檔案版本](https://docs.nvidia.com/cudf/latest/libcudf/api_docs/io_readers/#_CPPv4N4cudf2io7parquet12experimental21hybrid_scan_multifileE)）提供。

<span id="note-api-features-5">(6)</span>&nbsp;僅解壓縮並解碼至少包含一個存活列的頁。row survival mask 可能來自謂詞評估，或由呼叫端提供，例如由 Iceberg／Delta 的刪除向量（deletion vectors）衍生而來。

<span id="note-api-features-6">(7)</span>&nbsp;需搭配 `parallel="prefiltered"` 才支援。

<span id="note-api-features-7">(8)</span>&nbsp;遮罩來自 page index 統計資料；不接受呼叫端提供的遮罩。

<span id="note-api-features-8">(9)</span>&nbsp;僅擷取、解壓縮並解碼由 [(6)](implementationstatus.md#note-api-features-5) 中的機制所決定的必要頁。所選欄區塊（column chunk）需要 [OffsetIndex](https://parquet.apache.org/docs/file-format/pageindex/)。

<span id="note-api-features-9">(10)</span>&nbsp;先評估謂詞欄位，再以產生的列遮罩略過不需要的 payload 頁，並且只具體化存活的列。詳情請參閱 [Arrow 部落格](https://arrow.apache.org/blog/2025/12/11/parquet-late-materialization-deep-dive/)。

<span id="note-api-features-10">(11)</span>&nbsp;進階 API，讓呼叫端能修剪列群組與頁，並利用已取得的緩衝區排程 I/O 與計算工作（單次掃描，或 [late materialization](implementationstatus.md#note-api-features-8)）。詳情請參閱 [cuDF Hybrid Scan API](https://docs.nvidia.com/cudf/latest/libcudf/api_docs/io_readers/#_CPPv4N4cudf2io7parquet12experimental18hybrid_scan_readerE) 與 [Arrow push decoder](https://arrow.apache.org/rust/parquet/arrow/push_decoder/struct.ParquetPushDecoder.html)。

### 各年度讀取支援的最低版本 {#read-support-by-year}

此表列出讀取各年度所引入功能之 Parquet 檔案所需的最低引擎版本。僅包含壓縮、編碼、實體型別與邏輯型別。未指定格式版本的功能，假定其加入時間早於 2023 年。

**注意：** 本資料最初蒐集於 2025 年 12 月，且並未全部回填。各引擎較舊的版本很可能已支援讀取 2023 年及之前的所有功能。歡迎志願者有空時，為各版本補充更細緻的資訊。一般而言，2025 年及之後的版本資訊預期是準確的。

**注意：** 本表排除下列功能：ENUM、UUID、INTERVAL、JSON、BSON、BIT_PACKED（已棄用）、LZ4（已棄用）、LZO。

| 引擎 | 2023 年（含）以前的功能 | 2024 年功能 | 2025 年功能 | 2026 年功能 |
| --- | --- | --- | --- | --- |
| Apache Arrow C++ | [18.0.0](https://arrow.apache.org/release/18.0.0.html)<br><small>(2024-10-28)</small> | [18.0.0](https://arrow.apache.org/release/18.0.0.html)<br><small>(2024-10-28)</small> | <span class="status-none" title="缺少：VARIANT">❌</span> | <span class="status-none" title="缺少：VARIANT, FILE, ALP">❌</span> |
| Parquet Java | [1.14.1](https://github.com/apache/parquet-java/releases/tag/apache-parquet-1.14.1)<br><small>(2024-07-16)</small> | [1.14.1](https://github.com/apache/parquet-java/releases/tag/apache-parquet-1.14.1)<br><small>(2024-07-16)</small> | [1.16.0](https://github.com/apache/parquet-java/releases/tag/apache-parquet-1.16.0)<br><small>(2025-09-03)</small> | <span class="status-none" title="缺少：FILE, ALP">❌</span> |
| Apache Arrow Go | [18.4.0](https://github.com/apache/arrow-go/releases/tag/v18.4.0)<br><small>(2025-07-21)</small> | [18.4.0](https://github.com/apache/arrow-go/releases/tag/v18.4.0)<br><small>(2025-07-21)</small> | <span class="status-none" title="缺少：GEOMETRY, GEOGRAPHY">❌</span> | <span class="status-none" title="缺少：GEOMETRY, GEOGRAPHY, FILE, ALP">❌</span> |
| Apache Arrow Rust | [52.2.0](https://github.com/apache/arrow-rs/releases/tag/52.2.0)<br><small>(2024-07-28)</small> | [53.0.0](https://github.com/apache/arrow-rs/releases/tag/53.0.0)<br><small>(2024-08-31)</small> | [57.0.0](https://github.com/apache/arrow-rs/releases/tag/57.0.0)<br><small>(2025-10-19)</small> | [60.0.0](https://github.com/apache/arrow-rs/releases/tag/60.0.0)<br><small>(2026-09-15)</small> |
| ClickHouse | [26.9](https://github.com/ClickHouse/ClickHouse/releases/tag/v26.9.1.1629-stable)<br><small>(2026-09-21)</small> | [26.9](https://github.com/ClickHouse/ClickHouse/releases/tag/v26.9.1.1629-stable)<br><small>(2026-09-21)</small> | <span class="status-none" title="缺少：GEOMETRY, GEOGRAPHY">❌</span> | <span class="status-none" title="缺少：GEOMETRY, GEOGRAPHY, ALP">❌</span> |
| cuDF | [25.12.00](https://github.com/NVIDIA/cudf/releases/tag/v25.12.00)<br><small>(2025-12-10)</small> | [25.12.00](https://github.com/NVIDIA/cudf/releases/tag/v25.12.00)<br><small>(2025-12-10)</small> | <span class="status-none" title="缺少：GEOMETRY, GEOGRAPHY">❌</span> | <span class="status-none" title="缺少：GEOMETRY, GEOGRAPHY, FILE, ALP">❌</span> |
| Hyparquet | [1.0.0](https://github.com/hyparam/hyparquet/releases/tag/v1.0.0)<br><small>(2024-06-23)</small> | [1.0.0](https://github.com/hyparam/hyparquet/releases/tag/v1.0.0)<br><small>(2024-06-23)</small> | [1.24.0](https://github.com/hyparam/hyparquet/releases/tag/v1.24.0)<br><small>(2026-01-09)</small> | [1.32.0](https://github.com/hyparam/hyparquet/releases/tag/v1.32.0)<br><small>(2026-10-28)</small> |
| DuckDB | [1.4.0](https://github.com/duckdb/duckdb/releases/tag/v1.4.0)<br><small>(2025-09-16)</small> | <span class="status-none" title="缺少：BYTE_STREAM_SPLIT (Additional Types)">❌</span> | <span class="status-none" title="缺少：BYTE_STREAM_SPLIT (Additional Types)">❌</span> | <span class="status-none" title="缺少：BYTE_STREAM_SPLIT (Additional Types), FILE, ALP">❌</span> |
| Polars | [1.37.0](https://github.com/pola-rs/polars/releases/tag/py-1.37.0)<br><small>(2026-01-10)</small> | <span class="status-none" title="缺少：BYTE_STREAM_SPLIT (Additional Types)">❌</span> | <span class="status-none" title="缺少：BYTE_STREAM_SPLIT (Additional Types), VARIANT">❌</span> | <span class="status-none" title="缺少：BYTE_STREAM_SPLIT (Additional Types), VARIANT, FILE, ALP">❌</span> |
| DataHaskell | <span class="status-none" title="缺少：DECIMAL (BYTE_ARRAY), DECIMAL (FIXED_LEN_BYTE_ARRAY), FLOAT16, MAP, UNKNOWN (always null), DELTA_BINARY_PACKED, DELTA_LENGTH_BYTE_ARRAY, DELTA_BYTE_ARRAY, BYTE_STREAM_SPLIT, BROTLI, LZ4_RAW">❌</span> | <span class="status-none" title="缺少：DECIMAL (BYTE_ARRAY), DECIMAL (FIXED_LEN_BYTE_ARRAY), FLOAT16, MAP, UNKNOWN (always null), DELTA_BINARY_PACKED, DELTA_LENGTH_BYTE_ARRAY, DELTA_BYTE_ARRAY, BYTE_STREAM_SPLIT, BROTLI, LZ4_RAW, BYTE_STREAM_SPLIT (Additional Types)">❌</span> | <span class="status-none" title="缺少：DECIMAL (BYTE_ARRAY), DECIMAL (FIXED_LEN_BYTE_ARRAY), FLOAT16, MAP, UNKNOWN (always null), DELTA_BINARY_PACKED, DELTA_LENGTH_BYTE_ARRAY, DELTA_BYTE_ARRAY, BYTE_STREAM_SPLIT, BROTLI, LZ4_RAW, BYTE_STREAM_SPLIT (Additional Types), VARIANT, GEOMETRY, GEOGRAPHY">❌</span> | <span class="status-none" title="缺少：DECIMAL (BYTE_ARRAY), DECIMAL (FIXED_LEN_BYTE_ARRAY), FLOAT16, MAP, UNKNOWN (always null), DELTA_BINARY_PACKED, DELTA_LENGTH_BYTE_ARRAY, DELTA_BYTE_ARRAY, BYTE_STREAM_SPLIT, BROTLI, LZ4_RAW, BYTE_STREAM_SPLIT (Additional Types), VARIANT, GEOMETRY, GEOGRAPHY, FILE, ALP">❌</span> |
| Hardwood | [1.1.0.CR1](https://github.com/hardwood-hq/hardwood/releases/tag/v1.1.0.CR1)<br><small>(2026-11-24)</small> | [1.1.0.CR1](https://github.com/hardwood-hq/hardwood/releases/tag/v1.1.0.CR1)<br><small>(2026-11-24)</small> | [1.1.0.CR1](https://github.com/hardwood-hq/hardwood/releases/tag/v1.1.0.CR1)<br><small>(2026-11-24)</small> | [1.1.0.CR1](https://github.com/hardwood-hq/hardwood/releases/tag/v1.1.0.CR1)<br><small>(2026-11-24)</small> |
