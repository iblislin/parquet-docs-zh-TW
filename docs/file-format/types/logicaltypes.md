---
title: "邏輯型別"
linkTitle: "邏輯型別"
weight: 5
---

邏輯型別（Logical Types）用來擴充 Parquet 能夠儲存的型別，方法是說明基本型別（primitive type）應該如何被解讀。這讓基本型別的集合維持在最小範圍，並能重複使用 Parquet 高效率的編碼。例如，字串是以基本型別 `BYTE_ARRAY` 搭配 `STRING` 註記（annotation）來儲存的。

本檔案包含所有邏輯型別的規格。

### 中繼資料（Metadata） {#metadata}

Parquet 格式的 `LogicalType` 會儲存型別註記。此註記可能需要額外的中繼資料欄位，以及這些欄位的規則。

邏輯型別註記還有一種較舊的表示法，稱為 `ConvertedType`。為了與舊檔案保持相容，讀取端應以與 `ConvertedType` 相同的方式解讀 `LogicalTypes`；寫入端則應依照明確定義的轉換規則，在中繼資料中填入 `ConvertedType`。

### 相容性（Compatibility） {#compatibility}

#### ConvertedType {#convertedtype}

中繼資料的 Thrift 定義中，邏輯型別有兩個欄位：`ConvertedType` 與 `LogicalType`。`ConvertedType` 是所有可用註記的列舉（enum）。由於 Thrift 的列舉無法帶有額外的型別參數，要定義這類額外參數就很笨拙，例如小數的刻度（scale）與精確度（precision）（這些是 SchemaElement 上額外的 32 位元整數欄位，且只與小數有關），或是 Timestamp 型別的時間單位與 UTC 調整旗標。為了解決這個問題，中繼資料中引入了一種新的邏輯型別表示法，用來取代 `ConvertedType`：`LogicalType`。新表示法是邏輯型別結構（struct）的聯合（union），因此 API 更有彈性，邏輯型別可以帶有型別參數。

`ConvertedType` 已被棄用。然而，為了與舊的寫入器保持相容，Parquet 讀取端在沒有 `LogicalType` 註記時，應能讀取並解讀 `ConvertedType` 註記。Parquet 寫入器在適用時必須一律寫入 `LogicalType` 註記，同時也必須寫入對應的 `ConvertedType` 註記（若有的話），以便與舊的讀取端保持相容。

#### 不支援的邏輯型別（Unsupported Logical Types） {#unsupported-logical-types}

讀取由較新的寫入器寫出的檔案時，若某欄位含有無法辨識的邏輯型別，或無法辨識的邏輯型別與實體型別（physical type）組合，讀取端應忽略該欄位的邏輯型別註記與欄位排序（column order）。只應使用實體型別資訊來處理該欄位的資料。

各個註記的相容性考量，已在對應的章節中說明。

## 字串型別（String Types） {#string-types}

### STRING {#string}

`STRING` 只能用來註記 `BYTE_ARRAY` 基本型別，並表示該位元組陣列應被解讀為以 UTF-8 編碼的字元字串。

`STRING` 字串所使用的排序順序是無號逐位元組比較（unsigned byte-wise comparison）。

*相容性*

`STRING` 對應到 `UTF8` ConvertedType。

### ENUM {#enum}

`ENUM` 註記 `BYTE_ARRAY` 基本型別，表示該值是由其他資料模型（例如 Thrift、Avro、Protobuf）中的列舉型別（enumerated type）轉換而來。若應用程式所使用的資料模型沒有原生的列舉型別，應將帶有 `ENUM` 註記的欄位解讀為以 UTF-8 編碼的字串。

`ENUM` 值所使用的排序順序是無號逐位元組比較。

### UUID {#uuid}

`UUID` 註記 16 位元組的 `FIXED_LEN_BYTE_ARRAY` 基本型別。其值以大端序（big-endian）編碼，因此 `00112233-4455-6677-8899-aabbccddeeff` 會被編碼為位元組 `00 11 22 33 44 55 66 77 88 99 aa bb cc dd ee ff`（此範例取自 [Wikipedia 的 UUID 頁面][wiki-uuid]）。

`UUID` 值所使用的排序順序是無號逐位元組比較。

[wiki-uuid]: https://en.wikipedia.org/wiki/Universally_unique_identifier

## 數值型別（Numeric Types） {#numeric-types}

### 有號整數（Signed Integers） {#signed-integers}

`INT` 註記可用來指定儲存值的最大位元數。此註記有兩個參數：位元寬度（bit width）與正負號（sign）。允許的位元寬度值為 `8`、`16`、`32`、`64`，正負號可以是 `true` 或 `false`。對於有號整數，第二個參數應為 `true`，例如位元寬度為 8 的有號整數定義為 `INT(8, true)`。實作可以利用這些註記，在讀取資料時產生較小的記憶體內表示（in-memory representation）。

若儲存的值超過註記允許的最大值，其行為未被定義，由實作自行決定。實作不得寫入超過註記允許範圍的值。

`INT(8, true)`、`INT(16, true)` 與 `INT(32, true)` 必須註記 `int32` 基本型別，`INT(64, true)` 必須註記 `int64` 基本型別。若沒有其他註記，`INT(32, true)` 與 `INT(64, true)` 隱含於 `int32` 與 `int64` 基本型別之中，應被視為可選的。

有號整數型別所使用的排序順序是有號的。

### 無號整數（Unsigned Integers） {#unsigned-integers}

`INT` 註記也可用來指定無號整數型別，並同時指定儲存值的最大位元數。此註記有兩個參數：位元寬度與正負號。對於無號整數，第二個參數應為 `false`，例如位元寬度為 8 的無號整數定義為 `INT(8, false)`。實作可以利用這些註記，在讀取資料時產生較小的記憶體內表示。

若儲存的值超過註記允許的最大值，其行為未被定義，由實作自行決定。實作不得寫入超過註記允許範圍的值。

