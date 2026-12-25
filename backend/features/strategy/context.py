from __future__ import annotations

from collections.abc import Callable, Mapping
from dataclasses import dataclass, field
from datetime import date
from decimal import Decimal
from functools import cached_property
from typing import Any, Protocol
from uuid import UUID

import pandas as pd

from backend.core.dto.credit import CreditOfferDTO, LoanDTO
from backend.core.dto.fixed_income_asset import FixedIncomeOfferDTO
from backend.core.enum import (
    AssetRule,
    CreditGrade,
    FixedIncomeType,
    OrderAction,
    PrepaymentMode,
    RateIndexType,
)
from backend.core.fund_reference import FundReference
from backend.features.strategy import intents
from backend.features.strategy.intents import Intent
from backend.features.technical_analysis.streaming import Bar, Streaming
from backend.features.variable_income.quantity import affordable_quantity

# O caixa da estratégia já desconta as parcelas de empréstimo que vencem nestes dias
INSTALLMENT_RESERVE_DAYS = 30


@dataclass(frozen=True)
class Quote:
    ticker: str
    name: str
    close: float
    volume: int
    sector: str | None
    segment: str | None
    # Só a cripto negocia fração de unidade
    fractional: bool = False
    # Melhor preço de venda do book hoje: o que uma compra a mercado paga; nulo usa o fechamento
    ask: float | None = None
    # Melhor preço de compra do book hoje; nulo sem comprador
    bid: float | None = None
    # A referência da cota de gestora (PL por cota, desempenho, preço fixo); nulo para os demais ativos
    fund: FundReference | None = None
    # O valor justo por ação da estatal fundada no dia; nulo para os demais ativos
    state_fair_value: float | None = None

    @property
    def buy_price(self) -> float:
        """O preço por unidade que a compra a mercado paga hoje."""
        return self.close if self.ask is None else self.ask


@dataclass(frozen=True)
class Holding:
    ticker: str
    size: Decimal
    # Parte da posição presa em ordens abertas
    reserved: Decimal
    avg_price: Decimal
    # Parte da posição fora da venda: a emprestada, que volta com o pedido de devolução,
    # e a presa em opção de compra vendida
    lent: Decimal = Decimal(0)

    @property
    def free(self) -> Decimal:
        """O que a estratégia pode vender: nem presa, nem emprestada."""
        return max(self.size - self.reserved - self.lent, Decimal(0))


@dataclass(frozen=True)
class FixedHolding:
    asset_uuid: UUID
    name: str
    current_value: Decimal
    daily_liquidity: bool
    # Líquido que o resgate de hoje manda ao caixa; nulo sem liquidez diária
    redeemable: Decimal | None
    investment_type: FixedIncomeType | None = None
    rate_index: RateIndexType | None = None
    maturity_date: date | None = None
    # Líquido que a venda da posição inteira manda ao caixa hoje: o do Tesouro vendido a mercado
    # e o da liquidez diária; nulo no título que só sai no vencimento
    sale_net: Decimal | None = None


@dataclass(frozen=True)
class OpenOrder:
    id: str
    ticker: str
    action: OrderAction
    # Nulo é ordem a mercado
    price: float | None
    remaining: Decimal


@dataclass(frozen=True)
class Indicators:
    """Taxas anuais conhecidas no dia (0.149 = 14,9% a.a.)."""

    cdi: Decimal
    selic: Decimal
    ipca: Decimal


class StreamSource(Protocol):
    """Entrega o indicador que avança do ativo, com o candle de hoje."""

    def __call__[S: Streaming](
        self, ticker: str, kind: Callable[..., S], *params: Any
    ) -> tuple[S, Bar] | None: ...


@dataclass(frozen=True)
class QuotaLiquidity:
    """O quanto uma cota de gestora negocia, com os dados até o pregão anterior ao mês."""

    # Os pregões negociados
    sessions: int
    # O volume financeiro médio por pregão
    traded: float


class RankingSource(Protocol):
    """Entrega as ações e cotas que cada regra de escolha lista no mês."""

    def ranked(self, rule: AssetRule, day: date) -> list[str]:
        """A lista inteira da regra no mês de `day`, da primeira escolha à última."""
        ...

    def quotas(self, day: date) -> Mapping[str, QuotaLiquidity]:
        """As cotas de gestora que as listas do mês de `day` trazem, com a liquidez de cada uma."""
        ...


