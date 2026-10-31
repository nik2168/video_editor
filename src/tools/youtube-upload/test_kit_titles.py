# python3 src/tools/youtube-upload/test_kit_titles.py -> kit notes never leak into the title list
import yt

assert yt.kit_titles(
    "1. PHP is dead? This bug says otherwise...   + thumbnail-1-offline (98)  <- recommended\n"
    "(title.py notes)\n"
    "Is Computer Science Dead in 2027?   <- LIVE\n"
    "A + B stays"
) == ["PHP is dead? This bug says otherwise...", "Is Computer Science Dead in 2027?", "A + B stays"]
print("ok")
