---
title: "設定"
linkTitle: "設定"
weight: 5
---

### 列群組大小（Row Group Size） {#row-group-size}

較大的列群組（row group）允許較大的欄區塊（column chunk），因此能進行較大的循序 I/O（輸入／輸出）。較大的群組在寫入路徑（write path）中也需要更多緩衝（buffer），或改為兩次掃描式寫入（two pass write）。建議使用較大的列群組（512MB - 1GB）。由於讀取時可能需要讀取整個列群組，我們希望它能完整放進一個 HDFS（Hadoop Distributed File System）區塊中。因此 HDFS 區塊大小也應設定得更大。一種最佳化的讀取設定是：1GB 列群組、1GB HDFS 區塊大小、每個 HDFS 檔案 1 個 HDFS 區塊。

### 資料頁大小（Data Page Size） {#data-page-size}
資料頁（data page）大小需要權衡取捨。小頁（page）較適合點查詢（point lookup），因為讀取端只需要解壓縮與解碼較少的資料，就能讀出一個值。大頁需要的中繼資料（metadata）較少，因為一個欄區塊中的頁標頭（page header）與 page index 項目（entry）較少。大頁通常也有較好的壓縮與編碼效果。

頁不一定是 I/O 的單位。讀取端可以把相鄰頁的擷取（fetch）合併成一次較大的讀取，以減少 I/O 時間。

沒有一種頁大小適用於所有工作負載（workload）。請依工作負載、儲存系統，以及讀取檔案的引擎（engine）來選擇頁大小。
