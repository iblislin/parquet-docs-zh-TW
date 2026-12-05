---
title: "加密（Encryption）"
linkTitle: "加密"
weight: 1
---

包含敏感資訊的 Parquet 檔案，可以透過模組化加密機制（modular encryption）加以保護。此機制會同時加密並認證檔案的資料與中繼資料，同時仍允許 Parquet 的一般功能，例如 columnar projection、謂詞下推、編碼與壓縮。

## 1 問題陳述 {#1-problem-statement}
現有的資料保護方案（例如整檔加密、儲存端加密，或使用具加密功能的儲存用戶端）都可以套用到 Parquet 檔案，但各自存在安全性或效能上的問題。若將加密機制整合到 Parquet 格式中，便能在資料安全性、處理速度與加密粒度之間取得最佳組合。

## 2 目標 {#2-goals}
1. 透過加密保護 Parquet 的資料與中繼資料，同時允許選擇性讀取（columnar projection、謂詞下推）。
2. 實作「用戶端」（client-side）加密與解密（儲存用戶端）。儲存伺服器不得看到明文的資料、中繼資料或加密金鑰。
3. 利用認證加密（authenticated encryption），讓用戶端能檢查取回之資料的完整性，確保檔案（或檔案的部分內容）未被替換成錯誤版本，或以其他方式遭竄改。
4. 讓不同的欄與 footer（檔尾）使用不同的加密金鑰。
5. 允許部分加密，只加密含有敏感資料的欄。
6. 與 Parquet 支援的所有壓縮與編碼機制相容。
7. 支援多種加密演算法，以符合不同的安全性與效能需求。
8. 提供兩種中繼資料保護模式：
    * 完整保護檔案中繼資料
    * 部分保護檔案中繼資料，讓舊版讀取端能存取加密檔案中未加密的欄。
9. 將加密的額外負擔降到最低，包括加密後檔案的大小，以及寫入與讀取操作的吞吐量。


## 3 技術方法 {#3-technical-approach}
Parquet 檔案由分別序列化的元件組成：頁（page）、頁標頭（page header）、column indexes、offset indexes、Bloom filter 標頭與位元集（bitset），以及 footer。Parquet 加密機制將它們稱為「模組」（modules），並分別加密每個模組。如此一來，便可以先取得並解密 footer、找出所需頁的偏移量、取回這些頁並解密資料。本文件中，「footer」一詞一律指 Parquet 一般的 footer，也就是 `FileMetaData` 結構及其巢狀欄位（列群組與欄區塊）。

檔案加密十分彈性：每一欄與 footer 可以使用相同的金鑰加密、使用不同的金鑰加密，或完全不加密。

欄頁經壓縮後的結果，會在寫入輸出串流之前先加密。加密欄的欄區塊（column chunk）會新增一個 Thrift 結構，其中包含欄的加密中繼資料（crypto metadata）。此中繼資料提供欄加密金鑰的相關資訊。

Thrift 結構序列化後的結果，會在寫入輸出串流之前加密。

檔案 footer 可以加密，也可以保留為明文。在加密 footer 模式下，檔案中會新增一個含有檔案加密中繼資料的 Thrift 結構。此中繼資料提供檔案加密演算法與 footer 加密金鑰的相關資訊。

在明文 footer 模式下，footer 結構的內容保持可見，並加上簽章以驗證其完整性。新的 footer 欄位會保存檔案加密演算法與 footer 簽章金鑰的資訊。

對於加密欄，以下模組一律使用同一個欄金鑰加密：頁與頁標頭（包括字典頁與資料頁）、column indexes、offset indexes、Bloom filter 標頭與位元集。若欄金鑰與 footer 加密金鑰不同，欄中繼資料會被分別序列化，並以欄金鑰加密。在此情況下，欄中繼資料也視為一個模組。

## 4 加密演算法與金鑰 {#4-encryption-algorithms-and-keys}
Parquet 加密演算法以標準的 AES 密碼（cipher）進行對稱加密。Intel 及其他具備密碼運算硬體加速功能（「AES-NI」）的 CPU 都支援 AES，例如 Java 程式（透過 HotSpot 自動利用）或 C++ 程式（透過 OpenSSL 的 EVP-* 函式）都可以利用此功能。Parquet 支援所有標準的 AES 金鑰長度：128、192 與 256 位元。

