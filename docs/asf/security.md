---
title: "安全性"
linkTitle: "安全性"
weight: 2
---

本頁說明 Apache Parquet 專案的安全性政策。

## 回報漏洞 {#reporting-a-vulnerability}

若您懷疑發現了漏洞，請私下回報給 Apache Software Foundation（ASF）的安全團隊，信箱為 [security@apache.org](mailto:security@apache.org)。該團隊會評估回報內容，並與相關專案協調。**請勿**針對疑似漏洞建立公開的 GitHub issue 或 pull request，否則會在修補程式推出之前就公開漏洞的細節。

ASF 的漏洞處理流程說明見 <https://www.apache.org/security/>。

## 安全模型 {#security-model}

Parquet 檔案經常在不同的系統與組織之間交換。實作者應將 Parquet 檔案的內容視為不受信任的輸入，並在使用前加以驗證。讀取不符合規格之檔案的行為是未定義的（undefined）。讀取此類檔案可能導致錯誤或非預期的資料，但不得造成記憶體損毀、程式碼執行，或洩漏檔案以外的資訊。請注意，資源耗盡（resource exhaustion）雖然值得預防與防護，但並不被視為安全性問題。

Apache Parquet 是一種由許多獨立實作所讀寫的檔案格式。因此，大多數與 Parquet 相關的安全性問題都屬於特定實作，而非格式本身，您應查閱該實作的安全性政策。例如：

| 實作 | 安全性資訊 |
|----------------|----------------------|
| [parquet-java] | [SECURITY.md](https://github.com/apache/parquet-java/blob/master/SECURITY.md) |
| Parquet C++（[Apache Arrow] 的一部分） | [Apache Arrow 安全性](https://arrow.apache.org/security/) |
| [arrow-rs]（Rust 的 `parquet` crate） | [SECURITY.md](https://github.com/apache/arrow-rs/blob/main/SECURITY.md) |
| [Hardwood] | [SECURITY.md](https://github.com/hardwood-hq/hardwood/blob/main/SECURITY.md) |

[parquet-format]: https://github.com/apache/parquet-format
[parquet-java]: https://github.com/apache/parquet-java
[Apache Arrow]: https://arrow.apache.org/
[arrow-rs]: https://github.com/apache/arrow-rs
[Hardwood]: https://github.com/hardwood-hq/hardwood
