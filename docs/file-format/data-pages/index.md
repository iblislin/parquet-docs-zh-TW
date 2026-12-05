---
title: "資料頁"
linkTitle: "資料頁"
weight: 7
---

對於資料頁（data page）而言，三項資訊會在頁標頭（page header）之後首尾相接地編碼，資料頁內不允許任何填充（padding）。依序為：
 1. repetition levels（重複層級）資料
 1. definition levels（定義層級）資料
 1. 已編碼的值

標頭中指定的 `uncompressed_page_size` 值，是這三個部分合計的大小。

資料頁的已編碼值一律必要。definition levels 與 repetition levels 是否存在，則依結構描述（schema）的定義而定，屬於可選項。若欄位不是巢狀的（也就是欄位路徑長度為 1），就不編碼 repetition levels，因為它的值永遠是 1。對於必填（required）的資料，則會略過 definition levels（若有編碼，其值一定是最大的 definition level）。

例如，若欄位是非巢狀且必填，頁（page）中的資料就只有已編碼的值。

支援的編碼方式記載於 Encodings.md。

支援的壓縮編解碼器記載於 Compression.md。
