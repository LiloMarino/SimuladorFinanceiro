"""As manchetes das debêntures."""

from backend.core.enum import CreditGrade, NewsType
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
