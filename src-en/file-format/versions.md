---
title: "Parquet format versions"
linkTitle: "Features and Versions"
weight: 9
---

This page describes how features are added to the [Parquet format
specification](https://github.com/apache/parquet-format) and how they affect
reader and writer compatibility. See the
[Implementation status](implementationstatus.md) page for which implementations
(arrow, parquet-java, arrow-rs, etc.) support each feature.

*Note*: If you find out-of-date information, please open an issue or pull request.

## Feature compatibility {#feature-compatibility}

The Parquet format spec [classifies changes] by their effect on reader and
writer compatibility. Changes differ in their *forward* compatibility — whether
an older reader can read files that use a newer feature.

**Forward compatible** features remain **readable by older readers**, with a
possibly degraded experience: some metadata may be missing or performance may
suffer, but the reader does not fail. Examples:

* **Bloom filters**: a reader that ignores them skips the pruning metadata but
  still reads the data correctly.
* **Logical type annotations** such as `VARIANT`: an older reader reads the
  underlying physical column (e.g. `BYTE_ARRAY`) as raw bytes without applying
  the logical type.

**Forward incompatible** features make the data **unreadable** to older software.
Examples:

* **New encodings** (e.g. the `DELTA_*` encodings, `BYTE_STREAM_SPLIT`,
  `RLE_DICTIONARY`): a reader that does not implement them cannot decode the
  column values.
* **Data Page V2 headers**: a reader that only understands `DataPageHeader`
  cannot parse `DataPageHeaderV2` pages.

[classifies changes]: https://github.com/apache/parquet-format/blob/master/CONTRIBUTING.md#compatibility-and-feature-enablement

## `FileMetadata` version field {#filemetadata-version-field}

Each Parquet file has a `version` field in the [`thrift FileMetadata`]. This
field has historically been used inconsistently: writers populate `1` or `2`
without a consistent relationship to the features actually used. See the
[note in parquet.thrift] and [this discussion][closing-out-2.0] for details.

## `parquet-format` release versions {#parquet-format-release-versions}

The Thrift definition is released independently of implementations such as
parquet-java or arrow-rs, following the Apache release process. This
release version is not recorded in the FileMetaData. Note that
release numbering **DOES NOT FOLLOW** [semantic versioning]:
minor releases (e.g. `2.10.0` to `2.11.0`) sometimes contain forward
incompatible features.

## Adding new features {#adding-new-features}

New features are added by discussion and voting on the [parquet dev mailing list]
(full process in the [contributing guide]). Once approved, a feature is added to the spec and ships in
the next parquet-format release.

[parquet dev mailing list]: https://lists.apache.org/list.html?dev@parquet.apache.org
[semantic versioning]: https://semver.org/
[`thrift FileMetadata`]: https://github.com/apache/parquet-format/blob/c42c2cb4ecfccb38153375e24b702a82fd763cc0/src/main/thrift/parquet.thrift#L1365-L1373
[contributing guide]: https://github.com/apache/parquet-format/blob/master/CONTRIBUTING.md#additionschanges-to-the-format
[note in parquet.thrift]: https://github.com/apache/parquet-format/blob/74001e41f5c5a1856b29be115f9c992cab16a4bf/src/main/thrift/parquet.thrift#L1368-L1373
[closing-out-2.0]: https://lists.apache.org/thread/0bdyyb7qobrxx94x8v7t5z7g2ksnpyr2
[encrypted footer]: https://github.com/apache/parquet-format/blob/master/Encryption.md#54-encrypted-footer-mode
[plaintext footer]: https://github.com/apache/parquet-format/blob/master/Encryption.md#55-plaintext-footer-mode

## Forward incompatible features by version {#forward-incompatible-features-by-version}

Forward incompatible features and the format version each became available in. 
Columns include:

* **Release**: The parquet-format version the feature was released in.
* **Source**: Link to all changes in the parquet-format release.
* **PRs**: The specific pull requests that added the feature to the
  specification (features added before Parquet moved to Apache in 2014 have no
  entry, as the original pull request records no longer exist).
* **Approved**: The mailing list thread where the feature was approved.

<!-- Data driven table, see /layouts/shortcodes -->
| Feature | Release | Source | PRs | Approved | Notes |
| --- | --- | --- | --- | --- | --- |
| [ALP](https://github.com/apache/parquet-format/blob/master/AlpEncoding.md) | [2.14.0](https://github.com/apache/parquet-format/releases/tag/apache-parquet-format-2.14.0) | [2.13.0..2.14.0](https://github.com/apache/parquet-format/compare/apache-parquet-format-2.13.0...apache-parquet-format-2.14.0) | [#557](https://github.com/apache/parquet-format/pull/557) | [2026-07-23](https://lists.apache.org/thread/ld025dzycrhm6dgh8p6157to7d9x8pon) | In [Preview](https://github.com/apache/parquet-format/blob/master/Encodings.md#adaptive-lossless-floating-point-alp--10): the specification is stable but ecosystem implementations are ongoing |
| [BYTE_STREAM_SPLIT<br/>(Additional Types)](https://github.com/apache/parquet-format/blob/master/Encodings.md#byte-stream-split-byte_stream_split--9) | [2.11.0](https://github.com/apache/parquet-format/releases/tag/apache-parquet-format-2.11.0) | [2.10.0..2.11.0](https://github.com/apache/parquet-format/compare/apache-parquet-format-2.10.0...apache-parquet-format-2.11.0) | [#229](https://github.com/apache/parquet-format/pull/229) | [2024-03-18](https://lists.apache.org/thread/nlsj0ftxy7y4ov1678rgy5zc7dmogg6q) |  |
| [LZ4_RAW](https://github.com/apache/parquet-format/blob/master/Compression.md#lz4_raw) | [2.9.0](https://github.com/apache/parquet-format/releases/tag/apache-parquet-format-2.9.0) | [2.8.0..2.9.0](https://github.com/apache/parquet-format/compare/apache-parquet-format-2.8.0...apache-parquet-format-2.9.0) | [#168](https://github.com/apache/parquet-format/pull/168) |  |  |
| [BYTE_STREAM_SPLIT](https://github.com/apache/parquet-format/blob/master/Encodings.md#byte-stream-split-byte_stream_split--9) | [2.8.0](https://github.com/apache/parquet-format/releases/tag/apache-parquet-format-2.8.0) | [2.7.0..2.8.0](https://github.com/apache/parquet-format/compare/apache-parquet-format-2.7.0...apache-parquet-format-2.8.0) | [#144](https://github.com/apache/parquet-format/pull/144) | [2019-12-03](https://lists.apache.org/thread/xs5qt2odm299pxgqb22mty2csc1so5yr) |  |
| [Modular encryption](https://github.com/apache/parquet-format/blob/master/Encryption.md) | [2.7.0](https://github.com/apache/parquet-format/releases/tag/apache-parquet-format-2.7.0) | [2.6.0..2.7.0](https://github.com/apache/parquet-format/compare/apache-parquet-format-2.6.0...apache-parquet-format-2.7.0) | [#94](https://github.com/apache/parquet-format/pull/94), [#142](https://github.com/apache/parquet-format/pull/142) | [2019-01-16](https://lists.apache.org/thread/l8zcwnbrnhjh3w2k1lyb0v6ct5lnzr0h) |  |
| [ZSTD](https://github.com/apache/parquet-format/blob/master/Compression.md#zstd) | [2.4.0](https://github.com/apache/parquet-format/releases/tag/apache-parquet-format-2.4.0) | [2.3.1..2.4.0](https://github.com/apache/parquet-format/compare/apache-parquet-format-2.3.1...apache-parquet-format-2.4.0) | [#70](https://github.com/apache/parquet-format/pull/70) |  |  |
| [LZ4 (deprecated)](https://github.com/apache/parquet-format/blob/master/Compression.md#lz4) | [2.4.0](https://github.com/apache/parquet-format/releases/tag/apache-parquet-format-2.4.0) | [2.3.1..2.4.0](https://github.com/apache/parquet-format/compare/apache-parquet-format-2.3.1...apache-parquet-format-2.4.0) | [#70](https://github.com/apache/parquet-format/pull/70), [#168](https://github.com/apache/parquet-format/pull/168) |  |  |
| [BROTLI](https://github.com/apache/parquet-format/blob/master/Compression.md#brotli) | [2.4.0](https://github.com/apache/parquet-format/releases/tag/apache-parquet-format-2.4.0) | [2.3.1..2.4.0](https://github.com/apache/parquet-format/compare/apache-parquet-format-2.3.1...apache-parquet-format-2.4.0) | [#40](https://github.com/apache/parquet-format/pull/40) |  |  |
| [Data Page V2](https://github.com/apache/parquet-format/blob/96656a543a2165d57cc1c9abefaad7f9aeb563a5/src/main/thrift/parquet.thrift#L724) | [2.0.0](https://github.com/apache/parquet-format/releases/tag/parquet-format-2.0.0) | [1.0.0..2.0.0](https://github.com/apache/parquet-format/compare/parquet-format-1.0.0...parquet-format-2.0.0) |  |  |  |
| [RLE_DICTIONARY](https://github.com/apache/parquet-format/blob/master/Encodings.md#dictionary-encoding-plain_dictionary--2-and-rle_dictionary--8) | [2.0.0](https://github.com/apache/parquet-format/releases/tag/parquet-format-2.0.0) | [1.0.0..2.0.0](https://github.com/apache/parquet-format/compare/parquet-format-1.0.0...parquet-format-2.0.0) |  |  |  |
| [DELTA_LENGTH_BYTE_ARRAY](https://github.com/apache/parquet-format/blob/master/Encodings.md#delta-length-byte-array-delta_length_byte_array--6) | [2.0.0](https://github.com/apache/parquet-format/releases/tag/parquet-format-2.0.0) | [1.0.0..2.0.0](https://github.com/apache/parquet-format/compare/parquet-format-1.0.0...parquet-format-2.0.0) |  |  |  |
| [DELTA_BYTE_ARRAY](https://github.com/apache/parquet-format/blob/master/Encodings.md#delta-strings-delta_byte_array--7) | [2.0.0](https://github.com/apache/parquet-format/releases/tag/parquet-format-2.0.0) | [1.0.0..2.0.0](https://github.com/apache/parquet-format/compare/parquet-format-1.0.0...parquet-format-2.0.0) |  |  |  |
| [DELTA_BINARY_PACKED](https://github.com/apache/parquet-format/blob/master/Encodings.md#delta-encoding-delta_binary_packed--5) | [2.0.0](https://github.com/apache/parquet-format/releases/tag/parquet-format-2.0.0) | [1.0.0..2.0.0](https://github.com/apache/parquet-format/compare/parquet-format-1.0.0...parquet-format-2.0.0) |  |  |  |
| [INT96 (deprecated)](https://github.com/apache/parquet-format/blob/96656a543a2165d57cc1c9abefaad7f9aeb563a5/src/main/thrift/parquet.thrift#L36) | [1.0.0](https://github.com/apache/parquet-format/releases/tag/parquet-format-1.0.0) | [1.0.0](https://github.com/apache/parquet-format/tree/parquet-format-1.0.0) |  |  |  |
| [INT64](https://github.com/apache/parquet-format/blob/96656a543a2165d57cc1c9abefaad7f9aeb563a5/src/main/thrift/parquet.thrift#L35) | [1.0.0](https://github.com/apache/parquet-format/releases/tag/parquet-format-1.0.0) | [1.0.0](https://github.com/apache/parquet-format/tree/parquet-format-1.0.0) |  |  |  |
| [INT32](https://github.com/apache/parquet-format/blob/96656a543a2165d57cc1c9abefaad7f9aeb563a5/src/main/thrift/parquet.thrift#L34) | [1.0.0](https://github.com/apache/parquet-format/releases/tag/parquet-format-1.0.0) | [1.0.0](https://github.com/apache/parquet-format/tree/parquet-format-1.0.0) |  |  |  |
| [FLOAT](https://github.com/apache/parquet-format/blob/96656a543a2165d57cc1c9abefaad7f9aeb563a5/src/main/thrift/parquet.thrift#L37) | [1.0.0](https://github.com/apache/parquet-format/releases/tag/parquet-format-1.0.0) | [1.0.0](https://github.com/apache/parquet-format/tree/parquet-format-1.0.0) |  |  |  |
| [FIXED_LEN_BYTE_ARRAY](https://github.com/apache/parquet-format/blob/96656a543a2165d57cc1c9abefaad7f9aeb563a5/src/main/thrift/parquet.thrift#L40) | [1.0.0](https://github.com/apache/parquet-format/releases/tag/parquet-format-1.0.0) | [1.0.0](https://github.com/apache/parquet-format/tree/parquet-format-1.0.0) |  |  |  |
| [DOUBLE](https://github.com/apache/parquet-format/blob/96656a543a2165d57cc1c9abefaad7f9aeb563a5/src/main/thrift/parquet.thrift#L38) | [1.0.0](https://github.com/apache/parquet-format/releases/tag/parquet-format-1.0.0) | [1.0.0](https://github.com/apache/parquet-format/tree/parquet-format-1.0.0) |  |  |  |
| [BYTE_ARRAY](https://github.com/apache/parquet-format/blob/96656a543a2165d57cc1c9abefaad7f9aeb563a5/src/main/thrift/parquet.thrift#L39) | [1.0.0](https://github.com/apache/parquet-format/releases/tag/parquet-format-1.0.0) | [1.0.0](https://github.com/apache/parquet-format/tree/parquet-format-1.0.0) |  |  |  |
| [BOOLEAN](https://github.com/apache/parquet-format/blob/96656a543a2165d57cc1c9abefaad7f9aeb563a5/src/main/thrift/parquet.thrift#L33) | [1.0.0](https://github.com/apache/parquet-format/releases/tag/parquet-format-1.0.0) | [1.0.0](https://github.com/apache/parquet-format/tree/parquet-format-1.0.0) |  |  |  |
| [Data Page V1](https://github.com/apache/parquet-format/blob/96656a543a2165d57cc1c9abefaad7f9aeb563a5/src/main/thrift/parquet.thrift#L671) | [1.0.0](https://github.com/apache/parquet-format/releases/tag/parquet-format-1.0.0) | [1.0.0](https://github.com/apache/parquet-format/tree/parquet-format-1.0.0) |  |  |  |
| [RLE](https://github.com/apache/parquet-format/blob/master/Encodings.md#run-length-encoding--bit-packing-hybrid-rle--3) | [1.0.0](https://github.com/apache/parquet-format/releases/tag/parquet-format-1.0.0) | [1.0.0](https://github.com/apache/parquet-format/tree/parquet-format-1.0.0) |  |  |  |
| [PLAIN_DICTIONARY](https://github.com/apache/parquet-format/blob/master/Encodings.md#dictionary-encoding-plain_dictionary--2-and-rle_dictionary--8) | [1.0.0](https://github.com/apache/parquet-format/releases/tag/parquet-format-1.0.0) | [1.0.0](https://github.com/apache/parquet-format/tree/parquet-format-1.0.0) |  |  |  |
| [PLAIN](https://github.com/apache/parquet-format/blob/master/Encodings.md#plain-plain--0) | [1.0.0](https://github.com/apache/parquet-format/releases/tag/parquet-format-1.0.0) | [1.0.0](https://github.com/apache/parquet-format/tree/parquet-format-1.0.0) |  |  |  |
| [BIT_PACKED (deprecated)](https://github.com/apache/parquet-format/blob/master/Encodings.md#bit-packed-deprecated-bit_packed--4) | [1.0.0](https://github.com/apache/parquet-format/releases/tag/parquet-format-1.0.0) | [1.0.0](https://github.com/apache/parquet-format/tree/parquet-format-1.0.0) |  |  |  |
| [UNCOMPRESSED](https://github.com/apache/parquet-format/blob/master/Compression.md#uncompressed) | [1.0.0](https://github.com/apache/parquet-format/releases/tag/parquet-format-1.0.0) | [1.0.0](https://github.com/apache/parquet-format/tree/parquet-format-1.0.0) |  |  |  |
| [SNAPPY](https://github.com/apache/parquet-format/blob/master/Compression.md#snappy) | [1.0.0](https://github.com/apache/parquet-format/releases/tag/parquet-format-1.0.0) | [1.0.0](https://github.com/apache/parquet-format/tree/parquet-format-1.0.0) |  |  |  |
| [LZO](https://github.com/apache/parquet-format/blob/master/Compression.md#lzo) | [1.0.0](https://github.com/apache/parquet-format/releases/tag/parquet-format-1.0.0) | [1.0.0](https://github.com/apache/parquet-format/tree/parquet-format-1.0.0) |  |  |  |
| [GZIP](https://github.com/apache/parquet-format/blob/master/Compression.md#gzip) | [1.0.0](https://github.com/apache/parquet-format/releases/tag/parquet-format-1.0.0) | [1.0.0](https://github.com/apache/parquet-format/tree/parquet-format-1.0.0) |  |  |  |

> **Note:** Files with an [encrypted footer] use different magic bytes (`PARE`
> instead of `PAR1`), making it clear to readers they must support modular
> encryption to read the file; [plaintext footer] files use `PAR1` so legacy
> readers can still read their unencrypted columns.

## Forward compatible additions {#forward-compatible-additions}

Older readers can read files that use these features but may not understand the
new information.

<!-- Data driven table, see /layouts/shortcodes -->
| Feature | Release | Source | PRs | Approved | Notes |
| --- | --- | --- | --- | --- | --- |
| [FILE (group)](https://github.com/apache/parquet-format/blob/master/LogicalTypes.md#file) | [2.14.0](https://github.com/apache/parquet-format/releases/tag/apache-parquet-format-2.14.0) | [2.13.0..2.14.0](https://github.com/apache/parquet-format/compare/apache-parquet-format-2.13.0...apache-parquet-format-2.14.0) | [#585](https://github.com/apache/parquet-format/pull/585), [#603](https://github.com/apache/parquet-format/pull/603) | [2026-07-18](https://lists.apache.org/thread/lbtdvq63382fgl2049zb6vn396h9lmfz) |  |
| [INT96 chronological timestamp order](https://github.com/apache/parquet-format/blob/04d56f291ff963e98bc37ab8100e2fc133ff583c/src/main/thrift/parquet.thrift#L1085) | [2.14.0](https://github.com/apache/parquet-format/releases/tag/apache-parquet-format-2.14.0) | [2.13.0..2.14.0](https://github.com/apache/parquet-format/compare/apache-parquet-format-2.13.0...apache-parquet-format-2.14.0) | [#584](https://github.com/apache/parquet-format/pull/584) | [2026-07-06](https://lists.apache.org/thread/4kq2gfgx3cmow26h8ofd93653z9zhs2t) |  |
| [IEEE 754 total order and NaN counts](https://github.com/apache/parquet-format/blob/master/src/main/thrift/parquet.thrift#L1061) | [2.13.0](https://github.com/apache/parquet-format/releases/tag/apache-parquet-format-2.13.0) | [2.12.0..2.13.0](https://github.com/apache/parquet-format/compare/apache-parquet-format-2.12.0...apache-parquet-format-2.13.0) | [#514](https://github.com/apache/parquet-format/pull/514) | [2026-05-26](https://lists.apache.org/thread/h0k0hqo0sojqphnbnrkp8b0gmwdzq9on) |  |
| [Variant shredding](https://github.com/apache/parquet-format/blob/master/VariantShredding.md) | [2.12.0](https://github.com/apache/parquet-format/releases/tag/apache-parquet-format-2.12.0) | [2.11.0..2.12.0](https://github.com/apache/parquet-format/compare/apache-parquet-format-2.11.0...apache-parquet-format-2.12.0) | [#456](https://github.com/apache/parquet-format/pull/456), [#461](https://github.com/apache/parquet-format/pull/461) | [2025-08-24](https://lists.apache.org/thread/obn1yzhgm5zlznwrdpg7f66mswwooxw7) |  |
| [VARIANT](https://github.com/apache/parquet-format/blob/master/VariantEncoding.md) | [2.12.0](https://github.com/apache/parquet-format/releases/tag/apache-parquet-format-2.12.0) | [2.11.0..2.12.0](https://github.com/apache/parquet-format/compare/apache-parquet-format-2.11.0...apache-parquet-format-2.12.0) | [#456](https://github.com/apache/parquet-format/pull/456), [#460](https://github.com/apache/parquet-format/pull/460) | [2025-08-24](https://lists.apache.org/thread/obn1yzhgm5zlznwrdpg7f66mswwooxw7) |  |
| [GEOMETRY (BYTE_ARRAY)](https://github.com/apache/parquet-format/blob/master/LogicalTypes.md#geometry) | [2.11.0](https://github.com/apache/parquet-format/releases/tag/apache-parquet-format-2.11.0) | [2.10.0..2.11.0](https://github.com/apache/parquet-format/compare/apache-parquet-format-2.10.0...apache-parquet-format-2.11.0) | [#240](https://github.com/apache/parquet-format/pull/240) | [2025-02-09](https://lists.apache.org/thread/s6s714c98cn9gg22mnk5nsn7xymym8xo) |  |
| [GEOGRAPHY (BYTE_ARRAY)](https://github.com/apache/parquet-format/blob/master/LogicalTypes.md#geography) | [2.11.0](https://github.com/apache/parquet-format/releases/tag/apache-parquet-format-2.11.0) | [2.10.0..2.11.0](https://github.com/apache/parquet-format/compare/apache-parquet-format-2.10.0...apache-parquet-format-2.11.0) | [#240](https://github.com/apache/parquet-format/pull/240) | [2025-02-09](https://lists.apache.org/thread/s6s714c98cn9gg22mnk5nsn7xymym8xo) |  |
| [Geospatial statistics](https://github.com/apache/parquet-format/blob/master/Geospatial.md#statistics) | [2.11.0](https://github.com/apache/parquet-format/releases/tag/apache-parquet-format-2.11.0) | [2.10.0..2.11.0](https://github.com/apache/parquet-format/compare/apache-parquet-format-2.10.0...apache-parquet-format-2.11.0) | [#240](https://github.com/apache/parquet-format/pull/240) | [2025-02-09](https://lists.apache.org/thread/s6s714c98cn9gg22mnk5nsn7xymym8xo) |  |
| [Binary protocol extensions](https://github.com/apache/parquet-format/blob/master/BinaryProtocolExtensions.md) | [2.11.0](https://github.com/apache/parquet-format/releases/tag/apache-parquet-format-2.11.0) | [2.10.0..2.11.0](https://github.com/apache/parquet-format/compare/apache-parquet-format-2.10.0...apache-parquet-format-2.11.0) | [#254](https://github.com/apache/parquet-format/pull/254) | [2024-09-06](https://lists.apache.org/thread/x3472kldrq5kjnld9ztj1jozz25f40hg) |  |
| [FLOAT16 (FIXED_LEN_BYTE_ARRAY(2))](https://github.com/apache/parquet-format/blob/master/LogicalTypes.md#float16) | [2.10.0](https://github.com/apache/parquet-format/releases/tag/apache-parquet-format-2.10.0) | [2.9.0..2.10.0](https://github.com/apache/parquet-format/compare/apache-parquet-format-2.9.0...apache-parquet-format-2.10.0) | [#184](https://github.com/apache/parquet-format/pull/184) | [2023-10-13](https://lists.apache.org/thread/gyvqcx9ssxkjlrwogqwy7n4z6ofdm871) |  |
| [Size statistics](https://github.com/apache/parquet-format/blob/96656a543a2165d57cc1c9abefaad7f9aeb563a5/src/main/thrift/parquet.thrift#L202) | [2.10.0](https://github.com/apache/parquet-format/releases/tag/apache-parquet-format-2.10.0) | [2.9.0..2.10.0](https://github.com/apache/parquet-format/compare/apache-parquet-format-2.9.0...apache-parquet-format-2.10.0) | [#197](https://github.com/apache/parquet-format/pull/197) | [2023-11-14](https://lists.apache.org/thread/wgobz41mfldbhqpg9q4mdwypghg2cxg2) |  |
| [Bloom filter length](https://github.com/apache/parquet-format/blob/96656a543a2165d57cc1c9abefaad7f9aeb563a5/src/main/thrift/parquet.thrift#L933) | [2.10.0](https://github.com/apache/parquet-format/releases/tag/apache-parquet-format-2.10.0) | [2.9.0..2.10.0](https://github.com/apache/parquet-format/compare/apache-parquet-format-2.9.0...apache-parquet-format-2.10.0) | [#194](https://github.com/apache/parquet-format/pull/194) |  |  |
| [xxHash-based bloom filters](https://github.com/apache/parquet-format/blob/master/BloomFilter.md) | [2.7.0](https://github.com/apache/parquet-format/releases/tag/apache-parquet-format-2.7.0) | [2.6.0..2.7.0](https://github.com/apache/parquet-format/compare/apache-parquet-format-2.6.0...apache-parquet-format-2.7.0) | [#112](https://github.com/apache/parquet-format/pull/112), [#145](https://github.com/apache/parquet-format/pull/145) | [2019-09-09](https://lists.apache.org/thread/ktdx1xp0d2gjfgkcvd29zxvt3cgg88bo) |  |
| [UUID (FIXED_LEN_BYTE_ARRAY(16))](https://github.com/apache/parquet-format/blob/master/LogicalTypes.md#uuid) | [2.6.0](https://github.com/apache/parquet-format/releases/tag/apache-parquet-format-2.6.0) | [2.5.0..2.6.0](https://github.com/apache/parquet-format/compare/apache-parquet-format-2.5.0...apache-parquet-format-2.6.0) | [#71](https://github.com/apache/parquet-format/pull/71), [#93](https://github.com/apache/parquet-format/pull/93) |  |  |
| [Nanosecond TIME/TIMESTAMP](https://github.com/apache/parquet-format/blob/96656a543a2165d57cc1c9abefaad7f9aeb563a5/src/main/thrift/parquet.thrift#L352) | [2.6.0](https://github.com/apache/parquet-format/releases/tag/apache-parquet-format-2.6.0) | [2.5.0..2.6.0](https://github.com/apache/parquet-format/compare/apache-parquet-format-2.5.0...apache-parquet-format-2.6.0) | [#102](https://github.com/apache/parquet-format/pull/102) |  |  |
| [UNKNOWN (always null)](https://github.com/apache/parquet-format/blob/master/LogicalTypes.md#unknown-always-null) | [2.4.0](https://github.com/apache/parquet-format/releases/tag/apache-parquet-format-2.4.0) | [2.3.1..2.4.0](https://github.com/apache/parquet-format/compare/apache-parquet-format-2.3.1...apache-parquet-format-2.4.0) | [#51](https://github.com/apache/parquet-format/pull/51) |  |  |
| [LogicalType union](https://github.com/apache/parquet-format/blob/96656a543a2165d57cc1c9abefaad7f9aeb563a5/src/main/thrift/parquet.thrift#L471) | [2.4.0](https://github.com/apache/parquet-format/releases/tag/apache-parquet-format-2.4.0) | [2.3.1..2.4.0](https://github.com/apache/parquet-format/compare/apache-parquet-format-2.3.1...apache-parquet-format-2.4.0) | [#51](https://github.com/apache/parquet-format/pull/51) |  | Supersedes `ConvertedType` enum<br/>deprecated in [2.9.0](https://github.com/apache/parquet-format/releases/tag/apache-parquet-format-2.9.0) |
| [TIME (INT64)](https://github.com/apache/parquet-format/blob/master/LogicalTypes.md#time) | [2.4.0](https://github.com/apache/parquet-format/releases/tag/apache-parquet-format-2.4.0) | [2.3.1..2.4.0](https://github.com/apache/parquet-format/compare/apache-parquet-format-2.3.1...apache-parquet-format-2.4.0) | [#23](https://github.com/apache/parquet-format/pull/23) |  |  |
| [Page index](https://github.com/apache/parquet-format/blob/master/PageIndex.md) | [2.4.0](https://github.com/apache/parquet-format/releases/tag/apache-parquet-format-2.4.0) | [2.3.1..2.4.0](https://github.com/apache/parquet-format/compare/apache-parquet-format-2.3.1...apache-parquet-format-2.4.0) | [#72](https://github.com/apache/parquet-format/pull/72) |  |  |
| [TIMESTAMP (INT64)](https://github.com/apache/parquet-format/blob/master/LogicalTypes.md#timestamp) | [2.2.0](https://github.com/apache/parquet-format/releases/tag/apache-parquet-format-2.2.0) | [2.1.0..2.2.0](https://github.com/apache/parquet-format/compare/parquet-format-2.1.0...apache-parquet-format-2.2.0) | [#3](https://github.com/apache/parquet-format/pull/3), [#5](https://github.com/apache/parquet-format/pull/5), [#23](https://github.com/apache/parquet-format/pull/23) |  |  |
| [TIME (INT32)](https://github.com/apache/parquet-format/blob/master/LogicalTypes.md#time) | [2.2.0](https://github.com/apache/parquet-format/releases/tag/apache-parquet-format-2.2.0) | [2.1.0..2.2.0](https://github.com/apache/parquet-format/compare/parquet-format-2.1.0...apache-parquet-format-2.2.0) | [#3](https://github.com/apache/parquet-format/pull/3), [#5](https://github.com/apache/parquet-format/pull/5) |  |  |
| [JSON (BYTE_ARRAY)](https://github.com/apache/parquet-format/blob/master/LogicalTypes.md#json) | [2.2.0](https://github.com/apache/parquet-format/releases/tag/apache-parquet-format-2.2.0) | [2.1.0..2.2.0](https://github.com/apache/parquet-format/compare/parquet-format-2.1.0...apache-parquet-format-2.2.0) | [#3](https://github.com/apache/parquet-format/pull/3), [#5](https://github.com/apache/parquet-format/pull/5) |  |  |
| [INTERVAL (FIXED_LEN_BYTE_ARRAY(12))](https://github.com/apache/parquet-format/blob/master/LogicalTypes.md#interval) | [2.2.0](https://github.com/apache/parquet-format/releases/tag/apache-parquet-format-2.2.0) | [2.1.0..2.2.0](https://github.com/apache/parquet-format/compare/parquet-format-2.1.0...apache-parquet-format-2.2.0) | [#3](https://github.com/apache/parquet-format/pull/3), [#5](https://github.com/apache/parquet-format/pull/5) |  |  |
| [Signed and unsigned integer logical types (INT32, INT64)](https://github.com/apache/parquet-format/blob/master/LogicalTypes.md#signed-integers) | [2.2.0](https://github.com/apache/parquet-format/releases/tag/apache-parquet-format-2.2.0) | [2.1.0..2.2.0](https://github.com/apache/parquet-format/compare/parquet-format-2.1.0...apache-parquet-format-2.2.0) | [#3](https://github.com/apache/parquet-format/pull/3), [#5](https://github.com/apache/parquet-format/pull/5), [#51](https://github.com/apache/parquet-format/pull/51) |  |  |
| [DATE (INT32)](https://github.com/apache/parquet-format/blob/master/LogicalTypes.md#date) | [2.2.0](https://github.com/apache/parquet-format/releases/tag/apache-parquet-format-2.2.0) | [2.1.0..2.2.0](https://github.com/apache/parquet-format/compare/parquet-format-2.1.0...apache-parquet-format-2.2.0) | [#3](https://github.com/apache/parquet-format/pull/3), [#5](https://github.com/apache/parquet-format/pull/5) |  |  |
| [BSON (BYTE_ARRAY)](https://github.com/apache/parquet-format/blob/master/LogicalTypes.md#bson) | [2.2.0](https://github.com/apache/parquet-format/releases/tag/apache-parquet-format-2.2.0) | [2.1.0..2.2.0](https://github.com/apache/parquet-format/compare/parquet-format-2.1.0...apache-parquet-format-2.2.0) | [#3](https://github.com/apache/parquet-format/pull/3), [#5](https://github.com/apache/parquet-format/pull/5) |  |  |
| [DECIMAL (INT64)](https://github.com/apache/parquet-format/blob/master/LogicalTypes.md#decimal) | [2.1.0](https://github.com/apache/parquet-format/releases/tag/parquet-format-2.1.0) | [2.0.0..2.1.0](https://github.com/apache/parquet-format/compare/parquet-format-2.0.0...parquet-format-2.1.0) |  |  |  |
| [DECIMAL (INT32)](https://github.com/apache/parquet-format/blob/master/LogicalTypes.md#decimal) | [2.1.0](https://github.com/apache/parquet-format/releases/tag/parquet-format-2.1.0) | [2.0.0..2.1.0](https://github.com/apache/parquet-format/compare/parquet-format-2.0.0...parquet-format-2.1.0) |  |  |  |
| [DECIMAL (FIXED_LEN_BYTE_ARRAY)](https://github.com/apache/parquet-format/blob/master/LogicalTypes.md#decimal) | [2.1.0](https://github.com/apache/parquet-format/releases/tag/parquet-format-2.1.0) | [2.0.0..2.1.0](https://github.com/apache/parquet-format/compare/parquet-format-2.0.0...parquet-format-2.1.0) |  |  |  |
| [DECIMAL (BYTE_ARRAY)](https://github.com/apache/parquet-format/blob/master/LogicalTypes.md#decimal) | [2.1.0](https://github.com/apache/parquet-format/releases/tag/parquet-format-2.1.0) | [2.0.0..2.1.0](https://github.com/apache/parquet-format/compare/parquet-format-2.0.0...parquet-format-2.1.0) |  |  |  |
| [ENUM (BYTE_ARRAY)](https://github.com/apache/parquet-format/blob/master/LogicalTypes.md#enum) | [2.0.0](https://github.com/apache/parquet-format/releases/tag/parquet-format-2.0.0) | [1.0.0..2.0.0](https://github.com/apache/parquet-format/compare/parquet-format-1.0.0...parquet-format-2.0.0) |  |  |  |
| [STRING (BYTE_ARRAY)](https://github.com/apache/parquet-format/blob/master/LogicalTypes.md#string) | [1.0.0](https://github.com/apache/parquet-format/releases/tag/parquet-format-1.0.0) | [1.0.0](https://github.com/apache/parquet-format/tree/parquet-format-1.0.0) |  |  |  |
| [MAP](https://github.com/apache/parquet-format/blob/master/LogicalTypes.md#maps) | [1.0.0](https://github.com/apache/parquet-format/releases/tag/parquet-format-1.0.0) | [1.0.0](https://github.com/apache/parquet-format/tree/parquet-format-1.0.0) |  |  |  |
| [LIST](https://github.com/apache/parquet-format/blob/master/LogicalTypes.md#lists) | [1.0.0](https://github.com/apache/parquet-format/releases/tag/parquet-format-1.0.0) | [1.0.0](https://github.com/apache/parquet-format/tree/parquet-format-1.0.0) |  |  |  |
| [Page CRC32 checksum](https://github.com/apache/parquet-format/blob/96656a543a2165d57cc1c9abefaad7f9aeb563a5/src/main/thrift/parquet.thrift#L829) | [1.0.0](https://github.com/apache/parquet-format/releases/tag/parquet-format-1.0.0) | [1.0.0](https://github.com/apache/parquet-format/tree/parquet-format-1.0.0) |  |  |  |
