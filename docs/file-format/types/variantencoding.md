---
title: "Variant 型別"
linkTitle: "Variant 型別"
weight: 5
---

Variant 表示一種可包含以下其中之一的型別：
- 基本型別（Primitive）：一種型別及其對應的值（例如 INT、STRING）
- 陣列（Array）：由 Variant 值組成的有序清單
- 物件（Object）：由字串／Variant 配對（即鍵值對）組成的無序集合。物件不得包含重複的鍵。

一個 Variant 以兩個二進位值編碼，分別是 [值](#value-encoding) 與 [中繼資料](#metadata-encoding)。

允許的基本型別數量固定，列於下表。這些型別代表 Parquet 格式所允許的 [邏輯型別](https://github.com/apache/parquet-format/blob/master/LogicalTypes.md) 中，普遍受到支援的一個子集合。

Variant 二進位編碼能以一種可依路徑高效查詢的形式，表示半結構化資料（例如 JSON）。此設計的目標是，即使結構非常寬或非常深，仍能高效存取巢狀資料。

此表示法的另一個動機是：（除中繼資料外）每個巢狀的 Variant 值都是連續且自我包含的。例如，在一個包含 Variant 值陣列的 Variant 中，內層 Variant 值的表示法與完整 Variant 的中繼資料配對後，本身就是一個合法的 Variant。

本文件描述 Variant 二進位編碼方案。Variant 欄位也可以被 _shredded_。Shredding 指的是將 variant 中的部分元素抽取到獨立的欄位中，以便更有效率地擷取與下推過濾條件（filter pushdown）。[Variant Shredding 規格](variantshredding.md) 描述了如何將 Variant 值以具型別的 Parquet 欄位進行 shredding 的細節。

## Parquet 中的 Variant {#variant-in-parquet}

Parquet 中的 Variant 值，以一個包含兩個欄位（分別名為 `value` 與 `metadata`）的群組（group）表示。

* Variant 群組必須以 `VARIANT` 邏輯型別加以註記。
* `value` 與 `metadata` 兩個欄位都必須是 `binary` 型別（在 Parquet 的 Thrift 定義中稱為 `BYTE_ARRAY`）。
* `metadata` 欄位為 `required`，且必須是合法的 Variant 中繼資料，定義如下。
* 對於未 shredding 的 Variant 值，`value` 欄位必須註記為 `required`；若該值的部分內容已以具型別的 Parquet 欄位 [shredded](variantshredding.md)，則必須註記為 `optional`。
* 若 `value` 欄位存在，則必須是合法的 Variant 值，定義如下。

以下是 Parquet 中預期的未 shredding 表示法：

```
optional group variant_name (VARIANT(1)) {
  required binary metadata;
  required binary value;
}
```

以下是 Parquet 中 shredded Variant 的表示法範例：
```
optional group shredded_variant_name (VARIANT(1)) {
  required binary metadata;
  optional binary value;
  optional int64 typed_value;
}
```

`VARIANT` 註記不對 Variant 群組的重複次數施加額外限制，但重複性可能受到外層型別（例如 `MAP` 與 `LIST`）的限制。Variant 群組的名稱即為該 Variant 欄位的名稱。

## 中繼資料編碼 {#metadata-encoding}

編碼後的中繼資料一律以一個標頭位元組（header byte）開頭。
```
             7     6  5   4  3             0
            +-------+---+---+---------------+
header      |       | R |   |    version    |
            +-------+---+---+---------------+
                ^         ^
                |         +-- sorted_strings
                +-- offset_size_minus_one
```
`version` 是一個 4 位元的值，必須恆為 `1`。`sorted_strings` 是一個 1 位元的值，表示字典中的字串是否已排序且唯一。`offset_size_minus_one` 是一個 2 位元的值，提供每個字典大小與偏移量欄位的位元組數。實際位元組數 `offset_size` 為 `offset_size_minus_one + 1`。第 5 位元（標示為 `R`）為保留位元；讀取程式必須忽略它。

整個中繼資料的編碼方式如下圖所示：
```
           7                     0
          +-----------------------+
metadata  |        header         |
          +-----------------------+
          |                       |
          :    dictionary_size    :  <-- unsigned little-endian, `offset_size` bytes
          |                       |
          +-----------------------+
          |                       |
          :        offset         :  <-- unsigned little-endian, `offset_size` bytes
          |                       |
          +-----------------------+
                      :
          +-----------------------+
          |                       |
          :        offset         :  <-- unsigned little-endian, `offset_size` bytes
          |                       |      (`dictionary_size + 1` offsets)
          +-----------------------+
          |                       |
          :         bytes         :
          |                       |
          +-----------------------+
```

中繼資料的編碼順序為：先是 `header` 位元組，接著是 `dictionary_size`（一個 `offset_size` 位元組的無號小端序值），表示字典中字串值的數量。接下來是 `offset` 清單，包含 `dictionary_size + 1` 個值。每個 `offset` 都是一個 `offset_size` 位元組的無號小端序（little-endian）值，表示第 i 個字串在 `bytes` 中的起始位元組偏移量。第一個 `offset` 值恆為 `0`，最後一個 `offset` 值恆為 `bytes` 的總長度。中繼資料的最後一部分是 `bytes`，用來儲存字典中的所有字串值。所有字串值都必須是 UTF-8 編碼的字串。

### 中繼資料編碼文法 {#metadata-encoding-grammar}

編碼後中繼資料的文法如下：

```
metadata: <header> <dictionary_size> <dictionary>
header: 1 byte (<version> | <sorted_strings> << 4 | (<offset_size_minus_one> << 6))
version: a 4-bit version ID. Currently, must always contain the value 1
sorted_strings: a 1-bit value indicating whether dictionary strings are sorted and unique
offset_size_minus_one: 2-bit value providing the number of bytes per dictionary size and offset field.
dictionary_size: `offset_size` bytes. unsigned little-endian value indicating the number of strings in the dictionary
dictionary: <offset>* <bytes>
offset: `offset_size` bytes. unsigned little-endian value indicating the starting position of the ith string in `bytes`. The list should contain `dictionary_size + 1` values, where the last value is the total length of `bytes`.
bytes: UTF-8 encoded dictionary string values
```

注意事項：
- 偏移量是相對於 `bytes` 陣列起始位置而言的。
- 第 i 個字串的長度可以用 `offset[i+1] - offset[i]` 計算。
- 第一個字串的偏移量恆為 0，因此屬於多餘資訊。規格之所以仍包含它，是為了簡化記憶體中的處理。
- `offset_size_minus_one` 表示每個 `dictionary_size` 與 `offset` 項目的位元組數。即值 0 表示 1 位元組的偏移量，1 表示 2 位元組的偏移量，2 表示 3 位元組的偏移量，3 表示 4 位元組的偏移量。
- 若 `sorted_strings` 設為 1，則字典中的字串必須唯一，並依字典序（lexicographic order）排序。若其值設為 0，讀取程式不得對字串的順序或唯一性做任何假設。


## 值編碼 {#value-encoding}

完整編碼的 Variant 值包含 `value_metadata` 位元組，之後接著 0 個或多個用於 `val` 的位元組。
```
           7                                  2 1          0
          +------------------------------------+------------+
value     |            value_header            | basic_type |  <-- value_metadata
          +------------------------------------+------------+
          |                                                 |
          :                   value_data                    :  <-- 0 or more bytes
          |                                                 |
          +-------------------------------------------------+
```
### Basic Type {#basic-type}

`basic_type` 是一個 2 位元的值，表示該 Variant 值屬於哪一種 basic type。[basic type 表](#encoding-types) 列出每個值所代表的意義。

### Value Header {#value-header}

`value_header` 是一個 6 位元的值，包含關於型別的更多資訊，其格式取決於 `basic_type`。

#### 基本型別的 Value Header（`basic_type`=0） {#value-header-for-primitive-type-basic_type0}

當 `basic_type` 為 `0` 時，`value_header` 是一個 6 位元的 `primitive_header`。[基本型別表](#encoding-types) 列出每個值所代表的意義。
```
                 5                     0
                +-----------------------+
value_header    |   primitive_header    |
                +-----------------------+
```

#### 短字串的 Value Header（`basic_type`=1） {#value-header-for-short-string-basic_type1}

當 `basic_type` 為 `1` 時，`value_header` 是一個 6 位元的 `short_string_header`。
```
                 5                     0
                +-----------------------+
value_header    |  short_string_header  |
                +-----------------------+
```
`short_string_header` 的值即為字串的長度。

#### 物件的 Value Header（`basic_type`=2） {#value-header-for-object-basic_type2}

當 `basic_type` 為 `2` 時，`value_header` 由 `field_offset_size_minus_one`、`field_id_size_minus_one` 與 `is_large` 組成。
```
                  5   4  3     2 1     0
                +---+---+-------+-------+
value_header    | R |   |       |       |
                +---+---+-------+-------+
                      ^     ^       ^
                      |     |       +-- field_offset_size_minus_one
                      |     +-- field_id_size_minus_one
                      +-- is_large
```
`field_offset_size_minus_one` 與 `field_id_size_minus_one` 都是 2 位元的值，分別表示用於編碼欄位偏移量與欄位 ID 的位元組數。實際位元組數分別為 `field_offset_size_minus_one + 1` 與 `field_id_size_minus_one + 1`。`is_large` 是一個 1 位元的值，表示用於編碼元素數量的位元組數。若 `is_large` 為 `0`，則使用 1 個位元組；若為 `1`，則使用 4 個位元組。第 5 位元（標示為 `R`）為保留位元；讀取程式必須忽略它。

#### 陣列的 Value Header（`basic_type`=3） {#value-header-for-array-basic_type3}

當 `basic_type` 為 `3` 時，`value_header` 由 `field_offset_size_minus_one` 與 `is_large` 組成。
```
                 5         3  2  1     0
                +-----------+---+-------+
value_header    |    RRR    |   |       |
                +-----------+---+-------+
                              ^     ^
                              |     +-- field_offset_size_minus_one
                              +-- is_large
```
`field_offset_size_minus_one` 是一個 2 位元的值，表示用於編碼欄位偏移量的位元組數。實際位元組數為 `field_offset_size_minus_one + 1`。`is_large` 是一個 1 位元的值，表示用於編碼元素數量的位元組數。若 `is_large` 為 `0`，則使用 1 個位元組；若為 `1`，則使用 4 個位元組。第 5 至第 3 位元（標示為 `RRR`）為保留位元；讀取程式必須忽略它們。

### Value Data {#value-data}

`value_data` 的編碼格式取決於 `value_metadata` 所指定的型別。對於某些型別，`value_data` 的長度為 0 位元組。

#### 基本型別的 Value Data（`basic_type`=0） {#value-data-for-primitive-type-basic_type0}

當 `basic_type` 為 `0` 時，`value_data` 取決於 `primitive_header` 的值。[基本型別表](#encoding-types) 列出每種基本型別的編碼格式。

#### 短字串的 Value Data（`basic_type`=1） {#value-data-for-short-string-basic_type1}

當 `basic_type` 為 `1` 時，`value_data` 是表示該字串的 UTF-8 編碼位元組序列。

#### 物件的 Value Data（`basic_type`=2） {#value-data-for-object-basic_type2}

當 `basic_type` 為 `2` 時，`value_data` 編碼一個物件。編碼格式如下圖所示：
```
                    7                     0
                   +-----------------------+
object value_data  |                       |
                   :     num_elements      :  <-- unsigned little-endian, 1 or 4 bytes
                   |                       |
                   +-----------------------+
                   |                       |
                   :       field_id        :  <-- unsigned little-endian, `field_id_size` bytes
                   |                       |
                   +-----------------------+
                               :
                   +-----------------------+
                   |                       |
                   :       field_id        :  <-- unsigned little-endian, `field_id_size` bytes
                   |                       |      (`num_elements` field_ids)
                   +-----------------------+
                   |                       |
                   :     field_offset      :  <-- unsigned little-endian, `field_offset_size` bytes
                   |                       |
                   +-----------------------+
                               :
                   +-----------------------+
                   |                       |
                   :     field_offset      :  <-- unsigned little-endian, `field_offset_size` bytes
                   |                       |      (`num_elements + 1` field_offsets)
                   +-----------------------+
                   |                       |
                   :         value         :
                   |                       |
                   +-----------------------+
                               :
                   +-----------------------+
                   |                       |
                   :         value         :  <-- (`num_elements` values)
                   |                       |
                   +-----------------------+
```
物件的 `value_data` 以 `num_elements` 開頭，這是一個 1 位元組或 4 位元組的無號小端序值，表示物件中元素的數量。`num_elements` 的位元組數由 `value_header` 中的 `is_large` 指示。接下來是 `field_id` 值的清單，共有 `num_elements` 個項目，每個 `field_id` 都是 `field_id_size` 位元組的無號小端序值。`field_id` 是中繼資料字典的索引。`field_id` 清單之後是 `field_offset` 清單，共有 `num_elements + 1` 個項目，每個 `field_offset` 都是 `field_offset_size` 位元組的無號小端序值。`field_offset` 表示第 i 個 `value` 起始的位元組偏移量（相對於第一個 `value` 的第一個位元組）。最後一個 `field_offset` 指向最後一個 `value` 結束之後的那個位元組。`field_offset` 清單之後是 `value` 清單，共有 `num_elements` 個 `value` 項目，每個 `value` 都是一個經過編碼的 Variant 值。對於物件中的第 i 組鍵值配對，其鍵是中繼資料字典中由第 i 個 `field_id` 所索引的項目，其值則是從第 i 個 `field_offset` 位元組偏移量開始的 Variant `value`。

欄位 ID 與欄位偏移量必須依其在中繼資料字典中對應欄位名稱的字典序排列。然而，實際的 `value` 項目則不需要依任何特定順序排列。這意味著 `field_offset` 的值未必單調遞增。例如，對於以下物件：
```
{
  "c": 3,
  "b": 2,
  "a": 1
}
```
`field_id` 清單必須為 `[<id for key "a">, <id for key "b">, <id for key "c">]`，依字典序排列。`field_offset` 清單必須為 `[<offset for value 1>, <offset for value 2>, <offset for value 3>, <last offset>]`。`value` 清單則可以是任意順序。

#### 陣列的 Value Data（`basic_type`=3） {#value-data-for-array-basic_type3}

當 `basic_type` 為 `3` 時，`value_data` 編碼一個陣列。編碼格式如下圖所示：
```
                   7                     0
                  +-----------------------+
array value_data  |                       |
                  :     num_elements      :  <-- unsigned little-endian, 1 or 4 bytes
                  |                       |
                  +-----------------------+
                  |                       |
                  :     field_offset      :  <-- unsigned little-endian, `field_offset_size` bytes
                  |                       |
                  +-----------------------+
                              :
                  +-----------------------+
                  |                       |
                  :     field_offset      :  <-- unsigned little-endian, `field_offset_size` bytes
                  |                       |      (`num_elements + 1` field_offsets)
                  +-----------------------+
                  |                       |
                  :         value         :
                  |                       |
                  +-----------------------+
                              :
                  +-----------------------+
                  |                       |
                  :         value         :  <-- (`num_elements` values)
                  |                       |
                  +-----------------------+
```
陣列的 `value_data` 以 `num_elements` 開頭，這是一個 1 位元組或 4 位元組的無號小端序值，表示陣列中元素的數量。`num_elements` 的位元組數由 `value_header` 中的 `is_large` 指示。接下來是 `field_offset` 清單，共有 `num_elements + 1` 個項目，每個 `field_offset` 都是 `field_offset_size` 位元組的無號小端序值。`field_offset` 表示第 i 個 `value` 起始的位元組偏移量（相對於第一個 `value` 的第一個位元組）。最後一個 `field_offset` 指向最後一個 `value` 的最後一個位元組之後的那個位元組。`field_offset` 清單之後是 `value` 清單，共有 `num_elements` 個 `value` 項目，每個 `value` 都是一個經過編碼的 Variant 值。對於陣列中的第 i 個項目，其值是從第 i 個 `field_offset` 位元組偏移量開始的 Variant `value`。

### 值編碼文法 {#value-encoding-grammar}

編碼值的文法如下：

```
value: <value_metadata> <value_data>?
value_metadata: 1 byte (<basic_type> | (<value_header> << 2))
basic_type: ID from Basic Type table. <value_header> must be a corresponding variation
value_header: <primitive_header> | <short_string_header> | <object_header> | <array_header>
primitive_header: ID from Primitive Type table. <val> must be a corresponding variation of <primitive_val>
short_string_header: unsigned string length in bytes from 0 to 63
object_header: (is_large << 4 | field_id_size_minus_one << 2 | field_offset_size_minus_one)
array_header: (is_large << 2 | field_offset_size_minus_one)
value_data:  <primitive_val> | <short_string_val> | <object_val> | <array_val>
primitive_val: see table for binary representation
short_string_val: UTF-8 encoded bytes
object_val: <num_elements> <field_id>* <field_offset>* <fields>
array_val: <num_elements> <field_offset>* <fields>
num_elements: a 1- or 4-byte unsigned little-endian value (depending on is_large in <object_header>/<array_header>)
field_id: a 1-, 2-, 3-, or 4-byte unsigned little-endian value (depending on field_id_size_minus_one in <object_header>), indexing into the dictionary
field_offset: a 1-, 2-, 3-, or 4-byte unsigned little-endian value (depending on field_offset_size_minus_one in <object_header>/<array_header>), providing the offset in bytes within fields
fields: <value>*
```

每個 `value_data` 都必須與 `value_metadata` 所定義的型別相符。布林與 null 型別沒有對應的 `value_data`，因為其型別本身即定義了其值。

每個 `array_val` 與 `object_val` 的 `field_offset` 都必須恰好包含 `num_elements + 1` 個值。最後一個項目是位於最後一個欄位之後一個位元組的偏移量（即所有欄位的總位元組數）。所有偏移量都是相對於物件或陣列中第一個欄位的第一個位元組而言。

`field_id_size_minus_one` 與 `field_offset_size_minus_one` 表示每個欄位 ID 與偏移量的位元組數。例如，值 0 表示 1 位元組的 ID，1 表示 2 位元組，2 表示 3 位元組，3 表示 4 位元組。陣列與物件的 `is_large` 旗標，用來指示元素數量是以 1 位元組還是 4 位元組的值表示。當元素數量超過 255 時，必須將 `is_large` 設為 true。實作可以對這些欄位中的任一個使用大於必要的數值，這是合法的（例如，對於元素數少於 256 的物件，`is_large` 仍可為 true）。

「short string」基本型別可作為一種最佳化手段，將字串長度併入型別位元組中，適用於少於 64 位元組的字串。它在語意上與「string」基本型別完全相同。

Decimal 型別包含小數位數（scale），但不包含精確度（precision）。小數值隱含的精確度為 `floor(log_10(|val|)) + 1`（當 `val` 為 `0` 時為 `1`）。

注意：Variant 二進位編碼中的 decimal 值，其未縮放值（unscaled value）採用小端序的位元組順序。這與 Parquet 的 DECIMAL 邏輯型別不同，後者對 `BYTE_ARRAY` 與 `FIXED_LEN_BYTE_ARRAY` 等 physical type 採用大端序（big-endian）的二補數編碼。

## 編碼型別 {#encoding-types}
*Variant 的 basic type 列表*

| Basic Type   | ID  | 說明                                              |
|--------------|-----|---------------------------------------------------|
| Primitive    | `0` | 其中一種基本型別                                  |
| Short string | `1` | 長度少於 64 位元組的字串                          |
| Object       | `2` | （字串鍵, variant 值）配對的集合                  |
| Array        | `3` | 由 variant 值組成的有序序列                       |

*Variant 基本型別列表*

| 等價類別             | Variant 實體型別            | 型別 ID | 對應的 Parquet 型別         | 二進位格式                                                                                                          |
|----------------------|-----------------------------|---------|-----------------------------|---------------------------------------------------------------------------------------------------------------------|
| NullType             | null                        | `0`     | UNKNOWN                     | 無                                                                                                                  |
| 布林                 | boolean (True)              | `1`     | BOOLEAN                     | 無                                                                                                                  |
| 布林                 | boolean (False)             | `2`     | BOOLEAN                     | 無                                                                                                                  |
| 精確數值             | int8                        | `3`     | INT(8, true)                | 1 位元組                                                                                                            |
| 精確數值             | int16                       | `4`     | INT(16, true)               | 2 位元組，小端序                                                                                                    |
| 精確數值             | int32                       | `5`     | INT(32, true)               | 4 位元組，小端序                                                                                                    |
| 精確數值             | int64                       | `6`     | INT(64, true)               | 8 位元組，小端序                                                                                                    |
| 雙精度浮點數         | double                      | `7`     | DOUBLE                      | IEEE 格式，小端序                                                                                                   |
| 精確數值             | decimal4                    | `8`     | DECIMAL(precision, scale)   | 1 位元組的小數位數（範圍 [0, 38]），後接小端序的未縮放值（見 Decimal 對照表）                                       |
| 精確數值             | decimal8                    | `9`     | DECIMAL(precision, scale)   | 1 位元組的小數位數（範圍 [0, 38]），後接小端序的未縮放值（見 Decimal 對照表）                                       |
| 精確數值             | decimal16                   | `10`    | DECIMAL(precision, scale)   | 1 位元組的小數位數（範圍 [0, 38]），後接小端序的未縮放值（見 Decimal 對照表）                                       |
| 日期                 | date                        | `11`    | DATE                        | 4 位元組，小端序                                                                                                    |
| 時間戳記             | timestamp                   | `12`    | TIMESTAMP(isAdjustedToUTC=true, MICROS)     | 8 位元組，小端序                                                                                    |
| TimestampNTZ         | timestamp without time zone | `13`    | TIMESTAMP(isAdjustedToUTC=false, MICROS)    | 8 位元組，小端序                                                                                    |
| 單精度浮點數         | float                       | `14`    | FLOAT                       | IEEE 格式，小端序                                                                                                   |
| 二進位               | binary                      | `15`    | BYTE_ARRAY                  | 4 位元組小端序的長度，後接位元組                                                                                    |
| 字串                 | string                      | `16`    | STRING                      | 4 位元組小端序的長度，後接 UTF-8 編碼的位元組                                                                       |
| TimeNTZ              | time without time zone      | `17`    | TIME(isAdjustedToUTC=false, MICROS)          | 8 位元組，小端序                                                                               |
| 時間戳記             | timestamp with time zone    | `18`    | TIMESTAMP(isAdjustedToUTC=true, NANOS)       | 8 位元組，小端序                                                                               |
| TimestampNTZ         | timestamp without time zone | `19`    | TIMESTAMP(isAdjustedToUTC=false, NANOS)      | 8 位元組，小端序                                                                               |
| UUID                 | uuid                        | `20`    | UUID                        | 16 位元組，大端序                                                                                                   |

*等價類別（Equivalence Class）*欄位表示實體編碼型別之間的邏輯等價關係。例如，對包含 "hello" 的字串值所做的使用者運算式，無論該值是以 short string 最佳化編碼，還是以長字串編碼，其行為都應該相同。同樣地，對值為 1 的 *int8* 所做的使用者運算式，其行為應與小數位數為 2、未縮放值為 100 的 decimal16 相同。

*Decimal 對照表*

| Decimal 精確度        | Decimal 值型別     | Variant 實體型別      |
|-----------------------|--------------------|-----------------------|
| 1 <= precision <= 9   | int32              | decimal4              |
| 10 <= precision <= 18 | int64              | decimal8              |
| 19 <= precision <= 38 | int128             | decimal16             |
| > 38                  | 不支援             |                       |

## 字串值必須為 UTF-8 編碼 {#string-values-must-be-utf-8-encoded}

Variant 二進位格式中的所有字串都必須是 UTF-8 編碼。這包括字典的鍵字串值、「short string」值，以及「long string」值。

## 物件欄位 ID 的順序與唯一性 {#object-field-id-order-and-uniqueness}

對於物件，欄位 ID 與偏移量必須依其對應欄位名稱的順序列出，並以字典序排序（對 UTF-8 採用無號位元組順序）。請注意，欄位值本身不需要遵循此順序。因此，偏移量未必按遞增順序列出。為了在建構 Variant 值時保有彈性，欄位值也不需要與欄位 ID 的順序相同。

實作可以依賴此欄位 ID 順序來搜尋欄位名稱。例如，可以對欄位 ID 進行二分搜尋（並結合中繼資料查詢），以找出具有特定名稱的欄位。

欄位名稱區分大小寫。每個物件的欄位名稱都必須唯一。若物件包含兩個同名欄位，無論它們的字典 ID 是否不同，都屬於錯誤。

## 版本與擴充 {#versions-and-extensions}

實作無須解析中繼資料版本高於其所支援版本的 Variant 值。然而，規格可能在不遞增版本 ID 的情況下新增型別。在此情況下，若有需要，實作應能讀取該 Variant 值的其餘部分。

## Shredding {#shredding}

當只需要少數欄位時，單一 Variant 物件的讀取效能可能很差。較好的做法是為個別欄位建立獨立的欄位，這稱為 shredding 或 subcolumnarization。[VariantShredding.md](variantshredding.md) 描述了 Parquet 中的 Variant shredding 規格。
