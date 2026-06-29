#!/usr/bin/env python3
"""Run this ONCE on your own machine to authorize read-only calendar access.

Prereqs (see README): a `client_secret.json` downloaded from Google Cloud, sitting
next to this file. Running it opens a browser to sign in; afterwards it prints the
three values you paste into GitHub repo secrets.
"""
from google_auth_oauthlib.flow import InstalledAppFlow

SCOPES = ["https://www.googleapis.com/auth/calendar.readonly"]


def main() -> None:
    flow = InstalledAppFlow.from_client_secrets_file("client_secret.json", SCOPES)
    creds = flow.run_local_server(port=0, prompt="consent")
    print("\n=== Paste these into GitHub: Settings -> Secrets and variables -> Actions ===\n")
    print("CLIENT_ID")
    print(creds.client_id, "\n")
    print("CLIENT_SECRET")
    print(creds.client_secret, "\n")
    print("REFRESH_TOKEN")
    print(creds.refresh_token, "\n")
    if not creds.refresh_token:
        print("WARNING: no refresh token returned. Re-run; make sure you didn't reuse a"
              " prior consent. The script forces prompt=consent to avoid this.")


if __name__ == "__main__":
    main()
