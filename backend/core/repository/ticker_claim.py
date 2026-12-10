"""A ação criada numa partida: a cota de uma gestora ou a ação de uma estatal fundada."""

from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.core.dto.stock import StockDTO
from backend.core.enum import (
    AssetClass,
    AssetOrigin,
    Currency,
)
from backend.core.models.models import Stock
from backend.core.repository.stock_scope import catalog_only, visible_in


def letters_taken(
    session: Session,
    ticker: str,
    asset_class: AssetClass,
    simulation_id: int | None = None,
) -> bool:
    """Se as quatro letras do ticker já são de outro ativo (PETR11 conflita com PETR4).

    Contam o catálogo e a partida; sem partida (a sala ainda aberta), só o catálogo. A
    cota convive com as de outras gestoras da partida.
    """
    scope = catalog_only() if simulation_id is None else visible_in(simulation_id)
    taken = select(Stock.id).where(
        Stock.ticker.startswith(ticker[:4], autoescape=True), scope
    )
    if asset_class is AssetClass.FUND:
        taken = taken.where(Stock.asset_class != AssetClass.FUND.value)
    return session.execute(taken.limit(1)).first() is not None


def claim_stock(
    session: Session,
    ticker: str,
    name: str,
    asset_class: AssetClass,
    simulation_id: int,
) -> StockDTO | None:
    """A linha de `stock` do ativo criado na partida; None quando as letras são de outro ativo.

    Cada partida cria a própria linha, com o nome que ela escolheu.
    """
    if letters_taken(session, ticker, asset_class, simulation_id):
        return None
    stock = Stock(
        ticker=ticker,
        name=name,
        asset_class=asset_class.value,
        currency=Currency.BRL.value,
        origin=AssetOrigin.DOMESTIC.value,
        simulation_id=simulation_id,
    )
    session.add(stock)
    session.flush()
    return StockDTO.from_model(stock)
