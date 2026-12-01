# Uploader: YouTube, Facebook, Instagram

Restored 2026-11-29 for `videos/<slug>/` (`<slug>.mp4`, `upload.txt`, `thumbnail.*`; records in `config/`).
- **YouTube:** Tropical Nik (Yoin 3D), Cosmic Nik (plane/space/true-story), Code Nik (story/long-form). The channel comes from the kit (`yt.default_channel`); `CHANNEL=tropical|cosmic|code` overrides. Otis YouTube is skipped (done by hand). Sign in each channel once with **Connect YouTube → Add account**.
- **Instagram:** Tropical Nik or Otis (`IG_ACCOUNT=`, default from the kit). Each auto-shares to its Facebook page, so Facebook is off by default (`TO=yt,ig,fb` to post it too). The caption is the kit's `INSTAGRAM / FACEBOOK CAPTION` when it has one.
- **Meta tokens:** in Graph API Explorer (developers.facebook.com/tools/explorer), pick the app, choose User token, and add `pages_show_list, pages_read_engagement, pages_manage_posts, instagram_basic, instagram_content_publish, business_management`. Click Generate and tick both Pages + both IG accounts. Extend the token in the Access Token Debugger (Extend Access Token) and put it in `.env` as `FACEBOOK_INSTA_EXTEND_TOKEN=`. Then `uv run --group youtube src/tools/youtube-upload/upload.py meta-accounts` saves both never-expiring Page tokens.

The sections below predate the restore: read `output/<slug>/<slug>.upload.txt` as `videos/<slug>/upload.txt`.

## Easiest: the Uploads tab in the playground
`make playground` → **Uploads** (top bar).

**Publish:**
1. Pick a finished video. Any `output/<slug>/` with `<slug>.mp4` + `<slug>.upload.txt` shows up.
2. Choose or edit the title, thumbnail, description, tags and comment. Edits are kept per video in the browser; "Reset to kit" undoes them.
3. Press the button:
   - **Video already on the channel** (no audit needed): drag the mp4 into YouTube Studio, close the dialog, pick it here, then **Apply to video**. YouTube titles it like the file, so it's preselected.
   - **New upload from here:** uploads the file itself. Until the API audit passes, YouTube locks these to private.
4. The tab then shows the Studio checklist (A/B thumbnails, related video, end screen) and a **Post comment** button for once it's public.

