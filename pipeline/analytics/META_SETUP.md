# Pocket Rules — Meta Analytics Setup Guide (Instagram + Facebook)

You only need **1 Meta User Access Token** manually. Our `--setup` script automatically discovers and saves your linked **Instagram Business/Creator User ID**, **Facebook Page ID**, and **Page Access Token** into `.secrets/` (git-ignored).

---

## Step 1: One-Time Account Link Check
1. Make sure your Instagram account is a **Professional account** (**Creator** or **Business**) — not Personal.
2. Connect that Instagram account to your **Facebook Page** (`Instagram Settings -> Account Center / Linked accounts -> Facebook Page`, OR inside **Meta Business Suite -> Settings -> Instagram accounts**).

---

## Step 2: Get Your Single Meta Token (~3 minutes)
1. Go to **[Meta for Developers](https://developers.facebook.com/)** -> **My Apps** -> **Create App**.
   - Choose **Other** -> **Business** -> give it a name (e.g. `Pocket Rules Analytics`).
2. Open **[Graph API Explorer](https://developers.facebook.com/tools/explorer/)**:
   - **Meta App:** select `Pocket Rules Analytics`.
   - **User or Page:** keep **User Token**.
   - Under **Permissions**, add **all 6**:
     1. `instagram_basic`
     2. `instagram_manage_insights`
     3. `pages_show_list`
     4. `pages_read_engagement`
     5. `read_insights`
     6. `business_management` *(required if your Page is inside a Meta Business Portfolio)*
   - Click **Generate Access Token** -> log in and **Select All / Opt in to your Page + Instagram account**.
3. **Extend it so it doesn't expire in 1 hour:**
   - Click the blue **`i`** icon next to the generated token -> click **Open in Access Token Tool** (or open [Access Token Debugger](https://developers.facebook.com/tools/debug/accesstoken/)).
   - Scroll to the bottom and click **Extend Access Token** (gives a **60-day** User Token, and lets `--setup` fetch a **never-expiring Page Access Token**).

---

## Step 3: Save & Auto-Verify Both Instagram + Facebook
1. Paste ONLY that extended token string (no quotes, no spaces, single line) into:
   - `D:\Roshan\PocketRules\.secrets\meta_token.txt`
2. Run **auto-discovery + live read test**:
   ```powershell
   python pipeline\analytics\collect_meta.py --setup
   ```
   What `--setup` automatically does (without ever printing secrets):
   - Verifies all 6 permissions are granted (`missing_ig_permissions: []`, `missing_fb_permissions: []`)
   - Queries `/me/accounts` to fetch your **Facebook Page ID**, **Facebook Page Access Token**, and linked **Instagram Professional Account ID**
   - Saves them to `.secrets\fb_page_id.txt`, `.secrets\meta_page_token.txt`, and `.secrets\ig_user_id.txt`
   - Tests live read access to BOTH `{ig_user_id}/media` and `{fb_page_id}/videos`
3. Whenever you want to verify readiness later without writing files:
   ```powershell
   python pipeline\analytics\collect_meta.py --check --verify-live
   ```
   Look for `"ok": true`, `"ig_live_read_ok": true`, `"fb_live_read_ok": true`, and `"facebook_live_ready": true`.

---

## Step 4: Attach Reels After Cross-Posting
Whenever you cross-post a Short to Instagram Reels or Facebook Reels, run:
```powershell
python tools\mark_published.py --episode q09_free-shipping --instagram "https://www.instagram.com/reel/<CODE>/" --facebook "https://www.facebook.com/reel/<ID>/"
```
(`mark_published.py` and `collect_meta.py --live` automatically convert the Instagram Reel URL shortcode into the numeric `instagram_media_id` needed for Insights, and `run_weekly.ps1 --live` pulls **YouTube + Instagram + Facebook** into the same experiment loop.)
