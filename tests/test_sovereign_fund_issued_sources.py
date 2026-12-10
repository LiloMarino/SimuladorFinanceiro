"""O teto de 20% vale para a ação importada (número de papéis do perfil) e para a estatal fundada na partida."""

# As fixtures do livro vêm dos módulos dos testes dele e entram como parâmetro de cada teste
# ruff: noqa: F401, F811

from __future__ import annotations

from decimal import Decimal

import pytest

from backend.core import repository
from backend.core.dto.stock import StockDTO
from backend.core.dto.ticker_profile import TickerProfileDTO
from backend.core.enum import AssetClass, StateCompanyOrigin
from backend.core.exceptions.http_exceptions import ConflictError
from tests.test_government_book import (
    book,
    engine,
    govern,
    headlines,
    market,
    notices,
    office,
    stored,
)
from tests.test_government_state_orders import company, new_state_book
from tests.test_sovereign_fund_routes import _order, _simulation
from tests.test_state_company_measures import match, no_frozen_portfolio

D = Decimal
IMPORTED_SHARES = 5000
FOUNDED_SHARES = 3000


def _no_marks(monkeypatch: pytest.MonkeyPatch) -> None:
    """VALE3 só tem o perfil da base; a estatal fundada vem da própria partida."""
    monkeypatch.setattr(
        repository.stock,
        "get_by_ticker",
        lambda ticker, _simulation_id=None: StockDTO(
            id=1, ticker=ticker, name=ticker, asset_class=AssetClass.STOCK
        ),
    )
    monkeypatch.setattr(
        repository.stock,
        "get_by_id",
        lambda _stock_id: StockDTO(
            id=1, ticker="X", name="X", asset_class=AssetClass.STOCK
        ),
    )
    monkeypatch.setattr(repository.state_company, "get_mark", lambda _ticker: None)
    monkeypatch.setattr(
        repository.stock,
        "get_ticker_profile",
        lambda ticker: TickerProfileDTO(
            ticker=ticker,
            name=None,
            quote_type=None,
            sector=None,
            industry=None,
            shares_outstanding=IMPORTED_SHARES,
        ),
    )


@pytest.mark.parametrize(
    ("ticker", "issued"), [("VALE3", IMPORTED_SHARES), ("NOVA3", FOUNDED_SHARES)]
)
def test_the_fund_buys_imported_and_founded_companies_up_to_twenty_percent(
    ticker: str,
    issued: int,
    engine,
    office,
    headlines,
    stored,
    notices,
    captured_events,
    market,
    match,
    monkeypatch: pytest.MonkeyPatch,
):
    _no_marks(monkeypatch)
    founded = company("NOVA3", None).model_copy(
        update={"origin": StateCompanyOrigin.FOUNDED, "shares": FOUNDED_SHARES}
    )
    state_book = new_state_book(engine, office, headlines, [founded])
    govern(state_book, engine)
    fund = state_book.sovereign_fund().client_id
    simulation = _simulation(state_book, engine)
    ceiling = issued // 5

    simulation._ensure_sovereign_order(_order(fund, ceiling, ticker))
    with pytest.raises(ConflictError, match="não passa de 20%"):
        simulation._ensure_sovereign_order(_order(fund, ceiling + 1, ticker))
