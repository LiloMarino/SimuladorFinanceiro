from decimal import Decimal
from uuid import UUID

from backend.core.dto.base import BaseDTO
from backend.core.enum import PlayerKind


class PlayerDTO(BaseDTO):
    """Quem joga a partida: o jogador da pessoa ou do bot, identificado pelo id de `players`."""

    id: int
    # A conta por trás da pessoa: o que segue na conta (conquistas, ajustes) se lê por ela; o bot não tem
    user_id: int | None
    client_id: UUID
    nickname: str
    kind: PlayerKind = PlayerKind.HUMAN


class RoomPlayerDTO(BaseDTO):
    """Quem ocupa uma vaga da sala: a pessoa (com conta) ou o bot (só na memória até a largada)."""

    client_id: UUID
    nickname: str
    kind: PlayerKind
    user_id: int | None


class BotSeatDTO(BaseDTO):
    """O bot da sala que vira jogador na largada: a vaga que ele ocupa e o capital com que entra."""

    client_id: UUID
    nickname: str
    color: str
    team: int | None = None
    starting_cash: Decimal
