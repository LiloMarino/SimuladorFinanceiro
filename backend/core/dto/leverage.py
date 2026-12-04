from backend.core.dto.base import BaseDTO


class ShareLendingDTO(BaseDTO):
    """A chave "Emprestar minhas ações": as ações do jogador rendem aluguel a quem vende a descoberto."""

    enabled: bool
