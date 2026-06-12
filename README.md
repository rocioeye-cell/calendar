# Free Events Calendar Sync

自動爬取 [BeClass](https://www.beclass.com/) 的免費活動列表，寫入指定的 Google 日曆，並透過 LINE Notify 推送新增活動通知。每天台北時間 09:00 由 GitHub Actions 自動執行。

## 系統流程

```
BeClass 免費活動列表
        │
        ▼
beclass_to_calendar.py（爬取 + 去重）
        │
        ├──► Google Calendar（寫入新活動）
        │
        └──► LINE Notify（推送新活動清單）
```

## 最簡版本（MVP）：設定步驟

### Step 1 — 建立 Google 服務帳戶並取得日曆權限

1. 在 [Google Cloud Console](https://console.cloud.google.com/) 建立專案，啟用 **Google Calendar API**。
2. 建立「服務帳戶」並下載 JSON 金鑰檔。
3. 到目標 Google 日曆的「設定與共用」，將該服務帳戶的 email 加入，權限給「可以修改活動」。
4. 在日曆設定頁面複製「日曆 ID」（通常是一串 email 格式字串）。

### Step 2 — 設定 GitHub Secrets

到 repo 的 **Settings → Secrets and variables → Actions**，新增：

| Secret 名稱 | 內容 |
|---|---|
| `GOOGLE_CREDENTIALS_JSON` | 服務帳戶 JSON 金鑰檔的完整內容 |
| `GOOGLE_CALENDAR_ID` | 目標 Google 日曆的 ID |
| `LINE_NOTIFY_TOKEN`（可選） | LINE Notify 個人權杖，沒有設定時就不會發通知（申請步驟見 [docs/line_notify_setup.md](docs/line_notify_setup.md)） |

### Step 3 — 執行

- 預設每天台北時間 09:00 自動執行（`.github/workflows/update_calendar.yml`）。
- 也可以到 GitHub Actions 頁面手動點 **Run workflow** 立即測試。

## 進階擴展

- **多來源整合**：可在 `fetch_beclass_free_events()` 之外增加其他活動網站的爬蟲函式，統一彙整後再寫入日曆。
- **Email 通知**：可在 `notify_new_events()` 旁加一個寄信函式（例如用 SMTP 或 SendGrid），與 LINE Notify 並行使用。
- **異常低價提醒**：同樣的「爬取 → 去重 → 通知」架構，可套用在機票價格監控等場景。

## 去重機制

每筆活動會依「標題 + 開始時間」算出一個固定的 event ID，寫入日曆前會先檢查該 ID 是否已存在，避免每天重複新增同一筆活動。
