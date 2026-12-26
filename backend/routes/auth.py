import uuid

from fastapi import APIRouter, Request, Response, status
from pydantic import BaseModel, Field

from backend import config
from backend.core import repository
from backend.core.dto.base import NAME_MAX_LENGTH
from backend.core.dto.session import SessionDTO
from backend.core.dto.user import UserDTO
from backend.core.exceptions.http_exceptions import (
    ConflictError,
    ForbiddenError,
    NotFoundError,
)
from backend.core.runtime.user_manager import UserManager
from backend.routes.dependencies import ClientID
from backend.routes.dependencies.auth import is_local_request
from backend.routes.tags import ApiTag

auth_router = APIRouter(prefix="/api", tags=[ApiTag.PLAYER])


class UserRegisterRequest(BaseModel):
    # "#" separa jogador e simulação nos rótulos da comparação ("Nick#Simulação")
    nickname: str = Field(min_length=1, max_length=NAME_MAX_LENGTH, pattern=r"^[^#]+$")


class UserClaimRequest(BaseModel):
    nickname: str


def _keep_host_local(nickname: str, request: Request) -> None:
    """O apelido do host dá o controle do jogo: só o próprio computador entra com ele."""
    if nickname == config.toml.host.nickname and not is_local_request(request):
        raise ForbiddenError(
            "Esse é o apelido do host: só dá para entrar com ele no computador que "
            f"roda o jogo, abrindo http://localhost:{config.toml.server.port} nele."
        )


@auth_router.post(
    "/session/init",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Inicializa a sessão",
    description="Garante que o cliente possua um client_id persistido no cookie. Se já existir, retorna o existente. Se não existir, cria um novo e salva no cookie.",
)
def session_init(request: Request):
    """
    Inicializa a sessão do cliente com um client_id único.
    """
    client_id = request.cookies.get("client_id")

    if client_id:
        return

    response = Response(status_code=status.HTTP_204_NO_CONTENT)

    response.set_cookie(
        key="client_id",
        value=str(uuid.uuid4()),
        httponly=True,
        samesite="lax",
    )

    return response


@auth_router.get(
    "/session/me",
    response_model=SessionDTO,
    summary="Obter dados da sessão",
    description="Retorna as informações da sessão atual do cliente autenticado.",
)
def session_me(client_id: ClientID):
    """
    Retorna os dados da sessão atual.
    """
    user_dto = UserManager.player_auth(client_id)
    player = UserManager.get_player(client_id)

    session_dto = SessionDTO(
        authenticated=user_dto is not None,
        user=user_dto,
        pending_join=user_dto is not None and UserManager.is_pending_join(user_dto),
        player_id=player.id if player is not None else None,
    )

    return session_dto


@auth_router.post(
    "/session/logout",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Logout do cliente",
    description="Encerra a sessão removendo a presença do cliente e invalidando o cookie de autenticação.",
)
def session_logout(client_id: ClientID):
    """
    Encerra a sessão do cliente.
    """
    UserManager.player_logout(client_id)
    response = Response(status_code=status.HTTP_204_NO_CONTENT)
    response.delete_cookie(
        key="client_id",
        httponly=True,
        samesite="lax",
    )
    return response


@auth_router.post(
    "/user/register",
    response_model=UserDTO,
    summary="Registrar novo usuário",
    description="Cria um novo usuário com o nickname fornecido para o client_id atual. Com a partida em andamento, o depósito inicial só vem ao entrar nela. O apelido do host só é aceito no computador que roda o jogo (403 de fora).",
)
def user_register(payload: UserRegisterRequest, client_id: ClientID, request: Request):
    """
    Registra um novo usuário.
    """
    nickname = payload.nickname
    _keep_host_local(nickname, request)

    # Verificar se já existe usuário com esse nickname
    existing_user = repository.user.get_by_nickname(nickname)
    if existing_user or UserManager.has_room_name(nickname):
        raise ConflictError("Esse nickname já está em uso.")

    return repository.user.create_user(client_id, nickname)


@auth_router.post(
    "/user/claim",
    response_model=UserDTO,
    summary="Recuperar usuário existente",
    description="Permite recuperar um usuário existente pelo nickname após limpar o navegador ou trocar de dispositivo. A conta do host só se recupera no computador que roda o jogo (403 de fora).",
)
def user_claim(payload: UserClaimRequest, client_id: ClientID, request: Request):
    """
    Recupera um usuário existente pelo nickname.
    """
    nickname = payload.nickname
    _keep_host_local(nickname, request)

    # Verificar se nickname existe
    existing_user = repository.user.get_by_nickname(nickname)
    if not existing_user:
        raise NotFoundError("Não existe conta com esse nickname.")

    # A troca de dono da conta recusa quem está conectado e leva a sala junto
    return UserManager.claim(existing_user, client_id)


@auth_router.delete(
    "/user",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Deletar usuário",
    description="Remove permanentemente o usuário atual e todos os dados relacionados (em cascata).",
)
def user_delete(client_id: ClientID):
    """
    Deleta o usuário atual permanentemente.
    """
    user = UserManager.get_user(client_id)
    if not user:
        raise NotFoundError("Usuário não encontrado.")
    UserManager.player_logout(client_id)

    # Deleta usuário do banco de dados
    repository.user.delete_user(user.id)
    UserManager.forget_role(user.id)
    # A linha do jogador some junto da conta: a partida em andamento refaz os participantes
    UserManager.refresh_match_participants()

    response = Response(status_code=status.HTTP_204_NO_CONTENT)
    response.delete_cookie(
        key="client_id",
        httponly=True,
        samesite="lax",
    )
    return response
