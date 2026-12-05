---
title: "欄區塊（Column Chunks）"
linkTitle: "欄區塊"
weight: 7
---

欄區塊（column chunk）由連續寫入的多個頁（page）組成。各頁共用一個共同的標頭，讀取端可以略過不感興趣的頁。頁的資料位於標頭之後，且可以被壓縮及/或編碼。壓縮與編碼方式則記錄在頁的中繼資料（metadata）中。

欄區塊可能部分或完全採用字典編碼（dictionary encoding）。這表示資料頁（data page）中儲存的是字典索引（dictionary index），而非實際的值。實際的值儲存在字典頁（dictionary page）中。詳細內容請參閱 Encodings.md。字典頁必須放在欄區塊的第一個位置。每個欄區塊中最多只能放一個字典頁。

此外，檔案中還可以包含選用的 column index，讓讀取端能更有效率地略過頁。詳細內容以及將這些結構加入格式的理由，請參閱 PageIndex.md。
