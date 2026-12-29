from datetime import date
from decimal import Decimal

from backend.core.enum import FundRiskType, NewsType
from backend.core.utils import format_money, format_percent_compact, format_quantity
from backend.features.funds.leverage_limit import RISK_LIMITS, RISK_TYPE_LABELS
from backend.features.notifications.news import Headline
from backend.features.ventures.offer import OFFER_SESSIONS
from backend.features.ventures.rules import VentureWords
from backend.features.ventures.share_headlines import ShareHeadlines, ShareNews

FEE_DEK = "A taxa nova vale a partir do primeiro dia útil do mês seguinte."


_NEWS = ShareNews(
    offer_opened=NewsType.FUND_OFFER_OPENED,
    issuance_opened=NewsType.FUND_ISSUANCE_OPENED,
    issuance_closed=NewsType.FUND_ISSUANCE_CLOSED,
    buyback_opened=NewsType.FUND_BUYBACK_OPENED,
    assembly_called=NewsType.FUND_ASSEMBLY_CALLED,
    assembly_replaced=NewsType.FUND_ASSEMBLY_REPLACED,
    assembly_kept=NewsType.FUND_ASSEMBLY_KEPT,
)


class FundHeadlines(ShareHeadlines):
    """As manchetes comuns na gestora. A oferta e a troca de gestor dizem o que só vale para
    ela: a carteira que começa do zero e as taxas futuras."""

    def __init__(self, words: VentureWords) -> None:
        super().__init__(_NEWS, words)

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
        who = f"A gestora nova de {manager}" if manager else "A gestora nova"
        return Headline(
            self._news.offer_opened,
            f"{name} abre oferta de {format_quantity(quotas)} cotas a {_whole_money(price)}",
            f"{who} vende cotas a preço fixo por {sessions} pregões, até {ends_on:%d/%m}. Quem compra agora entra com a carteira começando do zero.",
            (ticker,),
            has_public_offer=True,
        )

    def assembly_replaced(self, ticker: str, previous: str, manager: str) -> Headline:
        return Headline(
            self._news.assembly_replaced,
            f"Assembleia troca o gestor da {ticker}: {manager} assume no lugar de {previous}",
            f"{previous} segue cotista, perde a operação e as taxas futuras.",
            (ticker,),
        )


def takeover_offer_opened(ticker: str, quotas: Decimal) -> Headline:
    return Headline(
        NewsType.FUND_OFFER_OPENED,
        f"{ticker} abre oferta automática de {format_quantity(quotas)} cotas",
        f"A carência acabou e o gestor tinha cotas acima do limite: elas saem ao patrimônio líquido do dia, por {OFFER_SESSIONS} pregões. O que não vender, o formador de mercado compra.",
        (ticker,),
    )


def funds_merged(
    mother: str, daughter: str, ratio: Decimal, leaving_quotas: Decimal
) -> Headline:
    leaving = (
        f" {format_quantity(leaving_quotas)} cotas saíram pelo PL por cota."
        if leaving_quotas > 0
        else ""
    )
    return Headline(
        NewsType.FUND_MERGED,
        f"{mother} incorpora a {daughter}: a {daughter} deixa a bolsa",
        f"Cada cota da {daughter} virou {format_quantity(ratio)} da {mother}.{leaving}",
        (mother, daughter),
    )


def broke(name: str, ticker: str) -> Headline:
    return Headline(
        NewsType.FUND_BROKE,
        f"{name} ({ticker}) quebrou: a cota passa a valer zero",
        "O patrimônio da gestora acabou. O cotista perde o que pôs na cota e nada além disso, e a corretora assume o que a gestora devia.",
        (ticker,),
    )


def risk_type_changed(ticker: str, risk_type: FundRiskType) -> Headline:
    return Headline(
        NewsType.FUND_RISK_TYPE_CHANGED,
        f"{ticker} passa a ser {RISK_TYPE_LABELS[risk_type]}",
        f"Até {RISK_LIMITS[risk_type]:.0%} do patrimônio pode ficar preso em operações alavancadas.",
        (ticker,),
    )


def management_fee_changed(ticker: str, rate: Decimal) -> Headline:
    return Headline(
        NewsType.FUND_FEE_CHANGED,
        f"{ticker} muda a taxa de administração para {format_percent_compact(rate)} ao ano",
        FEE_DEK,
        (ticker,),
    )


def performance_fee_changed(ticker: str, rate: Decimal) -> Headline:
    return Headline(
        NewsType.FUND_FEE_CHANGED,
        f"{ticker} muda a taxa de performance para {format_percent_compact(rate)} do que passar do CDI",
        FEE_DEK,
        (ticker,),
    )


def _whole_money(value: Decimal) -> str:
    """Real sem centavos quando o valor é inteiro: R$ 100; com centavos, R$ 104,30."""
    return format_money(value).removesuffix(",00")
