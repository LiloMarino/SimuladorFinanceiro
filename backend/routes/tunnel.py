from fastapi import APIRouter, Depends, status

from backend.core.dto.tunnel_status import TunnelStatusDTO
from backend.core.enum import Permission
from backend.features.tunnel.tunnel_manager import TunnelManager
from backend.routes.dependencies.auth import requires
from backend.routes.tags import ApiTag

tunnel_router = APIRouter(prefix="/api/tunnel", tags=[ApiTag.PUBLIC_LINK])


@tunnel_router.post(
    "/start",
    response_model=TunnelStatusDTO,
    summary="Iniciar túnel",
    description="Inicia o túnel de rede para exposição da API (apenas o host pode executar).",
    dependencies=[Depends(requires(Permission.OPEN_TUNNEL))],
)
async def start_tunnel():
    """
    Inicia o túnel de rede.
    """
    status = await TunnelManager.start_tunnel()
    return status


@tunnel_router.post(
    "/stop",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Parar túnel",
    description="Encerra o túnel de rede (apenas o host pode executar).",
    dependencies=[Depends(requires(Permission.OPEN_TUNNEL))],
)
async def stop_tunnel():
    """
    Encerra o túnel de rede.
    """
    await TunnelManager.stop_tunnel()


@tunnel_router.get(
    "/status",
    response_model=TunnelStatusDTO,
    summary="Obter status do túnel",
    description="Retorna o status atual do túnel (ativo/inativo, URL, provider configurado).",
)
def get_tunnel_status():
    """
    Retorna o status atual do túnel.
    """
    status = TunnelManager.get_status()
    return status
