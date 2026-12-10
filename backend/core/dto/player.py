from uuid import UUID

from backend.core.dto.base import BaseDTO


class PlayerDTO(BaseDTO):
    """Quem joga a partida: o jogador da pessoa ou do bot, identificado pelo id de `players`."""

    id: int
    # A conta por trás do jogador: o que segue na conta (conquistas, ajustes) se lê por ela
    user_id: int
    client_id: UUID
    nickname: str
    # Jogador sem pessoa por trás
    is_bot: bool = False