`INT(8, false)`、`INT(16, false)` 與 `INT(32, false)` 必須註記 `int32` 基本型別，`INT(64, false)` 必須註記 `int64` 基本型別。

無號整數型別所使用的排序順序是無號的。

### 已棄用的整數 ConvertedType {#deprecated-integer-convertedtype}

`INT_8`、`INT_16`、`INT_32` 與 `INT_64` 註記也可用來指定位元寬度為 8、16、32 或 64 的有號整數。

`INT_8`、`INT_16` 與 `INT_32` 必須註記 `int32` 基本型別，`INT_64` 必須註記 `int64` 基本型別。若沒有其他註記，`INT_32` 與 `INT_64` 隱含於 `int32` 與 `int64` 基本型別之中，應被視為可選的。

`UINT_8`、`UINT_16`、`UINT_32` 與 `UINT_64` 註記也可用來指定位元寬度為 8、16、32 或 64 的無號整數。

`UINT_8`、`UINT_16` 與 `UINT_32` 必須註記 `int32` 基本型別，`UINT_64` 必須註記 `int64` 基本型別。

*向後相容性：*

| ConvertedType | LogicalType |
|---------------|-------------|
| INT_8  | IntType (bitWidth = 8, isSigned = true) |
| INT_16 | IntType (bitWidth = 16, isSigned = true) |
| INT_32 | IntType (bitWidth = 32, isSigned = true) |
| INT_64 | IntType (bitWidth = 64, isSigned = true) |
| UINT_8  | IntType (bitWidth = 8, isSigned = false) |
| UINT_16 | IntType (bitWidth = 16, isSigned = false) |
| UINT_32 | IntType (bitWidth = 32, isSigned = false) |
| UINT_64 | IntType (bitWidth = 64, isSigned = false) |

*向前相容性：*

<table>
    <tr>
        <th colspan="3">LogicalType</th>
        <th>ConvertedType</th>
    </tr>
    <tr>
        <td rowspan="8">IntType</td>
        <td rowspan="4">isSigned</td>
        <td>bitWidth = 8</td>
        <td>INT_8</td>
    </tr>
    <tr>
        <td>bitWidth = 16</td>
        <td>INT_16</td>
    </tr>
    <tr>
        <td>bitWidth = 32</td>
        <td>INT_32</td>
    </tr>
    <tr>
        <td>bitWidth = 64</td>
        <td>INT_64</td>
    </tr>
    <tr>
        <td rowspan="4">!isSigned</td>
        <td>bitWidth = 8</td>
        <td>UINT_8</td>
    </tr>
    <tr>
        <td>bitWidth = 16</td>
        <td>UINT_16</td>
    </tr>
    <tr>
        <td>bitWidth = 32</td>
        <td>UINT_32</td>
    </tr>
    <tr>
        <td>bitWidth = 64</td>
        <td>UINT_64</td>
    </tr>
</table>

### DECIMAL {#decimal}

`DECIMAL` 註記表示任意精確度（arbitrary precision）的有號小數，其形式為 `unscaledValue * 10^(-scale)`。

基本型別儲存的是未縮放（unscaled）的整數值。對於 `BYTE_ARRAY` 與 `FIXED_LEN_BYTE_ARRAY`，未縮放的數字必須以大端序（big-endian byte order）的二補數（two's complement）編碼，最高有效位元組為第 0 個元素。刻度（scale）表示該值中位於小數點右側的位數，精確度（precision）則表示未縮放值所支援的最大位數。

若未指定，刻度為 0。刻度必須為零或不大於精確度的正整數。精確度為必填，且必須是非零的正整數。若精確度超過底層型別所能容納的範圍（見下文），即為錯誤。

`DECIMAL` 可用來註記下列型別：
* `int32`：適用於 1 &lt;= precision &lt;= 9
* `int64`：適用於 1 &lt;= precision &lt;= 18；precision &lt; 10 會產生警告
* `fixed_len_byte_array`：`precision` 受陣列大小限制。長度為 `n` 的陣列可儲存的十進位位數（base-10 digits）為 &lt;= `floor(log_10(2^(8*n - 1) - 1))`
* `byte_array`：`precision` 沒有上限，但必須指定。應使用儲存未縮放值所需的最少位元組數。

`DECIMAL` 值所使用的排序順序是所表示數值的有號比較。

若欄位使用 `int32` 或 `int64` 實體型別，則對整數值進行有號比較即可產生正確的排序。若實體型別為固定長度，則可以翻轉第一個位元組的最高有效位元（most-significant bit），再使用無號逐位元組比較，產生正確的排序。

*相容性*

為了與舊的讀取端保持相容，parquet-format 的實作應將 `DecimalType` 的精確度與刻度寫入中繼資料中對應的 SchemaElement 欄位。

### FLOAT16 {#float16}

`FLOAT16` 註記表示以 2 位元組 IEEE 小端序（little-endian）格式儲存的半精度浮點數。

用於以精確度換取較小佔用空間、並可能獲得較佳效能的情境。

此基本型別為 2 位元組的 `FIXED_LEN_BYTE_ARRAY`。