最初實作了兩種演算法：一種基於 AES 的 GCM 模式，另一種則基於 GCM 與 CTR 模式的組合。

### 4.1 Parquet 使用的 AES 模式 {#41-aes-modes-used-in-parquet}

#### 4.1.1 AES GCM {#411-aes-gcm}
AES GCM 是一種認證加密。除了資料機密性（加密）之外，它還支援兩個層級的完整性驗證（認證）：資料本身（預設），以及資料加上選用的 AAD（「additional authenticated data」，附加認證資料）。認證使我們能驗證資料是否遭到竄改。AAD 是一段與資料一同被認證的自由文字。例如，使用者可以把檔名與其版本（或建立時間戳記）作為 AAD 輸入，以驗證檔案是否已被替換為較舊的版本。Parquet 如何建立與使用 AAD 的細節，請見第 4.4 節。

#### 4.1.2 AES CTR {#412-aes-ctr}
AES CTR 是一般的（未認證）加密法。它比 GCM 快，因為它不執行完整性驗證，也不計算認證標籤（authentication tag）。事實上，GCM 是 CTR 加密法加上一個稱為 GMAC 的認證層。對於沒有 AES 硬體加速的應用程式（例如 Java 9 之前的 Java 版本），若願意在內容驗證上做出讓步，CTR 加密法可以提升加解密的吞吐量。

#### 4.1.3 Nonce 與 IV {#413-nonces-and-ivs}
GCM 與 CTR 加密法都要求每個加密串流都提供唯一的向量。本文件中，GCM 加密的唯一輸入稱為 nonce（「number used once」，即「僅使用一次的數字」）。CTR 加密的唯一輸入則稱為 IV（「initialization vector」，初始化向量），由兩部分組成：一個 nonce 與一個初始計數器（counter）欄位。

Parquet 加密採用 NIST SP 800-38D 文件第 8.2.2 節所定義、以 RBG（隨機位元產生器，random bit generator）為基礎的 nonce 建構方式。對每個加密模組，Parquet 會產生一個長度為 12 位元組（96 位元）的唯一 nonce。注意：NIST 規格將 Parquet 加密設計中稱為「nonce」的東西稱為「IV」。


#### 4.1.4 呼叫次數上限 {#414-invocation-limit}
根據 NIST SP 800-38D 文件第 8.3 節，「認證加密函式的呼叫總次數不得超過 2^32，包括所有 IV 長度，以及使用給定金鑰的認證加密函式的所有實例」。此限制與「IV 與金鑰的唯一性要求」有關（NIST 規格第 8 節），「若任一 IV 曾被重複使用，實作即可能有漏洞」。「遵守此要求對 GCM 的安全性至關重要」。

Parquet 檔案中佔大多數的模組是頁標頭與資料頁（data page）。因此，依照 NIST 規格，一把加密金鑰用於模組加密的總次數不得超過 2^32。由於每個資料頁需要兩次模組加密（標頭與資料），實務上這表示每把金鑰最多只能用於 2^31 個頁。在使用多把金鑰（footer 金鑰與欄金鑰）加密的 Parquet 檔案中，呼叫次數的限制會分別套用於每一把金鑰。

當 Parquet 寫入實作運行於較大的系統中時，任一特定實作很可能缺乏足夠的上下文，無法在整個系統範圍內強制執行金鑰呼叫次數的限制。因此，較高層的系統本身必須妥善安排，為各個寫入實例提供適當的金鑰。

Parquet 寫入實作應為每把加密金鑰保留一個本地的呼叫計數器。若計數器超過 2^32，實作應回傳錯誤，且不再產生密文區塊（cipherblock）。雖然這無法強制執行系統範圍的上限，但在分散式系統中，若系統會把不同的金鑰提供給不同節點（或在每個節點產生唯一金鑰），此機制仍有幫助。

### 4.2 Parquet 加密演算法 {#42-parquet-encryption-algorithms}

