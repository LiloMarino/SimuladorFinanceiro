from datetime import UTC, datetime
from typing import Annotated

from fastapi import APIRouter, Depends, File, Form, Query, UploadFile, status
from pydantic import AfterValidator, BaseModel, Field

from backend.core import repository
from backend.core.dto.generated_future import (
    BatchImportItemDTO,
    FutureParamsDTO,
    FuturePreviewDTO,
    FuturePreviewRequest,
    GeneratedFutureDTO,
    ImportResultDTO,
    ReplacedGeneratedDTO,
)
from backend.core.dto.import_settings import ImportSettingsDTO
from backend.core.dto.price_correction import PriceCorrectionResultDTO
from backend.core.dto.sector import SectorDTO, StockSegmentDTO, StockSuggestionDTO
from backend.core.dto.series_coverage import SeriesCoverageDTO
from backend.core.dto.state_company import StateOwnedStockDTO, StateOwnedStockRequest
from backend.core.dto.ticker_profile import TickerSuggestionDTO
from backend.core.enum import AssetClass, AssetOrigin, IndicatorSeries, Permission
from backend.core.exceptions.http_exceptions import (
    BadGatewayError,
    ConflictError,
    NotFoundError,
)
from backend.features.import_data.announcement import announce_import_change
from backend.features.import_data.coverage import get_series_coverage
from backend.features.import_data.future import (
    cancel_recording,
    get_future,
    preview,
    record,
)
from backend.features.import_data.importer_service import (
    bare_ticker,
    correct_stored_prices,
    fetch_profile,
    no_session_message,
    refresh_profile,
    search_tickers,
    suggest_stock,
    update_from_csv,
    update_from_yfinance,
    update_from_yfinance_batch,
)
from backend.features.import_data.indicators import (
    refresh_indicators,
    refresh_series,
)
from backend.routes.dependencies.auth import get_current_user, requires
from backend.routes.dependencies.simulation import require_no_active_simulation
from backend.routes.tags import ApiTag

import_router = APIRouter(
    prefix="/api/import-assets",
    tags=[ApiTag.DATA_CENTER],
    dependencies=[Depends(get_current_user), Depends(require_no_active_simulation)],
)


@import_router.get(
    "/coverage",
    response_model=list[SeriesCoverageDTO],
    summary="Cobertura das séries",
    description="Retorna cada série da base (indicadores e ações) com o início, o fim do dado real e o fim do dado gerado.",
)
def get_coverage():
    return get_series_coverage()


def fetch_failed(series: list[IndicatorSeries]) -> BadGatewayError:
    return BadGatewayError(
        f"Não foi possível buscar {', '.join(s.value for s in series)}. "
        "O que já estava no banco foi mantido."
    )


@import_router.post(
    "/indicators",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Atualizar todos os indicadores",
    description="Busca CDI, Selic, IPCA, PTAX e o Focus no Banco Central e o Ibovespa no yfinance, a partir do último valor guardado.",
    dependencies=[Depends(requires(Permission.IMPORT_DATA))],
)
def refresh_all_indicators():
    # Série que falhou não desfaz as que já chegaram: o aviso sai de qualquer jeito
    try:
        failed = refresh_indicators(force=True)
    finally:
        announce_import_change()
    if failed:
        raise fetch_failed(failed)


@import_router.post(
    "/indicators/{series}",
    response_model=ReplacedGeneratedDTO | None,
    summary="Atualizar um indicador",
    description="Busca um indicador a partir do último valor real guardado e devolve os dias gerados que o real que chegou ocupou.",
    dependencies=[Depends(requires(Permission.IMPORT_DATA))],
)
def refresh_one_indicator(series: IndicatorSeries):
    result = refresh_series(series, datetime.now(UTC))
    if not result.succeeded:
        raise fetch_failed([series])
    announce_import_change()
    return result.replaced


class AssetClassRequest(BaseModel):
    asset_class: AssetClass


@import_router.put(
    "/stocks/{ticker}/asset-class",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Alterar a classe de um ativo",
    description="Define se o ativo é ação, FII, ETF ou BDR, o que decide a alíquota e a isenção do IR na venda.",
    dependencies=[Depends(requires(Permission.IMPORT_DATA))],
)
def update_asset_class(ticker: str, request: AssetClassRequest):
    if repository.stock.set_asset_class(ticker, request.asset_class) is None:
        raise NotFoundError(f"Ativo '{ticker}' não encontrado.")
    announce_import_change()


