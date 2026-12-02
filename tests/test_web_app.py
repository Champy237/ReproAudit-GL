from pathlib import Path

import pytest
from reproaudit.web_app import _parse_request, _validate_target


def test_validate_local_directory(tmp_path: Path) -> None:
    repo = tmp_path / "repo"
    repo.mkdir()

    assert _validate_target(str(repo)) == str(repo.resolve())


def test_validate_zip_archive(tmp_path: Path) -> None:
    archive = tmp_path / "project.zip"
    archive.write_bytes(b"zip placeholder")

    assert _validate_target(str(archive)) == str(archive.resolve())


@pytest.mark.parametrize(
    "url",
    [
        "https://github.com/pypa/sampleproject",
        "https://github.com/pypa/sampleproject.git",
    ],
)
def test_validate_github_https_url(url: str) -> None:
    assert _validate_target(url) == url


@pytest.mark.parametrize(
    "url",
    [
        "http://github.com/pypa/sampleproject",
        "https://github.com.evil.test/pypa/sampleproject",
        "https://gitlab.com/group/project",
        "https://user@github.com/pypa/sampleproject",
    ],
)
def test_reject_unsupported_remote_url(url: str) -> None:
    with pytest.raises(ValueError):
        _validate_target(url)


def test_parse_request_requires_explicit_boolean(tmp_path: Path) -> None:
    repo = tmp_path / "repo"
    repo.mkdir()

    assert _parse_request({"target": str(repo), "skip_sandbox": True}) == (
        str(repo.resolve()),
        True,
    )
    with pytest.raises(ValueError, match="booléen"):
        _parse_request({"target": str(repo), "skip_sandbox": "true"})
