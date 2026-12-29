from decimal import Decimal
from enum import Enum, StrEnum


# Nos dois tipos do título, o banco guarda o nome do membro e a API devolve o valor,
# que é o rótulo de tela
class FixedIncomeType(Enum):
    CDB = "CDB"
    LCI = "LCI"
    LCA = "LCA"
    TESOURO_DIRETO = "Tesouro Direto"
    DOLLAR_ACCOUNT = "Conta em dólar"
    DEBENTURE = "Debênture"
    INCENTIVIZED_DEBENTURE = "Debênture incentivada"


class RateIndexType(Enum):
    SELIC = "SELIC"
    IPCA = "IPCA"
    CDI = "CDI"
    PREFIXADO = "Prefixado"
    FED_FUNDS = "Fed Funds"


class CashflowEventType(Enum):
    DIVIDEND = "DIVIDEND"
    CONTRIBUTION = "CONTRIBUTION"
    TAX = "TAX"
    SALARY = "SALARY"
    # O salário a mais de dezembro, de quem o recebe na profissão
    THIRTEENTH_SALARY = "THIRTEENTH_SALARY"
    EXPENSE = "EXPENSE"
    UNEXPECTED_EXPENSE = "UNEXPECTED_EXPENSE"
    UNEXPECTED_INCOME = "UNEXPECTED_INCOME"
    OVERDRAFT_INTEREST = "OVERDRAFT_INTEREST"
    LOAN_PROCEEDS = "LOAN_PROCEEDS"
    LOAN_PAYMENT = "LOAN_PAYMENT"
    # A parcela do consignado do Servidor, descontada do salário na virada do mês
    PAYROLL_PAYMENT = "PAYROLL_PAYMENT"
    CAMPAIGN_CONTRIBUTION = "CAMPAIGN_CONTRIBUTION"
    CAMPAIGN_DONATION = "CAMPAIGN_DONATION"
    CAMPAIGN_ACTION = "CAMPAIGN_ACTION"
    PRESIDENT_LEGACY = "PRESIDENT_LEGACY"
    # Integralização em dinheiro: sai do caixa pessoal e entra no da gestora
    FUND_TRANSFER_OUT = "FUND_TRANSFER_OUT"
    FUND_TRANSFER_IN = "FUND_TRANSFER_IN"
    # Taxas da gestora: saem do caixa dela e entram no caixa pessoal do gestor
    FUND_MANAGEMENT_FEE = "FUND_MANAGEMENT_FEE"
    FUND_PERFORMANCE_FEE = "FUND_PERFORMANCE_FEE"
    FUND_MANAGEMENT_FEE_INCOME = "FUND_MANAGEMENT_FEE_INCOME"
    FUND_PERFORMANCE_FEE_INCOME = "FUND_PERFORMANCE_FEE_INCOME"
    # Venda da oferta pública das cotas: o dinheiro entra no caixa da gestora
    FUND_OFFER_PROCEEDS = "FUND_OFFER_PROCEEDS"
    # Comissão do Banqueiro de ofertas: sai da captação da gestora e entra no caixa pessoal dele
    OFFER_COMMISSION = "OFFER_COMMISSION"
    # Subscrição do formador de mercado: o dinheiro sintético entra no caixa da gestora
    FUND_MAKER_SUBSCRIPTION = "FUND_MAKER_SUBSCRIPTION"
    # Rendimento mensal da gestora: sai do caixa dela e chega aos cotistas como DIVIDEND
    FUND_DISTRIBUTION = "FUND_DISTRIBUTION"
    # Saída do cotista que votou contra a fusão: a gestora paga o patrimônio por cota das cotas dele
    FUND_MERGE_EXIT = "FUND_MERGE_EXIT"
    # O caixa da gestora incorporada passa à incorporadora na fusão
    FUND_MERGE_OUT = "FUND_MERGE_OUT"
    FUND_MERGE_IN = "FUND_MERGE_IN"
    # Lançamentos da profissão: a troca no meio da partida e a ação da mecânica, que deixa dinheiro no caixa (ação) ou tira dele (despesa)
    PROFESSION_SWITCHED = "PROFESSION_SWITCHED"
    PROFESSION_ACTION = "PROFESSION_ACTION"
    PROFESSION_EXPENSE = "PROFESSION_EXPENSE"
    # O saldo do FGTS e a multa de 40% que caem no caixa na demissão sorteada do CLT
    FGTS_WITHDRAWAL = "FGTS_WITHDRAWAL"
    # O rendimento do capital da empresa do Empreendedor, que cai no caixa como renda extra
    CAPITAL_INCOME = "CAPITAL_INCOME"
    # A parte do lucro que o Empreendedor reinveste: sai do caixa e vira capital da empresa
    CAPITAL_REINVESTMENT = "CAPITAL_REINVESTMENT"
    # Operação alavancada (venda a descoberto e compra com margem): o dinheiro que a garantia
    # prende e solta, o empréstimo da margem, o aluguel e o juro, e o provento que o vendido paga
    LEVERAGE_COLLATERAL_LOCK = "LEVERAGE_COLLATERAL_LOCK"
    LEVERAGE_COLLATERAL_RELEASE = "LEVERAGE_COLLATERAL_RELEASE"
    LEVERAGE_LOAN_PROCEEDS = "LEVERAGE_LOAN_PROCEEDS"
    LEVERAGE_LOAN_PAYMENT = "LEVERAGE_LOAN_PAYMENT"
    SHORT_RENTAL_PAID = "SHORT_RENTAL_PAID"
    SHORT_RENTAL_INCOME = "SHORT_RENTAL_INCOME"
    MARGIN_INTEREST = "MARGIN_INTEREST"
    SHORT_DIVIDEND_PAID = "SHORT_DIVIDEND_PAID"
    # Lançamentos de estado, sem movimento de caixa: a renda fixa que a garantia bloqueia e solta,
    # o juro somado ao empréstimo e as marcas do corte forçado
    LEVERAGE_FI_BLOCK = "LEVERAGE_FI_BLOCK"
    LEVERAGE_FI_UNBLOCK = "LEVERAGE_FI_UNBLOCK"
    LEVERAGE_LOAN_CAPITALIZED = "LEVERAGE_LOAN_CAPITALIZED"
    LEVERAGE_FORCED_BUYBACK = "LEVERAGE_FORCED_BUYBACK"
    LEVERAGE_FORCED_SALE = "LEVERAGE_FORCED_SALE"
    # Opções e contratos futuros: o preço pago e recebido pela opção (e a recompra que a
    # chamada de garantia força), o acerto do vencimento, a garantia que sai do caixa e
    # volta e o acerto diário do futuro
    OPTION_BUY = "OPTION_BUY"
    OPTION_SELL = "OPTION_SELL"
    OPTION_BUY_FORCED = "OPTION_BUY_FORCED"
    OPTION_EXPIRY_RECEIVED = "OPTION_EXPIRY_RECEIVED"
    OPTION_EXPIRY_PAID = "OPTION_EXPIRY_PAID"
    DERIVATIVE_GUARANTEE_LOCK = "DERIVATIVE_GUARANTEE_LOCK"
    DERIVATIVE_GUARANTEE_RELEASE = "DERIVATIVE_GUARANTEE_RELEASE"
    FUTURE_GAIN = "FUTURE_GAIN"
    FUTURE_LOSS = "FUTURE_LOSS"
    # Negociação de ativos: a compra e a venda pelo valor executado (com ativo e quantidade),
    # a venda que abre a descoberto e a compra que a recompra, as mesmas pernas quando o corte
    # forçado as faz, e a reserva de caixa que a ordem aberta segura
    STOCK_BUY = "STOCK_BUY"
    STOCK_SELL = "STOCK_SELL"
    STOCK_SHORT_SELL = "STOCK_SHORT_SELL"
    STOCK_COVER = "STOCK_COVER"
    STOCK_BUY_FORCED = "STOCK_BUY_FORCED"
    STOCK_SELL_FORCED = "STOCK_SELL_FORCED"
    ORDER_RESERVE = "ORDER_RESERVE"
    ORDER_RESERVE_REFUND = "ORDER_RESERVE_REFUND"
    # Renda fixa: a aplicação, o resgate pedido, o vencimento e o resgate que cobre o caixa
    FIXED_INCOME_INVEST = "FIXED_INCOME_INVEST"
    FIXED_INCOME_REDEEM = "FIXED_INCOME_REDEEM"
    FIXED_INCOME_MATURITY = "FIXED_INCOME_MATURITY"
    FIXED_INCOME_AUTO_REDEEM = "FIXED_INCOME_AUTO_REDEEM"
    # O caixa com que a conta entra na partida
    INITIAL_DEPOSIT = "INITIAL_DEPOSIT"
    # A fração que sobra do desdobramento numa classe de quantidade inteira vira venda ao fechamento
    SPLIT_FRACTION_SALE = "SPLIT_FRACTION_SALE"
    # Cotas de gestora: a subscrição pelo jogador e a recompra feita pela própria gestora
    FUND_SUBSCRIPTION = "FUND_SUBSCRIPTION"
    FUND_BUYBACK = "FUND_BUYBACK"
    # Ações de banco: a venda da oferta e a subscrição do formador no caixa do banco, a
    # preferência que o jogador paga e a recompra que o banco faz
    BANK_OFFER_PROCEEDS = "BANK_OFFER_PROCEEDS"
    BANK_MAKER_SUBSCRIPTION = "BANK_MAKER_SUBSCRIPTION"
    BANK_SUBSCRIPTION = "BANK_SUBSCRIPTION"
    BANK_BUYBACK = "BANK_BUYBACK"
    # Ações da empresa de um jogador, com as mesmas quatro pernas das do banco
    COMPANY_OFFER_PROCEEDS = "COMPANY_OFFER_PROCEEDS"
    COMPANY_MAKER_SUBSCRIPTION = "COMPANY_MAKER_SUBSCRIPTION"
    COMPANY_SUBSCRIPTION = "COMPANY_SUBSCRIPTION"
    COMPANY_BUYBACK = "COMPANY_BUYBACK"
    # Ajustes do console do modo debug
    DEBUG_DEPOSIT = "DEBUG_DEPOSIT"
    DEBUG_WITHDRAW = "DEBUG_WITHDRAW"
    # O aporte do Tesouro ao fundo soberano e o que sobra dele que volta ao Tesouro
    SOVEREIGN_FUND_CONTRIBUTION = "SOVEREIGN_FUND_CONTRIBUTION"
    SOVEREIGN_FUND_RETURN = "SOVEREIGN_FUND_RETURN"
    # A quebra da gestora zera o caixa dela: a corretora cobre o que ficou negativo ou
    # recolhe o que sobrou
    FUND_DEBT_ABSORBED = "FUND_DEBT_ABSORBED"
    FUND_CASH_SEIZED = "FUND_CASH_SEIZED"
    # O dia do banco de um jogador: os juros que entram, o custo de operar, o crédito dado e
    # devolvido, o dinheiro captado e devolvido, o imposto e o lucro pago aos acionistas
    BANK_INTEREST_INCOME = "BANK_INTEREST_INCOME"
    BANK_OPERATING_COST = "BANK_OPERATING_COST"
    BANK_LOAN_GRANTED = "BANK_LOAN_GRANTED"
    BANK_LOAN_REPAID = "BANK_LOAN_REPAID"
    BANK_DEPOSIT_RECEIVED = "BANK_DEPOSIT_RECEIVED"
    BANK_DEPOSIT_PAID = "BANK_DEPOSIT_PAID"
    BANK_TAX = "BANK_TAX"
    BANK_DIVIDEND = "BANK_DIVIDEND"
    # O aporte do dono no banco: sai do caixa pessoal e entra no do banco
    BANK_CAPITAL_OUT = "BANK_CAPITAL_OUT"
    BANK_CAPITAL_IN = "BANK_CAPITAL_IN"
    # O que quem aplicou num banco quebrado recebe: a garantia do FGC e a parte no rateio
    BANK_FGC_PAYMENT = "BANK_FGC_PAYMENT"
    BANK_LIQUIDATION_PAYMENT = "BANK_LIQUIDATION_PAYMENT"
    # O mês da empresa de um jogador: a venda, os custos, as fábricas, as multas dos
    # contratos, o imposto, o lucro pago aos sócios e a dívida captada e paga
    COMPANY_REVENUE = "COMPANY_REVENUE"
    COMPANY_MATERIAL = "COMPANY_MATERIAL"
    COMPANY_PAYROLL = "COMPANY_PAYROLL"
    COMPANY_QUALITY = "COMPANY_QUALITY"
    COMPANY_FACTORY_BUILT = "COMPANY_FACTORY_BUILT"
    COMPANY_FACTORY_CLOSED = "COMPANY_FACTORY_CLOSED"
    COMPANY_SEVERANCE = "COMPANY_SEVERANCE"
    COMPANY_FINE_PAID = "COMPANY_FINE_PAID"
    COMPANY_FINE_RECEIVED = "COMPANY_FINE_RECEIVED"
    COMPANY_TAX = "COMPANY_TAX"
    COMPANY_DIVIDEND = "COMPANY_DIVIDEND"
    COMPANY_DEBT_RAISED = "COMPANY_DEBT_RAISED"
    COMPANY_DEBT_PAID = "COMPANY_DEBT_PAID"
    # O aporte do dono na empresa: sai do caixa pessoal e entra no dela
    COMPANY_CAPITAL_OUT = "COMPANY_CAPITAL_OUT"
    COMPANY_CAPITAL_IN = "COMPANY_CAPITAL_IN"
    # O que o credor recebe de uma debênture em calote
    DEBENTURE_CLAIM_PAYMENT = "DEBENTURE_CLAIM_PAYMENT"

    @property
    def sign(self) -> int:
        """+1 quando o evento entra no caixa, -1 quando sai, 0 quando só registra estado: o valor gravado é sempre positivo."""
        return CASH_SIGN[self]

    @property
    def is_contribution(self) -> bool:
        """Conta no capital aportado do jogador, não no rendimento nem na perda."""
        return self in CONTRIBUTION_TYPES


