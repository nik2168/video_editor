"""Mark clone, one take per line (no re-rolls). Reuses narrator() from time-freeze/build/voice-long.py."""
import importlib.util
from pathlib import Path
P = Path(__file__).resolve().parents[1]; R = P.parents[3]
s = importlib.util.spec_from_file_location("vl", R / "src/hyperframes/videos/time-freeze/build/voice-long.py"); v = importlib.util.module_from_spec(s); s.loader.exec_module(v)
v.SCRIPT = R / "videos/giant-light-growth-trial/script.txt"
v.PARTS = P / "work/parts"; v.SEEDS = v.PARTS / "seeds.json"; v.BASE_SEED = 7700
v.range = lambda n: range(1) if n == 4 else range(n)   # one try per line, whatever the length
v.narrator(set())
