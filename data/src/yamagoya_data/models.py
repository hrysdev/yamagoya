"""記録の型（data-model.md の「キーとコード」）。"""

from enum import StrEnum
from typing import Self

from pydantic import AwareDatetime, BaseModel, ConfigDict, Field, model_validator


class Record(BaseModel):
    """記録の共通の設定。

    知らない項目は止める。人が書く YAML の綴り違い（`permanantly_closed` など）を黙って
    捨てると、廃業などの記録が効かなくなる。値がないことは null で表すので、空の文字列も
    欠けた項目として止める。
    """

    model_config = ConfigDict(frozen=True, extra="forbid", str_min_length=1)


class FacilityTypeCode(StrEnum):
    STAFFED_HUT = "staffed_hut"
    EMERGENCY_SHELTER = "emergency_shelter"


class FetchResult(StrEnum):
    SUCCESS = "success"
    FAILURE = "failure"
    SKIPPED_ROBOTS = "skipped_robots"
    OUT_OF_SCOPE = "out_of_scope"


class Source(Record):
    """出典。URL と取得した日時。"""

    url: str
    retrieved_at: AwareDatetime


class SourceTermsCheck(Record):
    """公式サイト以外の出典のサイトごとの規約の確認。"""

    site: str
    terms: str
    basis: str
    usable: bool
    checked_at: AwareDatetime


class Position(Record):
    """10進の度の緯度・経度。"""

    lat: float
    lon: float


class ImportedPage(Record):
    sha256: str


class Candidate(Record):
    """一覧で見つけた施設。出典は `url` と `retrieved_at`。"""

    candidate_id: str = Field(pattern=r"^cand-\d{4,}$")
    name: str
    prefecture: str | None = None
    url: str
    retrieved_at: AwareDatetime
    official_site_url: str | None = None
    mountain_area: str | None = None
    position: Position | None = None
    imported_page: ImportedPage | None = None


class FacilityType(Record):
    code: FacilityTypeCode
    url: str
    retrieved_at: AwareDatetime


class OfficialSite(Record):
    url: str
    confirmed_at: AwareDatetime


class TermsCheck(Record):
    usable: bool
    basis: str
    checked_at: AwareDatetime


class Facility(Record):
    """公式サイトごとに人が書く施設。"""

    facility_id: str = Field(pattern=r"^hut-\d{4,}$")
    type: FacilityType
    official_site: OfficialSite
    terms_check: TermsCheck
    permanently_closed: Source | None = None


class Fetch(Record):
    """取得の記録。"""

    fetch_id: str
    facility_id: str
    url: str
    fetched_at: AwareDatetime
    result: FetchResult
    final_url: str | None = None
    raw_path: str | None = None

    @model_validator(mode="after")
    def _success_has_body(self) -> Self:
        present = {self.final_url is not None, self.raw_path is not None}
        if present != {self.result is FetchResult.SUCCESS}:
            raise ValueError(
                "final_url と raw_path は、成功した取得だけが持ち、必ず持つ"
            )
        return self
