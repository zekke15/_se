# 第 10 週作業：公開套件開發與發布

## 1. 專案基本資訊

| 項目 | 內容 |
|---|---|
| 專案名稱 | Simple Algorithm Tools（通用演算法工具套件） |
| 套件名稱 | `@zekke15/simple-algorithm-tools` |
| 版本 | `1.0.0` |
| 開發語言 | TypeScript |
| 執行環境 | Deno |
| 公開套件庫 | JSR（JavaScript Registry） |
| 開源授權 | MIT License |
| JSR 公開網址 | [查看正式套件](https://jsr.io/@zekke15/simple-algorithm-tools@1.0.0) |
| GitHub 原始碼 | 待上傳後補上網址（非本次老師明文要求） |

## 2. 開發動機與目的

過去在演算法課程中接觸了排序、搜尋、圖形路徑規劃及最佳化等方法，但若每次開發新程式都重新撰寫相同的演算法，會增加開發與維護成本。因此本次作業將這些功能整合為具有統一介面的公開套件，讓使用者可以直接引用函式，而不必複製整份原始碼。

專案最初採用 Python 開發，後續移植成 TypeScript，並選擇老師允許的 JSR 平台發布。套件不需要第三方執行期依賴，適合作為演算法學習與一般程式開發的輔助工具。

## 3. 套件功能

本套件包含五大類共 20 項演算法及分析功能，另提供迷宮文字展示功能。

| 類別 | 函式 | 用途 |
|---|---|---|
| 排序 | `bubbleSort`, `selectionSort`, `insertionSort`, `mergeSort`, `quickSort` | 將數值陣列依升冪排列，不修改原始陣列 |
| 搜尋 | `linearSearch`, `binarySearch`, `dfs`, `bfs` | 尋找資料索引與遍歷圖形 |
| 路徑規劃 | `astar`, `dijkstra`, `bellmanFord`, `solveMaze` | 尋找加權圖路徑或四方向迷宮路徑 |
| 最佳化 | `greedyKnapsack`, `hillClimbing`, `simulatedAnnealing`, `tsp2opt` | 分數背包、局部搜尋與旅行推銷員路線改善 |
| 效能分析 | `measureTime`, `measureMemory`, `compareAlgorithms` | 測量執行時間、估算 heap 差值及比較演算法 |

額外功能 `mazeText` 將迷宮路徑轉成文字；`index.html` 則為獨立的互動排序展示網頁，並非直接呼叫已發布的 TypeScript 套件。

使用限制：二元搜尋需要已排序的資料；Dijkstra 不接受負權重；A* 的啟發函式須符合適用條件；模擬退火與 2-opt 不保證全域最優。記憶體分析使用呼叫者提供的 heap 取樣函式計算前後差值，並非尖峰記憶體測量。

## 4. 專案架構

```text
simple-algorithm-tools-jsr/
├── src/
│   ├── sorting.ts
│   ├── searching.ts
│   ├── pathfinding.ts
│   ├── optimization.ts
│   ├── benchmark.ts
│   └── visualization.ts
├── tests/algorithms_test.ts
├── examples/demo.ts
├── mod.ts
├── deno.json
├── README.md
├── LICENSE
├── CHANGELOG.md
├── TEST_RESULTS.txt
├── index.html
└── test_jsr.ts        # 本機另外建立的公開引用測試
```

`mod.ts` 是套件的統一入口，負責匯出各模組功能；`deno.json` 定義套件名稱、版本、匯出入口、執行任務與發布檔案範圍。模組化設計使不同演算法能獨立維護與擴充。

## 5. 公開發布過程

1. 將原本的 Python 演算法移植為 TypeScript，建立模組、測試及設定檔。
2. 安裝 Deno，使用 GitHub 帳號登入 JSR。
3. 建立 `zekke15` Scope 與 `simple-algorithm-tools` 套件。
4. 使用 `deno publish` 進行發布，透過瀏覽器批准發布授權。
5. 終端機顯示 `Successfully published @zekke15/simple-algorithm-tools@1.0.0`，確認發布成功。

![JSR 正式發布成功](images/publish-success.png)

### JSR 公開套件頁面

[開啟 JSR v1.0.0 正式頁面](https://jsr.io/@zekke15/simple-algorithm-tools@1.0.0)

<!-- 補上公開網頁截圖後，移除下一行的註解：
![JSR 公開套件頁面](images/jsr-package.png)
-->

## 6. 公開套件引用與實際測試

建立 `test_jsr.ts`，直接引用 JSR 上的正式版本：

```typescript
import { quickSort } from "jsr:@zekke15/simple-algorithm-tools@1.0.0";

const data = [64, 25, 12, 22, 11];
console.log("原始資料：", data);
console.log("排序結果：", quickSort(data));
console.log("JSR 公開套件引用成功！");
```

執行指令：

```powershell
deno run test_jsr.ts
```

實際輸出：

```text
原始資料：[64, 25, 12, 22, 11]
排序結果：[11, 12, 22, 25, 64]
JSR 公開套件引用成功！
```

![公開套件引用測試成功](images/jsr-import-success.png)

此結果證明已發布的套件可透過 JSR 模組識別符引用，且快速排序功能正確執行。開發階段亦完成 TypeScript 型別檢查及 Node.js 相容測試環境的 52 項單元測試。Deno 原生完整測試結果尚待另外確認，不將其列為已驗證成果。

## 7. 實際應用價值

排序與搜尋可應用於資料整理及查詢；圖形搜尋和最短路徑功能可作為迷宮、導航或機器人路徑規劃的教學基礎；最佳化功能可用來探索資源分配與旅行推銷員問題；效能分析則能協助比較不同演算法的執行表現。

## 8. 學習心得

透過這次作業，我了解到完成一個程式與發布一個公開套件是不同的事情。除了實作演算法，還需要設計清楚的模組介面、設定版本與授權、撰寫使用說明，以及驗證其他使用者能否正常引用。

在發布過程中，我先嘗試 Python 與 PyPI，後來改採 TypeScript、Deno 與 JSR，並處理 GitHub 登入授權及 PowerShell 引號造成的執行錯誤。最後透過獨立測試檔成功引用公開套件，讓我更了解套件發布、錯誤排除與程式重複利用的實際流程。

## 9. AI 使用說明

本專案使用 ChatGPT 協助規劃套件架構、撰寫及移植程式碼、建立測試和整理文件；本人在 Windows 環境進行設定、登入授權、套件發布、錯誤排除及公開引用驗證。

## 10. 參考資料

- [JSR 官方網站](https://jsr.io/)
- [JSR 套件發布文件](https://jsr.io/docs/publishing-packages)
- [本專案正式公開套件 v1.0.0](https://jsr.io/@zekke15/simple-algorithm-tools@1.0.0)