CASH_SIGN: dict[CashflowEventType, int] = {
    CashflowEventType.DIVIDEND: 1,
    CashflowEventType.CONTRIBUTION: 1,
    CashflowEventType.TAX: -1,
    CashflowEventType.SALARY: 1,
    CashflowEventType.THIRTEENTH_SALARY: 1,
    CashflowEventType.EXPENSE: -1,
    CashflowEventType.UNEXPECTED_EXPENSE: -1,
    CashflowEventType.UNEXPECTED_INCOME: 1,
    CashflowEventType.OVERDRAFT_INTEREST: -1,
    CashflowEventType.LOAN_PROCEEDS: 1,
    CashflowEventType.LOAN_PAYMENT: -1,
    CashflowEventType.PAYROLL_PAYMENT: -1,
    CashflowEventType.CAMPAIGN_CONTRIBUTION: -1,
    CashflowEventType.CAMPAIGN_DONATION: -1,
    CashflowEventType.CAMPAIGN_ACTION: -1,
    CashflowEventType.PRESIDENT_LEGACY: 1,
    CashflowEventType.FUND_TRANSFER_OUT: -1,
    CashflowEventType.FUND_TRANSFER_IN: 1,
    CashflowEventType.FUND_MANAGEMENT_FEE: -1,
    CashflowEventType.FUND_PERFORMANCE_FEE: -1,
    CashflowEventType.FUND_MANAGEMENT_FEE_INCOME: 1,
    CashflowEventType.FUND_PERFORMANCE_FEE_INCOME: 1,
    CashflowEventType.FUND_OFFER_PROCEEDS: 1,
    CashflowEventType.OFFER_COMMISSION: 1,
    CashflowEventType.FUND_MAKER_SUBSCRIPTION: 1,
    CashflowEventType.FUND_DISTRIBUTION: -1,
    CashflowEventType.FUND_MERGE_EXIT: -1,
    CashflowEventType.FUND_MERGE_OUT: -1,
    CashflowEventType.FUND_MERGE_IN: 1,
    CashflowEventType.PROFESSION_SWITCHED: 1,
    CashflowEventType.PROFESSION_ACTION: 1,
    CashflowEventType.PROFESSION_EXPENSE: -1,
    CashflowEventType.FGTS_WITHDRAWAL: 1,
    CashflowEventType.CAPITAL_INCOME: 1,
    CashflowEventType.CAPITAL_REINVESTMENT: -1,
    CashflowEventType.LEVERAGE_COLLATERAL_LOCK: -1,
    CashflowEventType.LEVERAGE_COLLATERAL_RELEASE: 1,
    CashflowEventType.LEVERAGE_LOAN_PROCEEDS: 1,
    CashflowEventType.LEVERAGE_LOAN_PAYMENT: -1,
    CashflowEventType.SHORT_RENTAL_PAID: -1,
    CashflowEventType.SHORT_RENTAL_INCOME: 1,
    CashflowEventType.MARGIN_INTEREST: -1,
    CashflowEventType.SHORT_DIVIDEND_PAID: -1,
    CashflowEventType.LEVERAGE_FI_BLOCK: 0,
    CashflowEventType.LEVERAGE_FI_UNBLOCK: 0,
    CashflowEventType.LEVERAGE_LOAN_CAPITALIZED: 0,
    CashflowEventType.LEVERAGE_FORCED_BUYBACK: 0,
    CashflowEventType.LEVERAGE_FORCED_SALE: 0,
    CashflowEventType.OPTION_BUY: -1,
    CashflowEventType.OPTION_SELL: 1,
    CashflowEventType.OPTION_BUY_FORCED: -1,
    CashflowEventType.OPTION_EXPIRY_RECEIVED: 1,
    CashflowEventType.OPTION_EXPIRY_PAID: -1,
    CashflowEventType.DERIVATIVE_GUARANTEE_LOCK: -1,
    CashflowEventType.DERIVATIVE_GUARANTEE_RELEASE: 1,
    CashflowEventType.FUTURE_GAIN: 1,
    CashflowEventType.FUTURE_LOSS: -1,
    CashflowEventType.STOCK_BUY: -1,
    CashflowEventType.STOCK_SELL: 1,
    CashflowEventType.STOCK_SHORT_SELL: 1,
    CashflowEventType.STOCK_COVER: -1,
    CashflowEventType.STOCK_BUY_FORCED: -1,
    CashflowEventType.STOCK_SELL_FORCED: 1,
    CashflowEventType.ORDER_RESERVE: -1,
    CashflowEventType.ORDER_RESERVE_REFUND: 1,
    CashflowEventType.FIXED_INCOME_INVEST: -1,
    CashflowEventType.FIXED_INCOME_REDEEM: 1,
    CashflowEventType.FIXED_INCOME_MATURITY: 1,
    CashflowEventType.FIXED_INCOME_AUTO_REDEEM: 1,
    CashflowEventType.INITIAL_DEPOSIT: 1,
    CashflowEventType.SPLIT_FRACTION_SALE: 1,
    CashflowEventType.FUND_SUBSCRIPTION: -1,
    CashflowEventType.FUND_BUYBACK: -1,
    CashflowEventType.BANK_OFFER_PROCEEDS: 1,
    CashflowEventType.BANK_MAKER_SUBSCRIPTION: 1,
    CashflowEventType.BANK_SUBSCRIPTION: -1,
    CashflowEventType.BANK_BUYBACK: -1,
    CashflowEventType.COMPANY_OFFER_PROCEEDS: 1,
    CashflowEventType.COMPANY_MAKER_SUBSCRIPTION: 1,
    CashflowEventType.COMPANY_SUBSCRIPTION: -1,
    CashflowEventType.COMPANY_BUYBACK: -1,
    CashflowEventType.DEBUG_DEPOSIT: 1,
    CashflowEventType.DEBUG_WITHDRAW: -1,
    CashflowEventType.SOVEREIGN_FUND_CONTRIBUTION: 1,
    CashflowEventType.SOVEREIGN_FUND_RETURN: -1,
    CashflowEventType.FUND_DEBT_ABSORBED: 1,
    CashflowEventType.FUND_CASH_SEIZED: -1,
    CashflowEventType.BANK_INTEREST_INCOME: 1,
    CashflowEventType.BANK_OPERATING_COST: -1,
    CashflowEventType.BANK_LOAN_GRANTED: -1,
    CashflowEventType.BANK_LOAN_REPAID: 1,
    CashflowEventType.BANK_DEPOSIT_RECEIVED: 1,
    CashflowEventType.BANK_DEPOSIT_PAID: -1,
    CashflowEventType.BANK_TAX: -1,
    CashflowEventType.BANK_DIVIDEND: -1,
    CashflowEventType.BANK_CAPITAL_OUT: -1,
    CashflowEventType.BANK_CAPITAL_IN: 1,
    CashflowEventType.BANK_FGC_PAYMENT: 1,
    CashflowEventType.BANK_LIQUIDATION_PAYMENT: 1,
    CashflowEventType.COMPANY_REVENUE: 1,
    CashflowEventType.COMPANY_MATERIAL: -1,
    CashflowEventType.COMPANY_PAYROLL: -1,
    CashflowEventType.COMPANY_QUALITY: -1,
    CashflowEventType.COMPANY_FACTORY_BUILT: -1,
    CashflowEventType.COMPANY_FACTORY_CLOSED: 1,
    CashflowEventType.COMPANY_SEVERANCE: -1,
    CashflowEventType.COMPANY_FINE_PAID: -1,
    CashflowEventType.COMPANY_FINE_RECEIVED: 1,
    CashflowEventType.COMPANY_TAX: -1,
    CashflowEventType.COMPANY_DIVIDEND: -1,
    CashflowEventType.COMPANY_DEBT_RAISED: 1,
    CashflowEventType.COMPANY_DEBT_PAID: -1,
    CashflowEventType.COMPANY_CAPITAL_OUT: -1,
    CashflowEventType.COMPANY_CAPITAL_IN: 1,
    CashflowEventType.DEBENTURE_CLAIM_PAYMENT: 1,
}

# Os lançamentos que a operação alavancada de um ativo grava; o livro dela se refaz deles
LEVERAGE_STATE_TYPES = frozenset(
    {
        CashflowEventType.LEVERAGE_COLLATERAL_LOCK,
        CashflowEventType.LEVERAGE_COLLATERAL_RELEASE,
        CashflowEventType.LEVERAGE_LOAN_PROCEEDS,
        CashflowEventType.LEVERAGE_LOAN_PAYMENT,
        CashflowEventType.LEVERAGE_FI_BLOCK,
        CashflowEventType.LEVERAGE_FI_UNBLOCK,
        CashflowEventType.LEVERAGE_LOAN_CAPITALIZED,
    }
)

# Os lançamentos do livro mais os encargos pagos, que o cartão da operação soma
LEVERAGE_LEDGER_TYPES = LEVERAGE_STATE_TYPES | {
    CashflowEventType.SHORT_RENTAL_PAID,
    CashflowEventType.MARGIN_INTEREST,
    CashflowEventType.SHORT_DIVIDEND_PAID,
}

# Aporte, salário, legado do presidente, despesa e imprevisto (ruim ou bom) são o
# dinheiro da vida do jogador; o juro do cheque especial é perda dele, como o IR
CONTRIBUTION_TYPES = frozenset(
    {
        CashflowEventType.CONTRIBUTION,
        CashflowEventType.SALARY,
        CashflowEventType.THIRTEENTH_SALARY,
        CashflowEventType.PRESIDENT_LEGACY,
        CashflowEventType.EXPENSE,
        CashflowEventType.UNEXPECTED_EXPENSE,
        CashflowEventType.UNEXPECTED_INCOME,
    }
)

# Os lançamentos que são a perna de uma operação com um ativo: citam o ativo e a quantidade
CASHFLOW_TYPES_WITH_QUANTITY = frozenset(
    {
        CashflowEventType.ORDER_RESERVE,
        CashflowEventType.ORDER_RESERVE_REFUND,
        CashflowEventType.STOCK_BUY,
        CashflowEventType.STOCK_SELL,
        CashflowEventType.STOCK_BUY_FORCED,
        CashflowEventType.STOCK_SELL_FORCED,
        CashflowEventType.STOCK_SHORT_SELL,
        CashflowEventType.STOCK_COVER,
        CashflowEventType.SPLIT_FRACTION_SALE,
        CashflowEventType.FUND_SUBSCRIPTION,
        CashflowEventType.FUND_BUYBACK,
        CashflowEventType.BANK_SUBSCRIPTION,
        CashflowEventType.BANK_BUYBACK,
        CashflowEventType.COMPANY_SUBSCRIPTION,
        CashflowEventType.COMPANY_BUYBACK,
    }
)

# Os lançamentos da opção, que citam a ação sobre a qual ela é
OPTION_CASH_TYPES = frozenset(
    {
        CashflowEventType.OPTION_BUY,
        CashflowEventType.OPTION_SELL,
        CashflowEventType.OPTION_BUY_FORCED,
        CashflowEventType.OPTION_EXPIRY_RECEIVED,
        CashflowEventType.OPTION_EXPIRY_PAID,
    }
)

# Os lançamentos de opções e de contratos futuros, que citam o código do contrato
DERIVATIVE_CASH_TYPES = OPTION_CASH_TYPES | frozenset(
    {
        CashflowEventType.DERIVATIVE_GUARANTEE_LOCK,
        CashflowEventType.DERIVATIVE_GUARANTEE_RELEASE,
        CashflowEventType.FUTURE_GAIN,
        CashflowEventType.FUTURE_LOSS,
    }
)

# Os lançamentos que citam o ativo sem quantidade: o provento, a opção, o livro da operação
# alavancada e as marcas do corte forçado
CASHFLOW_TYPES_WITH_ASSET_ONLY = (
    frozenset(
        {
            CashflowEventType.DIVIDEND,
            CashflowEventType.SHORT_RENTAL_INCOME,
            CashflowEventType.LEVERAGE_FORCED_BUYBACK,
            CashflowEventType.LEVERAGE_FORCED_SALE,
        }
    )
    | LEVERAGE_LEDGER_TYPES
    | OPTION_CASH_TYPES
)

# O lançamento que a cobertura automática grava com o tipo do que ela vendeu
CASHFLOW_TYPES_WITH_COVERED_TYPE = frozenset(
    {CashflowEventType.FIXED_INCOME_AUTO_REDEEM}
)

# Cada coluna do lançamento que guarda o nome do que aconteceu na vida do jogador: o
# imprevisto, a nova profissão ou a ação da mecânica da profissão
CASHFLOW_TYPES_WITH_LIFE_EVENT = frozenset(
    {CashflowEventType.UNEXPECTED_EXPENSE, CashflowEventType.UNEXPECTED_INCOME}
)
CASHFLOW_TYPES_WITH_PROFESSION = frozenset({CashflowEventType.PROFESSION_SWITCHED})
CASHFLOW_TYPES_WITH_PROFESSION_ACTION = frozenset(
    {CashflowEventType.PROFESSION_ACTION, CashflowEventType.PROFESSION_EXPENSE}
)


class StatementDirection(Enum):
    """O sentido que o extrato filtra: tudo, só o que entrou no caixa ou só o que saiu dele."""

    ALL = "all"
    IN = "in"
    OUT = "out"


class OrderType(Enum):
    MARKET = "market"
    LIMIT = "limit"
    # Fica armada até o preço tocar o gatilho; então vira ordem a mercado (STOP) ou limitada (STOP_LIMIT)
    STOP = "stop"
    STOP_LIMIT = "stop_limit"


class TriggerDirection(Enum):
    """O lado do preço em que o gatilho da ordem stop dispara, contado a partir do preço do envio."""

    FALL = "fall"
    RISE = "rise"


class ExitLegMode(Enum):
    """Como o jogador dá o preço de uma perna da saída anexada à ordem de entrada."""

    # O preço em reais, que vale como está
    PRICE = "price"
    # O resultado em porcentagem sobre o preço médio da execução, conhecido só depois dela
    PERCENT = "percent"


class OrderAction(Enum):
    BUY = "buy"
    SELL = "sell"


class HouseResult(Enum):
    """O desfecho de uma recomendação do relatório da casa; sem desfecho ela segue em aberto."""

    # O preço bateu o alvo dentro do prazo
    HIT = "hit"
    # O prazo fechou sem o preço tocar o alvo
    MISS = "miss"


class OrderOwner(Enum):
    """Quem pôs a ordem no livro."""

    PLAYER = "player"
    # Jogador sem pessoa por trás (robô da sala)
    BOT = "bot"
    # A conta de uma gestora, operada pelo gestor
    FUND = "fund"
    FUND_MAKER = "fund_maker"
    # A liquidez do mercado simulado
    MARKET = "market"
    # A oferta pública das cotas de uma gestora
    FUND_ISSUER = "fund_issuer"


class OrderStatus(Enum):
    EXECUTED = "executed"
    PARTIAL = "partial"
    PENDING = "pending"
    CANCELED = "canceled"