與 `FLOAT` 和 `DOUBLE` 相同，`FLOAT16` 的排序順序為有號，並對 NaN 與帶號零（signed zeros）做特別處理。寫入端應使用 IEEE754TotalOrder，以一致的方式處理這些邊界情況。詳見 [Thrift 定義](https://github.com/apache/parquet-format/blob/ec90dd4661ff1c4d77f06b5b5232c5aedf68ffc5/src/main/thrift/parquet.thrift) 中的 `ColumnOrder` 聯合。

## 時間相關型別（Temporal Types） {#temporal-types}

### DATE {#date}

`DATE` 用於不含時刻的邏輯日期型別。它必須註記一個 `int32`，其值儲存自 Unix 紀元（Unix epoch，1970 年 1 月 1 日）起算的天數。

`DATE` 所使用的排序順序是有號的。

### TIME {#time}

`TIME` 用於不含日期的邏輯時間型別，精確度可為毫秒、微秒或奈秒。
此型別有兩個型別參數：UTC 調整（`true` 或 `false`）與單位（`MILLIS`、`MICROS` 或 `NANOS`）。

單位為 `MILLIS` 的 `TIME` 用於毫秒精確度。它必須註記一個 `int32`，其值儲存自午夜起經過的毫秒數。

單位為 `MICROS` 的 `TIME` 用於微秒精確度。它必須註記一個 `int64`，其值儲存自午夜起經過的微秒數。

單位為 `NANOS` 的 `TIME` 用於奈秒精確度。它必須註記一個 `int64`，其值儲存自午夜起經過的奈秒數。

`TIME` 所使用的排序順序是有號的。

#### 已棄用的時間 ConvertedType {#deprecated-time-convertedtype}

`TIME_MILLIS` 是 `TIME` 邏輯型別已棄用的 ConvertedType 對應型別，該型別經 UTC 正規化（UTC normalized）並具有 `MILLIS` 精確度。與其邏輯型別對應者相同，它必須註記一個 `int32`。

`TIME_MICROS` 是 `TIME` 邏輯型別已棄用的 ConvertedType 對應型別，該型別經 UTC 正規化並具有 `MICROS` 精確度。與其邏輯型別對應者相同，它必須註記一個 `int64`。

雖然本地時間語意沒有完全對應的 ConvertedType，但為了與那些以舊有的 `TIME_MICROS` 與 `TIME_MILLIS` 註記本地時間的函式庫保持向前相容，Parquet 寫入器實作*必須*以舊有註記來標示本地時間，如下所示。

*向後相容性：*

| ConvertedType | LogicalType |
|---------------|-------------|
| TIME_MILLIS | TimeType (isAdjustedToUTC = true, unit = MILLIS) |
| TIME_MICROS | TimeType (isAdjustedToUTC = true, unit = MICROS) |

*向前相容性：*

<table>
    <tr>
        <th colspan="3">LogicalType</th>
        <th>ConvertedType</th>
    </tr>
    <tr>
        <td rowspan="6">TimeType</td>
        <td rowspan="3">isAdjustedToUTC = true</td>
        <td>unit = MILLIS</td>
        <td>TIME_MILLIS</td>
    </tr>
    <tr>
        <td>unit = MICROS</td>
        <td>TIME_MICROS</td>
    </tr>
    <tr>
        <td>unit = NANOS</td>
        <td>-</td>
    </tr>
    <tr>
        <td rowspan="3">isAdjustedToUTC = false</td>
        <td>unit = MILLIS</td>
        <td>TIME_MILLIS</td>
    </tr>
    <tr>
        <td>unit = MICROS</td>
        <td>TIME_MICROS</td>
    </tr>
    <tr>
        <td>unit = NANOS</td>
        <td>-</td>
    </tr>
</table>

### TIMESTAMP {#timestamp}

在以 `TIMESTAMP` 邏輯型別註記的資料中，每個值是一個 `int64`，或是可以依下文詳述的計算方式解碼為年、月、日、時、分、秒與次秒（subsecond）欄位的 12 位元組 `FIXED_LEN_BYTE_ARRAY`。請注意，以此方式定義的值不一定對應到時間軸上的單一時刻，這種解讀是刻意允許的。

對於 `int64` 承載（carrier），其值為自 Unix 紀元起算、以 `unit` 為單位的有號 64 位元整數計數。

對於 `FIXED_LEN_BYTE_ARRAY` 承載（`type_length = 12`），其值為自 Unix 紀元起算、以 `unit` 為單位的有號 96 位元二補數小端序整數計數。

`TIMESTAMP` 型別有兩個型別參數：
- `isAdjustedToUTC` 必須為 `true` 或 `false`。
- `unit` 必須是 `MILLIS`、`MICROS` 或 `NANOS` 之一。此清單未來可能擴充。讀取時，遇到未知的 `unit` 值應視為不支援的功能處理（而非資料檔案中的錯誤）。

#### 瞬時語意（Instant semantics）：時間戳記正規化為 UTC {#instant-semantics-timestamps-normalized-to-utc}

`isAdjustedToUTC=true` 的 `TIMESTAMP` 定義為自 Unix 紀元（1970-01-01 00:00:00 UTC）起經過的毫秒數、微秒數或奈秒數（依 `unit` 參數分別為 `MILLIS`、`MICROS` 或 `NANOS` 而定）。每個這樣的值都能明確地識別時間軸上的單一時刻。

例如，在 `TIMESTAMP(isAdjustedToUTC=true, unit=MILLIS)` 中，數值 172800000 對應到 1970-01-03 00:00:00 UTC，因為它等於 2 * 24 * 60 * 60 * 1000，因此剛好是距離參考點（Unix 紀元）兩天。在 Java 中，可以呼叫 `Instant.ofEpochMilli(172800000)` 完成此計算。

稍微複雜一點的例子：若要將 1970-01-03 00:00:00（UTC+01:00）儲存為 `TIMESTAMP(isAdjustedToUTC=true, unit=MILLIS)`，首先必須處理時區偏移量。將時間戳記正規化為 UTC 後，我們計算出同一時刻在 UTC 中對應的時間：1970-01-02 23:00:00 UTC。這距離紀元為 1 天又 23 小時，因此可以編碼為數值 (24 + 23) * 60 * 60 * 1000 = 169200000。

請注意，此過程會遺失時區資訊。讀回值時，我們只能重建該時刻，無法還原原始的表示形式。實務上，這類時間戳記通常會以使用者所在的本地時區顯示，因此在不同的執行環境中可能顯示得不一樣。

#### 本地語意（Local semantics）：時間戳記未正規化為 UTC {#local-semantics-timestamps-not-normalized-to-utc}

`isAdjustedToUTC=false` 的 `TIMESTAMP` 表示的是本地時區中的年、月、日、時、分、秒與次秒欄位，_無論_ 哪一個特定時區被視為本地。這表示此類時間戳記應該一律以相同方式顯示，與當時生效的本地時區無關。另一方面，若沒有額外資訊（例如偏移量或時區），這些值無法明確地識別時間軸上的時刻，因為對應的時刻會取決於本地時區。

以單一數值表示本地時間戳記，遠不如表示時刻直觀。必須以本地時間戳記作為參考點，並計算實際時間戳記與參考點之間經過的時間。問題在於，結果可能取決於本地時區，例如兩個時間戳記之間可能發生過日光節約時間（daylight saving time）的切換。

解決此問題的方法，是採用一種簡化，使結果容易計算且與時區無關。把每一天都視為恰好 86400 秒，並完全忽略日光節約時間的變更，如此便能將本地時間戳記明確地表示為相對於參考本地時間戳記的差值。我們將參考本地時間戳記定義為 1970-01-01 00:00:00（注意結尾沒有 UTC，因為這不是一個時刻）。如此一來，本地時間戳記值的編碼就會與時刻值的編碼非常相似。例如，在 `TIMESTAMP(isAdjustedToUTC=false, unit=MILLIS)` 中，數值 172800000 對應到 1970-01-03 00:00:00（注意結尾沒有 UTC），因為它剛好是距離參考點兩天（172800000 = 2 * 24 * 60 * 60 * 1000）。

得出同一定義的另一種方式，是把本地時間戳記值_當成_ 是 UTC 時間，並以時刻的形式儲存。例如，若將本地時間戳記 1970-01-03 00:00:00 _當成_ 是時刻 1970-01-03 00:00:00 UTC，就可以將它儲存為 172800000。讀回 172800000 時，我們可以重建時刻 1970-01-03 00:00:00 UTC，並以 UTC 時區作為本地時區，將它轉換回本地時間戳記，結果為 1970-01-03 00:00:00。在 Java 中，可以呼叫 `LocalDateTime.ofEpochSecond(172800, 0, ZoneOffset.UTC)` 完成此操作。

請注意，從實用的角度來看，第二種定義與第一種定義等價；但從理論的角度來看，只有第一種定義可以被視為正確，第二種定義只是「偶然」得到相同的結果。儘管如此，第二種定義仍值得一提，因為它相當普遍，而且容易造成混淆，尤其是它在計算中使用了 UTC。人們可能會遇到程式碼、註解或規格中含糊地寫著時間戳記「以 UTC 儲存」。在某些情境中，這表示它已_正規化_為 UTC 並以時刻的方式運作。但在另一些情境中，它的意思恰恰相反，也就是時間戳記是_當成_ 以 UTC 儲存，實際上卻以本地時間戳記的方式運作。

#### 共通考量（Common considerations） {#common-considerations}

每一個可能的 `int64` 與 `FIXED_LEN_BYTE_ARRAY(12)` 值都代表一個有效的時間戳記，但依精確度而定，對應的年份可能超出日常實務的範圍，實作可以選擇只支援有限的範圍。

另一方面，並非每一種年、月、日、時、分、秒與次秒值的組合都能編碼為 `int64` 或 `FIXED_LEN_BYTE_ARRAY(12)`。最明顯的例子如下：

- 若某些欄位的值超出其正常範圍（此處的「正常範圍」指日常使用的範圍），則時間戳記欄位的任意組合無法編碼為單一數值。例如，以下任何一種都無法在時間戳記中表示：
    - hour = -1
    - hour = 25
    - minute = 61
    - month = 13
    - day = 29, month = 2, year = any non-leap year
- 由於 `int64` 型別的範圍限制，使用 `NANOS` 單位的 `int64` 時間戳記只能表示介於 1677-09-21 00:12:43 與 2262-04-11 23:47:16 之間的值。超出此範圍的值，應改以 `FIXED_LEN_BYTE_ARRAY(12)` 實體型別搭配 `NANOS` 單位來表示。其他精確度也有類似的限制，但那些範圍超出了日常實務的使用範圍。

`TIMESTAMP` 所使用的排序順序是有號的：

- 對於 `int64` 承載：有號整數比較。
- 對於 `FIXED_LEN_BYTE_ARRAY(12)` 承載：對所表示的值進行有號二補數比較。翻轉最後一個位元組的最高有效位元，再從最後一個位元組開始使用無號逐位元組比較，即可產生正確的排序。

#### 已棄用的時間戳記 ConvertedType {#deprecated-timestamp-convertedtype}

`TIMESTAMP_MILLIS` 是 `TIMESTAMP` 邏輯型別已棄用的 ConvertedType 對應型別，該型別經 UTC 正規化並具有 `MILLIS` 精確度。與其邏輯型別對應者相同，它必須註記一個 `int64`。

`TIMESTAMP_MICROS` 是 `TIMESTAMP` 邏輯型別已棄用的 ConvertedType 對應型別，該型別經 UTC 正規化並具有 `MICROS` 精確度。與其邏輯型別對應者相同，它必須註記一個 `int64`。

雖然本地時間戳記語意沒有完全對應的 ConvertedType，但為了與那些以舊有的 `TIMESTAMP_MICROS` 與 `TIMESTAMP_MILLIS` 註記本地時間戳記的函式庫保持向前相容，Parquet 寫入器實作*必須*以舊有註記來標示本地時間戳記，如下所示。

*向後相容性：*

| ConvertedType | LogicalType |
|---------------|-------------|
| TIMESTAMP_MILLIS | TimestampType (isAdjustedToUTC = true, unit = MILLIS) |
| TIMESTAMP_MICROS | TimestampType (isAdjustedToUTC = true, unit = MICROS) |

*向前相容性：*

<table>
    <tr>
        <th colspan="3">LogicalType</th>
        <th>ConvertedType</th>
    </tr>
    <tr>
        <td rowspan="6">TimestampType</td>
        <td rowspan="3">isAdjustedToUTC = true</td>
        <td>unit = MILLIS</td>
        <td>TIMESTAMP_MILLIS</td>
    </tr>
    <tr>
        <td>unit = MICROS</td>
        <td>TIMESTAMP_MICROS</td>
    </tr>
    <tr>
        <td>unit = NANOS</td>
        <td>-</td>
    </tr>
    <tr>
        <td rowspan="3">isAdjustedToUTC = false</td>
        <td>unit = MILLIS</td>
        <td>TIMESTAMP_MILLIS</td>
    </tr>
    <tr>
        <td>unit = MICROS</td>
        <td>TIMESTAMP_MICROS</td>
    </tr>
    <tr>
        <td>unit = NANOS</td>
        <td>-</td>
    </tr>
</table>

### INTERVAL {#interval}

`INTERVAL` 用於表示一段時間區間。它必須註記長度為 12 的 `fixed_len_byte_array`。此陣列儲存三個小端序無號整數，分別表示不同時間粒度的持續時間。第一個儲存月數，第二個儲存天數，第三個儲存毫秒數。此表示法與任何特定的時區或日期無關。

此表示法中的每個分量彼此獨立。例如，不要求把大量的天數改寫成月與天的組合，因為從天到月並不存在固定的換算關係。

`INTERVAL` 所使用的排序順序是未定義的。寫入資料時，不應為此型別儲存最小值與最大值統計資訊；讀取時若發現此類不合規的統計資訊，必須忽略之。

## 內嵌型別（Embedded Types） {#embedded-types}

除非另有說明，內嵌型別沒有特定型別的排序順序。

### JSON {#json}

`JSON` 用於內嵌的 JSON 文件。它必須註記 `BYTE_ARRAY` 基本型別。`BYTE_ARRAY` 資料會被解讀為以 UTF-8 編碼的字元字串，其內容必須是符合 [JSON 規格][json-spec] 的有效 JSON。

[json-spec]: http://json.org/

`JSON` 所使用的排序順序是無號逐位元組比較。

### BSON {#bson}

`BSON` 用於內嵌的 BSON 文件。它必須註記 `BYTE_ARRAY` 基本型別。`BYTE_ARRAY` 資料會被解讀為經編碼的 BSON 文件，其定義依 [BSON 規格][bson-spec]。

[bson-spec]: http://bsonspec.org/spec.html

`BSON` 所使用的排序順序是無號逐位元組比較。

### VARIANT {#variant}

`VARIANT` 用於 Variant 值。它必須註記一個群組（group）。該群組必須包含名為 `metadata` 的欄位與名為 `value` 的欄位。兩個欄位的型別都必須是 `binary`，在 Parquet thrift 定義中也稱為 `BYTE_ARRAY`。`VARIANT` 註記的群組既可以儲存 unshredded 的 Variant 值，也可以儲存 shredded 的 Variant 值。

* Variant 群組必須以 `VARIANT` 邏輯型別註記，且宣告中須包含版本號。
* `value` 與 `metadata` 兩個欄位都必須是 `binary` 型別（在 Parquet thrift 定義中稱為 `BYTE_ARRAY`）。
* `metadata` 欄位為必填，且必須是有效的 Variant 中繼資料元件，其定義依 [Variant 二進位編碼規格](variantencoding.md)。
* 若存在，`value` 欄位必須是有效的 Variant 值元件，其定義依 [Variant 二進位編碼規格](variantencoding.md)。
* 對於 unshredded 的 Variant 值，`value` 欄位為必填。
* `value` 欄位為選填，且只有在 Variant 值的部分內容依照 [Variant shredding 規格](variantshredding.md) 進行 shredded 時，才可能為 null。

以下是 unshredded Variant 在 Parquet 中的預期表示方式：
```
optional group variant_unshredded (VARIANT(1)) {
  required binary metadata;
  required binary value;
}
```

以下是 shredded Variant 在 Parquet 中的範例表示方式：
```
optional group variant_shredded (VARIANT(1)) {
  required binary metadata;
  optional binary value;
  optional int64 typed_value;
}
```

### GEOMETRY {#geometry}

`GEOMETRY` 用於以 Well-Known Binary (WKB) 格式表示、並採用線性／平面（linear/planar）`edges` 內插的地理空間要素（geospatial features）。它必須註記 `BYTE_ARRAY` 基本型別。詳見 [Geospatial.md](geospatial.md)。

此型別只有一個型別參數：
- `crs`：CRS（coordinate reference system）的選填字串值。若未設定，CRS 預設為 `"OGC:CRS84"`，這表示幾何值必須以基於 WGS84 基準面（datum）的經度、緯度儲存。

`GEOMETRY` 所使用的排序順序是未定義的。寫入資料時，不應為此型別儲存最小值與最大值統計資訊；讀取時若發現此類不合規的統計資訊，必須忽略之。

### GEOGRAPHY {#geography}

`GEOGRAPHY` 用於以 WKB 格式表示、並採用明確的（非線性／非平面）`edges` 內插演算法的地理空間要素。它必須註記 `BYTE_ARRAY` 基本型別。詳見 [Geospatial.md](geospatial.md)。

此型別有兩個型別參數：
- `crs`：CRS 的選填字串值。它必須是地理 CRS，其中經度受限於 [-180, 180]，緯度受限於 [-90, 90]。若未設定，CRS 預設為 `"OGC:CRS84"`。
- `algorithm`：描述邊內插演算法的選填列舉值。支援的值為：`SPHERICAL`、`VINCENTY`、`THOMAS`、`ANDOYER`、`KARNEY`。若未設定，演算法預設為 `SPHERICAL`。

`GEOGRAPHY` 所使用的排序順序是未定義的。寫入資料時，不應為此型別儲存最小值與最大值統計資訊；讀取時若發現此類不合規的統計資訊，必須忽略之。

### FILE {#file}

`FILE` 註記一個表示位元組範圍參照的群組，該範圍可以內嵌儲存，也可以儲存在外部檔案中。它適用於檔案清冊（inventory）、清單檔（manifest）與非結構化資料參照（例如儲存在物件儲存中的圖片或音訊檔）等情境。

註記的群組可包含下列欄位，欄位以名稱區分大小寫來辨識，而非依欄位順序。若欄位 ID 存在，也可用於投影（projection）。在結構描述（schema）與資料中，每個欄位都是選填的：寫入端可以從群組定義中省略任何欄位，而任何存在的欄位，其欄位重複型別（field repetition type）都是 `OPTIONAL`。群組只需定義它所使用的欄位（例如，僅內嵌的群組可以只定義 `inline`，外部參照則可以只定義 `uri`）。

| 欄位          | 型別       |
|----------------|------------|
| `uri`          | STRING     |
| `offset`       | INT64      |
| `size`         | INT64      |
| `content_type` | STRING     |
| `checksum`     | STRING     |
| `inline`       | BYTE_ARRAY |

值會依 `inline` / `uri` / `offset` / `size` 的設定決定要解析為哪些位元組；`content_type` 與 `checksum` 則是描述解析結果的中繼資料。

#### 欄位（Fields） {#fields}

以下說明中，當欄位出現在 `FILE` 群組中且其值不為 null（對字串欄位而言，亦不為空字串[1]）時，欄位即為 *已設定*（set）。當欄位不在群組中，或存在但值為 null 或空字串時，欄位即為 *未設定*（not set）。

[1] 實作並不預期會把空字串視為 null。

##### uri {#uri}

依 RFC 3986 定義的 URI 參照（URI-reference），以 Parquet STRING 編碼（例如 `s3://bucket/file.jpg`）。URI 可以是絕對的，也可以是相對的。除使用者提供的資料外，不另外套用任何編碼（例如 URI 編碼）。

##### offset {#offset}

指示參照資料中位元組範圍起點的位元組偏移量。若未設定，讀取端必須將其視為 0。若已設定且不為零，讀取端必須定位到此偏移量以取得參照資料。`offset` 只能與 `uri` 一同設定。`offset` 不得小於 0。

##### size {#size}

參照資料的位元組長度。若設定，必須為零或正整數；值為 0 表示參照的資料為空。每當設定 `offset` 時，都必須設定 `size`。只有整個檔案的外部參照（已設定 `uri`、未設定 `offset`）才可以省略 `size`，此時範圍會延伸到參照檔案的結尾。

##### content_type {#content_type}

解析後位元組的媒體型別（media type，即 MIME 型別），定義依 RFC 2046（例如 `image/png`）。未設定時，可以假設其為 `application/octet-stream`。

##### checksum {#checksum}

解析後位元組的自描述完整性權杖（integrity token），格式為 `<algorithm>:<digest>`，其中 `<digest>` 依下方 `Encoding` 欄所述的方式編碼。讀取端應忽略未知的演算法。可辨識的演算法如下：

| Algorithm | Encoding      | Notes                                                    |
|-----------|---------------|----------------------------------------------------------|
| `ETAG`    | opaque        | 物件儲存的 eTag，無法重新計算                              |
| `MD5`     | lowercase hex | 依 RFC 1321 定義，以 32 個十六進位字元表示                  |
| `CRC32`   | lowercase hex | 依 RFC 2083 定義，以 8 個十六進位字元表示                   |
| `CRC32C`  | lowercase hex | 依 RFC 3385 定義，以 8 個十六進位字元表示                   |
| `SHA-256` | lowercase hex | 依 RFC 6234 定義，以 64 個十六進位字元表示                  |

`<digest>` 的編碼方式如下：

* `lowercase hex`：將摘要位元組以小寫十六進位表示，每個位元組兩個字元，且不含分隔符號（例如 `MD5:d41d8cd98f00b204e9800998ecf8427e`）。
* `opaque`：由物件儲存原樣提供的權杖，僅用於相等比較，不做其他解讀。

`checksum` 適用於解析後的位元組，但 `ETAG` 例外，它是 `uri` 所參照之整個檔案的物件儲存 eTag。

##### inline {#inline}

內嵌在值中的參照位元組。若設定 `inline`，它會提供位元組，而任何已設定的定位欄位（locator，即 `uri`、`offset`、`size`）則記錄這些位元組的來源。讀取端可依其方便，從 `inline` 或定位欄位來解析該值。

#### 解析（Resolution） {#resolution}

值會依 `inline`、`uri`、`offset` 與 `size` 的設定情況，解析為位元組：

| `inline` | `uri` | `offset` | `size` | 解析結果                                  |
|----------|-------|----------|--------|-------------------------------------------|
| set      | †     | †        | †      | 內嵌位元組，或定位欄位                      |
| -        | set   | -        | -      | `uri` 處的整個外部檔案                      |
| -        | set   | set      | -      | 無效                                      |
| -        | set   | -        | set    | 外部 `uri`，`[0, size)`                   |
| -        | set   | set      | set    | 外部 `uri`，`[offset, offset + size)`     |
| -        | -     | set      | -      | 無效                                      |
| -        | -     | -        | set    | 無效                                      |
| -        | -     | set      | set    | 無效                                      |
| -        | -     | -        | -      | 無內容，無效                               |

† 定位欄位（locator）可以全部未設定。否則，與 `inline` 一同設定的欄位，必須構成單獨有效的定位資訊，因此 `offset` 需要同時有 `uri` 與 `size`。

每當設定 `offset` 時，都必須設定 `size`，因此任何以偏移量為基礎的讀取，都一定帶有明確的 `size`。只有整個檔案的外部參照（範圍延伸到參照檔案的結尾）才可以省略 `size`。`offset` 與 `size` 只適用於以 `uri` 參照的資料；沒有任何形式可以直接定址目前檔案中的位元組範圍。

`uri` 一律視為外部參照來解析，即使它指向的是包含該參照的檔案本身。Parquet 不對參照的位元組套用任何壓縮或加密；若檔案被複製或重新命名，參照的維護責任仍在寫入端。

以 `uri` 參照的外部檔案之加密，不在 Parquet 格式的範圍之內。`FILE` 註記群組的欄位都是一般欄位，其編碼、壓縮與加密方式與其他欄位相同，包括 `inline` 在內。

#### 驗證（Validation） {#validation}

* 值必須解析為某些被參照的資料。只有在 `inline` 或 `uri` 已設定時才能解析；若兩者皆未設定，即使已設定 `offset` 或 `size`，該值也無法解析，因此是無效的。
* `offset` 只能與 `uri` 一同設定。若某值設定了 `offset` 卻未設定 `uri`，它無法解析，因此是無效的。
* 每當設定 `offset` 時，都必須設定 `size`。若某值設定了 `offset` 卻未設定 `size`，即為無效。
* 若 `inline` 與定位欄位都已設定，讀取端可以從任一者來解析該值。寫入端預期兩者寫入相同的位元組，但讀取端不需要檢查此點，且可以回傳任一者的位元組。寫入端可以把 `inline` 與定位欄位視為互斥。
* `FILE` 註記群組內的欄位名稱不得更名。
* 關於檔案的額外中繼資料（例如修改時間戳記），必須由引擎或表格格式（table format）儲存在此群組的相鄰位置，而非放在群組之內。
* 若讀取端遇到無效的檔案參照，讀取端可以為該列回傳 `null` 檔案參照。

依各欄位邏輯型別所定義的排序順序，可以為 `FILE` 註記群組的個別欄位收集統計資訊。

以下是定義了所有欄位的 `FILE` 註記群組範例：

```
optional group my_file (FILE) {
  optional binary uri (STRING);
  optional int64 offset;
  optional int64 size;
  optional binary content_type (STRING);
  optional binary checksum (STRING);
  optional binary inline;
}
```

由於每個欄位都是選填的，群組只需定義其所使用的欄位。若群組的值一律內嵌儲存，則可以只定義 `inline`，並可選擇性地加上 `content_type` 作為額外的中繼資料：

```
optional group inline_file (FILE) {
  optional binary inline;
  optional binary content_type (STRING);
}
```

若群組的值一律是整個外部檔案，則可以只定義 `uri`，並可選擇性地加上 `content_type` 與 `checksum` 以供驗證：

```
optional group external_file (FILE) {
  optional binary uri (STRING);
  optional binary content_type (STRING);
  optional binary checksum (STRING);
}
```


## 巢狀型別（Nested Types） {#nested-types}

本節說明如何使用 `LIST` 與 `MAP`，透過在重複欄位外圍加上資料中並不存在的群組層級，來編碼巢狀型別。

這不影響未註記的重複欄位：既不被 `LIST` 或 `MAP` 註記群組包含、也未被 `LIST` 或 `MAP` 註記的重複欄位，應被解讀為由必填元素組成的必填清單，其元素型別即為該欄位的型別。

```
WARNING: writers should not produce list types like these examples! They are
just for the purpose of reading existing data for backward-compatibility.

// List<Integer> (non-null list, non-null elements)
repeated int32 num;

// List<Tuple<Integer, String>> (non-null list, non-null elements)
repeated group my_list {
  required int32 num;
  optional binary str (STRING);
}
```

對於結構描述中的所有欄位，實作應只使用 `LIST` 與 `MAP` 註記_或_ 未註記的重複欄位，兩者不得並用。使用註記時，不允許出現未註記的重複型別。

### 清單（Lists） {#lists}

`LIST` 用於註記應被解讀為清單的型別。

`LIST` 必須一律註記一個三層結構：

```
<list-repetition> group <name> (LIST) {
  repeated group list {
    <element-repetition> <element-type> element;
  }
}
```

* 最外層必須是以 `LIST` 註記的群組，且只包含一個名為 `list` 的欄位。此層級的重複型別必須為 `optional` 或 `required`，並決定該清單是否可為 null。
* 中間層名為 `list`，必須是一個重複群組，且只包含一個名為 `element` 的欄位。
* `element` 欄位編碼清單的元素型別與重複型別。元素的重複型別必須為 `required` 或 `optional`。

以下範例展示了兩種可能的字串值清單。

```
// List<String> (list non-null, elements nullable)
required group my_list (LIST) {
  repeated group list {
    optional binary element (STRING);
  }
}

// List<String> (list nullable, elements non-null)
optional group my_list (LIST) {
  repeated group list {
    required binary element (STRING);
  }
}
```

元素型別可以是巢狀結構。例如，清單的清單：

```
// List<List<Integer>>
optional group array_of_arrays (LIST) {
  repeated group list {
    required group element (LIST) {
      repeated group list {
        required int32 element;
      }
    }
  }
}
```

#### 向後相容性規則（Backward-compatibility rules） {#backward-compatibility-rules}

新的寫入器實作應一律產生上面所示的三層 LIST 結構。然而，歷史上已產生過使用其他結構來表示類清單資料的資料檔案，讀取端可以加入相容性措施，以依其原意解讀這些資料。

必須將元素的重複群組命名為 `list`，並將其元素欄位命名為 `element`。然而，既有資料可能未使用這些名稱，讀取時不應將其視為錯誤加以強制。例如，即使重複群組名為 `element`，下列欄位結構仍應產生可為 null 的非 null 字串清單。

```
optional group my_list (LIST) {
  repeated group element {
    required binary str (STRING);
  };
}
```

部分既有資料不包含內層的元素層，因而得到一個註記為 2 層結構的 `LIST`。與 3 層結構不同，2 層結構的重複型別可以是 `optional`、`required` 或 `repeated`。當其為 `repeated` 時，以 `LIST` 註記的 2 層結構只能作為另一個以 `LIST` 註記的 2 層結構中的元素。

為了向後相容，以 `LIST` 註記的結構中，元素的型別應一律依照下列規則決定：

1. 若重複欄位不是群組，則其型別即為元素型別，且元素為必填。
2. 若重複欄位是包含多個欄位的群組，則其型別即為元素型別，且元素為必填。
3. 若重複欄位是只包含一個 `repeated` 重複型別欄位的群組，則其型別即為元素型別，且元素為必填。
4. 若重複欄位是只包含一個欄位的群組，且名稱為 `array`，或名稱為 `LIST` 註記群組的名稱後加上 `_tuple`，則該重複型別即為元素型別，且元素為必填。
5. 否則，重複欄位的型別即為元素型別，並保留該重複欄位的重複型別。

以下為可依照這些規則解讀的範例：

```
WARNING: writers should not produce list types like these examples! They are
just for the purpose of reading existing data for backward-compatibility.

// Rule 1: List<Integer> (nullable list, non-null elements)
optional group my_list (LIST) {
  repeated int32 element;
}

// Rule 2: List<Tuple<String, Integer>> (nullable list, non-null elements)
optional group my_list (LIST) {
  repeated group element {
    required binary str (STRING);
    required int32 num;
  };
}

// Rule 3: List<List<Integer>> (nullable outer list, non-null elements)
optional group my_list (LIST) {
  repeated group array (LIST) {
    repeated int32 array;
  };
}

// Rule 4: List<OneTuple<String>> (nullable list, non-null elements)
optional group my_list (LIST) {
  repeated group array {
    required binary str (STRING);
  };
}

// Rule 4: List<OneTuple<String>> (nullable list, non-null elements)
optional group my_list (LIST) {
  repeated group my_list_tuple {
    required binary str (STRING);
  };
}

// Rule 5: List<String>  (nullable list, nullable elements)
optional group my_list (LIST) {
  repeated group element {
    optional binary str (STRING);
  };
}
```

### 映射（Maps） {#maps}

`MAP` 用於註記應被解讀為由鍵到值之映射（map）的型別。`MAP` 必須註記一個三層結構：

```
<map-repetition> group <name> (MAP) {
  repeated group key_value {
    required <key-type> key;
    <value-repetition> <value-type> value;
  }
}
```

* 最外層必須是以 `MAP` 註記的群組，且只包含一個名為 `key_value` 的欄位。此層級的重複型別必須為 `optional` 或 `required`，並決定該映射是否可為 null。
* 中間層名為 `key_value`，必須是一個重複群組，其中包含用於映射鍵的 `key` 欄位，以及（可選的）用於映射值的 `value` 欄位。它不得包含任何其他值。
* `key` 欄位編碼映射的鍵型別。此欄位的重複型別必須為 `required`，且必須一律存在。它必須一律是重複的 `key_value` 群組中的第一個欄位。
* `value` 欄位編碼映射的值型別與重複型別。此欄位可以是 `required`、`optional`，或是省略。若存在，它必須一律是重複的 `key_value` 群組中的第二個欄位。若不存在，則可以將該映射表示為所有值皆為 null 的映射，或表示為一組鍵。

以下範例展示了一個非 null 的映射型別，其鍵為字串，值為可為 null 的整數：

```
// Map<String, Integer>
required group my_map (MAP) {
  repeated group key_value {
    required binary key (STRING);
    optional int32 value;
  }
}
```

若同一個鍵有多組鍵值對，則該鍵的最終值必須是最後一個值。其他值可以忽略，也可以依其編碼順序，以取代的方式加入映射容器中。不應使用 `MAP` 註記來編碼含有重複鍵的多重映射（multi-map）。

#### 向後相容性規則 {#backward-compatibility-rules-1}

必須將鍵值對的重複群組命名為 `key_value`，並將其欄位命名為 `key` 與 `value`。然而，既有資料可能未使用這些名稱，讀取時不應將其視為錯誤加以強制。（若名稱有誤，可依 `key` 與 `value` 的位置加以辨識。）

部分既有資料錯誤地使用 `MAP_KEY_VALUE` 來取代 `MAP`。為了向後相容，未被 `MAP` 註記群組包含的 `MAP_KEY_VALUE` 註記群組，應以 `MAP` 註記群組的方式處理。

以下為可依照這些規則解讀的範例：

```
// Map<String, Integer> (nullable map, non-null values)
optional group my_map (MAP) {
  repeated group map {
    required binary str (STRING);
    required int32 num;
  }
}

// Map<String, Integer> (nullable map, nullable values)
optional group my_map (MAP_KEY_VALUE) {
  repeated group map {
    required binary key (STRING);
    optional int32 value;
  }
}
```

### 有限向量（Finite Vectors） {#finite-vectors}

`FINITE_VECTOR` 用於註記由有限且非 null 元素組成的固定長度有序序列。

`FiniteVectorType` 註記有一個必填參數 `num_elements`，表示每個非 null 向量中的元素數量，且必須大於零。

`FINITE_VECTOR` 必須一律註記標準的三層結構：

```
<vector-repetition> group <name> (FINITE_VECTOR(<num_elements>)) {
  repeated group list {
    required <element-type> element;
  }
}
```

支援的元素型別為：

* 未註記的 `BOOLEAN`、`FLOAT` 或 `DOUBLE`
* `INT32` 或 `INT64`，可以是未註記的，也可以是以 `INTEGER` 或 `DECIMAL` 註記的
* 以 `FLOAT16` 或 `DECIMAL` 註記的 `FIXED_LEN_BYTE_ARRAY`。

每個數值元素都必須是有限的。對於 `FLOAT`、`DOUBLE` 與 `FLOAT16`，這排除了 NaN、正無窮大與負無窮大。

例如，包含 768 個必填 `FLOAT` 元素的可為 null 向量為：

```
optional group embedding (FINITE_VECTOR(768)) {
  repeated group list {
    required float element;
  }
}
```

每個非 null 向量都必須恰好包含 `num_elements` 個元素。由於 `num_elements` 大於零，非 null 向量不能為空。

## UNKNOWN（一律為 null） {#unknown-always-null}

有時候，在探索既有資料的結構描述時，值一律為 null，且沒有型別資訊。`UNKNOWN` 型別可用來註記一個一律為 null 的欄位。（與 Avro 和 Arrow 中的 Null 型別類似。）
