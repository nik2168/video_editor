"""Build the shared meme-template library in src/assets/memes.

Templates come from imgflip's public get_memes list (no key). Files that
already exist in a video folder are copied in, not re-downloaded. Re-running
is safe: existing files are skipped, INDEX.md and CREDITS.md are rewritten.

Usage: python3 src/tools/fetch_memes.py
"""

import json
import shutil
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
KIT = ROOT / "src/assets/memes"
CLANCY = ROOT / "src/hyperframes/videos/clancy-brawl-hockey-comeback/assets/memes"
UA = {"User-Agent": "Mozilla/5.0 (meme-library fetch)"}

# (source, category, slug, use-when)
# source: imgflip template id (int) or ("local", filename in CLANCY)
MANIFEST = [
    # reaction
    (("local", "panik.png"), "reaction", "panik-kalm-panik", "panic, then calm down"),
    (("local", "skeleton.jpg"), "reaction", "waiting-skeleton", "waiting for something that never comes"),
    (("local", "larry.png"), "reaction", "larry-the-lobster", "awkward or sheepish moment"),
    (("local", "pikachu.jpg"), "reaction", "surprised-pikachu", "shocked by a result you should have seen coming"),
    (61556, "reaction", "grandma-finds-the-internet", "a beginner meeting something new and confusing"),
    (101288, "reaction", "third-world-skeptical-kid", "doubting a claim"),
    (61520, "reaction", "futurama-fry", "squinting, not sure you believe it"),
    (259237855, "reaction", "laughing-leo", "laughing at a failure or a bad take"),
    (61585, "reaction", "bad-luck-brian", "unlucky moment"),
    (80707627, "reaction", "sad-pablo-escobar", "sad, waiting alone, dramatic sadness"),
    (79132341, "reaction", "bike-fall", "clumsy failure, things falling apart"),
    (102156234, "reaction", "mocking-spongebob", "mocking someone's take"),
    (163573, "reaction", "imagination-spongebob", "daydreaming or imagining"),
    (99683372, "reaction", "sleeping-shaq", "tired or asleep on the job"),
    (77045868, "reaction", "pawn-stars-best-i-can-do", "underwhelming offer, best I can do"),
    (148909805, "reaction", "monkey-puppet", "awkward side-eye, pretending not to notice"),
    (161865971, "reaction", "marked-safe-from", "fear of a scary thing"),
    (224514655, "reaction", "anime-girl-hiding-from-terminator", "scared, hiding from a threat"),
    (67452763, "reaction", "squidward-window", "pretending to be happy"),
    (370867422, "reaction", "megamind-peeking", "sneaking a look"),
    (16464531, "reaction", "not-my-business", "nosy, watching from the side"),
    (438680, "reaction", "batman-slapping-robin", "correcting someone, stop"),
    (222403160, "reaction", "bernie-asking-again", "asking again, begging for something"),
    (142009471, "reaction", "is-this-butterfly", "confused, unsure what you're looking at"),
    (100777631, "reaction", "is-this-a-pigeon", "mistaken identity, wrong guess"),
    (27813981, "reaction", "hide-the-pain-harold", "pretending to be fine while hurting"),
    (284929871, "reaction", "they-dont-know", "mocking someone who is unaware"),
    (110163934, "reaction", "bet-hes-thinking-about-other-women", "suspicion about what someone is thinking"),
    (505705955, "reaction", "absolute-cinema", "epic, cinematic moment"),
    # choice-compare
    (181913649, "choice-compare", "drake-hotline-bling", "preferring A over B"),
    (87743020, "choice-compare", "two-buttons", "dilemma between two tempting or bad options"),
    (112126428, "choice-compare", "distracted-boyfriend", "distracted by something new while the current thing waits"),
    (93895088, "choice-compare", "expanding-brain", "escalating ideas, the galaxy-brain take"),
    (119139145, "choice-compare", "blank-nut-button", "tough decision, critical moment"),
    (309668311, "choice-compare", "two-paths", "choosing between two paths"),
    (129315248, "choice-compare", "no-yes", "contradictory reactions, yes and no"),
    (322841258, "choice-compare", "anakin-padme-four-panel", "comparing two things, contrast"),
    # tech-dev
    (61579, "tech-dev", "one-does-not-simply", "warning that something is harder than it looks"),
    (55311130, "tech-dev", "this-is-fine", "ignoring an obvious disaster while everything burns"),
    (252758727, "tech-dev", "mother-ignoring-kid-drowning", "ignoring a serious problem"),
    (129242436, "tech-dev", "change-my-mind", "hot take, opinion you want to argue"),
    (166969924, "tech-dev", "flex-tape", "temporary quick fix that holds"),
    (162372564, "tech-dev", "domino-effect", "one small change breaks everything"),
    (180190441, "tech-dev", "theyre-the-same-picture", "same thing repackaged, clickbait"),
    (533936279, "tech-dev", "bell-curve", "average vs extremes, distribution"),
    (206151308, "tech-dev", "spider-man-triple", "copy-paste duplicates"),
    (110133729, "tech-dev", "spiderman-pointing", "two things that look identical"),
    (145139900, "tech-dev", "scooby-doo-mask-reveal", "the reveal: it was the bug all along"),
    (133946291, "tech-dev", "something-of-a-scientist", "self-proclaimed expert"),
    (101716, "tech-dev", "yo-dawg", "recursion, meta, the thing inside the thing"),
    (91538330, "tech-dev", "x-x-everywhere", "the same thing everywhere, repeats"),
    (119215120, "tech-dev", "types-of-headaches", "frustrating headache, too many options"),
    (123999232, "tech-dev", "scroll-of-truth", "revealing the truth from the list"),
    # chaos-fail
    (97984, "chaos-fail", "disaster-girl", "smiling at a disaster you caused"),
    (217743513, "chaos-fail", "uno-draw-25", "rejection, making someone take a penalty"),
    (137501417, "chaos-fail", "friendship-ended", "ending a relationship with a tool"),
    (131940431, "chaos-fail", "grus-plan", "plan backfires"),
    (84341851, "chaos-fail", "evil-kermit", "hidden evil thought"),
    (195515965, "chaos-fail", "clown-applying-makeup", "self-deception, delusion"),
    (188390779, "chaos-fail", "woman-yelling-at-cat", "arguing with nonsense, going back and forth"),
    (187102311, "chaos-fail", "three-headed-dragon", "three-way conflict"),
    (101470, "chaos-fail", "ancient-aliens", "conspiracy theory"),
    (92084495, "chaos-fail", "conspiracy-wall", "connecting dots, conspiracy"),
    (131087935, "chaos-fail", "running-away-balloon", "leaving the problem behind"),
    # flexes-wins
    (("local", "gigachad.png"), "flexes-wins", "gigachad", "peak strength, the flex"),
    (("local", "success.jpg"), "flexes-wins", "success-kid", "small win, pride moment"),
    (28251713, "flexes-wins", "oprah-you-get-a", "giving everyone something"),
    (135256802, "flexes-wins", "epic-handshake", "agreement, teamwork"),
    (29562797, "flexes-wins", "im-the-captain-now", "taking charge"),
    (14371066, "flexes-wins", "yoda-wisdom", "wisdom, do or do not"),
    (3218037, "flexes-wins", "trophy-i-dont-have", "bragging about an achievement you don't have"),
    (178591752, "flexes-wins", "tuxedo-winnie-the-pooh", "dressing up, looking classy"),
    # gaming
    (247375501, "gaming", "buff-doge-vs-cheems", "contrast between a strong and a weak version"),
    (360597639, "gaming", "competition-vs-opponent", "competition, my opponent is the problem"),
    (101956210, "gaming", "whisper-and-goosebumps", "secret, sneaking up, ominous"),
    (104893621, "gaming", "grim-reaper-knocking-door", "deadline, time is up"),
    # story-mode additions
    (89370399, "tech-dev", "roll-safe-think-about-it", "smart-sounding loophole, can't be wrong if you never ship"),
    (221578498, "chaos-fail", "grant-gustin-over-grave", "grave meme: put the logo on the tombstone, RIP a product"),
    (252600902, "tech-dev", "always-has-been", "wait, it's all X? always has been"),
    (124822590, "choice-compare", "left-exit-12-off-ramp", "swerving off the sensible path for the tempting one"),
]

