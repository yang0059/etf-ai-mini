# ETF 入門小助手（修正版）

**目的：** Python + uv 呼叫 Ollama `qwen2.5:0.5b`，以 `stream: true` 展示串流文字，GitHub Actions 在雲端實際產生三筆回答並部署 GitHub Pages。

## 改版原因

原版只有 1 個問題，而且本機模型說「ETF 不會直接進行股票交易」，內容不精確；作品頁另外放了「輸出示意」，導致示例與實測不夠清楚。

本版改成 **3 個獨立問題**，並分開顯示：

- **最新三題實測**：由 GitHub Actions 雲端或本機實際執行 `uv run main.py` 後由 Ollama 回傳的原始回答，保留問題、時間與執行環境；不手動修改回覆。
- **歷史實測（截圖轉錄）**：根據 2026-10-19 提供的 PowerShell 截圖轉錄的 1 筆舊回答，保留原先錯誤供分析；不計入新版三題。
- **資料查核與修正**：根據臺灣證交所等資料寫出的正確觀念，**不是 LLM 的原始輸出**。

> 初始修正檔的 `docs/results.json` 中 `current_runs` 為空；**必須等 Actions 顯示成功且網站出現 3 筆實際原文，才能宣稱新版三題實測完成**。

## 1. 怎麼執行（推薦：GitHub 雲端）

將本修正版檔案更新到同一個 GitHub Repository；`.github/workflows/deploy.yml` 會自動在 Ubuntu runner 安裝 uv 和 Ollama、下載 `qwen2.5:0.5b`，執行 `uv run --python 3.12 main.py`，並部署含有三筆真實輸出的 GitHub Pages。

執行的題目為：ETF 定義與交易、分散投資風險、ETF 市價與 NAV 折溢價。模型原文存入 `docs/results.json`，另產生 `docs/result.txt`。倘若模型失敗，Workflow 會顯示失敗，**不會將範例或空白回覆當作真實輸出**。

若想在自己的電腦重現，可另外安裝 [Ollama](https://ollama.com/download) 與 [uv](https://docs.astral.sh/uv/)，在專案資料夾執行：

```powershell
ollama pull qwen2.5:0.5b
uv run main.py
```

## 2. 怎麼更新 GitHub

將下列檔案覆蓋到原 Repository **相同路徑**：

```text
main.py
README.md
docs/index.html
docs/results.json
docs/result.txt
.github/workflows/deploy.yml
```

`main.py`、`README.md` 放最外層；`docs` 下放三個網站／資料檔；工作流程位於 `.github/workflows/deploy.yml`。不可多包一層資料夾。

在 GitHub **Actions** 確認 `Run Ollama tests and Deploy Pages` 工作流程為綠色 **Success**，再開啟 [Pages](https://yang0059.github.io/etf-ai-mini/) 確認「03 / 執行結果」顯示三筆標有 **GitHub Actions** 執行來源的模型原文。工作流程會嘗試將結果檔推回 Repository；若權限不允許，仍會部署這次 Actions 生成的結果並保存 artifact。

## 3. 事實查核（不是模型輸出）

ETF 是在證券交易所掛牌交易的基金；股票型 ETF 的資產可包含股票，投資人也可在交易所買賣 ETF 受益憑證。ETF 的分散程度視持有標的而定，特定產業 ETF 仍可能集中；市場風險也可能導致虧損。ETF 市場價格可與每單位資產淨值（NAV）不同，形成折溢價。

參考資料：
- [臺灣證券交易所：ETF 總覽](https://www.twse.com.tw/zh/products/securities/etf/overview/introduction.html)
- [臺灣證券交易所：ETF 投資風險](https://investoredu.twse.com.tw/Pages/TWSE_InvestmentEntry2_6.aspx?ID=2)
- [美國 SEC 投資人教育：ETF](https://www.investor.gov/introduction-investing/general-resources/news-alerts/alerts-bulletins/investor-bulletins-24)

## 4. AI 使用說明

AI 協助整理程式、網頁與文案。真正的模型回答由 GitHub Actions 上的 Ollama（或使用者自願於本機執行）產生並記錄。查核說明獨立於模型原始答案，不把人工編輯文字當成模型輸出。GitHub Actions 會在 Ubuntu runner 上安裝 Ollama、下載小模型，先執行 3 題，再部署靜態網頁。

## 5. 作業要求

| 要求 | 對應 |
|---|---|
| Python（uv）呼叫 LLM | `uv run --python 3.12 main.py` 在 GitHub Actions 呼叫 Ollama |
| 串流功能 | `/api/generate` 設定 `stream: true` 並即時印出 |
| 自動部署工作流程 | `.github/workflows/deploy.yml` |
| 作品頁四項 | `docs/index.html` 的 01～04 區塊 |
| 多筆實測、正確性修正 | Actions 自動跑 3 題並記錄於 `docs/results.json`；另提供錯誤分析及官方查核 |


