"""As manchetes das debêntures."""

from collections.abc import Sequence

from backend.core.enum import CreditGrade, NewsType
from backend.features.debentures.rules import (
    AGREEMENT_MONTHS,
    CASH_OFFER_MONTHS,
    CASH_OFFER_SHARE,
    RECOVERY_MAX,
    RECOVERY_MIN,
)
from backend.features.notifications.news import Headline


def grade_lowered(ticker: str, before: CreditGrade, after: CreditGrade) -> Headline:
    return Headline(
        NewsType.DEBENTURE_GRADE,
        f"A nota de {ticker} cai de {before.value} para {after.value}: "
        "a debênture vale menos",
        "Quem vende antes do vencimento recebe o preço do dia; quem leva até o fim "
        "recebe a taxa da compra.",
        (ticker,),
    )


def defaulted(issuer: str, tickers: Sequence[str]) -> Headline:
    months = "1 mês" if CASH_OFFER_MONTHS == 1 else f"{CASH_OFFER_MONTHS} meses"
    return Headline(
        NewsType.DEBENTURE_DEFAULT,
        f"Nesta partida, {issuer} ({', '.join(tickers)}) dá calote na debênture",
        f"Quem tinha o título escolhe: vender o crédito por {CASH_OFFER_SHARE:.0%} do "
        f"valor, numa oferta que vale {months}, ou esperar {AGREEMENT_MONTHS} meses pelo "
        f"acordo, que paga de {RECOVERY_MIN:.0%} a {RECOVERY_MAX:.0%}.",
        tuple(tickers),
    )
