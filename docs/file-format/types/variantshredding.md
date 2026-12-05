---
title: "Variant Shredding"
linkTitle: "Variant Shredding"
weight: 5
---

Variant 型別的設計目標，是即使數值型態各異，也能高效地儲存與處理半結構化資料。查詢引擎會以自我描述（self-describing）的格式編碼每個 Variant 值，並在 Parquet 中將其儲存為一個群組（group），內含 `value` 與 `metadata` 兩個 binary 欄位。由於資料往往只是部分同質，將某些欄位抽出成獨立的 Parquet column，可進一步提升效能。此過程稱為 **shredding**。

Shredding 讓我們能利用 Parquet 的 columnar 表示法來達成更精簡的資料編碼、利用 column statistics 進行 data skipping，並支援部分投影（partial projections）。

例如，查詢 `SELECT variant_get(event, '$.event_ts', 'timestamp') FROM tbl` 只需要載入 `event_ts` 欄位；若該 column 已經過 shredding，就能透過 columnar projection 讀取，而不必讀取或反序列化 `event` Variant 的其餘部分。同樣地，對於查詢 `SELECT * FROM tbl WHERE variant_get(event, '$.event_type', 'string') = 'signup'`，`event_type` 這個已 shredding 的 column 之中繼資料可用於跳過資料，並可以延遲（lazily）方式載入 Variant 的其餘部分。

## Variant 中繼資料 {#variant-metadata}

無論 Variant 值是否經過 shredding，Variant 中繼資料都會儲存在最上層的 Variant 群組中、名為 `metadata` 的 binary column 內。

Variant 內所有 `value` column 都必須使用相同的 `metadata`。
Variant 的所有欄位名稱（無論是否經過 shredding）都必須存在於 metadata 中。

## 值的 Shredding {#value-shredding}

Variant 值儲存在名為 `value` 的 Parquet 欄位中。每個 `value` 欄位可能有一個相關聯、名為 `typed_value` 的 shredded 欄位，當值符合特定型別時，會將值儲存於其中。若存在 `typed_value`，讀取端**必須**依照本規範重建 shredded 值。

例如，可將 Variant 欄位 `measurement` 以 `int64` 型別的 `typed_value` 來 shredding 成 long 值：
```
required group measurement (VARIANT(1)) {
  required binary metadata;
  optional binary value;
  optional int64 typed_value;
}
```

存放 variant metadata 與 values 的 Parquet column 必須以名稱存取，而非以位置存取。

一系列的測量值 `34, null, "n/a", 100` 會被儲存為：

| 值      | `metadata`       | `value`               | `typed_value` |
|---------|------------------|-----------------------|---------------|
| 34      | `01 00` v1/空    | null                  | `34`          |
| null    | `01 00` v1/空    | `00`（null）          | null          |
| "n/a"   | `01 00` v1/空    | `13 6E 2F 61`（`n/a`） | null          |
| 100     | `01 00` v1/空    | null                  | `100`         |

`value` 與 `typed_value` 皆為可選欄位，兩者共同用來編碼單一個值。兩個欄位中的值必須依下表解讀：

| `value`  | `typed_value` | 意義                                                        |
|----------|---------------|-------------------------------------------------------------|
| null     | null          | 值缺失；僅對 shredded 物件欄位有效                          |
| non-null | null          | 值存在，且可以是任何型別，包括 null                         |
| null     | non-null      | 值存在，且為 shredded 型別                                  |
| non-null | non-null      | 值存在，且為部分 shredded 的物件                            |

當 `value` 為物件、且 `typed_value` 為 shredded 物件時，該物件即為 _partially shredded_（部分 shredded）。除非 Variant 值是物件，否則寫入端不得產生 `value` 與 `typed_value` 皆為 non-null 的資料。

若在需要值的情境中 Variant 缺失，讀取端必須回傳 Variant null（`00`）：基本型別 0（primitive）與實體型別 0（null）。例如，若 Variant 為必填（如上方的 `measurement`），且 `value` 與 `typed_value` 皆為 null，則回傳的 `value` 必須為 `00`（Variant null）。

### Shredded 值型別 {#shredded-value-types}

Shredded 值必須使用下列 Parquet 型別：

