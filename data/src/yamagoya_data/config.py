"""環境変数と作業データの置き場所（contracts/cli.md の環境変数）。"""

import os
from dataclasses import dataclass, field
from pathlib import Path

import platformdirs

from yamagoya_data import StopError

APP_NAME = "yamagoya-data"
DATA_DIR_ENV = "YAMAGOYA_DATA_DIR"
ACCOUNT_ID_ENV = "CLOUDFLARE_ACCOUNT_ID"
API_TOKEN_ENV = "CLOUDFLARE_API_TOKEN"


class ConfigError(StopError):
    """環境変数が足りない。"""


def data_dir() -> Path:
    """作業データの置き場所。`YAMAGOYA_DATA_DIR` がなければ platformdirs の置き場所。"""
    if value := os.environ.get(DATA_DIR_ENV):
        return Path(value)
    return platformdirs.user_data_path(APP_NAME)


@dataclass(frozen=True)
class CloudflareCredentials:
    """Workers AI の認証情報。値は repr にも出さない。"""

    account_id: str = field(repr=False)
    api_token: str = field(repr=False)


def load_cloudflare_credentials() -> CloudflareCredentials:
    """環境変数から Workers AI の認証情報を読む。足りなければ変数の名前だけを示して止まる。"""
    account_id = os.environ.get(ACCOUNT_ID_ENV, "")
    api_token = os.environ.get(API_TOKEN_ENV, "")
    missing = [
        name
        for name, value in ((ACCOUNT_ID_ENV, account_id), (API_TOKEN_ENV, api_token))
        if not value
    ]
    if missing:
        raise ConfigError(f"環境変数 {'、'.join(missing)} を設定してください")
    return CloudflareCredentials(account_id=account_id, api_token=api_token)
