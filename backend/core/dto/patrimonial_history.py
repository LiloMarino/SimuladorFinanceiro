from datetime import date
from decimal import Decimal

from backend.core.dto.base import BaseDTO
from backend.core.enum import AssetClass


class PatrimonialHistoryDTO(BaseDTO):
    snapshot_date: date
    total_networth: Decimal
    total_equity: Decimal
    total_fixed: Decimal
    total_cash: Decimal
    total_contribution: Decimal
    total_debt: Decimal = Decimal(0)
    # O empréstimo da compra na margem, já descontado em `total_equity`
    margin_loan: Decimal = Decimal(0)
    # O valor das ações vendidas a descoberto, negativo, já somado em `total_equity`
    short_value: Decimal = Decimal(0)
    # As opções e futuros ao preço do dia e a garantia deles, já somados em `total_equity`
    derivative_value: Decimal = Decimal(0)
    derivative_guarantee: Decimal = Decimal(0)
    # O saldo das contas travadas (o FGTS), já somado em `total_networth`
    total_locked: Decimal = Decimal(0)
    # A renda variável por tipo; nula na leitura que não a carrega
    equity_by_class: dict[AssetClass, Decimal] | None = None


class PortfolioHistoryPointDTO(PatrimonialHistoryDTO):
    # Saldo inicial + aportes até o dia: a linha do "aportado" no gráfico da carteira
    total_provided: Decimal
