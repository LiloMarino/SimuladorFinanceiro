"""As tags da API. A ordem dos membros é a ordem das tags e dos blocos na referência."""

from enum import StrEnum
from typing import Any

from fastapi import FastAPI


class ApiBlock(StrEnum):
    SESSION = "Sessão"
    MARKET = "Mercado e ordens"
    PORTFOLIO = "Carteira"
    GOVERNMENT = "Governo"
    FUNDS = "Gestoras"
    BANKS = "Bancos"
    COMPANIES = "Empresas"
    SYSTEM = "Sistema"


class ApiTag(StrEnum):
    block: ApiBlock

    def __new__(cls, name: str, block: ApiBlock):
        tag = str.__new__(cls, name)
        tag._value_ = name
        tag.block = block
        return tag

    PLAYER = "Sessão e jogador", ApiBlock.SESSION
    MATCH = "Partida", ApiBlock.SESSION
    MATCH_PACE = "Ritmo da partida", ApiBlock.SESSION
    SETTINGS = "Configurações", ApiBlock.SESSION
    PRESETS = "Tipos de partida salvos", ApiBlock.SESSION

    VARIABLE_INCOME = "Renda variável", ApiBlock.MARKET
    FIXED_INCOME = "Renda fixa", ApiBlock.MARKET
    TREASURY = "Tesouro", ApiBlock.MARKET
    DEBENTURES = "Debêntures", ApiBlock.MARKET
    DERIVATIVES = "Opções e futuros", ApiBlock.MARKET
    CHART = "Gráfico", ApiBlock.MARKET
    STRATEGIES = "Estratégias automáticas", ApiBlock.MARKET
    BACKTEST = "Backtest", ApiBlock.MARKET
    CORRELATION = "Correlação", ApiBlock.MARKET
    MONTE_CARLO = "Muitos futuros", ApiBlock.MARKET
    CANDLE_CHALLENGE = "Desafio de velas", ApiBlock.MARKET
    NEWS = "Jornal", ApiBlock.MARKET
    OFFERS = "Ofertas públicas", ApiBlock.MARKET

    PORTFOLIO = "Carteira", ApiBlock.PORTFOLIO
    STATEMENT = "Extrato", ApiBlock.PORTFOLIO
    CREDIT = "Crédito", ApiBlock.PORTFOLIO
    STATISTICS = "Estatísticas", ApiBlock.PORTFOLIO
    ACHIEVEMENTS = "Conquistas", ApiBlock.PORTFOLIO
    PENDING = "Pendências", ApiBlock.PORTFOLIO
    SUMMARIES = "Resumos", ApiBlock.PORTFOLIO

    GOVERNMENT = "Governo e eleição", ApiBlock.GOVERNMENT

    FUNDS = "Gestoras", ApiBlock.FUNDS
    BANKS = "Bancos", ApiBlock.BANKS
    COMPANIES = "Empresas", ApiBlock.COMPANIES

    DATA_CENTER = "Central de dados", ApiBlock.SYSTEM
    REALTIME = "Eventos em tempo real", ApiBlock.SYSTEM
    VERSION = "Versão", ApiBlock.SYSTEM
    PUBLIC_LINK = "Link público", ApiBlock.SYSTEM
    DEBUG = "Depuração", ApiBlock.SYSTEM


def openapi_tags() -> list[dict[str, Any]]:
    return [{"name": tag.value} for tag in ApiTag]


def add_tag_groups(app: FastAPI) -> None:
    """O OpenAPI do app leva os blocos em `x-tagGroups`, que o FastAPI não declara."""
    build_schema = app.openapi

    def openapi() -> dict[str, Any]:
        schema = build_schema()
        schema["x-tagGroups"] = [
            {"name": block.value, "tags": [t.value for t in ApiTag if t.block == block]}
            for block in ApiBlock
        ]
        return schema

    app.openapi = openapi
