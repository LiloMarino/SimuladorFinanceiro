from __future__ import annotations

from datetime import date
from decimal import Decimal

from backend.core.dto.base import BaseDTO
from backend.core.enum import AssetClass, LeveragedSide


class PositionLeverageDTO(BaseDTO):
    """A operação alavancada da posição: o lado, a garantia, o empréstimo e a medida da chamada de margem."""

    side: LeveragedSide
    # Caixa separado e renda fixa de liquidez diária bloqueada, que seguem rendendo
    collateral: Decimal
    fi_block: Decimal
    # O que se deve ao mercado na compra com margem
    loan: Decimal
    # Sua parte na operação ao último fechamento (0.5 = 50%)
    share: Decimal
    # Aluguel (venda a descoberto) ou juro (margem) pago desde a abertura
    charges_paid: Decimal
    # O resultado só do preço da posição, sem encargos nem proventos
    price_result: Decimal
    # Proventos que a venda a descoberto pagou ao dono das ações desde a abertura
    dividends_paid: Decimal
    # Se a operação fechasse agora ao preço de hoje: o que muda no caixa (a recompra ou a venda já
    # descontada) e a renda fixa que volta a ficar livre
    close_cash: Decimal
    close_fixed_income: Decimal
    # O fechamento que dispara a chamada de margem
    call_price: Decimal | None
    # Abaixo de 30%: a operação fecha inteira na abertura do pregão `deadline`
    called: bool
    deadline: date | None


class PositionLendingDTO(BaseDTO):
    """O empréstimo das ações da posição: ligado ou não, quantas estão emprestadas e a devolução marcada."""

    enabled: bool
    lent: Decimal
    # O pregão em que as ações voltam, quando a devolução já foi pedida
    return_on: date | None
    # Quanto o empréstimo rende em um mês ao preço de agora: sobre as ações emprestadas quando
    # ligado, sobre as livres quando desligado
    monthly_income: Decimal


class PositionLendingRequestDTO(BaseDTO):
    """O pedido de emprestar as ações da posição (`lent` verdadeiro) ou de devolvê-las."""

    lent: bool


class PositionDTO(BaseDTO):
    ticker: str
    size: Decimal
    reserved: Decimal
    # Ações presas nas opções de compra vendidas, que não se vendem enquanto a opção está aberta
    covering: Decimal = Decimal(0)
    total_cost: Decimal
    avg_price: Decimal
    current_price: Decimal
    current_value: Decimal
    return_value: Decimal
    return_pct: Decimal
    leverage: PositionLeverageDTO | None = None
    # Nulo onde a posição não empresta: ativo que não rende empréstimo, compra com margem e conta de gestora
    lending: PositionLendingDTO | None = None


class PortfolioPositionDTO(PositionDTO):
    name: str
    asset_class: AssetClass
    portfolio_pct: Decimal
    # Fração (0.06 = 6%) do provento por ação dos últimos 12 meses sobre o preço de hoje;
    # nula na cripto, que não paga
    dividend_yield_12m: Decimal | None
    # O mesmo provento sobre o preço médio do jogador
    yield_on_cost: Decimal | None
    # Tudo que o ativo pagou ao jogador na partida, mesmo com venda e recompra no meio
    dividends_received: Decimal
