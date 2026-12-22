# 今彩539 開獎記錄 / 預測系統

這個專案是一個 Flask 應用程式，提供今彩 539 的歷史資料查詢、手動錄入、歷史抓取與預測頁面。

## 目前狀態

- 後端：Flask 3.0.0
- 生產伺服器：Gunicorn 21.2.0
- 資料來源：台彩官方 JSON API（不再依賴 Playwright / 瀏覽器）
- 資料庫：PostgreSQL（透過 `DATABASE_URL` 連線）
- 部署平台：Vercel（Python runtime）
- 專案結構：Flask Blueprint 分離 API / 頁面路由，靜態資源放在 static/

## 功能

- 📊 查看歷史開獎紀錄
- 🔄 抓取最新今彩539歷史資料（官方 API）
- ✏️ 手動新增/覆蓋歷史紀錄
- 🔮 預測頁面與模型入口
- 📤 匯出 CSV

## 目錄結構

```text
.
├── app.py                  # Flask 入口
├── requirements.txt        # Python 相依套件
├── vercel.json             # Vercel 部署設定
├── src/
│   ├── database.py         # PostgreSQL 連線與 schema 初始化
│   ├── fetch_lotto539_history.py  # 抓取歷史資料（官方 API）
│   ├── pages.py            # 頁面 Blueprint（/、/history.html、/predict.html、/manual.html）
│   ├── predictor.py        # 預測邏輯
│   ├── routes.py           # API Blueprint（/api/...）
│   └── utils.py
├── static/
│   ├── css/                # 頁面樣式檔
│   └── js/                 # 前端互動腳本
└── templates/              # HTML 頁面
```

## 本地開發

### 1. 建立環境

```bash
python -m venv .venv
.\.venv\Scripts\activate
pip install -r requirements.txt
```

### 2. 啟動應用

```bash
python app.py
```

開啟：

```text
http://127.0.0.1:5000/
```

## API 端點

### 歷史資料

```http
GET /api/history?limit=10&start=115000001&end=115000200
```

### 手動新增紀錄

```http
POST /api/manual
Content-Type: application/json
```

範例：

```json
{
  "period": "115000141",
  "numbers": "39,32,35,1,4",
  "draw_date": "2026-06-10"
}
```

### 抓取歷史資料

```http
POST /api/fetch-history
```

此路由會直接呼叫官方台彩 JSON API，並寫入 PostgreSQL。

### 下一期期數

```http
GET /api/next-period
```

### 預測

```http
GET /api/predict?type=ai
```

### 匯出 CSV

```http
POST /api/export-csv
Content-Type: application/json
```

## Vercel 部署

### 1. 安裝 Vercel CLI

```bash
npm install -g vercel
```

### 2. 部署

```bash
vercel login
vercel --prod
```

### 3. 設定 PostgreSQL

先建立 PostgreSQL 資料庫（例如 Neon、Supabase 或 Vercel Postgres），並在本機與 Vercel 專案設定連線字串。程式依序讀取 `DATABASE_URL`、`POSTGRES_URL`、`POSTGRES_URL_NON_POOLING`；Vercel 常見的 `POSTGRES_URL` 可直接使用。密碼等憑證不要提交到 Git。

本機 PowerShell 範例：

```powershell
$env:DATABASE_URL = "postgresql://USER:PASSWORD@HOST:5432/DATABASE?sslmode=require"
python app.py
```

應用程式第一次連線時會建立 `history` 資料表及日期索引。部署到 Vercel 時，請在專案的 Environment Variables 設定上述其中一個資料庫連線變數，確認涵蓋 Production（以及需要時的 Preview/Development），再重新部署。

台彩官方 API 可能拒絕 Vercel 的伺服器請求（HTTP 403）。遇到此情況，請從可連線的本機手動同步，並將 `DATABASE_URL` 設為 Vercel Production 的 PostgreSQL 連線字串，而不是本機資料庫：

```powershell
$env:DATABASE_URL = "Vercel Production PostgreSQL connection string"
python -m src.fetch_lotto539_history
```

此命令會從本機連線台彩 API，並將最近三個月的紀錄寫入 Production 資料庫；重複執行不會重複新增相同期別。不要將連線字串提交到 Git。

### 4. 匯入現有 SQLite 資料

在設定好 `DATABASE_URL` 並安裝需求套件後，可將專案根目錄的 `lotto-539.db` 匯入 PostgreSQL：

```powershell
python migrate_sqlite_to_postgres.py
```

也可以透過 `--sqlite` 指定其他 SQLite 檔案。匯入會依期別新增或更新 PostgreSQL 記錄，可重複執行。

歷史抓取 CLI 使用同一個資料庫設定：

```powershell
python -m src.fetch_lotto539_history
```

## 重要變更說明

這個版本已移除歷史抓取流程中對 Playwright / 瀏覽器安裝的依賴，改為直接使用官方資料 API，避免 Vercel 部署時因瀏覽器執行環境失敗；同時將頁面路由與 API 路由拆成 Blueprint，並將前端樣式與腳本整理至 static/。

## 常見問題

### 1. 為什麼抓取歷史資料不再用 Playwright？

因為 Vercel 的執行環境不適合依賴瀏覽器安裝與 headless browser。官方 API 可直接取得歷史資料，速度更穩定也更適合部署。

### 2. PostgreSQL 連線失敗怎麼辦？

確認 `DATABASE_URL`、`POSTGRES_URL` 或 `POSTGRES_URL_NON_POOLING` 至少一個已設定在目前 Vercel 環境（Production/Preview），連線憑證正確，且資料庫服務允許部署環境連線。修改 Environment Variables 後需重新部署。PostgreSQL 不會再使用專案目錄中的 SQLite 檔案作為執行時資料庫。

## 授權

MIT
