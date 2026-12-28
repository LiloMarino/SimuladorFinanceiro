"""As manchetes das ações de bancos e de empresas na bolsa."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

from backend.core.enum import NewsType
from backend.core.utils import format_money, format_quantity
from backend.features.notifications.news import Headline
from backend.features.ventures.rules import VentureWords


class ShareHeadlines:
    """As manchetes do que a parte comum faz, com o tipo de notícia e o nome de quem emite."""

    def __init__(self, news: NewsType, words: VentureWords) -> None:
        self._news = news
        # "O banco" ou "A empresa"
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
            self._news,
            f"{name} abre oferta de {format_quantity(quotas)} ações a {format_money(price)}",
            f"{who} vende ações a preço fixo por {sessions} pregões, até {ends_on:%d/%m}.",
            (ticker,),
        )

    def issuance_opened(self, ticker: str, quotas: Decimal, price: Decimal) -> Headline:
        return Headline(
            self._news,
            f"{ticker} emite {format_quantity(quotas)} ações a {format_money(price)}",
            "Os acionistas têm preferência nos primeiros pregões; a sobra abre para todos.",
            (ticker,),
        )

    def issuance_closed(self, ticker: str, sold: Decimal, quotas: Decimal) -> Headline:
        return Headline(
            self._news,
            f"{ticker} encerra a emissão: {format_quantity(sold)} das {format_quantity(quotas)} ações foram vendidas",
            "As ações que não venderam não nascem.",
            (ticker,),
        )

    def buyback_opened(
        self, ticker: str, quantity: Decimal, max_price: Decimal
    ) -> Headline:
        return Headline(
            self._news,
            f"{ticker} abre recompra de {format_quantity(quantity)} ações a até {format_money(max_price)}",
            f"{self._issuer} paga com o próprio caixa e as ações compradas deixam de existir.",
            (ticker,),
        )

    def assembly_called(
        self, ticker: str, convener: str, candidate: str, ends_on: date
    ) -> Headline:
        proposal = (
            f"{convener} convoca assembleia da {ticker} para trocar o dono"
            if convener == candidate
            else f"{convener} convoca assembleia da {ticker} e indica {candidate} para o comando"
        )
        return Headline(
            self._news,
            proposal,
            f"Os acionistas votam até {ends_on:%d/%m}: vence a maioria das ações votantes.",
            (ticker,),
        )

    def assembly_replaced(self, ticker: str, previous: str, manager: str) -> Headline:
        return Headline(
            self._news,
            f"Assembleia troca o dono da {ticker}: {manager} assume no lugar de {previous}",
            f"{previous} segue acionista e deixa o comando.",
            (ticker,),
        )

    def assembly_kept(self, ticker: str, manager: str) -> Headline:
        return Headline(
            self._news,
            f"Assembleia mantém {manager} no comando da {ticker}",
            "A troca não reuniu mais ações a favor do que contra.",
            (ticker,),
        )
