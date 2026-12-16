"""As medalhas de um cenário: o maior degrau que o jogador cumpriu no fim da partida."""

from decimal import Decimal

from backend.core.daily_stats import DailyStats
from backend.core.dto.scenario import MedalConditionDTO, MedalTierDTO
from backend.core.enum import MedalConditionKind, MedalTier


def condition_met(
    condition: MedalConditionDTO, networth: Decimal, stats: DailyStats
) -> bool:
    """
    Uma condição no último dia: o patrimônio final, a cota contra o CDI acumulado no
    mesmo período e a maior queda da cota desde o pico.
    """
    match condition.kind:
        case MedalConditionKind.NETWORTH_ABOVE:
            return condition.value is not None and networth > condition.value
        case MedalConditionKind.BEATS_CDI:
            return stats.returns > 0 and stats.quota > stats.cdi_growth
        case MedalConditionKind.MAX_DRAWDOWN_BELOW:
            return condition.value is not None and stats.max_drawdown <= condition.value


def best_medal(
    medals: list[MedalTierDTO], networth: Decimal, stats: DailyStats
) -> MedalTier | None:
    """O maior degrau com todas as condições cumpridas; None sem nenhum."""
    reached = None
    for medal in medals:
        if all(condition_met(c, networth, stats) for c in medal.conditions):
            reached = medal.tier
    return reached