class EquityEventType(Enum):
    BUY = "BUY"
    SELL = "SELL"
    # Desdobramento, grupamento ou bonificação: `quantity` é a variação de cotas, sem preço
    SPLIT = "SPLIT"
    # Venda da fração que sobra do desdobramento numa classe sem fração
    FRACTION_SELL = "FRACTION_SELL"
    # Integralização de ações na gestora: a posição muda de carteira, sem venda e sem DARF
    TRANSFER_IN = "TRANSFER_IN"
    TRANSFER_OUT = "TRANSFER_OUT"
    # Fusão de gestoras: a posição muda de carteira ou vira cota da incorporadora, sem venda e sem DARF
    MERGE_IN = "MERGE_IN"
    MERGE_OUT = "MERGE_OUT"
    # Estado do empréstimo das ações da posição, sem quantidade nem preço: ligado no dia do
    # pedido, devolução pedida no dia do pedido e devolvida no pregão em que as ações voltam
    LENDING_ON = "LENDING_ON"
    LENDING_RETURN_REQUESTED = "LENDING_RETURN_REQUESTED"
    LENDING_RETURNED = "LENDING_RETURNED"

    @property
    def quantity_sign(self) -> int:
        """+1 quando o evento soma cotas à posição, -1 quando tira: `quantity` é sempre positiva, salvo no SPLIT."""
        return QUANTITY_SIGN[self]

    @property
    def is_trade(self) -> bool:
        """Compra ou venda de verdade; o desdobramento e a transferência só mexem na quantidade."""
        return self not in NON_TRADE_EQUITY_TYPES


QUANTITY_SIGN: dict[EquityEventType, int] = {
    EquityEventType.BUY: 1,
    EquityEventType.SELL: -1,
    # A variação já vem com o sinal: negativa no grupamento
    EquityEventType.SPLIT: 1,
    EquityEventType.FRACTION_SELL: -1,
    EquityEventType.TRANSFER_IN: 1,
    EquityEventType.TRANSFER_OUT: -1,
    EquityEventType.MERGE_IN: 1,
    EquityEventType.MERGE_OUT: -1,
    # O estado do empréstimo não mexe na quantidade
    EquityEventType.LENDING_ON: 0,
    EquityEventType.LENDING_RETURN_REQUESTED: 0,
    EquityEventType.LENDING_RETURNED: 0,
}

NON_TRADE_EQUITY_TYPES = frozenset(
    {
        EquityEventType.SPLIT,
        EquityEventType.TRANSFER_IN,
        EquityEventType.TRANSFER_OUT,
        EquityEventType.MERGE_IN,
        EquityEventType.MERGE_OUT,
        EquityEventType.LENDING_ON,
        EquityEventType.LENDING_RETURN_REQUESTED,
        EquityEventType.LENDING_RETURNED,
    }
)


class LeveragedSide(Enum):
    """O lado de uma operação alavancada: a venda a descoberto ou a compra com margem."""

    SHORT = "short"
    MARGIN = "margin"


class Currency(Enum):
    BRL = "BRL"
    USD = "USD"


class AssetOrigin(Enum):
    """De onde vem o ativo: o internacional anda com o dólar da partida, o nacional com a bolsa daqui."""

    DOMESTIC = "DOMESTIC"
    FOREIGN = "FOREIGN"


class OptionKind(Enum):
    """A opção de compra (call) e a opção de venda (put)."""

    CALL = "CALL"
    PUT = "PUT"

    @property
    def label(self) -> str:
        """O nome como o jogador lê, com a sigla do mercado ao lado."""
        if self is OptionKind.CALL:
            return "opção de compra (call)"
        return "opção de venda (put)"


class FutureContract(Enum):
    """O minicontrato futuro: o da bolsa, sobre o Ibovespa, e o do dólar."""

    INDEX = "INDEX"
    DOLLAR = "DOLLAR"

    @property
    def label(self) -> str:
        if self is FutureContract.INDEX:
            return "mini da bolsa"
        return "mini do dólar"


class DerivativeEventType(Enum):
    """O que aconteceu com uma posição em opção ou contrato futuro."""

    # A ordem do jogador
    OPTION_TRADE = "OPTION_TRADE"
    FUTURE_TRADE = "FUTURE_TRADE"
    # O fechamento que o jogo faz: chamada sem dinheiro, quebra ou fusão da gestora
    OPTION_FORCED_CLOSE = "OPTION_FORCED_CLOSE"
    FUTURE_FORCED_CLOSE = "FUTURE_FORCED_CLOSE"
    OPTION_EXPIRY = "OPTION_EXPIRY"
    FUTURE_EXPIRY = "FUTURE_EXPIRY"
    # O ajuste de provento, desdobramento ou grupamento: a posição sai de uma série e entra na outra
    OPTION_ADJUSTMENT = "OPTION_ADJUSTMENT"
    # O acerto diário do futuro
    FUTURE_SETTLEMENT = "FUTURE_SETTLEMENT"
    # A garantia refeita
    GUARANTEE = "GUARANTEE"
    # O que faltou de garantia ou de acerto e abriu a chamada
    CALL = "CALL"
    # A posição que passa de uma gestora para outra na fusão
    TRANSFER = "TRANSFER"


class AssetClass(Enum):
    STOCK = "STOCK"
    FII = "FII"
    ETF = "ETF"
    BDR = "BDR"
    CRYPTO = "CRYPTO"
    # Cota de gestora
    FUND = "FUND"
    # Ação do banco de um jogador
    BANK = "BANK"
    # Ação da empresa de um jogador
    COMPANY = "COMPANY"

    @property
    def tax_class(self) -> "AssetClass":
        """A classe cujas regras de imposto o papel segue: a ação de banco e a de empresa de jogador são ações."""
        if self in (AssetClass.BANK, AssetClass.COMPANY):
            return AssetClass.STOCK
        return self

    @property
    def fractional(self) -> bool:
        """Só a cripto negocia fração de unidade."""
        return self is AssetClass.CRYPTO

    @property
    def leasable(self) -> bool:
        """O que a B3 aluga: ações, FII, ETF e BDR; a venda a descoberto, a margem e o aluguel só valem aqui."""
        return self in (
            AssetClass.STOCK,
            AssetClass.FII,
            AssetClass.ETF,
            AssetClass.BDR,
        )


# As classes do papel das entidades de jogador: nascem na partida, sem série no mercado real
VENTURE_ASSET_CLASSES = frozenset(
    {AssetClass.FUND, AssetClass.BANK, AssetClass.COMPANY}
)


class SimulationStatus(Enum):
    PAUSED = "PAUSED"
    FINISHED = "FINISHED"


class VictoryCriterion(Enum):
    SCORE = "SCORE"
    RETURN = "RETURN"
    NETWORTH = "NETWORTH"
    SHARPE = "SHARPE"


class GameType(Enum):
    """O que decide a partida: o critério de vitória (Clássica) ou chegar a uma meta de patrimônio."""

    CLASSIC = "CLASSIC"
    GOAL_RACE = "GOAL_RACE"
    FINANCIAL_INDEPENDENCE = "FINANCIAL_INDEPENDENCE"
    # Da expansão Governo & Política: vence o partido com mais capital político
    POLITICAL = "POLITICAL"
    # Da expansão Gestoras: vence o último jogador de pé; perder a assembleia da própria gestora elimina
    FUND_TAKEOVER = "FUND_TAKEOVER"

    @property
    def has_goal(self) -> bool:
        """A partida acaba quando alguém chega a um patrimônio-alvo."""
        return self in (GameType.GOAL_RACE, GameType.FINANCIAL_INDEPENDENCE)

    @property
    def has_independence_goal(self) -> bool:
        """A meta é a do viver de renda: sai do orçamento de vida e sobe com a despesa."""
        return self is GameType.FINANCIAL_INDEPENDENCE


class BacktestPriceImpact(Enum):
    """Os níveis do impacto de preço que o backtest oferece: desligado, ou um dos dois ajustes prontos."""

    OFF = "OFF"
    REALISTIC = "REALISTIC"
    STRONG = "STRONG"


class PresetRuleGroup(Enum):
    """As regras de um preset agrupadas como o painel as mostra."""

    PERIOD = "PERIOD"
    STARTING_CASH = "STARTING_CASH"
    MONTHLY_CONTRIBUTION = "MONTHLY_CONTRIBUTION"
    GROUPING = "GROUPING"
    GAME_TYPE = "GAME_TYPE"
    VICTORY = "VICTORY"
    GOAL = "GOAL"
    LIFE = "LIFE"
    ASSISTANCES = "ASSISTANCES"
    MARKET = "MARKET"
    LEVERAGE = "LEVERAGE"
    EXPANSIONS = "EXPANSIONS"


class AchievementCategory(Enum):
    FIRST_STEPS = "FIRST_STEPS"
    WEALTH = "WEALTH"
    MARKET = "MARKET"
    MATCH = "MATCH"
    CAREER = "CAREER"
    GOVERNMENT = "GOVERNMENT"
    FUNDS = "FUNDS"
    BANK = "BANK"
    COMPANIES = "COMPANIES"
    SECRET = "SECRET"  # noqa: S105


class AchievementIcon(Enum):
    """O ícone da conquista; o front desenha cada valor com um ícone do `lucide-react` ou um próprio."""

    SHOPPING_CART = "SHOPPING_CART"
    LANDMARK = "LANDMARK"
    HAND_COINS = "HAND_COINS"
    HAMMER = "HAMMER"
    TRENDING_UP = "TRENDING_UP"
    GEM = "GEM"
    CROWN = "CROWN"
    EGG = "EGG"
    CLOUD_LIGHTNING = "CLOUD_LIGHTNING"
    SNOWFLAKE = "SNOWFLAKE"
    PERCENT = "PERCENT"
    TARGET = "TARGET"
    SHIELD_CHECK = "SHIELD_CHECK"
    TROPHY = "TROPHY"
    USERS = "USERS"
    FLAG = "FLAG"
    ROCKET = "ROCKET"
    HOURGLASS = "HOURGLASS"
    SUNRISE = "SUNRISE"
    FLAME = "FLAME"
    CHART_CANDLESTICK = "CHART_CANDLESTICK"
    RECEIPT = "RECEIPT"
    ZAP = "ZAP"
    LAYERS = "LAYERS"
    MOUNTAIN = "MOUNTAIN"
    HANDSHAKE = "HANDSHAKE"
    TELESCOPE = "TELESCOPE"
    MEDAL = "MEDAL"
    FISH = "FISH"
    SHIELD = "SHIELD"
    BANKNOTE = "BANKNOTE"
    EYE = "EYE"
    SPARKLES = "SPARKLES"
    TRENDING_DOWN = "TRENDING_DOWN"
    SNAIL = "SNAIL"
    VOTE = "VOTE"
    SKULL = "SKULL"
    HEART = "HEART"
    BUILDING = "BUILDING"
    BRIEFCASE = "BRIEFCASE"
    SWORDS = "SWORDS"
    GRADUATION_CAP = "GRADUATION_CAP"
    TRIANGLE_ALERT = "TRIANGLE_ALERT"
    BABY = "BABY"
    SCALE = "SCALE"
    MOON = "MOON"
    CHAMELEON = "CHAMELEON"
    SNOWBALL = "SNOWBALL"
    ROAD_ROLLER = "ROAD_ROLLER"
    TIGHTROPE = "TIGHTROPE"
    CHECKERED_FLAG = "CHECKERED_FLAG"
    WHALE = "WHALE"
    UNICORN = "UNICORN"
    WOLF = "WOLF"
    ROAD = "ROAD"
    SPADE = "SPADE"
    WAVES_LADDER = "WAVES_LADDER"
    COINS = "COINS"
    DROPLETS = "DROPLETS"
    BADGE_CHECK = "BADGE_CHECK"
    BIKE = "BIKE"
    RADIO = "RADIO"
    CAT = "CAT"
    WAREHOUSE = "WAREHOUSE"
    TICKET = "TICKET"
    CREDIT_CARD = "CREDIT_CARD"
    VAULT = "VAULT"
    CASTLE = "CASTLE"
    HEART_PULSE = "HEART_PULSE"
    LIFE_BUOY = "LIFE_BUOY"
    PARTY_POPPER = "PARTY_POPPER"
    PIGGY_BANK = "PIGGY_BANK"
    WIND = "WIND"
    ORBIT = "ORBIT"
    FACTORY = "FACTORY"
    AWARD = "AWARD"
    UMBRELLA = "UMBRELLA"
    CALENDAR_CHECK = "CALENDAR_CHECK"


class AchievementUnit(Enum):
    """Como o progresso da conquista é escrito: dinheiro, contagem, meses, dias ou pontos."""

    BRL = "BRL"
    COUNT = "COUNT"
    MONTHS = "MONTHS"
    DAYS = "DAYS"
    POINTS = "POINTS"


class AchievementTerm(Enum):
    """Termo do jogo que a descrição de uma conquista cita e a tela explica; o front tem a explicação de cada um."""

    WELFARE = "welfare"
    CLT = "clt"
    RETIREE = "retiree"
    LANDLORD = "landlord"
    ENTREPRENEUR = "entrepreneur"
    EXPORTER = "exporter"
    BANK_EMPLOYEE = "bank_employee"
    HOSTILE_TAKEOVER = "hostile_takeover"
    PERFORMANCE_FEE = "performance_fee"
    SALE_TAX_EXEMPTION = "sale_tax_exemption"
    MARGIN_BUY = "margin_buy"
    BASEL = "basel"
    RECESSION = "recession"
    PUT = "put"
    COVERED_CALL = "covered_call"
    FUTURE_CONTRACT = "future_contract"


class LifeEventEffect(Enum):
    # Sai do caixa o múltiplo da despesa mensal do dia
    CASH_OUT = "CASH_OUT"
    # O salário do mês seguinte não entra
    SKIP_NEXT_SALARY = "SKIP_NEXT_SALARY"
    # Entra no caixa o múltiplo da despesa mensal do dia
    CASH_IN = "CASH_IN"


class LifeEventFamily(Enum):
    """O grupo do imprevisto, cuja frequência o anfitrião regula no lobby."""

    EXPENSES = "EXPENSES"
    INCOME = "INCOME"
    GOOD = "GOOD"


class LifeFrequency(Enum):
    """O quanto uma família de imprevistos sai: multiplica a chance dos tipos dela."""

    OFF = "OFF"
    RARE = "RARE"
    NORMAL = "NORMAL"
    FREQUENT = "FREQUENT"

    @property
    def multiplier(self) -> float:
        return _LIFE_FREQUENCY_MULTIPLIERS[self]


_LIFE_FREQUENCY_MULTIPLIERS = {
    LifeFrequency.OFF: 0.0,
    LifeFrequency.RARE: 0.5,
    LifeFrequency.NORMAL: 1.0,
    LifeFrequency.FREQUENT: 2.0,
}


class SalaryMode(Enum):
    """Como a renda da vida financeira se divide: o mesmo salário para todos ou uma profissão para cada jogador."""

    EQUAL = "EQUAL"
    PROFESSIONS = "PROFESSIONS"


class Profession(Enum):
    """A profissão do jogador; cada uma pertence a um grupo do eleitorado."""

    CLT = "CLT"
    PUBLIC_SERVANT = "PUBLIC_SERVANT"
    ENTREPRENEUR = "ENTREPRENEUR"
    RETIREE = "RETIREE"
    WELFARE = "WELFARE"
    LANDLORD = "LANDLORD"
    EXPORTER = "EXPORTER"
    BANKER = "BANKER"
    FREELANCER = "FREELANCER"
    BROKER = "BROKER"
    HEIR = "HEIR"
    NEW_GRADUATE = "NEW_GRADUATE"
    ADMINISTRATOR = "ADMINISTRATOR"
    # Profissões das expansões: só existem na sala com a expansão ligada
    COMMISSIONED = "COMMISSIONED"
    OFFERS_BANKER = "OFFERS_BANKER"


