import os
from datetime import UTC, datetime
from typing import Literal

from fastapi import APIRouter, Depends
from pydantic import BaseModel

from backend import config
from backend.core.dto.debug_console import (
    DebugCommandRequest,
    DebugCommandResultDTO,
    DebugCommandsDTO,
)
from backend.core.enum import Permission
from backend.core.exceptions.http_exceptions import ConflictError, NotFoundError
from backend.core.metrics import metrics
from backend.core.profiling import profiler
from backend.core.runtime.user_manager import UserManager
from backend.features.debug_console import service as console
from backend.routes.dependencies import ActiveSimulation, CurrentUser
from backend.routes.dependencies.auth import requires
from backend.routes.tags import ApiTag


def require_debug() -> None:
    """Lê o flag a cada requisição (e não no import), para os testes poderem trocá-lo."""
    if not config.toml.debug.enabled:
        raise NotFoundError("O modo debug está desligado.")


debug_router = APIRouter(prefix="/api/debug", tags=[ApiTag.DEBUG])


class MetricItem(BaseModel):
    kind: Literal["http", "socket", "engine"]
    name: str
    calls: int
    total_ms: float
    mean_ms: float
    p95_ms: float
    max_ms: float


class TrafficItem(BaseModel):
    event: str
    # Taxas dos últimos `traffic_window_s` segundos
    msgs_per_s: float
    bytes_per_s: float
    # Desde o boot ou o último reset; um envio vira uma mensagem por destinatário
    sends: int
    unheard: int
    total_bytes: int
    # Sobre os últimos 1.000 envios; vazios enquanto ninguém recebeu o evento
    typical_bytes: float | None
    p95_bytes: float | None
    queue_p95_ms: float | None
    last_sent_at: datetime | None


class OverallItem(BaseModel):
    kind: Literal["http", "socket", "engine"]
    p95_ms: float


class EngineInfo(BaseModel):
    speed: float
    # Tempo que cabe em cada dia na velocidade pedida; vazio com a partida pausada
    budget_ms: float | None


class MetricsResponse(BaseModel):
    pid: int
    players: int
    engine: EngineInfo
    items: list[MetricItem]
    overall: list[OverallItem]
    traffic: list[TrafficItem]
    traffic_window_s: float


def _round(value: float | None, digits: int) -> float | None:
    return round(value, digits) if value is not None else None


@debug_router.get(
    "/metrics",
    summary="Medições de desempenho",
    description=(
        "Tempo gasto pelas requisições HTTP, pelos eventos Socket.IO recebidos e pelo "
        "motor, sobre as últimas 1.000 medições de cada item, e os eventos enviados ao "
        "navegador: a taxa recente e a contagem acumulada desde o último reset. Só com "
        "o modo debug ligado e só para o host."
    ),
    dependencies=[Depends(require_debug), Depends(requires(Permission.DEBUG))],
)
def get_metrics() -> MetricsResponse:
    snapshot = metrics.snapshot()
    speed = snapshot.engine_speed
    items = [
        MetricItem(
            kind=stat.kind,
            name=stat.name,
            calls=stat.calls,
            total_ms=round(stat.total_ms, 2),
            mean_ms=round(stat.mean_ms, 2),
            p95_ms=round(stat.p95_ms, 2),
            max_ms=round(stat.max_ms, 2),
        )
        for stat in snapshot.stats
    ]
    traffic = [
        TrafficItem(
            event=item.event,
            msgs_per_s=round(item.msgs_per_s, 2),
            bytes_per_s=round(item.bytes_per_s, 1),
            sends=item.sends,
            unheard=item.unheard,
            total_bytes=item.total_bytes,
            typical_bytes=_round(item.typical_bytes, 1),
            p95_bytes=_round(item.p95_bytes, 1),
            queue_p95_ms=_round(item.queue_p95_ms, 2),
            last_sent_at=(
                datetime.fromtimestamp(item.last_sent_at, UTC)
                if item.last_sent_at is not None
                else None
            ),
        )
        for item in snapshot.traffic
    ]
    return MetricsResponse(
        pid=os.getpid(),
        players=len(UserManager.list_active_players()),
        engine=EngineInfo(speed=speed, budget_ms=1000 / speed if speed > 0 else None),
        items=items,
        overall=[
            OverallItem(kind=kind, p95_ms=round(p95, 2))
            for kind, p95 in snapshot.overall_p95.items()
        ],
        traffic=traffic,
        traffic_window_s=round(snapshot.traffic_window_s, 1),
    )


@debug_router.post(
    "/metrics/reset",
    status_code=204,
    summary="Zerar as medições",
    description="Apaga as medições guardadas, para medir só um trecho da partida.",
    dependencies=[Depends(require_debug), Depends(requires(Permission.DEBUG))],
)
def reset_metrics() -> None:
    metrics.reset()


class RouteProfileItem(BaseModel):
    id: int
    created_at: datetime
    duration_ms: float
    # Caminho do .prof, para abrir com `pnpm profile:view <arquivo>`
    file: str


