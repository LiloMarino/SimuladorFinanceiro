from __future__ import annotations

import logging
import re
from dataclasses import dataclass
from datetime import datetime
from functools import partial
from http import HTTPStatus

import pandas as pd
import yfinance as yf
from fastapi import HTTPException, UploadFile
from yfinance.exceptions import YFException

from backend.core import repository
from backend.core.decorators.transactional_method import after_commit, unit_of_work
from backend.core.dto.generated_future import (
    BatchImportOutcome,
    ReplacedGeneratedDTO,
)
from backend.core.dto.price_correction import PriceCorrectionResultDTO
from backend.core.dto.sector import StockSegmentDTO, StockSuggestionDTO
from backend.core.dto.stock import StockDTO
from backend.core.dto.stock_price_history import StockPriceHistoryDTO
from backend.core.dto.ticker_profile import TickerProfileDTO, TickerSuggestionDTO
from backend.core.enum import (
    AssetClass,
    AssetOrigin,
    Currency,
    DataOrigin,
    StateLever,
)
from backend.core.exceptions.http_exceptions import (
    BadGatewayError,
    NotFoundError,
    ServiceUnavailableError,
    UnprocessableEntityError,
)
from backend.core.models.models import StockPriceHistory
from backend.features.import_data.announcement import announce_import_change
from backend.features.import_data.corporate_events import (
    PRICE_COLUMNS,
    events_from_frame,
    has_actions,
    to_raw_prices,
)
from backend.features.import_data.currency import ptax_by_day, to_brl
from backend.features.import_data.price_errors import fix_price_errors

logger = logging.getLogger(__name__)

# Código de ativo da B3: quatro caracteres e o número da classe (PETR4, KNRI11)
B3_TICKER = re.compile(r"[A-Z0-9]{4}\d{1,2}")
B3_SUFFIX = ".SA"


def bare_ticker(text: str) -> str:
    """O código como a base o guarda: sem o `.SA` do yfinance."""
    return text.strip().upper().removesuffix(B3_SUFFIX)


def yfinance_symbol(ticker: str) -> str:
    """O símbolo que o yfinance conhece: o código da B3 ganha o `.SA`; cripto, bolsa
    estrangeira e índice (`BTC-USD`, `AAPL`, `^BVSP`) seguem como estão."""
    return f"{ticker}{B3_SUFFIX}" if B3_TICKER.fullmatch(ticker) else ticker


def fetch_currency(ticker: str) -> Currency:
    """A moeda em que o Yahoo cota o ativo; só real e dólar entram na base."""
    symbol = yfinance_symbol(ticker)
    try:
        code = str(yf.Ticker(symbol).fast_info["currency"])
    except Exception as e:
        logger.warning(f"Não foi possível ler a moeda de '{symbol}' no yfinance: {e}")
        raise BadGatewayError(
            f"Não foi possível ler a moeda de {ticker} no yfinance."
        ) from e
    try:
        return Currency(code)
    except ValueError:
        raise UnprocessableEntityError(
            f"{ticker} é cotado em {code}; só real e dólar são aceitos."
        ) from None


# -------------------
# Origens de dados
# -------------------


def from_yfinance(
    ticker: str, start: str | None = None, end: str | None = None
) -> pd.DataFrame:
    """O histórico no preço bruto, com as colunas de dividendo e desdobramento."""
    symbol = yfinance_symbol(ticker)
    if start:
        end = end or datetime.today().strftime("%Y-%m-%d")  # noqa: DTZ002
        logger.debug(
            "Baixando dados do YFinance para %s de %s a %s", symbol, start, end
        )
        df = yf.download(
            symbol,
            start=start,
            end=end,
            auto_adjust=False,
            actions=True,
            multi_level_index=False,
        )
    else:
        logger.debug("Baixando dados do YFinance para %s (período completo)", symbol)
        df = yf.download(
            symbol,
            period="max",
            auto_adjust=False,
            actions=True,
            multi_level_index=False,
        )
    if df is None or df.empty:
        logger.warning(f"Nenhum dado retornado para {ticker}.")
        raise NotFoundError(f"Nenhum dado retornado para {ticker}.")
    return to_raw_prices(complete_sessions(df))


