import datetime as dt
import time
import sys
import os
import requests
from msal import PublicClientApplication
from pywinauto.application import Application
from pywinauto import timings

# Fix encoding for Windows terminal
sys.stdout.reconfigure(encoding="utf-8")

# ------------------------
# Azure App details
# ------------------------
CLIENT_ID = "523c4ddc-3bf2-4fc7-a0eb-8cda8c3b02a9"   # Application (client) ID
TENANT_ID = "91cc1fb6-1275-4acf-b3ea-c213ec16257b"  # Directory (tenant) ID
AUTHORITY = f"https://login.microsoftonline.com/{TENANT_ID}"
SCOPES = ["User.Read", "Calendars.Read"]

# Initialize MSAL
app = PublicClientApplication(CLIENT_ID, authority=AUTHORITY)


# ------------------------
# Authentication
# ------------------------
def get_token():
    accounts = app.get_accounts()
    if accounts:
        result = app.acquire_token_silent(SCOPES, account=accounts[0])
        if result:
            return result

    flow = app.initiate_device_flow(scopes=SCOPES)
    if "user_code" not in flow:
        raise Exception("Device flow failed. Try again.")
    print(f"Please go to {flow['verification_uri']} and enter code: {flow['user_code']}")
    result = app.acquire_token_by_device_flow(flow)
    return result


# ------------------------
# Get today’s meetings
# ------------------------
def get_today_meetings(access_token):
    start = dt.datetime.now().replace(hour=0, minute=0, second=0).isoformat()
    end = dt.datetime.now().replace(hour=23, minute=59, second=59).isoformat()

    url = f"https://graph.microsoft.com/v1.0/me/calendarview?startDateTime={start}&endDateTime={end}&$orderby=start/dateTime"
    headers = {"Authorization": f"Bearer {access_token}"}

    response = requests.get(url, headers=headers)
    data = response.json()

    meetings = []
    if "value" in data:
        for event in data["value"]:
            # Skip cancelled meetings
            if event.get("isCancelled", False):
                continue

            if "onlineMeeting" in event and "joinUrl" in event["onlineMeeting"]:
                meetings.append({
                    "subject": event.get("subject", "No Title"),
                    "start": event["start"]["dateTime"],
                    "end": event["end"]["dateTime"],
                    "join_url": event["onlineMeeting"]["joinUrl"]
                })
    return meetings


# ------------------------
# Join meeting in Teams Desktop App
# ------------------------
def join_meeting_in_teams():
    try:
        # Open Teams app
        os.startfile(r"C:\Users\LuckySingh\AppData\Local\Microsoft\Teams\Update.exe --processStart Teams.exe")
        print("📂 Launching Microsoft Teams...")
        time.sleep(12)  # wait for Teams to load

        # Attach to Teams window
        app = Application(backend="uia").connect(path="Teams.exe", timeout=20)
        teams_window = app.window(title_re=".*Microsoft Teams")

        # Look for "Join" button
        print("🔍 Searching for Join button...")
        join_btn = teams_window.child_window(title="Join", control_type="Button")

        if join_btn.exists(timeout=20):
            join_btn.click_input()
            print("✅ Clicked Join")

            time.sleep(5)

            # Disable Camera
            cam_btn = teams_window.child_window(title="Camera", control_type="Button")
            if cam_btn.exists():
                cam_btn.click_input()
                print("📷 Camera turned off")

            # Disable Microphone
            mic_btn = teams_window.child_window(title="Microphone", control_type="Button")
            if mic_btn.exists():
                mic_btn.click_input()
                print("🎤 Microphone turned off")

            # Final Join Now
            join_now = teams_window.child_window(title="Join now", control_type="Button")
            if join_now.exists(timeout=10):
                join_now.click_input()
                print("🚀 Successfully joined meeting in Teams!")
            else:
                print("⚠️ Could not find 'Join now' button.")

        else:
            print("❌ Join button not found in Teams app.")

    except Exception as e:
        print("❌ Failed to join meeting in Teams:", e)


# ------------------------
# Main flow
# ------------------------
if __name__ == "__main__":
    token_result = get_token()
    if "access_token" not in token_result:
        print("Login failed:", token_result.get("error_description"))
        exit()

    access_token = token_result["access_token"]
    meetings = get_today_meetings(access_token)

    if not meetings:
        print("📭 No Teams meetings found today.")
        exit()

    print("📅 Today's Meetings:")
    for m in meetings:
        start_time = dt.datetime.fromisoformat(m["start"]).astimezone()
        print(f"🕒 {start_time.strftime('%H:%M')} | {m['subject']}")

    # Go through ALL meetings of the day
    for meeting in meetings:
        start_time = dt.datetime.fromisoformat(meeting["start"]).astimezone()

        while True:
            now = dt.datetime.now().astimezone()
            seconds_to_start = (start_time - now).total_seconds()

            if seconds_to_start <= 60:  # 1 min before meeting
                print(f"\n🚀 Time to join: {meeting['subject']}")
                join_meeting_in_teams()
                break
            else:
                mins_left = int(seconds_to_start // 60)
                print(f"⏳ Waiting... {mins_left} min(s) left until {meeting['subject']}")
                time.sleep(30)
