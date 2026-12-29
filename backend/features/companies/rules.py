"""
Regras da empresa de jogador num lugar só: os setores, as fábricas, a qualidade, o mercado
e o contrato de fornecimento. Os números daqui valem para o fechamento do mês, as telas e a
calibração (`scripts/calibrate_companies.py`).

Taxas e frações em fração (0.34 = 34%). Preços e custos em reais da data-base da partida,
corrigidos pelo IPCA acumulado desde ela; a exportadora vende em dólar.
"""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal

from backend.core.enum import CompanySector, CreditGrade
from backend.features.tax_policy import TaxPolicy

# Capital mínimo para fundar: fração do caixa inicial da sala, como no banco
MIN_CAPITAL_SHARE = Decimal("0.5")


@dataclass(frozen=True)
class SectorRule:
    """Um setor: o que move a procura, o preço médio e como ele se divide em custo."""

    # O setor e o segmento da classificação da bolsa, com os nomes que o governo usa nas
    # regras de imposto; sem segmento, só a regra do setor inteiro alcança a empresa
    market_sector: str
    market_segment: str | None
    # O preço médio da unidade na data-base; em dólar na exportadora. Baixo o bastante para
    # uma fábrica da sala padrão fazer várias unidades por mês, que são sempre inteiras
    average_price: Decimal
    # A parte do preço médio que é material, comprado do fornecedor do computador
    material_share: Decimal
    # A parte do preço médio que é folha, com a fábrica produzindo tudo o que pode
    wage_share: Decimal
    # Quanto o preço e a qualidade pesam na escolha de quem compra
    price_weight: Decimal
    quality_weight: Decimal
    # A procura: o indicador no ponto neutro e quanto ela muda a cada ponto (0,01) acima
    # dele; sem indicador, a procura é sempre a normal
    driver_neutral: Decimal | None = None
    demand_per_point: Decimal = Decimal(0)
    # O que uma fábrica cheia fatura por mês, ao preço médio, para cada real que custou.
    # Junto com o tamanho do mercado, calibrado para a empresa cuidadosa render perto de 20%
    # ao ano em economia normal e vender a fábrica cheia perto do preço médio
    factory_turnover: Decimal = Decimal("0.3")
    # O que o setor fatura por mês, ao preço médio e na procura normal, para cada real que
    # a sala aportou; o tamanho segue o PIB real, e o preço, o IPCA
    market_revenue_share: Decimal = Decimal("0.045")
    # Compra o material da indústria: pode fechar contrato com ela
    buys_from_industry: bool = False


SECTORS: dict[CompanySector, SectorRule] = {
    # Desemprego: cada ponto acima de 8% tira 5% da procura
    CompanySector.RETAIL: SectorRule(
        market_sector="Consumo Cíclico",
        market_segment="Specialty Retail",
        average_price=Decimal(20),
        material_share=Decimal("0.65"),
        wage_share=Decimal("0.20"),
        price_weight=Decimal(4),
        quality_weight=Decimal("0.5"),
        driver_neutral=Decimal("0.08"),
        demand_per_point=Decimal("-0.05"),
        buys_from_industry=True,
        factory_turnover=Decimal("0.46"),
        market_revenue_share=Decimal("0.068"),
    ),
    # Juro real (SELIC menos IPCA): cada ponto acima de 7% tira 6% da procura
    CompanySector.BUILDER: SectorRule(
        market_sector="Consumo Cíclico",
        market_segment="Residential Construction",
        average_price=Decimal(50),
        material_share=Decimal("0.45"),
        wage_share=Decimal("0.28"),
        price_weight=Decimal("2.5"),
        quality_weight=Decimal(1),
        driver_neutral=Decimal("0.07"),
        demand_per_point=Decimal("-0.06"),
        buys_from_industry=True,
        factory_turnover=Decimal("0.25"),
        market_revenue_share=Decimal("0.038"),
    ),
    # Dólar: vende sempre o mesmo volume, em dólar, e gasta em real
    CompanySector.EXPORTER: SectorRule(
        market_sector="Materiais Básicos",
        market_segment=None,
        average_price=Decimal(4),
        material_share=Decimal("0.40"),
        wage_share=Decimal("0.20"),
        price_weight=Decimal(6),
        quality_weight=Decimal("0.3"),
        factory_turnover=Decimal("0.26"),
        market_revenue_share=Decimal("0.039"),
    ),
    # PIB de 12 meses: cada ponto acima de 1,5% soma 10% à procura
    CompanySector.INDUSTRY: SectorRule(
        market_sector="Bens Industriais",
        market_segment=None,
        average_price=Decimal(10),
        material_share=Decimal("0.45"),
        wage_share=Decimal("0.30"),
        price_weight=Decimal(5),
        quality_weight=Decimal("0.4"),
        driver_neutral=Decimal("0.015"),
        demand_per_point=Decimal("0.10"),
        factory_turnover=Decimal("0.30"),
        market_revenue_share=Decimal("0.043"),
    ),
}