@dataclass(frozen=True)
class StrategyContext:
    """
    O que a estratégia enxerga do jogador e do mercado num dia da partida.

    Tudo é dado simples montado da memória do motor, sem acesso ao banco, e as
    intenções ficam na fila do contexto até o motor executá-las.
    """

    date: date
    # Caixa disponível: o saldo negativo (cheque especial) conta como zero e as
    # parcelas de empréstimo que vencem nos próximos 30 dias já estão descontadas
    cash: Decimal
    # O saldo da conta sem desconto: `cash` é este valor menos `installments_due`, com piso zero
    gross_cash: Decimal
    # As parcelas dos empréstimos que vencem nos próximos 30 dias
    installments_due: Decimal
    holdings: dict[str, Holding]
    fixed_holdings: list[FixedHolding]
    # Ofertas de renda fixa do dia, com a taxa real (sem a máscara da assistência)
    fixed_offers: list[FixedIncomeOfferDTO]
    quotes: dict[str, Quote]
    indicators: Indicators
    open_orders: list[OpenOrder]
    # O id do jogador: a semente das escolhas sorteadas, para o mesmo dia repetir o resultado
    seed: int
    history_source: Callable[[str, int], pd.DataFrame]
    stream_source: StreamSource
    # Saldo devedor total (empréstimos com multa e mora, mais a taxa a pagar da gestora)
    debt: Decimal = Decimal(0)
    # A nota de crédito de hoje
    grade: CreditGrade | None = None
    # Os empréstimos em aberto
    loans: list[LoanDTO] = field(default_factory=list)
    # A oferta e o patrimônio saem do cálculo só quando a estratégia os lê (`offer`, `networth`)
    offer_source: Callable[[], CreditOfferDTO] | None = None
    networth_source: Callable[[], Decimal] | None = None
    intents: list[Intent] = field(default_factory=list)
    # As listas das regras de escolha de ações; nulo, sem regra a consultar
    ranking: RankingSource | None = None
    # O dia em que a estratégia foi ligada; nulo quando a leitura não pertence a uma estratégia ligada
    started_on: date | None = None

    @cached_property
    def offer(self) -> CreditOfferDTO | None:
        """A oferta de crédito do dia (juro e limite que ainda cabe); nula sem crédito a consultar."""
        return None if self.offer_source is None else self.offer_source()

    @cached_property
    def networth(self) -> Decimal:
        """O patrimônio líquido: o que o jogador tem menos o que deve."""
        return Decimal(0) if self.networth_source is None else self.networth_source()

    @cached_property
    def investable(self) -> Decimal:
        """O caixa mais o que a conta tem em renda variável, a preço de hoje."""
        total = self.cash
        for ticker, holding in self.holdings.items():
            quote = self.quotes.get(ticker)
            price = holding.avg_price if quote is None else Decimal(str(quote.close))
            total += price * holding.size
        return total

    def history(self, ticker: str, days: int) -> pd.DataFrame:
        """Os últimos `days` pregões do ativo até hoje (OHLCV), do mais antigo ao mais novo."""
        return self.history_source(ticker, days)

    def previous_session(self, tickers: list[str]) -> date | None:
        """
        O pregão anterior ao de hoje, lido do primeiro ativo da lista com histórico; nulo sem
        nenhum. A cota e a estatal fundada ganham a vela do dia no fechamento: até lá, a
        última delas já é a do pregão anterior.
        """
        for ticker in tickers:
            quote = self.quotes.get(ticker)
            closes_later = quote is not None and (
                quote.fund is not None or quote.state_fair_value is not None
            )
            frame = self.history(ticker, 2)
            if closes_later and len(frame) > 0 and frame.index[-1].date() < self.date:
                return frame.index[-1].date()
            if len(frame) == 2:
                return frame.index[-2].date()
        return None

    def track[S: Streaming](
        self, ticker: str, kind: Callable[..., S], *params: Any
    ) -> tuple[S, Bar] | None:
        """O indicador `kind(*params)` do ativo com os pregões anteriores a hoje dentro, e o candle de hoje; nulo sem pregão."""
        return self.stream_source(ticker, kind, *params)

    def affordable(self, ticker: str, money: Decimal) -> Decimal:
        """O que o dinheiro paga do ativo ao preço de compra de hoje: inteiro, ou até oito casas na cripto."""
        quote = self.quotes.get(ticker)
        if quote is None:
            return Decimal(0)
        return affordable_quantity(
            money, Decimal(str(quote.buy_price)), fractional=quote.fractional
        )

    def buy(
        self,
        ticker: str,
        quantity: Decimal | int,
        reason: str,
        limit: float | None = None,
    ) -> None:
        self.intents.append(intents.buy(ticker, quantity, reason, limit))

    def sell(
        self,
        ticker: str,
        quantity: Decimal | int,
        reason: str,
        limit: float | None = None,
    ) -> None:
        self.intents.append(intents.sell(ticker, quantity, reason, limit))

    def cancel(self, order_id: str, reason: str) -> None:
        self.intents.append(intents.cancel(order_id, reason))

    def invest(self, asset_uuid: UUID, value: Decimal, reason: str) -> None:
        self.intents.append(intents.invest(asset_uuid, value, reason))

    def redeem(self, asset_uuid: UUID, value: Decimal, reason: str) -> None:
        self.intents.append(intents.redeem(asset_uuid, value, reason))

    def take_loan(self, amount: Decimal, term_months: int, reason: str) -> None:
        self.intents.append(intents.take_loan(amount, term_months, reason))

    def prepay_loan(
        self,
        loan_id: UUID,
        amount: Decimal,
        reason: str,
        mode: PrepaymentMode = PrepaymentMode.SHORTEN_TERM,
    ) -> None:
        self.intents.append(intents.prepay_loan(loan_id, amount, mode, reason))

    def payoff_loan(self, loan_id: UUID, reason: str) -> None:
        self.intents.append(intents.payoff_loan(loan_id, reason))

    def pay_overdue(self, loan_id: UUID, reason: str) -> None:
        self.intents.append(intents.pay_overdue(loan_id, reason))
