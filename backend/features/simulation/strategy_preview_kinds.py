"""
As prévias das estratégias: o sinal num ativo e o ranking ou a alocação sobre a carteira. No
sinal o assunto é a estratégia e o ativo, com um assunto à parte para a configuração salva; na
visão é a estratégia, e a conta que opera vai no pedido.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from backend.core.dto.player import PlayerDTO
from backend.core.dto.strategy import SignalDTO, StrategyViewDTO
from backend.features.realtime.schemas import (
    StrategySignalPreviewEventDTO,
    StrategyViewPreviewEventDTO,
)
from backend.features.simulation.preview_feed import (
    PreviewKind,
    PreviewRequest,
    Reads,
)

if TYPE_CHECKING:
    from backend.features.simulation.simulation import Simulation


def signal_subject(key: str, ticker: str, saved: bool) -> str:
    """O gráfico pede o sinal do rascunho ao lado do salvo: cada um tem o seu pedido."""
    subject = f"{key}/{ticker}"
    return f"{subject}/saved" if saved else subject


def _view(
    sim: Simulation, player: PlayerDTO, request: PreviewRequest
) -> StrategyViewDTO:
    key, params = request.params
    if request.account is None:
        return sim.get_strategy_view(player, key, params)
    # A rota da gestora confere a cada recálculo quem ainda opera a carteira
    return sim.get_fund_strategy_view(player, request.account, key, params)


STRATEGY_SIGNAL = PreviewKind[SignalDTO](
    "strategy_signal_preview",
    lambda sim, player, r: sim.get_strategy_signal(*r.params),
    lambda r, preview, refused: StrategySignalPreviewEventDTO(
        params=r.params[1], preview=preview, refused=refused
    ),
    reads=Reads.DAY,
)

# A carteira e o caixa da conta, a dívida e a oferta de crédito dela (a alavancagem da
# alocação), e os títulos e as cotas que os bancos, as empresas e as gestoras põem no mercado
STRATEGY_VIEW = PreviewKind[StrategyViewDTO](
    "strategy_view_preview",
    _view,
    lambda r, preview, refused: StrategyViewPreviewEventDTO(
        account=r.account, params=r.params[1], preview=preview, refused=refused
    ),
    reads=Reads.VENTURES | Reads.DAY | Reads.ACCOUNT_CASH | Reads.CREDIT,
)
