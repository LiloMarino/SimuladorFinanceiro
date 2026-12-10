from backend.core.dto.base import BaseDTO
from backend.core.dto.user import UserDTO


class SessionDTO(BaseDTO):
    authenticated: bool
    user: UserDTO | None
    # Há partida em andamento e o usuário ainda não joga nela: escolhe a cor em /api/simulation/join
    pending_join: bool = False
    # O jogador da conta na partida em andamento: é o id que a partida usa para dizer
    # quem é quem; nulo sem partida ou antes de a conta entrar nela
    player_id: int | None = None
