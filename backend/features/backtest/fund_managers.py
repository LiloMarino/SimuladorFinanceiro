"""Os gestores bots da rodada de medição com expansões: cada um funda uma gestora com o caixa inteiro e a opera com um preset do catálogo."""

from dataclasses import dataclass
from decimal import Decimal

from backend.core.dto.fund import FundContributionRequest, FundFoundRequest
from backend.core.dto.player import PlayerDTO
from backend.features.simulation.simulation import Simulation
from backend.features.strategy.presets import PRESETS, StrategyPreset


@dataclass(frozen=True)
class FundManager:
    """Um gestor bot: o apelido, a gestora que ele funda e a chave do preset que a opera."""

    nickname: str
    fund_name: str
    ticker: str
    preset_key: str


# Do mais arriscado ao mais conservador. O ticker usa letras de nenhum ativo do catálogo.
FUND_MANAGERS: tuple[FundManager, ...] = (
    FundManager("Gestor Agressivo", "Gestora Agressiva", "XQAG11", "rsi.best"),
    FundManager(
        "Gestor Moderado",
        "Gestora Moderada",
        "XQMD11",
        "moving_average_cross.default",
    ),
    FundManager(
        "Gestor Conservador",
        "Gestora Conservadora",
        "XQCS11",
        "target_rebalance.permanent_portfolio",
    ),
)


def preset_of(manager: FundManager) -> StrategyPreset:
    """O preset do catálogo que opera a gestora do gestor."""
    return next(p for p in PRESETS if p.key == manager.preset_key)


def open_funds(sim: Simulation, players: list[PlayerDTO]) -> None:
    """
    Cada gestor, no primeiro pregão, funda a gestora (taxas zero), integraliza o caixa
    inteiro, abre a oferta pública de tantas cotas quanto ele tem (a metade da gestora
    fica à venda para os investidores) e liga a estratégia do preset na carteira dela.
    """
    for player, manager in zip(players, FUND_MANAGERS, strict=True):
        fund = sim.found_fund(
            player,
            FundFoundRequest(
                name=manager.fund_name,
                ticker=manager.ticker,
                management_fee=Decimal(0),
                performance_fee=Decimal(0),
            ),
        )
        held = sim.contribute_to_fund(
            player,
            fund.id,
            FundContributionRequest(cash=sim.get_cash(player.client_id)),
        ).quotas
        sim.open_fund_offer(player, fund.id, int(held))
        preset = preset_of(manager)
        sim.set_fund_strategy(
            player, fund.id, preset.strategy_key.value, dict(preset.params)
        )
