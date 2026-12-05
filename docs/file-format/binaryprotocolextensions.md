---
title: "二進位協定擴展（Binary Protocol Extensions）"
linkTitle: "二進位協定擴展（Binary Protocol Extensions）"
weight: 1
---

`binary` 型別的 Thrift field-id `32767` 之擴展機制具有以下幾項理想的特性：

* 既有的讀取器無須任何修改即會忽略這些擴展  
* 既有的讀取器會以極低的處理負擔忽略擴展位元組  
* 擴展的內容可以自由定義，並以任何格式編碼，且此格式不限於 Thrift。  
* 擴展可以附加到既有的已序列化 Thrift 結構之後，[無須 Thrift 函式庫即可操作](#appending-extensions-to-thrift)（也無須變更 thrift IDL）。

由於只保留了一個 field-id，擴展位元組本身需要消歧義（disambiguation），否則讀取器將無法安全地解碼擴展。此工作交由實作者負責，實作者必須（MUST）在擴展位元組中放入足夠的唯一狀態以供消歧義。只要在擴展位元組的開頭或結尾加上 [UUID](https://en.wikipedia.org/wiki/Universally\_unique\_identifier)，即可相對容易地達成此目的。本規範未指定消歧義機制，以便讓實作者有更大的彈性。

綜合以上內容，以下以範例說明：若要擴展 `FileMetaData`，其在線路上的格式會如下所示。

    N-1 bytes | Thrift compact protocol encoded FileMetaData (minus \0 thrift stop field)
    4 bytes   | 08 FF FF 01 (long form header for 32767: binary)
    1-5 bytes | ULEB128(M) encoded size of the extension
    M bytes   | extension bytes
    1 byte    | \0 (thrift stop field)

只保留一個 field-id 還有一項額外的（坦白說並非本意的）特性。它會造成擴展空間的稀缺，並使廠商較不願將擴展保持私有。對廠商而言，擁有某個擴展，意味著即使其他廠商的擴展已公開，兩者也無法併用。要達成最佳的互通性並保有持續實驗的能力，最簡單的途徑是將擴展推動標準化，並在（現已）標準化的版本之上，於內部繼續實驗其他想法。

#### 標準化的路徑 {#path-to-standardization}

到目前為止，上述規範說明了不同廠商如何在互不干擾的前提下新增擴展。只要擴展保持私有，這套做法便運作良好。

難免（也是可取的）某些擴展會被納入正式規範。依擴展性質的不同，遷移（migration）可以走不同的路徑。設計所有此類遷移不在本文件範圍之內，但我們會在[範例](#examples)中說明其中部分路徑。

## 範例 {#examples}

為說明此擴展機制的適用性，我們提供 Parquet 的虛構擴展範例，並說明當社群決定將其採納為正式規範時，遷移可能如何進行。

### Footer {#footer}

引入以 FlatBuffers 編碼的 `FileMetaData` 變體。此變體效能更佳，且能擴展到欄位數極多的資料表，這是目前的 Thrift `FileMetaData` 難以應付的。

在私有形式下，Parquet 檔案的 footer（檔尾）會如下所示：

    N-1 bytes | Thrift compact protocol encoded FileMetaData (minus \0 thrift stop field)
    4 bytes   | 08 FF FF 01 (long form header for 32767: binary)
    1-5 bytes | ULEB128(K+28) encoded size of the extension
    K bytes   | FlatBuffers representation (v0) of FileMetaData
    4 bytes   | little-endian crc32(flatbuffer)
    4 bytes   | little-endian size(flatbuffer)
    4 bytes   | little-endian crc32(size(flatbuffer))
    16 bytes  | some-UUID
    1 byte    | \0 (thrift stop field)
    4 bytes   | PAR1

some-UUID 是為此擴展選定的 UUID，並在（可能屬於內部的）實驗中全程使用。它被放在結尾，以便反向解析時能偵測到此擴展。小端序（little-endian）的大小與 crc32 同樣位於結尾，以便反向高效地解析 footer，而無須解析其前方的 Thrift compact protocol。

某個時間點實驗告一段落，擴展會公開分享給社群。此擴展被提議納入標準，並附上取代既有 `FileMetaData` 的遷移計畫。

社群會審查此提案，並（可能）提議修改 FlatBuffers IDL 的表示方式。此外，由於此擴展是既有結構的*取代*，它必須：

1. 具備日後可被擴展的某種方式，與其所取代的結構相似。由於擴展機制只允許單一擴展，若沒有這項機制，遷移期間便無法存在 footer 擴展。  
2. 考量其過渡形式，即同時存在 **Thrift** `FileMetaData` 與 **FlatBuffers** `FileMetaData`。  
3. 考量其最終形式，此時 `32767: binary` 的長格式標頭可能已不存在。

設計獲得批准後，新的 `FileMetaData` 編碼將依以下遷移計畫定案。未來 N 年內，寫入器會同時寫入 Thrift 與 FlatBuffers 的 `FileMetaData`。其格式與私有形式大致相同，只是 FlatBuffers IDL 可能不同：

    N-1 bytes | Thrift compact protocol encoded FileMetaData (minus \0 thrift stop field)
    4 bytes   | 08 FF FF 01 (long form header for 32767: binary)
    1-5 bytes | ULEB128(K+28) encoded size of the extension
    K bytes   | FlatBuffers representation (v1) of FileMetaData
    4 bytes   | little-endian crc32(flatbuffer)
    4 bytes   | little-endian size(flatbuffer)
    4 bytes   | little-endian crc32(size(flatbuffer))
    16 bytes  | some-other-UUID
    1 byte    | \0 (thrift stop field)
    4 bytes   | PAR1

遷移期結束後，Parquet 檔案的結尾可能如下所示：

    K bytes   | FlatBuffers representation (v1) of FileMetaData
    4 bytes   | little-endian crc32(flatbuffer)
    4 bytes   | little-endian size(flatbuffer)
    4 bytes   | little-endian crc32(size(flatbuffer))
    4 bytes   | PAR3

在這個範例中，可以看到此擴展所涉及的幾項設計決策：

* 獲採納的標準變更有一個新的 some-other-UUID，且此時 Thrift `FileMetaData` 本身已無法再被擴展。  
* footer 的長度與長度本身的 crc32，可確保新的讀取器在檔案中這 8 個關鍵位元組出現損毀位元時，不會讀取超出範圍的位元組。  
* 對 flatbuffer 表示法計算 crc32，使 Parquet 的中繼資料也具有 crc32 保護，可以說這比資料的 crc32 更為重要。  
* 新的編碼本身，必須（MUST）具備日後可被擴展的某種方式（與 Thrift 在本規範中的做法相似）。

### 編碼 {#encoding}

社群正在實驗一種新的編碼擴展。同時，他們希望讓這些新編碼的 Parquet 檔案對所有人都可讀取。因此，他們透過擴展 `ColumnMetaData` 結構來加入新編碼。此擴展會在 Parquet 檔案中儲存偏移量（offset），指向該欄位中新的、重複編碼資料所在的位置。新的寫入器會小心地將所有新編碼放在列群組（row group）的開頭，並將所有舊編碼放在列群組的末尾。這種配置可將對不知道新編碼的讀取器造成的干擾降到最低。

在私有形式下，Parquet 檔案如下所示：

    4 bytes   | PAR1
              |             | Column b (new encoding)
              |             | Column c (new encoding)
    R bytes   |  Row Group  | Column a
              |     0       | Column d
              |             | Column b (old encoding)
              |             | Column c (old encoding)
              |             | FileMetaData
              |             | ColumnMetaData: a
              |             | ColumnMetaData: b
    F bytes   |             | <extension-blob with offsets to new encoding>
              |             | ColumnMetaData: c
              |             | <extension-blob with offsets to new encoding>
              |             | ColumnMetaData: d
    4 bytes   | PAR1

自訂讀取器會依 Thrift IDL 編譯，將 field-id 32767 定義為 binary 欄位。如此一來，讀取器便能辨識擴展，並檢查擴展位元組以尋找 UUID 消歧義識別碼。若找到，它會從其餘位元組中解碼偏移量，並讀取檔案中包含新編碼的區域。

若此編碼獲得批准，它便會以 `Encodings` 中新增的一種型別加入正式規範。屆時，此擴展以及列群組中重複的資料都將不再需要。

## 將擴展附加到 Thrift {#appending-extensions-to-thrift}

```c++
void AppendUleb(uint32_t x, std::string* out) {
  while (true) {
    uint8_t c = x & 0x7F;
    if (x < 0x80) return out->push_back(c);
    out->push_back(c + 0x80);
    x >>= 7;
  }
};

std::string AppendExtension(std::string thrift, const std::string& ext) {
  assert(thrift.back() == '\x00');   // there was a stop field in the first place
  thrift.back() = '\x08';      // replace stop field with binary type
  AppendUleb(32767, &thrift);  // field-id
  AppendUleb(ext.size(), &thrift);
  thrift += ext;
  thrift += '\x00';  // add the stop field
  return thrift;
}
```
