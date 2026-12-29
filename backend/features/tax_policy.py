"""
A política de impostos em vigor: as alíquotas e isenções que o jogo cobra. Os valores
padrão são os da lei brasileira; a expansão Governo & Política os muda por medida
aprovada no Congresso. A renda variável e a renda fixa leem a mesma política, por isso
ela mora no ancestral comum das duas.
"""

from __future__ import annotations

from collections.abc import Callable, Mapping
from dataclasses import dataclass
from datetime import date
from decimal import Decimal
from enum import Enum

from backend.core.enum import AssetClass


class LossPool(Enum):
    """Conjunto de operações cujos prejuízos se compensam entre si."""

    COMMON = "COMMON"
    DAY_TRADE = "DAY_TRADE"
    FII = "FII"
    CRYPTO = "CRYPTO"


# Prazo médio das aplicações em renda fixa, em dias corridos
FIXED_INCOME_AVERAGE_DAYS = 540


@dataclass(frozen=True, slots=True)
class SectorRule:
    """
    O que o governo decidiu para um setor, ou para um segmento dele. Isento tira a venda
    do cálculo do mês; `extra` é a distância da alíquota geral (0.05 = 5 pontos acima,
    -0.05 = 5 pontos abaixo) e acompanha a geral quando ela muda.
    """

    sector: str
    segment: str | None
    exempt: bool
    extra: Decimal = Decimal(0)

    def covers(self, sector: str, segment: str) -> bool:
        return self.sector == sector and self.segment in (None, segment)

    def extra_over(self, base: Decimal) -> Decimal:
        """A distância que vale sobre a alíquota `base`: o desconto para na alíquota zero."""
        return max(self.extra, -base)


@dataclass(frozen=True, slots=True)
class TaxPolicy:
    rates: Mapping[LossPool, Decimal]
    # Teto mensal de vendas de ações abaixo do qual o ganho comum é isento
    stock_exemption_limit: Decimal
    crypto_exemption_limit: Decimal
    # Tabela regressiva da renda fixa: (até N dias corridos de aplicação, alíquota)
    fixed_income_brackets: tuple[tuple[int, Decimal], ...]
    fixed_income_floor: Decimal
    lci_lca_rate: Decimal
    # IR da conta em dólar sobre o ganho em reais (juro mais câmbio), retido no resgate
    foreign_rate: Decimal
    # IOF do câmbio na entrada da conta em dólar
    fx_iof_rate: Decimal
    # Alíquota efetiva dos impostos que financiam o gasto-base do país
    consumption_rate: Decimal
    corporate_rate: Decimal
    # A CSLL que o banco paga sobre o lucro além da alíquota das empresas
    bank_csll_rate: Decimal
    personal_rate: Decimal
    payroll_rate: Decimal
    # Da regra mais antiga para a mais nova
    sector_rules: tuple[SectorRule, ...] = ()

    @property
    def exemption_limits(self) -> Mapping[AssetClass, Decimal]:
        """Teto mensal de vendas abaixo do qual o ganho comum da classe é isento."""
        return {
            AssetClass.STOCK: self.stock_exemption_limit,
            AssetClass.CRYPTO: self.crypto_exemption_limit,
        }

    @property
    def bank_rate(self) -> Decimal:
        """A alíquota sobre o lucro do banco: a das empresas mais a CSLL dos bancos."""
        return self.corporate_rate + self.bank_csll_rate

    @property
    def fixed_income_top_rate(self) -> Decimal:
        """A alíquota da primeira faixa da renda fixa: a mais alta da tabela."""
        return (
            self.fixed_income_brackets[0][1]
            if self.fixed_income_brackets
            else self.fixed_income_floor
        )

    @property
    def fixed_income_average_rate(self) -> Decimal:
        """A alíquota da renda fixa no prazo médio das aplicações: 17,5% na tabela padrão."""
        for max_days, rate in self.fixed_income_brackets:
            if max_days >= FIXED_INCOME_AVERAGE_DAYS:
                return rate
        return self.fixed_income_floor

    def sector_rule(self, sector: str | None, segment: str | None) -> SectorRule | None:
        """
        A regra que vale para o ativo: a do segmento vence a do setor, e entre duas do
        mesmo alcance vale a mais nova.
        """
        if sector is None:
            return None
        covering = [r for r in self.sector_rules if r.covers(sector, segment or "")]
        by_segment = [r for r in covering if r.segment is not None]
        pool = by_segment or covering
        return pool[-1] if pool else None

    def sector_rate(self, sector: str | None, segment: str | None) -> Decimal:
        """A alíquota do ganho comum que o ativo paga."""
        return self._ruled_rate(self.rates[LossPool.COMMON], sector, segment)

    def business_rate(self, sector: str, segment: str | None) -> Decimal:
        """A alíquota sobre o lucro de uma empresa do setor, a partir da alíquota das empresas."""
        return self._ruled_rate(self.corporate_rate, sector, segment)

    def _ruled_rate(
        self, base: Decimal, sector: str | None, segment: str | None
    ) -> Decimal:
        """A alíquota `base` mais a distância da regra do setor, nunca abaixo de zero; isento paga zero."""
        rule = self.sector_rule(sector, segment)
        if rule is None:
            return base
        return Decimal(0) if rule.exempt else base + rule.extra_over(base)

    def sector_discount(self, sector: str | None, segment: str | None) -> Decimal:
        """
        A fração do IR geral que a regra do ativo tira, de 0 a 1: a isenção tira tudo e
        uma alíquota de metade da geral tira 0,5. Sem desconto (regra acima da geral, na
        geral ou sem regra), 0.
        """
        base = self.rates[LossPool.COMMON]
        if base <= 0:
            return Decimal(0)
        return (base - self.sector_rate(sector, segment)).max(Decimal(0)) / base


DEFAULT_TAX_POLICY = TaxPolicy(
    rates={
        LossPool.COMMON: Decimal("0.15"),
        LossPool.DAY_TRADE: Decimal("0.20"),
        LossPool.FII: Decimal("0.20"),
        LossPool.CRYPTO: Decimal("0.15"),
    },
    stock_exemption_limit=Decimal(20000),
    crypto_exemption_limit=Decimal(35000),
    fixed_income_brackets=(
        (180, Decimal("0.225")),
        (360, Decimal("0.20")),
        (720, Decimal("0.175")),
    ),
    fixed_income_floor=Decimal("0.15"),
    lci_lca_rate=Decimal(0),
    foreign_rate=Decimal("0.15"),
    fx_iof_rate=Decimal("0.011"),
    consumption_rate=Decimal("0.18"),
    corporate_rate=Decimal("0.34"),
    bank_csll_rate=Decimal("0.11"),
    personal_rate=Decimal("0.15"),
    payroll_rate=Decimal("0.20"),
)

# A política em vigor num dia; sem governo, é sempre a padrão
PolicyOn = Callable[[date], TaxPolicy]


def default_policy_on(_day: date) -> TaxPolicy:
    return DEFAULT_TAX_POLICY
