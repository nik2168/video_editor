"""Build the video-meme clips in src/assets/memes/video.

Two sources:
- Wikimedia Commons, only when the license is CC0, public domain, CC BY or
  CC BY-SA; trimmed to 6 s with audio.
- GIPHY (pinned gif ids): famous TV/film reaction clips, used as fair use:
  under 3 s, silent, transformed, 1-2 per video. Needs GIPHY_API_KEY (env or .env).
Each clip is re-encoded to an mp4 (max 720p) so it drops straight into a
composition. Re-running is safe: existing clips are skipped, INDEX.md and
CREDITS.md are rewritten.

Usage: python3 src/tools/fetch_video_memes.py
       python3 src/tools/fetch_video_memes.py --search michael scott no   (pick ids)
Needs ffmpeg on PATH.
"""

import json
import os
import subprocess
import sys
import tempfile
import time
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "src/assets/memes/video"
UA = {"User-Agent": "Mozilla/5.0 (meme-library fetch; contact via repo owner)"}
API = "https://commons.wikimedia.org/w/api.php"
ALLOWED = ("CC0", "Public domain", "CC BY", "CC BY-SA")
CLIP_SECONDS = 6
GIF_SECONDS = 3

# (Commons file title, start second, category, slug, use-when)
MANIFEST = [
    ("File:Facepalm.webm", 0, "reaction", "facepalm", "facepalm, disbelief at a bad take"),
    ("File:Laughing Kookaburra Sydney 2023.webm", 0, "reaction", "laughing-bird", "laughing at something silly"),
    ("File:Explosion in Institute, WV-7D0j-gaO37U.webm", 0, "chaos-fail", "explosion", "something blew up, a bad deploy"),
    ("File:Fire burning.ogv", 0, "chaos-fail", "fire-burning", "everything is on fire, ignoring a disaster"),
    ("File:Applaudissements à la Wikiconvention Francophone 2022.webm", 0, "flexes-wins", "applause", "applause, a win or a good job"),
]

