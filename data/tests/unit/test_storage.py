import re
from datetime import datetime, timedelta, timezone
from pathlib import Path
from textwrap import dedent

import pytest

from yamagoya_data import storage
from yamagoya_data.models import (
    Candidate,
    Facility,
    FacilityType,
    FacilityTypeCode,
    Fetch,
    FetchResult,
    ImportedPage,
    OfficialSite,
    Position,
    SourceTermsCheck,
    TermsCheck,
)

JST = timezone(timedelta(hours=9))
AT = datetime(2027, 4, 5, 9, 0, tzinfo=JST)


def write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(dedent(text), encoding="utf-8")


FACILITY_YAML = """\
- facility_id: hut-0001
  type: {code: staffed_hut, url: "https://hut.example.jp/", retrieved_at: "2027-04-05T09:00:00+09:00"}
  official_site: {url: "https://hut.example.jp/", confirmed_at: "2027-04-05T09:00:00+09:00"}
  terms_check: {usable: true, basis: "利用規約に禁止の記載なし", checked_at: "2027-04-05T09:00:00+09:00"}
  permanently_closed: null
"""


def test_reads_facility_records(tmp_path: Path) -> None:
    write(tmp_path / "records/facilities.yaml", FACILITY_YAML)

    facilities = storage.load_facilities(tmp_path)

    assert facilities == [
        Facility(
            facility_id="hut-0001",
            type=FacilityType(
                code=FacilityTypeCode.STAFFED_HUT,
                url="https://hut.example.jp/",
                retrieved_at=AT,
            ),
            official_site=OfficialSite(url="https://hut.example.jp/", confirmed_at=AT),
            terms_check=TermsCheck(
                usable=True, basis="利用規約に禁止の記載なし", checked_at=AT
            ),
            permanently_closed=None,
        )
    ]


def test_missing_record_file_is_empty(tmp_path: Path) -> None:
    assert storage.load_facilities(tmp_path) == []
    assert storage.load_candidates(tmp_path) == []
    assert storage.load_source_terms_checks(tmp_path) == []


def test_candidates_round_trip(tmp_path: Path) -> None:
    candidates = [
        Candidate(
            candidate_id="cand-0001",
            name="雲取山荘",
            prefecture="東京都",
            url="https://list.example.jp/huts.html",
            retrieved_at=AT,
            official_site_url="https://hut.example.jp/",
            mountain_area="奥多摩",
            position=Position(lat=35.85, lon=138.94),
            imported_page=ImportedPage(sha256="ab" * 32),
        ),
        Candidate(
            candidate_id="cand-0002",
            name="避難小屋",
            url="https://list.example.jp/huts.html",
            retrieved_at=AT,
        ),
    ]

    storage.save_candidates(tmp_path, candidates)

    assert storage.load_candidates(tmp_path) == candidates
    text = (tmp_path / "records/candidates.yaml").read_text(encoding="utf-8")
    assert "雲取山荘" in text


def test_reads_source_terms_checks(tmp_path: Path) -> None:
    write(
        tmp_path / "records/source_terms_checks.yaml",
        """\
        - site: "https://www.env.go.jp"
          terms: "公共データ利用規約（第1.0版）"
          basis: "法で認められた場合の例外を残している"
          usable: true
          checked_at: "2027-04-05T09:00:00+09:00"
        """,
    )

    assert storage.load_source_terms_checks(tmp_path) == [
        SourceTermsCheck(
            site="https://www.env.go.jp",
            terms="公共データ利用規約（第1.0版）",
            basis="法で認められた場合の例外を残している",
            usable=True,
            checked_at=AT,
        )
    ]


@pytest.mark.parametrize("missing", ["terms_check", "type", "official_site"])
def test_facility_missing_required_field_stops(tmp_path: Path, missing: str) -> None:
    lines = [
        line
        for line in FACILITY_YAML.splitlines()
        if not line.strip().startswith(missing)
    ]
    write(tmp_path / "records/facilities.yaml", "\n".join(lines) + "\n")

    with pytest.raises(storage.RecordError, match=missing):
        storage.load_facilities(tmp_path)


def test_unknown_field_stops(tmp_path: Path) -> None:
    misspelled = FACILITY_YAML.replace("permanently_closed", "permanantly_closed")
    write(tmp_path / "records/facilities.yaml", misspelled)

    with pytest.raises(storage.RecordError, match="permanantly_closed"):
        storage.load_facilities(tmp_path)


def test_candidate_missing_name_stops(tmp_path: Path) -> None:
    write(
        tmp_path / "records/candidates.yaml",
        """\
        - candidate_id: cand-0001
          url: "https://list.example.jp/huts.html"
          retrieved_at: "2027-04-05T09:00:00+09:00"
        """,
    )

    with pytest.raises(storage.RecordError, match="name"):
        storage.load_candidates(tmp_path)


def test_duplicate_official_site_stops(tmp_path: Path) -> None:
    second = FACILITY_YAML.replace("hut-0001", "hut-0002")
    write(tmp_path / "records/facilities.yaml", FACILITY_YAML + second)

    with pytest.raises(storage.RecordError, match=re.escape("https://hut.example.jp/")):
        storage.load_facilities(tmp_path)