FETCH_DELAY = 0.2


def imgflip_index():
    req = urllib.request.Request("https://api.imgflip.com/get_memes", headers=UA)
    with urllib.request.urlopen(req, timeout=30) as r:
        data = json.load(r)
    return {int(m["id"]): m["url"] for m in data["data"]["memes"]}


def download(url, dest):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=30) as r:
        dest.write_bytes(r.read())


def main():
    urls = imgflip_index()
    rows = []
    for source, category, slug, use in MANIFEST:
        folder = KIT / category
        folder.mkdir(parents=True, exist_ok=True)
        if isinstance(source, tuple):
            _, filename = source
            src = CLANCY / filename
            dest = folder / f"{slug}{src.suffix}"
            if not dest.exists():
                shutil.copy2(src, dest)
            origin = f"local copy of `{filename}` (see CREDITS.md)"
        else:
            have = next(folder.glob(f"{slug}.*"), None)  # ids that fell off the top-100 list
            if not have and source not in urls:
                raise SystemExit(f"imgflip id {source} not in get_memes list: {slug}")
            dest = have or folder / f"{slug}{Path(urls[source]).suffix}"
            url = urls.get(source)
            if not have:
                download(url, dest)
                time.sleep(FETCH_DELAY)
            origin = f"imgflip template {source}"
        rows.append((category, dest.relative_to(KIT).as_posix(), use, origin))
        print(f"ok  {dest.relative_to(KIT)}")

    index = ["# Meme library index", "", "Pick a file by the moment it fits. Paths are relative to this folder.", ""]
    index += ["| file | use when | source |", "|---|---|---|"]
    index += [f"| `{path}` | {use} | {origin} |" for _, path, use, origin in rows]
    (KIT / "INDEX.md").write_text("\n".join(index) + "\n")

    credits = [
        "# Meme credits",
        "",
        "Blank meme templates from imgflip (i.imgflip.com, template pages imgflip.com/memetemplate/<id>).",
        "Used as commentary: transformed, shown for 1-3 s, never as full reupload.",
        "Each meme belongs to its original creator or rights holder.",
        "",
    ]
    credits += [f"- `{path}`: {origin}" for _, path, _, origin in rows]
    (KIT / "CREDITS.md").write_text("\n".join(credits) + "\n")
    print(f"\n{len(rows)} files, INDEX.md and CREDITS.md written")


if __name__ == "__main__":
    main()