# (GIPHY gif id, category, slug, use-when, origin show/film)
GIPHY = [
    ("hyyV7pnbE0FqLNBAzs", "reaction", "michael-scott-no", "\"no, God, please no\", denial at bad news", "The Office (NBC)"),
    ("3kzJvEciJa94SMW3hN", "reaction", "surprised-pikachu", "shocked by something you should have seen coming", "Pokémon (TV Tokyo)"),
    ("QBd2kLB5qDmysEXre9", "reaction", "mr-bean-waiting", "waiting forever, still waiting", "Mr. Bean (Tiger Aspect)"),
    ("z9AUvhAEiXOqA", "chaos-fail", "this-is-fine", "everything is on fire and we pretend it's fine", "On Fire, KC Green"),
    ("3ohs7KViF6rA4aan5u", "chaos-fail", "homer-bush", "backing away quietly, awkward exit", "The Simpsons (20th Television)"),
    ("JoV2BiMWVZ96taSewG", "chaos-fail", "coffin-dance", "it's dead, RIP, funeral for a thing", "Dancing pallbearers (Nana Otafrija)"),
    ("6pUjuQQX9kEfSe604w", "chaos-fail", "here-we-go-again", "same mess again, here we go again", "GTA San Andreas (Rockstar Games)"),
    ("MM0Jrc8BHKx3y", "tech-dev", "hackerman", "elite hacker, hacking time", "Kung Fury (Laser Unicorns)"),
    ("Mc7glzjN2Ukj4KGvCU", "flexes-wins", "thanos-inevitable", "it was always going to happen, inevitable", "Avengers: Endgame (Marvel Studios)"),
    ("g9582DNuQppxC", "flexes-wins", "leo-cheers", "cheers, a toast, well played", "The Great Gatsby (Warner Bros.)"),
    # computers, rage, falls
    ("9o9dh1JRGThC1qxGTJ", "chaos-fail", "computer-smash", "so frustrated the computer gets beaten up", "office rage clip (viral)"),
    ("M11UVCRrc0LUk", "chaos-fail", "computer-fling", "rage-throwing the monitor across the desk", "office rage clip (viral)"),
    ("FXGoDrsgrNLj2", "chaos-fail", "computer-throw", "throwing the computer away, done with it", "film clip (computer throw)"),
    ("ktcUyw6mBlMVa", "chaos-fail", "computer-throw-bin", "throwing the computer in the dumpster, scrap the project", "Parks and Recreation (NBC)"),
    ("n9ewEcw0oyHEYEuH1c", "chaos-fail", "computer-throw-bin-2", "ron swanson bins the computer (second angle)", "Parks and Recreation (NBC)"),
    ("GdB8NR6X3Qk3Rye0on", "chaos-fail", "falling-stairs", "tumbling down the stairs, everything goes wrong", "stairs fall clip (viral)"),
    ("rw0v2vXj6QIFBjB7as", "chaos-fail", "falling-stairs-homer", "Homer tumbles down the stairs, a bad rollout", "The Simpsons (20th Television)"),
    ("elnYF3nHXDKYu51PSc", "chaos-fail", "falling-stairs-slide", "sliding down the stairs, it all went downhill", "stairs fall clip (britbox)"),
    ("6lScd4x2D5Oko", "chaos-fail", "table-flip", "flip the table, rage quit", "Idris Elba (film clip)"),
    ("1PIGU0cftC2pG", "reaction", "picard-facepalm", "facepalm, I can't believe this", "Star Trek: TNG (Paramount)"),
    # approvals, wins
    ("eoFJSruUWf7qq1zNHD", "flexes-wins", "approved-knuckles", "approved, this passes review", "Sonic Prime (Netflix/Sega)"),
    ("ibeDch0qflnPhb7CXm", "flexes-wins", "approved-stamp", "stamp of approval, signed off", "stamp clip (viral)"),
    ("F56tNEGsltde", "flexes-wins", "thumbs-up-ace", "thumbs up, works for me", "Ace Ventura (Morgan Creek)"),
    ("111ebonMs90YLu", "flexes-wins", "thumbs-up-kid", "thumbs up from the kid at the computer", "viral kid clip"),
    ("CvZuv5m5cKl8c", "flexes-wins", "thumbs-up-old-man", "two thumbs up, all good", "film clip (two thumbs)"),
    ("3o7qDSOvfaCO9b3MlO", "flexes-wins", "mic-drop", "mic drop, case closed", "Barack Obama (WHCD)"),
    ("1jnyRP4DorCh2", "flexes-wins", "deal-with-it", "sunglasses on, deal with it", "Miami Vice (NBC)"),
    # nerves, ideas, brains, pointing
    ("3oz8xLlw6GHVfokaNW", "reaction", "sweating-peele", "nervous sweat, hoping nobody checks the logs", "Key & Peele (Comedy Central)"),
    ("3oKHWspJ9dRB1DSQIE", "reaction", "sweating-airplane", "sweating through it, the stress is real", "Airplane! (Paramount)"),
    ("RILsqUte1MME7TzQJ9", "reaction", "blinking-guy", "blinking in disbelief, did I hear that right", "white guy blinking (viral)"),
    ("5aLrlDiJPMPFS", "reaction", "mind-blown", "mind blown, did not see that coming", "The Daily Show (Comedy Central)"),
    ("eSKQQ8bAe4LVehldJ5", "tech-dev", "idea-lightbulb", "got an idea, eureka", "lightbulb clip (moving-in)"),
    ("26BRAmywAN0PI0JyM", "tech-dev", "idea-bulb-drawn", "a bright idea, drawn lightbulb", "animation (Matthew Butler)"),
    ("ELZIVA8RIFn2SJJbGD", "choice-compare", "pointing-leo", "pointing at the screen, that one", "Once Upon a Time in Hollywood (Sony)"),
    ("l36kU80xPf0ojG0Erg", "choice-compare", "pointing-spiderman", "two things that are the same, pointing at each other", "Spider-Man (Sony Pictures Animation)"),
    # story-mode additions
    ("jQmVFypWInKCc", "reaction", "jonah-jameson-laughing", "laughing at a bad take or a failure", "Spider-Man 2 (Sony)"),
    ("d3mlE7uhX8KFgEmY", "tech-dev", "roll-safe-think-about-it", "smart-sounding loophole, can't be wrong if you never ship", "Roll Safe (Kayode Ewumi)"),
    ("xSm3sTZID21sjNUkqh", "reaction", "chloe-side-eye", "side-eye at a suspicious claim", "Side-eyeing Chloe (viral)"),
    ("JTzPN5kkobFv7X0zPJ", "reaction", "fellow-kids-buscemi", "how do you do, fellow kids: a company trying to be hip", "30 Rock (NBC)"),
    ("6uGhT1O4sxpi8", "reaction", "travolta-confused", "lost, looking around, what is going on", "Pulp Fiction (Miramax)"),
]


def commons_file(title):
    q = urllib.parse.urlencode({
        "action": "query", "titles": title, "prop": "imageinfo",
        "iiprop": "url|size|mime|duration|extmetadata", "format": "json",
    })
    req = urllib.request.Request(f"{API}?{q}", headers=UA)
    with urllib.request.urlopen(req, timeout=30) as r:
        pages = json.load(r)["query"]["pages"]
    info = next(iter(pages.values())).get("imageinfo")
    if not info:
        raise SystemExit(f"not found on Commons: {title}")
    return info[0]


def license_of(info):
    return info.get("extmetadata", {}).get("LicenseShortName", {}).get("value", "")


def download(url, dest):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=120) as r:
        dest.write_bytes(r.read())


def trim(src, dest, start, seconds=CLIP_SECONDS, audio=True):
    subprocess.run([
        "ffmpeg", "-loglevel", "error", "-y", "-ss", str(start), "-i", str(src),
        "-t", str(seconds), "-vf", "scale=-2:'min(720,ih)':flags=lanczos,pad=ceil(iw/2)*2:ceil(ih/2)*2",
        "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p",
        *(["-c:a", "aac"] if audio else ["-an"]), "-movflags", "+faststart", str(dest),
    ], check=True)


