import random
from pathlib import Path

random.seed(42)

# portable relative path
out = Path("results") / "out.txt"
out.parent.mkdir(exist_ok=True)
out.write_text("ok\n", encoding="utf-8")