def complete_sessions(df: pd.DataFrame) -> pd.DataFrame:
    """
    Só os pregões com os quatro preços. O pregão em andamento chega sem fechamento, ou só
    com ele e a máxima zerada, e o futuro gerado parte do último fechamento gravado: ele
    entra completo na próxima importação.
    """
    df = df.dropna(subset=PRICE_COLUMNS)
    return pd.DataFrame(df[df["High"] > 0])


CSV_COLUMNS = {
    "Último": "Close",
    "Abertura": "Open",
    "Máxima": "High",
    "Mínima": "Low",
    "Vol.": "Volume",
}
CSV_HEADER = ("Data", *CSV_COLUMNS)
CSV_HEADER_HINT = (
    f"A primeira linha precisa ter as colunas {', '.join(CSV_HEADER)}, "
    "separadas por vírgula. Nada foi importado."
)
VOLUME_SCALE = {"K": 1e3, "M": 1e6, "B": 1e9}


def _csv_price(text: object) -> float:
    """O preço com vírgula decimal ("1.234,56"); o que não é número vira NaN."""
    raw = str(text).strip()
    if "," in raw:
        raw = raw.replace(".", "").replace(",", ".")
    try:
        return float(raw)
    except ValueError:
        return float("nan")


def _csv_volume(text: object) -> float:
    """O volume com o sufixo de escala ("28,59K"); vazio ou "-" é dia sem volume."""
    raw = str(text).strip().upper().replace(".", "").replace(",", ".")
    if raw in ("", "-", "NAN"):
        return 0.0
    scale = VOLUME_SCALE.get(raw[-1], 1.0)
    try:
        return float(raw.rstrip("KMB")) * scale
    except ValueError:
        return float("nan")


def _refuse_csv_line(readable: list[bool], lines: list[int], problem: str) -> None:
    """Recusa o arquivo apontando a primeira linha que não deu para ler."""
    for line, ok in zip(lines, readable, strict=True):
        if not ok:
            raise UnprocessableEntityError(
                f"Linha {line} do CSV: {problem}. Nada foi importado."
            )


def from_csv(file: UploadFile) -> pd.DataFrame:
    """Lê o CSV do Investing.com. A linha que não dá para ler recusa o arquivo inteiro."""
    logger.debug("Lendo o arquivo CSV '%s'", file.filename)
    try:
        df = pd.read_csv(file.file, dtype=str, skip_blank_lines=False)
    except UnicodeDecodeError as exc:
        raise UnprocessableEntityError(
            "Não deu para ler os acentos do CSV: salve o arquivo em UTF-8. Nada foi importado."
        ) from exc
    # O arquivo vazio e a linha solta com colunas a mais (EmptyDataError e ParserError são ValueError)
    except ValueError as exc:
        raise UnprocessableEntityError(
            f"O arquivo não é um CSV no formato esperado. {CSV_HEADER_HINT}"
        ) from exc
    # Com colunas a mais em todas as linhas, o pandas faz das primeiras o índice
    if not isinstance(df.index, pd.RangeIndex):
        raise UnprocessableEntityError(
            f"As linhas do CSV têm mais colunas do que o cabeçalho. {CSV_HEADER_HINT}"
        )
    df = df.dropna(how="all")
    missing = [name for name in CSV_HEADER if name not in df.columns]
    if missing:
        raise UnprocessableEntityError(
            f"Não achei no CSV: {', '.join(missing)}. {CSV_HEADER_HINT}"
        )
    logger.debug(
        "CSV '%s': %s linhas, colunas %s", file.filename, len(df), list(df.columns)
    )

    # O cabeçalho é a linha 1 do arquivo, e a linha em branco conta
    lines = [int(row) + 2 for row in df.index]
    df["Data"] = pd.to_datetime(df["Data"], format="%d.%m.%Y", errors="coerce")
    _refuse_csv_line(
        [not pd.isna(day) for day in df["Data"]],
        lines,
        "a data precisa estar no formato dd.mm.aaaa",
    )
    for name in ("Último", "Abertura", "Máxima", "Mínima"):
        prices = [_csv_price(text) for text in df[name]]
        _refuse_csv_line(
            [0 < price < float("inf") for price in prices],
            lines,
            f"{name} precisa ser um preço acima de zero",
        )
        df[name] = prices
    volumes = [_csv_volume(text) for text in df["Vol."]]
    _refuse_csv_line(
        [0 <= volume < float("inf") for volume in volumes],
        lines,
        "o volume precisa ser um número, como 30,94K",
    )
    df["Vol."] = volumes

    return df.rename(columns=CSV_COLUMNS).set_index("Data")


