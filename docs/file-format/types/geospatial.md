---
title: "地理空間型別"
linkTitle: "地理空間型別"
weight: 5
---

本文件包含地理空間型別與統計資訊的規格。

# 背景 {#background}

Geometry 與 Geography 類別階層，以及其 Well-Known Text (WKT) 與 Well-Known Binary (WKB) 序列化格式（支援 XY、XYZ、XYM、XYZM 的 ISO 變體），是由 [OpenGIS Implementation Specification for Geographic information - Simple feature access - Part 1: Common architecture][sfa-part1] 定義，該規格來自 [OGC (Open Geospatial Consortium)][ogc]。

本文件首次採用的 OGC 標準版本為 1.2.1，但只要 WKB 表示法維持 wire-compatible，未來的版本也可以採用。

[sfa-part1]: https://portal.ogc.org/files/?artifact_id=25355
[ogc]: https://www.ogc.org/standard/sfa/

## 座標參考系統（Coordinate Reference System） {#coordinate-reference-system}

座標參考系統（Coordinate Reference System，CRS）是一種對應方式，說明座標如何對應到地球上的位置。

預設的 CRS `OGC:CRS84` 表示地理空間特徵必須以經度／緯度的順序儲存，並以 WGS84 datum 為基準。

非預設的 CRS 值可以由任何字串指定，只要該字串能唯一識別與此型別相關聯的座標參考系統即可。為了提高互通性，以下是建議（但不限於）的 CRS 格式：
* `<projjson>` - 直接嵌入完整 CRS 定義，採用 [PROJJSON](https://proj.org/en/stable/specifications/projjson.html) 規格。`OGC:CRS83` 的範例：`{"$schema": "https://proj.org/schemas/v0.7/projjson.schema.json","type": "GeographicCRS","name": "NAD83 (CRS83)","datum": {"type": "GeodeticReferenceFrame"...`
* `<authority>:<code>` - 其中 `<authority>` 代表某些知名的權威機構，`code` 則是該機構用來識別 CRS 的代碼。範例包括 `OGC:CRS84`、`OGC:CRS83`、`OGC:CRS27`、`EPSG:4326`、`EPSG:3857`、`IGNF:ATI`。若要查詢部分知名權威機構所提供的座標參考系統定義，請參閱 [https://spatialreference.org/](https://spatialreference.org/)。
* `srid:<identifier>` -  使用 [Spatial reference identifier (SRID)](https://en.wikipedia.org/wiki/Spatial_reference_system#Identifier) 的參照方式，其中 <identifier> 為數字形式的 SRID 值。例如：`srid:0`。
* `projjson:<key_name>` - 其中 <key_name> 指向檔案鍵值中繼資料（file key-value metadata）內的某個鍵，該鍵所儲存的是 [PROJJSON](https://proj.org/en/stable/specifications/projjson.html) 格式的 CRS 定義。

對於地理 CRS，經度的範圍為 [-180, 180]，緯度的範圍為 [-90, 90]。

[srid]: https://en.wikipedia.org/wiki/Spatial_reference_system#Identifier

## 邊的內插演算法（Edge Interpolation Algorithm） {#edge-interpolation-algorithm}

用於內插邊的演算法。其值為以下之一：

* `SPHERICAL`：邊以球面上的測地線（geodesic）進行內插。
* `VINCENTY`：[https://en.wikipedia.org/wiki/Vincenty%27s_formulae](https://en.wikipedia.org/wiki/Vincenty%27s_formulae)
* `THOMAS`：Thomas, Paul D. Spheroidal geodesics, reference systems, & local geometry. US Naval Oceanographic Office, 1970.
* `ANDOYER`：Thomas, Paul D. Mathematical models for navigation systems. US Naval Oceanographic Office, 1965.
* `KARNEY`：[Karney, Charles FF. "Algorithms for geodesics." Journal of Geodesy 87 (2013): 43-55](https://link.springer.com/content/pdf/10.1007/s00190-012-0578-z.pdf)，以及 [GeographicLib](https://geographiclib.sourceforge.io/)

# 邏輯型別 {#logical-types}

支援兩種地理空間邏輯型別註記：
* `GEOMETRY`：以 WKB 格式表示的地理空間特徵，採用線性／平面的邊內插。請參閱 [Geometry](logicaltypes.md#geometry)
* `GEOGRAPHY`：以 WKB 格式表示的地理空間特徵，採用明確指定的（非線性／非平面的）邊內插演算法。請參閱 [Geography](logicaltypes.md#geography)

# 統計資訊 {#statistics}

`GeospatialStatistics` 是專門用於 `GEOMETRY` 與 `GEOGRAPHY` 邏輯型別的結構（struct），用來儲存欄區塊（column chunk）的統計資訊。它是 `ColumnMetaData` 中的選用欄位，包含下文將詳細說明的 [邊界框](#bounding-box) 與 [地理空間型別](#geospatial-types)。

## 邊界框（Bounding Box） {#bounding-box}

地理空間實例（instance）至少具有兩個座標維度：X 與 Y，分別表示每個點的二維座標。請注意，X 是經度（longitude）或東距（easting），Y 是緯度（latitude）或北距（northing）。地理空間實例可以選擇性地為每個點附加 Z 及／或 M 值。

Z 值引入第三個維度的座標，通常用來表示高度或標高。

M 值讓地理空間實例能在第四個維度上記錄一個數值。這些值可以作為線性參考值（例如公路的里程樁值）、時間戳記，或由 CRS 所定義的其他數值。

邊界框以下方的 thrift 結構表示，記錄每個座標軸的最小值與最大值配對。請注意，X 與 Y 值一律存在；對於二維地理空間實例，則省略 Z 與 M。

計算邊界框時，座標維度中的 null 或 NaN 值會被略過。例如，`POINT (1 NaN)` 會對 X 貢獻一個值，但對邊界框的 Y、Z 或 M 維度都不貢獻任何值。若某個維度只包含 null 或 NaN 值，該維度就會從邊界框中省略。若 X 或 Y 維度缺失，則不會產生邊界框本身。

僅就 X 值而言，xmin 可能大於 xmax。在此情況下，若某物件包含滿足 `x >= xmin` 或 `x <= xmax` 的 X，則該物件可能符合此邊界框。這種環繞（wraparound）只會發生在對應的邊界框跨越國際換日線（antimeridian）時。以地理用語來說，`xmin`、`xmax`、`ymin` 與 `ymax` 的概念也分別稱為 `westernmost`、`easternmost`、`southernmost` 與 `northernmost`。

對於 `GEOGRAPHY` 型別，X 與 Y 值限制在標準範圍內：X 為 [-180, 180]，Y 為 [-90, 90]。

```thrift
struct BoundingBox {
  1: required double xmin;
  2: required double xmax;
  3: required double ymin;
  4: required double ymax;
  5: optional double zmin;
  6: optional double zmax;
  7: optional double mmin;
  8: optional double mmax;
}
```

## 地理空間型別（Geospatial Types） {#geospatial-types}

此為 `GEOMETRY` 或 `GEOGRAPHY` 欄位中所有實例的地理空間型別清單；若型別未知，則為空清單。

此清單借用自 [GeoParquet 的 geometry_types][geometry-types]，但清單中的值為 [WKB（ISO 變體）整數代碼][wkb-integer-code]。下表列出最常見的地理空間型別及其代碼：

| 型別               | XY   | XYZ  | XYM  | XYZM |
| :----------------- | :--- | :--- | :--- | :--- |
| Point              | 0001 | 1001 | 2001 | 3001 |
| LineString         | 0002 | 1002 | 2002 | 3002 |
| Polygon            | 0003 | 1003 | 2003 | 3003 |
| MultiPoint         | 0004 | 1004 | 2004 | 3004 |
| MultiLineString    | 0005 | 1005 | 2005 | 3005 |
| MultiPolygon       | 0006 | 1006 | 2006 | 3006 |
| GeometryCollection | 0007 | 1007 | 2007 | 3007 |

此外，適用以下規則：
- 多個值組成的清單表示存在多種地理空間型別（例如 `[0003, 0006]`）。
- 空陣列明確表示地理空間型別未知。
- 清單中的地理空間型別必須唯一（例如 `[0001, 0001]` 不合法）。

[geometry-types]: https://github.com/opengeospatial/geoparquet/blob/v1.1.0/format-specs/geoparquet.md?plain=1#L159
[wkb-integer-code]: https://en.wikipedia.org/wiki/Well-known_text_representation_of_geometry#Well-known_binary

# 座標軸順序 {#coordinate-axis-order}

儲存於 Parquet 中的 WKB 座標與邊界框的座標軸順序，遵循 WKB 座標軸順序的事實標準，因此一律為 (x, y)，其中 x 為東距或經度，y 為北距或緯度。此順序會明確覆寫 CRS 中所指定的座標軸順序。
