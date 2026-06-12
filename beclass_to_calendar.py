import hashlib
import requests
from bs4 import BeautifulSoup
import datetime
import os
from google.oauth2 import service_account
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError

# ========== 設定 ==========
CALENDAR_ID = os.environ.get("GOOGLE_CALENDAR_ID")  # 從 GitHub Secrets 讀取
LINE_NOTIFY_TOKEN = os.environ.get("LINE_NOTIFY_TOKEN")  # 從 GitHub Secrets 讀取（可選）
SCOPES = ['https://www.googleapis.com/auth/calendar']
CREDENTIALS_FILE = "credentials.json"  # 放在專案中（或GitHub Secrets動態生成）

# BeClass 免費活動列表
BECLASS_URL = "https://www.beclass.com/default.php?name=ShowList&op=catRank&range=G&hotrank=hid"


# ========== Google Calendar 連線 ==========
def get_calendar_service():
    creds = service_account.Credentials.from_service_account_file(
        CREDENTIALS_FILE, scopes=SCOPES
    )
    service = build('calendar', 'v3', credentials=creds)
    return service


# ========== 爬取 BeClass 免費活動 ==========
def fetch_beclass_free_events():
    res = requests.get(BECLASS_URL)
    res.encoding = 'utf-8'
    soup = BeautifulSoup(res.text, 'html.parser')

    events = []
    for row in soup.select("tr"):
        title_tag = row.select_one("a")
        date_tag = row.select_one("td:nth-child(2)")
        location_tag = row.select_one("td:nth-child(3)")
        if title_tag and "免費" in title_tag.text:  # 篩選免費活動
            title = title_tag.text.strip()
            date_text = date_tag.text.strip() if date_tag else ""
            location = location_tag.text.strip() if location_tag else "未提供地點"

            try:
                start_date = datetime.datetime.strptime(date_text, "%Y-%m-%d")
                end_date = start_date + datetime.timedelta(hours=2)  # 預設2小時
            except ValueError:
                continue

            events.append({
                "summary": title,
                "location": location,
                "start": start_date.isoformat(),
                "end": end_date.isoformat()
            })
    return events


# ========== 產生穩定的 event ID（用於去重） ==========
def make_event_id(event):
    raw = f"{event['summary']}|{event['start']}"
    return hashlib.md5(raw.encode('utf-8')).hexdigest()


# ========== 寫入 Google 日曆（含去重） ==========
def insert_events_to_calendar(events):
    service = get_calendar_service()
    new_events = []

    for event in events:
        event_id = make_event_id(event)

        try:
            service.events().get(calendarId=CALENDAR_ID, eventId=event_id).execute()
            print(f"已存在，略過：{event['summary']}")
            continue
        except HttpError as e:
            if e.resp.status != 404:
                raise

        event_body = {
            'id': event_id,
            'summary': event["summary"],
            'location': event["location"],
            'start': {'dateTime': event["start"], 'timeZone': 'Asia/Taipei'},
            'end': {'dateTime': event["end"], 'timeZone': 'Asia/Taipei'},
        }
        service.events().insert(calendarId=CALENDAR_ID, body=event_body).execute()
        print(f"已新增活動：{event['summary']}")
        new_events.append(event)

    return new_events


# ========== LINE Notify 通知新活動 ==========
def notify_new_events(new_events):
    if not LINE_NOTIFY_TOKEN or not new_events:
        return

    lines = ["新增免費活動："]
    for event in new_events:
        date_str = event["start"].split("T")[0]
        lines.append(f"・{date_str} {event['summary']}（{event['location']}）")
    message = "\n".join(lines)

    requests.post(
        "https://notify-api.line.me/api/notify",
        headers={"Authorization": f"Bearer {LINE_NOTIFY_TOKEN}"},
        data={"message": message},
    )


if __name__ == "__main__":
    events = fetch_beclass_free_events()
    if events:
        new_events = insert_events_to_calendar(events)
        notify_new_events(new_events)
    else:
        print("沒有找到免費活動")
