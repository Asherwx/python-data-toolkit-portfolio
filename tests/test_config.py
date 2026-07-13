from pathlib import Path

import pytest

from data_toolkit.config import Settings


def test_settings_create_output_directory(tmp_path: Path) -> None:
    settings = Settings(output_dir=tmp_path / "exports")
    assert settings.output_dir.exists()


def test_settings_reject_excessive_page_limit(tmp_path: Path) -> None:
    with pytest.raises(ValueError, match="max_pages"):
        Settings(output_dir=tmp_path, max_pages=101)


def test_settings_allow_only_http_practice_targets(tmp_path: Path) -> None:
    settings = Settings(
        output_dir=tmp_path,
        allowed_hosts=("quotes.toscrape.com", "localhost"),
    )
    assert settings.is_allowed_url("https://quotes.toscrape.com/page/1/")
    assert not settings.is_allowed_url("file:///etc/passwd")
    assert not settings.is_allowed_url("http://127.0.0.1/admin")
