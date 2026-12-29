from datetime import date
from decimal import Decimal

from backend.core.dto.bank import BankClaimViewDTO
from backend.core.dto.base import BaseDTO
from backend.core.dto.fixed_income_position import FixedIncomePositionDTO
from backend.core.dto.position import PortfolioPositionDTO
from backend.core.dto.profession import LockedAssetDTO
from backend.core.dto.sector import SectorAllocationDTO


class HeldTickersDTO(BaseDTO):
    """Os ativos de renda variável que a conta tem, comprados ou vendidos a descoberto."""

    tickers: list[str]


class PortfolioDerivativesDTO(BaseDTO):
    """O que a conta possui em opções e contratos futuros: o valor das posições que somam e a garantia delas."""

    value: Decimal
    # Fração dos ativos
    networth_pct: Decimal


class PortfolioClaimsDTO(BaseDTO):
    """O que a conta tem a receber de bancos quebrados."""

    value: Decimal
    # Fração dos ativos
    networth_pct: Decimal
    items: list[BankClaimViewDTO]


class PortfolioDefaultClaimsDTO(BaseDTO):
    """O que os créditos de calote de debênture da conta valem no patrimônio."""

    value: Decimal
    # Fração dos ativos
    networth_pct: Decimal


class IncomeTaxRuleDTO(BaseDTO):
    """A alíquota de um conjunto de operações e a isenção dele."""

    rate: Decimal
    # O lucro é isento com as vendas do mês até este valor; nulo no conjunto sem isenção
    exemption_limit: Decimal | None


class IncomeTaxRulesDTO(BaseDTO):
    """O IR da renda variável por conjunto de operações."""

    # Ações, ETF, BDR e cota de gestora; a isenção é só das vendas de ações
    common: IncomeTaxRuleDTO
    day_trade: IncomeTaxRuleDTO
    fii: IncomeTaxRuleDTO
    crypto: IncomeTaxRuleDTO


class PortfolioDTO(BaseDTO):
    starting_cash: Decimal
    cash: Decimal
    total_networth: Decimal
    invested_value: Decimal
    variable_income_value: Decimal
    fixed_income_value: Decimal
    # Quanto a renda fixa de liquidez diária manda ao caixa se resgatada hoje, líquido
    fixed_income_redeemable: Decimal
    # Frações (0.25 = 25%): investido sobre os ativos; RV e RF sobre o investido
    invested_pct: Decimal
    variable_income_pct: Decimal
    fixed_income_pct: Decimal
    # Retorno sobre o capital aportado (caixa inicial + aportes mensais)
    capital_provided: Decimal
    total_return_value: Decimal
    total_return_pct: Decimal
    # Frações dos ativos em renda variável, renda fixa, caixa, saldo travado e opções e futuros (somam 1)
    variable_income_networth_pct: Decimal
    fixed_income_networth_pct: Decimal
    cash_pct: Decimal
    locked_networth_pct: Decimal
    # Cada patrimônio travado da profissão (o FGTS do CLT, o capital do Empreendedor), com a regra de saída; vazio nas outras profissões
    locked_assets: list[LockedAssetDTO]
    # O saldo das contas travadas do jogador: a soma dos patrimônios travados
    locked_value: Decimal
    # Nulo na conta sem opção nem contrato futuro
    derivatives: PortfolioDerivativesDTO | None = None
    # Nulo na conta sem valor a receber de banco quebrado
    bank_claims: PortfolioClaimsDTO | None = None
    # Nulo na conta sem crédito de calote aberto
    debenture_claims: PortfolioDefaultClaimsDTO | None = None
    # Patrimônio é sempre o líquido: o que se tem, menos o que se deve
    assets_value: Decimal
    debt: Decimal
    # IR da renda variável: o que já saiu do caixa e o apurado que ainda vai sair
    income_tax_paid: Decimal
    income_tax_due: Decimal
    # Vencimento do próximo DARF ainda não pago
    income_tax_due_date: date | None
    # Proventos recebidos na partida inteira e nos 12 meses-calendário até o mês de hoje
    dividends_total: Decimal
    dividends_12m: Decimal
    # Vendas de ações e de cripto no mês da simulação
    month_stock_sales: Decimal
    month_crypto_sales: Decimal
    # As alíquotas e isenções de hoje
    income_tax_rules: IncomeTaxRulesDTO
    variable_income: list[PortfolioPositionDTO]
    # Renda variável por setor e segmento; as frações são sobre a renda variável
    sectors: list[SectorAllocationDTO]
    # Número efetivo de setores (1 ÷ Σ fração²); sem ações, não existe
    effective_sectors: Decimal | None
    fixed_income: list[FixedIncomePositionDTO]