# -------------------
# Inserção no banco
# -------------------


BDR_SUFFIXES = ("31", "32", "33", "34", "35", "39")


def _asset_class_by_suffix(ticker: str) -> AssetClass:
    """Pelo sufixo do código, com ou sem o `.SA` do yfinance: 11 é FII, 31 a 39 é BDR."""
    suffix = re.search(r"(\d+)(?:\.SA)?$", ticker, re.IGNORECASE)
    digits = suffix.group(1) if suffix else ""
    if digits.endswith(BDR_SUFFIXES):
        return AssetClass.BDR
    if digits.endswith("11"):
        return AssetClass.FII
    return AssetClass.STOCK


def infer_origin(asset_class: AssetClass, currency: Currency | None) -> AssetOrigin:
    """Cotado em dólar ou BDR nasce internacional; o resto, nacional. A Central de dados troca."""
    if currency is Currency.USD or asset_class is AssetClass.BDR:
        return AssetOrigin.FOREIGN
    return AssetOrigin.DOMESTIC


# Fundo imobiliário pelo nome: "FII ...", "Fundo de Investimento Imobiliário ..."
FII_NAME = re.compile(r"\bFII\b|fundo\s+(de\s+investimento\s+)?imobili", re.IGNORECASE)


def infer_asset_class(ticker: str, info: dict | None = None) -> AssetClass:
    """A classe vem do tipo que o yfinance devolve (`quoteType`): ETF é ETF, criptomoeda
    é cripto e ação é ação, exceto fundo imobiliário (indústria REIT ou nome de fundo) e BDR (sufixo).
    Sem o dado do yfinance, vale o final do código. O usuário confere na Central de dados."""
    info = info or {}
    quote_type = str(info.get("quoteType") or "").upper()
    if quote_type == "ETF":
        return AssetClass.ETF
    if quote_type == "CRYPTOCURRENCY":
        return AssetClass.CRYPTO
    if quote_type == "EQUITY":
        name = f"{info.get('longName') or ''} {info.get('shortName') or ''}"
        if str(info.get("industry") or "").upper().startswith(
            "REIT"
        ) or FII_NAME.search(name):
            return AssetClass.FII
        by_suffix = _asset_class_by_suffix(ticker)
        # Final 11 sem sinal de fundo imobiliário é unit de ação
        return AssetClass.STOCK if by_suffix == AssetClass.FII else by_suffix
    return _asset_class_by_suffix(ticker)


# Os 11 setores do yfinance, nos nomes em português da classificação da B3
YFINANCE_SECTORS = {
    "Basic Materials": "Materiais Básicos",
    "Communication Services": "Comunicações",
    "Consumer Cyclical": "Consumo Cíclico",
    "Consumer Defensive": "Consumo Não Cíclico",
    "Energy": "Petróleo, Gás e Biocombustíveis",
    "Financial Services": "Financeiro",
    "Healthcare": "Saúde",
    "Industrials": "Bens Industriais",
    "Real Estate": "Imobiliário",
    "Technology": "Tecnologia da Informação",
    "Utilities": "Utilidade Pública",
}


