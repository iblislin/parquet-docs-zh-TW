---
title: "可擴充性"
linkTitle: "可擴充性"
weight: 5
---

此格式在多處提供相容的擴充機制：
- 檔案版本（File Version）：檔案的中繼資料包含版本號。
- 編碼（Encodings）：編碼以列舉（enum）定義，未來可以新增更多編碼。
- 頁型別（page type）：可以新增其他頁型別，讀取端可以安全地略過這些頁（page）。