**Facebook + Instagram (Platforms card):** tick the platforms. The caption (title + the description's first paragraph + 5 hashtags) is shared by both and editable.

| | Options | Default |
|---|---|---|
| YouTube | Scheduled · Private · Keep | Scheduled |
| Facebook | Scheduled · Public now · Private draft | Scheduled |
| Instagram | Post now · Scheduled · Hold | Post now |

- **Facebook:** vertical videos of 90 s or less go up as Reels. Anything else goes up as a normal Page video, with the thumbnail set.
- **Instagram:** always a Reel, with frame 0 as the cover, and only for vertical videos by default.
- **Instagram scheduling:** the API can't schedule or keep a post private. **Scheduled** is posted by the playground at that time, so it must be running and the Mac awake. A slot missed by more than 2 h waits for **Post now**. **Hold** uploads now and waits for **Post now**, within 24 h.
- **Records:** `output/<slug>/facebook.json` and `instagram.json`. A video is never posted twice to the same platform.

**Analytics:** one page comparing every video across the three platforms.
- **Four widgets:** total views split by platform, followers, the best platform (average views per video, among videos posted on 2+), and the top video.
- **One row per video:** a stacked bar of views by platform. Click a row for each platform's views, average watch, engagement, likes and comments, shares and saves, and new followers, plus YouTube's retention curve and traffic sources.
- **The period switch** picks which videos count, by publish date. Facebook and Instagram only report lifetime numbers per post.

The first **Connect YouTube** opens Google sign-in once. One token covers uploads, edits and read-only analytics.

`yt.py` holds the shared logic: kit parsing, auth, publish, analytics. `upload.py` (CLI) and `src/tools/tts-playground/uploads.py` (the tab's routes) both use it.

## CLI

`make upload SLUG=<folder in output/>` uploads `output/<slug>/<slug>.mp4` using the upload kit next to it (`<slug>.upload.txt`).

What it sets for you:
- title (option 1 from the kit, or `TITLE=N`)
- description with chapters
- tags, trimmed to YouTube's 500-character limit
- thumbnail (`thumbnail-1-*.png`, or `THUMB=N`)
- the playlist from `config.json`
- the "altered or synthetic content" flag (off by default: the narration is the creator's own voice)

It **never publishes on its own**. Videos land as **private**, or **scheduled** if you pass `PUBLISH_AT`. You watch each one in Studio before it goes public.

```bash
make upload SLUG=rate-limiter-explained DRY=1                       # preview, uploads nothing
make upload SLUG=rate-limiter-explained                             # private upload
make upload SLUG=rate-limiter-core-short LONG=rate-limiter-explained \
            PUBLISH_AT=2026-10-08T18:30 THUMB=2                     # scheduled Short (local time)
make fill SLUG=rate-limiter-core-short                              # fill in the copy you dragged into Studio (no audit needed)
make comment SLUG=rate-limiter-core-short                           # once public: post the pinned comment
make upload-all SLUG=cache-reset-short                              # YouTube + Facebook (scheduled) + Instagram (now)
make upload SLUG=cache-reset-short TO=fb,ig FB=private IG=hold      # just Facebook/Instagram, with picked visibility
```

- `LONG=` fills the kit's `<paste … link>` placeholders in a Short's description and comment. It takes a URL, or the slug of a long video this script uploaded; that video's URL is read from `output/<slug>/youtube.json`.
- Every upload writes `output/<slug>/youtube.json` with the video id, URL and Studio link. Running the same slug again is refused unless you pass `FORCE=1`, so nothing gets uploaded twice.

## What the API can't do (still done in Studio)
After each upload the script prints a checklist for these. They take about 2 minutes per video.
- **Pin the comment.** The API can post it (`make comment`) but can't pin it. Comments also only work once the video is public.
- **Thumbnail A/B test:** Thumbnail → Test & compare, using the other `thumbnail-N` files.
- **Shorts "Related video":** link the Short to the long video.
- **End screens.**

## One-time setup (about 15 min, in the browser)
1. **Create a Google Cloud project.** Go to https://console.cloud.google.com, click New project, and name it e.g. `codenik-uploader`.
2. **Enable the APIs.** In APIs & Services → Library, enable **YouTube Data API v3** and, for Insights, **YouTube Analytics API**.
3. **Set up the OAuth consent screen.** In APIs & Services → OAuth consent screen (Google Auth Platform):
   - User type **External**.
   - App name and support email: anything you like.
   - Add your own Google account as a test user.
   - Then press **Publish app** so it's **In production**. While it stays in "Testing", your sign-in expires every 7 days.
   - You don't need Google's verification for an app only you use. You'll just click through an "unverified app" warning once.
4. **Create the OAuth client.** In Credentials → Create credentials → OAuth client ID → **Desktop app**. Copy its client ID and secret into the repo-root `.env` as `GOOGLE_CLIENT_ID=` and `GOOGLE_CLIENT_SECRET=` (`.env` is gitignored).
5. **Phone-verify the channel** at https://www.youtube.com/verify. Without this, custom thumbnails are refused.
6. **First run:** `make upload SLUG=<something> DRY=1` checks the kit. A real upload opens the browser once; sign in with the account that owns the channel and pick the channel. The refresh token is saved to `.env` as `GOOGLE_REFRESH_TOKEN=`.
7. **Playlist:** create the "System Design, Animated" playlist in Studio. The Uploads tab lists your playlists, so you just pick it. For the CLI default, copy its id (the `list=PL…` part of its URL) into `config.json` → `"playlist"`.

### The audit (needed before API uploads can go public)
YouTube locks every video uploaded from an **unaudited** API project to **private**. This applies to every project created since July 2020. Setting it public in Studio won't work, and neither will scheduling.

To lift the lock:
1. Submit the free **YouTube API Services – Audit and Quota Extension Form**: https://support.google.com/youtube/contact/yt_api_form
2. Describe it honestly: "Personal upload tool for my own channel only. It uploads my finished videos as private or scheduled, sets the thumbnail and adds them to a playlist. One user, no third-party access."
3. Expect a reply within a few weeks.

Until then, use `DRY=1` to get the kit checked and printed, and upload by hand. Once the audit passes, the full flow works.

Quota isn't a concern. Uploads have had their own bucket of about 100 per day since June 2026.

## Files
- `yt.py`: shared logic (kit parsing, auth, publish, analytics)
- `meta.py`: Facebook Page + Instagram publishing, the Instagram scheduler tick, insights (Graph API, stdlib only); `test_meta.py` checks it
- `upload.py`: the CLI (`upload`, `fill`, `comment`; `--help` for every flag)
- `config.json`: playlist id, category (28 = Science & Technology), language, synthetic-media flag
- `.env` (repo root): `GOOGLE_*` OAuth client + refresh token, and `META_PAGE_TOKEN` (never-expiring Page token: short-lived user token → long-lived → `me/accounts`), `META_PAGE_ID` and `META_IG_USER_ID`. Never committed.
