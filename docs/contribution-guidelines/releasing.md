---
title: "發行 Parquet-Java"
linkTitle: "發行 Parquet-Java"
weight: 4
description: >
  如何發行 Parquet-Java
---

### 前置準備 {#setup}

注意：發行 parquet-format 的流程與此相同（例如設定金鑰、建立分支、投票等）。

您需要：

- 已發佈於 [KEYS](https://downloads.apache.org/parquet/KEYS) 的 PGP 程式碼簽署金鑰。
- 在 [Nexus](https://repository.apache.org/) 中暫存 artifacts 的權限。

請確認您有權限透過推送快照（snapshot）將 Parquet artifacts 部署到 Nexus：

```sh
mvn deploy
```

若遇到問題，請閱讀 [發佈 Maven artifacts 的文件](https://www.apache.org/dev/publishing-maven-artifacts.html)。

### 發行流程 {#release-process}

Parquet 使用 maven-release-plugin 為發行版本加上標籤，並將二進位 artifacts 推送至 Nexus 的暫存區。Maven 完成發行後，會從該標籤建置正式的原始碼 tarball。

#### 0\. 開始發行流程之前 {#0-before-you-start-the-release-process}

1. 確認此次發行的工作已完成（[里程碑](https://github.com/apache/parquet-java/milestones)上沒有待處理的已規劃 Issues／PRs）
1. 建置並測試專案
1. 若這是新的次要版本，請為此次發行建立新分支。例如，若新的次要版本是 1.14.0，請建立新分支 `parquet-1.14.x`

#### 1\. 執行準備腳本 {#1-run-the-prepare-script}

```sh
./dev/prepare-release.sh <version> <rc-number>
```

此步驟會以一致的標籤名稱執行 Maven 的 release prepare。完成後，發行標籤會存在於 git 儲存庫中。

若此步驟失敗，可以執行以下指令來還原變更。

```sh
find ./ -type f -name '*.releaseBackup' -exec rm {} \;
find ./ -type f -name 'pom.xml' -exec git checkout {} \;
```

#### 2\. 執行 release:perform 以暫存二進位檔 {#2-run-releaseperform-to-stage-binaries}

將發行標籤的二進位 artifacts 上傳至 [Nexus](https://repository.apache.org/)：

```sh
mvn release:perform -DskipTests -Darguments=-DskipTests
```

#### 3\. 在 Nexus 中關閉暫存儲存庫 {#3-in-nexus-close-the-staging-repository}

關閉暫存儲存庫會讓二進位檔可在 [staging](https://repository.apache.org/content/groups/staging/org/apache/parquet/) 中取得，但不會正式發佈。

1.  前往 [Nexus](https://repository.apache.org/)。
2.  在左側選單中，選擇「Staging Repositories」。
3.  選擇 Parquet 儲存庫。
4.  在頁面頂端點選「Close」，並依照指示操作。註解請使用「Apache Parquet \[Format\] 」。

#### 4\. 執行原始碼 tarball 腳本 {#4-run-the-source-tarball-script}

```sh
dev/source-release.sh <version> <rc-number>
```

此腳本會根據發行標籤的 SHA1 建置原始碼 tarball、為其簽署，並使用 SVN 上傳必要的檔案。

原始碼發行版會推送至 [https://dist.apache.org/repos/dist/dev/parquet/](https://dist.apache.org/repos/dist/dev/parquet/)。

腳本的最後一則訊息，是發行 commit 的 SHA1 雜湊值與網址，用於 VOTE 電子郵件。

### 5\. 準備預發行版本 {#5-prepare-the-pre-release}

建立 [預發行版本](https://github.com/apache/parquet-java/releases/new) 可以讓使用者取得變更日誌，判斷是否需要驗證特定功能。請先選擇新建立的 `rc` 標籤（例如 `apache-parquet-1.15.0-rc0`），再選擇前一個發行版本（例如 `apache-parquet-1.14.1`）。點選 `Generate release notes` 按鈕即可自動產生發行說明。您可以稍微整理這些說明，移除不相關的變更（例如空白字元、僅限測試的變更），並加以排序，使其更容易閱讀。請務必勾選 `Set as pre-release` 核取方塊，因為這是一個發行候選版本（release candidate）。

#### 6\. 寄送 VOTE 電子郵件至 [dev@parquet.apache.org](mailto:dev@parquet.apache.org) {#6-send-a-vote-e-mail-to-devparquetapacheorg}

以下是可以使用的範本。請確認所有內容都適用於您的發行版本。

    Subject: [VOTE] Release Apache Parquet <VERSION> RC<NUM>


    Hi everyone,

    I propose the following RC to be released as official Apache Parquet <VERSION> release.

    The commit id is <SHA1>
    * This corresponds to the tag: apache-parquet-<VERSION>-rc<NUM>
    * https://github.com/apache/parquet-java/tree/<SHA1>

    The release tarball, signature, and checksums are here:
    * https://dist.apache.org/repos/dist/dev/parquet/<PATH>

    You can find the KEYS file here:
    * https://downloads.apache.org/parquet/KEYS

    You can find the changelog here:
    https://github.com/apache/parquet-java/releases/tag/apache-parquet-<VERSION>-rc<NUM>

    Binary artifacts are staged in Nexus here:
    * https://repository.apache.org/content/groups/staging/org/apache/parquet/

    This release includes important changes that I should have summarized here, but I'm lazy.

    Please download, verify, and test.

    Please vote in the next 72 hours.

    [ ] +1 Release this as Apache Parquet <VERSION>
    [ ] +0
    [ ] -1 Do not release this because...



### 投票通過後的發佈 {#publishing-after-the-vote-passes}

發行候選版本通過投票後，需要正式發佈為最終的發行版本。

#### 1\. 為正式發行版本加上標籤並設定開發版本 {#1-tag-final-release-and-set-development-version}

```sh
./dev/finalize-release <release-version> <rc-num> <new-development-version-without-SNAPSHOT-suffix>
```

此步驟會將正式發行標籤加到 RC 標籤上，並在 pom 檔案中設定新的開發版本。若一切正常，請將變更與新標籤推送至 GitHub：`git push --follow-tags`

#### 2\. 在 Nexus 中發行二進位儲存庫 {#2-release-the-binary-repository-in-nexus}

發行二進位儲存庫會將二進位檔發佈到 [public](https://repository.apache.org/content/groups/public/org/apache/parquet/)。

1.  前往 [Nexus](https://repository.apache.org/)。
2.  在左側選單中，選擇「Staging Repositories」。
3.  選擇 Parquet 儲存庫。
4.  在頁面頂端點選 Release，並依照指示操作。註解請使用「Apache Parquet \[Format\] 」。

#### 3\. 將 SVN 中的發行 artifacts 複製到 releases 位置 {#3-copy-the-release-artifacts-in-svn-into-releases}

首先，在 SVN 中檢出 candidates 與 releases 位置：

```sh
svn mv https://dist.apache.org/repos/dist/dev/parquet/apache-parquet-<VERSION>-rcN/ https://dist.apache.org/repos/dist/release/parquet/apache-parquet-<VERSION> -m "Parquet: Add release <VERSION>"
```

#### 4\. 更新 parquet.apache.org {#4-update-parquetapacheorg}

更新 parquet.apache.org 上的下載頁面。網站更新的說明位於 [貢獻頁面](https://parquet.apache.org/docs/contribution-guidelines/contributing/)。

### 5\. 將發行版本加入 GitHub {#5-add-the-release-to-github}

在 GitHub 上 [新增發行版本](https://github.com/apache/parquet-java/releases/new)。請先選擇新的標籤（例如 `apache-parquet-1.15.0`），再選擇前一個發行版本（例如 `apache-parquet-1.14.1`）。您可以從通過投票的 RC 複製發行說明。

#### 6\. 寄送 ANNOUNCE 電子郵件至 [announce@apache.org](mailto:announce@apache.org) 與 dev 郵寄清單 {#6-send-an-announce-e-mail-to-announceapacheorg-and-the-dev-list}

    [ANNOUNCE] Apache Parquet release <VERSION>


    I'm pleased to announce the release of Parquet <VERSION>!

    Parquet is a general-purpose columnar file format for nested data. It uses
    space-efficient encodings and a compressed and splittable structure for
    processing frameworks like Hadoop.

    Changes are listed at: https://github.com/apache/parquet-java/releases/tag/apache-parquet-<VERSION>

    This release can be downloaded from: https://parquet.apache.org/downloads/

    Java artifacts are available from Maven Central.

    Thanks to everyone for contributing!

#### 6\. 以功能啟用指引更新 parquet-format {#6-update-parquet-format-with-feature-enablement-guidance}

其他功能的啟用建議通常與 parquet-java 的發行版本相關（詳細內容位於 parquet-format 儲存庫中）。隨著各個版本發行，規格應予更新，以標示新功能建議可以啟用的日期。


### 發行節奏 {#release-cadence}

在有足夠志工的情況下，Parquet 社群的目標是每季發行一次（目標月份為一月、四月、七月與十月）。若需要新的主要版本，將以十月的發行為目標。

### 發行驗證 {#release-verification}

Apache Parquet 的發行核准流程遵循 Apache Software Foundation 在 [Release Approval](https://www.apache.org/legal/release-policy.html#release-approval) 頁面中定義的指引。

要使發行投票通過，必須（MUST）投下至少三張具約束力的贊成票（binding votes），且具約束力的贊成票必須多於具約束力的反對票。發行版本不得被否決（veto）。PMC 成員所投的票具有約束力；然而，不具約束力的投票非常受鼓勵，也是專案健康的象徵。

為了投票，個人應依循以下步驟。

#### 下載原始碼套件、簽章檔、雜湊檔與 KEYS {#download-source-package-signature-file-hash-file-and-keys}

發行候選版本會位於 `https://dist.apache.org/repos/dist/dev/parquet/`。RC 資料夾會依版本與發行候選版本編號而不同。以下範例檔案為 Apache Parquet 1.15.0 RC 1：
```
wget https://dist.apache.org/repos/dist/dev/parquet/apache-parquet-1.15.0-rc1/apache-parquet-1.15.0.tar.gz
wget https://dist.apache.org/repos/dist/dev/parquet/apache-parquet-1.15.0-rc1/apache-parquet-1.15.0.tar.gz.asc
wget https://dist.apache.org/repos/dist/dev/parquet/apache-parquet-1.15.0-rc1/apache-parquet-1.15.0.tar.gz.sha512
wget https://dist.apache.org/repos/dist/release/parquet/KEYS
```

#### 驗證簽章與雜湊 {#verify-signature-and-hash}

建議使用 GnuPG，可依以下方式安裝：
- 在 Linux 環境中使用 `yum install gnupg` 或 `apt-get install gnupg`。
- 在 macOS 環境中使用 `brew install gnupg`。

```
gpg --import KEYS
gpg --verify apache-parquet-1.15.0.tar.gz.asc apache-parquet-1.15.0.tar.gz
sha512sum --check apache-parquet-1.15.0.tar.gz.sha512
```

#### 驗證授權標頭 {#verify-license-header}

建議使用 Apache RAT 來驗證授權標頭，可使用以下指令下載。

```
wget https://archive.apache.org/dist/creadur/apache-rat-0.16.1/apache-rat-0.16.1-bin.tar.gz
tar zxvf apache-rat-0.16.1-bin.tar.gz
```

您可以使用以下指令進行檢查。目前的指令使用正規表示式（regular expression），以避免對部分檔案產生誤判（false positives）。

此指令會輸出摘要、每個檔案的授權清單，以及任何未包含有效授權標頭的檔案。

```
java  -jar apache-rat-0.16.1/apache-rat-0.16.1.jar -a -d apache-parquet-1.15.0.tar.gz -e  "\w+.avsc$|\w+\-2.parquet$|.gitignore|PULL_REQUEST_TEMPLATE.md"
```

#### 驗證建置與測試 {#verify-building-and-tests}

請參閱 [parquet-java](https://github.com/apache/parquet-java) 儲存庫中的 [建置章節](https://github.com/apache/parquet-java/blob/master/README.md#building)。