def suggest_segment(info: dict[str, str | None]) -> StockSegmentDTO | None:
    """Setor e indústria do yfinance como sugestão de setor e segmento."""
    sector: str = info.get("sector") or ""
    if not sector:
        return None
    return StockSegmentDTO(
        sector=YFINANCE_SECTORS.get(sector) or sector,
        segment=info.get("industry") or sector,
    )


# Palavras do setor e da indústria que apontam a alavanca de preço da estatal
_LEVER_KEYWORDS = (
    (StateLever.BANK, ("bank", "banco")),
    (StateLever.ENERGY, ("electric", "elétric", "energia", "power")),
    (StateLever.FUEL, ("oil", "gas", "gás", "petról", "petrol", "biocombust")),
)


def suggest_lever(segment: StockSegmentDTO) -> StateLever | None:
    """A alavanca que o setor e o segmento sugerem; sem palavra conhecida, o usuário escolhe."""
    text = f"{segment.sector} {segment.segment}".lower()
    for lever, words in _LEVER_KEYWORDS:
        if any(word in text for word in words):
            return lever
    return None


def suggest_stock(profile: TickerProfileDTO | None) -> StockSuggestionDTO | None:
    """Setor, segmento, ações em circulação e alavanca que o perfil sugere; sem setor, nada."""
    if profile is None:
        return None
    segment = suggest_segment(_profile_to_info(profile))
    if segment is None:
        return None
    return StockSuggestionDTO(
        sector=segment.sector,
        segment=segment.segment,
        shares_outstanding=profile.shares_outstanding,
        lever=suggest_lever(segment),
    )


def _download_profile(ticker: str) -> TickerProfileDTO:
    """Consulta o yfinance; levanta quando a fonte falha."""
    info = yf.Ticker(yfinance_symbol(ticker)).info or {}
    shares = info.get("sharesOutstanding")
    return TickerProfileDTO(
        ticker=ticker,
        name=info.get("longName") or info.get("shortName"),
        quote_type=info.get("quoteType"),
        sector=info.get("sector"),
        industry=info.get("industry"),
        shares_outstanding=int(shares) if shares else None,
    )


def _profile_to_info(profile: TickerProfileDTO) -> dict[str, str | None]:
    return {
        "longName": profile.name,
        "quoteType": profile.quote_type,
        "sector": profile.sector,
        "industry": profile.industry,
    }


def _status_of(error: Exception) -> int | None:
    """O código HTTP da resposta que originou o erro, quando houve resposta."""
    return getattr(getattr(error, "response", None), "status_code", None)


def _download_and_save(ticker: str) -> TickerProfileDTO | None:
    """Baixa o perfil e o guarda; a fonte que falha não grava nada e devolve None."""
    try:
        profile = _download_profile(ticker)
    except (OSError, YFException) as e:
        # O yfinance responde 404 quando não conhece o ativo: não é falha da fonte
        if _status_of(e) == HTTPStatus.NOT_FOUND:
            logger.info(f"O yfinance não conhece o ativo '{ticker}'")
            return None
        logger.warning(f"Não foi possível obter dados de '{ticker}' no yfinance: {e}")
        return None
    repository.stock.save_ticker_profile(profile)
    return profile


def fetch_profile(ticker: str) -> TickerProfileDTO | None:
    """O perfil do ativo: lê o guardado e só vai ao yfinance quando não há. A resposta
    vazia também é guardada; se a fonte falhar, nada é gravado e volta None."""
    if profile := repository.stock.get_ticker_profile(ticker):
        return profile
    return _download_and_save(ticker)


def fetch_shares_outstanding(ticker: str) -> None:
    """Garante o número de papéis em circulação do perfil: o perfil guardado sem ele
    (o yfinance não informava, ou foi gravado antes de a coluna existir) é buscado de novo."""
    profile = repository.stock.get_ticker_profile(ticker)
    if profile is None or profile.shares_outstanding is None:
        _download_and_save(ticker)


