"""コマンド `yamagoya-data`（contracts/cli.md）。

終了コードは、0 が成功、1 が処理を止めた（理由を標準エラーに出す）、2 が引数の誤り。
引数の誤りは Typer（Click）が終了コード2で扱う。
"""

from collections.abc import Generator
from contextlib import contextmanager

import typer

from yamagoya_data import StopError

EXIT_STOPPED = 1

app = typer.Typer(
    no_args_is_help=True,
    # 予期しない例外の表示に、ローカル変数（認証情報を含みうる）を出さない。
    pretty_exceptions_show_locals=False,
)


@app.callback()
def main() -> None:
    """関東の山小屋データセットを作る。"""


@contextmanager
def stop_on_error() -> Generator[None]:
    """処理を止める理由を標準エラーに出し、終了コード1で終える。"""
    try:
        yield
    except StopError as error:
        typer.echo(str(error), err=True)
        raise typer.Exit(code=EXIT_STOPPED) from None
