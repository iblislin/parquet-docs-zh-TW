---
title: "檔案格式"
linkTitle: "檔案格式"
weight: 5
description: >
  關於 Parquet 檔案格式的文件。
---

閱讀本檔時，請與 Thrift 定義一併閱讀，才能理解此格式。

```
    4-byte magic number "PAR1"
    <Column 1 Chunk 1>
    <Column 2 Chunk 1>
    ...
    <Column N Chunk 1>
    <Column 1 Chunk 2>
    <Column 2 Chunk 2>
    ...
    <Column N Chunk 2>
    ...
    <Column 1 Chunk M>
    <Column 2 Chunk M>
    ...
    <Column N Chunk M>
    File Metadata
    4-byte length in bytes of file metadata (little endian)
    4-byte magic number "PAR1"
```
在上面的範例中，此表格有 N 個欄位，被切分為 M 個列群組（row group）。檔案中繼資料包含所有欄區塊（column chunk）起始位置的資訊。關於中繼資料所包含內容的更多細節，請參閱 Thrift 定義。

檔案中繼資料寫在資料之後，以便能以單次掃描完成寫入。

讀取程式應先讀取檔案中繼資料，找出所有感興趣的欄區塊，然後依序讀取這些欄區塊。

此格式刻意將中繼資料與資料分開。如此一來，欄位可以拆分到多個檔案中，單一中繼資料檔案也能參照多個 parquet 檔案。

![檔案版面配置](../images/FileLayout.gif)