class IncomeLoss(Enum):
    """O que a demissão sorteada do mês faz com a renda de quem está exposto a ela."""

    # O salário do mês seguinte não entra
    LAYOFF = "LAYOFF"
    # Só a renda do bico do mês seguinte não entra
    GIG_LOSS = "GIG_LOSS"
    # A renda dos clientes do mês seguinte não entra
    NO_CLIENTS = "NO_CLIENTS"


class LifeHistorySort(Enum):
    DATE = "date"
    TYPE = "type"
    DESCRIPTION = "description"
    AMOUNT = "amount"
    CASH = "cash"


class LifeHistoryCategory(Enum):
    """Os filtros do histórico da vida financeira."""

    UNEXPECTED = "UNEXPECTED"
    LAYOFF = "LAYOFF"
    OVERDRAFT = "OVERDRAFT"
    # Mudanças de salário, despesa e juro com a origem na economia da partida
    BUDGET = "BUDGET"
    # A troca de profissão e as ações da mecânica dela
    PROFESSION = "PROFESSION"


class LifeHistoryKind(Enum):
    UNEXPECTED_EXPENSE = "UNEXPECTED_EXPENSE"
    UNEXPECTED_INCOME = "UNEXPECTED_INCOME"
    LAYOFF = "LAYOFF"
    OVERDRAFT_STARTED = "OVERDRAFT_STARTED"
    OVERDRAFT_ENDED = "OVERDRAFT_ENDED"
    # Soma do juro cobrado por pregão no mês
    OVERDRAFT_INTEREST = "OVERDRAFT_INTEREST"
    SALARY_READJUSTED = "SALARY_READJUSTED"
    EXPENSE_READJUSTED = "EXPENSE_READJUSTED"
    SALARY_TAX_CHANGED = "SALARY_TAX_CHANGED"
    OVERDRAFT_RATE_CHANGED = "OVERDRAFT_RATE_CHANGED"
    PROFESSION_SWITCHED = "PROFESSION_SWITCHED"
    PROFESSION_ACTION = "PROFESSION_ACTION"
    FGTS_WITHDRAWAL = "FGTS_WITHDRAWAL"


class PlayerGrouping(Enum):
    """Como a sala compete: cada um por si ou em equipes."""

    INDIVIDUAL = "INDIVIDUAL"
    TEAMS = "TEAMS"


class PlayerKind(Enum):
    """Quem está por trás de um jogador da partida: uma pessoa, um bot, uma gestora, um banco, uma empresa ou o Fundo Soberano."""

    HUMAN = "HUMAN"
    BOT = "BOT"
    FUND = "FUND"
    SOVEREIGN_FUND = "SOVEREIGN_FUND"
    BANK = "BANK"
    COMPANY = "COMPANY"


# A pessoa é o único jogador com usuário (conta)
PLAYER_KINDS_WITH_USER = frozenset({PlayerKind.HUMAN})

# O bot é o único jogador com apelido próprio; o da pessoa mora no usuário
PLAYER_KINDS_WITH_OWN_NICKNAME = frozenset({PlayerKind.BOT})

# Os jogadores que têm cor, equipe e partido; a gestora, o banco, a empresa e o Fundo Soberano não têm
PLAYER_KINDS_WITH_COLOR = frozenset({PlayerKind.HUMAN, PlayerKind.BOT})


class BankCreditLine(Enum):
    """A linha do crédito que o banco de um jogador dá ao público."""

    PERSONAL = "PERSONAL"
    MORTGAGE = "MORTGAGE"
    RURAL = "RURAL"


class BankBreakReason(Enum):
    """Por que o banco quebrou."""

    NO_CASH = "NO_CASH"
    DEADLINE = "DEADLINE"
    NEGATIVE_EQUITY = "NEGATIVE_EQUITY"


class BankProduct(Enum):
    """O título que o banco de um jogador emite para captar."""

    DAILY_CDB = "DAILY_CDB"
    TERM_CDB = "TERM_CDB"
    LCI = "LCI"
    LCA = "LCA"


class BigBank(StrEnum):
    """Os bancos de verdade do país, que emitem títulos de renda fixa e disputam o ranking
    de crédito com os bancos dos jogadores."""

    CAIXA = "Caixa"
    ITAU = "Itaú"
    BANCO_DO_BRASIL = "Banco do Brasil"
    BRADESCO = "Bradesco"
    SANTANDER = "Santander"
    SICREDI = "Sicredi"
    BTG_PACTUAL = "BTG Pactual"
    NUBANK = "Nubank"
    SAFRA = "Banco Safra"
    C6 = "C6 Bank"
    INTER = "Banco Inter"
    XP = "XP"
    PAN = "Banco Pan"
    PICPAY = "PicPay"


class CompanySector(Enum):
    """O setor da empresa de um jogador: decide o indicador que move a procura e os custos."""

    RETAIL = "RETAIL"
    BUILDER = "BUILDER"
    EXPORTER = "EXPORTER"
    INDUSTRY = "INDUSTRY"


class CompanySalesLimit(Enum):
    """O que segurou a venda do mês: a procura, a capacidade das fábricas ou o caixa."""

    DEMAND = "DEMAND"
    CAPACITY = "CAPACITY"
    CASH = "CASH"


class SupplyContractStatus(Enum):
    """Onde está um contrato de fornecimento entre duas empresas."""

    PROPOSED = "PROPOSED"
    ACTIVE = "ACTIVE"
    REFUSED = "REFUSED"
    FINISHED = "FINISHED"
    BROKEN = "BROKEN"


class DebentureKind(Enum):
    """A debênture comum, com imposto de renda, e a incentivada, isenta para quem aplica."""

    COMMON = "COMMON"
    INCENTIVIZED = "INCENTIVIZED"


class PreparationKind(Enum):
    """O que o jogador prepara no lobby para a campanha: fundar um partido, entrar no de outro ou nada."""

    FOUND = "FOUND"
    JOIN = "JOIN"
    NONE = "NONE"
    # Convidar o vice escolhido e retirar o convite ou o vice já aceito
    INVITE_VICE = "INVITE_VICE"
    WITHDRAW_VICE = "WITHDRAW_VICE"


class FundPreparationKind(Enum):
    """O que o jogador prepara no lobby para a expansão Gestoras: fundar a própria gestora ou ficar sem."""

    FOUND = "FOUND"
    NONE = "NONE"


class VentureKind(Enum):
    """O tipo de negócio que o jogador prepara no lobby e funda no 1º dia."""

    FUND = "fund"
    BANK = "bank"
    COMPANY = "company"


class FundPreparationComanagerStatus(Enum):
    """Em que pé está o convite de co-gestão do lobby: esperando resposta, aceito ou recusado."""

    INVITED = "INVITED"
    ACCEPTED = "ACCEPTED"
    DECLINED = "DECLINED"


class TeamNaming(Enum):
    """Como a equipe é chamada: pelo nome da cor (Índigo) ou pelo número."""

    COLOR = "COLOR"
    NUMBER = "NUMBER"


class PlayerActivity(Enum):
    """O que o jogador está fazendo na sala: a tela em que está, ou fora da aba do jogo."""

    LOBBY = "lobby"
    IMPORT_ASSETS = "import_assets"
    COMPARE_SIMULATIONS = "compare_simulations"
    MATCH_RESULT = "match_result"
    SETTINGS = "settings"
    # Qualquer outra tela
    MENUS = "menus"
    AWAY = "away"


class FixedIncomeEventType(Enum):
    BUY = "BUY"
    REDEEM = "REDEEM"
    # Integralização de título na gestora: o título muda de carteira, sem resgate
    TRANSFER_IN = "TRANSFER_IN"
    TRANSFER_OUT = "TRANSFER_OUT"
    # O emissor quebrou: o título sai da carteira e vira valor a receber
    LIQUIDATION = "LIQUIDATION"
    # O valor a receber pago: o que chegou, antes do imposto retido
    SETTLEMENT = "SETTLEMENT"


class CreditEventType(Enum):
    CONTRACT = "CONTRACT"
    INSTALLMENT_PAID = "INSTALLMENT_PAID"
    INSTALLMENT_LATE = "INSTALLMENT_LATE"
    OVERDUE_PAID = "OVERDUE_PAID"
    PREPAYMENT = "PREPAYMENT"
    PAYOFF = "PAYOFF"
    # O consignado do Servidor: a contratação e a parcela que sai do salário
    PAYROLL_CONTRACT = "PAYROLL_CONTRACT"
    PAYROLL_INSTALLMENT = "PAYROLL_INSTALLMENT"
    # A baixa do empréstimo que a corretora absorve na quebra da gestora
    WRITE_OFF = "WRITE_OFF"


class LoanKind(Enum):
    """O tipo do empréstimo: o crédito comum, com nota, ou o consignado do Servidor, sem nota."""

    CREDIT = "CREDIT"
    PAYROLL = "PAYROLL"


class PrepaymentMode(Enum):
    """O que a amortização faz com a sobra: encurta o prazo ou reduz a parcela."""

    SHORTEN_TERM = "SHORTEN_TERM"
    REDUCE_INSTALLMENT = "REDUCE_INSTALLMENT"


class CreditGrade(Enum):
    """Nota de risco do jogador, da melhor (AAA) à que fecha o crédito (D)."""

    AAA = "AAA"
    AA = "AA"
    A = "A"
    BBB = "BBB"
    BB = "BB"
    B = "B"
    CCC = "CCC"
    D = "D"


class IndicatorSeries(Enum):
    CDI = "CDI"
    SELIC = "SELIC"
    IPCA = "IPCA"
    IBOV = "IBOV"
    # Crescimento real do PIB em 4 trimestres e taxa de desemprego, ambos em %
    GDP_GROWTH = "GDP_GROWTH"
    UNEMPLOYMENT = "UNEMPLOYMENT"
    # Dólar comercial (venda) em reais: converte o preço dos ativos cotados em dólar e é a
    # história do dólar da partida
    PTAX = "PTAX"
    # A mediana do Focus (a pesquisa semanal do Banco Central com as projeções do mercado),
    # em % como publicada: a SELIC da próxima reunião, o IPCA de 12 meses e o PIB e o
    # câmbio do ano
    FOCUS_SELIC = "FOCUS_SELIC"
    FOCUS_IPCA = "FOCUS_IPCA"
    FOCUS_GDP = "FOCUS_GDP"
    FOCUS_FX = "FOCUS_FX"
    # Fed Funds, o juro básico americano, em % ao ano: rende a conta em dólar
    FED_FUNDS = "FED_FUNDS"
    # Preço dos imóveis (IVG-R, valores de garantia dos imóveis residenciais financiados),
    # reajuste do aluguel (IGP-M) e Taxa Referencial (TR, rende o FGTS), todos em % ao mês:
    # o IVG-R guarda a variação de cada mês sobre o anterior, não o número-índice
    IVG_R = "IVG_R"
    IGP_M = "IGP_M"
    TR = "TR"

    @property
    def is_macro(self) -> bool:
        """Série da economia, do país ou do exterior: mostrada na Central, fora do mercado e do período da partida."""
        return self.follows_ipca or self in (
            IndicatorSeries.GDP_GROWTH,
            IndicatorSeries.UNEMPLOYMENT,
            IndicatorSeries.PTAX,
            IndicatorSeries.FED_FUNDS,
        )

    @property
    def follows_ipca(self) -> bool:
        """O futuro gerado dela leva o valor do mesmo mês histórico sorteado do IPCA."""
        return self in (
            IndicatorSeries.IVG_R,
            IndicatorSeries.IGP_M,
            IndicatorSeries.TR,
        )

    @property
    def is_monthly(self) -> bool:
        """Série em % ao mês, um valor por mês datado no dia 1."""
        return self is IndicatorSeries.IPCA or self.follows_ipca

    @property
    def has_generated_future(self) -> bool:
        """O gerador cria o futuro dela: o PIB, o desemprego e o dólar seguem o modelo da partida e o Focus não tem futuro; o Fed Funds e as que seguem o IPCA são da economia e ganham o futuro mesmo assim."""
        return (
            self is IndicatorSeries.FED_FUNDS
            or self.follows_ipca
            or not (self.is_macro or self.is_expectation)
        )

    @property
    def is_expectation(self) -> bool:
        """Projeção do mercado (Focus): mostrada na Central, fora da camada, do gerador e do período da partida."""
        return self in (
            IndicatorSeries.FOCUS_SELIC,
            IndicatorSeries.FOCUS_IPCA,
            IndicatorSeries.FOCUS_GDP,
            IndicatorSeries.FOCUS_FX,
        )


class DataOrigin(Enum):
    REAL = "REAL"
    GENERATED = "GENERATED"


class CorporateEventKind(Enum):
    SPLIT = "SPLIT"
    DIVIDEND = "DIVIDEND"


class MarketRegime(Enum):
    """Bioma de um trecho do mercado, pelo tercil da volatilidade do Ibovespa."""

    CALM = "CALM"
    NORMAL = "NORMAL"
    AGITATED = "AGITATED"


class StrategyLogKind(Enum):
    """Linha do registro da estratégia: uma ordem ou uma mudança de modo."""

    ORDER = "order"
    ENABLED = "enabled"
    SWITCHED = "switched"
    PARAMS = "params"
    DISABLED = "disabled"
    ERROR = "error"
    ERROR_SEEN = "error_seen"
    RESUMED = "resumed"


class StrategyAction(Enum):
    BUY = "buy"
    SELL = "sell"
    CANCEL = "cancel"
    INVEST = "invest"
    REDEEM = "redeem"
    TAKE_LOAN = "take_loan"
    PREPAY_LOAN = "prepay_loan"
    PAYOFF_LOAN = "payoff_loan"
    PAY_OVERDUE = "pay_overdue"


class StrategyOrderStatus(Enum):
    EXECUTED = "executed"
    PARTIAL = "partial"
    OPEN = "open"
    CANCELED = "canceled"
    REFUSED = "refused"


class StrategyGroup(Enum):
    REFERENCE = "reference"
    TACTIC = "tactic"


class StrategyParamKind(Enum):
    INT = "int"
    PERCENT = "percent"
    TICKER = "ticker"
    TICKERS = "tickers"
    TARGETS = "targets"
    BOOLEAN = "boolean"
    CHOICE = "choice"


class AssetRule(Enum):
    """A regra com que o automático escolhe as ações que opera."""

    MOST_TRADED = "most_traded"
    TOP_RETURN = "top_return"
    LOW_VOLATILITY = "low_volatility"
    TOP_DIVIDENDS = "top_dividends"
    ONE_PER_SECTOR = "one_per_sector"
    CUSTOM = "custom"


