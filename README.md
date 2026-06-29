# Work calendar → Apple Watch

Syncs a Google **work calendar** (one that can't be added to your iPhone and has no private
iCal link) onto your Apple Watch. A GitHub Action reads it via the Google API every 15 min
and publishes a private `.ics` feed you subscribe to in Apple Calendar.

```
Google work calendar ──OAuth (read-only)──► GitHub Action ──► .ics on GitHub Pages
                                                                    │
                                          Apple Calendar subscription ──► iPhone ──► ⌚
```

> **Personal calendars** need none of this — just add them on your phone:
> *Settings → Apps → Calendar → Calendar Accounts → Add Account → Google.*
> This poller is only for the locked-down work account.

---

## 1. Authorize (once, on your Mac)

**Create Google credentials** at [console.cloud.google.com](https://console.cloud.google.com):

1. **New Project** (e.g. `cal-sync`).
2. **APIs & Services → Library →** enable **Google Calendar API**.
3. **OAuth consent screen →** User type **External** → add your work account as a **test
   user** → **Publish app**. *(Publishing avoids a 7-day token expiry.)*
4. **Credentials → Create credentials → OAuth client ID → Desktop app →** download the JSON
   as **`client_secret.json`** into this folder.

**Get your tokens:**

```bash
source .venv/bin/activate
pip install -r requirements.txt
python google_auth.py
```

Sign in as your work account, click past the "unverified app" warning (it's your own app).
It prints **`CLIENT_ID`**, **`CLIENT_SECRET`**, **`REFRESH_TOKEN`**.

> If your company blocks the app at sign-in, the calendar can't be synced this way —
> but if Notion Calendar can read it, this should too.

---

## 2. Configure GitHub

Add the three tokens as repo secrets (**Settings → Secrets and variables → Actions**), or:

```bash
gh secret set CLIENT_ID     --repo <owner>/<repo>
gh secret set CLIENT_SECRET --repo <owner>/<repo>
gh secret set REFRESH_TOKEN --repo <owner>/<repo>
```

| Secret | Purpose |
|---|---|
| `CLIENT_ID`, `CLIENT_SECRET`, `REFRESH_TOKEN` | from step 1 |
| `OUTPUT_NAME` | random string → unguessable URL (e.g. `cal-9f3a7c2e`) |
| `CALENDAR_NAME` *(optional)* | display name, e.g. `Work` |
| `CALENDAR_IDS` *(optional)* | defaults to `primary` (the signed-in calendar) |

Then: **Settings → Pages → Source: GitHub Actions**, and **Actions → Sync calendar → Run
workflow**.

---

## 3. Subscribe on iPhone

When the run is green, your feed is at:

```
https://<owner>.github.io/<repo>/<OUTPUT_NAME>.ics
```

**Settings → Apps → Calendar → Calendar Accounts → Add Account → Other → Add Subscribed
Calendar →** paste the URL. It now shows in Apple Calendar and on your Apple Watch.

---

### Notes
- **Refresh:** the feed rebuilds every ~15 min; Apple pulls subscriptions on its own slower
  schedule (often 15–60 min). That delay is Apple's, not the script's.
- **Privacy:** the published `.ics` is public to anyone with the URL — the random
  `OUTPUT_NAME` keeps it secret. Don't share the link.
- GitHub pauses scheduled workflows after 60 days of repo inactivity; any push or manual run
  re-enables them.
