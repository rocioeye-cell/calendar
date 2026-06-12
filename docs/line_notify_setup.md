# LINE Notify 權杖申請步驟

用途：讓 `beclass_to_calendar.py` 在發現新活動時，推送通知到你的 LINE。

## Step 1 — 登入 LINE Notify

前往 https://notify-bot.line.me/ ，用你的 LINE 帳號登入。

## Step 2 — 發行權杖

1. 點右上角帳號名稱 → **個人頁面**。
2. 找到「**發行權杖**」區塊。
3. 在「為留言通知設定名稱」輸入一個好辨認的名稱，例如：`免費活動日曆通知`。
4. 在「選擇要接收通知的聊天室」選擇：
   - **LINE Notify**（自己一個人收）
   - 或某個群組（該群組成員都會收到通知）
5. 點「**發行**」。
6. 畫面只會顯示**一次**權杖字串，立刻複製存好（之後沒辦法再看到）。

## Step 3 — 把權杖放進 GitHub Secrets

1. 到這個 repo 的 **Settings → Secrets and variables → Actions**。
2. 點「**New repository secret**」。
3. Name 填：`LINE_NOTIFY_TOKEN`
4. Secret 欄位貼上剛剛複製的權杖字串。
5. 點「**Add secret**」。

## Step 4 — 測試

到 GitHub Actions 頁面手動點 **Run workflow** 執行一次。如果有新活動被加入日曆，你的 LINE 應該會收到一則「LINE Notify」訊息。

## 補充

- 沒有設定 `LINE_NOTIFY_TOKEN` 也不影響日曆同步功能，程式會自動跳過通知步驟。
- 如果想停用通知，到 LINE Notify 個人頁面的「已連動的服務」找到對應名稱，點「**取消連動**」即可，不需要改程式碼或 GitHub Secrets。
- 一個權杖只能對應一個聊天室。如果想同時通知多個地方（例如自己 + 一個群組），需要各自發行一個權杖，程式需要再做擴充才能一次推送到多個目標。
