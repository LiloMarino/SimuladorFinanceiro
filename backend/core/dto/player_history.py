from decimal import Decimal

from pydantic import model_validator

from backend.core.daily_stats import DailyStats
from backend.core.dto.base import BaseDTO
from backend.core.dto.patrimonial_history import PatrimonialHistoryDTO


class PlayerHistoryDTO(BaseDTO):
    player_nickname: str
    color: str
    simulation_id: int
    simulation_name: str
    # Índice da equipe (1 a 10); nulo fora do modo em equipes
    team: int | None = None
    is_bot: bool = False
    starting_cash: Decimal
    # Patrimônio-alvo da simulação, para a fração da meta no ranking
    goal_net_worth: Decimal
    history: list[PatrimonialHistoryDTO]
    # O estado diário da nota no último dia do histórico
    stats: DailyStats

    @model_validator(mode="after")
    def _stats_follow_history(self) -> "PlayerHistoryDTO":
        if self.history and self.stats.day != self.history[-1].snapshot_date:
            raise ValueError("stats precisa ser do último dia do history")
        return self
