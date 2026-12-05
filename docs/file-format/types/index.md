---
title: "型別"
linkTitle: "型別"
weight: 5
---

此檔案格式支援的型別，目標是盡可能精簡，並著重於這些型別如何影響磁碟上的儲存方式。例如，16 位元整數不會在儲存格式中被明確支援，因為它們已可由 32 位元整數搭配高效率的編碼來涵蓋。這降低了為此格式實作讀取器與寫入器的複雜度。型別如下：

```
  - BOOLEAN: 1 bit boolean
  - INT32: 32 bit signed ints
  - INT64: 64 bit signed ints
  - INT96: 96 bit signed ints (deprecated; only used by legacy implementations)
  - FLOAT: IEEE 32-bit floating point values
  - DOUBLE: IEEE 64-bit floating point values
  - BYTE_ARRAY: arbitrarily long byte arrays
  - FIXED_LEN_BYTE_ARRAY: fixed length byte arrays
```