#### 4.2.1 AES_GCM_V1 {#421-aes_gcm_v1}
此 Parquet 演算法以 GCM 加密法加密所有模組，且不做填補（padding）。AES GCM 加密法必須由密碼學提供者（cryptographic provider）依照 NIST SP 800-38D 規格實作。

在 Parquet 中，GCM 加密法的輸入為加密金鑰、12 位元組的 nonce、明文，以及 AAD。輸出為長度與明文相同的密文，以及用於驗證密文與 AAD 完整性的 16 位元組認證標籤。


#### 4.2.2 AES_GCM_CTR_V1 {#422-aes_gcm_ctr_v1}

在此 Parquet 演算法中，除頁以外的所有模組都以 GCM 加密法加密，如上所述。頁則以不做填補的 CTR 加密法加密。如此一來，便能更快地加解密大部分的資料，同時仍能驗證中繼資料的完整性，並確保檔案未被替換為錯誤的版本。然而，對頁資料的竄改可能不會被察覺。AES CTR 加密法必須由密碼學提供者依照 NIST SP 800-38A 規格實作。

在 Parquet 中，CTR 加密法的輸入為加密金鑰、16 位元組的 IV 與明文。IV 由 12 位元組的 nonce 與 4 位元組的初始計數器欄位組成。初始計數器欄位的前 31 個位元設為 0，最後一個位元設為 1。輸出為長度與明文相同的密文。

### 4.3 金鑰中繼資料 {#43-key-metadata}
目前業界存在各式各樣管理加密金鑰的服務與工具。公有雲提供不同的金鑰管理服務（KMS），而企業的 IT 系統則是自行開發專屬的金鑰管理器，或採用開放原始碼工具進行地端部署。除了管理工具的多樣性之外，金鑰本身的產生與處理方式也有許多種（在 KMS 內產生資料金鑰，或在資料加密時於本地產生；僅使用資料金鑰，或使用主鑰加密資料金鑰；把加密後的金鑰材料儲存在資料檔案內，或儲存在另一個位置；等等）。此外，控制加密金鑰存取所需的授權與憑證方法也種類繁多。

Parquet 並不限於單一的 KMS、金鑰產生或包裝（wrapping）方法，或授權服務。相反地，Parquet 為開發者提供一個簡單的介面，可用於實作任何金鑰管理方案。對於每一個欄金鑰或 footer 金鑰，檔案寫入端都可以產生並傳入任意的 `key_metadata` 位元組陣列，此陣列會被儲存在檔案中。此欄位提供給檔案讀取端，以便還原金鑰。例如，key_metadata 可以保存下列序列化的內容：

   * 資料金鑰的字串 ID。可直接從 KMS 取回資料金鑰。
   * 加密後的資料金鑰，以及主鑰的字串 ID。資料金鑰是隨機產生的，並以主鑰加密。主鑰可以在 KMS 遠端用於加密，也可以在從 KMS 取得主鑰後於本地用於加密。主鑰輪替需要修改資料檔案的 footer。
   * 資料金鑰在 Parquet 資料檔案中的短 ID（計數器）。資料金鑰以上述某一種選項、使用主鑰加密，但產生的金鑰材料會獨立儲存在資料檔案之外，並透過計數器與檔案路徑取回。主鑰輪替不需要修改資料檔案。

金鑰中繼資料也可以為空。此情況是指加密金鑰完全由呼叫端程式碼管理，並明確傳給 Parquet 讀取端，用於檔案 footer 與每個加密欄。

### 4.4 附加認證資料（Additional Authenticated Data） {#44-additional-authenticated-data}
AES GCM 加密法能防止密文內的位元組被替換，但若沒有 AAD，它無法防止某個密文被另一個（以相同金鑰加密的）密文替換。Parquet 模組化加密利用 AAD，防止在檔案內或檔案之間交換（以 AES GCM 加密的）密文模組。Parquet 也能防止整個檔案被交換，例如以舊版本替換檔案，或以另一個資料表分區替換某個分區。AAD 的建構方式是為了反映檔案及檔案內各模組的身分。

