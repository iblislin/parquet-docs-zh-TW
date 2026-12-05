---
title: "為 Parquet-Java 貢獻"
linkTitle: "為 Parquet-Java 貢獻"
weight: 3
description: >
  如何為 Parquet-Java 貢獻
---

Pull Requests
-------------

我們偏好以 GitHub pull request 的形式接收貢獻。請將 pull request 送到 [github.com/apache/parquet-java](https://github.com/apache/parquet-java) 儲存庫。如果您先前是從舊位置 fork 了 Parquet，您需要新增遠端，或將 origin 遠端更新為 [https://github.com/apache/parquet-java.git](https://github.com/apache/parquet-java.git)。以下是幾點能讓您的貢獻順利被接受的建議：

1.  盡可能將工作拆分為小而單一用途的修補程式（patch）。若要合併一次包含大量彼此無關功能的大型變更，困難得多。
2.  在 [Parquet-Java issues](https://github.com/apache/parquet-java/issues) 上建立一個 Issue。
3.  以針對 master 分支的 GitHub pull request 提交修補程式。教學可參閱 GitHub 關於 fork 儲存庫與發送 pull request 的指南。請在 pull request 名稱前加上 Issue 編號 `GH-2935`：（例如：[https://github.com/apache/parquet-java/pull/2951](https://github.com/apache/parquet-java/pull/2951)）。
4.  確認您的程式碼通過單元測試。您可以在根目錄執行 `mvn test` 來執行測試。
5.  為您的程式碼新增單元測試。
6.  所有 Pull Request 都會在 [GitHub Actions](https://github.com/apache/parquet-java/actions) 上自動測試。

如果您想回報錯誤但沒有時間修復，仍可以[提出 issue](https://github.com/apache/parquet-java/issues)，或寄信到郵件列表（mailing list，[dev@parquet.apache.org](mailto:dev@parquet.apache.org)）。

測試
-------

### AssertJ {#assertj}

建議優先使用 [AssertJ](https://assertj.github.io/doc/) 提供的斷言（assertion），因為這些斷言具有豐富且直觀的強型別集合。檢查可以用流暢的寫法表達，斷言失敗時 AssertJ 會提供豐富的上下文。此外，AssertJ 在集合與例外（exception）上的測試功能也很強大。更多範例請參閱[使用指南](https://assertj.github.io/doc/#assertj-core-quick-start)。

```java
// bad: will only say true != false when check fails
assertTrue(x instanceof Xyz);

// better: will show type of x when check fails
assertThat(x).isInstanceOf(Xyz.class);

// bad: will only say true != false when check fails
assertTrue(schema.getFields().stream().map(Type::getName).toList().containsAll(expected));

// better: will show content of expected and of field names if check fails
assertThat(schema.getFields()).extracting(Type::getName).containsExactly("a", "b", "c");
```

```java
// ok
assertNotNull(columnPaths);
assertEquals(columnPaths.size(), 4);

// better: will show the content of columnPaths if check fails
assertThat(columnPaths).isNotNull().hasSize(4);

// or
assertThat(columnPaths).isNotNull().hasSameSizeAs(expected).hasSize(4);
```

```java
// if the specific element doesn't match the value, it won't show the content and its index
assertThat(pathElements).hasSize(3);
assertThat(pathElements.get(0)).isEqualTo("a");
assertThat(pathElements.get(1)).isEqualTo("b");
assertThat(pathElements.get(2)).isEqualTo("c");

// better: all checks can be combined and the content of the list will be shown if any check fails
assertThat(pathElements).hasSize(3).containsExactly("a", "b", "c");

// better: if a specific element is checked, the content and its index will be also shown
assertThat(pathElements).contains("b", atIndex(1));
```

```java
// if any key doesn't exist, it won't show the content of the map
assertThat(keyValueMetadata.get("writer")).isEqualTo("parquet-java");
assertThat(keyValueMetadata.get("created_by")).isNotNull();
assertThat(keyValueMetadata.get("parquet.version")).startsWith("1.");

// better: all checks can be combined and the content of the map will be shown if any check fails
assertThat(keyValueMetadata)
    .containsEntry("writer", "parquet-java")
    .containsKey("created_by")
    .hasEntrySatisfying("parquet.version", v -> assertThat(v).startsWith("1."));
```

```java
// bad
try {
    schema1.union(schema2);
    fail("this should fail");
} catch (Exception e) {
    assertEquals(IncompatibleSchemaModificationException.class, e.getClass());
    assertEquals("can not merge type optional int32 a into optional binary a", e.getMessage());
}

// better
assertThatThrownBy(() -> schema1.union(schema2))
    .isInstanceOf(IncompatibleSchemaModificationException.class)
    .hasMessage("can not merge type optional int32 a into optional binary a");
```

對例外的檢查，應一律確認特定的例外訊息確實出現。


### JUnit 5 / AssertJ {#junit-5--assertj}

新的測試類別應使用 JUnit 5（`org.junit.jupiter.api` 匯入）撰寫，斷言應遵循 AssertJ 風格，以確保一致性與可讀性。本專案仍會透過 JUnit Vintage 引擎執行舊有的 JUnit 4 測試，但新的貢獻應優先使用 JUnit 5。

Committers
----------

### 合併 Pull Request {#merging-a-pull-request}

合併 pull request 需要具備專案的 committer 身分，且須由非作者的 committer 核准該 PR。

可以透過 GitHub 介面合併 pull request。預設情況下，專案只啟用了 [squash and merge](https://github.com/apache/parquet-java/blob/824b7d009eb41539cb0e2f73110efc0ac5694251/.asf.yaml#L29)。

若 PR 解決了既有的 issue，請在 Pull Request 範本中以 `Closes #1234` 的形式參照該 issue。如此一來，該 issue 會與 PR 連結，且 GitHub 會在 PR 合併時自動關閉相關的 issue。

### Semantic versioning {#semantic-versioning}

Parquet-Java 採用 [semantic versioning](https://semver.org/#semantic-versioning-200)，確保在 API 與實作演進時，程式庫的開發者與使用者仍能維持相容性。Maven 外掛程式 [`japicmp`](https://github.com/siom79/japicmp) 會強制執行此規範，若 API 的變更未經過正確的棄用流程，建置便會失敗。適用範圍涵蓋所有模組，但以下模組除外：`parquet-benchmarks`、`parquet-cli`、`parquet-tools`、`parquet-format-structures`、`parquet-hadoop-bundle` 與 `parquet-pig-bundle`。

所有計畫棄用的介面、類別與方法，都必須包含以下項目：

- 在對應元素上加上 `@Deprecated` 註解
- `@deprecated` javadoc 註解，內容須包括移除的版本，以及適當的替代用法
- 取代仍使用已棄用行為的既有程式路徑

```java
/**
 * @param c the current class
 * @return the corresponding logger
 * @deprecated will be removed in 2.0.0; use org.slf4j.LoggerFactory instead.
 */
@Deprecated
public static Log getLog(Class<?> c) {
    return new Log(c);
}
```

可以執行 `mvn verify -Dmaven.test.skip=true japicmp:cmp` 來檢查 API 違規情形。

### 使用 Milestones 追蹤 issue {#tracking-issues-using-milestones}

當提出的 PR 修正了錯誤，或是您希望納入特定版本的功能時，請務必附上[里程碑（milestone）](https://github.com/apache/parquet-java/milestones)。如此一來，其他 committer 便能追蹤特定版本，並查看仍待處理的項目。關於實際發行的資訊，請參閱[發行頁面](releasing.md)。

### 維護分支 {#maintenance-branches}

PR 合併到 master 之後，有時需要將該 commit 回溯移植（backport）到維護用的[分支](https://github.com/apache/parquet-java/branches)（例如：[1.14.x](https://github.com/apache/parquet-java/tree/parquet-1.14.x)）。最簡單的做法是在本機操作：

請先確認遠端設定正確：

```sh
git remote add github-apache git@github.com:apache/parquet-java.git
```

接著即可將 PR cherry-pick 到先前的分支：

```sh
git fetch --all
git checkout parquet-1.14.x
git reset --hard github-apache/parquet-1.14.x
git cherry-pick <hash-from-the-commit>
git push github-apache/parquet-1.14.x
```

網站
-------

### 發行文件 {#release-documentation}

若要為 `parquet-format` 的新發行版本建立文件，請在 `content/en/blog/parquet-format` 下建立新的 <releaseNumber>.md 檔案。請參考該目錄中既有的檔案作為範例。

若要為 `parquet-java` 的新發行版本建立文件，請在 `content/en/blog/parquet-java` 下建立新的 <releaseNumber>.md 檔案。請參考該目錄中既有的檔案作為範例。

### 網站開發與部署 {#website-development-and-deployment}

#### Staging {#staging}

若要修改網站的 `staging` 版本：
1. 針對儲存庫中的 `staging` 分支提交 PR
2. PR 合併後，[deployment workflow](https://github.com/apache/parquet-site/blob/staging/.github/workflows/deploy.yml) 中的 `Build and Deploy Parquet Site`
job 將會執行，並在本儲存庫的 `asf-staging` 分支中填入必要的檔案。

**請勿直接編輯本儲存庫的 `asf-staging` 分支**

#### Production {#production}

若要修改網站的 `production` 版本：
1. 針對儲存庫中的 `production` 分支提交 PR
2. PR 合併後，[deployment workflow](https://github.com/apache/parquet-site/blob/production/.github/workflows/deploy.yml) 中的 `Build and Deploy Parquet Site`
job 將會執行，並在本儲存庫的 `asf-site` 分支中填入必要的檔案。

**請勿直接編輯本儲存庫的 `asf-site` 分支**
