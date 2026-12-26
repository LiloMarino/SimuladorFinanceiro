from fastapi import APIRouter, Depends, status

from backend.core.dto.tunnel_status import TunnelStatusDTO
from backend.core.enum import Permission
from backend.features.tunnel.tunnel_manager import tunnel_manager
from backend.routes.dependencies.auth import requires
from backend.routes.tags import ApiTag

tunnel_router = APIRouter(prefix="/api/tunnel", tags=[ApiTag.PUBLIC_LINK])


@tunnel_router.post(
    "/start",
    response_model=TunnelStatusDTO,
    summary="Gerar o link pela internet",
    description=(
        "Começa a gerar o link pela internet e responde na hora (apenas o host). O "
        "andamento chega por `tunnel_status_update`."
    ),
    dependencies=[Depends(requires(Permission.OPEN_TUNNEL))],
)
async def start_tunnel():
    return tunnel_manager.start()


@tunnel_router.post(
    "/stop",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Desligar o link pela internet",
    description="Desliga o link pela internet ou cancela a geração (apenas o host).",
    dependencies=[Depends(requires(Permission.OPEN_TUNNEL))],
)
async def stop_tunnel():
    await tunnel_manager.stop()


@tunnel_router.get(
    "/status",
    response_model=TunnelStatusDTO,
    summary="Convites da sala",
    description="O endereço na rede local e o estado do link pela internet.",
)
async def get_tunnel_status():
    return tunnel_manager.status()