class TargetKind(StrEnum):
    """O instrumento de um alvo do rebalanceamento por meta; o alvo gravado sem tipo é uma ação. O alvo viaja como JSON puro, então o tipo é texto."""

    STOCK = "stock"
    DAILY_CDI = "daily_cdi"
    TREASURY_SELIC = "treasury_selic"
    TREASURY_PREFIXED = "treasury_prefixed"
    TREASURY_IPCA = "treasury_ipca"
    DOLLAR_ACCOUNT = "dollar_account"
    RULE_STOCKS = "rule_stocks"


class StrategyPresetLevel(Enum):
    """A dificuldade de um preset de estratégia: o quanto ele rende contra o 100% CDI nos futuros de teste."""

    EASY = "easy"
    MEDIUM = "medium"
    HARD = "hard"
    VERY_HARD = "very_hard"
    LEGENDARY = "legendary"


class StrategyView(Enum):
    """O bloco que a página mostra no detalhe da estratégia."""

    SIGNAL = "signal"
    RANKING = "ranking"
    ALLOCATION = "allocation"
    THERMOMETER = "thermometer"
    NONE = "none"


class SignalLineStyle(Enum):
    PRICE = "price"
    FAST = "fast"
    SLOW = "slow"
    CHANNEL = "channel"
    OSCILLATOR = "oscillator"


class SignalPane(Enum):
    PRICE = "price"
    OSCILLATOR = "oscillator"


class InitialAccount(Enum):
    """A conta do governo no primeiro dia: a dívida real com receita igual ao gasto, ou com o déficit real."""

    PLAYABLE = "PLAYABLE"
    REALISTIC = "REALISTIC"


class SelicControl(Enum):
    """Quem decide a SELIC: o Banco Central autônomo, pela história, ou o governo, nas reuniões do Copom."""

    AUTONOMOUS = "AUTONOMOUS"
    GOVERNMENT = "GOVERNMENT"


class GovernmentIntensity(Enum):
    """O tamanho do efeito que cada medida do governo tem na economia: metade, o real ou o dobro."""

    SOFT = "SOFT"
    REAL = "REAL"
    EXAGGERATED = "EXAGGERATED"

    @property
    def factor(self) -> Decimal:
        return {
            GovernmentIntensity.SOFT: Decimal("0.5"),
            GovernmentIntensity.REAL: Decimal(1),
            GovernmentIntensity.EXAGGERATED: Decimal(2),
        }[self]


class StateLever(Enum):
    """O preço que o governo segura numa estatal: combustível, energia ou o crédito dos bancos."""

    FUEL = "FUEL"
    ENERGY = "ENERGY"
    BANK = "BANK"


class StateControl(Enum):
    """O degrau do controle de preço: quantos por cento a estatal segura o preço abaixo do que ele seria."""

    NONE = "NONE"
    P5 = "P5"
    P10 = "P10"
    P15 = "P15"
    P20 = "P20"

    @property
    def percent(self) -> int:
        return {
            StateControl.NONE: 0,
            StateControl.P5: 5,
            StateControl.P10: 10,
            StateControl.P15: 15,
            StateControl.P20: 20,
        }[self]


class DividendPolicy(Enum):
    """Quanto do lucro a estatal paga ao acionista: reinveste, paga o normal ou espreme."""

    REINVEST = "REINVEST"
    NORMAL = "NORMAL"
    SQUEEZE = "SQUEEZE"


class StateCompanySize(Enum):
    """O porte da estatal fundada, pelo valor de mercado inicial."""

    SMALL = "SMALL"
    MEDIUM = "MEDIUM"
    LARGE = "LARGE"

    @property
    def billions(self) -> int:
        return {
            StateCompanySize.SMALL: 30,
            StateCompanySize.MEDIUM: 100,
            StateCompanySize.LARGE: 300,
        }[self]


class StateCompanyOrigin(Enum):
    """De onde a estatal veio: da base importada ou fundada pelo governo na partida."""

    IMPORTED = "IMPORTED"
    FOUNDED = "FOUNDED"


class StateCompanyStatus(Enum):
    """Onde a estatal está: com o governo, em oferta de privatização ou já vendida."""

    ACTIVE = "ACTIVE"
    PRIVATIZING = "PRIVATIZING"
    PRIVATIZED = "PRIVATIZED"


class StateMovementKind(Enum):
    """O que o painel das estatais conta nos movimentos recentes."""

    FOUNDED = "FOUNDED"
    PRIVATIZATION_OPENED = "PRIVATIZATION_OPENED"
    PRIVATIZED = "PRIVATIZED"
    CONTROL_SET = "CONTROL_SET"
    CONTROL_RELEASED = "CONTROL_RELEASED"
    DIVIDEND_POLICY_SET = "DIVIDEND_POLICY_SET"


class StateMonthReason(Enum):
    """Por que um mês da estatal fundada tem ou não dividendo."""

    PAID = "PAID"
    LOSS = "LOSS"
    FOUNDING = "FOUNDING"
    PRIVATIZED = "PRIVATIZED"


class SovereignFlowKind(Enum):
    """O que move dinheiro entre o Fundo Soberano e o Tesouro: o aporte entra no fundo, a venda e o dividendo voltam."""

    CONTRIBUTION = "CONTRIBUTION"
    SALE = "SALE"
    DIVIDEND = "DIVIDEND"


class ComputerDifficulty(Enum):
    """A verba de cada partido do computador, em múltiplo do fundo público que ele recebe."""

    EASY = "EASY"
    NORMAL = "NORMAL"
    HARD = "HARD"

    @property
    def budget_factor(self) -> Decimal:
        return {
            ComputerDifficulty.EASY: Decimal("0.5"),
            ComputerDifficulty.NORMAL: Decimal(1),
            ComputerDifficulty.HARD: Decimal("1.5"),
        }[self]


class GovernmentEventType(Enum):
    """Tudo o que muda o estado político da partida; o estado é o replay desses eventos."""

    PARTY_FOUNDED = "PARTY_FOUNDED"
    COMPUTER_PARTY_ADDED = "COMPUTER_PARTY_ADDED"
    COMPUTER_PARTY_REMOVED = "COMPUTER_PARTY_REMOVED"
    PARTY_JOINED = "PARTY_JOINED"
    PARTY_LEFT = "PARTY_LEFT"
    MEMBER_EXPELLED = "MEMBER_EXPELLED"
    CONTRIBUTION_SET = "CONTRIBUTION_SET"
    TICKET_SET = "TICKET_SET"
    VICE_INVITED = "VICE_INVITED"
    VICE_WITHDRAWN = "VICE_WITHDRAWN"
    VICE_ANSWERED = "VICE_ANSWERED"
    CAMPAIGN_SPENT = "CAMPAIGN_SPENT"
    # A sobra do caixa do partido vira propaganda nos 6 grupos
    CAMPAIGN_LEFTOVER = "CAMPAIGN_LEFTOVER"
    DONATION_MADE = "DONATION_MADE"
    # Ação avulsa de campanha (TV, evento, comício ou ataque) com o dado já rolado
    CAMPAIGN_ACTION = "CAMPAIGN_ACTION"
    ELECTION_ROUND = "ELECTION_ROUND"
    TERM_STARTED = "TERM_STARTED"
    MEASURE_PROPOSED = "MEASURE_PROPOSED"
    MEASURE_WITHDRAWN = "MEASURE_WITHDRAWN"
    MEASURE_VOTED = "MEASURE_VOTED"
    APPROVAL_MEASURED = "APPROVAL_MEASURED"
    IMPEACHED = "IMPEACHED"
    # A chapa anuncia, troca ou retira promessas
    PROMISES_SET = "PROMISES_SET"
    # Com as chapas fechadas, metade do efeito das promessas em vigor passa a pesar no voto
    PROMISES_WEIGHED = "PROMISES_WEIGHED"
    # O balanço do fim do mandato: o que cada promessa cumpriu deixa afinidade e rejeição
    PROMISES_SETTLED = "PROMISES_SETTLED"
    # Entre os turnos: o partido eliminado declara apoio a um finalista, ou neutralidade
    RUNOFF_ENDORSED = "RUNOFF_ENDORSED"
    # Entre os turnos: a contribuição única de um filiado do finalista
    RUNOFF_CONTRIBUTION = "RUNOFF_CONTRIBUTION"
    # Entre os turnos: a pesquisa semanal, com o voto exato do dia
    RUNOFF_POLL = "RUNOFF_POLL"
    # A casa de 101 cadeiras, eleita no 1º turno com o presidente
    HOUSE_ELECTED = "HOUSE_ELECTED"
    # O líder orienta a bancada numa votação
    BLOC_GUIDED = "BLOC_GUIDED"
    # O líder muda a regra de orientação de um valor
    GUIDANCE_RULE_SET = "GUIDANCE_RULE_SET"
    # O pedido de impeachment abre e, no dia de votação, a casa decide
    IMPEACHMENT_REQUESTED = "IMPEACHMENT_REQUESTED"
    IMPEACHMENT_VOTED = "IMPEACHMENT_VOTED"
    # O governo propõe um acordo de apoio por emenda e o partido responde, ou o prazo vence
    DEAL_PROPOSED = "DEAL_PROPOSED"
    DEAL_ANSWERED = "DEAL_ANSWERED"
    # O governo cancela a proposta antes da resposta
    DEAL_WITHDRAWN = "DEAL_WITHDRAWN"
    # Um dos lados rompe o acordo em vigor
    DEAL_BROKEN = "DEAL_BROKEN"
    # O presidente tira a pasta do partido aliado, que segue na base
    MINISTER_DISMISSED = "MINISTER_DISMISSED"
    # O ministro entrega o cargo e o partido segue na base
    MINISTER_RESIGNED = "MINISTER_RESIGNED"
    # O que cada jogador preparou no lobby, guardado até a campanha abrir; lista vazia é "aplicado"
    PARTIES_PREPARED = "PARTIES_PREPARED"
    # O presidente marca a SELIC da próxima reunião do Copom; nula desmarca
    SELIC_SET = "SELIC_SET"
    # A reunião do Copom fixa a SELIC, com a credibilidade do Banco Central depois dela
    SELIC_DECIDED = "SELIC_DECIDED"
    # O presidente dá a ordem de uma estatal: o controle de preço e a política de dividendos
    STATE_ORDER_SET = "STATE_ORDER_SET"
    # A virada do mês põe em vigor as ordens dadas durante ele
    STATE_ORDERS_IN_FORCE = "STATE_ORDERS_IN_FORCE"
    # A fundação aprovada de uma estatal não achou ticker livre na vigência
    STATE_COMPANY_FOUNDING_FAILED = "STATE_COMPANY_FOUNDING_FAILED"
    # O Fundo Soberano compra fatia de gestora de aliado: o eleitorado rejeita o governo
    SOVEREIGN_FAVORITISM = "SOVEREIGN_FAVORITISM"
    # O fundador propõe a federação a outro partido, retira a proposta ou o outro responde
    FEDERATION_PROPOSED = "FEDERATION_PROPOSED"
    FEDERATION_WITHDRAWN = "FEDERATION_WITHDRAWN"
    FEDERATION_ANSWERED = "FEDERATION_ANSWERED"
    # Um dos partidos sai antes do prazo e a federação se desfaz para os dois
    FEDERATION_LEFT = "FEDERATION_LEFT"
    # O mandato da federação acaba na posse
    FEDERATION_ENDED = "FEDERATION_ENDED"
    # O fechamento do mês das contas públicas: dívida bruta e resultado primário
    BUDGET_MEASURED = "BUDGET_MEASURED"


class ElectionPhase(Enum):
    """Onde a partida está no ciclo eleitoral."""

    # Antes da campanha abrir: o governo é do computador e nada muda
    BEFORE_CAMPAIGN = "BEFORE_CAMPAIGN"
    # Partidos, chapas e verba abertos, até o 1º turno
    CAMPAIGN = "CAMPAIGN"
    # Entre os turnos: a partida pausa no resultado e quem ficou de fora pode doar
    BETWEEN_ROUNDS = "BETWEEN_ROUNDS"
    # Eleito, esperando a posse de 1º de janeiro
    AWAITING_TERM = "AWAITING_TERM"
    # Governo empossado, até a campanha da eleição seguinte
    TERM = "TERM"


class VicePhase(Enum):
    NONE = "NONE"
    # Convidado, ainda sem resposta
    PENDING = "PENDING"
    ACCEPTED = "ACCEPTED"
    # Recusou o convite desta chapa
    DECLINED = "DECLINED"


class PauseReason(Enum):
    """Por que a partida está parada; o host pausa, e o calendário do governo também."""

    HOST = "HOST"
    CAMPAIGN_OPENED = "CAMPAIGN_OPENED"
    FIRST_ROUND_RESULT = "FIRST_ROUND_RESULT"
    RUNOFF_RESULT = "RUNOFF_RESULT"
    IMPEACHMENT = "IMPEACHMENT"


class GovernmentNoticeKind(Enum):
    """O que o aviso em tempo real conta; o front escolhe o toast pelo tipo."""

    UPDATED = "UPDATED"
    # Uma pesquisa nova entrou no histórico (mensal ou semanal do 2º turno); o mapa recarrega
    POLL_PUBLISHED = "POLL_PUBLISHED"
    CAMPAIGN_OPENED = "CAMPAIGN_OPENED"
    TICKETS_CLOSING = "TICKETS_CLOSING"
    ELECTION_EVE = "ELECTION_EVE"
    PARTY_FOUNDED = "PARTY_FOUNDED"
    EXPELLED = "EXPELLED"
    VICE_INVITED = "VICE_INVITED"
    VICE_ANSWERED = "VICE_ANSWERED"
    # O vice convidado aceitou outra chapa, ou o fundador retirou o convite
    VICE_TAKEN = "VICE_TAKEN"
    VICE_WITHDRAWN = "VICE_WITHDRAWN"
    DONATION = "DONATION"
    ELECTION_RESULT = "ELECTION_RESULT"
    TERM_STARTED = "TERM_STARTED"
    MEASURE_PROPOSED = "MEASURE_PROPOSED"
    MEASURE_WITHDRAWN = "MEASURE_WITHDRAWN"
    MEASURE_VOTED = "MEASURE_VOTED"
    MEASURE_IN_FORCE = "MEASURE_IN_FORCE"
    IMPEACHMENT = "IMPEACHMENT"
    IMPEACHMENT_WARNING = "IMPEACHMENT_WARNING"
    MONTH_CLOSED = "MONTH_CLOSED"
    CAMPAIGN_ACTION = "CAMPAIGN_ACTION"
    PROMISES_SET = "PROMISES_SET"
    PROMISES_SETTLED = "PROMISES_SETTLED"
    ENDORSEMENT = "ENDORSEMENT"
    HOUSE_ELECTED = "HOUSE_ELECTED"
    IMPEACHMENT_REQUESTED = "IMPEACHMENT_REQUESTED"
    IMPEACHMENT_VOTED = "IMPEACHMENT_VOTED"
    DEAL_PROPOSED = "DEAL_PROPOSED"
    DEAL_ANSWERED = "DEAL_ANSWERED"
    DEAL_BROKEN = "DEAL_BROKEN"
    DEAL_ENDED = "DEAL_ENDED"
    # A bancada saiu da base porque o governo recusou a cobrança por aprovação baixa
    DEAL_LEFT = "DEAL_LEFT"
    MINISTER_DISMISSED = "MINISTER_DISMISSED"
    MINISTER_RESIGNED = "MINISTER_RESIGNED"
    FEDERATION_PROPOSED = "FEDERATION_PROPOSED"
    FEDERATION_ANSWERED = "FEDERATION_ANSWERED"
    FEDERATION_LEFT = "FEDERATION_LEFT"
    # A proposta caiu porque um dos partidos fechou federação com outro
    FEDERATION_TAKEN = "FEDERATION_TAKEN"