Parquet 由兩個部分建構模組的 AAD：選用的 AAD 前綴（prefix），即使用者為檔案提供的字串；以及 AAD 後綴（suffix），即在檔案內為每個以 GCM 加密的模組在內部建構的部分。AAD 前綴應反映有助於偵測檔案交換的目標身分（一個簡單的例子是：資料表名稱加上日期與分區，例如「employees_23May2018.part0」）。AAD 後綴則反映檔案內各模組的內部身分，例如可防止以列群組（row group） 1 中同一欄的頁，替換列群組 0 中的欄頁。模組的 AAD 即為前綴與後綴兩部分的直接串接。

#### 4.4.1 AAD 前綴 {#441-aad-prefix}
檔案交換可以透過 AAD 前綴字串來防止。此字串可唯一識別檔案，使其能與同一資料集（資料表）中的舊版本檔案，或其他分區檔案區分開來。寫入端可在建立檔案時選擇性地傳入此字串。若有提供，AAD 前綴會儲存在檔案中的 `aad_prefix` 欄位，並提供給讀取端。此欄位不加密。若使用者不希望在檔案內保留檔案身分，寫入端程式碼可以明確要求 Parquet 不儲存 AAD 前綴。如此一來，aad_prefix 欄位會留空；AAD 前綴必須完全由呼叫端程式碼管理，並在讀取每個檔案時明確提供給 Parquet 讀取端。

防止整個檔案被交換的機制是選用的。它預設不啟用，因為需要寫入端產生並傳入 AAD 前綴。

讀取以 AAD 前綴建立的檔案時，讀取端應能透過與目標資料表名稱等進行比對，來驗證前綴（即檔案身分），比對所依循的慣例則由組織訂定。由多個分區檔案組成的資料集，讀取端可透過檢查檔案數量與每個檔案的 AAD 前綴，來驗證資料集的完整性。例如，一個需要處理 5 月 23 日版本之員工資料表的讀取端，依照慣例得知每個對應的資料表檔案，其 AAD 前綴必須是「employees_23May2018.partN」。若某檔案的 AAD 前綴為「employees_23May2018.part0」，讀取端便知道它沒有問題；但若前綴是「employees_23May2016.part0」或「contractors_23May2018.part0」，則該檔案有誤。讀取端還應知道資料表分區的數量，並驗證從 0 到 N-1 的所有分區檔案（前綴）都存在。

#### 4.4.2 AAD 後綴 {#442-aad-suffix}
模組 AAD 的後綴部分，可防止檔案內的模組被交換。它也能防止檔案之間的模組交換，即加密金鑰被重複用於多個檔案，且寫入端未為每個檔案提供唯一 AAD 前綴的情況。

與 AAD 前綴不同，後綴是由 Parquet 在內部依下列各部分直接串接而建構的：
1. [所有模組] 內部檔案識別碼：為每個檔案產生的隨機位元組陣列（長度由實作定義）
2. [所有模組] 模組類型（1 位元組）
3. [除 footer 外的所有模組] 列群組序號（2 位元組的 short，小端序）
4. [除 footer 外的所有模組] 欄序號（2 位元組的 short，小端序）
5. [僅限資料頁與其標頭] 頁序號（2 位元組的 short，小端序）

定義的模組類型如下：

   * Footer (0)
   * ColumnMetaData (1)
   * Data Page (2)
   * Dictionary Page (3)
   * Data Page Header (4)
   * Dictionary Page Header (5)
   * ColumnIndex (6)
   * OffsetIndex (7)
   * BloomFilter Header (8)
   * BloomFilter Bitset (9)


|                      | 內部檔案 ID | 模組類型 | 列群組序號 | 欄序號 | 頁序號 |
|----------------------|------------------|-------------|-------------------|----------------|-------------|
| Footer               |       是        |   是 (0)   |        否         |      否        |     否      |
| ColumnMetaData       |       是        |   是 (1)   |        是        |      是       |     否      |
| Data Page            |       是        |   是 (2)   |        是        |      是       |     是     |
| Dictionary Page      |       是        |   是 (3)   |        是        |      是       |     否      |
| Data Page Header     |       是        |   是 (4)   |        是        |      是       |     是     |
| Dictionary Page Header|      是        |   是 (5)   |        是        |      是       |     否      |
| ColumnIndex          |       是        |   是 (6)   |        是        |      是       |     否      |
| OffsetIndex          |       是        |   是 (7)   |        是        |      是       |     否      |
| BloomFilter Header   |       是        |   是 (8)   |        是        |      是       |     否      |
| BloomFilter Bitset   |       是        |   是 (9)   |        是        |      是       |     否      |



