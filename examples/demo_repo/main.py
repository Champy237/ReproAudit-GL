"""Script déterministe de démonstration pour ReproAudit-GL."""

from __future__ import annotations

import random
from pathlib import Path


def main() -> None:
    random.seed(42)
    out = Path("results") / "out.txt"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("ok\n", encoding="utf-8")
    print(f"wrote {out}")


if __name__ == "__main__":
    main()