def fetch_info(ticker: str) -> dict[str, str | None]:
    """O perfil do ativo no formato que a classificação lê; vazio quando a fonte falha."""
    profile = fetch_profile(ticker)
    return _profile_to_info(profile) if profile else {}


def refresh_profile(ticker: str) -> None:
    """Refaz a consulta ao yfinance e troca o perfil guardado."""
    try:
        profile = _download_profile(ticker)
    except Exception as e:
        logger.warning(f"Não foi possível obter dados de '{ticker}' no yfinance: {e}")
        raise BadGatewayError(
            f"Não foi possível buscar o perfil de {ticker} no yfinance."
        ) from e
    repository.stock.save_ticker_profile(profile)


def search_tickers(query: str) -> list[TickerSuggestionDTO]:
    """Códigos da B3 que o yfinance acha para o texto, com o nome da empresa."""
    query = query.strip()
    if len(query) < 2:
        return []
    try:
        quotes = yf.Search(query, max_results=20, news_count=0, lists_count=0).quotes
    except Exception as e:
        logger.warning(f"Não foi possível buscar '{query}' no yfinance: {e}")
        raise ServiceUnavailableError(
            "A busca de códigos está indisponível. Digite o código à mão."
        ) from e

    found: dict[str, TickerSuggestionDTO] = {}
    for quote in quotes:
        symbol = str(quote.get("symbol") or "").upper()
        if quote.get("exchange") != "SAO" or not symbol.endswith(B3_SUFFIX):
            continue
        ticker = bare_ticker(symbol)
        if not B3_TICKER.fullmatch(ticker) or ticker in found:
            continue
        name = quote.get("longname") or quote.get("shortname") or ticker
        found[ticker] = TickerSuggestionDTO(ticker=ticker, name=name)
    return list(found.values())


def upsert_dataframe(
    df: pd.DataFrame,
    ticker: str,
    overwrite: bool = False,
    currency: Currency | None = None,
) -> ReplacedGeneratedDTO | None:
    """Grava os pregões reais e devolve os dias gerados que eles ocuparam. O quadro
    chega em real; `currency` é a moeda em que a fonte cota o ativo (sem ela, vale a
    guardada, e o ativo novo nasce em real)."""
    # 1. Garante que o ativo existe e, enquanto não tiver classificação, sugere a
    # do yfinance; a que o usuário escolheu na Central de dados fica como está
    stock = repository.stock.get_by_ticker(ticker)
    classified = stock is not None and ticker in repository.stock.get_classification()
    # A ação entra com o número de papéis em circulação, do qual o Fundo Soberano depende
    if stock is not None and stock.asset_class is AssetClass.STOCK:
        fetch_shares_outstanding(ticker)
    info = {} if classified else fetch_info(ticker)

    # As buscas na internet ficam acima; o que grava do ativo entra numa transação só,
    # para a moeda, o histórico, a classificação e os eventos mudarem juntos
    with unit_of_work():
        if not stock:
            nome = info.get("longName") or info.get("shortName") or ticker
            asset_class = infer_asset_class(ticker, info)
            stock = repository.stock.add_stock(
                ticker,
                nome,
                asset_class,
                currency or Currency.BRL,
                infer_origin(asset_class, currency),
            )
            after_commit(
                partial(
                    logger.info,
                    "Ativo '%s' (%s) criado no banco como %s.",
                    ticker,
                    nome,
                    asset_class.value,
                )
            )

        # A moeda lida difere da guardada: o histórico inteiro vem convertido de novo
        if currency and repository.stock.get_currency(ticker) != currency:
            repository.stock.set_currency(stock.id, currency)
            overwrite = True

        if not classified and (segment := suggest_segment(info)):
            repository.stock.classify(ticker, segment)

        replaced = _save_real_prices(df, stock, ticker, overwrite)

        # Os eventos reais valem pelo histórico inteiro que a fonte devolveu. Entram
        # depois dos pregões, que tiram o provento gerado dos dias que o real cobre; a
        # cripto não paga provento nem desdobra
        if (
            has_actions(df)
            and not df.empty
            and stock.asset_class is not AssetClass.CRYPTO
        ):
            repository.corporate_event.replace_real(
                stock.id,
                events_from_frame(df, stock.id),
                df.index.to_numpy().astype("datetime64[D]").min().item(),
            )
    return replaced