class CampaignActionKind(Enum):
    """As quatro ações avulsas que um filiado dispara na campanha."""

    # Todos os grupos de uma vez, com dois dados (vale o maior)
    TV = "TV"
    # Um grupo; também repara um pouco da rejeição do partido nele
    EVENT = "EVENT"
    # Um grupo, barato, com os extremos do dado dobrados
    RALLY = "RALLY"
    # Um grupo e um partido rival: tira apoio do rival
    ATTACK = "ATTACK"


class DiceBand(Enum):
    """A faixa em que o d20 de uma ação caiu."""

    DISASTER = "DISASTER"
    WEAK = "WEAK"
    NORMAL = "NORMAL"
    GOOD = "GOOD"
    VIRAL = "VIRAL"


class CampaignEntryKind(Enum):
    """O que uma linha do histórico de campanha do partido conta."""

    TV = "TV"
    EVENT = "EVENT"
    RALLY = "RALLY"
    ATTACK = "ATTACK"
    BASE_BUDGET = "BASE_BUDGET"
    # Ataque que outro partido fez ao partido de quem vê: sem o dado do rival
    ATTACK_RECEIVED = "ATTACK_RECEIVED"


class MeasureKind(Enum):
    """O que uma medida muda: um imposto geral, a regra de um setor ou segmento ou um gasto público."""

    # Alíquota do ganho comum nas vendas de ações
    STOCK_PROFIT_RATE = "STOCK_PROFIT_RATE"
    DAY_TRADE_RATE = "DAY_TRADE_RATE"
    # Teto mensal de vendas de ações com ganho isento; zero acaba com a isenção
    STOCK_EXEMPTION = "STOCK_EXEMPTION"
    # Tabela única: a mesma alíquota em qualquer prazo
    FIXED_INCOME_TABLE = "FIXED_INCOME_TABLE"
    LCI_LCA_RATE = "LCI_LCA_RATE"
    # Os impostos que financiam o gasto-base: a alíquota efetiva de cada base do país
    CONSUMPTION_TAX_RATE = "CONSUMPTION_TAX_RATE"
    CORPORATE_INCOME_TAX_RATE = "CORPORATE_INCOME_TAX_RATE"
    # A CSLL que o banco paga sobre o lucro além do IR das empresas
    BANK_CSLL_RATE = "BANK_CSLL_RATE"
    PERSONAL_INCOME_TAX_RATE = "PERSONAL_INCOME_TAX_RATE"
    PAYROLL_TAX_RATE = "PAYROLL_TAX_RATE"
    SECTOR_EXEMPT = "SECTOR_EXEMPT"
    # A alíquota do ganho do setor, guardada como a distância da geral (negativa abaixo dela)
    SECTOR_TAX = "SECTOR_TAX"
    # Gasto público: o auxílio, as obras e o custeio em fração do PIB por ano, os reajustes em fração ao ano
    WELFARE_SPENDING = "WELFARE_SPENDING"
    SERVANT_RAISE = "SERVANT_RAISE"
    RETIREE_RAISE = "RETIREE_RAISE"
    PUBLIC_WORKS = "PUBLIC_WORKS"
    OPERATING_COST = "OPERATING_COST"
    # Estatais: fundar uma empresa nova ou vender uma que o governo já tem
    FOUND_STATE_COMPANY = "FOUND_STATE_COMPANY"
    PRIVATIZE_STATE_COMPANY = "PRIVATIZE_STATE_COMPANY"
    # Fundo Soberano: o aporte em reais que o Congresso aprova e que cai inteiro no caixa do fundo
    CONTRIBUTE_SOVEREIGN_FUND = "CONTRIBUTE_SOVEREIGN_FUND"

    @property
    def is_sector(self) -> bool:
        return self in (MeasureKind.SECTOR_EXEMPT, MeasureKind.SECTOR_TAX)

    @property
    def is_spending(self) -> bool:
        return self in (
            MeasureKind.WELFARE_SPENDING,
            MeasureKind.SERVANT_RAISE,
            MeasureKind.RETIREE_RAISE,
            MeasureKind.PUBLIC_WORKS,
            MeasureKind.OPERATING_COST,
        )

    @property
    def is_state_company(self) -> bool:
        return self in (
            MeasureKind.FOUND_STATE_COMPANY,
            MeasureKind.PRIVATIZE_STATE_COMPANY,
        )

    @property
    def is_state_measure(self) -> bool:
        """As medidas do Estado empresário: não mexem em imposto, em valor do eleitor nem na fila de gasto."""
        return self.is_state_company or self is MeasureKind.CONTRIBUTE_SOVEREIGN_FUND


class Ministry(Enum):
    """A pasta que o governo entrega a um partido da base: o líder dele vira ministro e propõe as medidas dela."""

    INFRASTRUCTURE = "INFRASTRUCTURE"
    SOCIAL_DEVELOPMENT = "SOCIAL_DEVELOPMENT"
    MANAGEMENT = "MANAGEMENT"
    PENSIONS = "PENSIONS"

    @property
    def kinds(self) -> tuple[MeasureKind, ...]:
        """As medidas da pasta."""
        match self:
            case Ministry.INFRASTRUCTURE:
                return (MeasureKind.PUBLIC_WORKS,)
            case Ministry.SOCIAL_DEVELOPMENT:
                return (MeasureKind.WELFARE_SPENDING,)
            case Ministry.MANAGEMENT:
                return (MeasureKind.OPERATING_COST, MeasureKind.SERVANT_RAISE)
            case Ministry.PENSIONS:
                return (MeasureKind.RETIREE_RAISE,)

    @classmethod
    def of(cls, kind: MeasureKind) -> "Ministry | None":
        """A pasta a que a medida pertence; nula na que só o presidente propõe."""
        return next((m for m in cls if kind in m.kinds), None)


class EffectPhase(Enum):
    """Onde está o efeito de uma medida de gasto na economia."""

    # A medida foi aprovada e ainda não vale
    WAITING = "WAITING"
    # Vale e o efeito ainda enche
    RISING = "RISING"
    # Passou do cheio e cai pela metade a cada meia-vida
    FALLING = "FALLING"
    # Restou tão pouco que já não pesa
    FADED = "FADED"


class EconomyLink(Enum):
    """Uma ligação da economia interligada: o desvio da partida contra a história que mexe nas séries."""

    # Desemprego abaixo da história empurra a inflação (curva de Phillips)
    PHILLIPS = "PHILLIPS"
    # O prêmio de risco da dívida acima da história derruba a bolsa e sobe o dólar
    FISCAL_RISK = "FISCAL_RISK"
    # O dólar da partida acima da história sobe a inflação (o importado encarece) e levanta o ativo internacional
    DOLLAR = "DOLLAR"
    # O PIB acima da história levanta a bolsa
    GDP = "GDP"
    # O juro real abaixo da história sobe a inflação, com defasagem de até um ano
    REAL_RATE = "REAL_RATE"
    # A SELIC que o governo fixou acima da história derruba a bolsa
    SELIC = "SELIC"
    # A inflação acima do limiar tira crescimento
    INFLATION_BRAKE = "INFLATION_BRAKE"
    # O prêmio de risco acima da história encarece o crédito e tira crescimento
    CROWDING_OUT = "CROWDING_OUT"
    # O imposto sobre o consumo acima do padrão sobe a inflação na hora
    CONSUMPTION_TAX = "CONSUMPTION_TAX"
    # O IR das empresas acima do padrão tira lucro e derruba a bolsa
    CORPORATE_TAX = "CORPORATE_TAX"
    # A contribuição sobre a folha acima do padrão encarece contratar e sobe o desemprego
    PAYROLL_TAX = "PAYROLL_TAX"
    # As ordens e a fundação das estatais seguram o IPCA, mexem no crédito e empurram o PIB
    STATE_COMPANIES = "STATE_COMPANIES"


class MeasureStatus(Enum):
    QUEUED = "QUEUED"
    # Aprovada, esperando a vigência ou já valendo
    APPROVED = "APPROVED"
    REJECTED = "REJECTED"
    WITHDRAWN = "WITHDRAWN"
    # A fila não votada sai quando o governo muda
    DROPPED = "DROPPED"


class DealStatus(Enum):
    """Onde está um acordo de apoio por emenda entre o governo e a bancada de um partido."""

    # Proposto, esperando a resposta do partido
    PENDING = "PENDING"
    # Aceito: a bancada orienta Sim e a emenda corre até o fim do prazo
    ACTIVE = "ACTIVE"
    DECLINED = "DECLINED"
    # O governo cancelou a proposta antes da resposta
    WITHDRAWN = "WITHDRAWN"
    # Um dos lados rompeu o acordo em vigor
    BROKEN = "BROKEN"
    # Encerrado antes do prazo sem quebra: o governo mudou
    CUT = "CUT"


class FederationStatus(Enum):
    """Onde está uma federação partidária depois de formada."""

    # De pé: concorre junta e, no prazo, vale no Congresso
    ACTIVE = "ACTIVE"
    # Um dos partidos saiu antes do prazo: desfeita na hora para os dois
    LEFT = "LEFT"
    # O prazo acabou na posse
    ENDED = "ENDED"


class FederationProposalStatus(Enum):
    """Onde está a proposta de federação."""

    OPEN = "OPEN"
    WITHDRAWN = "WITHDRAWN"
    DECLINED = "DECLINED"
    ACCEPTED = "ACCEPTED"
    # O outro partido se federou antes da resposta
    VOID = "VOID"


class DealBreaker(Enum):
    """Quem rompeu o acordo; APPROVAL é a saída da bancada depois da cobrança recusada, sem rejeição para ninguém."""

    GOVERNMENT = "GOVERNMENT"
    ALLY = "ALLY"
    APPROVAL = "APPROVAL"


class ApprovalFactorKind(Enum):
    """O que empurra o alvo de satisfação de um grupo; BASE é o ponto neutro."""

    BASE = "BASE"
    INFLATION = "INFLATION"
    REAL_RATE = "REAL_RATE"
    STOCKS = "STOCKS"
    UNEMPLOYMENT = "UNEMPLOYMENT"
    RISK_PREMIUM = "RISK_PREMIUM"
    MEASURE = "MEASURE"
    # A obra direcionada a um setor em que o presidente tem ações
    FAVORITISM = "FAVORITISM"


class PromiseState(Enum):
    """Como uma promessa está diante do que vale hoje na política do país."""

    # Chegou ao alvo
    FULFILLED = "FULFILLED"
    # Andou parte do caminho até o alvo
    IN_PROGRESS = "IN_PROGRESS"
    # Nada mudou desde o anúncio
    UNTOUCHED = "UNTOUCHED"
    # A política andou no sentido oposto ao do alvo
    CONTRARY = "CONTRARY"


class GroupVerdict(Enum):
    """Como um grupo fecha o mês: acima da faixa neutra aprova, abaixo reprova."""

    APPROVES = "APPROVES"
    NEUTRAL = "NEUTRAL"
    REPROVES = "REPROVES"


class VoterGroup(Enum):
    """Os grupos em que o eleitorado se divide; cada um vota pelo que acha de cada partido."""

    INVESTORS = "INVESTORS"
    ENTREPRENEURS = "ENTREPRENEURS"
    FORMAL_WORKERS = "FORMAL_WORKERS"
    PUBLIC_SERVANTS = "PUBLIC_SERVANTS"
    RETIREES = "RETIREES"
    WELFARE = "WELFARE"


class BrazilState(Enum):
    """As 27 unidades da federação (26 estados e o Distrito Federal), pela sigla da UF."""

    AC = "AC"
    AL = "AL"
    AP = "AP"
    AM = "AM"
    BA = "BA"
    CE = "CE"
    DF = "DF"
    ES = "ES"
    GO = "GO"
    MA = "MA"
    MT = "MT"
    MS = "MS"
    MG = "MG"
    PA = "PA"
    PB = "PB"
    PR = "PR"
    PE = "PE"
    PI = "PI"
    RJ = "RJ"
    RN = "RN"
    RS = "RS"
    RO = "RO"
    RR = "RR"
    SC = "SC"
    SP = "SP"
    SE = "SE"
    TO = "TO"


class Region(Enum):
    """As 5 regiões do IBGE; o código é por extenso porque SE já é a UF de Sergipe."""

    NORTH = "NORTH"
    NORTHEAST = "NORTHEAST"
    MIDWEST = "MIDWEST"
    SOUTHEAST = "SOUTHEAST"
    SOUTH = "SOUTH"


class PlaceKind(Enum):
    """Um lugar do mapa é um estado ou uma região."""

    STATE = "STATE"
    REGION = "REGION"


class TimelineYearStatus(Enum):
    """Como um ano de eleição aparece no seletor da linha do tempo do mapa."""

    DONE = "DONE"
    CURRENT = "CURRENT"
    # A campanha ainda não abriu
    UPCOMING = "UPCOMING"


class TimelinePointKind(Enum):
    """Os quatro tipos de ponto da régua: a pesquisa mensal, o 1º turno, a pesquisa semanal e o 2º turno."""

    POLL = "POLL"
    FIRST_ROUND = "FIRST_ROUND"
    RUNOFF_POLL = "RUNOFF_POLL"
    RUNOFF = "RUNOFF"


class MilestoneKind(Enum):
    """O que um marco da linha do tempo junta: promessas, ações de campanha ou alianças."""

    PROMISE = "PROMISE"
    CAMPAIGN = "CAMPAIGN"
    ALLIANCE = "ALLIANCE"


class VoterValue(Enum):
    """As bandeiras de um partido e os eixos do perfil dele."""

    FREE_MARKET = "FREE_MARKET"
    SOCIAL_JUSTICE = "SOCIAL_JUSTICE"
    STABILITY = "STABILITY"
    DEVELOPMENT = "DEVELOPMENT"
    SAVER_PROTECTION = "SAVER_PROTECTION"
    PUBLIC_SERVICE = "PUBLIC_SERVICE"


