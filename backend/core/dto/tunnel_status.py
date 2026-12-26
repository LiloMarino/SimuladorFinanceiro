from typing import Literal

from backend.core.dto.base import BaseDTO

InternetLinkState = Literal["off", "downloading", "connecting", "online", "failed"]


class TunnelStatusDTO(BaseDTO):
    lan_url: str | None
    internet_state: InternetLinkState
    internet_url: str | None
    download_percent: int | None
    error: str | None
