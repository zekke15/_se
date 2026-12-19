# 第12週｜從 LLM API 到 AI Agent：Python 完整實作

> 課程作業：透過 AI 學習 LLM API、Function Calling、Agent Loop、工具與記憶，並以程式驗證。  
> 開發語言：Python 3.10+｜介面：CLI｜第三方套件：無（標準函式庫）

## 一、專案目的
本作業從「API 單次問答」進階到「模型提出工具呼叫 → Python 驗證並執行 → 將工具結果送回模型 → 直到回答或達上限」。採用模組化設計，方便逐段閱讀、修改與測試。

**注意：** 離線 `--demo` 是規則式模擬，不是實際 LLM，不能當成真實模型推理或工具規劃的證據。接上支援 Chat Completions tools 的 API 後，才是模型驅動的 Agent。

## 二、架構圖
```text
使用者輸入
   │
   ▼
Agent.run() ───► Memory（儲存 messages）
   │
   ▼
Client.complete() ──► DemoClient（離線）或 APIClient（真實 API）
   │
   ├── 無 tool_calls ──► 最終回答
   │
   └── 有 tool_calls ──► execute_tool() 白名單驗證
                              │
                              ├─ calculator（安全 AST 算術）
                              ├─ word_count（字數統計）
                              └─ utc_time（UTC 時間）
                              │
                         工具結果回存 Memory
                              │
                         再次呼叫模型（最多 max_steps 次）
```

## 三、資料夾
- `src/llm_client.py`：真實 API 呼叫與離線模擬
- `src/agent.py`：Agent Loop、工具結果回傳、步數限制、執行追蹤
- `src/tools.py`：工具 Schema、工具白名單、參數檢查
- `src/memory.py`：有限長度的對話記憶、JSON 儲存
- `src/app.py`：命令列介面
- `tests/`：自動化單元測試
- `docs/`：概念、提問範例、心得草稿
- `examples/`：示範輸入

## 四、安裝與執行（Windows PowerShell）
先安裝 Python 3.10 以上，開啟 PowerShell，進入解壓縮後的專案根目錄：

```powershell
cd Week12_LLM_to_Agent
python --version
python -m src.app --demo
```

在互動模式輸入：
```text
計算 2+3*4
```
預期回應包含 `14`，並列印 tool / final trace。也可直接執行：
```powershell
python -m src.app --demo --once "計算 2+3*4"
python -m src.app --demo --once "你好"
python -m src.app --demo --memory-file history.json
```
輸入 `exit` 結束，`clear` 清除目前記憶。

**macOS/Linux** 通常使用 `python3` 取代 `python`。

## 五、接入真正 LLM API
使用支援 **OpenAI-compatible Chat Completions tools** 的服務。以下為 PowerShell 暫時環境變數設定（請使用自己的金鑰，勿放進程式碼或提交 GitHub）：

```powershell
$env:LLM_API_KEY="你的API金鑰"
$env:LLM_BASE_URL="https://api.openai.com/v1"
$env:LLM_MODEL="gpt-4o-mini"
python -m src.app
```

模型名稱僅為設定範例；實際可用模型、價格、工具相容性須以供應商最新文件為準。真實 API 可能產生費用。`APIClient` 透過 Python 標準函式庫發送 HTTPS POST，並處理常見連線/API 錯誤。`.env.example` 是設定欄位範本，程式**不會自動讀取 `.env`**；請設定系統環境變數。

## 六、Agent Loop 詳解
1. 使用者提出問題，儲存到 Memory。
2. Agent 將 System Prompt、歷史訊息及工具 Schema 送給 Client。
3. 若模型直接回答，儲存最終回答並結束。
4. 若模型要求工具，儲存 assistant tool_calls，解析 JSON 參數。
5. 使用 `execute_tool` 驗證工具名稱與參數並執行；錯誤轉成 `TOOL_ERROR` 訊息。
6. 將 tool 訊息回傳給模型，讓模型根據執行結果回答或提出下一個工具呼叫。
7. 每次呼叫均受 `max_steps` 限制，避免無限迴圈。

## 七、記憶機制
`Memory` 預設保留最近 30 則訊息，可用 `--memory-file history.json` 儲存與載入。這是短期對話歷史，不是 RAG 或向量記憶。**注意：** 簡化版以訊息數量截斷，長對話可能切斷工具呼叫配對，真實服務端可能拒絕；正式產品需改成按完整對話回合截斷，並加入 token 計數、摘要與敏感資訊保護。

## 八、測試
在專案根目錄執行：
```powershell
python -m unittest discover -s tests -v
```
測試包含：算術優先順序、括號、字數、拒絕危險算式、除以零、未知工具、超大次方、Agent 工具循環、一般回答、最大步數、記憶儲存、記憶上限與工具錯誤回傳。

## 九、學習成果對照
| 技術 | 程式位置 | 學到什麼 |
|---|---|---|
| LLM API | `llm_client.py` | messages / model / HTTP / API key |
| Prompt | `agent.py` | System Prompt 控制角色 |
| Tool Calling | `tools.py` | Schema 與白名單驗證 |
| Agent Loop | `agent.py` | 多輪工具執行與停止條件 |
| Memory | `memory.py` | 保存歷史與載入 JSON |
| Testing | `tests/` | 不依賴付費 API 的單元測試 |
| CLI | `app.py` | 可重複執行的使用者介面 |

## 十、作業展示流程（約 3 分鐘）
- 0:00–0:30：說明 LLM 單次回答與 Agent 的差別。
- 0:30–1:00：展示資料夾及 Agent 架構圖。
- 1:00–1:40：執行 `--demo --once "計算 2+3*4"`，解釋工具呼叫 trace。
- 1:40–2:10：開啟 `src/agent.py` 說明 loop、工具錯誤與停止條件。
- 2:10–2:40：執行單元測試，說明安全算式與記憶。
- 2:40–3:00：說明 Demo 與真實 API 差異、心得及未來改進。

## 十一、限制與未來方向
- Demo 只是規則式模擬，並不具備真正的 LLM 推理。
- 真實 API 需要自己的金鑰、網路連線與相容模型。
- 尚未實作 RAG、向量資料庫、長期記憶、Web UI 或多 Agent。
- 尚未實作 token 成本控制、重試退避、完整工具呼叫歷史修剪。
- 正式部署應加入權限隔離、隱私保護與高風險操作的人工確認。

## 十二、參考資料
- 老師教材：[從 LLM 到 Agent](https://github.com/cccbook/cccbook2026/tree/main/電腦/軟體工程/從LLM到Agent)
- [OpenAI API 文件](https://platform.openai.com/docs/api-reference/chat)
- [Python unittest](https://docs.python.org/3/library/unittest.html)
- [Python ast](https://docs.python.org/3/library/ast.html)