## 5. 檔案格式 {#5-file-format}

### 5.1 加密模組的序列化 {#51-encrypted-module-serialization}
除欄頁以外的所有模組都以 GCM 加密法加密。在 AES_GCM_V1 演算法中，欄頁也以 AES GCM 加密。對每個模組而言，GCM 加密緩衝區由 nonce、密文與標籤組成，詳見演算法章節。加密緩衝區的長度（4 位元組，小端序）會先寫入輸出串流，接著才寫入緩衝區本身。

|長度（4 位元組） | nonce（12 位元組） | 密文（長度減 28 位元組） | 標籤（16 位元組） |
|-----------------|------------------|------------------------------|----------------|


在 AES_GCM_CTR_V1 演算法中，欄頁以 AES CTR 加密。對每個頁而言，CTR 加密緩衝區由 nonce 與密文組成，詳見演算法章節。加密緩衝區的長度（4 位元組，小端序）會先寫入輸出串流，接著才寫入緩衝區本身。

|長度（4 位元組） | nonce（12 位元組） | 密文（長度減 12 位元組） |
|-----------------|------------------|------------------------------|


### 5.2 加密結構 {#52-crypto-structures}
Parquet 檔案加密演算法是由下列 Thrift 結構的 union 所指定：

```c
struct AesGcmV1 {
  /** AAD prefix **/
  1: optional binary aad_prefix

  /** Unique file identifier part of AAD suffix **/
  2: optional binary aad_file_unique
  
  /** In files encrypted with AAD prefix without storing it,
   * readers must supply the prefix **/
  3: optional bool supply_aad_prefix
}

struct AesGcmCtrV1 {
  /** AAD prefix **/
  1: optional binary aad_prefix

  /** Unique file identifier part of AAD suffix **/
  2: optional binary aad_file_unique
  
  /** In files encrypted with AAD prefix without storing it,
   * readers must supply the prefix **/
  3: optional bool supply_aad_prefix
}

union EncryptionAlgorithm {
  1: AesGcmV1 AES_GCM_V1
  2: AesGcmCtrV1 AES_GCM_CTR_V1
}
```

若寫入端提供了 AAD 前綴，它會用於加密檔案，並儲存在 `aad_prefix` 欄位中。然而，寫入端可以要求 Parquet 不要把前綴儲存在檔案中。在此情況下，不會設定 `aad_prefix` 欄位，而是將 `supply_aad_prefix` 欄位設為 _true_，以告知讀取端必須提供此檔案的 AAD 前綴，才能將其解密。

列群組序號是計算 AAD 後綴所需的，設定於 RowGroup 結構中：

```c
struct RowGroup {
...
  /** Row group ordinal in the file **/
  7: optional i16 ordinal
}
```

此欄位的完整性由 footer（FileMetaData）的認證加密所保護。因此，讀取端實作可以使用本地的列群組計數器（序號），或 `RowGroup.ordinal` 欄位，作為 AAD 後綴計算的輸入。當不同的讀取執行緒處理同一個 parquet 檔案中的不同列群組時，後者的選項可能較有幫助。

加密欄的每個 ColumnChunk 都會設定 `crypto_metadata` 欄位。ColumnCryptoMetaData 是一個 union，實際使用的結構取決於該欄是以 footer 加密金鑰加密，還是以欄專屬金鑰加密。若為後者，則可以指定金鑰中繼資料。