class RouteProfileGroup(BaseModel):
    route: str
    # As requisições mais lentas da rota, da mais lenta para a mais rápida
    profiles: list[RouteProfileItem]


class RouteProfilesResponse(BaseModel):
    enabled: bool
    # Da rota com a requisição mais lenta em diante
    routes: list[RouteProfileGroup]


class RouteProfilesToggle(BaseModel):
    enabled: bool


@debug_router.get(
    "/profile/routes",
    summary="Perfis das rotas",
    description=(
        "Diz se o perfil das rotas está ligado e lista, por rota da API, os perfis das "
        "3 requisições mais lentas (as rotas do modo debug ficam de fora)."
    ),
    dependencies=[Depends(require_debug), Depends(requires(Permission.DEBUG))],
)
def get_route_profiles() -> RouteProfilesResponse:
    return RouteProfilesResponse(
        enabled=profiler.routes_enabled,
        routes=[
            RouteProfileGroup(
                route=kept[0].route,
                profiles=[
                    RouteProfileItem(
                        id=entry.id,
                        created_at=entry.created_at,
                        duration_ms=round(entry.duration_ms, 2),
                        file=entry.file.as_posix(),
                    )
                    for entry in kept
                ],
            )
            for kept in profiler.route_profiles()
        ],
    )


@debug_router.put(
    "/profile/routes",
    status_code=204,
    summary="Ligar ou desligar o perfil das rotas",
    description=(
        "Ligado, as requisições às rotas da API gravam um perfil do yappi com só o que "
        "cada uma executou, na pasta `profiles/`; cada rota guarda as 3 mais lentas. "
        "Enquanto ligado, o servidor fica mais lento."
    ),
    dependencies=[Depends(require_debug), Depends(requires(Permission.DEBUG))],
)
def set_route_profiles(payload: RouteProfilesToggle) -> None:
    profiler.set_routes_enabled(payload.enabled)


class EngineProfileStatus(BaseModel):
    recording: bool


class EngineProfileSaved(BaseModel):
    # Caminho do .prof, para abrir com `pnpm profile:view <arquivo>`; vazio quando
    # nenhum dia rodou durante a gravação
    file: str | None


@debug_router.get(
    "/profile/engine",
    summary="Estado da gravação do perfil do motor",
    description="Diz se o perfil do motor está sendo gravado agora.",
    dependencies=[Depends(require_debug), Depends(requires(Permission.DEBUG))],
)
def get_engine_profile() -> EngineProfileStatus:
    return EngineProfileStatus(recording=profiler.engine_recording)


@debug_router.post(
    "/profile/engine/start",
    status_code=204,
    summary="Começar a gravar o perfil do motor",
    description=(
        "Liga o yappi para a thread do motor: ele conta o tempo de cada função do dia "
        "até a gravação parar, sem as rotas nem o event loop."
    ),
    dependencies=[Depends(require_debug), Depends(requires(Permission.DEBUG))],
)
def start_engine_profile() -> None:
    if not profiler.start_engine():
        raise ConflictError("O perfil do motor já está sendo gravado.")


@debug_router.post(
    "/profile/engine/stop",
    summary="Parar e gravar o perfil do motor",
    description=(
        "Para a gravação e grava o arquivo `.prof` na pasta `profiles/`. Sem arquivo "
        "quando nenhum dia rodou durante a gravação (a partida pausada)."
    ),
    dependencies=[Depends(require_debug), Depends(requires(Permission.DEBUG))],
)
def stop_engine_profile() -> EngineProfileSaved:
    if not profiler.engine_recording:
        raise ConflictError("O perfil do motor não está sendo gravado.")
    path = profiler.stop_engine()
    return EngineProfileSaved(file=path.as_posix() if path else None)


@debug_router.get(
    "/commands",
    summary="Comandos do console",
    description=(
        "O catálogo dos comandos do console do modo debug, com as escolhas atuais de "
        "cada argumento (jogadores, ativos, títulos em oferta, imprevistos, partidos). "
        "Só com o modo debug ligado e só para o host."
    ),
    dependencies=[Depends(require_debug), Depends(requires(Permission.DEBUG))],
)
def get_debug_commands(
    simulation: ActiveSimulation,
    user: CurrentUser,
) -> DebugCommandsDTO:
    return console.catalog(simulation, user)


@debug_router.post(
    "/command",
    summary="Rodar um comando do console",
    description=(
        "Interpreta a linha (`add_cash murilo 10000`) e executa o comando na partida "
        "em andamento, sob o lock dela. Devolve a mensagem do comando; a recusa volta "
        "como erro em português. Só com o modo debug ligado e só para o host."
    ),
    dependencies=[Depends(require_debug), Depends(requires(Permission.DEBUG))],
)
def run_debug_command(
    payload: DebugCommandRequest,
    simulation: ActiveSimulation,
    user: CurrentUser,
) -> DebugCommandResultDTO:
    return console.run(simulation, payload.line, user)
