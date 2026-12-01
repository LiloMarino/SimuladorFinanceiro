"""O texto que recusa o jogador sai da mesma constante que a regra confere."""

from __future__ import annotations

from backend.core.dto.government import PARTY_ABBR_PATTERN
from backend.features.government.government_book import (
    PARTY_ABBR_MESSAGE,
    SELIC_STEP_MESSAGE,
    STATE_TICKER_MESSAGE,
)
from backend.features.state_companies.book import TICKER_PATTERN


def test_the_selic_step_message_says_the_step() -> None:
    assert SELIC_STEP_MESSAGE == "A SELIC anda em passos de 0,25 ponto."


def test_the_party_abbr_message_matches_the_pattern() -> None:
    assert PARTY_ABBR_MESSAGE == "A sigla tem de 2 a 8 letras."
    assert PARTY_ABBR_PATTERN.pattern == "^[A-ZÀ-Ý]{2,8}$"
    assert PARTY_ABBR_PATTERN.match("PT")
    assert PARTY_ABBR_PATTERN.match("ABCDEFGH")
    assert not PARTY_ABBR_PATTERN.match("A")
    assert not PARTY_ABBR_PATTERN.match("ABCDEFGHI")


def test_the_state_ticker_message_matches_the_pattern() -> None:
    assert (
        STATE_TICKER_MESSAGE == "O código da ação tem 4 letras e 1 número, como PNOV3."
    )
    assert TICKER_PATTERN.fullmatch("PNOV3")
    assert not TICKER_PATTERN.fullmatch("PNOV")
    assert not TICKER_PATTERN.fullmatch("PNOV33")