def giphy_key():
    key = os.environ.get("GIPHY_API_KEY")
    env = ROOT / ".env"
    if not key and env.exists():
        for line in env.read_text().splitlines():
            if line.startswith("GIPHY_API_KEY="):
                key = line.split("=", 1)[1].strip().strip("'\"")
    if not key:
        raise SystemExit("GIPHY_API_KEY not set (env or .env)")
    return key


def giphy(path, **params):
    q = urllib.parse.urlencode({"api_key": giphy_key(), **params})
    req = urllib.request.Request(f"https://api.giphy.com/v1/gifs{path}?{q}", headers=UA)
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)["data"]


def giphy_mp4(gif):
    img = gif["images"]
    return (img.get("original_mp4") or {}).get("mp4") or img["original"]["mp4"]


def search(query, n=8):
    """Print the top results and tile a frame of each into a contact sheet, in result
    order (4 per row, left to right)."""
    sheet = Path(os.environ.get("SHEET_DIR", tempfile.gettempdir())) / f"giphy-{query.replace(' ', '-')}.jpg"
    with tempfile.TemporaryDirectory() as tmp:
        for i, g in enumerate(giphy("/search", q=query, limit=n, rating="pg-13")):
            o = g["images"]["original"]
            print(f"{i}  {g['id']}  {o.get('width')}x{o.get('height')}  frames={o.get('frames')}  {g['title'][:60]}")
            src = Path(tmp) / f"{i}.mp4"
            download(giphy_mp4(g), src)
            subprocess.run([
                "ffmpeg", "-loglevel", "error", "-y", "-ss", "0.8", "-i", str(src), "-frames:v", "1", "-vf",
                "scale=320:180:force_original_aspect_ratio=decrease,pad=320:180:-1:-1",
                str(Path(tmp) / f"{i}.jpg"),
            ], check=False)
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", str(Path(tmp) / "%d.jpg"),
                        "-vf", "tile=4x2", "-frames:v", "1", str(sheet)], check=False)
    print(f"sheet: {sheet}")


def main():
    rows = []
    for title, start, category, slug, use in MANIFEST:
        info = commons_file(title)
        lic = license_of(info)
        if not lic.startswith(ALLOWED):
            raise SystemExit(f"license not allowed ({lic}): {title}")
        folder = OUT / category
        folder.mkdir(parents=True, exist_ok=True)
        dest = folder / f"{slug}.mp4"
        if not dest.exists():
            with tempfile.TemporaryDirectory() as tmp:
                src = Path(tmp) / "source"
                download(info["url"], src)
                trim(src, dest, start)
            time.sleep(0.5)
        rows.append((dest.relative_to(OUT).as_posix(), use, title, lic, info["descriptionurl"]))
        print(f"ok  {dest.relative_to(OUT)}  [{lic}]")

    for gif_id, category, slug, use, origin in GIPHY:
        folder = OUT / category
        folder.mkdir(parents=True, exist_ok=True)
        dest = folder / f"{slug}.mp4"
        if not dest.exists():
            with tempfile.TemporaryDirectory() as tmp:
                src = Path(tmp) / "source"
                download(giphy_mp4(giphy(f"/{gif_id}")), src)
                trim(src, dest, 0, GIF_SECONDS, audio=False)
            time.sleep(0.3)
        rows.append((dest.relative_to(OUT).as_posix(), use, origin, "fair use", f"https://giphy.com/gifs/{gif_id}"))
        print(f"ok  {dest.relative_to(OUT)}  [fair use]")

    index = ["# Video meme index", "",
             "Commons clips: 6 s with audio. GIPHY clips: up to 3 s, silent. mp4, max 720p.",
             "Paths relative to this folder.", ""]
    index += ["| file | use when | source | license |", "|---|---|---|---|"]
    index += [f"| `{p}` | {use} | [{t}]({url}) | {lic} |" for p, use, t, lic, url in rows]
    (OUT / "INDEX.md").write_text("\n".join(index) + "\n")

    credits = [
        "# Video meme credits",
        "",
        "Commons clips are under the license shown; reuse must keep the license and credit",
        "(CC BY, CC BY-SA). \"fair use\" clips are TV/film moments found via GIPHY and owned",
        "by their studios: keep them under 3 s, transformed (crop, caption, speed, frame), at",
        "most 1-2 per video. They may draw a Content ID claim (revenue share), not a strike.",
        "",
    ]
    credits += [f"- `{p}`: [{t}]({url}), {lic}" for p, _, t, lic, url in rows]
    (OUT / "CREDITS.md").write_text("\n".join(credits) + "\n")
    print(f"\n{len(rows)} clips, INDEX.md and CREDITS.md written")


if __name__ == "__main__":
    if sys.argv[1:2] == ["--search"]:
        search(" ".join(sys.argv[2:]))
    else:
        main()
