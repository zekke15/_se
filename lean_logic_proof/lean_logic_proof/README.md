# Lean 4 邏輯證明作業：合取交換律

## 一、作業目的

本作業使用 Lean 4 證明命題 `P ∧ Q ↔ Q ∧ P`，並解釋為什麼 Lean 能確認證明已完成。重點不是讓程式輸出 `true`，而是建立一個符合目標命題型別的證明項，交由 Lean 核心檢查。

## 二、證明什麼？

`P` 與 `Q` 是任意命題；`∧` 表示「且」，`↔` 表示「若且唯若」。

`P ∧ Q ↔ Q ∧ P` 的意思是：**P 且 Q 成立，當且僅當 Q 且 P 成立**。也就是合取（AND）的交換律。

雙向等價需要證明：

1. 正向：假設 `P ∧ Q`，推出 `Q ∧ P`。
2. 反向：假設 `Q ∧ P`，推出 `P ∧ Q`。

## 三、Lean 原始碼

檔案：`Main.lean`

```lean
theorem and_comm_example (P Q : Prop) : P ∧ Q ↔ Q ∧ P := by
  constructor
  · intro h
    exact ⟨h.right, h.left⟩
  · intro h
    exact ⟨h.right, h.left⟩
```

此證明不需要額外 `import`，也不依賴預先存在的 `and_comm` 定理。

## 四、逐行解析

### `theorem and_comm_example (P Q : Prop) : P ∧ Q ↔ Q ∧ P := by`

宣告要證明的定理。`P Q : Prop` 表示 P、Q 是命題；冒號後是目標；`by` 開始使用 tactic 撰寫證明。

### `constructor`

把雙向等價拆成兩個目標：`P ∧ Q → Q ∧ P` 和 `Q ∧ P → P ∧ Q`。因此必須兩個方向都完成，不能只證明其中一邊。

### 第一個 `intro h`

假設 `h : P ∧ Q`。從 `h.left` 可以取得 P 的證明，從 `h.right` 可以取得 Q 的證明。

### 第一個 `exact ⟨h.right, h.left⟩`

目標是 `Q ∧ P`。Lean 的合取建構子需要依序提供 Q 與 P 的證明，因此先放 `h.right`，再放 `h.left`。`exact` 表示這個證明項必須精確符合當前目標型別。

### 第二個 `intro h` 與 `exact ⟨h.right, h.left⟩`

反向假設 `h : Q ∧ P`，目標是 `P ∧ Q`。同樣交換兩個證據的順序，就完成反向證明。

## 五、為何這樣就算證明完畢？

Lean 使用「命題即型別、證明即項」（propositions as types, proofs as terms）的觀點：

- 命題 `P ∧ Q` 可以視為需要同時提供 P 與 Q 證據的型別。
- 命題 `P → Q` 可以視為接受 P 的證明、回傳 Q 的證明的函數型別。
- 命題 `P ↔ Q` 需要同時具備 P 推出 Q 與 Q 推出 P 的證明。

本作業的兩個分支分別建構出正向與反向的函數。當所有目標都被解決，Lean 就能組成完整證明項，並由 Lean 核心進行型別檢查。若型別不符合、仍有未完成目標，或出現錯誤，便不能視為通過驗證。

**關鍵：證明完成不是因為程式印出正確答案，而是因為 Lean 核心接受一個符合定理型別的證明項。**

## 六、另一種寫法：直接建構證明項

```lean
theorem and_comm_term (P Q : Prop) : P ∧ Q ↔ Q ∧ P :=
  Iff.intro
    (fun h => And.intro h.right h.left)
    (fun h => And.intro h.right h.left)
```

這段不用 tactic，直接使用 `Iff.intro`、`fun`、`And.intro` 建立證明項，能更清楚看到「證明是一個具有指定型別的項」。

## 七、如何執行與驗證

1. 依照 [Lean 官方安裝指南](https://lean-lang.org/install/) 安裝 Lean 4。
2. 將 `Main.lean` 開啟於支援 Lean 4 的 VS Code 環境。
3. 在專案目錄執行 `lean Main.lean`（需已設定好 Lean 指令）。
4. 若沒有錯誤，表示檔案中的定理通過 Lean 的檢查。也可使用 `lake env lean Main.lean`，在已建立的 Lake 專案環境中驗證。

> 注意：本 README 提供可檢查的程式碼與操作方式；執行結果應以你本機 Lean 4 的實際檢查為準。

## 八、學習心得

我原本認為數學證明只要用文字把推理寫清楚即可，但使用 Lean 後，發現每個推論都必須有對應的證據。例如，要證明 `Q ∧ P`，不能只說「交換順序就好」，而是要真正提供 Q 與 P 的證明。`constructor` 讓我理解雙向等價包含兩個方向，`intro` 讓我知道如何使用假設，`exact` 則要求提供符合目標的證明項。

這次我最重要的收穫是理解：Lean 的 tactic 是協助建構證明，最後仍須通過 Lean 核心的型別檢查。這與一般程式執行幾個測試案例不同；證明的對象是對任意命題 P、Q 都成立的邏輯結構。

## 九、參考資料

1. [lean-minilib](https://github.com/ccc-lean/lean-minilib/)
2. [minilib 邏輯教材](https://ccc-lean.github.io/lean-minilib-books/book/html/Logic.html)（部分內容為舊版）
3. [用 Lean 學 AI 數學證明](https://cccbook.github.io/cccbook2026/電腦/數學/用Lean學AI數學證明/)
4. [用 Lean 學數學](https://cccbook.github.io/cccbook2026/電腦/數學/用Lean學數學/)
5. [Lean 官方安裝指南](https://lean-lang.org/install/manual/)