```c
struct EncryptionWithFooterKey {
}

struct EncryptionWithColumnKey {
  /** Column path in schema **/
  1: required list<string> path_in_schema
  
  /** Retrieval metadata of column encryption key **/
  2: optional binary key_metadata
}

union ColumnCryptoMetaData {
  1: EncryptionWithFooterKey ENCRYPTION_WITH_FOOTER_KEY
  2: EncryptionWithColumnKey ENCRYPTION_WITH_COLUMN_KEY
}

struct ColumnChunk {
...
  /** Crypto metadata of encrypted columns **/
  8: optional ColumnCryptoMetaData crypto_metadata
}
```


### 5.3 敏感中繼資料的保護 {#53-protection-of-sensitive-metadata}
Parquet 檔案的 footer 及其巢狀結構包含敏感資訊，從機密資料（欄統計資訊）到攻擊者可能利用的其他資訊（例如結構描述、num_values、key_value_metadata、encoding 與 crypto_metadata）都有。當 footer 與機密欄以相同金鑰加密時，這些資訊會自動受到保護。在其他情況下（例如欄與 footer 以不同金鑰加密，或欄加密而 footer 不加密），則需要額外的措施，來保護檔案 footer 中與欄相關的資訊。在這些情況下，`ColumnMetaData` 結構會分別進行 Thrift 序列化，並以欄專屬金鑰加密，從而保護欄統計資訊與其他中繼資料。欄中繼資料模組以 GCM 加密法加密，依第 5.1 節的說明序列化，並儲存在 `ColumnChunk` 中的 `optional binary encrypted_column_metadata` 欄位內。

```c
struct ColumnChunk {
...
  
  /** Column metadata for this chunk **/
  3: optional ColumnMetaData meta_data
..
  /** Crypto metadata of encrypted columns **/
  8: optional ColumnCryptoMetaData crypto_metadata
  
  /** Encrypted column metadata for this chunk **/
  9: optional binary encrypted_column_metadata
}
```


### 5.4 加密 footer 模式 {#54-encrypted-footer-mode}
對於含有敏感欄資料的檔案，良好的安全實務是不僅加密機密欄，也加密檔案 footer 中繼資料。如此可隱藏檔案的結構描述（schema）、列數、鍵值屬性、欄排序順序、加密欄的名稱，以及欄加密金鑰的中繼資料。

與 footer 使用相同金鑰加密的欄，必須將欄中繼資料保留在原本的位置，也就是 `ColumnChunk` 結構中的 `optional ColumnMetaData meta_data`。對於以欄專屬金鑰加密的欄，此欄位則不設定。改為將 `ColumnMetaData` 進行 Thrift 序列化，以欄金鑰加密，並寫入 `ColumnChunk` 結構中的 `encrypted_column_metadata` 欄位，詳見第 5.3 節。

經 Thrift 序列化的 `FileCryptoMetaData` 結構，會寫在加密 footer 之前。它包含檔案加密演算法與 footer 金鑰中繼資料的資訊。接著，此結構與加密 footer 的合併長度，以 4 位元組小端序（little-endian）整數寫入，後面再接上結尾的 magic string「PARE」。相同的 magic bytes 也會寫在檔案開頭（偏移量 0）。Parquet 讀取端會先讀取並檢查 magic string，才開始解析檔案。因此，加密 footer 模式使用新的 magic string（「PARE」），以指示讀取端在 footer 之前尋找檔案加密中繼資料，同時也讓舊版讀取端（預期「PAR1」位元組）立即得知它們無法解析此檔案。

```c
/** Crypto metadata for files with encrypted footer **/
struct FileCryptoMetaData {
  /** 
   * Encryption algorithm. This field is only used for files
   * with encrypted footer. Files with plaintext footer store algorithm id
   * inside footer (FileMetaData structure).
   */
  1: required EncryptionAlgorithm encryption_algorithm
    
  /** Retrieval metadata of key used for encryption of footer, 
   *  and (possibly) columns **/
  2: optional binary key_metadata
}
```

 ![檔案配置 - 加密 footer](../../images/FileLayoutEncryptionEF.png)
 

### 5.5 明文 footer 模式 {#55-plaintext-footer-mode}
此模式允許舊版 Parquet（在支援加密之前發布）存取加密檔案中未加密的欄，代價是這些檔案中某些中繼資料欄位不受保護。

