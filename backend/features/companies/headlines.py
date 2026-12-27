"""As manchetes das empresas de jogador."""

from __future__ import annotations

from backend.core.enum import NewsType
from backend.core.utils import format_quantity
from backend.features.companies.rules import LIQUIDATION_SHARE
from backend.features.notifications.news import Headline


def broke(name: str, ticker: str) -> Headline:
    share = format_quantity(LIQUIDATION_SHARE * 100)
    return Headline(
        NewsType.COMPANY_BROKE,
        f"{name} ({ticker}) quebrou e a ação deixou o mercado",
        "A empresa não pagou as contas do mês. O estoque e as fábricas foram vendidos "
        f"por {share}% do valor contábil, e o que sobrou depois das contas foi para os "
        "donos das ações.",
        (ticker,),
    )
