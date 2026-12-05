---
title: "概覽"
linkTitle: "概覽"
weight: 1
description: >
  Parquet 的完整介紹。
---

Apache Parquet 是一種開源、以欄為導向（column-oriented）的資料檔案格式，專為高效率的資料儲存與擷取而設計。
它提供高效能的壓縮與編碼方案，用來批次處理複雜資料，並受到許多程式語言與分析工具的支援。


### parquet-format（規格） {#parquet-format-specification}

[parquet-format] 儲存庫託管 Parquet 檔案格式的官方規格，定義資料如何被結構化與儲存。此規格與 [parquet.thrift] Thrift 中繼資料定義一起，是開發能正確讀寫 Parquet 檔案之軟體所必需的。

請注意，parquet-format 儲存庫並不包含讀寫 Parquet 檔案之函式庫的原始碼，而是檔案格式本身的正式定義與說明文件。

[parquet-format]: https://github.com/apache/parquet-format
[parquet.thrift]: https://github.com/apache/parquet-format/blob/master/src/main/thrift/parquet.thrift

### parquet-java {#parquet-java}

[parquet-java]（前稱 `parquet-mr`）儲存庫是 Apache Parquet 專案的一部分，包含：
* 用於在 Java 應用程式中讀寫 Parquet 檔案的 Java 函式庫。
* 用於處理 Parquet 檔案的工具程式與 API，包括資料匯入/匯出、結構描述（schema）管理，以及資料轉換的工具。

請注意，Parquet 格式還有許多其他實作，其中部分列於下方。

[parquet-java]: https://github.com/apache/parquet-java

### 其他用戶端 / 函式庫 / 工具 {#other-clients--libraries--tools}

Parquet 生態系豐富多樣，涵蓋各式各樣的工具、函式庫與用戶端，各自提供不同程度的功能支援。請注意，並非所有實作都支援 Parquet 格式的相同功能。若在工作流程中整合多個 Parquet 實作，務必進行完整測試，以確保它們在不同平台與工具之間的相容性與效能。

您可以在 [實作狀態][implementation status] 頁面找到各種 Parquet 實作功能支援的更多資訊。

[implementation status]: ../file-format/implementationstatus.md

以下為不完整的開源 Parquet 實作清單：

* [Parquet-java](https://github.com/apache/parquet-java)
* [Parquet C++，Arrow C++ 的子專案](https://github.com/apache/arrow/tree/main/cpp/src/parquet)（[說明文件](https://arrow.apache.org/docs/cpp/parquet.html)）
* [Parquet Go，Arrow Go 的子專案](https://github.com/apache/arrow-go/tree/main/parquet)（[說明文件](https://github.com/apache/arrow-go/tree/main/parquet)）
* [Parquet Rust，Arrow Rust 的子專案](https://github.com/apache/arrow-rs/blob/main/parquet/README.md)
* [ClickHouse](https://github.com/ClickHouse/ClickHouse)（[說明文件](https://clickhouse.com/docs/interfaces/formats/Parquet)）
* [cuDF](https://github.com/rapidsai/cudf)
* [Apache Impala](https://github.com/apache/impala)
* [DuckDB](https://github.com/duckdb/duckdb)
* [fastparquet，Apache Parquet 格式的 Python 實作](https://github.com/dask/fastparquet)
* [Hardwood](https://github.com/hardwood-hq/hardwood)（[說明文件](https://hardwood.dev/)）
