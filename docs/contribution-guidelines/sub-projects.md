---
title: "子專案"
linkTitle: "子專案"
weight: 1
description: >
---

[parquet-format](https://github.com/apache/parquet-format) 專案包含格式規格，以及正確讀取 Parquet 檔案所需之中繼資料（metadata）的 Thrift 定義。

[parquet-java](https://github.com/apache/parquet-java) 專案是用來讀寫 Parquet 檔案的 Java 函式庫。它由多個子模組組成，這些子模組實作了讀寫巢狀、以欄為導向（column-oriented）之資料串流的核心元件，能與 Parquet 格式互相轉換；此外還包含 Hadoop Input/Output Formats、Pig loaders，以及其他以 Java 撰寫、用來與 Parquet 互動的工具。

[parquet-cpp](https://arrow.apache.org/docs/cpp/parquet.html) 專案是用來讀寫 Parquet 檔案的 C++ 函式庫。它是 [Apache Arrow](https://arrow.apache.org/) C++ 實作的一部分，並提供 Python、R、Ruby 與 C/GLib 的綁定（bindings）。

[parquet-rs](https://github.com/apache/arrow-rs/tree/main/parquet) 專案是用來讀寫 Parquet 檔案的 Rust 函式庫。

[parquet-go](https://github.com/apache/arrow-go/tree/main/parquet) 專案是用來讀寫 Parquet 檔案的 Golang 函式庫。它是 [Apache Arrow](https://arrow.apache.org/) Go 實作的一部分。

[parquet-compatibility](https://github.com/Parquet/parquet-compatibility) 專案（已棄用）包含相容性測試，可用來驗證不同語言的實作能否彼此讀寫對方的檔案。截至 2022 年 1 月，相容性測試僅涵蓋至 1.2.0 版為止。
