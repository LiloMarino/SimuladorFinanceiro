from dataclasses import dataclass
from typing import Annotated
from uuid import UUID

from fastapi import Depends, Request
from fastapi.security import APIKeyCookie

from backend.core.dto.player import PlayerDTO
from backend.core.dto.user import UserDTO
from backend.core.enum import Permission, Role
from backend.core.exceptions import SessionNotInitializedError
from backend.core.exceptions.http_exceptions import ForbiddenError, NotFoundError
from backend.core.permissions import ROLE_PERMISSIONS
from backend.core.runtime.user_manager import UserManager

client_id_cookie = APIKeyCookie(
    name="client_id",
    auto_error=False,
)

# Como o uvicorn descreve quem pede do próprio computador. Atrás de um proxy local ele põe
# no lugar o endereço do X-Forwarded-For, e o visitante de fora chega com o endereço dele
LOCAL_HOSTS = {"127.0.0.1", "::1"}


def is_local_request(request: Request) -> bool:
    return request.client is not None and request.client.host in LOCAL_HOSTS


def parse_client_id(cookie: str | None) -> UUID | None:
    """O client_id que o cookie traz; nulo sem cookie ou com um valor que não é um UUID."""
    try:
        return UUID(cookie) if cookie else None
    except ValueError:
        return None


def get_client_id(
    cookie: Annotated[str | None, Depends(client_id_cookie)],
) -> UUID:
    client_id = parse_client_id(cookie)
    if client_id is None:
        raise SessionNotInitializedError()
    return client_id


def get_current_user(
    client_id: Annotated[UUID, Depends(get_client_id)],
):
    user = UserManager.get_user(client_id)
    if user is None:
        raise NotFoundError("Usuário não encontrado.")
    return user


def get_current_player(
    client_id: Annotated[UUID, Depends(get_client_id)],
) -> PlayerDTO:
    """O jogador da conta na partida em andamento; quem não joga nela não opera a partida."""
    player = UserManager.get_player(client_id)
    if player is None:
        raise NotFoundError("Você não joga esta partida.")
    return player


@dataclass(frozen=True)
class PermissionCheck:
    """
    Dependência da rota que pede uma permissão: `Depends(requires(Permission.X))`.
    Duas com a mesma permissão são iguais, inclusive como chave de override nos testes.
    """

    permission: Permission

    def __call__(self, user: Annotated[UserDTO, Depends(get_current_user)]) -> None:
        if UserManager.can(user, self.permission):
            return
        if self.permission in ROLE_PERMISSIONS[Role.MODERATOR]:
            raise ForbiddenError(
                "Apenas o host ou um jogador promovido pode executar essa ação."
            )
        raise ForbiddenError("Apenas o host pode executar essa ação.")


requires = PermissionCheck
