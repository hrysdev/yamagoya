"""記録と原文の読み書き（contracts/cli.md の記録のパス）。"""

from collections import Counter
from collections.abc import Iterable
from pathlib import Path

import yaml
from pydantic import BaseModel, ValidationError

from yamagoya_data import StopError
from yamagoya_data.models import Candidate, Facility, SourceTermsCheck

SOURCE_TERMS_CHECKS = Path("records/source_terms_checks.yaml")
CANDIDATES = Path("records/candidates.yaml")
FACILITIES = Path("records/facilities.yaml")


class RecordError(StopError):
    """記録が読めないか、規則に合わない。"""


def read_records[M: BaseModel](path: Path, model: type[M]) -> list[M]:
    """人が書く YAML の記録の配列を読む。ファイルがなければ空。"""
    if not path.exists():
        return []
    try:
        data = yaml.safe_load(path.read_text(encoding="utf-8"))
    except yaml.YAMLError as error:
        raise RecordError(f"{path} を YAML として読めません: {error}") from error
    if data is None:
        return []
    if not isinstance(data, list):
        raise RecordError(f"{path}: 記録の配列ではありません")
    records = []
    for number, item in enumerate(data, 1):
        try:
            records.append(model.model_validate(item))
        except ValidationError as error:
            raise RecordError(f"{path} の {number} 件目: {error}") from None
    return records


def write_records(path: Path, records: Iterable[BaseModel]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    data = [record.model_dump(mode="json") for record in records]
    path.write_text(
        yaml.safe_dump(data, allow_unicode=True, sort_keys=False), encoding="utf-8"
    )


def load_source_terms_checks(data_dir: Path) -> list[SourceTermsCheck]:
    return read_records(data_dir / SOURCE_TERMS_CHECKS, SourceTermsCheck)


def load_candidates(data_dir: Path) -> list[Candidate]:
    return read_records(data_dir / CANDIDATES, Candidate)


def save_candidates(data_dir: Path, candidates: Iterable[Candidate]) -> None:
    write_records(data_dir / CANDIDATES, candidates)


def load_facilities(data_dir: Path) -> list[Facility]:
    """施設の記録を読む。公式サイトの URL が同じ施設の記録が2つあれば止まる。"""
    path = data_dir / FACILITIES
    facilities = read_records(path, Facility)
    counts = Counter(facility.official_site.url for facility in facilities)
    if duplicated := sorted(url for url, count in counts.items() if count > 1):
        raise RecordError(
            f"{path}: 公式サイトの URL が同じ施設の記録があります: {', '.join(duplicated)}"
        )
    return facilities


def run_dir(data_dir: Path, batch_id: str) -> Path:
    return data_dir / "runs" / batch_id


def fetches_path(run: Path) -> Path:
    return run / "fetches.jsonl"


def append_jsonl(path: Path, record: BaseModel) -> None:
    """機械が書く記録を1行1記録で書き足す。"""
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as file:
        file.write(record.model_dump_json() + "\n")


def read_jsonl[M: BaseModel](path: Path, model: type[M]) -> list[M]:
    if not path.exists():
        return []
    records = []
    # splitlines は U+2028 なども行の区切りにするので、引用の中で行が割れる。\n だけで分ける。
    lines = path.read_text(encoding="utf-8").split("\n")
    for number, line in enumerate(lines, 1):
        if line.strip():
            try:
                records.append(model.model_validate_json(line))
            except ValidationError as error:
                raise RecordError(f"{path} の {number} 行目: {error}") from None
    return records


def write_raw(run: Path, fetch_id: str, extension: str, content: bytes) -> Path:
    """取得した原文を `raw/<取得 ID>.<拡張子>` に書く。"""
    path = run / "raw" / f"{fetch_id}.{extension}"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(content)
    return path
