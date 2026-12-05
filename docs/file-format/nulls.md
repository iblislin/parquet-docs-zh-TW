---
title: "空值"
linkTitle: "空值"
weight: 7
---

空值的資訊編碼於 definition levels（定義層級）中，並以運行長度編碼（run-length encoding）儲存。空值（NULL）本身不會被編碼進資料。例如，在非巢狀的結構描述（schema）中，一個含有 1000 個 NULL 的欄位，其 definition levels 會以運行長度編碼（值 0 重複 1000 次）表示，除此之外不會再有其他編碼內容。
