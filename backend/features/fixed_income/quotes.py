"""As cotações do dia que marcam a renda fixa a mercado."""

from collections.abc import Callable
from dataclasses import dataclass, field, replace
from datetime import date
from decimal import Decimal
from typing import Any

from backend.core.dto.fixed_income_asset import FixedIncomeAssetDTO
from backend.features.fixed_income.treasury import mark_curve, mark_factor


@dataclass(frozen=True, slots=True)
class FixedIncomeQuotes:
    """
    O que o mercado diz hoje sobre a renda fixa: o prêmio de risco do país, que marca o
    Tesouro Prefixado e IPCA+, o dólar em reais, que marca a conta em dólar, e o preço do
    dia que um emissor da partida dá ao título dele.
    """

    premium: Decimal = Decimal(0)
    dollar: Decimal = Decimal(1)
    # Memória do dia: as curvas do mercado (por indexador e vencimento) e os fatores já
    # calculados (por título); o dono da cotação a abre (`with_mark_cache`) e a descarta
    # junto com ela, para valer só enquanto o mercado do dia não muda
    marks: dict[tuple, Any] | None = field(default=None, compare=False, repr=False)
    # A marcação do título que um emissor da partida precifica; nulo nos demais títulos
    issuer_mark: Callable[[FixedIncomeAssetDTO, date], Decimal | None] | None = field(
        default=None, compare=False, repr=False
    )

    def with_mark_cache(self) -> "FixedIncomeQuotes":
        """A mesma cotação com a memória de marcação, para as contas do dia dividirem."""
        return replace(self, marks={})

    def mark_factor(self, asset: FixedIncomeAssetDTO, today: date) -> Decimal:
        """O fator de marcação do título; a curva do mercado e o fator de cada título calculam uma vez por dia."""
        if self.issuer_mark is not None:
            factor = self.issuer_mark(asset, today)
            if factor is not None:
                return factor
        marks = self.marks
        if marks is None:
            return mark_factor(asset, today, self.premium)
        curve_key = (
            asset.investment_type,
            asset.rate_index,
            asset.maturity_date,
            today,
        )
        factor_key = (*curve_key, asset.interest_rate)
        factor = marks.get(factor_key)
        if factor is None:
            if curve_key not in marks:
                marks[curve_key] = mark_curve(asset, today, self.premium)
            curve = marks[curve_key]
            # Sem curva do dia (tudo o que não é Tesouro de taxa) o título vale o acumulado: fator 1
            factor = marks[factor_key] = (
                Decimal(1)
                if curve is None
                else mark_factor(asset, today, self.premium, curve)
            )
        return factor


# Sem prêmio e com o dólar a R$ 1: o título vale a curva
NO_QUOTES = FixedIncomeQuotes()
