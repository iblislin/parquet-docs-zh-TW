---
title: "巢狀編碼"
linkTitle: "巢狀編碼"
weight: 6
---

為了編碼巢狀欄位（nested columns），Parquet 使用搭配 definition level（定義層級）與 repetition level（重複層級）的 Dremel 編碼。definition level 指定欄位路徑中，有多少個選擇性（optional）欄位已被定義。repetition level 指定路徑中的哪一個重複欄位（repeated field）上，值會重複出現。最大的 definition level 與 repetition level 可以從結構描述（schema）計算出來，也就是巢狀結構有多深。這決定了儲存這些層級所需的最大位元數（bit），因為層級是為欄位中的每一個值定義的。

層級支援兩種編碼：BIT_PACKED 與 RLE（run-length encoding）。目前只使用 RLE，因為它已取代 BIT_PACKED。
