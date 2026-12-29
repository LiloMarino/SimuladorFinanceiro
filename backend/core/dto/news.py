from datetime import date

from backend.core.dto.base import BaseDTO
from backend.core.enum import NewsType


class NewsDTO(BaseDTO):
    """Uma manchete do jornal da partida; a seção e o nível vêm do tipo, no registro."""

    id: int
    news_date: date
    news_type: NewsType
    headline: str
    # A linha de apoio abaixo da manchete
    dek: str | None
    tickers: list[str]
    # As siglas dos partidos citados na manchete, na ordem do texto; o front mostra o selo de cada um
    party_abbrs: list[str]
    # Variação do dia do ativo, em pontos percentuais com sinal (-5,2 para "recua 5,2%"); vazia nas manchetes sem ativo
    change_pct: float | None = None


class NewsPublishedEventDTO(NewsDTO):
    """O aviso ao vivo de uma manchete recém-publicada."""

    # A manchete é o título de um diálogo que abre na tela (resultado de turno e impeachment aprovado)
    has_dialog: bool
    # O papel está à venda em Ofertas públicas, e o cartão leva até lá
    has_public_offer: bool
