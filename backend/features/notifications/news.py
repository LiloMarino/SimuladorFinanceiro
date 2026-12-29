from dataclasses import dataclass
from datetime import date

from backend.core import repository
from backend.core.dto.news import NewsPublishedEventDTO
from backend.core.enum import NewsType
from backend.core.runtime.realtime import notify


@dataclass(frozen=True)
class Headline:
    """Uma manchete pronta para o jornal, antes de ganhar data e partida."""

    news_type: NewsType
    text: str
    dek: str | None = None
    tickers: tuple[str, ...] = ()
    # Variação do dia do ativo, em pontos percentuais com sinal
    change_pct: float | None = None
    # As siglas dos partidos que a manchete cita, na ordem do texto, para o selo no jornal
    party_abbrs: tuple[str, ...] = ()
    # O fato narrado tem um diálogo próprio na tela, e a manchete é o título dele
    has_dialog: bool = False
    # O papel da manchete está à venda em Ofertas públicas
    has_public_offer: bool = False


def publish(simulation_id: int, day: date, headline: Headline) -> None:
    """Grava a manchete no histórico da partida e a entrega à sala inteira."""
    news = repository.news.create(
        simulation_id,
        day,
        headline.news_type,
        headline.text,
        headline.dek,
        list(headline.tickers),
        list(headline.party_abbrs),
        headline.change_pct,
    )
    event = NewsPublishedEventDTO(
        **news.model_dump(),
        has_dialog=headline.has_dialog,
        has_public_offer=headline.has_public_offer,
    )
    notify("news_published", event.to_json())
