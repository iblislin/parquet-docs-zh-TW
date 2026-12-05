---
title: "Implementation status"
linkTitle: "Implementation status"
weight: 8
---

This page summarizes the features supported by different Parquet
implementations.

*Note*: If you find out of date information, please help us improve the accuracy
of this page by opening an issue or submitting a pull request.

### Legend {#legend}
The value in each box means:
* ✅: supported. Footnote added when support is partial. When data is available, links to release notes are provided on the implementing version.
* ❌: not supported
* (R): only read support
* (W): only write support
* (blank): no data

### Implementations {#implementations}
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
### Physical types {#physical-types}

Physical types are defined by the [`enum Type` in parquet.thrift](https://github.com/apache/parquet-format/blob/master/src/main/thrift/parquet.thrift#L32)

| Data Type | arrow | parquet-java | arrow-go | arrow-rs | ClickHouse | cudf | hyparquet | duckdb | polars | DataHaskell | Hardwood |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| BOOLEAN | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| INT32 | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| INT64 | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| INT96 [<sup>1</sup>](#note-physical-types-0) | ✅ | ✅ | ✅ | ✅ | (R) [(2)](#note-physical-types-1) | ✅ | (R) | (R) | (R) | (R) | (R) |
| FLOAT | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| DOUBLE | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| BYTE_ARRAY | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| FIXED_LEN_BYTE_ARRAY | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | (R) | (R) | ✅ |

**Notes:**

<span id="note-physical-types-0">(1)</span>&nbsp;This type is deprecated, but as of 2024 it's common in currently produced parquet files

<span id="note-physical-types-1">(2)</span>&nbsp;Read as DateTime64(9); INT96 is never written.

### Logical types {#logical-types}

Logical types are defined by the [`union LogicalType` in parquet.thrift](https://github.com/apache/parquet-format/blob/master/src/main/thrift/parquet.thrift#L471) and described in [LogicalTypes.md](https://github.com/apache/parquet-format/blob/master/LogicalTypes.md)

| Data Type | arrow | parquet-java | arrow-go | arrow-rs | ClickHouse | cudf | hyparquet | duckdb | polars | DataHaskell | Hardwood |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| STRING | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| ENUM | ❌ | ✅ | ✅ | ✅ [(1)](#note-logical-types-0) | ✅ [(2)](#note-logical-types-1) | (R) [(3)](#note-logical-types-2) | ✅ | ✅ | (R) | (R) [(3)](#note-logical-types-2) | ✅ |
| UUID | ❌ | ✅ | ✅ | ✅ [(1)](#note-logical-types-0) | ✅ | (R) [(1)](#note-logical-types-0) | ✅ | ✅ | (R) | ❌ | ✅ |
| 8, 16, 32, 64 bit signed and unsigned INT | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | (R) [(4)](#note-logical-types-3) | ✅ |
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
| UNKNOWN (always null) | ✅ | ✅ | ✅ | ✅ | (R) | ✅ | ✅ | ✅ | ✅ | ❌ | ✅ |

**Notes:**

<span id="note-logical-types-0">(1)</span>&nbsp;Only supported to use its annotated physical type

<span id="note-logical-types-1">(2)</span>&nbsp;Read as String; ClickHouse Enum8/Enum16 are written as ENUM.

<span id="note-logical-types-2">(3)</span>&nbsp;Read back as a plain string; the ENUM annotation is not surfaced.

<span id="note-logical-types-3">(4)</span>&nbsp;Signed integers only; unsigned annotations are read as signed values of the same width.

<span id="note-logical-types-4">(5)</span>&nbsp;Decimals are always written as FIXED_LEN_BYTE_ARRAY.

<span id="note-logical-types-5">(6)</span>&nbsp;Decimals are converted to Double on read, so precision above 15 digits is lost.

<span id="note-logical-types-6">(7)</span>&nbsp;Precision up to 76 digits.

<span id="note-logical-types-7">(8)</span>&nbsp;Read as Float32.

<span id="note-logical-types-8">(9)</span>&nbsp;Surfaced as the raw INT32/INT64 value; the DATE/TIME annotation is not applied.

<span id="note-logical-types-9">(10)</span>&nbsp;Read as DateTime64, or as Time64 when requested explicitly; ClickHouse Time/Time64 cannot be written.

<span id="note-logical-types-10">(11)</span>&nbsp;Milliseconds, microseconds and nanoseconds.

<span id="note-logical-types-11">(12)</span>&nbsp;Milliseconds, microseconds and nanoseconds are read; the writer always emits microseconds.

<span id="note-logical-types-12">(13)</span>&nbsp;Read as raw FixedString(12) bytes.

<span id="note-logical-types-13">(14)</span>&nbsp;Read as the JSON data type by default, or as String.

<span id="note-logical-types-14">(15)</span>&nbsp;Read back as a plain string; the JSON annotation is not surfaced.

<span id="note-logical-types-15">(16)</span>&nbsp;Read as raw bytes in a String column.

<span id="note-logical-types-16">(17)</span>&nbsp;Read as Dynamic, or as JSON when requested explicitly; shredded variants are not supported.

<span id="note-logical-types-17">(18)</span>&nbsp;Read as metadata/value byte lists with shredded typed children exposed; experimental extraction supports unshredded values only.

<span id="note-logical-types-18">(19)</span>&nbsp;Both unshredded and shredded variants are read.

<span id="note-logical-types-19">(20)</span>&nbsp;GeoParquet ("geo" key-value metadata) is supported instead; WKB and WKT are read, WKB is written.

<span id="note-logical-types-20">(21)</span>&nbsp;Geospatial statistics are read, not written.

<span id="note-logical-types-21">(22)</span>&nbsp;Read as a named Tuple; written from a Tuple with the FILE field names with output_format_parquet_write_file_logical_type = 1.

### Encodings {#encodings}

Encodings are defined by the [`enum Encoding` in parquet.thrift](https://github.com/apache/parquet-format/blob/master/src/main/thrift/parquet.thrift#L566) and described in [Encodings.md](https://github.com/apache/parquet-format/blob/master/Encodings.md)

| Encoding | arrow | parquet-java | arrow-go | arrow-rs | ClickHouse | cudf | hyparquet | duckdb | polars | DataHaskell | Hardwood |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| PLAIN | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| PLAIN_DICTIONARY | ✅ | ✅ | ✅ | ✅ | (R) | ✅ | ✅ | (R) | (R) | (R) | (R) |
| RLE_DICTIONARY | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | (R) | ✅ |
| RLE | ✅ | ✅ | ✅ | ✅ | ✅ [(1)](#note-encodings-0) | ✅ | ✅ | ✅ | (R) | ✅ [(2)](#note-encodings-1) | ✅ [(1)](#note-encodings-0) |
| BIT_PACKED (deprecated) | ✅ | ✅ | ✅ | ❌ [(3)](#note-encodings-2) | ❌ | (R) | ✅ | ❌ | ❌ | ❌ | (R) |
| DELTA_BINARY_PACKED | ✅ | ✅ | ✅ | ✅ | (R) | ✅ | ✅ | [✅](https://github.com/duckdb/duckdb/releases/tag/v1.2.0) | (R) | ❌ | ✅ |
| DELTA_LENGTH_BYTE_ARRAY | ✅ | ✅ | ✅ | ✅ | (R) | ✅ | ✅ | ✅ | (R) | ❌ | ✅ |
| DELTA_BYTE_ARRAY | ✅ | ✅ | ✅ | ✅ | (R) | ✅ | ✅ | ✅ | (R) | ❌ | ✅ |
| BYTE_STREAM_SPLIT <span class="format-version">([2020](https://github.com/apache/parquet-format/releases/tag/apache-parquet-format-2.8.0))</span> | [✅](https://arrow.apache.org/release/16.0.0.html) | ✅ | [✅](https://arrow.apache.org/release/18.0.0.html) | [✅](https://github.com/apache/arrow-rs/releases/tag/52.2.0) | (R) | ✅ | ✅ | ✅ | (R) | ❌ | ✅ |
| ALP <span class="format-version">([2026](https://github.com/apache/parquet-format/releases/tag/apache-parquet-format-2.14.0))</span> | ❌ | ❌ | ❌ | [✅](https://github.com/apache/arrow-rs/releases/tag/60.0.0) | ❌ | ❌ | [✅](https://github.com/hyparam/hyparquet/releases/tag/v1.32.0) | ❌ | ❌ | ❌ | ✅ |
| [BYTE_STREAM_SPLIT (Additional Types)](https://github.com/apache/parquet-format/commit/e517ac4dbe08d518eb5c2e58576d4c711973db94) <span class="format-version">([2024](https://github.com/apache/parquet-format/releases/tag/apache-parquet-format-2.11.0))</span> | [✅](https://arrow.apache.org/release/16.0.0.html) | ✅ | [✅](https://arrow.apache.org/release/18.0.0.html) | [✅](https://github.com/apache/arrow-rs/releases/tag/53.0.0) | (R) | [✅](https://github.com/NVIDIA/cudf/releases/tag/v24.06.00) | ✅ | ❌ | ❌ | ❌ | ✅ |

**Notes:**

<span id="note-encodings-0">(1)</span>&nbsp;Written only for repetition and definition levels; RLE-encoded BOOLEAN values are read.

<span id="note-encodings-1">(2)</span>&nbsp;Used for repetition and definition levels.

<span id="note-encodings-2">(3)</span>&nbsp;Partial read support, but only in the case of level data with a bitwidth of 0

### Compression Codecs {#compressions}

Compressions are defined by the [`enum CompressionCodec` in parquet.thrift](https://github.com/apache/parquet-format/blob/master/src/main/thrift/parquet.thrift#L642) and described in [Compression.md](https://github.com/apache/parquet-format/blob/master/Compression.md)

| Compression | arrow | parquet-java | arrow-go | arrow-rs | ClickHouse | cudf | hyparquet | duckdb | polars | DataHaskell | Hardwood |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| UNCOMPRESSED | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| BROTLI | ✅ | ✅ | ✅ | ✅ | ✅ | (R) | (R) | ✅ | ✅ | ❌ | ✅ |
| GZIP | ✅ | ✅ | ✅ | ✅ | ✅ | [✅](https://github.com/NVIDIA/cudf/releases/tag/v26.10.00) | (R) | ✅ | ✅ | (R) | ✅ |
| LZ4 (deprecated) | ✅ | ❌ | ❌ | ✅ | (R) [(1)](#note-compressions-0) | ❌ | (R) | ❌ | ❌ | ❌ | (R) [(2)](#note-compressions-1) |
| LZ4_RAW | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | (R) | ✅ | ✅ | ❌ | ✅ |
| LZO | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ | (R) | ❌ | ❌ |
| SNAPPY | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| ZSTD | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | (R) | ✅ | ✅ | (R) | ✅ |

**Notes:**

<span id="note-compressions-0">(1)</span>&nbsp;Both Hadoop-framed and raw LZ4 blocks are read; LZ4_RAW is written instead.

<span id="note-compressions-1">(2)</span>&nbsp;Both Hadoop-framed and raw LZ4 blocks are read.

### Other format level features {#format-features}

| Feature | arrow | parquet-java | arrow-go | arrow-rs | ClickHouse | cudf | hyparquet | duckdb | polars | DataHaskell | Hardwood |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| [xxHash-based bloom filters](https://github.com/apache/parquet-format/blob/master/BloomFilter.md) <span class="format-version">([2019](https://github.com/apache/parquet-format/releases/tag/apache-parquet-format-2.7.0))</span> | [✅](https://arrow.apache.org/release/15.0.0.html) | ✅ | [✅](https://github.com/apache/arrow-go/releases/tag/v18.3.0) | ✅ | ✅ | [(R)](https://github.com/NVIDIA/cudf/releases/tag/v25.06.00) | ✅ | ✅ | ❌ | ❌ | ✅ |
| Bloom filter length [<sup>1</sup>](#note-format-features-0) | [✅](https://arrow.apache.org/release/15.0.0.html) | ✅ | [✅](https://github.com/apache/arrow-go/releases/tag/v18.3.0) | ✅ | ✅ | (R) | ✅ | ✅ | ❌ | ❌ | ✅ |
| Statistics min_value, max_value | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ❌ | ✅ |
| [Page index](https://github.com/apache/parquet-format/blob/master/PageIndex.md) <span class="format-version">([2018](https://github.com/apache/parquet-format/releases/tag/apache-parquet-format-2.4.0))</span> | [✅](https://arrow.apache.org/release/20.0.0.html) | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | (R) | (R) | ❌ | ✅ |
| Page CRC32 checksum | [✅](https://arrow.apache.org/release/15.0.0.html) | ✅ | ❌ | ✅ | ✅ | ❌ | ❌ | (R) | (R) | ❌ | ✅ |
| [Modular encryption](https://github.com/apache/parquet-format/blob/master/Encryption.md) <span class="format-version">([2019](https://github.com/apache/parquet-format/releases/tag/apache-parquet-format-2.7.0))</span> | ✅ | ✅ | ✅ | [✅](https://github.com/apache/arrow-rs/releases/tag/55.0.0)<sup>[R](https://github.com/apache/arrow-rs/releases/tag/54.3.0)</sup> | ❌ | ❌ | ❌ | ✅ [(2)](#note-format-features-1) | ❌ | ❌ | ❌ |
| Size statistics <span class="format-version">([2023](https://github.com/apache/parquet-format/releases/tag/apache-parquet-format-2.10.0))</span> [<sup>3</sup>](#note-format-features-2) | [✅](https://arrow.apache.org/release/19.0.0.html) | ✅ | (R) | ✅ | ✅ | ✅ | (R) | (R) | (R) | ❌ | ✅ |
| Data Page V2 [<sup>4</sup>](#note-format-features-3) | ✅ | ✅ | ✅ | ✅ | (R) | ✅ | ✅ | ✅ | (R) | (R) | ✅ |

**Notes:**

<span id="note-format-features-0">(1)</span>&nbsp;In parquet.thrift: ColumnMetaData->bloom_filter_length

<span id="note-format-features-1">(2)</span>&nbsp;Partial support

<span id="note-format-features-2">(3)</span>&nbsp;In parquet.thrift: ColumnMetaData->size_statistics

<span id="note-format-features-3">(4)</span>&nbsp;In parquet.thrift: DataPageHeaderV2

### High level data APIs for Parquet feature usage {#api-features}

| Feature | arrow | parquet-java | arrow-go | arrow-rs | ClickHouse | cudf | hyparquet | duckdb | polars | DataHaskell | Hardwood |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Parquet summary file [<sup>1</sup>](#note-api-features-0) | ✅ | ✅ | ❌ | ❌ | ❌ | (W) | ❌ | ❌ | ❌ | ❌ | ❌ |
| Row group "Sorting column" metadata [<sup>2</sup>](#note-api-features-1) | ✅ | ❌ | ✅ | ✅ | ❌ | (W) | ❌ | (R) | (R) | ❌ | (W) |
| Row group pruning using statistics | ❌ | ✅ | ✅ [(3)](#note-api-features-2) | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ❌ | ✅ |
| Row group pruning using bloom filter | ❌ | ✅ | ✅ [(3)](#note-api-features-2) | ✅ | ✅ | [✅](https://github.com/NVIDIA/cudf/releases/tag/v25.06.00) | [✅](https://github.com/hyparam/hyparquet/releases/tag/v1.26.0) | ✅ | ❌ | ❌ | ✅ |
| Row group pruning using dictionary pages [<sup>4</sup>](#note-api-features-3) |  | ✅ |  |  |  | [✅](https://github.com/NVIDIA/cudf/releases/tag/v25.12.00) [(5)](#note-api-features-4) |  |  |  |  | ✅ |
| Reading select columns only | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| Page pruning using statistics | ❌ | ✅ | ✅ [(3)](#note-api-features-2) | ✅ | ✅ | [✅](https://github.com/NVIDIA/cudf/releases/tag/v25.08.00) [(5)](#note-api-features-4) | ✅ | ❌ | ❌ | ❌ | ✅ |
| Page pruning using row survival mask [<sup>6</sup>](#note-api-features-5) |  | ✅ |  | ✅ |  | [✅](https://github.com/NVIDIA/cudf/releases/tag/v25.08.00) [(5)](#note-api-features-4) |  |  | ✅ [(7)](#note-api-features-6) |  | ✅ [(8)](#note-api-features-7) |
| Selective page reads [<sup>9</sup>](#note-api-features-8) |  | ✅ |  | ✅ |  | ✅ [(5)](#note-api-features-4) |  |  |  |  | ✅ |
| Late Materialization [<sup>10</sup>](#note-api-features-9) |  |  |  | ✅ |  | [✅](https://github.com/NVIDIA/cudf/releases/tag/v25.08.00) [(5)](#note-api-features-4) |  | ✅ | ✅ [(7)](#note-api-features-6) |  | ❌ |
| Caller-driven parquet scan [<sup>11</sup>](#note-api-features-10) |  |  |  | ✅ |  | [✅](https://github.com/NVIDIA/cudf/releases/tag/v25.08.00) [(5)](#note-api-features-4) |  |  |  |  | ❌ |

**Notes:**

<span id="note-api-features-0">(1)</span>&nbsp;Files named _metadata that consolidate footers from multiple parquet files.

<span id="note-api-features-1">(2)</span>&nbsp;In parquet.thrift: RowGroup->sorting_columns

<span id="note-api-features-2">(3)</span>&nbsp;Partial support

<span id="note-api-features-3">(4)</span>&nbsp;Skip a row group when a column dictionary proves the predicate cannot match.

<span id="note-api-features-4">(5)</span>&nbsp;Provided by the experimental [cuDF Hybrid Scan APIs](https://docs.nvidia.com/cudf/latest/libcudf/api_docs/io_readers/#_CPPv4N4cudf2io7parquet12experimental18hybrid_scan_readerE) ([multifile version](https://docs.nvidia.com/cudf/latest/libcudf/api_docs/io_readers/#_CPPv4N4cudf2io7parquet12experimental21hybrid_scan_multifileE)).

<span id="note-api-features-5">(6)</span>&nbsp;Decompress and decode only pages containing at least one surviving row. The row survival mask may originate from predicate evaluation or be caller-supplied, e.g. derived from Iceberg/Delta deletion vectors.

<span id="note-api-features-6">(7)</span>&nbsp;Supported with `parallel="prefiltered"`.

<span id="note-api-features-7">(8)</span>&nbsp;The mask comes from page index statistics; no caller-supplied mask.

<span id="note-api-features-8">(9)</span>&nbsp;Fetch, decompress and decode only the required pages determined by mechanisms in [(6)](implementationstatus.md#note-api-features-5). Requires an [OffsetIndex](https://parquet.apache.org/docs/file-format/pageindex/) for selected column chunks.

<span id="note-api-features-9">(10)</span>&nbsp;Evaluate predicate columns first, then use the resulting row mask to skip unneeded payload pages and materialize only surviving rows. See [Arrow blog](https://arrow.apache.org/blog/2025/12/11/parquet-late-materialization-deep-dive/) for details.

<span id="note-api-features-10">(11)</span>&nbsp;Advanced APIs to let callers prune row groups and pages, and schedule I/O and compute work (single-pass or [late materialization](implementationstatus.md#note-api-features-8)) using the fetched buffers. See [cuDF Hybrid Scan APIs](https://docs.nvidia.com/cudf/latest/libcudf/api_docs/io_readers/#_CPPv4N4cudf2io7parquet12experimental18hybrid_scan_readerE) and [Arrow push decoder](https://arrow.apache.org/rust/parquet/arrow/push_decoder/struct.ParquetPushDecoder.html) for details.

### Minimum Version for Read Support by Year {#read-support-by-year}

This table shows the minimum engine version required to read Parquet files using features introduced in each year. Only includes compression, encodings, physical types, and logical types. Features without a specified format version are assumed to have been added prior to 2023.

**Note:** This data was originally collected in December 2025, and not all data was backfilled. It is likely older releases of each engine support reading all features for 2023 and before. As volunteers have time they are invited to add more granular details on releases. Generally, versions are expected to be accurate for any year 2025 and after.

**Note:** The following features are excluded from this table: ENUM, UUID, INTERVAL, JSON, BSON, BIT_PACKED (deprecated), LZ4 (deprecated), LZO.

| Engine | ≤2023 Features | 2024 Features | 2025 Features | 2026 Features |
| --- | --- | --- | --- | --- |
| Apache Arrow C++ | [18.0.0](https://arrow.apache.org/release/18.0.0.html)<br><small>(2024-10-28)</small> | [18.0.0](https://arrow.apache.org/release/18.0.0.html)<br><small>(2024-10-28)</small> | <span class="status-none" title="Missing: VARIANT">❌</span> | <span class="status-none" title="Missing: VARIANT, FILE, ALP">❌</span> |
| Parquet Java | [1.14.1](https://github.com/apache/parquet-java/releases/tag/apache-parquet-1.14.1)<br><small>(2024-07-16)</small> | [1.14.1](https://github.com/apache/parquet-java/releases/tag/apache-parquet-1.14.1)<br><small>(2024-07-16)</small> | [1.16.0](https://github.com/apache/parquet-java/releases/tag/apache-parquet-1.16.0)<br><small>(2025-09-03)</small> | <span class="status-none" title="Missing: FILE, ALP">❌</span> |
| Apache Arrow Go | [18.4.0](https://github.com/apache/arrow-go/releases/tag/v18.4.0)<br><small>(2025-07-21)</small> | [18.4.0](https://github.com/apache/arrow-go/releases/tag/v18.4.0)<br><small>(2025-07-21)</small> | <span class="status-none" title="Missing: GEOMETRY, GEOGRAPHY">❌</span> | <span class="status-none" title="Missing: GEOMETRY, GEOGRAPHY, FILE, ALP">❌</span> |
| Apache Arrow Rust | [52.2.0](https://github.com/apache/arrow-rs/releases/tag/52.2.0)<br><small>(2024-07-28)</small> | [53.0.0](https://github.com/apache/arrow-rs/releases/tag/53.0.0)<br><small>(2024-08-31)</small> | [57.0.0](https://github.com/apache/arrow-rs/releases/tag/57.0.0)<br><small>(2025-10-19)</small> | [60.0.0](https://github.com/apache/arrow-rs/releases/tag/60.0.0)<br><small>(2026-09-15)</small> |
| ClickHouse | [26.9](https://github.com/ClickHouse/ClickHouse/releases/tag/v26.9.1.1629-stable)<br><small>(2026-09-21)</small> | [26.9](https://github.com/ClickHouse/ClickHouse/releases/tag/v26.9.1.1629-stable)<br><small>(2026-09-21)</small> | <span class="status-none" title="Missing: GEOMETRY, GEOGRAPHY">❌</span> | <span class="status-none" title="Missing: GEOMETRY, GEOGRAPHY, ALP">❌</span> |
| cuDF | [25.12.00](https://github.com/NVIDIA/cudf/releases/tag/v25.12.00)<br><small>(2025-12-10)</small> | [25.12.00](https://github.com/NVIDIA/cudf/releases/tag/v25.12.00)<br><small>(2025-12-10)</small> | <span class="status-none" title="Missing: GEOMETRY, GEOGRAPHY">❌</span> | <span class="status-none" title="Missing: GEOMETRY, GEOGRAPHY, FILE, ALP">❌</span> |
| Hyparquet | [1.0.0](https://github.com/hyparam/hyparquet/releases/tag/v1.0.0)<br><small>(2024-06-23)</small> | [1.0.0](https://github.com/hyparam/hyparquet/releases/tag/v1.0.0)<br><small>(2024-06-23)</small> | [1.24.0](https://github.com/hyparam/hyparquet/releases/tag/v1.24.0)<br><small>(2026-01-09)</small> | [1.32.0](https://github.com/hyparam/hyparquet/releases/tag/v1.32.0)<br><small>(2026-10-28)</small> |
| DuckDB | [1.4.0](https://github.com/duckdb/duckdb/releases/tag/v1.4.0)<br><small>(2025-09-16)</small> | <span class="status-none" title="Missing: BYTE_STREAM_SPLIT (Additional Types)">❌</span> | <span class="status-none" title="Missing: BYTE_STREAM_SPLIT (Additional Types)">❌</span> | <span class="status-none" title="Missing: BYTE_STREAM_SPLIT (Additional Types), FILE, ALP">❌</span> |
| Polars | [1.37.0](https://github.com/pola-rs/polars/releases/tag/py-1.37.0)<br><small>(2026-01-10)</small> | <span class="status-none" title="Missing: BYTE_STREAM_SPLIT (Additional Types)">❌</span> | <span class="status-none" title="Missing: BYTE_STREAM_SPLIT (Additional Types), VARIANT">❌</span> | <span class="status-none" title="Missing: BYTE_STREAM_SPLIT (Additional Types), VARIANT, FILE, ALP">❌</span> |
| DataHaskell | <span class="status-none" title="Missing: DECIMAL (BYTE_ARRAY), DECIMAL (FIXED_LEN_BYTE_ARRAY), FLOAT16, MAP, UNKNOWN (always null), DELTA_BINARY_PACKED, DELTA_LENGTH_BYTE_ARRAY, DELTA_BYTE_ARRAY, BYTE_STREAM_SPLIT, BROTLI, LZ4_RAW">❌</span> | <span class="status-none" title="Missing: DECIMAL (BYTE_ARRAY), DECIMAL (FIXED_LEN_BYTE_ARRAY), FLOAT16, MAP, UNKNOWN (always null), DELTA_BINARY_PACKED, DELTA_LENGTH_BYTE_ARRAY, DELTA_BYTE_ARRAY, BYTE_STREAM_SPLIT, BROTLI, LZ4_RAW, BYTE_STREAM_SPLIT (Additional Types)">❌</span> | <span class="status-none" title="Missing: DECIMAL (BYTE_ARRAY), DECIMAL (FIXED_LEN_BYTE_ARRAY), FLOAT16, MAP, UNKNOWN (always null), DELTA_BINARY_PACKED, DELTA_LENGTH_BYTE_ARRAY, DELTA_BYTE_ARRAY, BYTE_STREAM_SPLIT, BROTLI, LZ4_RAW, BYTE_STREAM_SPLIT (Additional Types), VARIANT, GEOMETRY, GEOGRAPHY">❌</span> | <span class="status-none" title="Missing: DECIMAL (BYTE_ARRAY), DECIMAL (FIXED_LEN_BYTE_ARRAY), FLOAT16, MAP, UNKNOWN (always null), DELTA_BINARY_PACKED, DELTA_LENGTH_BYTE_ARRAY, DELTA_BYTE_ARRAY, BYTE_STREAM_SPLIT, BROTLI, LZ4_RAW, BYTE_STREAM_SPLIT (Additional Types), VARIANT, GEOMETRY, GEOGRAPHY, FILE, ALP">❌</span> |
| Hardwood | [1.1.0.CR1](https://github.com/hardwood-hq/hardwood/releases/tag/v1.1.0.CR1)<br><small>(2026-11-24)</small> | [1.1.0.CR1](https://github.com/hardwood-hq/hardwood/releases/tag/v1.1.0.CR1)<br><small>(2026-11-24)</small> | [1.1.0.CR1](https://github.com/hardwood-hq/hardwood/releases/tag/v1.1.0.CR1)<br><small>(2026-11-24)</small> | [1.1.0.CR1](https://github.com/hardwood-hq/hardwood/releases/tag/v1.1.0.CR1)<br><small>(2026-11-24)</small> |
