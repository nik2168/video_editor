"""Multi-account bookkeeping in yt.py against temp .env / accounts files (no network)."""
import tempfile
from pathlib import Path

import yt

tmp = Path(tempfile.mkdtemp())
yt.ENV, yt.ACCOUNTS = tmp / ".env", tmp / "acc.json"
yt.set_env("GOOGLE_REFRESH_TOKEN", "tokA")
yt._save_accounts({"A": {"title": "Code Nik", "thumb": None, "refresh": "tokA"},
                   "B": {"title": "Rushborn", "thumb": None, "refresh": "tokB"}})

yt.switch("B")
assert yt.read_env()["GOOGLE_REFRESH_TOKEN"] == "tokB"
try:
    yt.switch("nope")
    raise AssertionError("unknown channel should fail")
except yt.YTError:
    pass
yt.disconnect()  # signs out B only, A becomes active
assert list(yt.accounts()) == ["A"] and yt.read_env()["GOOGLE_REFRESH_TOKEN"] == "tokA"
yt.disconnect()
assert yt.accounts() == {} and "GOOGLE_REFRESH_TOKEN" not in yt.read_env()
print("ok")
