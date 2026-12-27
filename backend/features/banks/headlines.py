"""As manchetes do risco e da quebra dos bancos dos jogadores."""

from datetime import date
from decimal import ROUND_DOWN, Decimal

from backend.core.enum import BankBreakReason, NewsType
from backend.core.utils import format_money, format_quantity
from backend.features.banks.rules import (
    BASEL_CRITICAL,
    BASEL_MINIMUM,
    CRITICAL_RUN_PER_DAY,
    FGC_LIMIT,
    RUN_PER_DAY,
)
from backend.features.notifications.news import Headline


def _percent(value: Decimal) -> str:
    return f"{format_quantity(value * 100)}%"


def below_minimum(name: str, ticker: str) -> Headline:
    return Headline(
        NewsType.BANK_RISK,
        f"{name} ({ticker}) ficou abaixo da Basileia de {_percent(BASEL_MINIMUM)}",
        f"O público começou a sacar {_percent(RUN_PER_DAY)} por dia do CDB de liquidez diária.",
        (ticker,),
    )


def below_critical(name: str, ticker: str, deadline: date) -> Headline:
    return Headline(
        NewsType.BANK_RISK,
        f"{name} ({ticker}) ficou abaixo da Basileia de {_percent(BASEL_CRITICAL)}",
        f"O público passa a sacar {_percent(CRITICAL_RUN_PER_DAY)} por dia. Sem voltar a "
        f"{_percent(BASEL_CRITICAL)} até {deadline:%d/%m/%Y}, o Banco Central liquida o banco.",
        (ticker,),
    )


_BREAK_REASONS = {
    BankBreakReason.NO_CASH: "O banco ficou sem caixa para pagar.",
    BankBreakReason.DEADLINE: (
        f"O banco não voltou a {_percent(BASEL_CRITICAL)} de Basileia no prazo, "
        "e o Banco Central o liquidou."
    ),
    BankBreakReason.NEGATIVE_EQUITY: "O patrimônio do banco acabou.",
}


def broke(name: str, ticker: str, reason: BankBreakReason, payday: date) -> Headline:
    return Headline(
        NewsType.BANK_BROKE,
        f"{name} ({ticker}) quebrou: a ação passa a valer zero",
        f"{_BREAK_REASONS[reason]} Quem aplicou nele recebe do FGC e do rateio "
        f"a partir de {payday:%d/%m/%Y}.",
        (ticker,),
    )


def paid(name: str, ticker: str, fraction: Decimal) -> Headline:
    share = format_quantity((fraction * 100).quantize(Decimal("0.1"), ROUND_DOWN))
    return Headline(
        NewsType.BANK_BROKE,
        f"{name} ({ticker}): o FGC e o rateio foram pagos",
        f"O FGC cobriu até {format_money(FGC_LIMIT)} por conta, e o rateio do que sobrou "
        f"do banco pagou {share}% do restante.",
        (ticker,),
    )
