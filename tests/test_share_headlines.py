"""As manchetes que gestora, banco e empresa publicam pela parte comum, cada uma com as
palavras e os tipos de notícia dela."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

from backend.core.enum import NewsType
from backend.features.banks.book import WORDS as BANK_WORDS
from backend.features.companies.book import WORDS as COMPANY_WORDS
from backend.features.funds.fund_assembly import WORDS as FUND_WORDS
from backend.features.funds.headlines import FundHeadlines
from backend.features.notifications.news import Headline
from backend.features.ventures.share_headlines import ShareHeadlines, ShareNews

ENDS_ON = date(2026, 3, 9)


def _all(headlines: ShareHeadlines) -> list[Headline]:
    quotas, price = Decimal(1500), Decimal(100)
    return [
        headlines.offer_opened("Nome", "NOME3", "Ana", quotas, price, ENDS_ON, 5),
        headlines.issuance_opened("NOME3", quotas, price),
        headlines.issuance_closed("NOME3", Decimal(900), quotas),
        headlines.buyback_opened("NOME3", quotas, price),
        headlines.assembly_called("NOME3", "Bia", "Bia", ENDS_ON),
        headlines.assembly_called("NOME3", "Bia", "Caio", ENDS_ON),
        headlines.assembly_replaced("NOME3", "Ana", "Bia"),
        headlines.assembly_kept("NOME3", "Ana"),
    ]


def _texts(headlines: ShareHeadlines) -> list[tuple[str, str | None]]:
    return [(headline.text, headline.dek) for headline in _all(headlines)]


def test_the_bank_headlines_speak_of_shares_and_of_its_owner():
    bank = ShareHeadlines(ShareNews.single(NewsType.BANK_STOCK), BANK_WORDS)

    assert _texts(bank) == [
        (
            "Nome abre oferta de 1500 ações a R$ 100,00",
            "O banco de Ana vende ações a preço fixo por 5 pregões, até 09/03.",
        ),
        (
            "NOME3 emite 1500 ações a R$ 100,00",
            "Os acionistas têm preferência nos primeiros pregões; a sobra abre para todos.",
        ),
        (
            "NOME3 encerra a emissão: 900 das 1500 ações foram vendidas",
            "As ações que não venderam não nascem.",
        ),
        (
            "NOME3 abre recompra de 1500 ações a até R$ 100,00",
            "O banco paga com o próprio caixa e as ações compradas deixam de existir.",
        ),
        (
            "Bia convoca assembleia da NOME3 para trocar o dono",
            "Os acionistas votam até 09/03: vence a maioria das ações votantes.",
        ),
        (
            "Bia convoca assembleia da NOME3 e indica Caio para o comando",
            "Os acionistas votam até 09/03: vence a maioria das ações votantes.",
        ),
        (
            "Assembleia troca o dono da NOME3: Bia assume no lugar de Ana",
            "Ana segue acionista e deixa o comando.",
        ),
        (
            "Assembleia mantém Ana no comando da NOME3",
            "A troca não reuniu mais ações a favor do que contra.",
        ),
    ]


def test_the_company_headlines_name_the_company():
    company = ShareHeadlines(ShareNews.single(NewsType.COMPANY_STOCK), COMPANY_WORDS)

    offer, _, _, buyback, *_ = _all(company)

    assert offer.dek == (
        "A empresa de Ana vende ações a preço fixo por 5 pregões, até 09/03."
    )
    assert buyback.dek == (
        "A empresa paga com o próprio caixa e as ações compradas deixam de existir."
    )


def test_the_fund_headlines_speak_of_quotas_and_of_its_manager():
    fund = FundHeadlines(FUND_WORDS)

    assert _texts(fund) == [
        (
            "Nome abre oferta de 1500 cotas a R$ 100",
            "A gestora nova de Ana vende cotas a preço fixo por 5 pregões, até 09/03. Quem compra agora entra com a carteira começando do zero.",
        ),
        (
            "NOME3 emite 1500 cotas a R$ 100,00",
            "Os cotistas têm preferência nos primeiros pregões; a sobra abre para todos.",
        ),
        (
            "NOME3 encerra a emissão: 900 das 1500 cotas foram vendidas",
            "As cotas que não venderam não nascem.",
        ),
        (
            "NOME3 abre recompra de 1500 cotas a até R$ 100,00",
            "A gestora paga com o próprio caixa e as cotas compradas deixam de existir.",
        ),
        (
            "Bia convoca assembleia da NOME3 para trocar o gestor",
            "Os cotistas votam até 09/03: vence a maioria das cotas votantes.",
        ),
        (
            "Bia convoca assembleia da NOME3 e indica Caio para a gestão",
            "Os cotistas votam até 09/03: vence a maioria das cotas votantes.",
        ),
        (
            "Assembleia troca o gestor da NOME3: Bia assume no lugar de Ana",
            "Ana segue cotista, perde a operação e as taxas futuras.",
        ),
        (
            "Assembleia mantém Ana na gestão da NOME3",
            "A troca não reuniu mais cotas a favor do que contra.",
        ),
    ]


def test_the_offer_and_the_issuance_lead_to_the_public_offers():
    bank = ShareHeadlines(ShareNews.single(NewsType.BANK_STOCK), BANK_WORDS)
    company = ShareHeadlines(ShareNews.single(NewsType.COMPANY_STOCK), COMPANY_WORDS)

    for headlines in (bank, company, FundHeadlines(FUND_WORDS)):
        selling = [headline.has_public_offer for headline in _all(headlines)]
        assert selling == [True, True] + [False] * 6


def test_each_fund_headline_has_its_own_news_type():
    assert [headline.news_type for headline in _all(FundHeadlines(FUND_WORDS))] == [
        NewsType.FUND_OFFER_OPENED,
        NewsType.FUND_ISSUANCE_OPENED,
        NewsType.FUND_ISSUANCE_CLOSED,
        NewsType.FUND_BUYBACK_OPENED,
        NewsType.FUND_ASSEMBLY_CALLED,
        NewsType.FUND_ASSEMBLY_CALLED,
        NewsType.FUND_ASSEMBLY_REPLACED,
        NewsType.FUND_ASSEMBLY_KEPT,
    ]
