"""As manchetes das ações dos bancos dos jogadores."""

from datetime import date
from decimal import Decimal

from backend.core.enum import NewsType
from backend.core.utils import format_money, format_quantity
from backend.features.notifications.news import Headline


def offer_opened(
    name: str,
    ticker: str,
    manager: str | None,
    quotas: Decimal,
    price: Decimal,
    ends_on: date,
    sessions: int,
) -> Headline:
    who = f"O banco de {manager}" if manager else "O banco"
    return Headline(
        NewsType.BANK_STOCK,
        f"{name} abre oferta de {format_quantity(quotas)} ações a {format_money(price)}",
        f"{who} vende ações a preço fixo por {sessions} pregões, até {ends_on:%d/%m}.",
        (ticker,),
    )


def issuance_opened(ticker: str, quotas: Decimal, price: Decimal) -> Headline:
    return Headline(
        NewsType.BANK_STOCK,
        f"{ticker} emite {format_quantity(quotas)} ações a {format_money(price)}",
        "Os acionistas têm preferência nos primeiros pregões; a sobra abre para todos.",
        (ticker,),
    )


def issuance_closed(ticker: str, sold: Decimal, quotas: Decimal) -> Headline:
    return Headline(
        NewsType.BANK_STOCK,
        f"{ticker} encerra a emissão: {format_quantity(sold)} das {format_quantity(quotas)} ações foram vendidas",
        "As ações que não venderam não nascem.",
        (ticker,),
    )


def buyback_opened(ticker: str, quantity: Decimal, max_price: Decimal) -> Headline:
    return Headline(
        NewsType.BANK_STOCK,
        f"{ticker} abre recompra de {format_quantity(quantity)} ações a até {format_money(max_price)}",
        "O banco paga com o próprio caixa e as ações compradas deixam de existir.",
        (ticker,),
    )


def assembly_called(
    ticker: str, convener: str, candidate: str, ends_on: date
) -> Headline:
    proposal = (
        f"{convener} convoca assembleia da {ticker} para trocar o dono"
        if convener == candidate
        else f"{convener} convoca assembleia da {ticker} e indica {candidate} para o comando"
    )
    return Headline(
        NewsType.BANK_STOCK,
        proposal,
        f"Os acionistas votam até {ends_on:%d/%m}: vence a maioria das ações votantes.",
        (ticker,),
    )


def assembly_replaced(ticker: str, previous: str, manager: str) -> Headline:
    return Headline(
        NewsType.BANK_STOCK,
        f"Assembleia troca o dono da {ticker}: {manager} assume no lugar de {previous}",
        f"{previous} segue acionista e deixa o comando.",
        (ticker,),
    )


def assembly_kept(ticker: str, manager: str) -> Headline:
    return Headline(
        NewsType.BANK_STOCK,
        f"Assembleia mantém {manager} no comando da {ticker}",
        "A troca não reuniu mais ações a favor do que contra.",
        (ticker,),
    )


def broke(name: str, ticker: str) -> Headline:
    return Headline(
        NewsType.BANK_BROKE,
        f"{name} ({ticker}) quebrou: a ação passa a valer zero",
        "O patrimônio do banco acabou. O acionista perde o que pôs na ação e nada além disso.",
        (ticker,),
    )
