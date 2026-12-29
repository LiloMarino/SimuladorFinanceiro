import threading
from collections.abc import Callable, Iterable, Sequence
from dataclasses import replace
from datetime import date
from decimal import Decimal
from functools import cached_property
from typing import NamedTuple
from uuid import UUID

from backend.core import repository
from backend.core.dates import add_months
from backend.core.dto.bank import BankClaimViewDTO
from backend.core.dto.candle import CandleDTO
from backend.core.dto.corporate_event import CorporateEventDTO
from backend.core.dto.events.cashflow import CashflowEventDTO, ProfessionDetailDTO
from backend.core.dto.events.equity import EquityEventDTO
from backend.core.dto.fixed_income_asset import FixedIncomeAssetDTO
from backend.core.dto.fixed_income_position import FixedIncomePositionDTO
from backend.core.dto.order_preview import LeveragePreviewDTO, OrderPreviewDTO
from backend.core.dto.portfolio import (
    IncomeTaxRuleDTO,
    IncomeTaxRulesDTO,
    PortfolioClaimsDTO,
    PortfolioDefaultClaimsDTO,
    PortfolioDerivativesDTO,
    PortfolioDTO,
)
from backend.core.dto.position import (
    PortfolioPositionDTO,
    PositionDTO,
    PositionLendingDTO,
)
from backend.core.dto.profession import LockedAssetDTO
from backend.core.dto.real_estate import PropertyDetailDTO
from backend.core.dto.sector import StockSegmentDTO
from backend.core.dto.stock import StockDTO
from backend.core.enum import (
    CONTRIBUTION_TYPES,
    AssetClass,
    CashflowEventType,
    CorporateEventKind,
    EquityEventType,
    LeveragedSide,
    LifeEventKey,
    OrderAction,
    Profession,
    ProfessionAction,
)
from backend.core.exceptions import InsufficentCashError, LeverageLimitError
from backend.core.exceptions.http_exceptions import UnprocessableEntityError
from backend.core.fund_reference import FundReference, QuotaRecords
from backend.core.money import RealizedKind, cents, to_decimal
from backend.core.networth import assets_value as assets_of
from backend.core.networth import networth as networth_of
from backend.core.repository.portfolio import DividendTotal
from backend.core.runtime.equity_event_log import EquityEventLog
from backend.core.runtime.event_manager import EventManager
from backend.core.runtime.realtime import notify
from backend.core.runtime.user_manager import UserManager
from backend.core.sectors import allocate_by_sector
from backend.core.utils import format_quantity, ratio, required
from backend.core.utils.lazy_dict import LazyDict
from backend.features.credit.credit_book import CreditBook
from backend.features.derivatives.desk import DerivativesDesk
from backend.features.fixed_income.entities.fixed_income_position import (
    FixedIncomePosition,
)
from backend.features.fixed_income.fixed_broker import FixedBroker
from backend.features.fixed_income.liquidity import redeemable_today, total_redeemable
from backend.features.fixed_income.market import FixedIncomeMarket
from backend.features.fixed_income.quotes import FixedIncomeQuotes
from backend.features.funds.leverage_limit import (
    FundExposure,
    fund_leverage_dto,
)
from backend.features.realtime.schemas import AutoRedeemEventDTO, CashUpdateEventDTO
from backend.features.statistics.sectors import effective_sectors
from backend.features.tax_policy import (
    DEFAULT_TAX_POLICY,
    LossPool,
    PolicyOn,
    TaxPolicy,
)
from backend.features.variable_income.broker import Broker
from backend.features.variable_income.corporate_actions import PlayerCorporateActions
from backend.features.variable_income.corporate_event_log import CorporateEventLog
from backend.features.variable_income.dividends import (
    TRAILING_MONTHS,
    dividend_yield,
    scale_dividends,
    trailing_per_share,
    trailing_window_start,
    yield_on_cost,
)
from backend.features.variable_income.entities.candle import Candle
from backend.features.variable_income.entities.order import (
    LimitOrder,
    MarketOrder,
    Order,
    StopOrder,
)
from backend.features.variable_income.entities.position import (
    Position,
    covering_shares_refusal,
    lent_shares_refusal,
)
from backend.features.variable_income.income_tax import (
    MonthlyTax,
    TaxLedger,
    assess,
    close_months,
    darf_due_date,
    sale_tax,
    sector_rule_of,
)
from backend.features.variable_income.leverage import (
    MARGIN_BUY_WHILE_SHORT_REFUSAL,
    OPENING_SHARE,
    LeverageDesk,
    LeveragePlan,
    opening_own_money,
)
from backend.features.variable_income.matching_engine import MatchingEngine
from backend.features.variable_income.price_catalog import PriceCatalog
from backend.features.variable_income.quantity import affordable_quantity
from backend.features.ventures.registry import Ventures


class BalanceSheet(NamedTuple):
    total_equity: Decimal
    total_fixed: Decimal
    total_cash: Decimal
    total_debt: Decimal
    # Só o que o jogador possui, por tipo de renda variável; o total_equity soma também a
    # venda a descoberto (negativa), a garantia em caixa e o empréstimo da margem
    equity_by_class: dict[AssetClass, Decimal]
    # O saldo das contas travadas do jogador (o FGTS)
    total_locked: Decimal
    # As partes do total_equity além do que o jogador possui: a venda a descoberto
    # (negativa), a garantia em caixa e o empréstimo da margem
    short_value: Decimal
    collateral_cash: Decimal
    margin_loan: Decimal
    # As opções e os contratos futuros: o valor deles (a opção vendida entra negativa)
    # e a garantia em dinheiro
    derivative_value: Decimal
    derivative_guarantee: Decimal


# O que o toast do resgate automático diz que foi coberto
COVER_REASONS: dict[CashflowEventType, str] = {
    CashflowEventType.EXPENSE: "a despesa do mês",
    CashflowEventType.UNEXPECTED_EXPENSE: "o imprevisto",
    CashflowEventType.TAX: "o imposto de renda",
    CashflowEventType.LOAN_PAYMENT: "a parcela do empréstimo",
    CashflowEventType.PAYROLL_PAYMENT: "a parcela do consignado",
    CashflowEventType.CAMPAIGN_CONTRIBUTION: "a contribuição ao partido",
    CashflowEventType.FUND_MANAGEMENT_FEE: "a taxa de administração",
    CashflowEventType.FUND_PERFORMANCE_FEE: "a taxa de performance",
    CashflowEventType.FUND_DISTRIBUTION: "o rendimento mensal",
    CashflowEventType.FUND_MERGE_EXIT: "a saída de quem votou contra a fusão",
    CashflowEventType.SHORT_RENTAL_PAID: "o aluguel da venda a descoberto",
    CashflowEventType.MARGIN_INTEREST: "o juro da compra com margem",
    CashflowEventType.SHORT_DIVIDEND_PAID: "o provento devido pela venda a descoberto",
    CashflowEventType.LEVERAGE_FORCED_BUYBACK: "a recompra forçada da venda a descoberto",
    CashflowEventType.STOCK_COVER: "a recompra da venda a descoberto",
    CashflowEventType.LEVERAGE_LOAN_PAYMENT: "o empréstimo da compra com margem",
    CashflowEventType.OPTION_BUY_FORCED: "a recompra forçada da opção vendida",
    CashflowEventType.OPTION_EXPIRY_PAID: "o vencimento da opção vendida",
    CashflowEventType.DERIVATIVE_GUARANTEE_LOCK: "a garantia da opção ou do contrato futuro",
    CashflowEventType.FUTURE_LOSS: "o acerto do contrato futuro",
}


# A fatia da captação de uma gestora que vai aos Banqueiros de ofertas da sala
OFFER_COMMISSION_RATE = Decimal("0.01")