| Variant 型別                | Parquet 實體型別                  | Parquet 邏輯型式         |
|-----------------------------|-----------------------------------|--------------------------|
| boolean                     | BOOLEAN                           |                          |
| int8                        | INT32                             | INT(8, true)             |
| int16                       | INT32                             | INT(16, true)            |
| int32                       | INT32                             |                          |
| int64                       | INT64                             |                          |
| float                       | FLOAT                             |                          |
| double                      | DOUBLE                            |                          |
| decimal4                    | INT32                             | DECIMAL(P, S)            |
| decimal8                    | INT64                             | DECIMAL(P, S)            |
| decimal16                   | BYTE_ARRAY / FIXED_LEN_BYTE_ARRAY | DECIMAL(P, S)            |
| date                        | INT32                             | DATE                     |
| time                        | INT64                             | TIME(false, MICROS)      |
| timestamptz(6)              | INT64                             | TIMESTAMP(true, MICROS)  |
| timestamptz(9)              | INT64                             | TIMESTAMP(true, NANOS)   |
| timestampntz(6)             | INT64                             | TIMESTAMP(false, MICROS) |
| timestampntz(9)             | INT64                             | TIMESTAMP(false, NANOS)  |
| binary                      | BYTE_ARRAY                        |                          |
| string                      | BYTE_ARRAY                        | STRING                   |
| uuid                        | FIXED_LEN_BYTE_ARRAY[len=16]      | UUID                     |
| array                       | GROUP；見下方 Arrays              | LIST                     |
| object                      | GROUP；見下方 Objects             |                          |

#### 基本型別（primitive） {#primitive-types}

基本型別的值可使用上表中對應的 Parquet 基本型別作為 `typed_value` 來進行 shredding。

