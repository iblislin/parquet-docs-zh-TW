---
title: "中繼資料（Metadata）"
linkTitle: "中繼資料（Metadata）"
weight: 5
---

中繼資料有兩種：檔案中繼資料（file metadata）與頁標頭（page header）中繼資料。

所有 Thrift 結構都使用 TCompactProtocol 序列化。這些結構的完整定義，請參閱 Parquet 的 [Thrift 定義](https://github.com/apache/parquet-format/blob/master/src/main/thrift/parquet.thrift)。

## 檔案中繼資料 {#file-metadata}

下圖中，檔案中繼資料以 `FileMetaData` 結構描述。此檔案中繼資料提供偏移量與大小資訊，有助於瀏覽 Parquet 檔案。

![Parquet 中繼資料格式](../images/FileMetaData.svg)

## 頁標頭 {#page-header}

頁標頭中繼資料（圖中的 `PageHeader` 及其子結構）與頁（page）資料一同內嵌儲存，並用於資料的讀取與解碼。

![Parquet PageHeader 格式](../images/PageHeader.svg)
