---
title: "壓縮"
linkTitle: "壓縮"
weight: 1
---

本文件包含所有支援的壓縮編解碼器（codec）的規格。

## 概覽 {#overview}

Parquet 允許將字典頁（dictionary page）與資料頁（data page）內的資料區塊加以壓縮，以取得更好的空間效率。Parquet 格式支援數種壓縮編解碼器，涵蓋壓縮比與處理成本之間不同的取捨範圍。

各壓縮編解碼器的詳細規格由其各自的作者或維護者在外部維護，本文件以下會引用這些規格。

除了已棄用的 `LZ4` 編解碼器以外，所有壓縮編解碼器都會將（資料頁或字典頁的）原始資料*原樣*餵給底層的壓縮函式庫，不加任何額外的框架（framing）或填補（padding）。精確配置壓縮與解壓縮緩衝區所需的資訊，則寫在 `PageHeader` 結構中。

## 編解碼器 {#codecs}

### UNCOMPRESSED {#uncompressed}

無操作（no-op）編解碼器。資料保持未壓縮狀態。

### SNAPPY {#snappy}

這是以 [Snappy 壓縮格式](https://github.com/google/snappy/blob/master/format_description.txt) 為基礎的編解碼器。實作此格式時若有任何歧義，以 [Snappy 壓縮函式庫](https://github.com/google/snappy/) 所提供的實作為準。

### GZIP {#gzip}

這是以 [RFC 1952](https://tools.ietf.org/html/rfc1952) 所定義的 GZIP 格式為基礎的編解碼器（不是與其密切相關的「zlib」或「deflate」格式）。實作此格式時若有任何歧義，以 [zlib 壓縮函式庫](https://zlib.net/) 所提供的實作為準。

讀取端應支援讀取包含多個 GZIP 成員（member）的頁（page）；然而，由於過去並非所有實作都支援此特性，因此建議寫入端預設不要產生此類頁，以獲得更好的互通性。

### LZO {#lzo}

這是以 [LZO 壓縮函式庫](https://www.oberhumer.com/opensource/lzo/) 為基礎、或與其互通的編解碼器。

### BROTLI {#brotli}

這是以 [RFC 7932](https://tools.ietf.org/html/rfc7932) 所定義的 Brotli 格式為基礎的編解碼器。實作此格式時若有任何歧義，以 [Brotli 壓縮函式庫](https://github.com/google/brotli) 所提供的實作為準。

### LZ4 {#lz4}

這是一個**已棄用**的編解碼器，大致以 LZ4 壓縮演算法為基礎，但另外加上了一套未公開記載的框架（framing）機制。此框架屬於原始 Hadoop 壓縮函式庫的一部分，過去先被 parquet-mr 複製，之後又被 parquet-cpp 模擬，結果好壞不一。

強烈建議 Parquet 寫入器的實作者，在面向使用者的 API 中將此壓縮編解碼器標示為棄用，並建議使用者改用較新、可互通的 `LZ4_RAW` 編解碼器。

### ZSTD {#zstd}

這是以 [RFC 8878](https://tools.ietf.org/html/rfc8878) 所定義的 Zstandard 格式為基礎的編解碼器。實作此格式時若有任何歧義，以 [Zstandard 壓縮函式庫](https://facebook.github.io/zstd/) 所提供的實作為準。

### LZ4_RAW {#lz4_raw}

這是以 [LZ4 區塊格式](https://github.com/lz4/lz4/blob/dev/doc/lz4_Block_format.md) 為基礎的編解碼器。實作此格式時若有任何歧義，以 [LZ4 壓縮函式庫](https://www.lz4.org/) 所提供的實作為準。
