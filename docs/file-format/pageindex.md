---
title: "Page index"
linkTitle: "Page index"
weight: 7
---

在 Parquet 中，*page index*是 ColumnChunk 的選用中繼資料（metadata），包含 DataPages 的統計資訊，可用於在掃描有序與無序欄位時略過這些頁（page）。page index 是以 OffsetIndex 與 ColumnIndex 結構儲存，其定義位於 [`parquet.thrift`](https://github.com/apache/parquet-format/blob/ec90dd4661ff1c4d77f06b5b5232c5aedf68ffc5/src/main/thrift/parquet.thrift)。

## 問題陳述 {#problem-statement}
在先前的格式版本中，統計資訊（Statistics）儲存於 ColumnChunk 的 ColumnMetaData 中，以及 DataPageHeader 結構內各個頁的部分。讀取頁時，讀取端必須先處理頁標頭（page header），才能根據統計資訊判斷該頁能否略過。這表示讀取端必須存取欄中的所有頁，因此很可能會從磁碟讀取欄中的大部分資料。

## 目標 {#goals}
1. 讓範圍掃描與點查詢都具備 I/O 效率，方法是允許依據各頁的最小值與最大值直接存取頁。具體而言：
    *  依據某個列群組（row group）的排序欄位進行單列查詢時，每個被取回的欄只需讀取一個資料頁（data page）。
    * 排序欄位上的範圍掃描，只需讀取包含相關資料的確切資料頁。
    * 讓其他選擇性掃描也具備 I/O 效率：若對非排序欄位設定了高選擇性的謂詞（predicate），則對於其他被取回的欄，只需存取包含相符列的資料頁。
2. 對於沒有選擇性謂詞的掃描（例如全列群組掃描），不需要額外的解碼工作。若讀取端判定不需要讀取索引資料，則不會產生任何額外負擔。
3. 已排序欄位的索引頁只儲存頁與頁之間的邊界元素，因此使用的儲存空間最少。

## 非目標 {#non-goals}
* 不支援等同於次級索引（secondary index）的功能，也就是在未排序的資料上，依鍵值排序的索引結構。


## 技術方法 {#technical-approach}

我們在列群組的中繼資料中加入兩種新的逐欄結構：
* ColumnIndex：讓系統能根據欄的值，導覽到該欄的各個頁，用於找出包含掃描謂詞相符值的資料頁。
* OffsetIndex：讓系統能依列索引進行導覽，用於取回透過 ColumnIndex 辨識出的相符列的值。一旦某欄的列被略過，其他欄中對應的列也必須跳過。因此，RowGroup 中每一欄的 OffsetIndex 會一起儲存。

新的索引結構與 RowGroup 分開儲存，位於 footer（檔尾）附近。這樣做的目的是，若讀取端不進行選擇性掃描，就不必為讀取這些結構付出 I/O 與反序列化的成本。索引結構的位置與長度則儲存在 ColumnChunk 中。

 ![page index 配置](../images/PageIndexLayout.png)

一些觀察：
* 我們不需要記錄第一頁的下界，也不需要記錄最後一頁的上界，因為列群組的 Statistics 已能提供這些資訊。不過為了一致性仍會包含這些值，其額外負擔應可忽略。
* 我們儲存每一頁之值的下界與上界。這些值可以是該頁中實際的最小值與最大值，但也可以是（較精簡的）、並不存在於該頁中的值。例如，寫入端不必儲存 `"Blart Versenwald III"`，而可以設定 `min_values[i]="B"`、`max_values[i]="C"`。這讓寫入端可以截斷過大的值，寫入端也應藉此為索引結構的大小設定合理的上限。
* 支援 ColumnIndex 的讀取端不應同時使用頁的統計資訊。寫入 ColumnIndex 結構時仍寫入頁層級統計資訊的唯一理由，是為了支援較舊的讀取端（不建議）。

對於有序欄位，讀取端可以透過在 `min_values` 與 `max_values` 上進行二分搜尋，找出相符的頁。對於無序欄位，讀取端則可以依序讀取 `min_values` 與 `max_values`，找出相符的頁。

對於範圍掃描，此方法可以延伸為回傳各欄應掃描的列範圍、page index 與頁偏移量。接著，讀取端可以為每一欄初始化一個掃描器，並將其快轉到掃描的起始列。

`min_values` 與 `max_values` 是根據 footer 中 `FileMetaData` 結構的 `column_orders` 欄位計算的。
