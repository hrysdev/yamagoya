from pathlib import Path

import platformdirs
import pytest

from yamagoya_data import config


def test_data_dir_uses_env_var(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    monkeypatch.setenv("YAMAGOYA_DATA_DIR", str(tmp_path))

    assert config.data_dir() == tmp_path


def test_data_dir_defaults_to_platformdirs(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("YAMAGOYA_DATA_DIR", raising=False)

    assert config.data_dir() == platformdirs.user_data_path(config.APP_NAME)


def test_empty_env_var_falls_back_to_platformdirs(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("YAMAGOYA_DATA_DIR", "")

    assert config.data_dir() == platformdirs.user_data_path(config.APP_NAME)


def test_cloudflare_credentials_are_read_from_env(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("CLOUDFLARE_ACCOUNT_ID", "acct-123")
    monkeypatch.setenv("CLOUDFLARE_API_TOKEN", "token-xyz")

    credentials = config.load_cloudflare_credentials()

    assert credentials.account_id == "acct-123"
    assert credentials.api_token == "token-xyz"
    assert "acct-123" not in repr(credentials)
    assert "token-xyz" not in repr(credentials)


@pytest.mark.parametrize("missing", ["CLOUDFLARE_ACCOUNT_ID", "CLOUDFLARE_API_TOKEN"])
def test_missing_cloudflare_credential_stops(
    monkeypatch: pytest.MonkeyPatch, missing: str
) -> None:
    monkeypatch.setenv("CLOUDFLARE_ACCOUNT_ID", "acct-123")
    monkeypatch.setenv("CLOUDFLARE_API_TOKEN", "token-xyz")
    monkeypatch.delenv(missing)

    with pytest.raises(config.ConfigError, match=missing) as excinfo:
        config.load_cloudflare_credentials()

    assert "acct-123" not in str(excinfo.value)
    assert "token-xyz" not in str(excinfo.value)
