---
title: "編碼"
linkTitle: "編碼"
weight: 1
---

本檔案包含所有支援的編碼（encoding）規格。

除非頁（page）或編碼的說明文件另有註明，任何編碼都可以搭配任何頁型別（page type）使用。

### 支援的編碼 {#supported-encodings}

目前實作狀態的細節，請參閱[實作狀態](https://parquet.apache.org/docs/file-format/implementationstatus/#encodings)頁面。

| 編碼類型                                         | 編碼列舉值                                                | 支援的型別                                        |
| ------------------------------------------------ | --------------------------------------------------------- | ------------------------------------------------- |
| [Plain](#PLAIN)                                  | PLAIN = 0                                                 | 所有實體型別                                      |
| [字典編碼（Dictionary Encoding）](#DICTIONARY)   | PLAIN_DICTIONARY = 2 (已棄用) <br> RLE_DICTIONARY = 8     | 所有實體型別                                      |
| [運行長度編碼／位元包裝混合（Run Length Encoding / Bit-Packing Hybrid）](#RLE) | RLE = 3                                                   | BOOLEAN、字典索引                                 |
| [Delta Encoding](#DELTAENC)                      | DELTA_BINARY_PACKED = 5                                   | INT32、INT64                                      |
| [Delta-length 位元組陣列](#DELTALENGTH)          | DELTA_LENGTH_BYTE_ARRAY = 6                               | BYTE_ARRAY                                        |
| [Delta 字串](#DELTASTRING)                       | DELTA_BYTE_ARRAY = 7                                      | BYTE_ARRAY、FIXED_LEN_BYTE_ARRAY                  |
| [Byte Stream Split](#BYTESTREAMSPLIT)            | BYTE_STREAM_SPLIT = 9                                     | INT32、INT64、FLOAT、DOUBLE、FIXED_LEN_BYTE_ARRAY |
| [ALP](#ALP)                                      | ALP = 10                                                  | FLOAT、DOUBLE                                     |

### 已棄用的編碼 {#deprecated-encodings}

| 編碼類型                              | 編碼列舉值     |
| ------------------------------------- | -------------- |
| [位元包裝（已棄用）](#BITPACKED)      | BIT_PACKED = 4 |

<a name="PLAIN"></a>
### Plain：(PLAIN = 0) {#plain-plain--0}

支援的型別：全部

這是必須為所有型別都支援的 plain 編碼。它的設計目標是最簡單的編碼：數值會首尾相連、緊密排列地編碼。

只要無法使用更有效率的編碼，就會使用 plain 編碼。它以下列格式儲存資料：
 - BOOLEAN：位元包裝，最低有效位元（LSB）在前（使用與 [RLE／位元包裝混合編碼](#RLE) 相同的打包方式）
 - INT32：4 個位元組，小端序（little-endian）
 - INT64：8 個位元組，小端序
 - INT96：12 個位元組，小端序（已棄用）
 - FLOAT：4 個位元組，IEEE 小端序
 - DOUBLE：8 個位元組，IEEE 小端序
 - BYTE_ARRAY：長度以 4 個位元組的小端序表示，接著是陣列中包含的位元組
 - FIXED_LEN_BYTE_ARRAY：陣列中包含的位元組

對於原生型別，輸出的資料採小端序。浮點數型別則以 IEEE 格式編碼。

對於位元組陣列型別，會先以 4 位元組小端序整數編碼長度，接著是位元組內容。

<a name="DICTIONARY"></a>
### 字典編碼 (PLAIN_DICTIONARY = 2 and RLE_DICTIONARY = 8) {#dictionary-encoding-plain_dictionary--2-and-rle_dictionary--8}
字典編碼會為指定欄位中遇到的值建立字典。字典會以每個欄區塊（column chunk）一個的方式，存放在字典頁（dictionary page）中。這些值會以整數的形式，使用 [RLE／位元包裝混合編碼](#RLE) 儲存。若字典變得太大，不論是大小或相異值的數量，編碼都會退回 plain 編碼。字典頁會先寫入，早於欄區塊的所有資料頁（data page）。

字典頁格式：字典中的項目，以 [plain](#PLAIN) 編碼儲存。

資料頁格式：先以 1 個位元組儲存用來編碼項目 ID 的位元寬度（最大位元寬度 = 32），接著是依上述 RLE／位元包裝方式（使用該位元寬度）編碼的值。

使用 `PLAIN_DICTIONARY` 列舉值已棄用；對於新的 Parquet 檔案，請在資料頁中使用 `RLE_DICTIONARY`，在字典頁中使用 `PLAIN`。

<a name="RLE"></a>
### 運行長度編碼／位元包裝混合 (RLE = 3) {#run-length-encoding--bit-packing-hybrid-rle--3}

此編碼結合位元包裝與運行長度編碼，以更有效率地儲存重複的值。

在位元寬度預先已知且固定的前提下，此編碼的語法如下：
```
rle-bit-packed-hybrid: <length> <encoded-data>
// length is not always prepended, please check the table below for more detail
length := length of the <encoded-data> in bytes stored as 4 bytes little endian (unsigned int32)
encoded-data := <run>*
run := <bit-packed-run> | <rle-run>
bit-packed-run := <bit-packed-header> <bit-packed-values>
bit-packed-header := varint-encode(<bit-pack-scaled-run-len> << 1 | 1)
// we always bit-pack a multiple of 8 values at a time, so we only store the number of values / 8
bit-pack-scaled-run-len := (bit-packed-run-len) / 8
bit-packed-run-len := *see 3 below*
bit-packed-values := *see 1 below*
rle-run := <rle-header> <repeated-value>
rle-header := varint-encode( (rle-run-len) << 1)
rle-run-len := *see 3 below*
repeated-value := value that is repeated, using a fixed-width of round-up-to-next-byte(bit-width)
```

1. 這裡的位元包裝與 [已棄用的位元包裝](#BITPACKED) 編碼所用的順序不同。數值會從每個位元組的最低有效位元排到最高有效位元，但每個數值內部的位元順序，仍維持一般由最高有效位元到最低有效位元的順序。例如，要打包與上方已棄用編碼範例相同的數值：

   使用位元寬度 3 的數字 1 到 7：
   ```
   dec value: 0   1   2   3   4   5   6   7
   bit value: 000 001 010 011 100 101 110 111
   bit label: ABC DEF GHI JKL MNO PQR STU VWX
   ```

   編碼結果如下，空白標示位元組的邊界（共 3 個位元組）：
   ```
   bit value: 10001000 11000110 11111010
   bit label: HIDEFABC RMNOJKLG VWXSTUPQ
   ```

   採用這種打包順序的原因，是為了在小端序硬體上一次反序列化多個位元組時，減少跨字組（word）邊界的情況。因為 4 個位元組可以讀入一個 32 位元暫存器（或 8 個位元組讀入 64 位元暫存器），然後只需透過位移與遮罩（mask）的 OR 運算，就能解包出各個數值。（若要讓這項最佳化在大端序機器上運作，則必須使用 [已棄用的位元包裝](#BITPACKED) 編碼所用的順序。）

2. varint-encode() 即 ULEB-128 編碼，請參閱 https://en.wikipedia.org/wiki/LEB128

3. bit-packed-run-len 與 rle-run-len 必須落在範圍 \[1, 2<sup>31</sup> - 1\] 內。這表示 Parquet 實作一律能以帶正負號的 32 位元整數儲存運行長度。此長度限制並不屬於 Parquet 2.5.0 及更早的規格，但較長的運行無法被最常見的 Parquet 實作讀取，因此在實務上，Parquet 寫入器並不能安全地輸出它們。


請注意，RLE 編碼方法只支援下列幾種資料：

* repetition level（重複層級）與 definition level（定義層級）
* 字典索引
* 資料頁中的布林值，作為 PLAIN 編碼的替代方案

是否要在 `encoded-data` 前面加上四位元組的 `length`，整理於下表：
```
+--------------+------------------------+-----------------+
| Page kind    | RLE-encoded data kind  | Prepend length? |
+--------------+------------------------+-----------------+
| Data page v1 | Definition levels      | Y               |
|              | Repetition levels      | Y               |
|              | Dictionary indices     | N               |
|              | Boolean values         | Y               |
+--------------+------------------------+-----------------+
| Data page v2 | Definition levels      | N               |
|              | Repetition levels      | N               |
|              | Dictionary indices     | N               |
|              | Boolean values         | Y               |
+--------------+------------------------+-----------------+
```

<a name="BITPACKED"></a>
### 位元包裝（已棄用）(BIT_PACKED = 4) {#bit-packed-deprecated-bit_packed--4}

這是僅使用位元包裝的編碼，已棄用；它已被 [RLE／位元包裝](#RLE) 混合編碼取代。每個值都以固定寬度首尾相連地編碼。值與值之間沒有填充位元（最後一個位元組除外，它會以 0 補齊）。例如，若最大 repetition level 為 3（需要 2 個位元），最大 definition level 也是 3（需要 2 個位元），那麼要編碼 30 個值，就需要 30 * 2 = 60 位元 = 8 個位元組。

此實作已被棄用，因為 [RLE／位元包裝](#RLE) 混合編碼是本實作的超集合。基於相容性考量，此實作會由最高有效位元排到最低有效位元，這與 [RLE／位元包裝](#RLE) 混合編碼並不相同。

例如，使用位元寬度 3 的數字 1 到 7：
```
dec value: 0   1   2   3   4   5   6   7
bit value: 000 001 010 011 100 101 110 111
bit label: ABC DEF GHI JKL MNO PQR STU VWX
```
編碼結果如下，空白標示位元組的邊界（共 3 個位元組）：
```
bit value: 00000101 00111001 01110111
bit label: ABCDEFGH IJKLMNOP QRSTUVWX
```

請注意，BIT_PACKED 編碼方法僅支援用於編碼 repetition level 與 definition level。

<a name="DELTAENC"></a>
### Delta Encoding (DELTA_BINARY_PACKED = 5) {#delta-encoding-delta_binary_packed--5}
支援的型別：INT32、INT64

此編碼改編自 D. Lemire 與 L. Boytsov 所描述的 Binary packing 方法，該方法出自論文 ["Decoding billions of integers per second through vectorization"](https://arxiv.org/pdf/1209.2137v5.pdf)。

在 delta 編碼中，我們使用變長整數來儲存各種數字（儲存的並非差值本身）。對於無號值，使用 ULEB128，即 LEB128 的無號版本（https://en.wikipedia.org/wiki/LEB128#Unsigned_LEB128）。對於有號值，則使用 zigzag 編碼（https://developers.google.com/protocol-buffers/docs/encoding#signed-integers）把負值對映為正值，再對結果套用 ULEB128。

Delta 編碼由一個標頭（header），以及依序排列、經過 binary packing 的 delta 編碼值區塊所組成。每個區塊由數個小區塊（miniblock）組成，每個小區塊各自以自己的位元寬度進行 binary packing。

標頭的定義如下：
```
<block size in values> <number of miniblocks in a block> <total value count> <first value>
```
 * 區塊大小是 128 的倍數；以 ULEB128 整數儲存
 * 每個區塊的小區塊數量，必須是區塊大小的因數，使得兩者的商（即一個小區塊中的值數量）為 32 的倍數；
   以 ULEB128 整數儲存
 * 總值數量以 ULEB128 整數儲存
 * 第一個值以 zigzag ULEB128 整數儲存

每個區塊包含：
```
<min delta> <list of bitwidths of miniblocks> <miniblocks>
```
 * 最小差值（min delta）是 zigzag ULEB128 整數（我們計算最小值，是因為位元包裝需要非負整數）
 * 每個小區塊的位元寬度以一個位元組儲存
 * 每個小區塊是依照區塊開頭所儲存的位元寬度，經位元包裝的整數清單

編碼一個區塊時，步驟如下：

1. 計算相鄰元素之間的差值。區塊中的第一個元素，使用前一個區塊的最後一個元素；若是第一個區塊，則使用標頭中儲存的整個序列的第一個值。

2. 計算 frame of reference（即區塊中差值的最小值）。將此最小差值從區塊中所有差值減去，以保證所有值都是非負數。

3. 將 frame of reference（最小差值）以 zigzag ULEB128 整數編碼，接著是各小區塊的位元寬度，然後是每個小區塊中經過 binary packing 的差值（已減去最小差值）。

使用多個區塊，能讓我們透過改變 frame of reference（最小差值），來適應資料的變化。減去新的最小差值後，數值可能變小，這同樣表示我們可以用較低的位元寬度來儲存。

若值的數量不足以填滿最後一個小區塊，我們會把該小區塊填充，使其長度永遠等於一個完整小區塊的值數量乘以位元寬度。填充位元的值應為零，但讀取器也必須接受由任意位元組成的填充。

若在最後一個區塊中，儲存這些值所需的小區塊少於 ```<number of miniblocks in a block>``` 個，那麼用來儲存不需要之小區塊位元寬度的位元組仍會存在，其值應為零，但讀取器也必須接受任意值。不過小區塊的內容本身不會有額外的填充位元組，等同於它們的位元寬度為 0（不論實際位元組的值為何）。讀取器會透過追蹤已讀取的值數量，得知何時停止讀取。

步驟 1) 與 2) 中的減法可能造成有號算術溢位，解碼時對應的加法也會如此。應允許溢位，並以二的補數（2's complement）的環繞方式處理，使原始值能被正確還原。某些程式語言可能需要特別留意這點（例如把所有算術都在無號範圍內進行）。寫入器在對小區塊資料進行位元包裝時，所用的位元數不得超過以 PLAIN 編碼該實體型別所需的位元數（例如 INT32 資料不得使用超過 32 位元）。

以下範例使用 8 作為區塊大小，以保持範例簡短，但在實際情況中這樣的設定是無效的。

#### 範例 1 {#example-1}
1, 2, 3, 4, 5

完成步驟 1) 後，我們計算出差值為：

1, 1, 1, 1

最小差值為 1，完成步驟 2) 後，相對差值變為：

0, 0, 0, 0

最終的編碼資料為：

 標頭：
8（區塊大小）、1（小區塊數量）、5（值數量）、1（第一個值）

 區塊：
1（最小差值）、0（位元寬度）、（位元寬度為 0 時不需要資料）

#### 範例 2 {#example-2}
數列 7, 5, 3, 1, 2, 3, 4, 5，其差值為

-2, -2, -2, 1, 1, 1, 1

最小值為 -2，因此相對差值為：

0, 0, 0, 3, 3, 3, 3

編碼後的資料為：

 標頭：
8（區塊大小）、1（小區塊數量）、8（值數量）、7（第一個值）

 區塊：
-2（最小差值）、2（位元寬度）、00000011111111b（0,0,0,3,3,3,3 以 2 位元打包）

#### 特性 {#characteristics}
此編碼與 [RLE／位元包裝](#RLE) 編碼相似。不過，[RLE／位元包裝](#RLE) 編碼專門用於整個頁中整數範圍很小的情況，例如 repetition level 與 definition level。它在整個頁中只使用單一的位元寬度。
上述的 delta 編碼演算法為每個小區塊儲存一個位元寬度，對編碼整數大小的變化較不敏感。它在某種程度上也等同於做了 RLE 編碼，因為包含完全相同值的區塊，會被位元包裝成寬度為零的位元，因此只剩下標頭。

<a name="DELTALENGTH"></a>
### Delta-length 位元組陣列：(DELTA_LENGTH_BYTE_ARRAY = 6) {#delta-length-byte-array-delta_length_byte_array--6}

支援的型別：BYTE_ARRAY

對於位元組陣列欄位，此編碼總是比 PLAIN 編碼更受偏好。

此編碼中，我們會取出所有位元組陣列的長度，並以 delta 編碼（DELTA_BINARY_PACKED）進行編碼。位元組陣列的資料則緊接在所有長度資料之後，首尾相連地排列。預期的節省來自於長度編碼的成本降低，以及資料本身可能有更好的壓縮效果（資料不再與長度交錯排列）。

資料串流的格式如下：
```
<Delta Encoded Lengths> <Byte Array Data>
```

例如，若資料為 "Hello"、"World"、"Foobar"、"ABCDEF"

則編碼後的資料會由以下區段組成：
- DeltaEncoding(5, 5, 6, 6)（字串長度）
- "HelloWorldFoobarABCDEF"

<a name="DELTASTRING"></a>
### Delta 字串：(DELTA_BYTE_ARRAY = 7) {#delta-strings-delta_byte_array--7}

支援的型別：BYTE_ARRAY、FIXED_LEN_BYTE_ARRAY

此編碼也稱為增量編碼（incremental encoding）或 front compression：對字串序列中的每個元素，儲存前一個項目的前綴長度，加上後綴。

更完整的說明請參閱 https://en.wikipedia.org/wiki/Incremental_encoding。

此編碼以一串經 delta 編碼的前綴長度（DELTA_BINARY_PACKED）儲存，接著是以 delta-length 位元組陣列（DELTA_LENGTH_BYTE_ARRAY）編碼的後綴。

例如，若資料為 "axis"、"axle"、"babble"、"babyhood"

則編碼後的資料會由以下區段組成：
- DeltaEncoding(0, 2, 0, 3)（前綴長度）
- DeltaEncoding(4, 2, 6, 5)（後綴長度）
- "axislebabbleyhood"

請注意，即使是 FIXED_LEN_BYTE_ARRAY，所有長度仍會被編碼，儘管其中有冗餘。

<a name="BYTESTREAMSPLIT"></a>
### Byte Stream Split：(BYTE_STREAM_SPLIT = 9) {#byte-stream-split-byte_stream_split--9}

支援的型別：FLOAT、DOUBLE、INT32、INT64、FIXED_LEN_BYTE_ARRAY

此編碼不會減少資料的大小，但在之後使用壓縮演算法時，可以帶來明顯更好的壓縮率與速度。

此編碼會建立 K 個長度為 N 的位元組串流，其中 K 是該資料型別的位元組大小，N 是資料序列中的元素數量。例如，FLOAT 型別的 K 為 4，DOUBLE 型別的 K 為 8。

每個值的位元組會被分散到對應的串流中。第 0 個位元組進入第 0 個串流，第 1 個位元組進入第 1 個串流，依此類推。串流會依下列順序串接：第 0 個串流、第 1 個串流，依此類推。編碼後串流的總長度為 K * N 位元組。由於此編碼沒有任何用來標示總長度的中繼資料（metadata），串流的結尾同時也是資料頁的結尾。資料頁內不允許有填充。

範例：
原始資料是三個 32 位元浮點數，為求簡單，我們直接看它們的原始二進位表示。
```
       Element 0      Element 1      Element 2
Bytes  AA BB CC DD    00 11 22 33    A3 B4 C5 D6
```
套用轉換後，資料的表示如下：
```
Bytes  AA 00 A3 BB 11 B4 CC 22 C5 DD 33 D6
```

<a name="ALP"></a>
### Adaptive Lossless floating-Point：(ALP = 10) {#adaptive-lossless-floating-point-alp--10}

**截至 2026-08-01，此編碼處於預覽（Preview）階段。**

**注意**：「預覽」表示：
1. 此編碼已定案（規格已穩定）。
2. 生態系中的實作仍在進行中（例如 parquet-java 等），但可能尚未完整。
3. Parquet 社群建議，只有在確定讀取器支援此編碼時，才使用此編碼。
4. 建議寫入器提供選擇加入（opt-in）的旗標，以啟用此編碼。

支援的型別：FLOAT、DOUBLE

此編碼改編自 Afroozeh、Kuffo 與 Boncz（SIGMOD 2024）的論文 [「ALP: Adaptive Lossless floating-Point Compression」](https://dl.acm.org/doi/10.1145/3626717)。

ALP 的做法是：先以十進位縮放（由 *指數* `e` 與 *因子* `f` 控制）把浮點數值轉換為整數，然後套用 Frame of Reference（FOR）編碼與位元包裝。無法無損轉換的值，會另外以 *例外值（exceptions）* 的形式儲存。此編碼對類似十進位的浮點資料（例如金額、感測器讀數）可達到高壓縮率，同時仍完全無損。每個值都獨立編碼，因此可以隨機存取個別值，也能平行編碼與解碼。

ALP 編碼的詳細規格，包括頁配置以及編碼與解碼步驟，請參閱 [AlpEncoding.md](alpencoding.md)。