def tax_rate(sector: CompanySector, policy: TaxPolicy) -> Decimal:
    """A alíquota sobre o lucro da empresa do setor: a das empresas, com o imposto ou a
    isenção que o governo deu ao setor dela."""
    rule = SECTORS[sector]
    return policy.business_rate(rule.market_sector, rule.market_segment)


# A procura fica entre 40% e 160% da normal
MIN_DEMAND = Decimal("0.4")
MAX_DEMAND = Decimal("1.6")

# Os concorrentes do computador: o peso de quem vende ao preço médio com a qualidade média
COMPUTER_WEIGHT = Decimal(2)

# Fábrica: custa uma fração do capital mínimo, fica pronta em 6 meses e desgasta em 10
# anos; fechar devolve metade do valor contábil e paga 3 folhas de rescisão
FACTORY_COST_SHARE = Decimal("0.4")
FACTORY_BUILD_MONTHS = 6
FACTORY_LIFE_MONTHS = 120
FACTORY_CLOSE_REFUND = Decimal("0.5")
SEVERANCE_WAGES = 3
# Na quebra, o estoque e as fábricas se liquidam por esta fração do valor contábil
LIQUIDATION_SHARE = Decimal("0.5")

# O teto da dívida em debêntures, em vezes o patrimônio
DEBT_LIMIT = Decimal(2)
# A parte do que a sala deixou de uma emissão de debêntures que os investidores de fora
# compram até o fim do mês, pela nota com que ela nasceu. Em CCC a empresa não emite
INVESTOR_DEBT_SHARE = {
    CreditGrade.AAA: Decimal("0.95"),
    CreditGrade.AA: Decimal("0.85"),
    CreditGrade.A: Decimal("0.7"),
    CreditGrade.BBB: Decimal("0.5"),
    CreditGrade.BB: Decimal("0.3"),
    CreditGrade.B: Decimal("0.1"),
    CreditGrade.CCC: Decimal(0),
}

# Qualidade: 1 é a média do setor. O gasto de referência, que sustenta 1, é uma fração do
# que as fábricas cheias faturam ao preço médio. Sem gasto, a qualidade cai até o piso; o
# teto segura o gasto sem fim. A qualidade anda esta fração por mês até o nível que o
# gasto sustenta.
QUALITY_BUDGET_SHARE = Decimal("0.04")
QUALITY_FLOOR = Decimal("0.3")
QUALITY_CEILING = Decimal(2)
QUALITY_SPEED = Decimal("0.1")

# Contrato de fornecimento: preço e quantidade fixos por 6 meses, o preço a até 30% do de
# mercado; a entrega que falta paga 20% do que faltou, e romper, 20% do que falta entregar
CONTRACT_MONTHS = 6
CONTRACT_PRICE_BAND = Decimal("0.3")
SHORTFALL_FINE = Decimal("0.2")
BREAK_FINE = Decimal("0.2")
# O fornecedor do computador cobra a mais que o preço médio, e nunca falta
SUPPLIER_MARKUP = Decimal("0.08")

INDUSTRY = SECTORS[CompanySector.INDUSTRY]