def _save_real_prices(
    df: pd.DataFrame, stock: StockDTO, ticker: str, overwrite: bool
) -> ReplacedGeneratedDTO | None:
    # 2. Incremental a partir do último pregão real: o gerado depois dele é
    # trocado pelo real que chegou
    anchor_close = None
    if overwrite:
        logger.debug("Sobrescrevendo os dados de '%s'", ticker)
    else:
        last_real = repository.stock.get_last_stock_price_history(stock.id)
        if last_real:
            anchor_close = last_real.close
            df = pd.DataFrame(df[df.index > pd.Timestamp(last_real.price_date)])
            if df.empty:
                logger.debug("'%s' já está atualizado.", ticker)
                return None

    # 3. Dia de erro da fonte vira interpolação quando o host deixa a correção ligada;
    # a cripto fica como veio, porque o pico que volta no dia seguinte é mercado
    corrected: list[pd.Timestamp] = []
    if (
        stock.asset_class is not AssetClass.CRYPTO
        and repository.import_settings.get().correct_price_errors
    ):
        df, corrected = fix_price_errors(df, anchor_close)
        if corrected:
            logger.info("%s dias de erro corrigidos em '%s'.", len(corrected), ticker)
    corrected_days = {day.date() for day in corrected}

    # 4. Inserir dados no banco
    registros = [
        StockPriceHistory(
            stock_id=stock.id,
            price_date=day,
            open=row["Open"],
            high=row["High"],
            low=row["Low"],
            close=row["Close"],
            volume=row["Volume"],
            origin=DataOrigin.REAL.value,
            price_corrected=day in corrected_days,
            simulation_id=None,
        )
        for day, (_, row) in zip(
            df.index.to_numpy().astype("datetime64[D]").tolist(),
            df.iterrows(),
            strict=True,
        )
    ]

    replaced = repository.stock.save_real_prices(stock.id, registros, overwrite)
    logger.info("%s registros inseridos para '%s'.", len(registros), ticker)
    return replaced


def correct_stored_prices() -> PriceCorrectionResultDTO:
    """Aplica a correção de erros de dado aos pregões reais já guardados."""
    corrected_days = 0
    affected = 0
    for stock in repository.stock.get_stocks():
        if stock.asset_class is AssetClass.CRYPTO:
            continue
        history = repository.stock.get_real_history(stock.id)
        if not history:
            continue
        frame = pd.DataFrame(
            {
                "Open": [row.open for row in history],
                "High": [row.high for row in history],
                "Low": [row.low for row in history],
                "Close": [row.close for row in history],
                "Volume": [row.volume for row in history],
            },
            index=pd.DatetimeIndex([row.price_date for row in history]),
        )
        fixed, days = fix_price_errors(frame)
        if not days:
            continue
        repository.stock.save_price_corrections(
            stock.id,
            [
                StockPriceHistoryDTO(
                    price_date=day.date(),
                    open=float(row["Open"]),
                    high=float(row["High"]),
                    low=float(row["Low"]),
                    close=float(row["Close"]),
                    volume=0,
                )
                for day, row in fixed.loc[days].iterrows()
            ],
        )
        corrected_days += len(days)
        affected += 1
        logger.info("%s dias de erro corrigidos em '%s'.", len(days), stock.ticker)
    return PriceCorrectionResultDTO(corrected_days=corrected_days, stocks=affected)


# -------------------
# Funções finais do pipeline
# -------------------