在某些組織中，若部分框架暫時無法升級到新版 Parquet 函式庫，明文 footer 模式便能在過渡期間發揮作用。資料寫入端會升級並以新版 Parquet 執行，以此模式產生加密檔案。處理敏感資料的資料讀取端也會升級到新版 Parquet 函式庫。但不需要敏感欄的其他讀取端，則可以繼續使用舊版 Parquet。它們將能存取加密檔案中的明文欄。若舊版讀取端嘗試存取具有明文 footer 之加密檔案中的敏感欄資料，就會發生例外，更具體地說，是在加密的頁標頭結構上發生 Thrift 解析例外。再次強調，對加密檔案使用舊版 Parquet 讀取端只是暫時的解決方案。

在明文 footer 模式下，所有欄的 `ColumnChunk` 結構中都會設定 `optional ColumnMetaData meta_data`，但敏感（加密）欄的統計資訊會被移除。新版讀取端持有欄金鑰，即可取得這些統計資訊：它們會解密第 5.3 節所述的 `encrypted_column_metadata` 欄位，並解析其中內容，以取得統計資訊及其他所有欄中繼資料值。舊版讀取端並不知道這個加密中繼資料欄位，它們會照常解析一般（明文）欄位。雖然它們無法讀取加密欄的資料，但仍會讀取這些欄的中繼資料，以擷取加密欄資料的偏移量與大小，供欄區塊向量化（vectorization）使用。

明文 footer 會加上簽章，以防止 `FileMetaData` 的內容遭竄改。footer 簽章的做法是：使用 footer 簽章金鑰，並依第 4.4 節的說明建構 AAD，以 AES GCM 演算法加密序列化後的 `FileMetaData` 結構。檔案中只儲存 nonce 與 GCM 標籤，以 28 位元組的固定長度陣列形式，緊接在 footer 本身之後寫入。密文則不儲存，因為讀取端驗證 footer 完整性時並不需要它。

| nonce（12 位元組） |  標籤（16 位元組） |
|------------------|-----------------|


明文 footer 模式會在 FileMetaData 結構中設定下列欄位：

```c
struct FileMetaData {
...
  /** 
   * Encryption algorithm. This field is set only in encrypted files
   * with plaintext footer. Files with encrypted footer store algorithm id
   * in FileCryptoMetaData structure.
   */
  8: optional EncryptionAlgorithm encryption_algorithm

  /** 
   * Retrieval metadata of key used for signing the footer. 
   * Used only in encrypted files with plaintext footer. 
   */ 
  9: optional binary footer_signing_key_metadata
}
```
 
`FileMetaData` 結構經 Thrift 序列化後寫入輸出串流。28 位元組的 footer 簽章寫在明文 footer 之後，接著是一個 4 位元組小端序整數，其內容為 footer 與其簽章的合併長度。檔案結尾寫入結尾 magic string「PAR1」，相同的 magic string 也寫在檔案開頭（偏移量 0）。明文 footer 模式的 magic bytes 為「PAR1」，以允許舊版讀取端讀取不含加密欄的檔案投影（projection）。

 ![檔案配置 - 加密 footer](../../images/FileLayoutEncryptionPF.png)

## 6. 加密額外負擔 {#6-encryption-overhead}
Parquet 模組化加密的大小額外負擔可以忽略不計，因為大多數的加密操作都是在頁（Parquet 資料儲存與壓縮的最小單位）上進行。額外負擔的數量級約為：每約 30,000 位元組的原始資料增加 1 位元組。此數字是把頁的加密額外負擔（nonce + 標籤 + 長度 = 32 位元組）與預設頁大小（1 MB）相比較計算出來的。這只是粗略的估計，會隨加密演算法（AES_GCM_CTR_V1 沒有 16 位元組的標籤）、頁設定，以及資料編碼／壓縮方式而改變。

Parquet 模組化加密的吞吐量額外負擔，取決於 AES 加密是以軟體還是硬體執行。兩種情況下，都是對完整的頁（約 1MB 的緩衝區），而非對小得多的個別資料值進行加密，才能讓 AES 發揮最高速度。