class SimulationEngine:
    """
    Motor central da simulação financeira.

    Responsável por:
    - Coordenar brokers de renda variável e fixa
    - Gerenciar saldo em caixa dos players com cache lazy
    - Atualizar dados de mercado e executar matching de ordens
    - Aplicar juros diários de renda fixa
    - Registrar eventos de cashflow (depósitos, retiradas, aportes, IR)
    """

    def __init__(
        self,
        current_date,
        simulation_id: int,
        end_date: date,
        start_date: date | None = None,
        *,
        random_seed: int,
    ):
        # Protege _cash (aqui) e _positions/_assets (Broker/FixedBroker) contra
        # mutação concorrente pela thread do loop e pelas threads de request HTTP.
        self._lock = threading.RLock()
        self.broker = Broker(self, self._lock)
        # As entidades-jogador, que os livros de cada tipo assinam
        self.ventures = Ventures(self.broker)
        self.fixed_broker = FixedBroker(self, self._lock)
        self.credit_book = CreditBook(self, self._lock)
        self.leverage = LeverageDesk(self, self._lock)
        self.derivatives = DerivativesDesk(self, self._lock)
        self.broker.covering_of = self.derivatives.covering
        # O resgate e a cobertura alcançam só a renda fixa acima do bloqueio das operações alavancadas
        self.fixed_broker.blocked_source = self.leverage.fi_blocked
        self.fixed_income_market = FixedIncomeMarket(
            simulation_id,
            end_date,
            self.risk_premium_on,
            start_date,
            random_seed=random_seed,
        )
        self.matching_engine = MatchingEngine(self.broker)
        self._cash: LazyDict[UUID, Decimal] = LazyDict(
            loader=lambda client_id: repository.user.get_user_balance(
                simulation_id, UserManager.get_player_id(client_id)
            )
        )
        # O capital que a conta recebeu além do saldo inicial: soma, ao lado do caixa, o
        # delta dos eventos de CONTRIBUTION_TYPES; na retomada nasce da soma gravada
        self._contributed: LazyDict[UUID, Decimal] = LazyDict(
            loader=lambda client_id: repository.user.get_total_contribution(
                simulation_id, UserManager.get_player_id(client_id)
            )
        )
        self.current_date: date = current_date
        self.simulation_id = simulation_id
        # As cotas de gestora desta partida e o preço de ranking do dia de cada uma
        self.created_stocks: dict[str, StockDTO] = {}
        # A série de preço e os eventos corporativos que a partida vê, lidos do banco uma vez
        # e mantidos aqui: o que a partida grava entra na memória junto com a gravação
        self.prices = PriceCatalog(simulation_id)
        self.event_log = CorporateEventLog(simulation_id)
        # Os eventos de renda variável de cada jogador, lidos do banco uma vez; o flush
        # do `EventManager` os mantém junto com a gravação
        self.equity_log = EquityEventLog(simulation_id)
        EventManager.track(self.equity_log)
        self.ranking_prices: dict[str, Decimal] = {}
        # O que cada entidade de jogador deve e o que tem a receber fora da carteira, por
        # conta: a dívida soma à dos empréstimos, e o direito soma à renda fixa no balanço
        self.venture_payables: dict[UUID, Decimal] = {}
        self.venture_receivables: dict[UUID, Decimal] = {}
        # A referência de negociação de cada cota listada, refeita a cada abertura de pregão
        self.fund_references: dict[str, FundReference] = {}
        # O valor justo por ação de cada estatal fundada, refeito a cada abertura de pregão
        self.state_fair_values: dict[str, float] = {}
        # Quem acompanha o lucro realizado de cada carteira (as gestoras): recebe a conta, a
        # origem e o valor de cada realização
        self.on_realized: Callable[[UUID, RealizedKind, Decimal], None] | None = None
        # Quem acompanha o que cada conta compra, vende e recebe de provento (o Fundo Soberano):
        # recebe a conta, o lado, o ativo, a quantidade e o preço; e a conta, o ativo e o valor
        self.on_settled: (
            Callable[[UUID, EquityEventType, str, Decimal, Decimal], None] | None
        ) = None
        self.on_dividend: Callable[[UUID, str, Decimal], None] | None = None
        # Quem guarda em memória a série de preço recebe cada vela que a partida grava
        self.on_candle_saved: Callable[[CandleDTO], None] | None = None
        # As gestoras da partida, de onde saem o rendimento pago e a listagem de cada cota
        self.quota_records: QuotaRecords | None = None
        # Os lançamentos que cada jogador ganhou no extrato pessoal desde que o viu ou foi avisado
        self._statement_news: dict[UUID, int] = {}
        # Quem acompanha o caixa de cada conta: recebe quem a opera e a gestora dona (nula na pessoal)
        # a cada movimento, depois do aviso `cash_update`
        self.on_cash_moved: (
            Callable[[tuple[UUID, ...], int | None, CashflowEventType], None] | None
        ) = None
        # (pregão, provento por ação dos últimos 12 meses): o rendimento da Carteira lê daqui
        self._per_share_cache: tuple[date, dict[int, Decimal]] | None = None
        # Os meses fechados da apuração do IR de cada jogador, refeitos dos eventos na retomada
        self._tax_ledgers: dict[int, TaxLedger] = {}

        # Configura os alias
        self.get_positions = self.broker.get_positions

    # A política de impostos de cada dia vem do governo quando a expansão está ligada;
    # sem ele vale a padrão
    _tax_policy_source: PolicyOn | None = None

    def use_tax_policy(self, source: PolicyOn) -> None:
        self._tax_policy_source = source
        self._tax_ledgers.clear()

    def tax_policy_on(self, day: date) -> TaxPolicy:
        source = self._tax_policy_source
        return DEFAULT_TAX_POLICY if source is None else source(day)

    # O prêmio de risco do Tesouro de cada dia vem do orçamento do governo; sem a
    # expansão é zero
    _risk_premium_source: Callable[[date], Decimal] | None = None

    def use_risk_premium(self, source: Callable[[date], Decimal]) -> None:
        self._risk_premium_source = source

    def risk_premium_on(self, day: date) -> Decimal:
        source = self._risk_premium_source
        return Decimal(0) if source is None else source(day)

    def treasury_premium(self) -> Decimal:
        """O prêmio que o Tesouro cobra no mês corrente; é o que marca os títulos a mercado."""
        return self.risk_premium_on(self.current_date.replace(day=1))

    # A marcação dos títulos de um emissor da partida (a debênture)
    issuer_mark: Callable[[FixedIncomeAssetDTO, date], Decimal | None] | None = None

    def fixed_quotes(self) -> FixedIncomeQuotes:
        """As cotações de hoje que marcam a renda fixa: o prêmio do Tesouro, o dólar da conta em dólar e o preço do dia do emissor."""
        return FixedIncomeQuotes(
            self.treasury_premium(),
            self.dollar_today(),
            issuer_mark=self.issuer_mark,
        )

    # Os fatores de marcação valem para o dia e o prêmio em que foram calculados: todos
    # os jogadores e as estratégias do dia dividem a mesma memória, e ela recomeça quando
    # o dia ou o prêmio mudam
    _day_marks: tuple[date, Decimal, dict[tuple, object]] | None = None

    def fixed_quotes_with_marks(self) -> FixedIncomeQuotes:
        """As cotações de hoje com a memória de marcação do dia."""
        quotes = self.fixed_quotes()
        scope = self._day_marks
        if scope is None or scope[:2] != (self.current_date, quotes.premium):
            scope = (self.current_date, quotes.premium, {})
            self._day_marks = scope
        return replace(quotes, marks=scope[2])

    # O dólar da partida em cada dia é o da história (a PTAX, ou a paridade onde ela não
    # cobre) vezes o fator do governo; sem a expansão o fator é 1 e o dólar é a história
    _dollar_history_source: Callable[[date], Decimal] | None = None
    _dollar_factor_source: Callable[[date], float] | None = None
    _dollar_cache: tuple[date, Decimal] | None = None

    def use_dollar_history(self, source: Callable[[date], Decimal]) -> None:
        self._dollar_history_source = source
        self._dollar_cache = None

    def use_dollar_factor(self, source: Callable[[date], float]) -> None:
        self._dollar_factor_source = source
        self._dollar_cache = None

    def dollar_on(self, day: date) -> Decimal:
        """Quantos reais vale US$ 1 em `day`; 1 enquanto a partida não tem fonte do dólar."""
        cached = self._dollar_cache
        if cached is not None and cached[0] == day:
            return cached[1]
        history = self._dollar_history_source
        factor = self._dollar_factor_source
        dollar = Decimal(1) if history is None else history(day)
        if factor is not None:
            dollar *= Decimal(str(round(factor(day), 6)))
        self._dollar_cache = (day, dollar)
        return dollar

    def dollar_today(self) -> Decimal:
        return self.dollar_on(self.current_date)

    # O prêmio de risco acima da história, que o banco soma ao juro do crédito; sem a
    # expansão é zero
    _premium_gap_source: Callable[[date], Decimal] | None = None

    def use_premium_gap(self, source: Callable[[date], Decimal]) -> None:
        self._premium_gap_source = source

    def premium_gap_on(self, day: date) -> Decimal:
        source = self._premium_gap_source
        return Decimal(0) if source is None else source(day)

    # O fator de impacto do preço de um ativo num dia, que cada evento de ação grava; sem a
    # fonte (testes, sem partida) o preço não tem impacto e o fator é 1
    _impact_factor_source: Callable[[str, date], float] | None = None

    def use_impact_factor(self, source: Callable[[str, date], float]) -> None:
        self._impact_factor_source = source

    def impact_factor_on(self, ticker: str, day: date) -> Decimal:
        source = self._impact_factor_source
        return Decimal(1) if source is None else Decimal(str(source(ticker, day)))

    # Os fechamentos com o preço que a partida mostrou em cada dia; sem a fonte, é o histórico
    _traded_closes_source: (
        Callable[[str, list[tuple[date, Decimal]]], list[Decimal]] | None
    ) = None

    def use_traded_closes(
        self, source: Callable[[str, list[tuple[date, Decimal]]], list[Decimal]]
    ) -> None:
        self._traded_closes_source = source

    def closes_as_traded(
        self, ticker: str, closes: list[tuple[date, Decimal]]
    ) -> list[Decimal]:
        source = self._traded_closes_source
        if source is None:
            return [close for _, close in closes]
        return source(ticker, closes)

    # Quem soma a quantidade líquida negociada de cada ativo por dia (o impacto no preço):
    # recebe o ativo, o dia e a quantidade, positiva na compra e negativa na venda
    _impact_flow_sink: Callable[[str, date, Decimal], None] | None = None

    def use_impact_flow(self, sink: Callable[[str, date, Decimal], None]) -> None:
        self._impact_flow_sink = sink

    def record_impact_flow(
        self, event_type: EquityEventType, ticker: str, quantity: Decimal
    ) -> None:
        """A compra soma e a venda subtrai da quantidade líquida do ativo no dia corrente."""
        sink = self._impact_flow_sink
        if sink is None or event_type not in (
            EquityEventType.BUY,
            EquityEventType.SELL,
        ):
            return
        signed = quantity if event_type is EquityEventType.BUY else -quantity
        sink(ticker, self.current_date, signed)

    # Se o jogador liberou a venda de Prefixado e IPCA+ na cobertura automática; sem a
    # fonte (testes, sem perfil) só os títulos sem perda de marcação são vendidos
    _cover_marked_source: Callable[[UUID], bool] | None = None

    def use_cover_marked(self, source: Callable[[UUID], bool]) -> None:
        self._cover_marked_source = source

    # O caixa de uma gestora é de quem a opera: a fonte devolve (client_id de cada operador, id
    # da gestora) para a conta da gestora e nulo para as demais, que falam por si
    _account_route: Callable[[UUID], tuple[tuple[UUID, ...], int] | None] | None = None

    def use_account_route(
        self, source: Callable[[UUID], tuple[tuple[UUID, ...], int] | None]
    ) -> None:
        self._account_route = source

    # O teto de fatia do Fundo Soberano: a fonte devolve quantos papéis ainda cabem na compra do
    # ativo pela conta `client_id` e nulo para as demais contas, que não têm teto
    _sovereign_room: Callable[[UUID, str], Decimal | None] | None = None

    def use_sovereign_room(self, source: Callable[[UUID, str], Decimal | None]) -> None:
        self._sovereign_room = source

    # A situação de alavancagem das gestoras: a fonte recebe a conta e a ordem pendente a deixar de
    # fora da soma, e devolve nulo para as contas que não são de gestora
    _fund_exposure: Callable[[UUID, str | None], FundExposure | None] | None = None

    def use_fund_exposure(
        self, source: Callable[[UUID, str | None], FundExposure | None]
    ) -> None:
        self._fund_exposure = source

    def fund_exposure(
        self, client_id: UUID, skip_order_id: str | None = None
    ) -> FundExposure | None:
        """O limite de alavancagem da gestora dona da conta; nulo na conta pessoal."""
        source = self._fund_exposure
        return None if source is None else source(client_id, skip_order_id)

    def fund_opening_cap(
        self, client_id: UUID, ticker: str, selling: bool, price: Decimal | None
    ) -> Decimal | None:
        """A maior quantidade que a ordem alavancada da gestora executa a este preço; nulo na conta pessoal.

        Vender o que se tem e recomprar o que se deve passam sempre; o resto cabe no que o tipo
        ainda deixa prender.
        """
        exposure = self.fund_exposure(client_id)
        if exposure is None:
            return None
        free = (
            self.broker.get_available_position(client_id, ticker)
            if selling
            else self.leverage.short_size(client_id, ticker)
        )
        money = exposure.headroom / OPENING_SHARE
        return free + self.affordable(ticker, money, price)

    def fund_opening_refusal(self, order: Order) -> str | None:
        """Por que a gestora não envia esta ordem alavancada; nulo quando pode, e sempre nulo na conta pessoal."""
        client_id = order.client_id
        exposure = self.fund_exposure(client_id)
        if exposure is None:
            return None
        selling = order.action == OrderAction.SELL
        limit = (
            order.reserved_price if isinstance(order, LimitOrder | StopOrder) else None
        )
        price = self.estimated_price(order.ticker, order.action, limit)
        if price is None:
            return None
        plan = self.leverage.plan(
            client_id,
            order.ticker,
            selling,
            order.size,
            price,
            owned=self.broker.get_available_position(client_id, order.ticker)
            if selling
            else Decimal(0),
        )
        return exposure.refusal(opening_own_money(plan.value))

    def buy_room(self, client_id: UUID, ticker: str) -> Decimal | None:
        """Quantos papéis o teto da conta ainda deixa comprar do ativo; nulo na conta sem teto."""
        return self._sovereign_room(client_id, ticker) if self._sovereign_room else None

    def audience(self, client_id: UUID) -> tuple[tuple[UUID, ...], int | None]:
        """Quem recebe o tempo real da conta `client_id`, e a gestora que o evento carrega (nula na pessoal)."""
        route = self._account_route(client_id) if self._account_route else None
        return route if route is not None else ((client_id,), None)

    def get_cash(self, client_id: UUID) -> Decimal:
        with self._lock:
            return self._cash[client_id]

    def contributed(self, client_id: UUID) -> Decimal:
        """O capital que a conta recebeu além do saldo inicial: aportes, salários, despesas e imprevistos, com o sinal do caixa."""
        with self._lock:
            return self._contributed[client_id]

    def forget(self, client_id: UUID) -> None:
        """A próxima leitura da conta vem do banco: caixa, carteiras, empréstimos e derivativos."""
        with self._lock:
            self._cash.pop(client_id, None)
            self._contributed.pop(client_id, None)
        self.broker.forget(client_id)
        self.fixed_broker.forget(client_id)
        self.credit_book.forget(client_id)
        self.derivatives.forget(client_id)

    def _covers_marked(self, client_id: UUID) -> bool:
        """O título marcado como reserva só entra na conta pessoal que o jogador liberou no perfil."""
        source = self._cover_marked_source
        return (
            self.audience(client_id)[1] is None
            and source is not None
            and source(client_id)
        )

    def coverable_cash(self, client_id: UUID) -> Decimal:
        """O caixa que um débito automático alcança: o de agora mais a renda fixa que a cobertura venderia."""
        return self.get_cash(client_id) + self.fixed_broker.cover_capacity(
            client_id, self._covers_marked(client_id)
        )

    def cover_before_debit(
        self, client_id: UUID, needed: Decimal, kind: CashflowEventType
    ) -> None:
        """
        A porta única dos débitos automáticos: com o caixa abaixo de `needed`, vende
        renda fixa antes de debitar (sem trava de operação, porque a ação é do sistema)
        e avisa o jogador de cada título vendido. Sem renda fixa bastante, cobre o que dá.
        """
        shortfall = needed - self.get_cash(client_id)
        if needed <= 0 or shortfall <= 0:
            return
        audience, account = self.audience(client_id)
        sales = self.fixed_broker.sell_for_cash(
            client_id, shortfall, self._covers_marked(client_id), kind
        )
        # O aviso vai a quem opera a conta: o dono da pessoal ou os gestores da gestora
        for sale in sales:
            payload = AutoRedeemEventDTO(
                asset_name=sale.asset.name,
                net_amount=sale.net,
                reason=COVER_REASONS[kind],
                account=account,
            ).to_json()
            for recipient in audience:
                notify("auto_redeem", payload, to=recipient)

    def _move_cash(
        self,
        client_id: UUID,
        delta: Decimal,
        event_type: CashflowEventType,
        life_event_key: str | None = None,
        ticker: str | None = None,
        quantity: Decimal | None = None,
        covered_type: CashflowEventType | None = None,
        property_detail: PropertyDetailDTO | None = None,
        profession_detail: ProfessionDetailDTO | None = None,
        derivative_code: str | None = None,
    ) -> None:
        with self._lock:
            self._cash[client_id] += delta
            new_cash = self._cash[client_id]
            if event_type in CONTRIBUTION_TYPES:
                self._contributed[client_id] += delta
        EventManager.push_event(
            CashflowEventDTO(
                simulation_id=self.simulation_id,
                player_id=UserManager.get_player_id(client_id),
                event_type=event_type,
                amount=abs(delta),
                event_date=self.current_date,
                life_event_key=life_event_key,
                ticker=ticker,
                quantity=quantity,
                covered_type=covered_type,
                property_detail=property_detail,
                profession_detail=profession_detail,
                derivative_code=derivative_code,
            )
        )
        audience, account = self.audience(client_id)
        if account is None:
            self._count_statement_entry(client_id)
        payload = CashUpdateEventDTO(cash=new_cash, account=account).to_json()
        for recipient in audience:
            notify("cash_update", payload, to=recipient)
        if self.on_cash_moved is not None:
            self.on_cash_moved(audience, account, event_type)

    def _count_statement_entry(self, client_id: UUID) -> None:
        with self._lock:
            self._statement_news[client_id] = self._statement_news.get(client_id, 0) + 1

    def take_statement_news(self) -> dict[UUID, int]:
        """Os lançamentos novos de cada jogador desde o último aviso; zera a contagem."""
        with self._lock:
            news, self._statement_news = self._statement_news, {}
            return news

    def clear_statement_news(self, client_id: UUID) -> None:
        """O jogador acabou de ler o extrato: o que veio antes não é mais novidade."""
        with self._lock:
            self._statement_news.pop(client_id, None)

    def pay_dividend(self, client_id: UUID, ticker: str, amount: Decimal) -> None:
        """Provento bruto de `ticker` no caixa do jogador."""
        self._move_cash(client_id, amount, CashflowEventType.DIVIDEND, ticker=ticker)
        self.record_realized(client_id, "dividends", amount)
        if self.on_dividend is not None:
            self.on_dividend(client_id, ticker, amount)

    def record_settlement(
        self,
        client_id: UUID,
        side: EquityEventType,
        ticker: str,
        size: Decimal,
        price: Decimal,
    ) -> None:
        """Avisa a quem acompanha as contas que a conta liquidou uma compra ou uma venda."""
        if self.on_settled is not None:
            self.on_settled(client_id, side, ticker, size, price)

    def record_realized(
        self, client_id: UUID, kind: RealizedKind, amount: Decimal
    ) -> None:
        """Avisa a quem acompanha o lucro realizado que a carteira realizou `amount` (negativo é perda)."""
        if self.on_realized is not None:
            self.on_realized(client_id, kind, amount)

    def apply_corporate_events(
        self,
        events: list[CorporateEventDTO],
        candles: list[CandleDTO],
        client_ids: list[UUID],
    ) -> dict[UUID, PlayerCorporateActions]:
        """
        Aplica à abertura do dia os eventos com data ex em (dia anterior, hoje]. As
        ordens abertas do ativo saem do book antes do desdobramento: o preço delas
        está na unidade antiga. Devolve, por jogador, o que foi aplicado.
        """
        if not events:
            return {}
        tickers = {stock.id: ticker for ticker, stock in self.stocks.items()}
        splits = {e.stock_id for e in events if e.kind is CorporateEventKind.SPLIT}
        for stock_id in splits:
            if stock_id in tickers:
                self.matching_engine.cancel_ticker(tickers[stock_id])
        closes = {c.ticker: to_decimal(c.close) for c in candles}
        classes = {ticker: stock.asset_class for ticker, stock in self.stocks.items()}
        applied = self.broker.apply_corporate_events(
            events, tickers, classes, closes, client_ids
        )
        self.derivatives.apply_corporate_events(events, tickers, client_ids)
        return applied

    def move_leverage_cash(
        self,
        client_id: UUID,
        delta: Decimal,
        event_type: CashflowEventType,
        ticker: str,
    ) -> None:
        """Movimento de caixa de uma operação alavancada, gravado com o ativo para refazer o livro."""
        self._move_cash(client_id, delta, event_type, ticker=ticker)

    def move_derivative_cash(
        self,
        client_id: UUID,
        delta: Decimal,
        event_type: CashflowEventType,
        code: str,
        ticker: str | None,
    ) -> None:
        """Movimento de caixa de uma opção (com o ativo) ou de um contrato futuro, com o código dele."""
        self._move_cash(
            client_id, delta, event_type, ticker=ticker, derivative_code=code
        )

    def move_bank_cash(
        self, client_id: UUID, delta: Decimal, event_type: CashflowEventType
    ) -> None:
        """O caixa do negócio de um banco com o público, o governo e os donos das ações dele."""
        if delta:
            self._move_cash(client_id, delta, event_type)

    def record_leverage(
        self,
        client_id: UUID,
        event_type: CashflowEventType,
        amount: Decimal,
        ticker: str,
    ) -> None:
        """Lançamento sem efeito no caixa (renda fixa bloqueada, empréstimo capitalizado, corte forçado) que o livro das operações alavancadas lê."""
        if self.audience(client_id)[1] is None:
            self._count_statement_entry(client_id)
        EventManager.push_event(
            CashflowEventDTO(
                simulation_id=self.simulation_id,
                player_id=UserManager.get_player_id(client_id),
                event_type=event_type,
                amount=amount,
                event_date=self.current_date,
                ticker=ticker,
            )
        )

    def add_cash(
        self,
        client_id: UUID,
        cash: Decimal,
        event_type: CashflowEventType,
        *,
        ticker: str | None = None,
        quantity: Decimal | None = None,
        covered_type: CashflowEventType | None = None,
    ) -> None:
        """Soma `cash` (negativo retira) ao caixa; o tipo do lançamento tem o sinal do movimento."""
        if cash != 0 and (cash > 0) != (event_type.sign > 0):
            raise ValueError(f"{event_type.value} não move o caixa neste sentido")
        self._move_cash(
            client_id,
            cash,
            event_type,
            ticker=ticker,
            quantity=quantity,
            covered_type=covered_type,
        )

    # Toda captação de gestora (oferta pelo livro e preferência da emissão) entra por
    # `credit_fund_offer`: a comissão dos Banqueiros de ofertas sai do valor captado ali.
    # A fonte devolve o client_id de cada Banqueiro da sala; vazia, a gestora fica com tudo
    _offer_bankers_source: Callable[[], list[UUID]] | None = None

    def use_offer_bankers(self, source: Callable[[], list[UUID]]) -> None:
        self._offer_bankers_source = source

    def _offer_split(self, amount: Decimal) -> tuple[list[UUID], Decimal]:
        """Os Banqueiros da sala e a parte de cada um: a comissão total é repartida em partes iguais."""
        source = self._offer_bankers_source
        bankers = source() if source else []
        if not bankers:
            return [], Decimal(0)
        return bankers, cents(amount * OFFER_COMMISSION_RATE / len(bankers))

    def offer_commission_on(self, amount: Decimal) -> Decimal:
        """A comissão total que uma captação de `amount` paga aos Banqueiros de ofertas."""
        bankers, share = self._offer_split(amount)
        return share * len(bankers)

    def credit_fund_offer(
        self,
        client_id: UUID,
        amount: Decimal,
        event: CashflowEventType = CashflowEventType.FUND_OFFER_PROCEEDS,
    ) -> None:
        """Dinheiro da captação da entidade, já sem a comissão dos Banqueiros de ofertas."""
        bankers, share = self._offer_split(amount)
        self._move_cash(client_id, amount - share * len(bankers), event)
        if share > 0:
            for banker in bankers:
                self._move_cash(banker, share, CashflowEventType.OFFER_COMMISSION)

    def credit_fund_subscription(
        self,
        client_id: UUID,
        amount: Decimal,
        event: CashflowEventType = CashflowEventType.FUND_MAKER_SUBSCRIPTION,
    ) -> None:
        """Dinheiro sintético da subscrição do formador no caixa da entidade."""
        self._move_cash(client_id, amount, event)

    def charge_fund_fee(
        self, client_id: UUID, amount: Decimal, performance: bool
    ) -> None:
        """A taxa de administração ou de performance sai do caixa da gestora, que pode ficar negativo."""
        self._move_cash(
            client_id,
            -amount,
            CashflowEventType.FUND_PERFORMANCE_FEE
            if performance
            else CashflowEventType.FUND_MANAGEMENT_FEE,
        )

    def charge_fund_distribution(self, client_id: UUID, amount: Decimal) -> None:
        """O rendimento mensal sai do caixa da gestora; cada cotista o recebe como provento."""
        self._move_cash(client_id, -amount, CashflowEventType.FUND_DISTRIBUTION)

    def charge_fund_merge_exit(self, client_id: UUID, amount: Decimal) -> None:
        """O pagamento a quem votou contra a fusão sai do caixa da gestora; o cotista o recebe como venda das cotas."""
        self._move_cash(client_id, -amount, CashflowEventType.FUND_MERGE_EXIT)

    def merge_cash(self, source: UUID, target: UUID, amount: Decimal) -> None:
        """O caixa da gestora incorporada passa inteiro à incorporadora."""
        self._move_cash(source, -amount, CashflowEventType.FUND_MERGE_OUT)
        self._move_cash(target, amount, CashflowEventType.FUND_MERGE_IN)

    def receive_fund_fee(
        self, client_id: UUID, amount: Decimal, performance: bool
    ) -> None:
        """A taxa que a gestora pagou entra no caixa pessoal do gestor."""
        self._move_cash(
            client_id,
            amount,
            CashflowEventType.FUND_PERFORMANCE_FEE_INCOME
            if performance
            else CashflowEventType.FUND_MANAGEMENT_FEE_INCOME,
        )

    def transfer_cash(
        self,
        source: UUID,
        target: UUID,
        amount: Decimal,
        events: tuple[CashflowEventType, CashflowEventType],
    ) -> None:
        """A integralização em caixa: sai da carteira do gestor e entra na da entidade, com os
        lançamentos de saída e de entrada do tipo dela."""
        outgoing, incoming = events
        self._move_cash(source, -amount, outgoing)
        self._move_cash(target, amount, incoming)

    def add_contribution(self, client_id: UUID, amount: Decimal) -> None:
        """Adiciona aporte mensal (não conta como retorno de investimento)"""
        self._move_cash(client_id, amount, CashflowEventType.CONTRIBUTION)

    def pay_income_tax(self, client_id: UUID, amount: Decimal) -> None:
        """Debita o DARF, vendendo renda fixa antes se o caixa não cobre; o que faltar fica como dívida com a Receita."""
        self.cover_before_debit(client_id, amount, CashflowEventType.TAX)
        self._move_cash(client_id, -amount, CashflowEventType.TAX)

    def pay_salary(
        self, client_id: UUID, amount: Decimal, commission_capped: bool | None = None
    ) -> None:
        """Credita o salário do mês; o do Corretor leva se a comissão do mês bateu o teto."""
        detail = (
            None
            if commission_capped is None
            else ProfessionDetailDTO(commission_capped=commission_capped)
        )
        self._move_cash(
            client_id, amount, CashflowEventType.SALARY, profession_detail=detail
        )

    def pay_thirteenth_salary(self, client_id: UUID, amount: Decimal) -> None:
        """Credita o 13º de dezembro."""
        self._move_cash(client_id, amount, CashflowEventType.THIRTEENTH_SALARY)

    def pay_legacy(self, client_id: UUID, amount: Decimal) -> None:
        """Credita o legado do presidente que deixou o cargo ao fim do mandato."""
        self._move_cash(client_id, amount, CashflowEventType.PRESIDENT_LEGACY)

    def pay_expense(self, client_id: UUID, amount: Decimal) -> None:
        """Debita a despesa do mês, vendendo renda fixa antes se o caixa não cobre; o que faltar cai no cheque especial."""
        self.cover_before_debit(client_id, amount, CashflowEventType.EXPENSE)
        self._move_cash(client_id, -amount, CashflowEventType.EXPENSE)

    def charge_unexpected(
        self, client_id: UUID, amount: Decimal, key: LifeEventKey
    ) -> None:
        """Debita um imprevisto, vendendo renda fixa antes se o caixa não cobre; a demissão entra com valor zero, para ficar no histórico."""
        self.cover_before_debit(client_id, amount, CashflowEventType.UNEXPECTED_EXPENSE)
        self._move_cash(
            client_id, -amount, CashflowEventType.UNEXPECTED_EXPENSE, key.value
        )

    def record_profession_switch(
        self, client_id: UUID, profession: Profession, payout: Decimal = Decimal(0)
    ) -> None:
        """Lança a troca de profissão no histórico da vida: a chave do evento é a nova profissão e o valor é o que os patrimônios travados da antiga deixaram no caixa."""
        self._move_cash(
            client_id,
            payout,
            CashflowEventType.PROFESSION_SWITCHED,
            profession.value,
        )

    def record_profession_action(
        self,
        client_id: UUID,
        kind: str,
        payout: Decimal = Decimal(0),
        property_detail: PropertyDetailDTO | None = None,
        profession_detail: ProfessionDetailDTO | None = None,
    ) -> None:
        """Lança a ação da mecânica da profissão no histórico da vida: a chave do evento é o nome da ação e o valor é o que ela deixou no caixa (negativo quando tirou), zero na ação sem dinheiro; a ação sobre um imóvel leva o imóvel e o aluguel do contrato depois dela; a venda do Empreendedor, a troca de preço do Autônomo e o fim da trava do Exportador levam o dado da ação."""
        event_type = (
            CashflowEventType.PROFESSION_EXPENSE
            if payout < 0
            else CashflowEventType.PROFESSION_ACTION
        )
        self._move_cash(
            client_id,
            payout,
            event_type,
            ProfessionAction(kind).value,
            property_detail=property_detail,
            profession_detail=profession_detail,
        )

    def pay_capital_income(self, client_id: UUID, amount: Decimal) -> None:
        """Credita no caixa o rendimento positivo do capital da empresa, separado do lucro."""
        self._move_cash(client_id, amount, CashflowEventType.CAPITAL_INCOME)

    def reinvest_profit(self, client_id: UUID, amount: Decimal) -> None:
        """Tira do caixa a parte do lucro que vira capital da empresa; o capital entra no patrimônio no mesmo instante."""
        self._move_cash(client_id, -amount, CashflowEventType.CAPITAL_REINVESTMENT)

    def withdraw_fgts(self, client_id: UUID, amount: Decimal) -> None:
        """Credita no caixa o saldo do FGTS e a multa da demissão; a conta travada some do patrimônio no mesmo instante em que o caixa sobe."""
        self._move_cash(client_id, amount, CashflowEventType.FGTS_WITHDRAWAL)

    def receive_unexpected(
        self, client_id: UUID, amount: Decimal, key: LifeEventKey
    ) -> None:
        """Credita no caixa um imprevisto bom (restituição, herança, bônus...)."""
        self._move_cash(
            client_id, amount, CashflowEventType.UNEXPECTED_INCOME, key.value
        )

    def close_cash(self, client_id: UUID) -> None:
        """Zera o caixa da conta que fecha na quebra: a corretora cobre o que ficou negativo
        ou recolhe o que sobrou."""
        cash = self.get_cash(client_id)
        if cash == 0:
            return
        self.add_cash(
            client_id,
            -cash,
            CashflowEventType.FUND_CASH_SEIZED
            if cash > 0
            else CashflowEventType.FUND_DEBT_ABSORBED,
        )

    def charge_overdraft_interest(self, client_id: UUID, amount: Decimal) -> None:
        self._move_cash(client_id, -amount, CashflowEventType.OVERDRAFT_INTEREST)

    def receive_loan(self, client_id: UUID, amount: Decimal) -> None:
        self._move_cash(client_id, amount, CashflowEventType.LOAN_PROCEEDS)

    def pay_loan(self, client_id: UUID, amount: Decimal) -> None:
        """Debita parcela, amortização, quitação ou atraso; o caixa pode passar do saldo só quando quem chama já o conferiu."""
        self._move_cash(client_id, -amount, CashflowEventType.LOAN_PAYMENT)

    def pay_payroll_installment(self, client_id: UUID, amount: Decimal) -> None:
        """Debita a parcela do consignado na virada do mês, vendendo renda fixa antes se o salário e o caixa não cobrem; o que faltar cai no cheque especial."""
        self.cover_before_debit(client_id, amount, CashflowEventType.PAYROLL_PAYMENT)
        self._move_cash(client_id, -amount, CashflowEventType.PAYROLL_PAYMENT)

    def pay_campaign(
        self, client_id: UUID, amount: Decimal, event_type: CashflowEventType
    ) -> None:
        """Debita a contribuição mensal ou a doação de campanha; quem chama já conferiu o caixa."""
        self._move_cash(client_id, -amount, event_type)

    def assess_income_tax(self, player_id: int) -> list[MonthlyTax]:
        ledger, events = self._tax_books(player_id)
        return self._assess(player_id, events, self.current_date, ledger)

    def _tax_books(
        self, player_id: int
    ) -> tuple[TaxLedger | None, list[EquityEventDTO]]:
        """Os meses fechados do jogador e os eventos do mês corrente, que a apuração soma a eles.
        O mês fecha na primeira leitura do mês seguinte, com todos os eventos dele já gravados."""
        today = self.current_date
        current_month = (today.year, today.month)
        ledger = self._tax_ledgers.get(player_id)
        if ledger and ledger.next_month > current_month:
            ledger = None
        since = date(*ledger.next_month, 1) if ledger else None
        events = self.equity_log.read(player_id, since)
        if ledger is None or ledger.next_month < current_month:
            ledger = close_months(
                events,
                self._tax_asset_classes(),
                today,
                self.tax_policy_on,
                self.classification,
                ledger,
                self.derivatives.tax_results(player_id),
            )
            if ledger:
                self._tax_ledgers[player_id] = ledger
            else:
                self._tax_ledgers.pop(player_id, None)
        month_start = today.replace(day=1)
        return ledger, [e for e in events if e.event_date >= month_start]

    def _tax_asset_classes(self) -> dict[str, AssetClass]:
        return {ticker: s.asset_class for ticker, s in self.stocks.items()}

    def _assess(
        self,
        player_id: int,
        events: Sequence[EquityEventDTO],
        today: date,
        ledger: TaxLedger | None,
    ) -> list[MonthlyTax]:
        return assess(
            events,
            self._tax_asset_classes(),
            today,
            self.tax_policy_on,
            self.classification,
            ledger,
            self.derivatives.tax_results(player_id),
        )

    def asset_class(self, ticker: str) -> AssetClass | None:
        stock = self.stocks.get(ticker)
        return stock.asset_class if stock else None

    def check_quantity(self, ticker: str, quantity: Decimal) -> None:
        """Fração de unidade só vale para a classe fracionável; as demais negociam inteiros."""
        asset_class = self.asset_class(ticker)
        if (
            asset_class is not None
            and not asset_class.fractional
            and quantity != quantity.to_integral_value()
        ):
            raise UnprocessableEntityError("Este ativo só negocia quantidade inteira")

    def affordable(self, ticker: str, money: Decimal, price: Decimal | None) -> Decimal:
        """O que o dinheiro paga ao preço: inteiro, ou até oito casas na cripto."""
        asset_class = self.asset_class(ticker)
        return affordable_quantity(
            money,
            price,
            fractional=asset_class is not None and asset_class.fractional,
        )

    def estimated_price(
        self, ticker: str, action: OrderAction, limit_price: float | None
    ) -> Decimal | None:
        """O limite; a mercado, o melhor do outro lado do book; sem book, o último fechamento."""
        if limit_price is not None:
            return to_decimal(limit_price)
        book = self.matching_engine.order_book
        best = (
            book.best_sell(ticker)
            if action == OrderAction.BUY
            else book.best_buy(ticker)
        )
        if best is not None:
            return to_decimal(best.price)
        last = self.matching_engine.market_data.get_last(ticker)
        return to_decimal(last.close) if last else None

    def size_budget_order(self, order: MarketOrder) -> None:
        """Dá à compra por valor a quantidade que o valor paga ao melhor preço de hoje."""
        price = self.estimated_price(order.ticker, order.action, None)
        order.size = order.remaining = self.affordable(
            order.ticker, required(order.budget), price
        )
        if order.size <= 0:
            raise UnprocessableEntityError("O valor não paga uma unidade")

    def size_max_order(self, order: Order) -> None:
        """Dá à ordem o limite inteiro de agora: o que o caixa paga na compra, o que está livre na venda."""
        if order.action == OrderAction.SELL:
            size = self.broker.get_available_position(order.client_id, order.ticker)
            if size <= 0:
                position = self.broker.get_positions(order.client_id).get(order.ticker)
                if position is not None and position.lent > 0:
                    raise UnprocessableEntityError(lent_shares_refusal(position.lent))
                if position is not None and position.covering > 0:
                    raise UnprocessableEntityError(
                        covering_shares_refusal(position.covering)
                    )
                raise UnprocessableEntityError("Não há quantidade livre para vender")
            order.size = order.remaining = size
            return
        cash = self.get_cash(order.client_id)
        pending = isinstance(order, LimitOrder | StopOrder)
        if order.leveraged and pending:
            self.leverage.require_no_short(order.client_id, order.ticker)
        # A limitada e a stop pesam no caixa pelo preço que reservam
        limit = order.reserved_price if pending else None
        price = self.estimated_price(order.ticker, order.action, limit)
        # A compra pendente soma a garantia só da parte da venda que as outras ordens ainda não contam
        counted = (
            self.leverage.counted_cover(order.client_id, order.ticker)
            if pending and not order.leveraged
            else Decimal(0)
        )
        order.size = order.remaining = self.leverage.max_buy(
            order.client_id,
            order.ticker,
            cash,
            price,
            leveraged=order.leveraged,
            counted=counted,
        )
        if order.size <= 0:
            raise UnprocessableEntityError("O caixa não paga uma unidade")
        if order.leveraged:
            self._cap_max_to_fund(order, price)
        # A conta com teto de fatia compra no máximo o que cabe sob ele
        room = self.buy_room(order.client_id, order.ticker)
        if room is not None:
            if room <= 0:
                raise UnprocessableEntityError("O fundo já está no teto de fatia")
            order.size = order.remaining = min(order.size, room)
        # A compra a mercado gasta no máximo o que o Máx pagou, como a compra por valor
        if isinstance(order, MarketOrder):
            if order.leveraged:
                # Com margem, o caixa e a renda fixa bloqueável são a metade de cada compra
                power = (
                    max(cash, Decimal(0)) + self.leverage.blockable(order.client_id)
                ) / OPENING_SHARE
                order.budget = max(power, required(price) * order.size)
            else:
                order.budget = self.leverage.cover_funds(
                    order.client_id, order.ticker, cash, order.size
                )

    def _cap_max_to_fund(self, order: Order, price: Decimal | None) -> None:
        """O Máx alavancado da gestora para no que o limite dela ainda deixa."""
        cap = self.fund_opening_cap(order.client_id, order.ticker, False, price)
        if cap is None or cap >= order.size:
            return
        if cap <= 0:
            exposure = required(self.fund_exposure(order.client_id))
            one_unit = opening_own_money(required(price))
            raise LeverageLimitError(required(exposure.refusal(one_unit)))
        order.size = order.remaining = cap

    def _trailing_per_share(self, ticker: str) -> Decimal:
        """O provento por ação dos últimos 12 meses do ativo: o que a venda a descoberto paga ao dono por ação."""
        stock = self.stocks.get(ticker)
        if stock is None:
            return Decimal(0)
        return self.dividends_per_share(self.current_date).get(stock.id, Decimal(0))

    def _leverage_preview(
        self,
        client_id: UUID,
        ticker: str,
        quantity: Decimal,
        plan: LeveragePlan | None,
        refusal: str | None = None,
    ) -> LeveragePreviewDTO | None:
        """A operação alavancada que a ordem abre; `refusal` é o motivo que já recusa a ordem antes da conferência da garantia."""
        if refusal is not None and (plan is None or plan.side is None):
            return LeveragePreviewDTO(
                side=LeveragedSide.MARGIN,
                quantity=quantity,
                value=Decimal(0),
                own_cash=Decimal(0),
                own_fi=Decimal(0),
                loan=Decimal(0),
                monthly_cost=Decimal(0),
                call_price=None,
                trailing_per_share=self._trailing_per_share(ticker),
                refusal=refusal,
            )
        if plan is None or plan.side is None:
            return None
        try:
            if plan.side is LeveragedSide.SHORT:
                self.leverage.require_free_shares(client_id, ticker, quantity)
            else:
                self.leverage.require_no_covering(client_id, ticker)
            self.leverage.validate_open(plan)
        except InsufficentCashError:
            refusal = refusal or (
                "O caixa e a renda fixa de liquidez diária não cobrem a sua parte."
            )
        except UnprocessableEntityError as exc:
            refusal = refusal or str(exc.detail)
        position = self.broker.get_positions(client_id).get(ticker)
        lent = position.lent if position else Decimal(0)
        note = (
            f"A compra com margem encerra o empréstimo das {format_quantity(lent)} ações."
            if plan.side is LeveragedSide.MARGIN and lent > 0
            else None
        )
        return LeveragePreviewDTO(
            side=plan.side,
            quantity=plan.quantity,
            value=plan.value,
            own_cash=plan.own_cash,
            own_fi=plan.own_fi,
            loan=plan.loan,
            monthly_cost=plan.monthly_cost,
            call_price=plan.call_price,
            trailing_per_share=self._trailing_per_share(ticker),
            refusal=refusal,
            note=note,
        )

    def preview_order(
        self,
        client_id: UUID,
        ticker: str,
        action: OrderAction,
        quantity: Decimal | None,
        limit_price: float | None,
        amount: Decimal | None = None,
        max_size: bool = False,
        leveraged: bool = False,
    ) -> OrderPreviewDTO:
        position = self.broker.get_positions(client_id).get(ticker)
        held = position.size if position else Decimal(0)
        reserved = position.reserved if position else Decimal(0)
        lent = position.lent if position else Decimal(0)
        free = position.free if position else Decimal(0)
        cash = self.get_cash(client_id)
        policy = self.tax_policy_on(self.current_date)
        asset_class = self.asset_class(ticker)
        tax_class = (asset_class or AssetClass.STOCK).tax_class
        exemption_limit = policy.exemption_limits.get(tax_class)

        price = self.estimated_price(ticker, action, limit_price)
        buying = action == OrderAction.BUY
        leveraged = leveraged and bool(asset_class and asset_class.leasable)
        desk = self.leverage
        pending = limit_price is not None
        # A compra com margem em ordem pendente não recompra: com venda a descoberto no ativo, é recusada
        margin_refused = (
            buying and leveraged and pending and desk.short_size(client_id, ticker) > 0
        )
        # A compra pendente soma a garantia só da parte da venda que as outras ordens ainda não contam
        counted = (
            desk.counted_cover(client_id, ticker)
            if buying and pending and not leveraged
            else Decimal(0)
        )
        if margin_refused:
            max_quantity = Decimal(0)
        elif buying:
            max_quantity = desk.max_buy(
                client_id, ticker, cash, price, leveraged=leveraged, counted=counted
            )
            room = self.buy_room(client_id, ticker)
            if room is not None:
                max_quantity = min(max_quantity, room)
        else:
            max_quantity = free
        # Depois de vender as ações livres: o que sobra garante a venda a descoberto
        sale_funds = desk.funds_after_sale(client_id, ticker, free, price or Decimal(0))
        max_short_quantity = (
            self.affordable(
                ticker,
                (max(sale_funds.cash, Decimal(0)) + sale_funds.fi_room) / OPENING_SHARE,
                price,
            )
            if asset_class and asset_class.leasable
            else None
        )
        leasable = bool(asset_class and asset_class.leasable)
        exposure = self.fund_exposure(client_id) if leasable else None
        if exposure is not None:
            short_cap = required(self.fund_opening_cap(client_id, ticker, True, price))
            max_short_quantity = min(
                required(max_short_quantity), max(short_cap - free, Decimal(0))
            )
            if leveraged and buying:
                buy_cap = required(
                    self.fund_opening_cap(client_id, ticker, False, price)
                )
                max_quantity = min(max_quantity, buy_cap)
        # No Máx a quantidade é o limite inteiro; por valor, a que o valor paga ao preço estimado
        if max_size:
            quantity = max_quantity
        elif quantity is None:
            quantity = self.affordable(ticker, required(amount), price)
        self.check_quantity(ticker, quantity)

        total = (price or Decimal(0)) * quantity
        funds = (
            desk.cover_funds(client_id, ticker, cash, quantity, counted)
            if buying
            else cash
        )
        cover_release = funds - cash
        if buying and pending:
            # A ordem pendente tira do caixa só o que a garantia da venda não paga
            cash_after = cash - max(total - cover_release, Decimal(0))
        else:
            cash_after = cash - total + cover_release if buying else cash + total
        held_after = held + quantity if buying else max(held - quantity, Decimal(0))
        plan = None
        if leveraged and price is not None and quantity > 0:
            owned = Decimal(0) if buying else min(quantity, free)
            covered = min(quantity, max(-held, Decimal(0))) if buying else Decimal(0)
            plan = self.leverage.plan(
                client_id,
                ticker,
                not buying,
                quantity,
                price,
                owned,
                free_cash=funds - covered * price if buying else None,
            )
            if plan.side is not None:
                # A parte alavancada só tira do caixa a parte do jogador; o resto é venda emprestada ou empréstimo
                cash_after = (
                    cash - covered * price + cover_release
                    if buying
                    else desk.funds_after_sale(client_id, ticker, owned, price).cash
                ) - plan.own_cash
                held_after = held + quantity if buying else held - quantity
        # Sem posição, o preço estimado é a melhor marcação do que a ordem compra
        mark = self.get_current_price(position) if position else (price or Decimal(0))
        # A ordem troca dinheiro por ativo ao preço dela, venha o dinheiro do caixa, da garantia ou do
        # empréstimo: o patrimônio muda só pela distância entre esse preço e a marcação
        gain = quantity * mark - total
        assets_after = self.assets_value(client_id) + (gain if buying else -gain)
        refusal = MARGIN_BUY_WHILE_SHORT_REFUSAL if margin_refused else None
        if exposure is not None and plan is not None and refusal is None:
            refusal = exposure.refusal(plan.own_cash + plan.own_fi)
        leverage = self._leverage_preview(
            client_id,
            ticker,
            quantity,
            plan,
            refusal=refusal,
        )
        preview = OrderPreviewDTO(
            price=price,
            quantity=quantity,
            total=total,
            cash_before=cash,
            cash_after=cash_after,
            max_quantity=max_quantity,
            max_short_quantity=max_short_quantity,
            held=held,
            reserved=reserved,
            lent=lent,
            held_after=held_after,
            networth_share_after=ratio(held_after * mark, assets_after),
            profit=None,
            tax=None,
            tax_parts=[],
            tax_free_cause=None,
            month_sales_before=None,
            month_sales_after=None,
            exemption_limit=exemption_limit,
            tax_due_date=None,
            leverage=leverage,
            fund_leverage=None if exposure is None else fund_leverage_dto(exposure),
        )
        # O IR só alcança a parte que o jogador tem; o que passa dela é venda a descoberto
        sold = min(quantity, max(held, Decimal(0)))
        if buying or not position or price is None or sold <= 0:
            return preview
        quantity = sold

        # IR da venda: o imposto do mês com a venda hipotética menos o imposto sem ela
        player_id = UserManager.get_player_id(client_id)
        ledger, events = self._tax_books(player_id)
        sale = EquityEventDTO(
            simulation_id=self.simulation_id,
            player_id=player_id,
            event_date=self.current_date,
            ticker=ticker,
            event_type=EquityEventType.SELL,
            quantity=quantity,
            price=price,
            impact_factor=self.impact_factor_on(ticker, self.current_date),
        )
        today = self.current_date
        without = _month(self._assess(player_id, events, today, ledger), today)
        with_sale = required(
            _month(self._assess(player_id, [*events, sale], today, ledger), today)
        )
        profit = (price - position.avg_price) * quantity
        rule = sector_rule_of(ticker, policy, self.classification)
        change = sale_tax(
            without,
            with_sale,
            profit=profit,
            exempt_sector=rule is not None and rule.exempt,
        )

        def month_sales(month: MonthlyTax | None) -> Decimal | None:
            if exemption_limit is None:
                return None
            if month is None:
                return Decimal(0)
            crypto = tax_class is AssetClass.CRYPTO
            return month.crypto_sales if crypto else month.stock_sales

        return preview.model_copy(
            update={
                "profit": profit,
                "tax": change.tax,
                "tax_parts": change.parts,
                "tax_free_cause": change.free_cause,
                "month_sales_before": month_sales(without),
                "month_sales_after": month_sales(with_sale),
                "tax_due_date": darf_due_date(today.year, today.month),
            }
        )

    def update_market_data(
        self,
        stocks: list[CandleDTO],
        before_matching: Callable[[], None] | None = None,
    ) -> None:
        """
        Os candles do dia entram todos antes de o livro executar a primeira ordem;
        `before_matching` roda nesse intervalo, com o preço de abertura já conhecido.
        """
        for s in stocks:
            candle = Candle(
                ticker=s.ticker,
                price_date=s.price_date,
                open=s.open,
                high=s.high,
                low=s.low,
                close=s.close,
                volume=s.volume,
            )
            self.matching_engine.market_data.add_candle(candle)
        if before_matching is not None:
            before_matching()
        for s in stocks:
            self.matching_engine.on_tick(s.ticker)

    def get_current_price(self, position: Position) -> Decimal:
        """Último fechamento do ativo; sem candle no buffer, o preço médio da posição.

        A cota de gestora vale o preço de ranking do dia, o mesmo no snapshot e no ranking.
        """
        ranking = self.ranking_prices.get(position.ticker)
        if ranking is not None:
            return ranking
        candle = self.matching_engine.market_data.get_last(position.ticker)
        return to_decimal(candle.close) if candle else position.avg_price

    @cached_property
    def stocks(self) -> dict[str, StockDTO]:
        """Os ativos importados, estáveis na partida (nomes e classes só mudam na Central, fora dela), mais os ativos que a partida criou: cotas de gestora e ações de estatal fundada."""
        imported = {stock.ticker: stock for stock in repository.stock.get_stocks()}
        return {**imported, **self.created_stocks}

    def save_candle(self, candle: CandleDTO) -> None:
        """A vela do ativo da partida, gravada na série dela e nas séries de preço em memória."""
        repository.venture.save_candle(self.simulation_id, candle)
        self.prices.add(candle)
        if self.on_candle_saved is not None:
            self.on_candle_saved(candle)

    def add_created_stock(self, stock: StockDTO) -> None:
        """O ativo criado na partida, cota de gestora ou ação de estatal fundada, entra no catálogo dela."""
        self.created_stocks[stock.ticker] = stock
        self.__dict__.pop("stocks", None)

    @cached_property
    def classification(self) -> dict[str, StockSegmentDTO]:
        """
        Setor e segmento de cada ação, lidos uma vez por partida: a classificação
        se edita na Central de dados, que só abre com a partida parada.
        """
        return repository.stock.get_classification()

    def position_dto(self, client_id: UUID, position: Position) -> PositionDTO:
        """A posição com o preço de agora e, quando há, a operação alavancada dela."""
        price = self.get_current_price(position)
        dto = position.to_dto(price)
        update: dict[str, object] = {}
        info = self.leverage.position_info(client_id, position.ticker, price)
        if info:
            update["leverage"] = info
        lending = self._position_lending(client_id, position)
        if lending:
            update["lending"] = lending
        return dto.model_copy(update=update) if update else dto

    def _position_lending(
        self, client_id: UUID, position: Position
    ) -> PositionLendingDTO | None:
        """O empréstimo da posição na conta pessoal: ativo emprestável e sem margem."""
        if position.size <= 0 or self.audience(client_id)[1] is not None:
            return None
        if not self.leverage.leasable(position.ticker):
            return None
        if self.leverage.side(client_id, position.ticker) is not None:
            return None
        return PositionLendingDTO(
            enabled=position.lending,
            lent=position.lent,
            return_on=position.return_on,
            monthly_income=self.leverage.lending_income_month(position),
        )

    def _holdings(
        self, client_id: UUID
    ) -> tuple[list[PositionDTO], list[FixedIncomePosition], Decimal]:
        """Renda variável, renda fixa e caixa do jogador num instante só."""
        with self._lock:
            equity = [
                self.position_dto(client_id, pos)
                for pos in self.broker.get_positions(client_id).values()
                if pos.size != 0
            ]
            fixed = list(self.fixed_broker.get_fixed_positions(client_id).values())
            return equity, fixed, self._cash[client_id]

    def _equity_term(self, client_id: UUID, equity: Iterable[PositionDTO]) -> Decimal:
        """O termo de ações do patrimônio: o valor das posições (a venda a descoberto entra negativa), mais a garantia em caixa, menos o empréstimo da margem, mais as opções e os contratos futuros com a garantia deles."""
        positions = sum((p.current_value for p in equity), Decimal(0))
        return (
            positions
            + self.leverage.collateral_cash(client_id)
            - self.leverage.loans(client_id)
            + self.derivatives.value(client_id)
            + self.derivatives.guarantee(client_id)
        )

    @staticmethod
    def _owned_value(equity: Iterable[PositionDTO]) -> Decimal:
        """O valor do que o jogador possui: a venda a descoberto fica fora."""
        return sum((p.current_value for p in equity if p.current_value > 0), Decimal(0))

    def equity_positions(self, client_id: UUID) -> list[PositionDTO]:
        """As posições de renda variável abertas da conta, a preço de agora."""
        return self._holdings(client_id)[0]

    def fixed_market_value(
        self,
        positions: Iterable[FixedIncomePosition],
        quotes: FixedIncomeQuotes | None = None,
    ) -> Decimal:
        """O que a renda fixa vale vendida hoje: o Tesouro entra pelo preço de mercado; `quotes` é a cotação do dia que quem varre várias contas divide."""
        if quotes is None:
            quotes = self.fixed_quotes()
        return sum(
            (p.market_value(self.current_date, quotes) for p in positions), Decimal(0)
        )

    def balance_sheet(
        self, client_id: UUID, quotes: FixedIncomeQuotes | None = None
    ) -> BalanceSheet:
        """Ações, renda fixa, caixa e dívida do dia: o que o snapshot guarda, sem montar o portfólio da tela."""
        equity, fixed, cash = self._holdings(client_id)
        equity_by_class: dict[AssetClass, Decimal] = {}
        short_value = Decimal(0)
        for p in equity:
            if p.current_value <= 0:
                short_value += p.current_value
                continue
            asset_class = self.stocks[p.ticker].asset_class
            equity_by_class[asset_class] = (
                equity_by_class.get(asset_class, Decimal(0)) + p.current_value
            )
        return BalanceSheet(
            total_equity=self._equity_term(client_id, equity),
            total_fixed=self.fixed_market_value(fixed, quotes)
            + self.receivables(client_id),
            total_cash=cash,
            total_debt=self.credit_book.debt(client_id, self.current_date),
            equity_by_class=equity_by_class,
            total_locked=self.locked_value(client_id),
            short_value=short_value,
            collateral_cash=self.leverage.collateral_cash(client_id),
            margin_loan=self.leverage.loans(client_id),
            derivative_value=self.derivatives.value(client_id),
            derivative_guarantee=self.derivatives.guarantee(client_id),
        )

    def liquid_wealth(self, client_id: UUID) -> Decimal:
        """O caixa mais a renda fixa e o Tesouro a preço de mercado: o patrimônio de quem sobra no mês, sem ações e sem conta travada."""
        with self._lock:
            fixed = list(self.fixed_broker.get_fixed_positions(client_id).values())
            return self._cash[client_id] + self.fixed_market_value(fixed)

    _locked_assets_source: Callable[[UUID], list[LockedAssetDTO]] | None = None

    def use_locked_assets(self, source: Callable[[UUID], list[LockedAssetDTO]]) -> None:
        """Os patrimônios travados de cada jogador (o FGTS) vêm de quem guarda o estado da profissão."""
        self._locked_assets_source = source

    def locked_assets(self, client_id: UUID) -> list[LockedAssetDTO]:
        """Os patrimônios travados do jogador; conta sem profissão não tem."""
        source = self._locked_assets_source
        return [] if source is None else source(client_id)

    def locked_value(self, client_id: UUID) -> Decimal:
        """O saldo travado do jogador, que conta no patrimônio: a soma dos patrimônios travados."""
        return sum((asset.value for asset in self.locked_assets(client_id)), Decimal(0))

    _bank_claims_source: Callable[[UUID], list[BankClaimViewDTO]] | None = None

    def use_bank_claims(self, source: Callable[[UUID], list[BankClaimViewDTO]]) -> None:
        """Os títulos de banco quebrado à espera do pagamento vêm de quem guarda as massas."""
        self._bank_claims_source = source

    def bank_claims(self, client_id: UUID) -> list[BankClaimViewDTO]:
        source = self._bank_claims_source
        return [] if source is None else source(client_id)

    _debenture_claims_source: Callable[[UUID], Decimal] | None = None

    def use_debenture_claims(self, source: Callable[[UUID], Decimal]) -> None:
        """O valor dos créditos de calote de cada conta vem de quem os guarda."""
        self._debenture_claims_source = source

    def debenture_claims_value(self, client_id: UUID) -> Decimal:
        source = self._debenture_claims_source
        return Decimal(0) if source is None else source(client_id)

    def receivables(self, client_id: UUID) -> Decimal:
        """O que a conta tem a receber fora da carteira: o crédito que um banco deu, o título
        de um banco quebrado e o crédito de um calote."""
        return (
            self.venture_receivables.get(client_id, Decimal(0))
            + sum((claim.value for claim in self.bank_claims(client_id)), Decimal(0))
            + self.debenture_claims_value(client_id)
        )

    def assets_value(self, client_id: UUID) -> Decimal:
        """Caixa, ações, renda fixa e saldo travado, sem descontar a dívida."""
        equity, fixed, cash = self._holdings(client_id)
        return assets_of(
            cash=cash,
            equity=self._equity_term(client_id, equity),
            fixed=self.fixed_market_value(fixed) + self.receivables(client_id),
            locked=self.locked_value(client_id),
        )

    def short_obligation(self, client_id: UUID) -> Decimal:
        """O valor de mercado das ações que o cliente vendeu a descoberto, em módulo."""
        return -sum(
            (p.current_value for p in self.equity_positions(client_id) if p.size < 0),
            Decimal(0),
        )

    def networth(self, client_id: UUID, debt: Decimal) -> Decimal:
        """O patrimônio líquido de `debt` reais de dívida, pela definição única do patrimônio."""
        equity, fixed, cash = self._holdings(client_id)
        return networth_of(
            cash=cash,
            equity=self._equity_term(client_id, equity),
            fixed=self.fixed_market_value(fixed) + self.receivables(client_id),
            locked=self.locked_value(client_id),
            debt=debt,
        )

    def get_portfolio(self, client_id: UUID) -> PortfolioDTO:
        equity, fixed, cash = self._holdings(client_id)
        policy = self.tax_policy_on(self.current_date)

        # A renda variável mostrada é o que o jogador possui; o patrimônio soma também a venda a
        # descoberto, a garantia e o empréstimo da margem
        variable_income_value = self._owned_value(equity)
        quotes = self.fixed_quotes()
        fixed_income_value = self.fixed_market_value(fixed)
        invested_value = variable_income_value + fixed_income_value
        # O título de banco quebrado e o crédito de calote contam no patrimônio fora da renda
        # fixa: não rendem
        claims = self.bank_claims(client_id)
        claims_value = sum((claim.value for claim in claims), Decimal(0))
        default_value = self.debenture_claims_value(client_id)
        # Os percentuais de alocação são sobre os ativos; o patrimônio é o líquido da dívida
        locked_value = self.locked_value(client_id)
        derivative_assets = self.derivatives.owned_value(client_id)
        total_assets = assets_of(
            cash=cash,
            equity=variable_income_value + derivative_assets,
            fixed=fixed_income_value + claims_value + default_value,
            locked=locked_value,
        )
        debt = self.credit_book.debt(client_id, self.current_date)
        total_networth = networth_of(
            cash=cash,
            equity=self._equity_term(client_id, equity),
            fixed=fixed_income_value + claims_value + default_value,
            locked=locked_value,
            debt=debt,
        )

        # O capital colocado é o inicial do jogador mais os aportes: aporte não é rendimento
        player_id = UserManager.get_player_id(client_id)
        starting_cash = repository.player.starting_cash([player_id])[player_id]
        capital_provided = starting_cash + self.contributed(client_id)

        # A pagar: o apurado que ainda não venceu, o saldo abaixo do mínimo do DARF
        # e o mês corrente até agora
        income_tax_paid = repository.user.get_total_cashflow(
            self.simulation_id, player_id, CashflowEventType.TAX
        )
        months = self.assess_income_tax(player_id)
        income_tax_assessed = sum((m.tax for m in months), Decimal(0))
        today = self.current_date
        this_month = next(
            (m for m in months if (m.year, m.month) == (today.year, today.month)), None
        )
        upcoming_due = [
            m.due_date
            for m in months
            if m.darf_amount and m.due_date and m.due_date >= today
        ]
        sectors = allocate_by_sector(
            {pos.ticker: pos.current_value for pos in equity if pos.current_value > 0},
            self.classification,
        )
        names = {ticker: s.name for ticker, s in self.stocks.items()}

        # Proventos: a soma por ativo vem do caixa; o rendimento usa o provento por ação do dia
        received = repository.portfolio.get_dividend_totals(
            self.simulation_id, player_id, trailing_window_start(today)
        )
        per_share = self.dividends_per_share(today)

        return PortfolioDTO(
            starting_cash=starting_cash,
            cash=cash,
            total_networth=total_networth,
            invested_value=invested_value,
            variable_income_value=variable_income_value,
            fixed_income_value=fixed_income_value,
            fixed_income_redeemable=total_redeemable(
                fixed, self.current_date, policy, quotes
            ),
            invested_pct=ratio(invested_value, total_assets),
            variable_income_pct=ratio(variable_income_value, invested_value),
            fixed_income_pct=ratio(fixed_income_value, invested_value),
            capital_provided=capital_provided,
            total_return_value=total_networth - capital_provided,
            total_return_pct=ratio(total_networth - capital_provided, capital_provided),
            variable_income_networth_pct=ratio(variable_income_value, total_assets),
            fixed_income_networth_pct=ratio(fixed_income_value, total_assets),
            cash_pct=ratio(cash, total_assets),
            locked_assets=[
                asset.model_copy(
                    update={"networth_pct": ratio(asset.value, total_assets)}
                )
                for asset in self.locked_assets(client_id)
            ],
            locked_value=locked_value,
            locked_networth_pct=ratio(locked_value, total_assets),
            derivatives=PortfolioDerivativesDTO(
                value=derivative_assets,
                networth_pct=ratio(derivative_assets, total_assets),
            )
            if derivative_assets
            else None,
            bank_claims=PortfolioClaimsDTO(
                value=claims_value,
                networth_pct=ratio(claims_value, total_assets),
                items=claims,
            )
            if claims
            else None,
            debenture_claims=PortfolioDefaultClaimsDTO(
                value=default_value,
                networth_pct=ratio(default_value, total_assets),
            )
            if default_value
            else None,
            assets_value=total_assets,
            debt=debt,
            income_tax_paid=income_tax_paid,
            income_tax_due=income_tax_assessed - income_tax_paid,
            income_tax_due_date=min(upcoming_due) if upcoming_due else None,
            dividends_total=sum((r.total for r in received.values()), Decimal(0)),
            dividends_12m=sum((r.recent for r in received.values()), Decimal(0)),
            month_stock_sales=this_month.stock_sales if this_month else Decimal(0),
            month_crypto_sales=this_month.crypto_sales if this_month else Decimal(0),
            income_tax_rules=_income_tax_rules(policy),
            variable_income=[
                self._position_dto(
                    pos, names, invested_value, per_share, received.get(pos.ticker)
                )
                for pos in equity
            ],
            sectors=sectors,
            effective_sectors=effective_sectors(sectors),
            fixed_income=[
                self._fixed_position_dto(pos, quotes, policy, invested_value)
                for pos in fixed
            ],
        )

    def _position_dto(
        self,
        pos: PositionDTO,
        names: dict[str, str],
        invested_value: Decimal,
        per_share: dict[int, Decimal],
        received: DividendTotal | None,
    ) -> PortfolioPositionDTO:
        stock = self.stocks[pos.ticker]
        # Ativo sem provento na janela rende 0%; a cripto não paga e fica sem rendimento
        paid = per_share.get(stock.id, Decimal(0))
        return PortfolioPositionDTO(
            **pos.model_dump(),
            name=names.get(pos.ticker, pos.ticker),
            asset_class=stock.asset_class,
            portfolio_pct=ratio(max(pos.current_value, Decimal(0)), invested_value),
            dividend_yield_12m=dividend_yield(
                paid, pos.current_price, stock.asset_class
            ),
            yield_on_cost=yield_on_cost(paid, pos.avg_price, stock.asset_class),
            dividends_received=received.total if received else Decimal(0),
        )

    def corporate_events(
        self, events: list[CorporateEventDTO]
    ) -> list[CorporateEventDTO]:
        """Os eventos com o provento na escala do preço da partida: o pagamento, o rendimento e o histórico leem o mesmo valor."""
        return scale_dividends(
            events,
            {stock.id: ticker for ticker, stock in self.stocks.items()},
            lambda ticker, day: repository.economic.dividend_factor(
                self.simulation_id, ticker, day
            ),
        )

    def dividends_per_share(self, today: date) -> dict[int, Decimal]:
        """
        O provento por ação dos últimos 12 meses de cada ativo, e o rendimento pago por
        cota no mesmo período.
        """
        since = add_months(today, -TRAILING_MONTHS)
        cached = self._per_share_cache
        if cached is not None and cached[0] == today:
            per_share = cached[1]
        else:
            # Os eventos até hoje não mudam durante o dia e valem para todos os jogadores
            events = self.corporate_events(self.event_log.between(since, today))
            per_share = trailing_per_share(events, today)
            self._per_share_cache = (today, per_share)
        if self.quota_records is None:
            return per_share
        # O rendimento da cota cai no meio do pregão, por isso é somado a cada leitura
        return per_share | self.quota_records.paid_per_quota(since, today)

    def _fixed_position_dto(
        self,
        pos: FixedIncomePosition,
        quotes: FixedIncomeQuotes,
        policy: TaxPolicy,
        invested_value: Decimal,
    ) -> FixedIncomePositionDTO:
        market_value = pos.market_value(self.current_date, quotes)
        value = pos.reais_value(quotes)
        return FixedIncomePositionDTO(
            asset=pos.asset,
            total_applied=pos.total_applied,
            current_value=value,
            market_value=market_value,
            mark=market_value - value,
            first_applied_date=pos.first_applied_date,
            return_value=value - pos.total_applied,
            return_pct=ratio(value - pos.total_applied, pos.total_applied),
            portfolio_pct=ratio(market_value, invested_value),
            redeemable_today=redeemable_today(pos, self.current_date, policy, quotes),
            usd_amount=pos.current_value if pos.marked_by_dollar else None,
            fx_rate=quotes.dollar if pos.marked_by_dollar else None,
        )

    def next(self, current_date: date) -> None:
        self.current_date = current_date

        self.fixed_income_market.refresh_assets(current_date)

        # Aplica juros dos ativos de renda fixa
        self.fixed_broker.apply_daily_interest(current_date)


def _income_tax_rules(policy: TaxPolicy) -> IncomeTaxRulesDTO:
    def rule(pool: LossPool, limit: Decimal | None = None) -> IncomeTaxRuleDTO:
        return IncomeTaxRuleDTO(rate=policy.rates[pool], exemption_limit=limit)

    return IncomeTaxRulesDTO(
        common=rule(LossPool.COMMON, policy.stock_exemption_limit),
        day_trade=rule(LossPool.DAY_TRADE),
        fii=rule(LossPool.FII),
        crypto=rule(LossPool.CRYPTO, policy.crypto_exemption_limit),
    )


def _month(months: list[MonthlyTax], today: date) -> MonthlyTax | None:
    return next(
        (m for m in months if (m.year, m.month) == (today.year, today.month)), None
    )