class GroupReading(Enum):
    """Um resultado do governo que o grupo de eleitores lê."""

    INFLATION = "INFLATION"
    REAL_RATE = "REAL_RATE"
    STOCKS = "STOCKS"
    CAPITAL_GAINS_TAX = "CAPITAL_GAINS_TAX"
    UNEMPLOYMENT = "UNEMPLOYMENT"
    RISK_PREMIUM = "RISK_PREMIUM"


class SummaryKind(Enum):
    """O que o resumo entregue na virada do período conta."""

    YEAR_REVIEW = "YEAR_REVIEW"


class NewsSection(Enum):
    """A seção do jornal da partida; a ordem é a da importância numa rajada."""

    ECONOMY = "ECONOMY"
    COMPANIES = "COMPANIES"
    POLITICS = "POLITICS"
    HISTORY = "HISTORY"
    RUMORS = "RUMORS"


class NewsType(Enum):
    """Um tipo de manchete do jornal; cada um tem seção, texto e nível padrão no registro."""

    ELECTION_CALENDAR = "ELECTION_CALENDAR"
    # Abertura da campanha: a janela abre no centro da tela para todos
    CAMPAIGN_OPENED = "CAMPAIGN_OPENED"
    # Resultado de turno e impeachment: a sala pausa e a janela abre para todos
    ELECTION_RESULT = "ELECTION_RESULT"
    # Eventos raros: abrem a janela central por padrão, sem pausar a sala
    CAMPAIGN_ACTION = "CAMPAIGN_ACTION"
    NAMED_PROGRAM = "NAMED_PROGRAM"
    PARTY_RUPTURE = "PARTY_RUPTURE"
    TERM_STARTED = "TERM_STARTED"
    MEASURE_PROPOSED = "MEASURE_PROPOSED"
    MEASURE_VOTED = "MEASURE_VOTED"
    PARTY_LIFE = "PARTY_LIFE"
    CAMPAIGN = "CAMPAIGN"
    COPOM_DECISION = "COPOM_DECISION"
    MONTHLY_INFLATION = "MONTHLY_INFLATION"
    IBOVESPA_EXTREME = "IBOVESPA_EXTREME"
    STRONG_MOVE = "STRONG_MOVE"
    WEEK_HIGH = "WEEK_HIGH"
    HISTORICAL_MILESTONE = "HISTORICAL_MILESTONE"
    FUND_FEE_CHANGED = "FUND_FEE_CHANGED"
    FUND_RISK_TYPE_CHANGED = "FUND_RISK_TYPE_CHANGED"
    FUND_OFFER_OPENED = "FUND_OFFER_OPENED"
    FUND_ISSUANCE_OPENED = "FUND_ISSUANCE_OPENED"
    FUND_ISSUANCE_CLOSED = "FUND_ISSUANCE_CLOSED"
    FUND_BUYBACK_OPENED = "FUND_BUYBACK_OPENED"
    FUND_ASSEMBLY_CALLED = "FUND_ASSEMBLY_CALLED"
    FUND_ASSEMBLY_REPLACED = "FUND_ASSEMBLY_REPLACED"
    FUND_ASSEMBLY_KEPT = "FUND_ASSEMBLY_KEPT"
    FUND_MERGED = "FUND_MERGED"
    FUND_BROKE = "FUND_BROKE"
    # A oferta, a emissão, a recompra e a assembleia da ação de um banco, e a quebra dele
    BANK_STOCK = "BANK_STOCK"
    BANK_BROKE = "BANK_BROKE"
    BANK_RISK = "BANK_RISK"
    # A bolsa e a quebra da empresa de um jogador; a nota e o calote de uma debênture
    COMPANY_STOCK = "COMPANY_STOCK"
    COMPANY_BROKE = "COMPANY_BROKE"
    DEBENTURE_GRADE = "DEBENTURE_GRADE"
    DEBENTURE_DEFAULT = "DEBENTURE_DEFAULT"
    STATE_COMPANY_FOUNDED = "STATE_COMPANY_FOUNDED"
    STATE_PRIVATIZATION_OPENED = "STATE_PRIVATIZATION_OPENED"
    STATE_PRIVATIZATION_CLOSED = "STATE_PRIVATIZATION_CLOSED"
    STATE_CONTROL_IN_FORCE = "STATE_CONTROL_IN_FORCE"
    STATE_CONTROL_RELEASED = "STATE_CONTROL_RELEASED"
    STATE_DIVIDEND_POLICY_CHANGED = "STATE_DIVIDEND_POLICY_CHANGED"
    SOVEREIGN_FUND_FUNDED = "SOVEREIGN_FUND_FUNDED"
    SOVEREIGN_FUND_BOUGHT = "SOVEREIGN_FUND_BOUGHT"
    SOVEREIGN_FUND_SOLD = "SOVEREIGN_FUND_SOLD"
    SOVEREIGN_FUND_FAVORITISM = "SOVEREIGN_FUND_FAVORITISM"
    # Aviso antecipado de um fato que pode ou não acontecer
    RUMOR = "RUMOR"


class NewsLevel(Enum):
    """Como uma manchete chega a um jogador, escolhido por tipo."""

    # No centro da tela, sem pausar, fechando sozinha
    WINDOW = "WINDOW"
    # No cartão do canto ou na faixa
    JOURNAL = "JOURNAL"
    HISTORY_ONLY = "HISTORY_ONLY"
    OFF = "OFF"


class NewsPosition(Enum):
    """Onde o jornal aparece na tela; os toasts ficam embaixo, no lado oposto."""

    BOTTOM_LEFT = "BOTTOM_LEFT"
    BOTTOM_RIGHT = "BOTTOM_RIGHT"
    TOP_LEFT = "TOP_LEFT"
    # Faixa de manchetes abaixo da topbar
    STRIP = "STRIP"


class PendingType(Enum):
    """Um tipo de pendência: o que pede ação do jogador e fica à vista até a condição acabar."""

    OVERDUE_INSTALLMENT = "OVERDUE_INSTALLMENT"
    NEGATIVE_CASH = "NEGATIVE_CASH"
    MARGIN_CALL = "MARGIN_CALL"
    DERIVATIVE_CALL = "DERIVATIVE_CALL"
    IMPEACHMENT_RISK = "IMPEACHMENT_RISK"
    CASH_SHORT = "CASH_SHORT"
    STRATEGY_ERROR = "STRATEGY_ERROR"
    VICE_INVITE = "VICE_INVITE"
    CAMPAIGN_OPEN = "CAMPAIGN_OPEN"
    UNPAID_CONTRIBUTION = "UNPAID_CONTRIBUTION"
    UNGUIDED_VOTE = "UNGUIDED_VOTE"
    FEDERATION_PROPOSAL = "FEDERATION_PROPOSAL"
    DEAL_PROPOSAL = "DEAL_PROPOSAL"
    DEAL_DEMAND = "DEAL_DEMAND"
    SELIC_MEETING = "SELIC_MEETING"
    FUND_ASSEMBLY_INVITE = "FUND_ASSEMBLY_INVITE"
    FUND_ASSEMBLY_VOTE = "FUND_ASSEMBLY_VOTE"
    BANK_ASSEMBLY_INVITE = "BANK_ASSEMBLY_INVITE"
    BANK_ASSEMBLY_VOTE = "BANK_ASSEMBLY_VOTE"
    COMPANY_ASSEMBLY_INVITE = "COMPANY_ASSEMBLY_INVITE"
    COMPANY_ASSEMBLY_VOTE = "COMPANY_ASSEMBLY_VOTE"
    SUPPLY_PROPOSAL = "SUPPLY_PROPOSAL"
    COMANAGER_INVITE = "COMANAGER_INVITE"
    DIRECTED_ISSUANCE_OFFER = "DIRECTED_ISSUANCE_OFFER"
    FUND_DISTRIBUTION_SHORT_CASH = "FUND_DISTRIBUTION_SHORT_CASH"


class PendingSeverity(Enum):
    """Grave já custa dinheiro ou trava algo; aviso ainda dá tempo."""

    SEVERE = "SEVERE"
    WARNING = "WARNING"


class LockedAssetKind(Enum):
    """O tipo de patrimônio da profissão que fica fora do caixa; cada tipo é uma linha na carteira."""

    FGTS = "FGTS"
    COMPANY_CAPITAL = "COMPANY_CAPITAL"
    PENSION = "PENSION"
    WELFARE_SAVINGS = "WELFARE_SAVINGS"
    REAL_ESTATE = "REAL_ESTATE"


class PropertySize(Enum):
    """O tamanho do imóvel do Locador: dá o preço de partida e o rótulo da oferta."""

    STUDIO = "STUDIO"
    TWO_BEDROOM = "TWO_BEDROOM"
    HOUSE = "HOUSE"


class PropertyStatus(Enum):
    """A situação do imóvel: alugado rende, vago não rende, vendendo segue rendendo até a venda concluir e vendido sai da carteira."""

    RENTED = "RENTED"
    VACANT = "VACANT"
    SELLING = "SELLING"
    SOLD = "SOLD"


class MechanicStatus(Enum):
    """Em que pé está o bloco da mecânica da profissão: a escolha livre, em uso ou travada por um motivo."""

    AVAILABLE = "AVAILABLE"
    ACTIVE = "ACTIVE"
    LOCKED = "LOCKED"


class IncomeSeriesKey(Enum):
    """O indicador que mexe na renda e ganha um gráfico (ou uma alavanca do governo) na página da profissão."""

    GDP = "GDP"
    UNEMPLOYMENT = "UNEMPLOYMENT"
    DOLLAR = "DOLLAR"
    SELIC = "SELIC"
    IGP_M = "IGP_M"
    SERVANT_RAISE = "SERVANT_RAISE"
    RETIREE_RAISE = "RETIREE_RAISE"
    WELFARE_SPENDING = "WELFARE_SPENDING"


class IncomeSeriesEffect(Enum):
    """O que o valor de hoje do indicador faz com a renda, que a frase "Hoje" da série conta."""

    # Reajuste acima do IPCA na virada do ano
    REAL_RAISE = "REAL_RAISE"
    # Quantas vezes o indicador multiplica a renda do mês
    INCOME_FACTOR = "INCOME_FACTOR"
    # Quantas vezes a chance de demissão da sala pesa
    LAYOFF_FACTOR = "LAYOFF_FACTOR"
    # A chance de vacância de cada imóvel no mês
    VACANCY_CHANCE = "VACANCY_CHANCE"
    # Quanto o próximo reajuste sobe o aluguel
    RENT_ADJUSTMENT = "RENT_ADJUSTMENT"
    # O auxílio que a profissão recebe sobe e desce com o gasto do governo
    BENEFIT = "BENEFIT"


class ToastType(Enum):
    """Um aviso do que acontece com o próprio jogador, ligado ou desligado por tipo."""

    ORDER_EXECUTED = "ORDER_EXECUTED"
    ORDER_PARTIAL = "ORDER_PARTIAL"
    STRATEGY_ORDERS = "STRATEGY_ORDERS"
    PLAYER_PRESENCE = "PLAYER_PRESENCE"
    CREDIT_PAYMENTS = "CREDIT_PAYMENTS"
    CREDIT_RATING = "CREDIT_RATING"
    LIFE_EVENT = "LIFE_EVENT"
    AUTO_REDEEM = "AUTO_REDEEM"
    CORPORATE_ACTIONS = "CORPORATE_ACTIONS"
    MARGIN_CALL = "MARGIN_CALL"
    DERIVATIVES = "DERIVATIVES"
    YEAR_REVIEW = "YEAR_REVIEW"
    VICE_ANSWER = "VICE_ANSWER"
    COMANAGER_INVITED = "COMANAGER_INVITED"
    COMANAGER_ANSWER = "COMANAGER_ANSWER"


class FundAudience(StrEnum):
    """O público que compra a sobra de uma emissão no formador de mercado; o valor é o do parâmetro Público da estratégia de cotas."""

    INCOME = "income"
    GROWTH = "growth"


class FundInvestorGroup(Enum):
    """Uma fatia do dinheiro dos investidores: o público dela e os tipos de gestora que ela aceita."""

    GROWTH = "GROWTH"
    INCOME_ANY = "INCOME_ANY"
    INCOME_STOCK = "INCOME_STOCK"
    INCOME_CONSERVATIVE = "INCOME_CONSERVATIVE"


class FundAudienceDrag(Enum):
    """O que mais afasta um público da gestora hoje."""

    MANAGEMENT_FEE = "MANAGEMENT_FEE"
    PERFORMANCE_FEE = "PERFORMANCE_FEE"
    DISTRIBUTION = "DISTRIBUTION"
    MISSED_MONTHS = "MISSED_MONTHS"
    LOW_YIELD = "LOW_YIELD"
    SHORT_HISTORY = "SHORT_HISTORY"


class FundRiskType(Enum):
    """O tipo da gestora: diz quanto do patrimônio dela pode ficar preso em operações alavancadas e que parte de quem busca renda ela alcança."""

    CONSERVATIVE = "CONSERVATIVE"
    STOCK = "STOCK"
    MULTIMARKET = "MULTIMARKET"


class FundAssemblyAgenda(Enum):
    """A pauta de uma assembleia de cotistas; cada pauta tem a sua votação."""

    REPLACE_MANAGER = "REPLACE_MANAGER"
    FEE_INCREASE = "FEE_INCREASE"
    MERGE = "MERGE"
    RISK_TYPE_CHANGE = "RISK_TYPE_CHANGE"


class FundAssemblyStatus(Enum):
    """O andamento de uma assembleia de cotistas: do convite ao aliado (só na troca de gestor) ao resultado."""

    # O aliado indicado ainda não respondeu ao convite
    INVITED = "INVITED"
    VOTING = "VOTING"
    # Concluídas pela votação: o gestor foi trocado ou ficou; a taxa nova foi aprovada ou rejeitada
    REPLACED = "REPLACED"
    KEPT = "KEPT"
    APPROVED = "APPROVED"
    REJECTED = "REJECTED"
    # Encerradas sem votação: o aliado recusou, o convite venceu ou quem convocou cancelou
    DECLINED = "DECLINED"
    EXPIRED = "EXPIRED"
    CANCELLED = "CANCELLED"


class FundDirectedIssuanceStatus(Enum):
    """A emissão dirigida: a oferta que espera a resposta do co-gestor ou o desfecho dela."""

    OFFERED = "OFFERED"
    ACCEPTED = "ACCEPTED"
    DECLINED = "DECLINED"
    EXPIRED = "EXPIRED"
    CANCELLED = "CANCELLED"


class FundComanagerStatus(Enum):
    """O co-gestor da gestora: o convite que espera a resposta ou o gestor que já opera a carteira."""

    INVITED = "INVITED"
    ACTIVE = "ACTIVE"


