from datetime import date
from typing import Annotated

from fastapi import APIRouter, Query

from backend.core import repository
from backend.core.dto.news import NewsDTO
from backend.routes.dependencies import ActiveSimulation, CurrentPlayer
from backend.routes.tags import ApiTag

news_router = APIRouter(prefix="/api/news", tags=[ApiTag.NEWS])
asset_news_router = APIRouter(prefix="/api/variable-income", tags=[ApiTag.NEWS])


@news_router.get(
    "",
    response_model=list[NewsDTO],
    summary="Jornal da partida",
    description="As manchetes de um mês da partida em andamento, da mais nova para a mais antiga. Só quem joga a partida.",
)
def get_news(
    simulation: ActiveSimulation,
    _player: CurrentPlayer,
    month: Annotated[
        str,
        Query(
            pattern=r"^\d{4}-(0[1-9]|1[0-2])$",
            description="O mês das manchetes, no formato AAAA-MM.",
        ),
    ],
):
    return repository.news.of_month(
        simulation.settings.id, date.fromisoformat(f"{month}-01")
    )


@asset_news_router.get(
    "/{asset}/news",
    response_model=list[NewsDTO],
    summary="Manchetes de um ativo",
    description="As manchetes da partida em andamento que citam o ativo, da mais antiga para a mais nova. O gráfico do ativo marca nelas os dias com notícia. Só quem joga a partida.",
)
def get_asset_news(simulation: ActiveSimulation, _player: CurrentPlayer, asset: str):
    return repository.news.of_ticker(simulation.settings.id, asset)
