#!/usr/bin/env python3
"""Poll Google Calendar via the API and write a single .ics file.

Authenticates with a stored refresh token (no shared link / no device account
needed), reads events in a rolling window, and emits public/<OUTPUT_NAME>.ics.

Env vars (set as GitHub secrets):
  CLIENT_ID, CLIENT_SECRET, REFRESH_TOKEN   - from google_auth.py
  CALENDAR_IDS   - comma-separated; default "primary" (the signed-in account)
  OUTPUT_NAME    - output filename stem; default "calendar"
  CALENDAR_NAME  - display name; default "Work Calendar"
"""
import os
import sys
import pathlib
from datetime import datetime, timedelta, timezone, date

from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from icalendar import Calendar, Event

SCOPES = ["https://www.googleapis.com/auth/calendar.readonly"]
PAST_DAYS = 30
FUTURE_DAYS = 365


def credentials() -> Credentials:
    try:
        return Credentials(
            token=None,
            refresh_token=os.environ["REFRESH_TOKEN"],
            client_id=os.environ["CLIENT_ID"],
            client_secret=os.environ["CLIENT_SECRET"],
            token_uri="https://oauth2.googleapis.com/token",
            scopes=SCOPES,
        )
    except KeyError as missing:
        print(f"error: missing env var {missing}", file=sys.stderr)
        raise SystemExit(1)


def when(node: dict):
    """Convert a Google start/end node to a date (all-day) or datetime."""
    if "date" in node:
        return date.fromisoformat(node["date"])
    return datetime.fromisoformat(node["dateTime"])


def main() -> int:
    cal_ids = [c.strip() for c in os.environ.get("CALENDAR_IDS", "primary").split(",") if c.strip()]
    output_name = (os.environ.get("OUTPUT_NAME") or "calendar").strip() or "calendar"
    cal_name = os.environ.get("CALENDAR_NAME", "Work Calendar")

    service = build("calendar", "v3", credentials=credentials(), cache_discovery=False)

    now = datetime.now(timezone.utc)
    time_min = (now - timedelta(days=PAST_DAYS)).isoformat()
    time_max = (now + timedelta(days=FUTURE_DAYS)).isoformat()

    out = Calendar()
    out.add("prodid", "-//gcal-poller//EN")
    out.add("version", "2.0")
    out.add("calscale", "GREGORIAN")
    out.add("method", "PUBLISH")
    out.add("x-wr-calname", cal_name)

    count = 0
    for cal_id in cal_ids:
        page_token = None
        while True:
            resp = service.events().list(
                calendarId=cal_id,
                timeMin=time_min,
                timeMax=time_max,
                singleEvents=True,   # expand recurring events into concrete instances
                orderBy="startTime",
                maxResults=2500,
                pageToken=page_token,
            ).execute()
            for ev in resp.get("items", []):
                if ev.get("status") == "cancelled":
                    continue
                start, end = ev.get("start"), ev.get("end")
                if not start or not end:
                    continue  # skip events without concrete times
                vev = Event()
                vev.add("uid", f"{ev.get('id', '')}@gcal-poller")
                vev.add("summary", ev.get("summary", "(no title)"))
                vev.add("dtstamp", now)
                vev.add("dtstart", when(start))
                vev.add("dtend", when(end))
                if ev.get("location"):
                    vev.add("location", ev["location"])
                if ev.get("description"):
                    vev.add("description", ev["description"])
                out.add_component(vev)
                count += 1
            page_token = resp.get("nextPageToken")
            if not page_token:
                break

    out_dir = pathlib.Path("public")
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / f"{output_name}.ics").write_bytes(out.to_ical())
    (out_dir / "index.html").write_text("<!doctype html><title>ok</title>ok\n")
    print(f"wrote {output_name}.ics with {count} events from {cal_ids}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