def test_duplicate_facility_id_stops(tmp_path: Path) -> None:
    second = FACILITY_YAML.replace(
        "https://hut.example.jp/", "https://other.example.jp/"
    )
    write(tmp_path / "records/facilities.yaml", FACILITY_YAML + second)

    with pytest.raises(storage.RecordError, match="hut-0001"):
        storage.load_facilities(tmp_path)


def test_duplicate_yaml_key_stops(tmp_path: Path) -> None:
    write(
        tmp_path / "records/facilities.yaml",
        FACILITY_YAML
        + '  terms_check: {usable: false, basis: "転載禁止", checked_at: "2027-04-05T09:00:00+09:00"}\n',
    )

    with pytest.raises(storage.RecordError, match="terms_check"):
        storage.load_facilities(tmp_path)


def test_yaml_merge_key_is_not_a_duplicate(tmp_path: Path) -> None:
    write(
        tmp_path / "records/source_terms_checks.yaml",
        """\
        - &base {site: "a.example.jp", terms: "https://a.example.jp/terms", basis: "禁止の記載なし", usable: true, checked_at: "2027-04-05T09:00:00+09:00"}
        - <<: *base
          site: "b.example.jp"
        """,
    )

    assert [check.site for check in storage.load_source_terms_checks(tmp_path)] == [
        "a.example.jp",
        "b.example.jp",
    ]


def test_empty_string_stops(tmp_path: Path) -> None:
    write(
        tmp_path / "records/facilities.yaml",
        FACILITY_YAML.replace('basis: "利用規約に禁止の記載なし"', 'basis: ""'),
    )

    with pytest.raises(storage.RecordError, match="basis"):
        storage.load_facilities(tmp_path)


def test_naive_datetime_is_rejected(tmp_path: Path) -> None:
    naive = FACILITY_YAML.replace(
        'confirmed_at: "2027-04-05T09:00:00+09:00"',
        'confirmed_at: "2027-04-05T09:00:00"',
    )
    write(tmp_path / "records/facilities.yaml", naive)

    with pytest.raises(storage.RecordError, match="confirmed_at"):
        storage.load_facilities(tmp_path)


def test_fetch_records_round_trip_as_json_lines(tmp_path: Path) -> None:
    run = storage.run_dir(tmp_path, "20270405T090000+0900")
    fetches = [
        Fetch(
            fetch_id="fetch-0001",
            facility_id="hut-0001",
            url="https://hut.example.jp/",
            fetched_at=AT,
            result=FetchResult.SUCCESS,
            final_url="https://hut.example.jp/index.html",
            raw_path="raw/fetch-0001.html",
        ),
        Fetch(
            fetch_id="fetch-0002",
            facility_id="hut-0001",
            url="https://hut.example.jp/private/",
            fetched_at=AT,
            result=FetchResult.SKIPPED_ROBOTS,
        ),
    ]

    for fetch in fetches:
        storage.append_jsonl(storage.fetches_path(run), fetch)

    assert storage.read_jsonl(storage.fetches_path(run), Fetch) == fetches
    assert len(storage.fetches_path(run).read_text(encoding="utf-8").splitlines()) == 2


def test_json_lines_keep_line_separator_characters_in_values(tmp_path: Path) -> None:
    path = tmp_path / "runs/b/fetches.jsonl"
    fetch = Fetch(
        fetch_id="fetch-0001",
        facility_id="hut-0001",
        url="https://hut.example.jp/a\u2028b\u0085c",
        fetched_at=AT,
        result=FetchResult.FAILURE,
    )

    storage.append_jsonl(path, fetch)

    assert storage.read_jsonl(path, Fetch) == [fetch]


def test_json_lines_missing_required_field_stops(tmp_path: Path) -> None:
    path = tmp_path / "runs/b/fetches.jsonl"
    write(path, '{"fetch_id": "fetch-0001", "facility_id": "hut-0001"}\n')

    with pytest.raises(storage.RecordError, match="url"):
        storage.read_jsonl(path, Fetch)


def test_successful_fetch_without_body_stops(tmp_path: Path) -> None:
    path = tmp_path / "runs/b/fetches.jsonl"
    write(
        path,
        '{"fetch_id": "fetch-0001", "facility_id": "hut-0001", "url": "https://hut.example.jp/",'
        ' "fetched_at": "2027-04-05T09:00:00+09:00", "result": "success"}\n',
    )

    with pytest.raises(storage.RecordError, match="raw_path"):
        storage.read_jsonl(path, Fetch)


def test_write_raw_writes_under_raw_dir(tmp_path: Path) -> None:
    run = storage.run_dir(tmp_path, "b")

    path = storage.write_raw(run, "fetch-0001", "pdf", b"%PDF-1.7 ...")

    assert path == run / "raw" / "fetch-0001.pdf"
    assert path.read_bytes() == b"%PDF-1.7 ..."
