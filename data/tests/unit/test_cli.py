import pytest
import typer

from yamagoya_data import StopError
from yamagoya_data.cli import EXIT_STOPPED, stop_on_error


def test_stop_error_exits_with_one_and_reason_on_stderr(
    capsys: pytest.CaptureFixture[str],
) -> None:
    with pytest.raises(typer.Exit) as excinfo, stop_on_error():
        raise StopError("記録が足りません")

    assert excinfo.value.exit_code == EXIT_STOPPED == 1
    captured = capsys.readouterr()
    assert captured.err == "記録が足りません\n"
    assert captured.out == ""
