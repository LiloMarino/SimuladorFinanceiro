from datetime import date
from decimal import Decimal

from backend.core.dto.base import BaseDTO
from backend.core.enum import AssetClass, CashflowEventType


class StatementRowDTO(BaseDTO):
    """Um lançamento do extrato de caixa, com o saldo do caixa logo depois dele."""

    id: int
    date: date
    event_type: CashflowEventType
    # Sempre positivo; o sentido está em `delta`
    amount: Decimal
    # O que o lançamento fez no caixa: positivo entra, negativo sai, zero não mexe
    delta: Decimal
    # O caixa da carteira depois deste lançamento, somando todos os anteriores
    balance_after: Decimal
    ticker: str | None
    # O código da opção ou do contrato futuro; nulo nos lançamentos que não vêm de um
    derivative_code: str | None
    asset_class: AssetClass | None
    quantity: Decimal | None
    # O nome do imprevisto, nos lançamentos que vêm de um
    detail: str | None
    # Nas linhas que somam um mês de encargo diário (aluguel, juro, ganho do empréstimo e o resgate que os cobriu): quantos pregões somou; nulo nas demais. A linha leva a data, o id e o saldo do último deles
    sessions: int | None = None


class StatementPageDTO(BaseDTO):
    """Uma página do extrato, do lançamento mais novo para o mais antigo."""

    items: list[StatementRowDTO]
    # Quantos lançamentos o filtro alcança no total, de todas as páginas
    total: int
    # O maior id de lançamento da carteira quando a primeira página foi lida; as páginas seguintes o devolvem em `as_of_id` e leem o extrato desse momento. Nulo na carteira sem lançamento
    as_of_id: int | None


class StatementSummaryDTO(BaseDTO):
    """O que os lançamentos filtrados fizeram no caixa."""

    inflow: Decimal
    outflow: Decimal
    # Entradas menos saídas
    variation: Decimal
    count: int
    # Quantos lançamentos a carteira tem sem filtro nenhum
    total_count: int


class StatementTypeCountDTO(BaseDTO):
    event_type: CashflowEventType
    count: int


class StatementAssetCountDTO(BaseDTO):
    # O ticker do ativo, ou o código da opção ou do contrato futuro
    ticker: str
    count: int


class StatementFacetsDTO(BaseDTO):
    """Quantos lançamentos cada tipo e cada ativo têm na carteira inteira, e o intervalo de datas do extrato."""

    types: list[StatementTypeCountDTO]
    assets: list[StatementAssetCountDTO]
    without_asset: int
    first_date: date | None
    last_date: date | None
