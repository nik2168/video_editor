# python3 src/tools/youtube-upload/test_routing.py -> both kit formats parse, channels + IG accounts route right
import tempfile
from pathlib import Path

import yt

tmp = Path(tempfile.mkdtemp())
(tmp / "a.txt").write_text("CHANNEL: Tropical Nik\n\n==== TITLE ====\n1. Jet Out of Fuel   <- RECOMMENDED\n\n"
                           "==== TAGS ====\naviation, plane\n\n==== INSTAGRAM / FACEBOOK CAPTION ====\nCap line\n")
(tmp / "b.txt").write_text("TITLE\nGrave to Pyramid 😳\n\nDESCRIPTION\nLine one.\n\nTAGS (topic first)\npyramid, egypt\n")
(tmp / "c.txt").write_text("CHANNEL: Otis (@otisnik)\nTITLE (Shorts, 38 chars):\nNo cut and paste?\n\nTAGS: mac, macos\n")
a, b, c = (yt.parse_kit(tmp / f"{n}.txt") for n in "abc")
assert yt.kit_titles(a["TITLE"]) == ["Jet Out of Fuel"] and a["INSTAGRAM / FACEBOOK CAPTION"] == "Cap line", a
assert yt.kit_titles(b["TITLE"]) == ["Grave to Pyramid 😳"] and yt.split_tags(b["TAGS"]) == ["pyramid", "egypt"], b
assert c["TITLE"] == "No cut and paste?" and yt.split_tags(c["TAGS"]) == ["mac", "macos"], c

assert yt.default_channel("Tropical Nik", True) == "cosmic"   # pre-split true-story kits
assert yt.default_channel("", True) == "tropical"             # Yoin kits
assert yt.default_channel("", False) == "code"                # long-form
assert yt.default_channel("Cosmic Nik", True) == "cosmic"
assert yt.default_channel("Otis (@otisnik)", True) is None

yt.ENV, yt.ACCOUNTS = tmp / ".env", tmp / "acc.json"
yt.set_env("GOOGLE_REFRESH_TOKEN", "tokT")
yt._save_accounts({"T": {"title": "Tropical Nik", "thumb": None, "refresh": "tokT"},
                   "C": {"title": "Cosmic Nik", "thumb": None, "refresh": "tokC"}})
assert yt.use_channel("cosmic")["id"] == "C" and yt.read_env()["GOOGLE_REFRESH_TOKEN"] == "tokC"
try:
    yt.use_channel("code")
    raise AssertionError("a channel that isn't signed in should fail")
except yt.YTError:
    pass
assert yt.kit_category("Shorts · not made for kids · altered/synthetic box unticked · category Entertainment") == "24"
assert yt.kit_category("YouTube Shorts · Education · English · general audience") == "27"
assert yt.kit_category("- Category: Education.") == "27" and yt.kit_category("nothing") is None
import meta  # noqa: E402  records: videos/<slug>/config/<platform>.json for every platform
yt.VIDEOS = tmp
(tmp / "s").mkdir()
yt.write_record("s", {"url": "u"})
meta.write_record("s", "instagram", {"state": "scheduled", "publishAt": "2000-01-01T00:00:00Z"})
assert yt.record_of("s") == {"url": "u"} and (tmp / "s/config/youtube.json").exists()
assert meta.record_of("s", "instagram")["state"] == "scheduled" and meta.due() == [("s", False)]
print("ok")