def from_yfinance_batch(tickers: list[str]) -> dict[str, pd.DataFrame]:
    if not tickers:
        return {}
    if len(tickers) == 1:
        return {tickers[0]: from_yfinance(tickers[0])}

    # O lote vem indexado pelo símbolo do yfinance; o resultado, pelo código da base
    symbols = {ticker: yfinance_symbol(ticker) for ticker in tickers}
    logger.info(
        f"Baixando dados em lote do YFinance para: {', '.join(symbols.values())}"
    )
    df = yf.download(
        list(symbols.values()),
        period="max",
        group_by="ticker",
        auto_adjust=False,
        actions=True,
    )

    if df is None:
        return {}

    result = {}
    for ticker, symbol in symbols.items():
        try:
            ticker_df = complete_sessions(pd.DataFrame(df[symbol]))
            if not ticker_df.empty:
                result[ticker] = to_raw_prices(ticker_df)
            else:
                logger.warning(f"Nenhum dado retornado para {ticker} no lote.")
        except KeyError:
            logger.warning(f"Ticker '{ticker}' não encontrado no resultado do lote.")

    return result


def no_session_message(ticker: str) -> str:
    return f"Nenhum pregão de {ticker} veio da fonte: confira o código."


@dataclass(frozen=True)
class BatchTickerResult:
    """O que aconteceu com um código do lote; a cobertura do importado a rota acrescenta."""

    ticker: str
    outcome: BatchImportOutcome
    reason: str | None = None
    replaced: ReplacedGeneratedDTO | None = None


def update_from_yfinance_batch(
    tickers: list[str], overwrite: bool = False
) -> list[BatchTickerResult]:
    """Importa os códigos numa chamada só à fonte; cada código termina com o seu resultado."""
    unique = list(dict.fromkeys(tickers))
    try:
        try:
            batch = from_yfinance_batch(unique)
        except NotFoundError:
            # Um código só: a fonte sem dado dele levanta em vez de omitir
            return [
                BatchTickerResult(t, "not_found", no_session_message(t)) for t in unique
            ]
        return _import_batch_tickers(unique, batch, overwrite)
    except Exception:
        logger.exception("Erro ao baixar dados em lote do YFinance")
        raise
    finally:
        # Ativo que já entrou fica na base mesmo quando outro do lote falha
        announce_import_change()


def _import_batch_tickers(
    tickers: list[str], batch: dict[str, pd.DataFrame], overwrite: bool
) -> list[BatchTickerResult]:
    """Grava cada código do lote no seu próprio try: a falha de um não para os seguintes."""
    results: list[BatchTickerResult] = []
    ptax = None
    for ticker in tickers:
        df = batch.get(ticker)
        if df is None:
            results.append(
                BatchTickerResult(ticker, "not_found", no_session_message(ticker))
            )
            continue
        try:
            currency = fetch_currency(ticker)
            if currency is not Currency.BRL:
                ptax = ptax if ptax is not None else ptax_by_day()
                df = to_brl(df, currency, ptax)
            replaced = upsert_dataframe(
                df, ticker, overwrite=overwrite, currency=currency
            )
        except Exception as e:
            logger.exception("Erro ao importar '%s' no lote do YFinance", ticker)
            reason = e.detail if isinstance(e, HTTPException) else str(e)
            results.append(BatchTickerResult(ticker, "failed", reason))
        else:
            results.append(BatchTickerResult(ticker, "imported", replaced=replaced))
    return results


def update_from_yfinance(
    ticker: str, overwrite: bool = False
) -> ReplacedGeneratedDTO | None:
    try:
        currency = fetch_currency(ticker)
        df = from_yfinance(ticker)
        if df.empty:
            return None
        if currency is not Currency.BRL:
            df = to_brl(df, currency, ptax_by_day())
        return upsert_dataframe(df, ticker, overwrite=overwrite, currency=currency)
    except Exception:
        logger.exception("Erro ao baixar dados do YFinance")
        raise


def update_from_csv(
    file: UploadFile, ticker: str, overwrite: bool = False
) -> ReplacedGeneratedDTO | None:
    try:
        df = from_csv(file)
        if df.empty:
            return None
        return upsert_dataframe(df, ticker, overwrite=overwrite)
    except Exception:
        logger.exception("Erro ao ler arquivo CSV")
        raise
