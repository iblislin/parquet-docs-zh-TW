---
title: "Configurations"
linkTitle: "Configurations"
weight: 5
---

### Row Group Size {#row-group-size}

Larger row groups allow for larger column chunks which makes it
possible to do larger sequential IO.  Larger groups also require more buffering in
the write path (or a two pass write).  We recommend large row groups (512MB - 1GB).
Since an entire row group might need to be read, we want it to completely fit on
one HDFS block.  Therefore, HDFS block sizes should also be set to be larger.  An
optimized read setup would be: 1GB row groups, 1GB HDFS block size, 1 HDFS block
per HDFS file.

### Data Page Size {#data-page-size}
Data page size is a tradeoff. Small pages are better for point lookups, because a
reader decompresses and decodes less data to read one value. Large pages need less
metadata, because a column chunk has fewer page headers and fewer page index
entries. Large pages also typically compress and encode better.

A page is not necessarily the unit of IO. Readers can combine the fetches of
adjacent pages into one larger read to reduce IO time.

No single page size fits all workloads. Choose the page size for the workload,
the storage system, and the engine that reads the files.
