---
title: "設計動機"
linkTitle: "設計動機"
weight: 2
---

我們建立 Parquet，是為了讓 Hadoop 生態系統中的任何專案都能使用壓縮且高效的欄式資料表示法（columnar data representation）。

Parquet 從底層設計起就以複雜的巢狀資料結構為考量，並採用 Dremel 論文中描述的 [record shredding and assembly algorithm](https://github.com/julienledem/redelm/wiki/The-striping-and-assembly-algorithms-from-the-Dremel-paper)。我們認為這種做法優於單純將巢狀命名空間攤平。

Parquet 的設計支援非常高效的壓縮與編碼方案。多個專案已證明，為資料套用正確的壓縮與編碼方案，對效能有顯著影響。Parquet 允許以逐欄位（per-column）的方式指定壓縮方案，並具備面向未來的設計，以便日後有新的編碼被發明並實作時，能夠加入其中。

Parquet 的設計目標是讓任何人都能使用。Hadoop 生態系統中有許多資料處理框架，我們無意偏袒任何一方。我們相信，一個高效且實作良好的欄式儲存基礎，應能為所有框架所用，而不必承擔龐大且難以設定的相依性成本。
