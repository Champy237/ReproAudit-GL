from pathlib import Path

from main import main


def test_main_writes_ok(tmp_path, monkeypatch) -> None:
    monkeypatch.chdir(tmp_path)
    main()
    assert (Path("results") / "out.txt").read_text(encoding="utf-8") == "ok\n"