除非該值是以物件形式 shredding（見 [物件](#objects)），否則 `typed_value` 或 `value`（但不能兩者皆是）必須為 non-null。

#### 陣列 {#arrays}

陣列可以透過為 `typed_value` 使用三層的 Parquet list 來 shredding。

若值不是陣列，`typed_value` 必須為 null。
若值是陣列，`value` 必須為 null。

list 的 `element` 必須是必填群組（required group）。
`element` 群組可以包含 `value` 與 `typed_value` 欄位。當 `typed_value` 不存在或無法表示該元素時，元素的 `value` 欄位會將元素以 Variant 編碼的 `binary` 形式儲存。當不以特定型別 shredding 元素時，可省略 `typed_value` 欄位。當以特定型別 shredding 元素時，可省略 `value` 欄位。然而，兩個欄位中至少必須存在一個。

例如，`tags` Variant 可以用下列定義，shredding 為字串的 list：
```
optional group tags (VARIANT(1)) {
  required binary metadata;
  optional binary value;
  optional group typed_value (LIST) {   # must be optional to allow a null list
    repeated group list {
      required group element {          # shredded element
        optional binary value;
        optional binary typed_value (STRING);
      }
    }
  }
}
```

陣列的所有元素都必須存在（不得缺失），因為 `array` Variant 編碼不允許缺失的元素。亦即，`typed_value` 或 `value`（但不能兩者皆是）必須為 non-null。null 元素必須以 Variant null 的形式編碼於 `value` 中：基本型別 0（primitive）與實體型別 0（null）。

一系列的 `tags` 陣列 `["comedy", "drama"], ["horror", null], ["comedy", "drama", "romance"], null` 會被儲存為：

| 陣列                             | `value`     | `typed_value` | `typed_value...value` | `typed_value...typed_value`    |
|----------------------------------|-------------|---------------|-----------------------|--------------------------------|
| `["comedy", "drama"]`            | null        | non-null      | [null, null]          | [`comedy`, `drama`]            |
| `["horror", null]`               | null        | non-null      | [null, `00`]          | [`horror`, null]               |
| `["comedy", "drama", "romance"]` | null        | non-null      | [null, null, null]    | [`comedy`, `drama`, `romance`] |
| null                             | `00`（null） | null          |                       |                                |

#### 物件 {#objects}

物件的欄位可以使用包含 shredded 欄位的 Parquet 群組作為 `typed_value` 來 shredding。

若值為物件，`typed_value` 必須為 non-null；若值不是物件，`typed_value` 必須為 null。若 `typed_value` 為 null，讀取端可假設該值不是物件；並且可假設 `typed_value` 欄位的值是正確的。也就是說，若 `typed_value` 欄位已滿足必填欄位的要求，讀取端就不需要讀取 `value` column。

`typed_value` 群組中每個 shredded 欄位都表示為一個必填群組，內含可選的 `value` 與 `typed_value` 欄位。當 `typed_value` 無法表示該欄位時，`value` 欄位會以 Variant 編碼的 `binary` 儲存其值。此配置讓讀取端能依據 `value` 與 `typed_value` 的欄位統計資料跳過資料。當不以特定型別 shredding 欄位時，可省略 `typed_value` 欄位。

部分 shredded 物件的 `value` column 絕不可包含以 `typed_value` 中的 Parquet column 表示的欄位（即 shredded 欄位）。讀取端一律可假設資料寫入正確，且 `typed_value` 中的 shredded 欄位不會出現在 `value` 中。因此，若某欄位同時定義於 `value` 與 `typed_value` 的 shredded 欄位中，讀取的結果可能不一致。

例如，Variant 欄位 `event` 可以用下列定義，shredding `event_type`（`string`）與 `event_ts`（`timestamp`）兩個 column：
```
optional group event (VARIANT(1)) {
  required binary metadata;
  optional binary value;                # a variant, expected to be an object
  optional group typed_value {          # shredded fields for the variant object
    required group event_type {         # shredded field for event_type
      optional binary value;
      optional binary typed_value (STRING);
    }
    required group event_ts {           # shredded field for event_ts
      optional binary value;
      optional int64 typed_value (TIMESTAMP(true, MICROS));
    }
  }
}
```

每個具名欄位的群組都必須使用 repetition level（重複層級） `required`。

欄位的 `value` 與 `typed_value` 皆設為 null（缺失），以表示該欄位在 variant 中不存在。若要編碼一個存在但值為 null 的欄位，`value` 必須包含 Variant null：基本型別 0（primitive）與實體型別 0（null）。

當某欄位的 `value` 與 `typed_value` 皆為 non-null 時，引擎應當失敗。若引擎選擇在此情況下繼續讀取，則必須使用 `typed_value` column。讀取端一律可假設資料寫入正確，且只定義了 `value` 或 `typed_value` 其中之一。因此，當 `value` 與 `typed_value` 皆有定義時的讀取結果，可能與只需要其中一個 column 的最佳化讀取結果不一致。

下表顯示第一欄所列的一系列物件會如何被儲存：

| Event 物件                                                                        | `value`                           | `typed_value` | `typed_value.event_type.value` | `typed_value.event_type.typed_value` | `typed_value.event_ts.value` | `typed_value.event_ts.typed_value` | 說明                                                                       |
|-----------------------------------------------------------------------------------|-----------------------------------|---------------|--------------------------------|--------------------------------------|------------------------------|------------------------------------|----------------------------------------------------------------------------|
| `{"event_type": "noop", "event_ts": 1729794114937}`                               | null                              | non-null      | null                           | `noop`                               | null                         | 1729794114937                      | 完全 shredded 的物件                                                       |
| `{"event_type": "login", "event_ts": 1729794146402, "email": "user@example.com"}` | `{"email": "user@example.com"}`   | non-null      | null                           | `login`                              | null                         | 1729794146402                      | 部分 shredded 的物件                                                       |
| `{"error_msg": "malformed: ..."}`                                                 | `{"error_msg": "malformed: ..."}` | non-null      | null                           | null                                 | null                         | null                               | 所有 shredded 欄位皆缺失的物件                                             |
| `"malformed: not an object"`                                                      | `malformed: not an object`        | null          |                                |                                      |                              |                                    | 不是物件（以 Variant string 儲存）                                         |
| `{"event_ts": 1729794240241, "click": "_button"}`                                 | `{"click": "_button"}`            | non-null      | null                           | null                                 | null                         | 1729794240241                      | 欄位 `event_type` 缺失                                                     |
| `{"event_type": null, "event_ts": 1729794954163}`                                 | null                              | non-null      | `00`（欄位存在且為 null）      | null                                 | null                         | 1729794954163                      | 欄位 `event_type` 存在且為 null                                            |
| `{"event_type": "noop", "event_ts": "2024-10-24"}`                                | null                              | non-null      | null                           | `noop`                               | `"2024-10-24"`               | null                               | 欄位 `event_ts` 存在，但不是 timestamp                                     |
| `{ }`                                                                             | null                              | non-null      | null                           | null                                 | null                         | null                               | 物件存在但為空                                                             |
| null                                                                              | `00`（null）                      | null          |                                |                                      |                              |                                    | 物件／值為 null                                                            |
| missing                                                                           | null                              | null          |                                |                                      |                              |                                    | 物件／值缺失                                                               |
| INVALID: `{"event_type": "login", "event_ts": 1729795057774}`                     | `{"event_type": "login"}`         | non-null      | null                           | `login`                              | null                         | 1729795057774                      | 無效：shredded 欄位出現在 `value` 中                                       |
| INVALID: `{"event_type": "login"}`                                                | `{"event_type": "login"}`         | null          |                                |                                      |                              |                                    | 無效：shredded 欄位出現在 `value` 中，而 `typed_value` 為 null             |
| INVALID: `"a"`                                                                    | `"a"`                             | non-null      | null                           | null                                 | null                         | null                               | 無效：`typed_value` 存在，但 `value` 不是物件                              |
| INVALID: `{}`                                                                     | `02 00`（含 0 個欄位的物件）      | null          |                                |                                      |                              |                                    | 無效：物件的 `typed_value` 為 null                                         |

上表中的無效情況，寫入端絕不可產生。讀取端在 `typed_value` 為 non-null 時，必須回傳包含 shredded 欄位的物件。

## 巢狀結構 {#nesting}

任何 Variant `value` 欄位所關聯的 `typed_value`，都可以是前述各節所示的任何 shredded 型別。

例如，上方的 `event` 物件也可以將子欄位 shredding 為物件（`location`）或陣列（`tags`）。

```
optional group event (VARIANT(1)) {
  required binary metadata;
  optional binary value;
  optional group typed_value {
    required group event_type {
      optional binary value;
      optional binary typed_value (STRING);
    }
    required group event_ts {
      optional binary value;
      optional int64 typed_value (TIMESTAMP(true, MICROS));
    }
    required group location {
      optional binary value;
      optional group typed_value {
        required group latitude {
          optional binary value;
          optional double typed_value;
        }
        required group longitude {
          optional binary value;
          optional double typed_value;
        }
      }
    }
    required group tags {
      optional binary value;
      optional group typed_value (LIST) {
        repeated group list {
          required group element {
            optional binary value;
            optional binary typed_value (STRING);
          }
        }
      }
    }
  }
}
```

# Data Skipping {#data-skipping}

當 `value` 永遠為 null（缺失）時，`typed_value` column 的統計資料可用於檔案、列群組（row group）或頁（page）的跳過（skipping）。

當對應的 `value` column 全為 null 時，所有值都必須是 shredded 的 `typed_value` 欄位型別。由於型別已知，與該型別值的比較是有效的。`IS NULL`／`IS NOT NULL` 與 `IS NAN`／`IS NOT NAN` 的過濾結果同樣有效。

與其他型別之值的比較不一定有效，因此不應跳過資料。

Variant 的型別轉換（casting）行為交由處理引擎決定。例如，將字串解讀為 timestamp 的結果，可能取決於引擎的 SQL 工作階段時區。

## 重建 Shredded Variant {#reconstructing-a-shredded-variant}

可以使用遞迴演算法還原未經 shredding 的 Variant 值，其初始呼叫為 `construct_variant`，並傳入最上層 Variant 群組的欄位。

```python
def construct_variant(metadata: Metadata, value: Variant, typed_value: Any) -> Variant:
    """Constructs a Variant from value and typed_value"""
    if typed_value is not None:
        if isinstance(typed_value, dict):
            # this is a shredded object
            object_fields = {
                name: construct_variant(metadata, field.value, field.typed_value)
                for name, field in typed_value.items()
            }

            if value is not None:
                # this is a partially shredded object
                assert isinstance(value, VariantObject), "partially shredded value must be an object"
                assert typed_value.keys().isdisjoint(value.keys()), "object keys must be disjoint"

                # union the shredded fields and non-shredded fields
                # (field IDs and offsets must be in the order of the
                # corresponding field names, sorted lexicographically
                # (unsigned byte ordering for UTF-8))
                return VariantObject(metadata, object_fields).union(VariantObject(metadata, value))

            else:
                return VariantObject(metadata, object_fields)

        elif isinstance(typed_value, list):
            # this is a shredded array
            assert value is None, "shredded array must not conflict with variant value"

            elements = [
                construct_variant(metadata, elem.value, elem.typed_value)
                for elem in list(typed_value)
            ]
            return VariantArray(metadata, elements)

        else:
            # this is a shredded primitive
            assert value is None, "shredded primitive must not conflict with variant value"

            return primitive_to_variant(typed_value)

    elif value is not None:
        return Variant(metadata, value)

    else:
        # value is missing
        return None

def primitive_to_variant(typed_value: Any) -> Variant:
    if isinstance(typed_value, int):
        return VariantInteger(typed_value)
    elif isinstance(typed_value, str):
        return VariantString(typed_value)
    ...
```


## 反向與正向相容性 {#backward-and-forward-compatibility}

Shredding 是 Variant 的選用功能，讀取端必須繼續能讀取只包含 `value` 與 `metadata` 欄位的群組。

不寫入 shredded 值的引擎，必須能依本規範讀取 shredded 值，否則必須失敗。

不同檔案可能包含互相衝突的 shredding 結構描述（schema）。也就是說，檔案中同一個 Variant 可能有不同的 `typed_value` column，且其型別互不相容。可能無法推斷或指定單一的 shredded 結構描述，使表中所有 Parquet 檔案都能在不重建為 Variant 值的情況下讀取。
