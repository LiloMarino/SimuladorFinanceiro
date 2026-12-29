"""As manchetes do que a parte comum das entidades-jogador faz com o papel na bolsa e com o
comando."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from decimal import Decimal

from backend.core.enum import NewsType
from backend.core.utils import format_money, format_quantity
from backend.features.notifications.news import Headline
from backend.features.ventures.rules import VentureWords


@dataclass(frozen=True)
class ShareNews:
    """O tipo de notícia de cada manchete da parte comum."""

    offer_opened: NewsType
    issuance_opened: NewsType
    issuance_closed: NewsType
    buyback_opened: NewsType
    assembly_called: NewsType
    assembly_replaced: NewsType
    assembly_kept: NewsType

    @classmethod
    def single(cls, news: NewsType) -> ShareNews:
        """O mesmo tipo em todas as manchetes."""
        return cls(news, news, news, news, news, news, news)


class ShareHeadlines:
    """As manchetes do que a parte comum faz, com os tipos de notícia e as palavras de quem
    emite."""

    def __init__(self, news: ShareNews, words: VentureWords) -> None:
        self._news = news
        self._words = words
        # "O banco", "A empresa" ou "A gestora"
        self._issuer = words.venture.the.capitalize()

    def offer_opened(
        self,
        name: str,
        ticker: str,
        manager: str | None,
        quotas: Decimal,
        price: Decimal,
        ends_on: date,
        sessions: int,
    ) -> Headline:
        who = f"{self._issuer} de {manager}" if manager else self._issuer
        return Headline(
            self._news.offer_opened,
            f"{name} abre oferta de {format_quantity(quotas)} {self._words.quotas} a {format_money(price)}",
            f"{who} vende {self._words.quotas} a preço fixo por {sessions} pregões, até {ends_on:%d/%m}.",
            (ticker,),
            has_public_offer=True,
        )

    def issuance_opened(self, ticker: str, quotas: Decimal, price: Decimal) -> Headline:
        return Headline(
            self._news.issuance_opened,
            f"{ticker} emite {format_quantity(quotas)} {self._words.quotas} a {format_money(price)}",
            f"Os {self._words.holders} têm preferência nos primeiros pregões; a sobra abre para todos.",
            (ticker,),
            has_public_offer=True,
        )

    def issuance_closed(self, ticker: str, sold: Decimal, quotas: Decimal) -> Headline:
        return Headline(
            self._news.issuance_closed,
            f"{ticker} encerra a emissão: {format_quantity(sold)} das {format_quantity(quotas)} {self._words.quotas} foram vendidas",
            f"As {self._words.quotas} que não venderam não nascem.",
            (ticker,),
        )

    def buyback_opened(
        self, ticker: str, quantity: Decimal, max_price: Decimal
    ) -> Headline:
        return Headline(
            self._news.buyback_opened,
            f"{ticker} abre recompra de {format_quantity(quantity)} {self._words.quotas} a até {format_money(max_price)}",
            f"{self._issuer} paga com o próprio caixa e as {self._words.quotas} compradas deixam de existir.",
            (ticker,),
        )

    def assembly_called(
        self, ticker: str, convener: str, candidate: str, ends_on: date
    ) -> Headline:
        words = self._words
        proposal = (
            f"{convener} convoca assembleia da {ticker} para trocar {words.manager.the}"
            if convener == candidate
            else f"{convener} convoca assembleia da {ticker} e indica {candidate} para {words.command.the}"
        )
        return Headline(
            self._news.assembly_called,
            proposal,
            f"Os {words.holders} votam até {ends_on:%d/%m}: vence a maioria das {words.quotas} votantes.",
            (ticker,),
        )

    def assembly_replaced(self, ticker: str, previous: str, manager: str) -> Headline:
        words = self._words
        return Headline(
            self._news.assembly_replaced,
            f"Assembleia troca {words.manager.the} da {ticker}: {manager} assume no lugar de {previous}",
            f"{previous} segue {words.holder} e deixa {words.command.the}.",
            (ticker,),
        )

    def assembly_kept(self, ticker: str, manager: str) -> Headline:
        return Headline(
            self._news.assembly_kept,
            f"Assembleia mantém {manager} {self._words.command.in_the} da {ticker}",
            f"A troca não reuniu mais {self._words.quotas} a favor do que contra.",
            (ticker,),
        )
