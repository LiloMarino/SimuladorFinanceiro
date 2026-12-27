"""O escopo de uma busca de ação: o catálogo real, ou o catálogo com o que uma partida criou."""

from sqlalchemy import ColumnElement, or_, select
from sqlalchemy.orm import Session

from backend.core.enum import VENTURE_ASSET_CLASSES
from backend.core.models.models import Stock
from backend.core.repository.series_version import reading_version


def catalog_only() -> ColumnElement[bool]:
    """Só o catálogo real: a ação criada numa partida não aparece."""
    return Stock.simulation_id.is_(None)


def outside_ventures() -> ColumnElement[bool]:
    """Os ativos com série de preço do mercado: o papel das entidades de jogador fica fora."""
    return Stock.asset_class.not_in([c.value for c in VENTURE_ASSET_CLASSES])


def visible_in(simulation_id: int) -> ColumnElement[bool]:
    """O catálogo real e as ações criadas na partida; as de outra partida ficam de fora."""
    return or_(Stock.simulation_id.is_(None), Stock.simulation_id == simulation_id)


def visible_to(simulation_id: int | None) -> ColumnElement[bool]:
    """O escopo da partida pedida, senão o da ativa, senão só o catálogo."""
    reading = reading_version(simulation_id)
    return catalog_only() if reading is None else visible_in(reading)


def stock_ids(
    session: Session, wanted: set[tuple[int, str]]
) -> dict[tuple[int, str], int]:
    """
    O id do ativo de cada (partida, ticker), numa consulta só: o que a partida criou, senão o do
    catálogo. Código que não é ativo da partida nem do catálogo fica fora do resultado.
    """
    if not wanted:
        return {}
    simulations = {simulation_id for simulation_id, _ in wanted}
    tickers = {ticker for _, ticker in wanted}
    found = session.execute(
        select(Stock.simulation_id, Stock.ticker, Stock.id).where(
            Stock.ticker.in_(tickers),
            or_(Stock.simulation_id.is_(None), Stock.simulation_id.in_(simulations)),
        )
    ).all()
    # O ativo do catálogo vale para todas as partidas do lote; o criado, só para a dele, e
    # entra por último para prevalecer
    ids: dict[tuple[int, str], int] = {}
    for owner, ticker, stock_id in sorted(found, key=lambda row: row[0] is not None):
        for simulation_id in simulations if owner is None else (owner,):
            ids[simulation_id, ticker] = stock_id
    return ids