class AssetOriginRequest(BaseModel):
    origin: AssetOrigin


@import_router.put(
    "/stocks/{ticker}/origin",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Alterar a origem de um ativo",
    description="Define se o ativo é nacional ou internacional: o internacional anda com o dólar da partida, o nacional com a bolsa daqui.",
    dependencies=[Depends(requires(Permission.IMPORT_DATA))],
)
def update_asset_origin(ticker: str, request: AssetOriginRequest):
    if repository.stock.set_origin(ticker, request.origin) is None:
        raise NotFoundError(f"Ativo '{ticker}' não encontrado.")
    announce_import_change()


class StockSegmentRequest(BaseModel):
    sector: str = Field(min_length=1)
    segment: str = Field(min_length=1)


@import_router.put(
    "/stocks/{ticker}/segment",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Classificar um ativo por setor e segmento",
    description="Põe o ativo no setor e segmento informados, criando-os pelo nome quando ainda não existem.",
    dependencies=[Depends(requires(Permission.IMPORT_DATA))],
)
def update_segment(ticker: str, request: StockSegmentRequest):
    segment = StockSegmentDTO(
        sector=request.sector.strip(), segment=request.segment.strip()
    )
    if repository.stock.classify(ticker, segment) is None:
        raise NotFoundError(f"Ativo '{ticker}' não encontrado.")
    announce_import_change()


@import_router.delete(
    "/stocks/{ticker}/segment",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Remover a classificação de um ativo",
    description="Tira o ativo do setor e do segmento; ele passa a aparecer como sem setor.",
    dependencies=[Depends(requires(Permission.IMPORT_DATA))],
)
def delete_segment(ticker: str):
    if repository.stock.classify(ticker, None) is None:
        raise NotFoundError(f"Ativo '{ticker}' não encontrado.")
    announce_import_change()


@import_router.delete(
    "/stocks/{ticker}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Apagar um ativo",
    description="Apaga o ativo com o histórico de preços, o perfil e a classificação. A exclusão só é bloqueada pelo ativo citado em uma partida salva, por ordem, desenho, recomendação ou manchete.",
    dependencies=[Depends(requires(Permission.IMPORT_DATA))],
)
def delete_stock(ticker: str):
    if repository.stock.get_by_ticker(ticker) is None:
        raise NotFoundError(f"Ativo '{ticker}' não encontrado.")
    matches = repository.stock.count_simulations_trading(ticker)
    if matches:
        plural = "partida salva" if matches == 1 else "partidas salvas"
        raise ConflictError(
            f"O ativo {ticker} aparece em {matches} {plural}. Apague essas partidas no lobby antes."
        )
    repository.stock.delete(ticker)
    announce_import_change()


@import_router.get(
    "/sectors",
    response_model=list[SectorDTO],
    summary="Setores e segmentos",
    description="Retorna os setores em uso, cada um com os seus segmentos, para sugerir na classificação.",
)
def get_sectors():
    return repository.stock.get_sectors()


def str_to_bool(value: str | bool | None) -> bool:
    if isinstance(value, bool):
        return value
    if isinstance(value, str):
        return value.lower() in ("true", "1", "yes", "on")
    return False


# O código chega ao serviço como a base o guarda: `PETR4.SA` digitado vira `PETR4`
ImportedTicker = Annotated[str, AfterValidator(bare_ticker)]


class ImportYFinanceRequest(BaseModel):
    ticker: ImportedTicker
    overwrite: bool = False


def imported_series(ticker: str) -> SeriesCoverageDTO:
    """A série como ficou na base depois da importação; sem pregão nenhum, a fonte não tinha dado."""
    series = next((s for s in get_series_coverage() if s.key == ticker), None)
    if series is None or series.start is None:
        raise NotFoundError(no_session_message(ticker))
    return series


@import_router.post(
    "/yfinance",
    response_model=ImportResultDTO,
    summary="Importar dados de yfinance",
    description="Importa dados de ativos do yfinance para um ticker especificado e devolve a série como ficou na base e os dias gerados que o real ocupou.",
    dependencies=[Depends(requires(Permission.IMPORT_DATA))],
)
def import_assets_json(request: ImportYFinanceRequest):
    """
    Importa dados de ativos do yfinance.
    """
    replaced = update_from_yfinance(request.ticker, request.overwrite)
    result = ImportResultDTO(
        coverage=imported_series(request.ticker), replaced=replaced
    )
    announce_import_change()
    return result


