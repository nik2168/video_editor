"""Checks for clone.py invariants.  uv run src/tools/voice/test_clone.py"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import clone

# mlx-audio clamps the cloning path to max(repetition_penalty, 1.5), so shipping anything
# lower would be a lie: measured bit-identical output at 1.05, 1.2 and 1.5
assert clone.QWEN_P["repetition_penalty"] >= 1.5

# a reference must survive prep unchanged in level: no gain stage, measured to cost
# speaker similarity rather than earn any
src = Path(clone.__file__).read_text()
assert "alimiter" not in src and "volume=" not in src

print("ok")
