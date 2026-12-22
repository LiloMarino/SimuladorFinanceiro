from datetime import date
from typing import Annotated

from fastapi import APIRouter, Depends, Query

from backend.core.dto.statement import (
    StatementFacetsDTO,
    StatementPageDTO,
    StatementSummaryDTO,
)
from backend.core.enum import CashflowEventType, StatementDirection
from backend.core.repository.statement import StatementFilter
from backend.routes.dependencies import ActiveSimulation, ClientID
from backend.routes.tags import ApiTag

statement_router = APIRouter(prefix="/api/statement", tags=[ApiTag.STATEMENT])


def statement_filter(
    start_date: Annotated[
        date | None, Query(description="Primeiro dia do período, inclusive.")
    ] = None,
    end_date: Annotated[
        date | None, Query(description="Último dia do período, inclusive.")
    ] = None,
    direction: Annotated[
        StatementDirection,
        Query(description="Só o que entrou, só o que saiu, ou tudo."),
    ] = StatementDirection.ALL,
    types: Annotated[
        list[CashflowEventType] | None,
        Query(description="Os tipos de lançamento mostrados; vazio mostra todos."),
    ] = None,
    tickers: Annotated[
        list[str] | None,
        Query(description="Os ativos mostrados; vazio mostra todos."),
    ] = None,
    without_asset: Annotated[
        bool, Query(description="Inclui os lançamentos sem ativo.")
    ] = False,
) -> StatementFilter:
    return StatementFilter(
        start=start_date,
        end=end_date,
        direction=direction,
        types=types or [],
        tickers=tickers or [],
        without_asset=without_asset,
    )


StatementFilterQuery = Annotated[StatementFilter, Depends(statement_filter)]


@statement_router.get(
    "",
    response_model=StatementPageDTO,
    summary="Extrato de caixa",
    description="Uma página dos lançamentos que mexeram no caixa pessoal do jogador, do mais novo ao mais antigo, com o caixa depois de cada um. O saldo conta todos os lançamentos da carteira, e o filtro só escolhe quais linhas aparecem. Paginado por `offset` e `limit`; a primeira página devolve `as_of_id`, o corte que as seguintes mandam de volta para ler o extrato do mesmo momento. A conta de gestora não entra.",
)
def get_statement(
    client_id: ClientID,
    simulation: ActiveSimulation,
    chosen: StatementFilterQuery,
    offset: Annotated[int, Query(ge=0)] = 0,
    limit: Annotated[int, Query(ge=1, le=200)] = 50,
    as_of_id: Annotated[int | None, Query(ge=0)] = None,
):
    return simulation.get_statement_page(client_id, chosen, offset, limit, as_of_id)


@statement_router.get(
    "/summary",
    response_model=StatementSummaryDTO,
    summary="Resumo do extrato",
    description="Quanto os lançamentos filtrados puseram e tiraram do caixa, a variação e quantos são, contra o total da carteira.",
)
def get_statement_summary(
    client_id: ClientID,
    simulation: ActiveSimulation,
    chosen: StatementFilterQuery,
):
    return simulation.get_statement_summary(client_id, chosen)


@statement_router.get(
    "/facets",
    response_model=StatementFacetsDTO,
    summary="Contagens dos filtros do extrato",
    description="Quantos lançamentos cada tipo e cada ativo têm na carteira, quantos não têm ativo e o primeiro e o último dia do extrato.",
)
def get_statement_facets(client_id: ClientID, simulation: ActiveSimulation):
    return simulation.get_statement_facets(client_id)
