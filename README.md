# 安全會員管理系統 (Secure Auth & User Management API)

這是一個基於 **FastAPI** 與 **MongoDB (Beanie)** 構建的高安全性後端專案，專注於身分驗證、權限控管與安全防禦。

## 🚀 技術棧 (Tech Stack)

- **程式語言:** Python 3.11+
- **後端框架:** [FastAPI](https://fastapi.tiangolo.com/)
- **資料庫:** [MongoDB](https://www.mongodb.com/)
- **資料庫映射 (ODM):** [Beanie](https://beanie-odm.dev/) (基於 Pydantic)
- **安全性:** JWT (存取權杖), bcrypt (密碼雜湊)
- **部署方式:** Docker & Docker Compose

---

## 🛡️ 安全設計特點 (Security Features)

1.  **密碼安全**: 使用 `bcrypt` 進行單向雜湊存儲，**絕不儲存明文密碼**。
2.  **身分驗證 (Authentication)**: 採用 JWT 無狀態驗證方案，支援 Access Token 效期控管。
3.  **角色權限控管 (RBAC)**: 
    - `user` (一般使用者): 僅能查看與更新「自己的」資料。
    - `admin` (管理員): 擁有管理權限，可查看所有使用者清單、刪除帳號。
4.  **輸入驗證**: 所有 API 請求皆經過 Pydantic Schema 嚴格驗證，防止惡意資料注入或 NoSQL 注入。
5.  **越權存取防範 (IDOR)**: 透過 `get_current_user` 驗證權杖主體，確保使用者無法透過修改 ID 存取他人資料。
6.  **速率限制 (Rate Limiting)**: 針對 `/login` 等敏感介面實作限流（例如 5次/分鐘），有效防止暴力破解攻擊。
7.  **環境變數管理**: 敏感資訊（如加密金鑰、資料庫連線字串）皆從 `.env` 讀取，不寫死在程式碼中。
8.  **安全稽核 (Audit)**: 系統實作結構化日誌記錄，包含登入成功/失敗紀錄與管理員的關鍵操作。

---

## 📁 專案架構 (Project Structure)

```text
secure_user_system/
├── app/
│   ├── main.py              # 程式主入口、Middleware 與 異常處理註冊
│   ├── core/                # 核心配置與安全性工具
│   │   ├── config.py        # 環境變數與全域設定
│   │   ├── security.py      # JWT 簽發與密碼驗證工具
│   │   └── ratelimit.py     # API 限流配置
│   ├── db/
│   │   └── database.py      # MongoDB 與 Beanie 初始化連線
│   ├── models/              # 資料庫模型 (Beanie Document)
│   ├── schemas/             # 資料驗證模型 (Pydantic DTO)
│   ├── services/            # 商業邏輯層 (處理資料運算)
│   ├── api/                 # API 路由層
│   │   ├── deps.py          # 依賴注入 (權限驗證與當前使用者獲取)
│   │   └── v1/              # API 版本化路由 (v1)
└── docker-compose.yml       # Docker 容器化編排檔案
```

---

## 🛠️ 快速開始 (Quick Start)

### 1. 準備環境變數檔
將範例設定複製一份為 `.env`：
```bash
cp .env.example .env
```

### 2. 使用 Docker 一鍵啟動
請確保您的電腦已安裝 Docker，然後在專案根目錄執行：
```bash
docker-compose up --build
```
啟動後，後端服務將運行在 `http://localhost:8000`。

### 3. 查看自動化 API 文件
前往下面網址即可直接測試 API（Swagger UI）：
👉 [http://localhost:8000/docs](http://localhost:8000/docs)

---

## 📝 主要 API 介面說明

| 功能類別 | 請求方法 | 網址路徑 | 權限要求 | 功能描述 |
| :--- | :--- | :--- | :--- | :--- |
| **驗證** | POST | `/api/v1/auth/register` | 公開 | 註冊新使用者 |
| **驗證** | POST | `/api/v1/auth/login` | 公開 | 登入並獲取 JWT 權杖 (有速率限制) |
| **使用者**| GET | `/api/v1/users/me` | 已登入 | 獲取個人帳號資訊 |
| **使用者**| PUT | `/api/v1/users/me` | 已登入 | 修改個人基本資料或密碼 |
| **管理員**| GET | `/api/v1/admin/users` | 管理員 | 獲取全系統使用者報表 |
| **管理員**| DELETE| `/api/v1/admin/users/{id}`| 管理員 | 刪除或停用特定帳號 |

---

## 🧪 手動測試建議步驟

1.  **註冊帳號**: 到 Swagger `/auth/register` 建立一個測試帳號。
2.  **登入獲取權杖**: 到 `/auth/login` 輸入帳密，複製回傳的 `access_token`。
3.  **身分驗證**: 點擊 Swagger 右上角的 **Authorize** 按鈕，輸入 `Bearer <您的權杖>`。
4.  **測試權限**: 嘗試呼叫 `/users/me` 應可成功；若未登入呼叫則會回傳 `401 Unauthorized`。
5.  **測試管理員功能**: 若要測試管理員功能，請手動將資料庫中該使用者的 `role` 欄位改為 `admin`。