class ImportYFinanceBatchRequest(BaseModel):
    tickers: list[ImportedTicker]
    overwrite: bool = False


@import_router.post(
    "/yfinance/batch",
    response_model=list[BatchImportItemDTO],
    summary="Importar dados de múltiplos ativos via yfinance",
    description="Baixa dados de vários ativos em uma única chamada ao yfinance e devolve o resultado de cada código: importado (com a série como ficou na base), não encontrado ou com falha.",
    dependencies=[Depends(requires(Permission.IMPORT_DATA))],
)
def import_assets_batch(request: ImportYFinanceBatchRequest):
    results = update_from_yfinance_batch(request.tickers, request.overwrite)
    # A cobertura dos importados vem de uma leitura só, indexada pelo código
    coverage = (
        {s.key: s for s in get_series_coverage()}
        if any(r.outcome == "imported" for r in results)
        else {}
    )
    items: list[BatchImportItemDTO] = []
    for result in results:
        series = coverage.get(result.ticker)
        if result.outcome != "imported":
            items.append(
                BatchImportItemDTO(
                    ticker=result.ticker,
                    outcome=result.outcome,
                    reason=result.reason,
                    imported=None,
                )
            )
        elif series is None or series.start is None:
            items.append(
                BatchImportItemDTO(
                    ticker=result.ticker,
                    outcome="not_found",
                    reason=no_session_message(result.ticker),
                    imported=None,
                )
            )
        else:
            items.append(
                BatchImportItemDTO(
                    ticker=result.ticker,
                    outcome="imported",
                    reason=None,
                    imported=ImportResultDTO(coverage=series, replaced=result.replaced),
                )
            )
    return items


@import_router.post(
    "/csv",
    response_model=ImportResultDTO,
    summary="Importar dados de CSV",
    description="Importa dados de ativos a partir de um arquivo CSV enviado via multipart/form-data e devolve a série como ficou na base e os dias gerados que o real ocupou.",
    dependencies=[Depends(requires(Permission.IMPORT_DATA))],
)
def import_assets_csv(
    ticker: Annotated[ImportedTicker, Form(...)],
    csv_file: Annotated[UploadFile, File(...)],
    overwrite: Annotated[str, Form(...)] = "false",
):
    """
    Importa dados de ativos de um arquivo CSV.
    """
    replaced = update_from_csv(csv_file, ticker, str_to_bool(overwrite))
    result = ImportResultDTO(coverage=imported_series(ticker), replaced=replaced)
    announce_import_change()
    return result


@import_router.post(
    "/correct-price-errors",
    response_model=PriceCorrectionResultDTO,
    summary="Corrigir erros de dado do yfinance",
    description="Procura nos pregões reais já guardados os dias em que o preço foi a quase zero ou disparou e voltou em poucos pregões, e troca o fechamento deles pela interpolação dos vizinhos. Cripto fica de fora. Devolve quantos dias foram trocados e em quantos ativos.",
    dependencies=[Depends(requires(Permission.IMPORT_DATA))],
)
def correct_price_errors():
    result = correct_stored_prices()
    announce_import_change()
    return result


@import_router.get(
    "/settings",
    response_model=ImportSettingsDTO,
    summary="Configurações da importação",
    description="Retorna como a importação está configurada, como corrigir ou não os erros de dado do yfinance.",
)
def get_import_settings():
    return repository.import_settings.get()


@import_router.put(
    "/settings",
    response_model=ImportSettingsDTO,
    summary="Atualizar as configurações da importação",
    description="Grava como a importação trata os erros de dado do yfinance. Vale para as próximas importações; o que já está na base fica como está.",
    dependencies=[Depends(requires(Permission.IMPORT_DATA))],
)
def update_import_settings(request: ImportSettingsDTO):
    repository.import_settings.save(request)
    announce_import_change()
    return request


@import_router.get(
    "/stocks/{ticker}/suggestion",
    response_model=StockSuggestionDTO | None,
    summary="Sugestão de setor do yfinance",
    description="Setor e segmento que o yfinance sugere para o ativo, com as ações em circulação e a alavanca de preço da estatal, ou nada quando ele não sabe.",
    dependencies=[Depends(requires(Permission.IMPORT_DATA))],
)
def get_segment_suggestion(ticker: str):
    return suggest_stock(fetch_profile(ticker))


