---
title: "Bloom filter"
linkTitle: "Bloom filter"
weight: 7
---

### 問題陳述 {#problem-statement}
在目前的格式中，欄統計資訊（column statistics）與字典都可以用於謂詞下推（predicate pushdown）。統計資訊包含最小值與最大值，可用來濾除不在範圍內的值。字典則更為精確，讀取端可以濾除那些介於最小值與最大值之間、但不在字典中的值。然而，當相異值（distinct value）過多時，寫入端有時會因字典佔用額外的空間而選擇不加入字典。如此一來，基數（cardinality）很大、且最小值與最大值相距很遠的欄，就無法支援謂詞下推。

[Bloom filter](https://en.wikipedia.org/wiki/Bloom_filter)是一種精簡的資料結構，會對一個集合做過度近似（overapproximate）。它對成員查詢只會回答「一定不在」或「很可能在」，其中誤判為正（false positive）的機率在過濾器初始化時設定。Bloom filter 不會產生誤否定（false negative）。

由於 Bloom filter 相較於字典很小，即使在高基數的欄位上、且空間十分珍貴時，仍可用於謂詞下推。

### 目標 {#goal}
* 在高基數的欄位上啟用謂詞下推，且使用的空間比字典少。

* 在沒有附加 Bloom filter 的欄位上執行查詢，或執行非選擇性查詢時，不引入額外的 I/O 負擔。

### 技術方法 {#technical-approach}

本節說明 split block Bloom filter，這是 Parquet 中第一種（而且在撰寫本文時是唯一一種）受支援的 Bloom filter 表示法。

首先我們說明「區塊」（block）。這是 split block Bloom filter 的主要組成元件。

每個區塊為 256 個位元，分成八個相連的「字組」（word），每個字組由 32 個位元組成。每個字組可視為一個位元陣列；每個位元不是「已設定」（set）就是「未設定」（not set）。

初始化時，區塊為「空」，代表八個組成字組都沒有任何已設定的位元。除了初始化之外，區塊還支援兩個操作：`block_insert` 與 `block_check`。兩者都以單一無號 32 位元整數作為輸入；`block_insert` 不回傳值，但會修改區塊，而 `block_check` 回傳布林值。`block_check` 的語意是：若先前曾對該區塊以相同引數呼叫過 `block_insert`，則它必須回傳 `true`；否則它會以高機率回傳 `false`。機率的詳細說明見下文。

操作 `block_insert` 與 `block_check` 依賴一些輔助元件。首先，有一組八個奇數無號 32 位元整數常數，稱為 `salt`。其次，有一個稱為 `mask` 的方法，它以單一無號 32 位元整數為引數，並回傳一個區塊，其中每個字組恰好只設定一個位元。

```
unsigned int32 salt[8] = {0x47b6137bU, 0x44974d91U, 0x8824ad5bU,
                          0xa2b7289dU, 0x705495c7U, 0x2df1424bU,
                          0x9efc4947U, 0x5c6bfb31U}

block mask(unsigned int32 x) {
  block result
  for i in [0..7] {
    unsigned int32 y = x * salt[i]
    result.getWord(i).setBit(y >> 27)
  }
  return result
}
```

由於區塊中有八個字組，而 salt 中有八個整數，兩者之間有一一對應的關係。要在區塊的第 n 個字組中設定一個位元時，`mask` 會先把引數乘以 `salt` 中的第 n 個整數，只保留 64 位元乘積的最低 32 位元，然後將這個 32 位元無號整數除以 2 的 27 次方（上文以 C 語言的右移運算子「`>>`」表示）。結果是介於 0 到 31（含）之間的整數。這個整數就是要在區塊的該字組中設定的位元。

根據 `mask` 操作，`block_insert` 的定義是把區塊中所有同時被 mask 結果設定的位元都設定起來。同樣地，當 `mask` 結果中所有已設定的位元在區塊中也都已設定時，`block_check` 回傳 `true`。

```
void block_insert(block b, unsigned int32 x) {
  block masked = mask(x)
  for i in [0..7] {
    for j in [0..31] {
      if (masked.getWord(i).isSet(j)) {
        b.getWord(i).setBit(j)
      }
    }
  }
}
```

```
boolean block_check(block b, unsigned int32 x) {
  block masked = mask(x)
  for i in [0..7] {
    for j in [0..31] {
      if (masked.getWord(i).isSet(j)) {
        if (not b.getWord(i).isSet(j)) {
          return false
        }
      }
    }
  }
  return true
}
```

讀者會注意到，這裡定義的區塊實際上是一種特殊的 Bloom filter。具體而言，它是「分割」（split）Bloom filter，描述於 [《網路應用中的 Bloom 過濾器綜述》（Network Applications of Bloom Filters: A Survey）](https://www.eecs.harvard.edu/~michaelm/postscripts/im2005b.pdf) 第 2.1 節。使用奇數常數相乘再右移，是一種對整數進行雜湊的方法，描述於 Dietzfelbinger 等人的 [〈一種可靠的隨機化最近點對演算法〉（A reliable randomized algorithm for the closest-pair problem）](http://hjemmesider.diku.dk/~jyrki/Paper/CP-11.4.1997.pdf) 第 2.2 節。

至此，區塊的定義及其上的操作即告完成。

定義了區塊之後，我們就可以說明 Parquet 的 split block Bloom filter。一個 split block Bloom filter（以下簡稱「SBBF」）由 `z` 個區塊組成，其中 `z` 大於或等於 1，且小於 2 的 31 次方。SBBF 初始化時，其中每個區塊都會被初始化，也就是 SBBF 中每個區塊的每個字組的每個位元都處於未設定狀態。

除了初始化之外，SBBF 還支援 `filter_insert` 與 `filter_check` 兩個操作。兩者都以 64 位元無號整數為引數；`filter_check` 回傳布林值，而 `filter_insert` 不回傳值，但會修改 SBBF。

`filter_insert` 操作首先使用引數的最高 32 位元來選取要操作的區塊。將引數稱為「`h`」，並回想「`z`」表示區塊的數量。接著，依下列方式選出要操作的區塊編號 `i`，其範圍為 `0` 到 `z-1`（含）：

```c
unsigned int64 h_top_bits = h >> 32;
unsigned int64 z_as_64_bit = z;
unsigned int32 i = (h_top_bits * z_as_64_bit) >> 32;
```

第一行從 `h` 擷取最高 32 位元，並將其指定給一個 64 位元無號整數。第二行較為簡單：它只是把一個 64 位元無號值設為與 32 位元無號值 `z` 相同。讓 `h_top_bits` 與 `z_as_64_bit` 都是 64 位元值的目的，是使兩者的乘積也是 64 位元值。乘積在第三行計算，然後把最高 32 位元擷取到值 `i` 中，i 即為將被操作之區塊的索引。

選出 `i` 之後，`filter_insert` 會以 `h` 的最低 32 位元作為引數，對區塊 `i` 呼叫 `block_insert`。

將最高 32 位元轉換為介於 `0` 到 `z-1`（含）之間整數的技巧，避免了通常很慢的模運算（modulo operation）。這個技巧可見於 [Kenneth A. Ross 於 2006 年發表的 IBM 研究報告〈Efficient Hash Probes on Modern Processors〉](
https://domino.research.ibm.com/library/cyberdig.nsf/papers/DF54E3545C82E8A585257222006FD9A2/$File/rc24100.pdf)

`filter_check` 操作使用與 `filter_insert` 相同的方法選出要操作的區塊，然後以引數的最低 32 位元作為引數，對該區塊呼叫 `block_check`，並回傳結果。

在下方的偽程式碼中，取模運算子以 C 語言的「`%`」運算子表示。「`>>`」運算子用來表示將無號 64 位元整數轉換為只包含最高 32 位元的無號 32 位元整數；而 C 的轉型運算子「`(unsigned int32)`」用來表示將無號 64 位元整數轉換為只包含最低 32 位元的無號 32 位元整數。

```
void filter_insert(SBBF filter, unsigned int64 x) {
  unsigned int64 i = ((x >> 32) * filter.numberOfBlocks()) >> 32;
  block b = filter.getBlock(i);
  block_insert(b, (unsigned int32)x)
}
```

```
boolean filter_check(SBBF filter, unsigned int64 x) {
  unsigned int64 i = ((x >> 32) * filter.numberOfBlocks()) >> 32;
  block b = filter.getBlock(i);
  return block_check(b, (unsigned int32)x)
}
```

區塊的使用方式來自 Putze 等人的 [《快取、雜湊與空間高效的 Bloom 過濾器》（Cache-, Hash- and Space-Efficient Bloom filters）](http://algo2.iti.kit.edu/documents/cacheefficientbloomfilters-jea.pdf)。

若要對任意 Parquet 型別的值使用 SBBF，我們會對該值套用雜湊函數（hash function）。撰寫本文時使用的是 [xxHash](https://cyan4973.github.io/xxHash/)，採用種子（seed）為 0 的 XXH64 函式，[依循 0.1.1 版的規格](https://github.com/Cyan4973/xxHash/blob/v0.7.0/doc/xxhash_spec.md)。

#### SBBF 的大小規劃 {#sizing-an-sbbf}

SBBF 中的 `check` 操作，對於從未被插入 SBBF 的引數，可能會回傳 `true`。這些情況稱為「誤判為正」（false positive）。「誤判為正機率」（false positive probability）是指：任一從未被 `insert` 到 SBBF 中的雜湊值，使 `check` 回傳 `true`（即誤判為正）的機率。此機率並沒有簡單的封閉形式計算方式，以下是一個例子：

使用 1024 個區塊、並已 `insert` 了 26,214 個雜湊值的過濾器，其誤判為正機率約為 1.26%。這 1024 個區塊各佔 256 位元的空間，因此總空間用量為 262,144 位元。也就是說，位元空間與雜湊值的比例為 10 比 1。加入更多雜湊值會增加分母、降低比例，進而提高誤判為正的機率。例如，插入兩倍數量的雜湊值（52,428 個），每個已插入雜湊值所對應的位元空間比例會降為 5 比 1，誤判為正機率提高到 18%。插入一半數量的雜湊值（13,107 個），每個已插入雜湊值所對應的位元空間比例會升為 20 比 1，誤判為正機率則降到 0.04%。

以下是達成特定誤判為正率所需比例的一些範例值：

| 每次 `insert` 的位元空間 | 誤判為正機率 |
| -------------------------- | -------------------------- |
|                        6.0 | 10 %                       |
|                       10.5 |  1 %                       |
|                       16.9 |  0.1 %                     |
|                       26.4 |  0.01 %                    |
|                       41   |  0.001 %                   |

#### 檔案格式 {#file-format}

每個多區塊 Bloom filter 只需對應一個欄區塊（column chunk）。多區塊 Bloom filter 的資料由 Bloom filter 標頭（header）接著 Bloom filter 位元集（bitset）組成。Bloom filter 標頭會以位元組為單位編碼位元集的大小，讀取端據此讀取位元集。

以下是 Thrift 中的 Bloom filter 定義：


```
/** Block-based algorithm type annotation. **/
struct SplitBlockAlgorithm {}
/** The algorithm used in Bloom filter. **/
union BloomFilterAlgorithm {
  /** Block-based Bloom filter. **/
  1: SplitBlockAlgorithm BLOCK;
}

/** Hash strategy type annotation. xxHash is an extremely fast non-cryptographic hash
 * algorithm. It uses the 64-bit version of xxHash.
 **/
struct XxHash {}

/** 
 * The hash function used in Bloom filter. This function takes the hash of a column value
 * using plain encoding.
 **/
union BloomFilterHash {
  /** xxHash Strategy. **/
  1: XxHash XXHASH;
}

/**
 * The compression used in the Bloom filter.
 **/
struct Uncompressed {}
union BloomFilterCompression {
  1: Uncompressed UNCOMPRESSED;
}

/**
  * Bloom filter header is stored at beginning of Bloom filter data of each column
  * and followed by its bitset.
  **/
struct BloomFilterHeader {
  /** The size of bitset in bytes. **/
  1: required i32 numBytes;
  /** The algorithm for setting bits. **/
  2: required BloomFilterAlgorithm algorithm;
  /** The hash function used for Bloom filter. **/
  3: required BloomFilterHash hash;
  /** The compression used in the Bloom filter. **/
  4: required BloomFilterCompression compression;
}

struct ColumnMetaData {
  ...
  /** Byte offset from beginning of file to Bloom filter data. **/
  14: optional i64 bloom_filter_offset;

  /** Size of Bloom filter data including the serialized header, in bytes.
   * Added in 2.10 so readers may not read this field from old files and
   * it can be obtained after the BloomFilterHeader has been deserialized.
   * Writers should write this field so readers can read the bloom filter
   * in a single I/O.
   */
  15: optional i32 bloom_filter_length;
}

```

Bloom filter 依列群組（row group）分組，每欄的資料順序與檔案的結構描述（schema）相同。Bloom filter 資料可以儲存在所有列群組之後、page index 之前。檔案配置如下：
 ![檔案配置 - Bloom filter footer](../images/FileLayoutBloomFilter2.png)

或者，Bloom filter 也可以儲存在列群組之間，檔案配置如下：
 ![檔案配置 - Bloom filter footer](../images/FileLayoutBloomFilter1.png)

#### 加密 {#encryption}
對於包含敏感資料的欄，Bloom filter 會洩露部分敏感資訊，例如某個值是否存在。因此，敏感資料欄的 Bloom filter 應以該欄的金鑰加密；其他（非敏感）欄的 Bloom filter 則不需要加密。

Bloom filter 有兩個可序列化的模組：Bloom filter 標頭（即 BloomFilterHeader Thrift 結構及其內部欄位），以及位元集（Bitset）。標頭結構由 Thrift 序列化後寫入檔案輸出串流；其後接著序列化後的位元集。

對於敏感欄中的 Bloom filter，兩個模組在序列化之後都會先加密，再寫入檔案。加密使用 AES GCM 加密法，搭配同一個欄金鑰，但 AAD 的模組類型不同：「BloomFilter Header」（8）與「BloomFilter Bitset」（9）。如 Parquet 加密規格所述，加密緩衝區的長度會寫在緩衝區之前。