class AcademicStep(Enum):
    """Os degraus da escada acadêmica do Recém-formado; a graduação já vem concluída no início da carreira."""

    GRADUATION = "GRADUATION"
    SPECIALIZATION = "SPECIALIZATION"
    MASTERS = "MASTERS"
    DOCTORATE = "DOCTORATE"


class StrategyKey(Enum):
    """A chave de cada estratégia do app, gravada no registro; a estratégia nova nasce com uma migration `ALTER TYPE ... ADD VALUE` que acrescenta a chave dela ao tipo do banco."""

    BUY_AND_HOLD = "buy_and_hold"
    FIXED_INCOME = "fixed_income"
    TARGET_REBALANCE = "target_rebalance"
    MOVING_AVERAGE_CROSS = "moving_average_cross"
    RSI = "rsi"
    VOLUME_BREAKOUT = "volume_breakout"
    MOMENTUM_12M = "momentum_12m"
    FUND_QUOTAS = "fund_quotas"
    STATE_COMPANIES = "state_companies"
    BOLLINGER = "bollinger"
    MARKET_THERMOMETER = "market_thermometer"
    DIVIDENDS = "dividends"

    @classmethod
    def _missing_(cls, value: object) -> "StrategyKey | None":
        """A chave `cdi_100` dos arquivos exportados lê como a Renda fixa, que com os padrões aplica 100% do CDI."""
        if value == "cdi_100":
            return cls.FIXED_INCOME
        return None


class AchievementCode(Enum):
    """O código de cada conquista do catálogo, gravado no banco e nunca alterado; a conquista nova nasce com uma migration que acrescenta o código dela ao tipo do banco, na mesma ordem desta lista."""

    FIRST_BUY = "first_buy"
    FIRST_FIXED_INCOME = "first_fixed_income"
    FIRST_SALE = "first_sale"
    HANDS_ON = "hands_on"
    FIRST_CANDLE_READ = "first_candle_read"
    DOUBLED_CAPITAL = "doubled_capital"
    NETWORTH_100K = "networth_100k"
    NETWORTH_1M = "networth_1m"
    NETWORTH_1B = "networth_1b"
    MANY_BASKETS = "many_baskets"
    EVERY_SECTOR = "every_sector"
    OUTPERFORMED_STORM = "outperformed_storm"
    COLD_BLOOD = "cold_blood"
    BOUGHT_THE_DIP = "bought_the_dip"
    ABOVE_CDI = "above_cdi"
    BEAT_IBOV_YEAR = "beat_ibov_year"
    CANDLE_READER = "candle_reader"
    WITHIN_EXEMPTION = "within_exemption"
    DAY_TRADER = "day_trader"
    MOVED_THE_MARKET = "moved_the_market"
    FIRST_WIN = "first_win"
    FULL_ROOM = "full_room"
    FINISHED_MATCH = "finished_match"
    GOAL_RACE_WIN = "goal_race_win"
    FINANCIAL_INDEPENDENCE = "financial_independence"
    NO_CRUTCHES = "no_crutches"
    WINNING_TEAM = "winning_team"
    BEYOND_THE_HORIZON = "beyond_the_horizon"
    ACE_SCORE = "ace_score"
    MONK_PATIENCE = "monk_patience"
    EMPTY_CASH = "empty_cash"
    FISHERMAN = "fisherman"
    SEAT_BELT = "seat_belt"
    ELON_MUSK = "elon_musk"
    STONKS = "stonks"
    WOLF_OF_WALL_STREET = "wolf_of_wall_street"
    BARSI_DISCIPLE = "barsi_disciple"
    ORACLE_OF_OMAHA = "oracle_of_omaha"
    CLAIRVOYANT = "clairvoyant"
    BIG_SHORT = "big_short"
    ROCK_BOTTOM_COMEBACK = "rock_bottom_comeback"
    CLEAN_RECORD = "clean_record"
    SLOW_AND_STEADY = "slow_and_steady"
    EXCELLENCY = "excellency"
    RE_ELECTED = "re_elected"
    OWN_PARTY = "own_party"
    STEAMROLLER = "steamroller"
    PROMISES_KEPT = "promises_kept"
    NINE_LIVES = "nine_lives"
    HATED_BY_ALL = "hated_by_all"
    HOUSE_OF_CARDS = "house_of_cards"
    BELOVED_BY_PEOPLE = "beloved_by_people"
    GARAGE_FUND = "garage_fund"
    FAN_CLUB = "fan_club"
    FARIA_LIMER = "faria_limer"
    TOO_BIG_TO_FAIL = "too_big_to_fail"
    HIGH_DEMAND = "high_demand"
    FUND_MERGER = "fund_merger"
    MUTINY = "mutiny"
    BARBARIANS_AT_THE_GATE = "barbarians_at_the_gate"
    CHAMELEON = "chameleon"
    CALL_ME_DOCTOR = "call_me_doctor"
    SIGNED_CARD = "signed_card"
    MARGIN_CALL = "margin_call"
    LIVING_ON_THE_EDGE = "living_on_the_edge"
    NEPO_BABY = "nepo_baby"
    ARCHIMEDES = "archimedes"
    ON_THE_TIGHTROPE = "on_the_tightrope"
    DEEP_IN_DEBT = "deep_in_debt"
    RAGS_TO_RICHES = "rags_to_riches"
    WORK_WHILE_THEY_SLEEP = "work_while_they_sleep"
    LONG_AND_PROSPEROUS = "long_and_prosperous"
    SOUND_OF_CANNONS = "sound_of_cannons"
    STREET_OWNER = "street_owner"
    HOUSE_SILVER = "house_silver"
    BLESSED_INHERITANCE = "blessed_inheritance"
    DID_THE_HOMEWORK = "did_the_homework"
    CROWN_JEWEL = "crown_jewel"
    KINGS_FRIEND = "kings_friend"
    TAKING_A_CUT = "taking_a_cut"
    UNICORN = "unicorn"
    VALUE_YOUR_WORK = "value_your_work"
    OVER_AND_OUT = "over_and_out"
    EMPLOYEE_OF_THE_MONTH = "employee_of_the_month"
    FIRST_TIME_BANKER = "first_time_banker"
    TOO_BIG_TO_BREAK = "too_big_to_break"
    STRESS_TEST = "stress_test"
    AIR_BAG = "air_bag"
    WINNING_TICKET = "winning_ticket"
    DRIP_DRIP = "drip_drip"
    TURNED_TO_DUST = "turned_to_dust"
    LAPLACE_DEMON = "laplace_demon"
    FIRST_COMPANY = "first_company"
    MARKET_LEADER = "market_leader"
    CRISIS_PROOF = "crisis_proof"
    GOOD_PAYER = "good_payer"


class DrawingKind(Enum):
    """Os desenhos que o jogador faz no gráfico em tela cheia."""

    TREND = "trend"
    HORIZONTAL = "horizontal"
    CHANNEL = "channel"
    RECTANGLE = "rectangle"
    FIBONACCI = "fibonacci"
    TEXT = "text"


class FundBuybackState(Enum):
    """A situação da recompra de cotas: aberta, concluída ou cancelada."""

    OPEN = "open"
    DONE = "done"
    CANCELED = "canceled"


class VentureIssuanceKind(Enum):
    """A oferta pública de abertura, que lista a entidade, ou uma emissão de cotas novas depois dela."""

    OPENING = "opening"
    FOLLOW_ON = "follow_on"


class FundComanagerEventKind(Enum):
    """A entrada ou a saída de um co-gestor da gestora."""

    JOINED = "joined"
    LEFT = "left"


class LifeEventKey(Enum):
    """Os tipos de imprevisto do catálogo de fábrica, mais o revés e a boa fase de cada profissão."""

    REPAIR = "REPAIR"
    HEALTH = "HEALTH"
    HOME_REPAIR = "HOME_REPAIR"
    APPLIANCE = "APPLIANCE"
    PHONE = "PHONE"
    TRAFFIC_FINE = "TRAFFIC_FINE"
    VET = "VET"
    DENTIST = "DENTIST"
    CARD_SCAM = "CARD_SCAM"
    EMERGENCY_TRIP = "EMERGENCY_TRIP"
    CONDO_FEE = "CONDO_FEE"
    RELATIVE_HELP = "RELATIVE_HELP"
    LAYOFF = "LAYOFF"
    SETBACK = "SETBACK"
    TAX_REFUND = "TAX_REFUND"
    WORK_BONUS = "WORK_BONUS"
    RAFFLE = "RAFFLE"
    SMALL_INHERITANCE = "SMALL_INHERITANCE"
    USED_SALE = "USED_SALE"
    FAMILY_GIFT = "FAMILY_GIFT"
    BOOM = "BOOM"


class ProfessionAction(Enum):
    """
    O nome de cada ação da mecânica da profissão no histórico da vida. Os nomes compostos
    (degrau da escada acadêmica e setor do Administrador) estão todos enumerados aqui.
    """

    PROPERTY_BOUGHT = "property_bought"
    PROPERTY_SOLD = "property_sold"
    PROPERTY_VACATED = "property_vacated"
    PROPERTY_RENTED = "property_rented"
    PROPERTY_READJUSTED = "property_readjusted"
    OVERTIME_ON = "overtime_on"
    OVERTIME_OFF = "overtime_off"
    OVERTIME_ENDED = "overtime_ended"
    OVERTIME_AVAILABLE = "overtime_available"
    EXCHANGE_LOCK = "exchange_lock"
    EXPORT_MIX = "export_mix"
    EXCHANGE_LOCK_ENDED = "exchange_lock_ended"
    SET_PRICE = "set_price"
    SET_REINVEST_SHARE = "set_reinvest_share"
    SELL_CAPITAL = "sell_capital"
    CONVERT_PENSION = "convert_pension"
    REDEEM_PENSION = "redeem_pension"
    ENROLL_COURSE = "enroll_course"
    SAVINGS_RELEASED = "savings_released"
    SAVINGS_POSTPONED = "savings_postponed"
    LEAVE_HOME = "leave_home"
    EXAM_ENROLLED = "exam_enrolled"
    EXAM_PASSED = "exam_passed"
    EXAM_FAILED = "exam_failed"
    ENROLL_GRADUATION = "enroll_graduation"
    ENROLL_SPECIALIZATION = "enroll_specialization"
    ENROLL_MASTERS = "enroll_masters"
    ENROLL_DOCTORATE = "enroll_doctorate"
    CONCLUDE_GRADUATION = "conclude_graduation"
    CONCLUDE_SPECIALIZATION = "conclude_specialization"
    CONCLUDE_MASTERS = "conclude_masters"
    CONCLUDE_DOCTORATE = "conclude_doctorate"
    SECTOR_CLT = "sector_clt"
    SECTOR_ENTREPRENEUR = "sector_entrepreneur"
    SECTOR_EXPORTER = "sector_exporter"
    SECTOR_BANKER = "sector_banker"
    SECTOR_FREELANCER = "sector_freelancer"
    SECTOR_BROKER = "sector_broker"


# As ações que acontecem sobre um imóvel do Locador
PROPERTY_ACTIONS = frozenset(
    {
        ProfessionAction.PROPERTY_BOUGHT,
        ProfessionAction.PROPERTY_SOLD,
        ProfessionAction.PROPERTY_VACATED,
        ProfessionAction.PROPERTY_RENTED,
        ProfessionAction.PROPERTY_READJUSTED,
    }
)

# As que levam o aluguel do contrato: todas as do imóvel, menos a venda
PROPERTY_ACTIONS_WITH_RENT = PROPERTY_ACTIONS - {ProfessionAction.PROPERTY_SOLD}


# Os eventos de crédito que citam a parcela e o que cita o modo da amortização
CREDIT_TYPES_WITH_INSTALLMENT = frozenset(
    {
        CreditEventType.PAYROLL_INSTALLMENT,
        CreditEventType.INSTALLMENT_PAID,
        CreditEventType.INSTALLMENT_LATE,
        CreditEventType.OVERDUE_PAID,
    }
)
CREDIT_TYPES_WITH_PREPAYMENT_MODE = frozenset({CreditEventType.PREPAYMENT})

# Os estados da estatal em que a oferta de privatização já abriu
STATE_COMPANY_STATUSES_WITH_OFFER = frozenset(
    {StateCompanyStatus.PRIVATIZING, StateCompanyStatus.PRIVATIZED}
)

# A linha do registro das estratégias: o que cada tipo e cada ação carrega
STRATEGY_KINDS_WITH_PARAMS = frozenset(
    {
        StrategyLogKind.ENABLED,
        StrategyLogKind.SWITCHED,
        StrategyLogKind.PARAMS,
        StrategyLogKind.RESUMED,
        StrategyLogKind.ERROR,
    }
)
STRATEGY_KINDS_WITHOUT_KEY = frozenset(
    {StrategyLogKind.DISABLED, StrategyLogKind.ERROR_SEEN}
)
STRATEGY_KINDS_WITH_QUANTITY = frozenset(
    {StrategyLogKind.ENABLED, StrategyLogKind.DISABLED, StrategyLogKind.SWITCHED}
)
STRATEGY_ACTIONS_ON_STOCK = frozenset(
    {StrategyAction.BUY, StrategyAction.SELL, StrategyAction.CANCEL}
)
STRATEGY_ACTIONS_ON_FIXED_INCOME = frozenset(
    {StrategyAction.INVEST, StrategyAction.REDEEM}
)
STRATEGY_ACTIONS_ON_LOAN = frozenset(
    {
        StrategyAction.TAKE_LOAN,
        StrategyAction.PREPAY_LOAN,
        StrategyAction.PAYOFF_LOAN,
        StrategyAction.PAY_OVERDUE,
    }
)
# Compra e venda sempre trazem a quantidade; o cancelamento traz quando achou a ordem
STRATEGY_ACTIONS_WITH_QUANTITY = frozenset({StrategyAction.BUY, StrategyAction.SELL})


class Role(StrEnum):
    """O papel de quem está na sala; o que cada um pode está em `ROLE_PERMISSIONS`."""

    HOST = "HOST"
    # O jogador que o host promoveu
    MODERATOR = "MODERATOR"
    PLAYER = "PLAYER"


class Permission(StrEnum):
    """O que um papel pode, uma por área do produto."""

    # Regras da nova partida e presets
    EDIT_RULES = "EDIT_RULES"
    # Bots, equipes e remoção de jogador
    MANAGE_ROOM = "MANAGE_ROOM"
    # Selecionar, criar, continuar e encerrar a partida
    RUN_MATCH = "RUN_MATCH"
    IMPORT_DATA = "IMPORT_DATA"
    DELETE_MATCH = "DELETE_MATCH"
    OPEN_TUNNEL = "OPEN_TUNNEL"
    # Backtest e rodada de muitos futuros
    BACKTEST = "BACKTEST"
    DEBUG = "DEBUG"
    APP_FOLDERS = "APP_FOLDERS"
    # Promover, rebaixar e remover quem foi promovido
    PROMOTE = "PROMOTE"
