from datetime import date

from backend.core.dto.base import BaseDTO


class BaseEventDTO(BaseDTO):
    """Base para qualquer evento da partida."""

    simulation_id: int
    event_date: date


class PortfolioEventDTO(BaseEventDTO):
    """Evento financeiro: pertence ao jogador da partida."""

    player_id: int