@import_router.get(
    "/stocks/{ticker}/state",
    response_model=StateOwnedStockDTO | None,
    summary="Obter a marcação de estatal",
    description="A fatia do governo, as ações em circulação e a alavanca de preço do ativo marcado como estatal, ou nada quando ele é uma empresa comum.",
)
def get_state_owned(ticker: str):
    return repository.state_company.get_mark(ticker)


@import_router.put(
    "/stocks/{ticker}/state",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Marcar um ativo como estatal",
    description="Marca o ativo como estatal com a fatia do governo, as ações em circulação e a alavanca de preço. Vale para as partidas criadas depois; a partida em andamento não muda.",
    dependencies=[Depends(requires(Permission.IMPORT_DATA))],
)
def mark_state_owned(ticker: str, request: StateOwnedStockRequest):
    if repository.state_company.mark(ticker, request) is None:
        raise NotFoundError(f"Ativo '{ticker}' não encontrado.")
    announce_import_change()


@import_router.delete(
    "/stocks/{ticker}/state",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Tirar a marcação de estatal",
    description="Tira a marcação de estatal do ativo; ele volta a ser uma empresa comum nas próximas partidas.",
    dependencies=[Depends(requires(Permission.IMPORT_DATA))],
)
def unmark_state_owned(ticker: str):
    if repository.stock.get_by_ticker(ticker) is None:
        raise NotFoundError(f"Ativo '{ticker}' não encontrado.")
    repository.state_company.unmark(ticker)
    announce_import_change()


@import_router.post(
    "/stocks/{ticker}/profile/refresh",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Atualizar o perfil do ativo",
    description="Refaz a consulta do perfil (nome, tipo, setor e indústria) ao yfinance e troca o que estava guardado.",
    dependencies=[Depends(requires(Permission.IMPORT_DATA))],
)
def refresh_stock_profile(ticker: str):
    refresh_profile(ticker)
    announce_import_change()


@import_router.get(
    "/tickers",
    response_model=list[TickerSuggestionDTO],
    summary="Sugestão de código de ativo",
    description="Códigos da B3 que o yfinance acha para o texto digitado, com o nome da empresa. Com menos de 2 caracteres devolve vazio sem consultar a fonte.",
    dependencies=[Depends(requires(Permission.IMPORT_DATA))],
)
def get_ticker_suggestions(q: Annotated[str, Query(max_length=30)] = ""):
    return search_tickers(q)


@import_router.get(
    "/future",
    response_model=GeneratedFutureDTO | None,
    summary="Futuro gerado",
    description="Os controles do futuro gravado, quando há um: semente, temperatura, nível e surtos de inflação, até quando vai, até onde o real já chegou depois dele e quantas partidas salvas jogaram dias dele.",
    dependencies=[Depends(requires(Permission.IMPORT_DATA))],
)
def get_generated_future():
    return get_future()


@import_router.post(
    "/future/preview",
    response_model=FuturePreviewDTO,
    summary="Prévia do futuro",
    description="Gera sem gravar o Ibovespa, os indicadores e o ativo pedido com os controles informados, e devolve as curvas e os números da prévia. A primeira chamada lê o histórico; as seguintes só geram.",
    dependencies=[Depends(requires(Permission.IMPORT_DATA))],
)
def preview_future(request: FuturePreviewRequest):
    return preview(request)


@import_router.post(
    "/future",
    response_model=GeneratedFutureDTO,
    summary="Gravar o futuro",
    description="Gera todas as séries e troca o futuro gravado pelo novo. As partidas salvas que jogaram dias do futuro anterior guardam a própria cópia. O progresso sai no evento future_recording_progress; cancelar ou falhar não muda nada na base.",
    dependencies=[Depends(requires(Permission.IMPORT_DATA))],
)
def record_future(request: FutureParamsDTO):
    generated = record(request)
    announce_import_change()
    return generated


@import_router.post(
    "/future/cancel",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Cancelar a gravação do futuro",
    description="Interrompe a gravação em andamento antes da próxima série; a gravação responde 409 e a base fica como estava.",
    dependencies=[Depends(requires(Permission.IMPORT_DATA))],
)
def cancel_future_recording():
    cancel_recording()
