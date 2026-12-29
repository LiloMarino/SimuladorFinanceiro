from __future__ import annotations

import logging
import re
import threading
from collections.abc import Callable, Sequence
from dataclasses import replace
from datetime import date, timedelta
from decimal import ROUND_DOWN, ROUND_FLOOR, ROUND_HALF_EVEN, ROUND_UP, Decimal
from functools import partial, wraps
from typing import TYPE_CHECKING, Any, Concatenate, Literal, ParamSpec, TypeVar
from uuid import UUID

from fastapi import HTTPException

from backend import config
from backend.core import repository
from backend.core.administrator import (
    EXTRA_EXAM_MONTH,
    SECTORS,
    exam_open,
    exam_passed,
)
from backend.core.daily_stats import Balance, DailyStats
from backend.core.dates import MONTHS_PER_QUARTER, add_months, short_date
from backend.core.decorators.transactional_method import (
    after_commit,
    on_rollback,
    savepoint,
    unit_of_work,
)
from backend.core.dto.bank import (
    BANK_TICKER_PATTERN,
    BankBuybackPreviewDTO,
    BankCapturePreviewDTO,
    BankCaptureRequest,
    BankContributionRequest,
    BankContributionResponse,
    BankCreditRequest,
    BankFoundRequest,
    BankHistoryDTO,
    BankIssuancePreviewDTO,
    BankOfferPreviewDTO,
    BankPanelDTO,
    BankPauseRequest,
    BankPayoutRequest,
    BankRoomDTO,
    BankSharesDTO,
    BankSummaryDTO,
)
from backend.core.dto.base import BaseDTO
from backend.core.dto.budget import BudgetDTO
from backend.core.dto.campaign import (
    CampaignActionRequest,
    CampaignHistoryDTO,
    CampaignPanelDTO,
    CampaignRollDTO,
)
from backend.core.dto.candle import CandleDTO, MarketQuoteDTO
from backend.core.dto.company import (
    COMPANY_TICKER_PATTERN,
    CompanyBuybackPreviewDTO,
    CompanyContractsDTO,
    CompanyContributionRequest,
    CompanyContributionResponse,
    CompanyDebentureRequest,
    CompanyDebtDTO,
    CompanyDebtPreviewDTO,
    CompanyDTO,
    CompanyFoundRequest,
    CompanyHistoryDTO,
    CompanyIssuancePreviewDTO,
    CompanyOfferPreviewDTO,
    CompanyPanelDTO,
    CompanyPlanDTO,
    CompanyPlanPreviewDTO,
    CompanyPlanRequest,
    CompanyRankingDTO,
    CompanyRoomDTO,
    CompanySharesDTO,
    CompanySummaryDTO,
    SupplyContractRequest,
)
from backend.core.dto.credit import (
    CreditOverviewDTO,
    LoanQuoteDTO,
    PayrollLoanDTO,
    PayrollQuoteDTO,
    PrepaymentPreviewDTO,
)
from backend.core.dto.debenture import (
    DebentureIssuanceDTO,
    DebentureMarketDTO,
    DebentureQuoteDTO,
    DebentureSalePreviewDTO,
    StockGradeDTO,
    StockGradeMonthDTO,
)
from backend.core.dto.derivative import (
    DerivativePositionsDTO,
    FutureContractOrderDTO,
    FutureContractPreviewDTO,
    FutureContractsPageDTO,
    OptionOrderDTO,
    OptionPreviewDTO,
    OptionSeriesPageDTO,
)
from backend.core.dto.dividends import AssetCorporateEventsDTO, PortfolioDividendsDTO
from backend.core.dto.economic_indicators import EconomicIndicatorsDTO
from backend.core.dto.economy import EconomyPanelDTO
from backend.core.dto.events.cashflow import ProfessionDetailDTO
from backend.core.dto.fixed_income_asset import (
    FixedIncomeAssetDTO,
    FixedIncomeListingDTO,
    FixedIncomeOfferDTO,
)
from backend.core.dto.fixed_income_projection import (
    FixedIncomeQuoteDTO,
    FixedIncomeRedemptionDTO,
    FixedIncomeRedemptionQuoteDTO,
    NextTaxDropDTO,
)
from backend.core.dto.fund import (
    FUND_TICKER_PATTERN,
    ClosedFundDTO,
    ClosedFundSummaryDTO,
    FundAccountDTO,
    FundAssemblyConveneRequest,
    FundAssemblyDTO,
    FundAssemblyFeeProposalRequest,
    FundAssemblyVoteRequest,
    FundAudiencesDTO,
    FundBuybackPreviewDTO,
    FundBuybackRequest,
    FundComanagerInviteRequest,
    FundComanagerShareRequest,
    FundContributionRequest,
    FundContributionResponse,
    FundDetailsDTO,
    FundDirectedIssuanceDTO,
    FundDirectedIssuancePreviewDTO,
    FundDirectedIssuanceRequest,
    FundDistributionRequest,
    FundFeesRequest,
    FundFoundRequest,
    FundIssuancePreviewDTO,
    FundIssuanceRequest,
    FundIssuanceSubscriptionPreviewDTO,
    FundIssuanceSubscriptionRequest,
    FundMergePreviewDTO,
    FundMergeProposalRequest,
    FundMonthlyReportDTO,
    FundOfferRequest,
    FundReturnsDTO,
    FundRiskTypeRequest,
    FundRoomItemDTO,
    FundSummaryDTO,
    FundTickerCheckDTO,
    FundYearDTO,
)
from backend.core.dto.goal import GoalProgressDTO, GoalRunnerDTO
from backend.core.dto.government import (
    CongressBaseDTO,
    DealPreviewDTO,
    ElectionPanelDTO,
    FederationPreviewDTO,
    FoundPartyRequest,
    GovernmentPanelDTO,
    GovernmentStatusDTO,
    MapPanelDTO,
    MapTimelineDTO,
    MeasurePreviewDTO,
    PromisesPanelDTO,
    ProposeMeasureRequest,
)
from backend.core.dto.house_report import HousePickDTO, HouseRecommendationDTO
from backend.core.dto.life import (
    LifeEventDTO,
    LifeEventTypeDTO,
    LifeHistoryRowDTO,
    LifeStatusDTO,
)
from backend.core.dto.order import OrderDTO
from backend.core.dto.order_preview import (
    OrderPreviewDTO,
    OrderPreviewRequest,
    SovereignMaxLimit,
    SovereignOrderPreviewDTO,
)
from backend.core.dto.patrimonial_history import (
    PatrimonialHistoryDTO,
    PortfolioHistoryPointDTO,
)
from backend.core.dto.pending import PendingDTO
from backend.core.dto.player import PlayerDTO
from backend.core.dto.portfolio import HeldTickersDTO
from backend.core.dto.position import PositionDTO
from backend.core.dto.profession import (
    CONCLUDE_PREFIX,
    ENROLL_PREFIX,
    EXAM_FAILED,
    EXAM_PASSED,
    EXCHANGE_LOCK_ENDED,
    OVERTIME_AVAILABLE,
    OVERTIME_ENDED,
    PROPERTY_BOUGHT,
    PROPERTY_READJUSTED,
    PROPERTY_RENTED,
    PROPERTY_SOLD,
    PROPERTY_VACATED,
    SAVINGS_POSTPONED,
    SAVINGS_RELEASED,
    SECTOR_PREFIX,
    AdministratorState,
    BrokerState,
    CltState,
    ConvertPension,
    EnrollCourse,
    EnrollExam,
    EnrollStep,
    EntrepreneurState,
    ExporterState,
    FreelancerState,
    GraduateState,
    LandlordState,
    LeaveHome,
    LockedAssetDTO,
    LockExchange,
    MechanicAction,
    MechanicState,
    ProfessionPeriodDTO,
    ProfessionStateDTO,
    RedeemPension,
    RetireeState,
    SellCapital,
    SetExportMix,
    SetPrice,
    SetReinvestShare,
    SwitchSector,
    WelfareState,
)
from backend.core.dto.profession_page import (
    HouseReportDTO,
    MechanicBlockDTO,
    ProfessionPageDTO,
)
from backend.core.dto.promises import BalanceDTO, PromisesPreviewDTO, PromisesRequest
from backend.core.dto.real_estate import PropertyDetailDTO
from backend.core.dto.simulation import SimulationDTO
from backend.core.dto.snapshot import SnapshotDTO
from backend.core.dto.sovereign_fund import (
    SovereignContributionPreviewDTO,
    SovereignContributionRequest,
    SovereignFundPanelDTO,
)
from backend.core.dto.state_company import (
    FoundStateCompanyRequest,
    StateCompaniesPanelDTO,
    StateCompanyDetailDTO,
    StateCompanyDTO,
    StateCompanyYearDTO,
    StateFoundingPreviewDTO,
    StateOrderPreviewDTO,
    StateOrderRequest,
    StatePricePointDTO,
    StateReservationRequest,
)
from backend.core.dto.statement import (
    StatementFacetsDTO,
    StatementPageDTO,
    StatementRowDTO,
    StatementSummaryDTO,
)
from backend.core.dto.statistics_report import PartyRankingDTO
from backend.core.dto.stock_details import StockDetailsDTO
from backend.core.dto.strategy import (
    MyStrategyDTO,
    SignalDTO,
    StrategyInfoDTO,
    StrategyLogPageDTO,
    StrategyParamValue,
    StrategyViewDTO,
)
from backend.core.dto.technical_indicators import (
    IndicatorsRequestDTO,
    TechnicalIndicatorsDTO,
)
from backend.core.dto.treasury import (
    TreasuryCatalogDTO,
    TreasuryHistoryPointDTO,
    TreasuryPositionDTO,
    TreasurySaleQuoteDTO,
)
from backend.core.dto.venture import (
    FundBuybackDTO,
    FundIssuanceDTO,
    MyVenturesDTO,
    VentureOffersDTO,
    VentureOffersSummaryDTO,
)
from backend.core.entrepreneur import BOT_SELL_SHARE, negative_quarters
from backend.core.enum import (
    AcademicStep,
    AssetClass,
    BankProduct,
    CashflowEventType,
    CompanySector,
    CreditGrade,
    FixedIncomeType,
    FundAssemblyAgenda,
    FundComanagerStatus,
    FundRiskType,
    IndicatorSeries,
    LeveragedSide,
    LifeEventEffect,
    LifeEventKey,
    LockedAssetKind,
    MeasureKind,
    Ministry,
    OrderAction,
    PauseReason,
    PendingType,
    PlayerGrouping,
    PlayerKind,
    PrepaymentMode,
    Profession,
    PropertySize,
    PropertyStatus,
    SelicControl,
    StateCompanySize,
    StateLever,
    VoterValue,
)
from backend.core.exceptions import InsufficentCashError, LeverageLimitError
from backend.core.exceptions.http_exceptions import (
    ConflictError,
    ForbiddenError,
    NotFoundError,
    UnprocessableEntityError,
)
from backend.core.exporter import (
    BOT_DOLLAR_AVERAGE_MONTHS,
    BOT_LOCK_MONTHS,
    BOT_LOCK_SHARE,
    LOCK_TERMS_MONTHS,
    forward_dollar,
)
from backend.core.freelancer import price_deviation
from backend.core.fund_reference import FundReference
from backend.core.graduate import concluded as step_concluded
from backend.core.graduate import lives_with_parents
from backend.core.house_report import draw_report, previous_month_start, report_day
from backend.core.indicators import (
    annual_index_rate,
    last_known_rate,
    month_turns,
    monthly_average_rate,
    recent_focus_rate,
)
from backend.core.life_budget import LifeBudget, no_mechanic_state
from backend.core.life_events import life_event_label
from backend.core.locked_assets import LOCKED_EXITS, PROPERTY_COST_RATE
from backend.core.metrics import (
    ENGINE_ACHIEVEMENTS,
    ENGINE_BACKTEST_DAY,
    ENGINE_BANKS,
    ENGINE_BOTS,
    ENGINE_COMPANIES,
    ENGINE_CONTRIBUTION,
    ENGINE_DEBENTURES,
    ENGINE_FIXED_INCOME,
    ENGINE_FUNDS,
    ENGINE_GOAL,
    ENGINE_GOVERNMENT,
    ENGINE_NEWS,
    ENGINE_PRICES,
    ENGINE_PUBLISH,
    ENGINE_SNAPSHOTS,
    ENGINE_SUMMARIES,
    ENGINE_TAXES,
    metrics,
)
from backend.core.money import CENT, round_cents, to_decimal
from backend.core.networth import networth
from backend.core.pension import months_in_plan, real_rate, redeem_net
from backend.core.periods import MONTHS_PER_YEAR
from backend.core.professions import (
    DOLLAR_WINDOW_DAYS,
    DRIVER_CURVES,
    PROFESSIONS,
    IncomeDriver,
    LifeLevers,
    RealRaise,
    available_professions,
    inheritance_rate,
    is_party_bound,
)
from backend.core.rates import from_percent, period_rate
from backend.core.real_estate import (
    SALE_MONTHS,
    Offer,
    becomes_vacant,
    bought_draft,
    initial_drafts,
    is_rented_again,
    offers_of,
    readjustment_rate,
    rent_of,
    rent_on,
    sale_proceeds,
    vacancy_chance,
    value_of,
)
from backend.core.repository.statement import StatementFilter
from backend.core.repository.strategy import LogFilter
from backend.core.runtime.event_manager import EventManager
from backend.core.runtime.realtime import notify, subscribed_clients
from backend.core.runtime.user_manager import UserManager
from backend.core.utils import (
    format_money,
    format_quantity,
    last_month_turn,
    next_business_day,
    next_month_turn,
    required,
)
from backend.core.welfare import course_concluded
from backend.features.achievements.catalog import Achievement
from backend.features.achievements.company_facts import (
    NO_COMPANY_FACTS,
    CompanyFacts,
    CompanyRecord,
    OwnDebenture,
    company_facts,
    recession_months,
)
from backend.features.achievements.evaluator import (
    AchievementEvaluator,
    match_result,
    unlocked_event,
)
from backend.features.banks import banker
from backend.features.banks import bots as bot_banks
from backend.features.banks import share_views as bank_share_views
from backend.features.banks import views as bank_views
from backend.features.banks.book import Bank, BankBook
from backend.features.banks.ranking import credit_ranking
from backend.features.companies import bots as company_bots
from backend.features.companies import contracts as supply_ledger
from backend.features.companies import manager as company_manager
from backend.features.companies import share_views as company_share_views
from backend.features.companies import views as company_views
from backend.features.companies.book import Company, CompanyBook
from backend.features.companies.ranking import company_ranking
from backend.features.companies.rules import CONTRACT_MONTHS
from backend.features.credit.overview import (
    build_overview,
    build_payroll_loan,
    build_payroll_quote,
    build_prepayment_preview,
)
from backend.features.credit.overview import build_quote as build_loan_quote
from backend.features.credit.rules import (
    MAX_TERM_MONTHS,
    MIN_TERM_MONTHS,
    PAYROLL_MARGIN,
)
from backend.features.debentures import panel as debenture_panel
from backend.features.debentures.book import DebentureBook
from backend.features.debentures.bots import DebentureShelf
from backend.features.debentures.issuance import can_issue
from backend.features.debentures.rules import MIN_AMOUNT as DEBENTURE_MIN_AMOUNT
from backend.features.derivatives import views as derivative_views
from backend.features.economy.growth import (
    NEUTRAL_UNEMPLOYMENT,
    MacroCourse,
    MacroMonth,
    history_dollar,
    layoff_factor_of,
    stocks_drawdown,
)
from backend.features.fixed_income import treasury, treasury_panel
from backend.features.fixed_income.accrual import (
    income_tax_brackets,
    income_tax_rate,
    iof_free_date,
    iof_rate,
    next_tax_drop,
    offer,
    project,
)
from backend.features.fixed_income.assistance import (
    apply_offer_assistance,
    build_quote,
)
from backend.features.fixed_income.entities.fixed_income_position import (
    FixedIncomePosition,
)
from backend.features.fixed_income.liquidity import total_redeemable
from backend.features.fixed_income.quotes import FixedIncomeQuotes
from backend.features.funds import results as fund_results
from backend.features.funds.fund_book import Fund, FundBook, selic_income_share
from backend.features.funds.fund_details import FundDetailsBuilder, closed_summary
from backend.features.funds.fund_estimate import IssuanceEstimator
from backend.features.funds.fund_preview import FundPreviewBuilder
from backend.features.government import presidency
from backend.features.government.base_panel import build_base
from backend.features.government.base_panel import (
    build_preview as build_deal_preview,
)
from backend.features.government.budget_panel import build_budget
from backend.features.government.campaign_panel import (
    build_campaign,
    build_history,
    build_roll,
)
from backend.features.government.economy_panel import build_economy_panel
from backend.features.government.federation_panel import preview_dto
from backend.features.government.governance import (
    build_governance,
    build_government_status,
    sector_options,
)
from backend.features.government.government_book import GovernmentBook
from backend.features.government.map_panel import build_map
from backend.features.government.map_timeline import build_timeline
from backend.features.government.panel import build_panel
from backend.features.government.promise_panel import (
    build_balances,
    build_preview,
    build_promises_panel,
)
from backend.features.government.spending import BASE_SPENDING
from backend.features.government.standings import party_standings
from backend.features.newsroom.newsroom import Newsroom
from backend.features.notifications import news, registry
from backend.features.profession.administrator import (
    clear_exam,
    conclude_switch,
    exam_due,
    grow_experience,
    policy_exam,
    policy_sector,
    switch_due,
    with_broker_volume,
)
from backend.features.profession.banker import (
    BOT_HOUSE_CDB_YEARS,
    SELIC_AVERAGE_MONTHS,
    house_cdb_amount,
)
from backend.features.profession.broker import (
    bot_budget_each,
    bot_buys,
    candidates_of,
    horizon_end,
    picks_of,
    tradable_today,
    verdicts_of,
)
from backend.features.profession.clt import (
    after_layoff,
    after_month,
    clear_overtime_waiting,
    end_overtime,
    overtime_ends_with_recession,
    overtime_returns,
)
from backend.features.profession.entrepreneur import (
    pay_month,
    policy_recession_flag,
    policy_reinvest_share,
    policy_sale_due,
    sale_payout,
)
from backend.features.profession.exporter import (
    after_payment,
    lock_wanted,
    mix_change_allowed,
    mix_target,
)
from backend.features.profession.freelancer import policy_price, price_due
from backend.features.profession.graduate import conclude_step, policy_step
from backend.features.profession.landlord import (
    bought_sizes,
    landlord_block,
    policy_purchase,
    policy_sales,
)
from backend.features.profession.mechanics import apply_action
from backend.features.profession.page import (
    administrator_block,
    appointee_block,
    banker_block,
    broker_block,
    build_header,
    build_series,
    clt_block,
    entrepreneur_block,
    exporter_block,
    freelancer_block,
    graduate_block,
    heir_block,
    no_block,
    offers_banker_block,
    public_servant_block,
    retiree_block,
    welfare_block,
)
from backend.features.profession.pension import (
    open_balance,
    policy_convert_amount,
    policy_redeem_amount,
)
from backend.features.profession.pension import pay_month as pay_pension_month
from backend.features.profession.policy import policy_action
from backend.features.profession.profession_book import ProfessionBook
from backend.features.profession.public_servant import (
    PAYROLL_TERM_MONTHS,
    PayrollMove,
    payroll_amount,
    payroll_policy,
)
from backend.features.profession.real_estate_book import PropertyBook
from backend.features.profession.reserve import Reserve
from backend.features.profession.welfare import (
    mark_negative_cash,
    month_turn,
    policy_enroll,
    release,
    release_due,
)
from backend.features.realtime.schemas import (
    ComanagerEventDTO,
    ComanagerEventKind,
    CorporateActionsEventDTO,
    ExamResultEventDTO,
    HouseReportIssuedEventDTO,
    MarginCallEventDTO,
    MarginCallLineDTO,
    MarginCutLineDTO,
    OvertimeAvailableEventDTO,
    PortfolioUpdateEventDTO,
    SimulationTickUpdateEventDTO,
    SnapshotUpdateEventDTO,
    SpeedUpdateEventDTO,
    StatementUpdateEventDTO,
    StatisticsSnapshotEntryDTO,
    StatisticsSnapshotUpdateEventDTO,
    StocksUpdateEventDTO,
    StockUpdateEventDTO,
    ThirteenthSalaryEventDTO,
)
from backend.features.simulation.asset_page_feed import AssetPageFeed
from backend.features.simulation.banks_feed import BanksFeed
from backend.features.simulation.cash_feed import CashFeed
from backend.features.simulation.companies_feed import CompaniesFeed
from backend.features.simulation.day_feed import DayFeed
from backend.features.simulation.debenture_feed import DebentureFeed
from backend.features.simulation.derivative_feed import DerivativeFeed
from backend.features.simulation.fixed_income_feed import FixedIncomeFeed
from backend.features.simulation.funds_feed import FundsFeed
from backend.features.simulation.government_feed import GovernmentFeed
from backend.features.simulation.life_events import (
    layoff_in,
    overdraft_interest,
    salary_skipped,
    unexpected_on,
)
from backend.features.simulation.life_history import (
    BudgetChange,
    HistoryPeriod,
    budget_changes,
)
from backend.features.simulation.life_history import (
    build_history as build_life_history,
)
from backend.features.simulation.my_ventures_feed import MyVenturesFeed
from backend.features.simulation.offers_feed import OffersFeed
from backend.features.simulation.preview_feed import PreviewFeed, PreviewKind
from backend.features.simulation.simulation_engine import SimulationEngine
from backend.features.simulation.simulation_loop import simulation_controller
from backend.features.sovereign_fund import headlines as fund_headlines
from backend.features.sovereign_fund import rules as fund_rules
from backend.features.sovereign_fund.book import FundQuotas
from backend.features.statistics.cache import ReportCache
from backend.features.statistics.goal import goal_on, goal_reached
from backend.features.statistics.score import day_stats, market_on
from backend.features.statistics.standing import MatchStanding
from backend.features.strategy.bot_desk import BotDesk, Shelf
from backend.features.strategy.runner import (
    CreditActions,
    StrategyAccount,
    StrategyRunner,
)
from backend.features.summaries.service import SummaryDelivery
from backend.features.tax_policy import TaxPolicy
from backend.features.variable_income.dividends import (
    build_asset_events,
    build_portfolio_dividends,
)
from backend.features.variable_income.entities.order import (
    LimitOrder,
    MarketOrder,
    Order,
    StopOrder,
)
from backend.features.variable_income.leverage import LeverageRates
from backend.features.variable_income.price_impact import PriceImpact
from backend.features.ventures import views as venture_views
from backend.features.ventures.investor_pool import InvestorPool
from backend.features.ventures.market import VentureMarket
from backend.features.ventures.mine import MyVentures
from backend.features.ventures.offers_panel import VentureOffersBuilder, count_offers
from backend.features.ventures.venture import Venture

if TYPE_CHECKING:
    from backend.features.backtest.progress import BacktestProgress
    from backend.features.state_companies.levers import LeverName

# Pregões no mini gráfico da lista de mercado
SPARKLINE_DAYS = 30
BANK_BROKE_ON_REDEEM = (
    "O banco não teve caixa para pagar, quebrou, e o dinheiro entrou na fila do FGC."
)
ELIMINATED_MESSAGE = (
    "Você perdeu o controle da sua gestora e agora só assiste a partida."
)

logger = logging.getLogger(__name__)
P = ParamSpec("P")
R = TypeVar("R")


# Os lançamentos que vêm de um imprevisto da partida: o extrato diz qual foi
UNEXPECTED_TYPES = frozenset(
    {CashflowEventType.UNEXPECTED_EXPENSE, CashflowEventType.UNEXPECTED_INCOME}
)


def synchronized(
    method: Callable[Concatenate[Simulation, P], R],
) -> Callable[Concatenate[Simulation, P], R]:
    """Uma consulta ou operação vê um pregão completo, usando o mesmo lock do motor."""

    @wraps(method)
    def call(self: Simulation, *args: P.args, **kwargs: P.kwargs) -> R:
        with self.lock:
            self._sync_depth += 1
            try:
                return method(self, *args, **kwargs)
            finally:
                self._sync_depth -= 1
                # A operação mais externa fecha com os painéis do país uma única vez,
                # qualquer que seja o número de mudanças que ela fez no governo
                if self._sync_depth == 0 and self._panels_stale:
                    self._panels_stale = False
                    self._publish_government_panels()
                # E com o que o caixa e as gestoras mudaram, já no estado final
                if self._sync_depth == 0:
                    self._publish_changed_screens()
                # E com as prévias de ordem que o caixa, a posição ou o book mudaram
                if self._sync_depth == 0:
                    self._refresh_order_previews()

    return call


_AGENDA_TITLES = {
    FundAssemblyAgenda.REPLACE_MANAGER: "Troca de gestor",
    FundAssemblyAgenda.FEE_INCREASE: "Aumento de taxa",
    FundAssemblyAgenda.MERGE: "Fusão",
    FundAssemblyAgenda.RISK_TYPE_CHANGE: "Troca de tipo de risco",
}


def _agenda_title(assembly: FundAssemblyDTO) -> str:
    return _AGENDA_TITLES[assembly.agenda]


def _overdraft_rate(day: date) -> Decimal:
    """Juro mensal do cheque especial no dia: a SELIC da partida, em taxa mensal, mais o spread fixo."""
    selic = period_rate(
        annual_index_rate(IndicatorSeries.SELIC, day), Decimal(MONTHS_PER_YEAR)
    )
    return selic + Decimal(str(config.toml.simulation.overdraft_monthly_spread))


class Simulation:
    """
    Orquestrador principal da simulação financeira.

    Responsável por:
    - Avançar simulação dia-a-dia (next_tick), pulando finais de semana
    - Aplicar contribuições mensais e registrar eventos mensais
    - Debitar o IR da renda variável no vencimento do DARF
    - Criar snapshots diários do portfólio de todos os players
    - Fornecer interface de alto nível para operações (criar/cancelar ordens, consultar portfólio)
    - Gerenciar velocidade da simulação e notificar atualizações realtime
    - Limpar caches de usuários ao fazer logout
    """

    # Profundidade das operações sincronizadas em curso e se o governo mudou nelas:
    # `synchronized` publica os painéis do país ao fechar a operação mais externa
    _sync_depth = 0
    _panels_stale = False

    def __init__(
        self,
        settings: SimulationDTO,
        resume_from: date | None = None,
        *,
        random_seed: int,
        backtest: BacktestProgress | None = None,
    ):
        """
        `resume_from` é o último dia já processado de uma simulação retomada; o
        primeiro tick é o dia útil seguinte. Sem ele, o primeiro tick é o `start_date`.
        `random_seed` é a semente gravada na partida, de onde saem os imprevistos.
        `backtest` põe a partida no modo de estratégias: sem avisos por pregão, sem
        meta nem conquistas, e os snapshots saem do balanço do motor, gravados em lote.
        """
        self._speed = 0
        # Quem parou a partida; vale enquanto a velocidade é 0
        self._pause_reason = PauseReason.HOST
        self.backtest = backtest
        # Snapshots do backtest ainda não gravados, e o estado diário de cada um
        self._pending_snapshots: list[SnapshotDTO] = []
        self._pending_stats: list[DailyStats] = []
        # Os dois últimos dias de cada jogador (estado diário e balanço), de onde sai o passo do dia;
        # numa partida retomada vêm do banco no primeiro uso
        self._recent_days: dict[int, list[tuple[DailyStats, Balance]]] = {}
        self._recent_days_loaded = resume_from is None
        self.settings = settings
        # A classificação do último dia gravado, escrita no pregão junto dos snapshots
        self._standing = MatchStanding(
            settings, resumed=resume_from is not None, parties=self._party_standings
        )
        self._random_seed = random_seed
        # Os jogadores da partida (pessoa e bot), lidos aqui e refeitos só em `refresh_participants`
        self._participant_list: list[PlayerDTO] = []
        self._participant_by_id: dict[int, PlayerDTO] = {}
        self._load_participants()
        self._life = (
            LifeBudget.of(
                settings,
                lambda day: self._macro.latest(day).growth,
                self._levers_on,
                self._dollar_change_on,
                self._selic_on,
                lambda day: self._engine.dollar_on(day),
                self._unemployment_ratio_on,
            )
            if settings.life_enabled
            else None
        )
        # A profissão de cada jogador (player_id), lida da partida quando ela joga com profissões
        self._professions: dict[int, Profession] = {}
        # O partido de cada Comissionado (player_id) e os Banqueiros de ofertas da partida; lidos
        # da partida na primeira vez e refeitos quando entra jogador
        self._parties: dict[int, str] = {}
        self._offer_bankers: list[UUID] | None = None
        # Os dias de demissão forçada pelo console do modo debug (player_id -> dias), lidos da partida na primeira consulta
        self._forced_layoffs: dict[int, tuple[date, ...]] | None = None
        # As recomendações da casa sem desfecho e os meses com relatório, lidos do banco na primeira consulta
        self._house_open: list[HouseRecommendationDTO] | None = None
        self._house_months: set[date] | None = None
        # O estado da mecânica e os períodos de profissão de cada jogador
        self._profession_book = ProfessionBook(settings.id)
        # Os imóveis dos Locadores da partida
        self._property_book = PropertyBook(settings.id)
        self._current_date = resume_from or self.settings.start_date - timedelta(days=1)
        self._feed = AssetPageFeed(self)
        self._derivative_feed = DerivativeFeed(self)
        self._day_feed = DayFeed(self)
        self._cash_feed = CashFeed(self)
        self._funds_feed = FundsFeed(self)
        self._banks_feed = BanksFeed(self)
        self._debenture_feed = DebentureFeed(self)
        self._fixed_income_feed = FixedIncomeFeed(self)
        self._companies_feed = CompaniesFeed(self)
        self._government_feed = GovernmentFeed(self)
        self._offers_feed = OffersFeed(self)
        self._my_ventures = MyVentures()
        self._my_ventures_feed = MyVenturesFeed(self)
        self._preview_feed = PreviewFeed(self)
        self._engine = SimulationEngine(
            self._current_date,
            settings.id,
            settings.end_date,
            settings.start_date,
            random_seed=random_seed,
        )
        # O jogador escolhe no perfil se a cobertura automática vende também Prefixado e IPCA+
        self._engine.use_cover_marked(UserManager.cover_with_treasury)
        # As três taxas do lobby
        self._engine.leverage.use_rates(
            lambda: LeverageRates(
                self.settings.short_rental_rate,
                self.settings.lending_income_rate,
                self.settings.margin_spread,
            )
        )
        self._engine.use_locked_assets(self._locked_assets_of)
        self._engine.derivatives.use_rules(
            lambda: self.settings.derivatives_enabled, self._derivatives_refusal
        )
        self._price_impact = PriceImpact(
            settings.id,
            settings.price_impact_enabled,
            settings.price_impact_k,
            settings.price_impact_decay_days,
            prices=self._engine.prices,
            resume_from=resume_from,
        )
        # Cada evento de ação grava o fator de impacto do ativo no dia
        self._engine.use_impact_factor(self._price_impact.factor)
        # A lista de preços combinados das opções relê os fechamentos como foram mostrados
        self._engine.use_traded_closes(self._price_impact.scale_closes)
        # A compra e a venda executadas abastecem a quantidade líquida do impacto
        self._engine.use_impact_flow(self._price_impact.record)

        # As estratégias ligadas voltam antes do primeiro tick, que já as roda
        self._strategies = StrategyRunner(
            self._engine,
            self._price_impact,
            settings.end_date,
            settings.funds_enabled,
            settings.government_enabled,
        )
        self._strategies.load(self._participants(), resume_from)
        if backtest is not None:
            self._strategies.on_failure = self._backtest_failed
        self._strategies.on_pending_changed = self._pending_changed
        # As estratégias operam o crédito pelas mesmas operações da tela de Crédito
        self._strategies.credit_actions = CreditActions(
            self.contract_loan,
            self.prepay_loan,
            self.payoff_loan,
            self.pay_overdue,
        )
        # O crédito de cada conta chega pelo tempo real ao fechar a operação que o mudou
        self._engine.credit_book.on_changed = self._credit_changed

        # Crescimento e desemprego do país: o painel da economia e a aprovação leem o mesmo curso
        self._macro = MacroCourse(settings.start_date)
        # O dólar da partida parte da história: a PTAX e, depois dela, a paridade do curso
        self._engine.use_dollar_history(lambda day: history_dollar(day, self._macro))

        # Expansão Governo & Política: o estado político volta dos eventos gravados
        self._government = (
            GovernmentBook(
                settings,
                self._engine,
                self._take_office,
                self._pay_legacy,
                lambda day, headline: news.publish(settings.id, day, headline),
                random_seed,
                repository.sovereign_fund.ensure(settings.id),
                self._macro,
                self._government_changed,
                repository.state_company.of_simulation(settings.id),
                repository.sovereign_fund.flows(settings.id),
                on_leave_office=self._leave_office,
            )
            if settings.government_enabled
            else None
        )

        # O dinheiro dos investidores de fora da sala é um só na partida, para gestoras, bancos
        # e empresas
        banking = settings.bank_enabled and backtest is None
        companying = settings.company_enabled and backtest is None
        funds_pooled = settings.funds_enabled and settings.fund_investor_pool_enabled
        investor_pool = (
            InvestorPool(
                settings.id,
                self._invested_by_player,
                self._nominal_growth,
                lambda: selic_income_share(self._engine.current_date),
                lambda: (
                    self._banks.market.listed_count if self._banks is not None else 0
                ),
                lambda: (
                    self._companies.market.listed_count
                    if self._companies is not None
                    else 0
                ),
            )
            if funds_pooled or banking or companying
            else None
        )

        # As debêntures das empresas da bolsa e as notas delas voltam dos registros gravados; o
        # backtest roda sem elas
        self._debentures = (
            DebentureBook(
                settings.id,
                self._engine,
                seed=random_seed,
                price_factors=self._price_impact.factors_for,
                room_capital=lambda: sum(
                    self._invested_by_player().values(), Decimal(0)
                ),
                accounts=self._debenture_holders,
                macro=self._macro.latest,
                publish=lambda day, headline: news.publish(settings.id, day, headline),
                changed=self._debenture_feed.mark,
            )
            if backtest is None
            else None
        )
        # Expansão Gestoras: as gestoras e as cotas delas voltam dos registros gravados
        self._funds = (
            FundBook(
                settings.id,
                self._engine,
                self._client_of_player,
                lambda day, headline: news.publish(settings.id, day, headline),
                self._manager_frozen_until,
                self._participants,
                # Na aquisição hostil a assembleia espera o fim da carência, e nela o
                # gestor passa a ter no máximo a fração do mercado que sobra do mínimo
                add_months(settings.start_date, settings.fund_grace_months)
                if settings.is_fund_takeover
                else None,
                1 - settings.fund_min_market_share
                if settings.is_fund_takeover
                else None,
                self._strategies.is_active,
                self._stop_fund_strategy,
                (lambda: repository.player.player_teams(settings.id))
                if settings.is_takeover_teams
                else None,
                random_seed,
                max_management_fee=settings.fund_max_management_fee,
                max_performance_fee=settings.fund_max_performance_fee,
                sovereign_client=self._government.sovereign_fund().client_id
                if self._government is not None
                else None,
                investor_pool=investor_pool
                if settings.fund_investor_pool_enabled
                else None,
            )
            if settings.funds_enabled
            else None
        )
        # Expansão Banco: os bancos e as ações deles voltam dos registros gravados; o backtest roda sem banco
        self._banks = (
            BankBook(
                settings.id,
                self._engine,
                starting_cash=settings.starting_cash,
                end_date=settings.end_date,
                participants=self._participants,
                invested=self._invested_by_player,
                macro=self._macro.latest,
                nominal_growth=self._nominal_growth,
                fund_accounts=lambda: self._funds.client_ids if self._funds else [],
                fund_operators=self._fund_operators,
                fund_of=self._fund_of,
                eliminated=lambda: self._funds.eliminated if self._funds else (),
                teams=(lambda: repository.player.player_teams(settings.id))
                if settings.is_takeover_teams
                else None,
                investor_pool=required(investor_pool),
                grows_investor_pool=not funds_pooled,
                publish=lambda day, headline: news.publish(settings.id, day, headline),
                changed=self._banks_changed,
            )
            if banking
            else None
        )
        # Expansão Empresas: as empresas e as fábricas delas voltam dos registros gravados;
        # o backtest roda sem empresa
        self._companies = (
            CompanyBook(
                settings.id,
                self._engine,
                starting_cash=settings.starting_cash,
                start_date=settings.start_date,
                participants=self._participants,
                invested=self._invested_by_player,
                macro=self._macro,
                fund_accounts=lambda: self._funds.client_ids if self._funds else [],
                investor_pool=required(investor_pool),
                grows_investor_pool=not funds_pooled and not banking,
                fund_operators=self._fund_operators,
                desk=required(self._debentures),
                publish=lambda day, headline: news.publish(settings.id, day, headline),
                changed=self._companies_changed,
                on_month_closed=self._run_bot_managers,
            )
            if companying
            else None
        )
        # A mesa de renda fixa dos bots, com o que a partida tem de título que as contas
        # automáticas não compram
        shelves: list[Shelf] = []
        if self._banks is not None or self._companies is not None:
            self._strategies.held_cash = self._bot_held_capital
        if self._banks is not None:
            shelves.append(
                bot_banks.BankShelf(self._banks, self._engine, self._participants)
            )
        if self._debentures is not None:
            shelves.append(
                DebentureShelf(self._debentures, self._engine, self._participants)
            )
        if shelves:
            self._strategies.bot_desk = BotDesk(
                self._engine, self._participants, shelves
            )
        # A estratégia de cada gestora volta com a carteira dela, antes do primeiro tick
        if self._funds is not None:
            self._strategies.load_funds(
                {fund.terms.id: fund.account.client_id for fund in self._funds.funds()},
                resume_from,
            )
        # O caixa da gestora chega, pelo tempo real, ao gestor que a gere; o do Fundo Soberano, ao presidente
        self._engine.use_account_route(self._account_route)
        self._engine.use_sovereign_room(self._sovereign_room)
        self._engine.on_cash_moved = self._cash_moved
        self._engine.broker.on_holdings_changed = self._holdings_changed
        # A casa emite o CDB de cada Bancário com o teto que a renda dele no mês pede
        self._engine.fixed_income_market.use_house_cdb(self._house_cdb_caps)
        if self._government is not None:
            self._government.use_fund_lookup(self._fund_quotas_of)
        self._advance_economy(self._current_date)
        if self._funds is not None:
            # Toda captação de gestora paga a comissão aos Banqueiros de ofertas da partida
            self._engine.use_offer_bankers(self._bankers_of_offers)

        # No livro de ofertas, a conta pessoal e as gestoras de um jogador têm o mesmo dono
        self._engine.matching_engine.owner_of = self._account_owners

        # O noticiário lê as séries de cada pregão e entrega as manchetes ao jornal
        self._newsroom = (
            Newsroom(
                settings.id,
                lambda: self._engine.classification,
                lambda day, headline: news.publish(settings.id, day, headline),
                self._government_inflation,
                random_seed=random_seed,
                rumors_enabled=settings.rumors_enabled,
                selic_by_government=settings.selic_control is SelicControl.GOVERNMENT,
            )
            if backtest is None
            else None
        )

        # As abas das Estatísticas desta partida, montadas uma vez por mês
        self.statistics = ReportCache()

        self._summaries = SummaryDelivery(settings.id, settings.start_date)

        # Fora da Clássica: onde cada um está na meta e se alguém já chegou
        self._goal_progress: GoalProgressDTO | None = None
        self._goal_reached = False
        # Modo aquisição hostil: os eliminados que já perderam o automático e o aviso de que
        # restou um único jogador ativo, que encerra a partida no tick seguinte
        self._eliminations_handled: set[int] = (
            set(self._funds.eliminated) if self._funds is not None else set()
        )
        self._last_standing = False

        # Os snapshots do último pregão são a base da avaliação final das conquistas
        self._achievements = AchievementEvaluator(
            settings,
            self._engine.assess_income_tax,
            self._portfolio_starting_cash,
            tops_bank_ranking=self._tops_bank_ranking,
            passed_stress_test=self._passed_stress_test,
            company_facts=self._company_facts,
            derivative_book=self._engine.derivatives.player_book,
        )
        # player_id -> o capital inicial do jogador; ele não muda depois que a carteira abre
        self._portfolio_cash: dict[int, Decimal] = {}
        # player_id -> o snapshot do último pregão
        self._last_snapshots: dict[int, SnapshotDTO] = {}

        # O mês do último dia processado já recebeu o aporte
        self._last_contribution_month: tuple[int, int] | None = (
            (resume_from.year, resume_from.month) if resume_from else None
        )

        # Configura os alias
        self.get_cash = self._engine.get_cash

        if backtest is not None:
            self._defer_backtest_writes()

        # Roda o primeiro tick para a inicialização
        self.next_tick()

    def _defer_backtest_writes(self) -> None:
        """
        O backtest grava os eventos e os snapshots uma vez só, no fim (`flush_backtest`):
        a partida nasce sem nada gravado, e as memórias que leem o banco já começam
        completas, porque dali em diante ele só recebe.
        """
        EventManager.defer(self.settings.id)
        player_ids = [player.id for player in self._participants()]
        self._engine.equity_log.load(player_ids)
        self._engine.credit_book.load_history(player_ids)

    @property
    def lock(self) -> threading.RLock:
        return self._engine._lock

    @synchronized
    def get_fixed_assets(self) -> list[FixedIncomeAssetDTO]:
        return self._engine.fixed_income_market.get_available_assets()

    @synchronized
    def get_fixed_asset(
        self, client_id: UUID, asset_uuid: str
    ) -> FixedIncomeAssetDTO | None:
        """O título como `client_id` o enxerga: o CDB da casa de outro jogador não existe para ele."""
        return self._engine.fixed_income_market.get_asset(client_id, asset_uuid)

    @synchronized
    def get_portfolio(self, client_id: UUID):
        return self._engine.get_portfolio(client_id)

    @synchronized
    def get_held_tickers(self, client_id: UUID) -> HeldTickersDTO:
        return HeldTickersDTO(
            tickers=[
                position.ticker
                for position in self._engine.broker.held_positions(client_id)
            ]
        )

    @synchronized
    def get_fixed_positions(self, client_id: UUID):
        return self._engine.fixed_broker.get_fixed_positions(client_id)

    @synchronized
    def create_order(
        self, order: Order, *, fill_max: bool = False, by_policy: bool = False
    ) -> None:
        self._ensure_can_submit(order, by_policy)
        # O limite inteiro (a intenção Máx) e a compra por valor ganham a quantidade com o caixa,
        # a posição e o book de agora, no mesmo lock da execução
        if fill_max:
            self._engine.size_max_order(order)
        elif isinstance(order, MarketOrder) and order.budget is not None:
            self._engine.size_budget_order(order)
        self._ensure_sovereign_order(order)
        self._engine.check_quantity(order.ticker, order.size)
        # O tipo de risco se confere com a quantidade já definida
        if order.leveraged and (refusal := self._engine.fund_opening_refusal(order)):
            raise LeverageLimitError(refusal)
        try:
            self._engine.matching_engine.submit(order)
        finally:
            self._flush_after_submit(order)

    def _flush_after_submit(self, order: Order) -> None:
        # Mesmo uma execução parcial precisa aparecer sem esperar outro tick.
        EventManager.flush()
        # A página da gestora muda com o negócio da cota (preço e cotistas) e com o da carteira dela
        if self._funds is not None and (
            self._engine.asset_class(order.ticker) is AssetClass.FUND
            or self._funds.of_client(order.client_id) is not None
        ):
            self._notify_funds_update()
        if (
            self._banks is not None
            and self._engine.asset_class(order.ticker) is AssetClass.BANK
        ):
            self._notify_banks_update()
        if (
            self._companies is not None
            and self._engine.asset_class(order.ticker) is AssetClass.COMPANY
        ):
            self._notify_companies_update()

    def _ensure_can_submit(self, order: Order, by_policy: bool) -> None:
        """Quem pode pôr a ordem no ativo: o jogador com a boleta liberada, no papel que ainda negocia."""
        # A política da profissão do bot opera ao lado da estratégia dele; só a boleta do jogador exige o manual
        if by_policy:
            self._ensure_can_trade(order.client_id)
        else:
            self._ensure_can_operate(order.client_id)
        if self._funds is not None and (closed := self._funds.closed(order.ticker)):
            what = "quebrou" if closed.broken_on else "foi incorporada"
            raise ConflictError(f"A gestora {what} e a cota deixou o mercado.")
        if self._banks is not None and self._banks.closed(order.ticker):
            raise ConflictError("O banco quebrou e a ação deixou o mercado.")
        if self._companies is not None and self._companies.closed(order.ticker):
            raise ConflictError("A empresa quebrou e a ação deixou o mercado.")
        if (
            order.action is OrderAction.BUY
            and self._funds is not None
            and order.client_id in self._funds.client_ids
            and self._engine.asset_class(order.ticker) is AssetClass.FUND
        ):
            raise ConflictError("A gestora não compra cota de gestora.")
        if order.leveraged:
            self._ensure_can_leverage(order, by_policy)
        if order.attached_exit is not None:
            self._ensure_can_attach_exit(order, by_policy)

    @synchronized
    def create_exit_pair(self, target: LimitOrder, protection: StopOrder) -> None:
        """Envia o alvo e a proteção de uma posição como uma operação só."""
        self._ensure_can_submit(target, by_policy=False)
        self._engine.check_quantity(target.ticker, target.size)
        try:
            self._engine.matching_engine.submit_pair(target, protection)
        finally:
            self._flush_after_submit(target)

    def _ensure_can_attach_exit(self, order: Order, by_policy: bool) -> None:
        """O alvo e a proteção na ordem de entrada são da boleta do jogador, na conta pessoal ou na da gestora."""
        if by_policy:
            raise ConflictError(
                "A estratégia automática não põe alvo nem proteção na ordem de entrada."
            )
        if self._is_sovereign_account(order.client_id):
            raise ConflictError(
                "O Fundo Soberano não põe alvo nem proteção na ordem de entrada."
            )

    def _ensure_can_leverage(self, order: Order, by_policy: bool) -> None:
        """A venda a descoberto e a margem são da boleta do jogador, na conta pessoal ou na da gestora, sobre ação, FII, ETF e BDR."""
        if by_policy:
            raise ConflictError(
                "A estratégia automática não vende a descoberto nem compra com margem."
            )
        if self._is_sovereign_account(order.client_id):
            raise ConflictError(
                "O Fundo Soberano é dinheiro público e não vende a descoberto "
                "nem compra com margem."
            )
        asset_class = self._engine.asset_class(order.ticker)
        if asset_class is None or not asset_class.leasable:
            raise UnprocessableEntityError(
                "Venda a descoberto e compra com margem valem para ação, FII, ETF e BDR."
            )
        if isinstance(order, MarketOrder) and order.budget is not None:
            raise UnprocessableEntityError(
                "A compra com margem pede a quantidade, não o valor."
            )

    @synchronized
    def cancel_order(self, *, order_id: str, client_id: UUID) -> bool:
        self._ensure_can_operate(client_id)
        canceled = self._engine.matching_engine.cancel(
            order_id=order_id, client_id=client_id
        )
        EventManager.flush()
        return canceled

    @synchronized
    def set_position_lending(
        self, client_id: UUID, ticker: str, lent: bool
    ) -> PositionDTO:
        """Liga o empréstimo das ações da posição ou pede a devolução, e devolve a posição de agora."""
        self._ensure_can_trade(client_id)
        position = self._engine.broker.set_lending(client_id, ticker, lent)
        EventManager.flush()
        return self._engine.position_dto(client_id, position)

    @synchronized
    def cancel_open_orders(self, client_id: UUID | None = None) -> int:
        """Cancela as ordens abertas de um jogador, ou de todos sem `client_id`, devolvendo as reservas."""
        return self._engine.matching_engine.cancel_all(client_id)

    @synchronized
    def buy_fixed_income(
        self, client_id: UUID, asset: FixedIncomeAssetDTO, value: Decimal
    ) -> None:
        self._ensure_can_operate(client_id)
        self._buy_fixed_income(client_id, asset, value)

    def _buy_fixed_income(
        self, client_id: UUID, asset: FixedIncomeAssetDTO, value: Decimal
    ) -> None:
        """A compra de renda fixa das rotas dos jogadores e da política do bot, com as mesmas travas de conta e de teto."""
        self._ensure_not_sovereign(client_id)
        # A reserva do volume de um título de banco é gravada junto com a compra
        with unit_of_work():
            self._engine.fixed_broker.buy(client_id, asset, value)
            EventManager.flush()
        self._fixed_income_feed.mark()

    @synchronized
    def redeem_fixed_income(
        self,
        client_id: UUID,
        asset: FixedIncomeAssetDTO,
        net_amount: Decimal | None,
    ) -> FixedIncomeRedemptionDTO:
        self._ensure_can_operate(client_id)
        self._ensure_not_sovereign(client_id)
        # A quebra de um banco no pedido grava junto com os lançamentos dele
        with unit_of_work():
            paid = self._engine.fixed_broker.redeem(client_id, asset, net_amount)
            EventManager.flush()
        self._fixed_income_feed.mark()
        return FixedIncomeRedemptionDTO(message=None if paid else BANK_BROKE_ON_REDEEM)

    @synchronized
    def get_strategies(self, for_fund: bool = False) -> list[StrategyInfoDTO]:
        return self._strategies.infos(self._current_date, for_fund=for_fund)

    @synchronized
    def get_my_strategy(self, player: PlayerDTO) -> MyStrategyDTO:
        return self._strategies.mine(
            StrategyAccount.of_player(player), self._current_date
        )

    @synchronized
    def set_my_strategy(
        self,
        player: PlayerDTO,
        key: str | None,
        params: dict[str, StrategyParamValue],
    ) -> None:
        if key is not None:
            self._ensure_can_trade(player.client_id)
        self._strategies.set_mode(
            StrategyAccount.of_player(player), key, params, self._current_date
        )

    @synchronized
    def mark_strategy_error_seen(self, player: PlayerDTO) -> None:
        self._strategies.mark_error_seen(player, self._current_date)

    @synchronized
    def get_strategy_signal(
        self, key: str, params: dict[str, StrategyParamValue], ticker: str
    ) -> SignalDTO:
        return self._strategies.signal(key, params, ticker, self._current_date)

    @synchronized
    def get_strategy_view(
        self, player: PlayerDTO, key: str, params: dict[str, StrategyParamValue]
    ) -> StrategyViewDTO:
        return self._strategies.view(
            StrategyAccount.of_player(player), key, params, self._current_date
        )

    @synchronized
    def get_strategy_log(
        self, player: PlayerDTO, kind: LogFilter, before: int | None, limit: int
    ) -> StrategyLogPageDTO:
        return self._strategies.log(
            StrategyAccount.of_player(player), kind, before, limit
        )

    @synchronized
    def get_fund_strategy(self, player: PlayerDTO, fund_id: int) -> MyStrategyDTO:
        fund = self._operated_fund(player, fund_id)
        return self._strategies.mine(
            self._fund_account(player, fund), self._current_date
        )

    @synchronized
    def set_fund_strategy(
        self,
        player: PlayerDTO,
        fund_id: int,
        key: str | None,
        params: dict[str, StrategyParamValue],
    ) -> None:
        """Liga, troca ou desliga a estratégia da carteira da gestora; vale também com a carteira congelada pela presidência."""
        fund = self._operated_fund(player, fund_id)
        self._strategies.set_mode(
            self._fund_account(player, fund), key, params, self._current_date
        )
        self._notify_funds_update()

    @synchronized
    def get_fund_strategy_view(
        self,
        player: PlayerDTO,
        fund_id: int,
        key: str,
        params: dict[str, StrategyParamValue],
    ) -> StrategyViewDTO:
        fund = self._operated_fund(player, fund_id)
        return self._strategies.view(
            self._fund_account(player, fund), key, params, self._current_date
        )

    @synchronized
    def get_fund_strategy_log(
        self,
        player: PlayerDTO,
        fund_id: int,
        kind: LogFilter,
        before: int | None,
        limit: int,
    ) -> StrategyLogPageDTO:
        fund = self._operated_fund(player, fund_id)
        return self._strategies.log(
            self._fund_account(player, fund), kind, before, limit
        )

    def _operated_fund(self, player: PlayerDTO, fund_id: int) -> Fund:
        """A gestora cuja carteira o jogador opera, como principal ou co-gestor ativo; quem governa o país não a opera."""
        self._ensure_not_eliminated(player)
        book = self._ensure_funds()
        fund = book.by_id(fund_id)
        if player.id not in book.operators(fund):
            raise ForbiddenError("Só quem gere a gestora liga o automático dela.")
        if (
            player.id != fund.terms.manager_player_id
            and self._manager_frozen_until(player.id) is not None
        ):
            raise ConflictError(
                "Você governa o país: a carteira da gestora fica congelada até o fim do mandato."
            )
        return fund

    @staticmethod
    def _fund_account(player: PlayerDTO, fund: Fund) -> StrategyAccount:
        return StrategyAccount(
            player.id, fund.account.client_id, fund.terms.id, player.nickname
        )

    def _stop_fund_strategy(self, fund: Fund, reason: str) -> None:
        """A gestora volta ao manual quando o principal muda; o registro guarda o motivo."""
        self._strategies.set_mode(
            StrategyAccount(
                fund.terms.manager_player_id, fund.account.client_id, fund.terms.id
            ),
            None,
            {},
            self._current_date,
            reason=reason,
        )

    @synchronized
    def get_election(self, player: PlayerDTO) -> ElectionPanelDTO:
        book = self._ensure_government()
        networths = {
            player_id: snapshot.total_networth
            for player_id, snapshot in self._last_snapshots.items()
        }
        return build_panel(
            book,
            self.settings,
            self._participants(),
            player,
            self._current_date,
            networths,
        )

    @synchronized
    def get_map(self, player: PlayerDTO) -> MapPanelDTO:
        book = self._ensure_government()
        # Os números de campanha chegam a hoje com a queda do tempo aplicada
        book.state.advance(self._current_date)
        return build_map(book, self.settings, player, self._current_date)

    @synchronized
    def get_map_timeline(self, year: int | None) -> MapTimelineDTO:
        book = self._ensure_government()
        book.state.advance(self._current_date)
        return build_timeline(book, self.settings, self._current_date, year)

    @synchronized
    def get_campaign(self, player: PlayerDTO) -> CampaignPanelDTO:
        return build_campaign(
            self._ensure_government(),
            self._participants(),
            player,
            self._current_date,
        )

    @synchronized
    def get_campaign_history(self, player: PlayerDTO) -> CampaignHistoryDTO:
        return build_history(
            self._ensure_government(),
            self._participants(),
            player,
            self._current_date,
        )

    @synchronized
    def campaign_action(
        self, player: PlayerDTO, request: CampaignActionRequest
    ) -> CampaignRollDTO:
        book = self._ensure_government()
        result = book.campaign_action(
            player, self._current_date, request.action, request.group, request.rival_id
        )
        return build_roll(
            book,
            self._participants(),
            player,
            self._current_date,
            result,
        )

    @synchronized
    def get_promises(self, player: PlayerDTO) -> PromisesPanelDTO:
        book = self._ensure_government()
        return build_promises_panel(
            book,
            player,
            self._current_date,
            sector_options(self._engine, book.policy(self._current_date)),
        )

    @synchronized
    def preview_promises(
        self, player: PlayerDTO, request: PromisesRequest
    ) -> PromisesPreviewDTO:
        book = self._ensure_government()
        drafts = book.draft_promises(player, self._current_date, request.promises)
        return build_preview(book, player, drafts)

    @synchronized
    def set_promises(self, player: PlayerDTO, request: PromisesRequest) -> None:
        self._ensure_government().set_promises(
            player, self._current_date, request.promises
        )

    @synchronized
    def get_balances(self, player: PlayerDTO) -> list[BalanceDTO]:
        return build_balances(self._ensure_government(), player)

    @synchronized
    def found_party(self, player: PlayerDTO, party: FoundPartyRequest) -> None:
        self._ensure_government().found_party(
            player,
            self._current_date,
            name=party.name,
            abbr=party.abbr,
            color=party.color,
            flags=party.flags,
            contribution=party.contribution,
            congress=party.congress,
        )

    @synchronized
    def join_party(
        self, player: PlayerDTO, party_id: int, contribution: Decimal, congress: Decimal
    ) -> None:
        self._ensure_government().join_party(
            player, self._current_date, party_id, contribution, congress
        )

    @synchronized
    def leave_party(self, player: PlayerDTO) -> None:
        self._ensure_government().leave_party(player, self._current_date)

    @synchronized
    def set_contribution(
        self, player: PlayerDTO, contribution: Decimal, congress: Decimal
    ) -> None:
        self._ensure_government().set_contribution(
            player, self._current_date, contribution, congress
        )

    @synchronized
    def guide_bloc(
        self,
        player: PlayerDTO,
        measure_id: int | None,
        yes: bool,
        break_deal: bool = False,
    ) -> None:
        self._ensure_government().guide(
            player, self._current_date, measure_id, yes, break_deal
        )

    @synchronized
    def request_impeachment(self, player: PlayerDTO) -> None:
        self._ensure_government().request_impeachment(player, self._current_date)

    @synchronized
    def get_base(self, player: PlayerDTO) -> CongressBaseDTO:
        return build_base(
            self._ensure_government(),
            self._participants(),
            player,
            self._current_date,
        )

    @synchronized
    def preview_deal(self, bloc_key: int) -> DealPreviewDTO:
        return build_deal_preview(
            self._ensure_government(),
            self._participants(),
            self._current_date,
            bloc_key,
        )

    @synchronized
    def propose_deal(
        self, player: PlayerDTO, bloc_key: int, ministry: Ministry | None = None
    ) -> None:
        self._ensure_government().propose_deal(
            player, self._current_date, bloc_key, ministry
        )

    @synchronized
    def withdraw_deal(self, player: PlayerDTO, deal_id: int) -> None:
        self._ensure_government().withdraw_deal(player, self._current_date, deal_id)

    @synchronized
    def answer_deal(
        self,
        player: PlayerDTO,
        accept: bool,
        sector: str | None = None,
        segment: str | None = None,
    ) -> None:
        self._ensure_government().answer_deal(
            player, self._current_date, accept, sector, segment
        )

    @synchronized
    def answer_demand(self, player: PlayerDTO, deal_id: int, accept: bool) -> None:
        self._ensure_government().answer_demand(
            player, self._current_date, deal_id, accept
        )

    @synchronized
    def break_deal(self, player: PlayerDTO, deal_id: int) -> None:
        self._ensure_government().break_deal(player, self._current_date, deal_id)

    @synchronized
    def leave_base(self, player: PlayerDTO) -> None:
        self._ensure_government().leave_base(player, self._current_date)

    @synchronized
    def dismiss_minister(self, player: PlayerDTO, deal_id: int) -> None:
        self._ensure_government().dismiss_minister(player, self._current_date, deal_id)

    @synchronized
    def resign_ministry(self, player: PlayerDTO) -> None:
        self._ensure_government().resign_ministry(player, self._current_date)

    @synchronized
    def set_guidance_rule(
        self, player: PlayerDTO, value: VoterValue, yes: bool
    ) -> None:
        self._ensure_government().set_guidance_rule(
            player, self._current_date, value, yes
        )

    @synchronized
    def expel_member(self, founder: PlayerDTO, nickname: str) -> None:
        self._ensure_government().expel(
            founder,
            self._current_date,
            nickname,
            self._participants(),
        )

    @synchronized
    def set_ticket(self, founder: PlayerDTO, candidate: str) -> None:
        self._ensure_government().set_ticket(
            founder,
            self._current_date,
            candidate,
            self._participants(),
        )

    @synchronized
    def invite_vice(self, founder: PlayerDTO, vice: str) -> None:
        self._ensure_government().invite_vice(
            founder,
            self._current_date,
            vice,
            self._participants(),
        )

    @synchronized
    def withdraw_vice(self, founder: PlayerDTO) -> None:
        self._ensure_government().withdraw_vice(founder, self._current_date)

    @synchronized
    def answer_vice(self, player: PlayerDTO, party_id: int, accept: bool) -> None:
        self._ensure_government().answer_vice(
            player, self._current_date, accept, party_id
        )

    @synchronized
    def preview_federation(
        self, player: PlayerDTO, partner_id: int, candidate_party_id: int
    ) -> FederationPreviewDTO:
        book = self._ensure_government()
        return preview_dto(
            book,
            book.federation_preview(
                player, self._current_date, partner_id, candidate_party_id
            ),
        )

    @synchronized
    def propose_federation(
        self,
        founder: PlayerDTO,
        partner_id: int,
        name: str,
        candidate_party_id: int,
        candidate: str | None,
    ) -> None:
        self._ensure_government().propose_federation(
            founder,
            self._current_date,
            partner_id,
            name,
            candidate_party_id,
            candidate,
            self._participants(),
        )

    @synchronized
    def withdraw_federation(self, founder: PlayerDTO) -> None:
        self._ensure_government().withdraw_federation(founder, self._current_date)

    @synchronized
    def answer_federation(
        self, player: PlayerDTO, proposal_id: int, accept: bool
    ) -> None:
        self._ensure_government().answer_federation(
            player, self._current_date, accept, proposal_id
        )

    @synchronized
    def leave_federation(self, founder: PlayerDTO) -> None:
        self._ensure_government().leave_federation(founder, self._current_date)

    @synchronized
    def donate_to_party(
        self, player: PlayerDTO, party_id: int, amount: Decimal
    ) -> None:
        self._ensure_government().donate(player, self._current_date, party_id, amount)

    @synchronized
    def endorse(self, player: PlayerDTO, party_id: int | None) -> None:
        self._ensure_government().endorse(player, self._current_date, party_id)

    @synchronized
    def contribute_runoff(self, player: PlayerDTO, amount: Decimal) -> None:
        self._ensure_government().contribute_runoff(player, self._current_date, amount)

    @synchronized
    def get_governance(self, player: PlayerDTO) -> GovernmentPanelDTO:
        return build_governance(
            self._ensure_government(),
            self._engine,
            self._participants(),
            player,
            self._current_date,
            self._presidential_pay,
        )

    @synchronized
    def get_government_status(self, player: PlayerDTO) -> GovernmentStatusDTO:
        return build_government_status(
            self._ensure_government(),
            self._current_date,
            player,
            self._presidential_pay,
        )

    @synchronized
    def get_budget(self) -> BudgetDTO:
        book = self._ensure_government()
        return build_budget(
            book.budget(),
            book.policy(self._current_date),
            self._current_date,
            book.term_end(),
            book.amendment_lines(self._current_date),
        )

    @synchronized
    def propose_measure(
        self, player: PlayerDTO, measure: ProposeMeasureRequest
    ) -> None:
        self._ensure_government().propose(
            player,
            self._current_date,
            measure.kind,
            measure.value,
            measure.sector,
            measure.segment,
            measure.name,
            measure.ticker,
            measure.size,
            measure.lever,
        )

    @synchronized
    def preview_measure(
        self, player: PlayerDTO, measure: ProposeMeasureRequest
    ) -> MeasurePreviewDTO:
        return self._ensure_government().preview(
            player,
            self._current_date,
            measure.kind,
            measure.value,
            measure.sector,
            measure.segment,
            measure.name,
            measure.ticker,
            measure.size,
            measure.lever,
        )

    @synchronized
    def get_state_companies(self, player: PlayerDTO) -> StateCompaniesPanelDTO:
        return self._ensure_government().state_panel(
            player, self._current_date, player.id
        )

    @synchronized
    def get_state_company_detail(
        self, player: PlayerDTO | None, ticker: str
    ) -> StateCompanyDetailDTO | None:
        """A estatal na tela da ação; None quando a partida não usa o governo ou o código não é de estatal."""
        if self._government is None:
            return None
        player_id = player.id if player is not None else None
        return self._government.state_detail(self._current_date, ticker, player_id)

    @synchronized
    def get_state_company_year(
        self, ticker: str, year: int | None
    ) -> StateCompanyYearDTO | None:
        """Um ano de resultado da estatal fundada; None fora dela ou antes do primeiro mês fechado."""
        if self._government is None:
            return None
        return self._government.state_year(ticker, year)

    @synchronized
    def get_state_company_history(self, ticker: str) -> list[StatePricePointDTO]:
        """A série de preço e valor justo da estatal fundada; vazia fora dela."""
        if self._government is None:
            return []
        return self._government.state_history(self._current_date, ticker)

    @synchronized
    def preview_state_order(
        self, player: PlayerDTO, ticker: str
    ) -> StateOrderPreviewDTO:
        return self._ensure_government().state_order_preview(
            player, self._current_date, ticker
        )

    @synchronized
    def preview_state_founding(
        self, player: PlayerDTO, request: FoundStateCompanyRequest
    ) -> StateFoundingPreviewDTO:
        return self._ensure_government().state_founding_preview(
            player,
            self._current_date,
            request.name,
            request.ticker,
            request.size,
            request.lever,
        )

    @synchronized
    def free_state_company_names(self) -> dict[StateLever, list[LeverName]]:
        """Os pares de nome e código que cada alavanca ainda tem livres para fundar uma estatal."""
        return self._ensure_government().free_state_company_names()

    @synchronized
    def found_state_company(
        self, pair: LeverName, size: StateCompanySize, lever: StateLever
    ) -> StateCompanyDTO:
        """Funda a estatal hoje, pelo mesmo caminho da medida aprovada, e a põe no mercado."""
        company = self._ensure_government().found_state_company(
            ticker=pair.ticker,
            name=pair.name,
            size=size,
            lever=lever,
            day=self._current_date,
        )
        if company is None:
            raise ConflictError("Esse código já é de outro ativo.")
        return company

    @synchronized
    def get_sovereign_fund(self, player: PlayerDTO) -> SovereignFundPanelDTO:
        return self._ensure_government().sovereign_panel(player)

    @synchronized
    def preview_sovereign_contribution(
        self, player: PlayerDTO, request: SovereignContributionRequest
    ) -> SovereignContributionPreviewDTO:
        return self._ensure_government().sovereign_contribution_preview(
            player, self._current_date, request.value
        )

    @synchronized
    def set_state_order(
        self, player: PlayerDTO, ticker: str, request: StateOrderRequest
    ) -> None:
        self._ensure_government().set_state_order(
            player,
            self._current_date,
            ticker,
            request.control,
            request.dividend_policy,
        )

    @synchronized
    def reserve_state_offer(
        self, player: PlayerDTO, request: StateReservationRequest
    ) -> None:
        self._ensure_not_eliminated(player)
        self._ensure_government().reserve_state_offer(
            request.ticker,
            player.id,
            Decimal(request.quantity),
            self._current_date,
        )

    @synchronized
    def set_selic(self, player: PlayerDTO, selic: Decimal | None) -> None:
        self._ensure_government().set_selic(player, self._current_date, selic)

    @synchronized
    def withdraw_measure(self, player: PlayerDTO, measure_id: int) -> None:
        self._ensure_government().withdraw(player, self._current_date, measure_id)

    @synchronized
    def repropose_measure(self, player: PlayerDTO, measure_id: int) -> None:
        self._ensure_government().repropose(player, self._current_date, measure_id)

    # =========================
    # Gestoras
    # =========================

    @synchronized
    def acting_client(self, client_id: UUID, fund_id: int | None) -> UUID:
        """O client_id que opera no mercado: o do jogador, o da gestora que ele gere ou co-gere ou, ao presidente, o do Fundo Soberano."""
        if fund_id is None:
            return client_id
        if fund_id == fund_rules.ACCOUNT_ID:
            return self._acting_sovereign(client_id)
        book = self._ensure_funds()
        fund = book.by_id(fund_id)
        for player_id in book.operators(fund):
            if player_id in book.eliminated:
                continue
            if self._client_of_player(player_id) != client_id:
                continue
            # O co-gestor que governa o país não opera a gestora: o congelamento vale para ele
            if (
                player_id != fund.terms.manager_player_id
                and self._manager_frozen_until(player_id) is not None
            ):
                raise ConflictError(
                    "Você governa o país: a carteira da gestora fica congelada até o fim do mandato."
                )
            return fund.account.client_id
        raise ForbiddenError("Só quem gere a gestora opera a conta dela.")

    def _fund_quotas_of(self, ticker: str) -> FundQuotas | None:
        """A gestora dona da cota `ticker`: nome, cotas emitidas e sigla do partido do gestor; nulo se não é cota."""
        if self._funds is None:
            return None
        try:
            fund = self._funds.get(ticker)
        except KeyError:
            return None
        return FundQuotas(
            fund.terms.name,
            fund.account.quotas,
            self._party_of(fund.terms.manager_player_id),
        )

    def _ensure_sovereign_order(self, order: Order) -> None:
        """A compra do Fundo Soberano é só de ação e cota de gestora, com número de papéis conhecido, até o teto de fatia e o caixa que o aporte deu."""
        government = self._government
        if government is None or order.action is not OrderAction.BUY:
            return
        client_id = government.sovereign_fund().client_id
        if order.client_id != client_id:
            return
        asset_class = self._engine.asset_class(order.ticker)
        if asset_class not in (AssetClass.STOCK, AssetClass.FUND):
            raise ConflictError("O Fundo Soberano compra só ações e cotas de gestora.")
        _, issued, _ = government.issued_of(order.ticker)
        if not issued:
            raise ConflictError(
                "Sem o número de ações em circulação, o fundo não compra esta empresa."
            )
        held = self._fund_holding(client_id, order.ticker)
        room = fund_rules.room(held, issued)
        if order.size > room:
            raise ConflictError(
                f"O fundo não passa de {fund_rules.CEILING:.0%} do que existe: "
                f"cabem mais {format_quantity(room.to_integral_value(ROUND_FLOOR))} "
                "dessa compra."
            )

    def _fund_holding(self, client_id: UUID, ticker: str) -> Decimal:
        """O que a conta do fundo tem do ativo contando as ordens abertas de compra: é a base do teto de fatia."""
        position = self._engine.broker.get_positions(client_id).get(ticker)
        resting = sum(
            (
                open_order.remaining
                for open_order in self._engine.matching_engine.order_book.orders_of(
                    client_id
                )
                if open_order.ticker == ticker and open_order.action is OrderAction.BUY
            ),
            Decimal(0),
        )
        return (position.size if position is not None else Decimal(0)) + resting

    def _is_sovereign_account(self, client_id: UUID) -> bool:
        """Se `client_id` é a conta do Fundo Soberano."""
        government = self._government
        return (
            government is not None
            and client_id == government.sovereign_fund().client_id
        )

    def _sovereign_room(self, client_id: UUID, ticker: str) -> Decimal | None:
        """Quantos papéis inteiros ainda cabem sob o teto na compra do Fundo Soberano; nulo fora da conta do fundo ou sem o número de papéis em circulação."""
        government = self._government
        if government is None or client_id != government.sovereign_fund().client_id:
            return None
        _, issued, _ = government.issued_of(ticker)
        if not issued:
            return None
        held = self._fund_holding(client_id, ticker)
        return fund_rules.room(held, issued).to_integral_value(ROUND_FLOOR)

    def _sovereign_preview(
        self, client_id: UUID, ticker: str, quantity: Decimal, max_quantity: Decimal
    ) -> SovereignOrderPreviewDTO | None:
        """A fatia do fundo no ativo antes e depois da compra, o que cabe sob o teto, o que limita o Máx e o que impede a compra; nulo fora da conta do fundo."""
        government = self._government
        if government is None or client_id != government.sovereign_fund().client_id:
            return None
        name, issued, is_fund = government.issued_of(ticker)
        asset_class = self._engine.asset_class(ticker)
        refusal = None
        if asset_class not in (AssetClass.STOCK, AssetClass.FUND):
            refusal = "O Fundo Soberano compra só ações e cotas de gestora."
        elif not issued:
            refusal = (
                "Sem o número de ações em circulação, o fundo não compra esta empresa."
            )
        held = self._fund_holding(client_id, ticker)
        room = fund_rules.room(held, issued) if issued else None
        # O Máx é o menor entre o caixa e o teto; o teto limita quando o Máx chega nele
        max_limit: SovereignMaxLimit = (
            "ceiling"
            if room is not None and max_quantity >= room.to_integral_value(ROUND_FLOOR)
            else "cash"
        )
        return SovereignOrderPreviewDTO(
            issuer=name,
            is_fund=is_fund,
            stake_before=fund_rules.stake(held, issued) if issued else None,
            stake_after=fund_rules.stake(held + quantity, issued) if issued else None,
            ceiling=fund_rules.CEILING,
            room=room,
            max_limit=max_limit,
            allied=government.is_allied_manager(ticker, self._current_date),
            refusal=refusal,
        )

    def _ensure_not_sovereign(self, client_id: UUID) -> None:
        """O Fundo Soberano não tem renda fixa nem Tesouro Direto."""
        government = self._government
        if (
            government is not None
            and client_id == government.sovereign_fund().client_id
        ):
            raise ConflictError("O Fundo Soberano compra só ações e cotas de gestora.")

    def _acting_sovereign(self, client_id: UUID) -> UUID:
        """O Fundo Soberano é do cargo: só o presidente em exercício opera a conta dele."""
        government = self._ensure_government()
        president = government.president()
        if (
            president is None
            or president.client_id != client_id
            or not government.governs()
        ):
            raise ForbiddenError("Só o presidente em exercício opera o Fundo Soberano.")
        return government.sovereign_fund().client_id

    def _account_route(self, client_id: UUID) -> tuple[tuple[UUID, ...], int] | None:
        """Quem recebe o tempo real de uma conta de gestora, de banco, de empresa ou do Fundo
        Soberano; nulo nas demais."""
        banks = self._banks
        if banks is not None and (route := banks.audience_of(client_id)) is not None:
            return route
        companies = self._companies
        if (
            companies is not None
            and (route := companies.audience_of(client_id)) is not None
        ):
            return route
        government = self._government
        if government is not None and (
            client_id == government.sovereign_fund().client_id
        ):
            president = government.president()
            audience = () if president is None else (president.client_id,)
            return audience, fund_rules.ACCOUNT_ID
        return self._funds.audience_of(client_id) if self._funds is not None else None

    @synchronized
    def get_fund_accounts(self, player: PlayerDTO) -> list[FundAccountDTO]:
        """As contas do jogador: a pessoal, cada gestora que ele gere ou co-gere e, ao presidente, o Fundo Soberano."""
        book = self._funds
        if book is None and self._government is None:
            book = self._ensure_funds()
        accounts = [
            FundAccountDTO(
                fund_id=None,
                name="Conta pessoal",
                ticker=None,
                cash=self._engine.get_cash(player.client_id),
                frozen_until=self._manager_frozen_until(player.id),
                eliminated_on=book.eliminated.get(player.id) if book else None,
                eliminated_by_break=book is not None
                and book.eliminated_by_break(player.id),
                role=None,
            )
        ]
        government = self._government
        if government is not None:
            president = government.president()
            if president is not None and president.id == player.id:
                accounts.append(
                    FundAccountDTO(
                        fund_id=fund_rules.ACCOUNT_ID,
                        name=fund_headlines.FUND,
                        ticker=None,
                        cash=self._engine.get_cash(
                            government.sovereign_fund().client_id
                        ),
                        frozen_until=None,
                        role="president",
                    )
                )
        for fund in book.operated_by(player.id) if book is not None else []:
            is_manager = fund.terms.manager_player_id == player.id
            accounts.append(
                FundAccountDTO(
                    fund_id=fund.terms.id,
                    name=fund.terms.name,
                    ticker=fund.ticker,
                    cash=self._engine.get_cash(fund.account.client_id),
                    # O co-gestor que governa congela com o país, o principal com a carteira da gestora
                    frozen_until=required(book).portfolio_frozen_until(fund)
                    if is_manager
                    else self._manager_frozen_until(player.id),
                    automatic=required(book).automatic(fund),
                    role="manager" if is_manager else "comanager",
                )
            )
        return accounts

    def _ticker_status(
        self, ticker: str, pattern: str, asset_class: AssetClass
    ) -> Literal["free", "format", "asset"]:
        """O que vale para a sigla de qualquer entidade de jogador: o formato dela e as quatro
        letras livres no catálogo, na partida e nas estatais ainda por nascer."""
        if re.fullmatch(pattern, ticker) is None:
            return "format"
        if repository.venture.letters_taken(ticker, asset_class, self.settings.id) or (
            self._government is not None and self._government.founding_reserves(ticker)
        ):
            return "asset"
        return "free"

    @synchronized
    def check_fund_ticker(self, player: PlayerDTO, ticker: str) -> FundTickerCheckDTO:
        """Confere a sigla de uma gestora sem alterar nada: formato, ativo (as quatro letras), gestora de outro jogador da partida ou livre."""
        book = self._ensure_funds()
        status = self._ticker_status(ticker, FUND_TICKER_PATTERN, AssetClass.FUND)
        if status != "free":
            return FundTickerCheckDTO(ticker=ticker, status=status, owner_name=None)
        founder_id = book.founder_of(ticker)
        if founder_id is not None and founder_id != player.id:
            return FundTickerCheckDTO(
                ticker=ticker,
                status="fund",
                owner_name=self._nickname_of(founder_id),
            )
        return FundTickerCheckDTO(ticker=ticker, status="free", owner_name=None)

    @synchronized
    def get_funds(self, player: PlayerDTO) -> list[FundRoomItemDTO]:
        """As gestoras da sala, cada uma com as cotas e o papel de `player`."""
        book = self._ensure_funds()
        summaries = book.summaries()
        positions = self._engine.broker.get_positions(player.client_id)
        nicknames = {p.id: p.nickname for p in book.participants()}
        room: list[FundRoomItemDTO] = []
        for summary in summaries:
            position = positions.get(summary.ticker)
            mine = position.size if position is not None and position.size > 0 else 0
            comanagers = [
                c.player_id
                for c in book.by_id(summary.id).comanagers
                if c.status is FundComanagerStatus.ACTIVE
            ]
            room.append(
                FundRoomItemDTO(
                    **summary.model_dump(),
                    my_quotas=Decimal(mine),
                    comanager_nicknames=[
                        nicknames[uid] for uid in comanagers if uid in nicknames
                    ],
                    i_comanage=player.id in comanagers,
                )
            )
        return room

    @synchronized
    def get_venture_offers(self, player: PlayerDTO) -> VentureOffersDTO:
        """As ofertas públicas como `player` as vê: a preferência dele, as abertas a todos e as encerradas."""
        return VentureOffersBuilder(
            self._venture_markets(), self._engine.current_date
        ).build(player)

    @synchronized
    def get_venture_offers_summary(self, player: PlayerDTO) -> VentureOffersSummaryDTO:
        """O número de Ofertas públicas no menu de `player`."""
        return VentureOffersSummaryDTO(
            count=count_offers(
                self._venture_markets(), player, self._engine.current_date
            )
        )

    @synchronized
    def get_my_ventures(self, player: PlayerDTO) -> MyVenturesDTO:
        """Os negócios que `player` comanda e o que ele ainda pode fundar."""
        return self._my_ventures.build(
            self._funds,
            self._banks,
            self._companies,
            player,
            self._engine.current_date,
        )

    def _venture_markets(self) -> list[VentureMarket]:
        """Os mercados das expansões ligadas que vendem cotas ou ações ao público."""
        books = (self._funds, self._banks, self._companies)
        return [book.market for book in books if book is not None]

    @synchronized
    def get_closed_funds(self) -> list[ClosedFundSummaryDTO]:
        """As gestoras que quebraram ou foram incorporadas, da saída mais recente à mais antiga."""
        book = self._ensure_funds()
        closed = [closed_summary(book, terms) for terms in book.closed_funds()]
        return sorted(closed, key=lambda fund: (fund.closed_on, fund.id), reverse=True)

    @synchronized
    def get_fund(
        self, player: PlayerDTO, fund_id: int
    ) -> FundDetailsDTO | ClosedFundDTO:
        """A página da gestora como `player` a vê: a carteira viva é só do gestor, e a encerrada
        é só consulta."""
        book = self._ensure_funds()
        builder = FundDetailsBuilder(
            book,
            self._engine,
            self.settings.id,
            lambda: repository.player.player_colors(self.settings.id),
            self._issuance_estimator(book),
        )
        if (closed := book.closed_by_id(fund_id)) is not None:
            return builder.build_closed(closed, player)
        return builder.build(book.by_id(fund_id), player)

    @synchronized
    def get_fund_report(self, fund_id: int, month: date) -> FundMonthlyReportDTO:
        """O relatório de um mês fechado da gestora; qualquer jogador da sala lê."""
        book = self._ensure_funds()
        builder = FundDetailsBuilder(
            book,
            self._engine,
            self.settings.id,
            lambda: repository.player.player_colors(self.settings.id),
            self._issuance_estimator(book),
        )
        return builder.monthly_report(book.by_id(fund_id), month)

    @synchronized
    def get_fund_year(self, fund_id: int, year: int | None) -> FundYearDTO | None:
        """Um ano de resultado da gestora; qualquer jogador da sala lê."""
        fund = self._ensure_funds().by_id(fund_id)
        return fund_results.year_result(fund.distributions, year)

    @synchronized
    def get_fund_returns(self, fund_id: int) -> FundReturnsDTO:
        """Os meses fechados da gestora contra o CDI; qualquer jogador da sala lê."""
        fund = self._ensure_funds().by_id(fund_id)
        month_ends = repository.venture.month_end_days(
            fund.terms.id, last_month_turn(self._engine.current_date)
        )
        return fund_results.fund_returns(fund.terms, fund.distributions, month_ends)

    @synchronized
    def get_banks(self, player: PlayerDTO) -> BankRoomDTO:
        book = self._ensure_banks()
        banks = [
            self._bank_summary(book, bank, player)
            for bank in book.market.ventures.values()
        ]
        return BankRoomDTO(
            banks=banks,
            ranking=credit_ranking(book.market_base(), banks),
            minimum_capital=book.minimum_capital,
            blocked_until=book.market.founding.blocked_until(
                player.id, self._engine.current_date
            ),
            broken=book.broken_banks(),
        )

    @synchronized
    def get_bank(self, player: PlayerDTO, bank_id: int) -> BankPanelDTO:
        return self._bank_panel(
            self._owned(self._ensure_banks().market, player, bank_id)
        )

    @synchronized
    def get_bank_months(self, player: PlayerDTO, bank_id: int) -> BankHistoryDTO:
        bank = self._owned(self._ensure_banks().market, player, bank_id)
        return bank_views.history(repository.bank.months(bank.terms.id))

    @synchronized
    def preview_bank_capture(
        self, player: PlayerDTO, bank_id: int, product: BankProduct, rate: Decimal
    ) -> BankCapturePreviewDTO:
        bank = self._owned(self._ensure_banks().market, player, bank_id)
        return self._ensure_banks().preview_capture(bank, product, rate)

    @synchronized
    def check_bank_ticker(self, player: PlayerDTO, ticker: str) -> FundTickerCheckDTO:
        """Confere a sigla de um banco sem alterar nada: formato, ativo (as quatro letras) ou
        livre."""
        self._ensure_banks()
        status = self._ticker_status(ticker, BANK_TICKER_PATTERN, AssetClass.BANK)
        return FundTickerCheckDTO(ticker=ticker, status=status, owner_name=None)

    @synchronized
    def found_bank(self, player: PlayerDTO, request: BankFoundRequest) -> BankPanelDTO:
        self._ensure_not_eliminated(player)
        book = self._ensure_banks()
        if self._government is not None and self._government.founding_reserves(
            request.ticker
        ):
            raise ConflictError("As quatro letras deste ticker já são de um ativo")
        bank = book.found(
            ticker=request.ticker,
            name=request.name,
            founder=player,
            capital=request.capital,
        )
        EventManager.flush()
        self._notify_banks_update()
        return self._bank_panel(bank)

    @synchronized
    def contribute_to_bank(
        self, player: PlayerDTO, bank_id: int, request: BankContributionRequest
    ) -> BankContributionResponse:
        bank = self._managed(self._ensure_banks().market, player, bank_id)
        quotas = self._ensure_banks().contribute(
            bank.ticker, player.client_id, request.cash
        )
        EventManager.flush()
        self._notify_banks_update()
        return BankContributionResponse(quotas=quotas)

    @synchronized
    def change_bank_capture(
        self, player: PlayerDTO, bank_id: int, request: BankCaptureRequest
    ) -> BankPanelDTO:
        bank = self._managed(self._ensure_banks().market, player, bank_id)
        self._ensure_banks().change_capture(bank, request.capture)
        return self._bank_changed(bank)

    @synchronized
    def change_bank_credit(
        self, player: PlayerDTO, bank_id: int, request: BankCreditRequest
    ) -> BankPanelDTO:
        bank = self._managed(self._ensure_banks().market, player, bank_id)
        self._ensure_banks().change_credit(
            bank,
            grades=request.grades,
            lines=request.lines,
            target_basel=request.target_basel,
            cash_reserve=request.cash_reserve,
            credit_adjustment=request.credit_adjustment,
        )
        return self._bank_changed(bank)

    @synchronized
    def change_bank_payout(
        self, player: PlayerDTO, bank_id: int, request: BankPayoutRequest
    ) -> BankPanelDTO:
        bank = self._managed(self._ensure_banks().market, player, bank_id)
        self._ensure_banks().change_payout(bank, request.payout)
        return self._bank_changed(bank)

    @synchronized
    def change_bank_pause(
        self, player: PlayerDTO, bank_id: int, request: BankPauseRequest
    ) -> BankPanelDTO:
        bank = self._managed(self._ensure_banks().market, player, bank_id)
        self._ensure_banks().change_pause(bank, request.area, request.paused)
        return self._bank_changed(bank)

    @synchronized
    def get_bank_shares(self, player: PlayerDTO, bank_id: int) -> BankSharesDTO:
        """As ações de um banco, que qualquer jogador da sala consulta."""
        book = self._ensure_banks()
        bank = book.market.by_id(bank_id)
        return bank_share_views.shares(
            book,
            bank,
            player,
            self._bank_summary(book, bank, player),
            self._participants(),
            repository.player.player_colors(self.settings.id),
            self._current_date,
        )

    @synchronized
    def open_bank_offer(
        self, player: PlayerDTO, bank_id: int, request: FundOfferRequest
    ) -> BankSharesDTO:
        bank = self._managed(self._ensure_banks().market, player, bank_id)
        if bank.listed:
            raise ConflictError("A oferta pública abre uma vez só.")
        self._ensure_banks().open_offer(bank.ticker, Decimal(request.quotas))
        EventManager.flush()
        self._notify_banks_update()
        return self.get_bank_shares(player, bank_id)

    @synchronized
    def close_bank_offer(self, player: PlayerDTO, bank_id: int) -> None:
        bank = self._managed(self._ensure_banks().market, player, bank_id)
        if bank.account.offer_remaining is None:
            raise ConflictError("O banco não tem oferta aberta.")
        self._ensure_banks().close_offer(bank.ticker)
        EventManager.flush()
        self._notify_banks_update()

    @synchronized
    def announce_bank_issuance(
        self, player: PlayerDTO, bank_id: int, request: FundIssuanceRequest
    ) -> FundIssuanceDTO:
        bank = self._managed(self._ensure_banks().market, player, bank_id)
        issuance = self._ensure_banks().announce_issuance(
            bank.ticker, Decimal(request.quotas)
        )
        EventManager.flush()
        self._notify_banks_update()
        return issuance

    @synchronized
    def subscribe_bank_issuance(
        self,
        player: PlayerDTO,
        bank_id: int,
        request: FundIssuanceSubscriptionRequest,
    ) -> None:
        book = self._ensure_banks()
        bank = book.market.by_id(bank_id)
        self._ensure_can_operate(player.client_id)
        book.subscribe_issuance(bank.ticker, player, Decimal(request.quotas))
        EventManager.flush()
        self._notify_banks_update()

    @synchronized
    def open_bank_buyback(
        self, player: PlayerDTO, bank_id: int, request: FundBuybackRequest
    ) -> FundBuybackDTO:
        bank = self._managed(self._ensure_banks().market, player, bank_id)
        buyback = self._ensure_banks().open_buyback(
            bank.ticker, Decimal(request.quantity), request.max_price
        )
        EventManager.flush()
        self._notify_banks_update()
        return buyback

    @synchronized
    def cancel_bank_buyback(self, player: PlayerDTO, bank_id: int) -> None:
        bank = self._managed(self._ensure_banks().market, player, bank_id)
        self._ensure_banks().cancel_buyback(bank.ticker)
        EventManager.flush()
        self._notify_banks_update()

    @synchronized
    def convene_bank_assembly(
        self, player: PlayerDTO, bank_id: int, request: FundAssemblyConveneRequest
    ) -> None:
        self._ensure_not_eliminated(player)
        assemblies = self._ensure_banks().market.assemblies
        bank = assemblies.market.by_id(bank_id)
        assemblies.convene(bank, player, request.candidate_nickname, self._current_date)
        EventManager.flush()
        self._notify_banks_update()

    @synchronized
    def cancel_bank_assembly(self, player: PlayerDTO, bank_id: int) -> None:
        assemblies = self._ensure_banks().market.assemblies
        assemblies.cancel(assemblies.market.by_id(bank_id), player, self._current_date)
        EventManager.flush()
        self._notify_banks_update()

    @synchronized
    def answer_bank_assembly_invite(
        self, player: PlayerDTO, bank_id: int, accept: bool
    ) -> None:
        self._ensure_not_eliminated(player)
        assemblies = self._ensure_banks().market.assemblies
        assemblies.answer(
            assemblies.market.by_id(bank_id), player, accept, self._current_date
        )
        EventManager.flush()
        self._notify_banks_update()

    @synchronized
    def vote_bank_assembly(
        self, player: PlayerDTO, bank_id: int, request: FundAssemblyVoteRequest
    ) -> None:
        self._ensure_not_eliminated(player)
        assemblies = self._ensure_banks().market.assemblies
        assemblies.vote(
            assemblies.market.by_id(bank_id),
            request.agenda,
            player,
            request.in_favor,
            self._current_date,
        )
        EventManager.flush()
        self._notify_banks_update()

    def _share_assembly_pending(self, player: PlayerDTO) -> list[PendingDTO]:
        """O convite para comandar um banco ou uma empresa e as votações de troca de dono que
        esperam o jogador."""
        books = (
            (
                self._banks,
                PendingType.BANK_ASSEMBLY_INVITE,
                PendingType.BANK_ASSEMBLY_VOTE,
            ),
            (
                self._companies,
                PendingType.COMPANY_ASSEMBLY_INVITE,
                PendingType.COMPANY_ASSEMBLY_VOTE,
            ),
        )
        items: list[PendingDTO] = []
        for book, invite_type, vote_type in books:
            if book is None:
                continue
            assemblies = book.market.assemblies
            names = assemblies.nicknames()
            items += [
                registry.pending(
                    invite_type,
                    f"{names.get(invite.convener_player_id, '?')} convoca a assembleia da {venture.ticker} e indica você para o comando · responda até {invite.ends_on:%d/%m}",
                    ref=str(venture.terms.id),
                    title=f"Convite para comandar a {venture.ticker}",
                )
                for venture, invite in assemblies.invites_for(player)
            ]
            items += [
                registry.pending(
                    vote_type,
                    f"Troca de dono na {venture.ticker} · vote até {assembly.ends_on:%d/%m}",
                    ref=str(venture.terms.id),
                    title=f"Votação na {venture.ticker}",
                )
                for venture, assembly in assemblies.open_votes_for(player)
            ]
        return items

    @synchronized
    def preview_bank_offer(
        self, player: PlayerDTO, bank_id: int, quotas: int
    ) -> BankOfferPreviewDTO:
        bank = self._managed(self._ensure_banks().market, player, bank_id)
        return bank_share_views.offer_preview(
            self._ensure_banks(), bank, player, Decimal(quotas)
        )

    @synchronized
    def preview_bank_issuance(
        self, player: PlayerDTO, bank_id: int, quotas: int
    ) -> BankIssuancePreviewDTO:
        bank = self._managed(self._ensure_banks().market, player, bank_id)
        return bank_share_views.issuance_preview(
            self._ensure_banks(), bank, player, Decimal(quotas)
        )

    @synchronized
    def preview_bank_subscription(
        self, player: PlayerDTO, bank_id: int, quotas: int
    ) -> FundIssuanceSubscriptionPreviewDTO:
        bank = self._ensure_banks().market.by_id(bank_id)
        if bank.issuance is None:
            raise ConflictError("O banco não tem emissão aberta")
        return venture_views.subscription_preview(
            self._engine, bank, player, Decimal(quotas)
        )

    @synchronized
    def preview_bank_buyback(
        self, player: PlayerDTO, bank_id: int, quantity: int, max_price: Decimal
    ) -> BankBuybackPreviewDTO:
        bank = self._managed(self._ensure_banks().market, player, bank_id)
        return bank_share_views.buyback_preview(
            self._ensure_banks(), bank, player, Decimal(quantity), max_price
        )

    def _bank_changed(self, bank: Bank) -> BankPanelDTO:
        self._notify_banks_update()
        return self._bank_panel(bank)

    def _bots_without_bank(self, book: BankBook) -> list[PlayerDTO]:
        """Os bots sorteados para banqueiro que podem fundar."""
        return [
            bot
            for bot in self._drawn_bankers()
            if self._bot_can_found(book.market, bot)
        ]

    def _drawn_bankers(self) -> list[PlayerDTO]:
        """Os bots que a semente sorteou para banqueiro, com ou sem banco."""
        if not self.settings.bot_banks:
            return []
        bots = [p for p in self._participants() if p.kind == PlayerKind.BOT]
        return bot_banks.founders(self._random_seed, bots, self.settings.bot_banks)

    def _bot_can_found(self, market: VentureMarket[Any], bot: PlayerDTO) -> bool:
        """Sem entidade do tipo no comando, no jogo, fora da presidência e fora do prazo de
        quem quebrou."""
        eliminated = self._funds.eliminated if self._funds is not None else ()
        return (
            not market.runs_a_venture(bot.id)
            and bot.id not in eliminated
            and self._manager_frozen_until(bot.id) is None
            and market.founding.blocked_until(bot.id, self._engine.current_date) is None
        )

    def _bot_held_capital(self, client_id: UUID) -> Decimal:
        """O caixa que o bot sorteado guarda, fora da estratégia, até fundar o banco e a
        empresa."""
        return self._bot_bank_capital(client_id) + self._bot_company_capital(client_id)

    def _bot_bank_capital(self, client_id: UUID) -> Decimal:
        """O caixa que o bot sorteado guarda, fora da estratégia, até fundar o banco."""
        book = self._banks
        if book is None:
            return Decimal(0)
        waiting = any(
            bot.client_id == client_id and self._bot_can_found(book.market, bot)
            for bot in self._drawn_bankers()
        )
        return book.minimum_capital if waiting else Decimal(0)

    def _run_bot_bankers(self, book: BankBook) -> None:
        """Na virada do mês os bots sorteados fundam o banco com o capital mínimo, e cada
        banco de bot recebe as decisões do mês pelas mesmas operações do dono jogador."""
        names = bot_banks.bank_names(self._random_seed)
        for bot in self._bots_without_bank(book):
            if self._engine.get_cash(bot.client_id) < book.minimum_capital:
                continue
            free = next(
                (
                    (ticker, name)
                    for ticker, name in names
                    if ticker not in book.market.ventures
                    and self._ticker_status(
                        ticker, BANK_TICKER_PATTERN, AssetClass.BANK
                    )
                    == "free"
                ),
                None,
            )
            if free is None:
                break
            self.found_bank(
                bot,
                BankFoundRequest(
                    ticker=free[0], name=free[1], capital=book.minimum_capital
                ),
            )

        eliminated = self._funds.eliminated if self._funds is not None else ()
        bots = {p.id: p for p in self._participants() if p.kind == PlayerKind.BOT}
        styles = bot_banks.styles(self._random_seed, list(bots.values()))
        for bank in list(book.market.ventures.values()):
            bot = bots.get(bank.terms.manager_player_id)
            if (
                bot is None
                or bot.id in eliminated
                or self._manager_frozen_until(bot.id) is not None
            ):
                continue
            self._apply_banker_decision(
                bot,
                bank,
                banker.decide(
                    book.banker_state(bank, self._engine.get_cash(bot.client_id)),
                    styles[bot.id],
                ),
            )

    def _apply_banker_decision(
        self, bot: PlayerDTO, bank: Bank, decision: banker.BankerDecision
    ) -> None:
        # As alavancas entram direto no livro, com as travas do dono: o painel que as
        # operações dele devolvem é a tela de uma pessoa
        bank_id = bank.terms.id
        bank = self._managed(self._ensure_banks().market, bot, bank_id)
        book = self._ensure_banks()
        book.change_capture(bank, decision.capture)
        book.change_credit(
            bank,
            grades=decision.grades,
            lines=decision.lines,
            target_basel=decision.target_basel,
            cash_reserve=decision.cash_reserve,
            # O bot empresta ao juro de mercado
            credit_adjustment=Decimal(0),
        )
        book.change_payout(bank, decision.payout)
        self._notify_banks_update()
        if decision.contribution:
            self.contribute_to_bank(
                bot, bank_id, BankContributionRequest(cash=decision.contribution)
            )
        if decision.offer:
            self.open_bank_offer(
                bot, bank_id, FundOfferRequest(quotas=int(decision.offer))
            )
        if decision.issuance:
            self.announce_bank_issuance(
                bot, bank_id, FundIssuanceRequest(quotas=int(decision.issuance))
            )

    def _bank_summary(
        self, book: BankBook, bank: Bank, viewer: PlayerDTO
    ) -> BankSummaryDTO:
        owner_id = bank.terms.manager_player_id
        return bank_views.summary(
            book,
            bank,
            viewer,
            self._nickname_of(owner_id) or "",
            self._manager_frozen_until(owner_id),
        )

    def _bank_panel(self, bank: Bank) -> BankPanelDTO:
        book = self._ensure_banks()
        # O painel é do dono: as ações que ele mostra são as dele
        owner = next(
            player
            for player in self._participants()
            if player.id == bank.terms.manager_player_id
        )
        return bank_views.panel(
            book, bank, self._current_date, self._bank_summary(book, bank, owner)
        )

    # =========================
    # Empresas de bot
    # =========================

    def _drawn_company_founders(self) -> list[PlayerDTO]:
        """Os bots que a semente sorteou para empresário, com ou sem empresa."""
        if not self.settings.bot_companies:
            return []
        bots = [p for p in self._participants() if p.kind == PlayerKind.BOT]
        return company_bots.founders(
            self._random_seed,
            bots,
            self.settings.bot_companies,
            self._drawn_bankers(),
        )

    def _bot_company_capital(self, client_id: UUID) -> Decimal:
        """O caixa que o bot sorteado guarda, fora da estratégia, até fundar a empresa."""
        book = self._companies
        if book is None:
            return Decimal(0)
        waiting = any(
            bot.client_id == client_id and self._bot_can_found(book.market, bot)
            for bot in self._drawn_company_founders()
        )
        return self._bot_founding_capital(book) if waiting else Decimal(0)

    @staticmethod
    def _bot_founding_capital(book: CompanyBook) -> Decimal:
        return book.minimum_capital.quantize(CENT, ROUND_UP)

    def _run_bot_founders(self, book: CompanyBook) -> None:
        """Na virada do mês os bots sorteados fundam a empresa com o capital mínimo, cada um
        num setor diferente dos outros bots."""
        founders = self._drawn_company_founders()
        if not founders:
            return
        founder_ids = {bot.id for bot in founders}
        names = company_bots.company_names(self._random_seed)
        sectors = company_bots.sectors(self._random_seed)
        for bot in founders:
            if not self._bot_can_found(book.market, bot):
                continue
            capital = self._bot_founding_capital(book)
            if self._engine.get_cash(bot.client_id) < capital:
                continue
            taken = {
                company.terms.sector
                for company in book.market.ventures.values()
                if company.terms.manager_player_id in founder_ids
            }
            sector = next(
                (
                    sector
                    for sector in sectors
                    if sector not in taken and book.factory_capacities[sector] > 0
                ),
                None,
            )
            free = next(
                (
                    (ticker, name)
                    for ticker, name in names
                    if ticker not in book.market.ventures
                    and self._ticker_status(
                        ticker, COMPANY_TICKER_PATTERN, AssetClass.COMPANY
                    )
                    == "free"
                    and not (
                        self._government is not None
                        and self._government.founding_reserves(ticker)
                    )
                ),
                None,
            )
            if sector is None or free is None:
                break
            self.found_company(
                bot,
                CompanyFoundRequest(
                    ticker=free[0], name=free[1], sector=sector, capital=capital
                ),
            )

    def _run_bot_managers(self, companies: Sequence[Company], last_day: date) -> None:
        """Com o mês fechado, cada empresa de bot recebe a decisão do mês seguinte pelas
        mesmas operações do dono jogador, antes de o plano marcado passar a valer."""
        book = self._ensure_companies()
        eliminated = self._funds.eliminated if self._funds is not None else ()
        bots = {p.id: p for p in self._participants() if p.kind == PlayerKind.BOT}
        if not bots:
            return
        styles = company_bots.styles(
            self._random_seed, list(bots.values()), self._drawn_bankers()
        )
        run = [
            company
            for company in companies
            if (bot := bots.get(company.terms.manager_player_id)) is not None
            and bot.id not in eliminated
            and self._manager_frozen_until(bot.id) is None
        ]
        if not run:
            return
        for company in run:
            decision = company_manager.decide(
                company_bots.manager_state(book, company, last_day),
                styles[company.terms.manager_player_id],
            )
            self._apply_manager_decision(book, company, decision)
        today = self._current_date
        for company in run:
            proposal = company_bots.proposal(book, company, today)
            if proposal is None:
                continue
            partner_id, price, units = proposal
            if self._bot_company_step(
                partial(book.propose_contract, company, partner_id, price, units)
            ):
                self._supply_contracts_changed(book.market.by_id(partner_id))
        self._answer_bot_proposals()
        self._notify_companies_update()

    def _apply_manager_decision(
        self,
        book: CompanyBook,
        company: Company,
        decision: company_manager.ManagerDecision,
    ) -> None:
        # As decisões entram direto no livro, com as travas do dono: o painel que as
        # operações dele devolvem é a tela de uma pessoa
        book.change_plan(company, decision.plan)
        today = self._current_date
        if decision.close_factory:
            ready = [
                record.factory_id
                for record in book.factories(company)
                if record.ready_on <= today
            ]
            if ready:
                self._bot_company_step(partial(book.close_factory, company, max(ready)))
        debt = book.debt
        room, _ = debt.new_issue_terms(company)
        volume = min(decision.debenture, room).quantize(CENT, ROUND_DOWN)
        if volume >= DEBENTURE_MIN_AMOUNT:
            self._bot_company_step(
                partial(debt.issue, company, volume, decision.debenture_term_months)
            )
        # A fábrica espera o caixa: a dívida entra quando a emissão vende
        if decision.open_factory and self._engine.get_cash(
            company.account.client_id
        ) >= company_bots.factory_price(book):
            self._bot_company_step(partial(book.open_factory, company))
        if decision.offer > 0 and not company.listed:
            self._bot_company_step(
                partial(book.market.offer.open, company, decision.offer)
            )

    def _bot_company_step(self, step: Callable[[], object]) -> bool:
        """Uma operação do empresário bot: a recusa das travas do dono desfaz só ela e não
        para o pregão."""
        try:
            with savepoint():
                step()
        except HTTPException as exc:
            logger.info("O empresário bot não fez a operação: %s", exc.detail)
            return False
        return True

    def _answer_bot_proposals(self) -> None:
        """As empresas de bot respondem na hora as propostas de contrato que recebem."""
        book = self._companies
        if book is None:
            return
        bots = {p.id for p in self._participants() if p.kind == PlayerKind.BOT}
        today = self._current_date
        for record in book.contracts.proposals():
            receiver = book.market.find_by_id(
                supply_ledger.other_side(record, record.proposed_by_id)
            )
            if receiver is None or receiver.terms.manager_player_id not in bots:
                continue
            answer = (
                book.accept_contract
                if company_bots.accepts(book, receiver, record, today)
                else book.refuse_contract
            )
            answered = self._bot_company_step(
                partial(answer, receiver, record.contract_id)
            )
            if answered:
                self._supply_contracts_changed(
                    receiver, book.market.by_id(record.proposed_by_id)
                )

    @synchronized
    def get_companies(self, player: PlayerDTO) -> CompanyRoomDTO:
        book = self._ensure_companies()
        economy = book.economy(self._current_date)
        base = book.market_base(economy)
        return CompanyRoomDTO(
            companies=[
                self._company_summary(book, terms, player) for terms in book.everyone
            ],
            sectors=[
                company_views.sector_info(book, sector, economy, base)
                for sector in CompanySector
            ],
            min_capital=book.minimum_capital,
            blocked_until=book.market.founding.blocked_until(
                player.id, self._engine.current_date
            ),
        )

    @synchronized
    def get_company_ranking(self, player: PlayerDTO) -> CompanyRankingDTO:
        book = self._ensure_companies()
        return company_ranking(
            [self._company_summary(book, terms, player) for terms in book.everyone]
        )

    @synchronized
    def get_company(self, player: PlayerDTO, company_id: int) -> CompanyPanelDTO:
        return self._company_panel(
            player, self._owned(self._ensure_companies().market, player, company_id)
        )

    @synchronized
    def get_company_months(
        self, player: PlayerDTO, company_id: int
    ) -> CompanyHistoryDTO:
        """Os meses fechados, que o dono segue lendo depois da quebra."""
        self._ensure_not_eliminated(player)
        terms = self._ensure_companies().terms_of(company_id)
        if terms.manager_player_id != player.id:
            raise ForbiddenError("Só o dono vê e opera esta empresa.")
        return company_views.history(repository.company.months(terms.id))

    @synchronized
    def check_company_ticker(
        self, player: PlayerDTO, ticker: str
    ) -> FundTickerCheckDTO:
        """Confere a sigla de uma empresa sem alterar nada: formato, ativo (as quatro letras)
        ou livre."""
        self._ensure_companies()
        status = self._ticker_status(ticker, COMPANY_TICKER_PATTERN, AssetClass.COMPANY)
        return FundTickerCheckDTO(ticker=ticker, status=status, owner_name=None)

    @synchronized
    def found_company(
        self, player: PlayerDTO, request: CompanyFoundRequest
    ) -> CompanyPanelDTO:
        self._ensure_not_eliminated(player)
        book = self._ensure_companies()
        if self._government is not None and self._government.founding_reserves(
            request.ticker
        ):
            raise ConflictError("As quatro letras deste ticker já são de um ativo")
        company = book.found(
            ticker=request.ticker,
            name=request.name,
            sector=request.sector,
            founder=player,
            capital=request.capital,
        )
        EventManager.flush()
        self._notify_companies_update()
        return self._company_panel(player, company)

    @synchronized
    def contribute_to_company(
        self, player: PlayerDTO, company_id: int, request: CompanyContributionRequest
    ) -> CompanyContributionResponse:
        company = self._managed(self._ensure_companies().market, player, company_id)
        quotas = self._ensure_companies().contribute(
            company, player.client_id, request.amount
        )
        EventManager.flush()
        self._notify_companies_update()
        return CompanyContributionResponse(quotas=quotas)

    @synchronized
    def change_company_plan(
        self, player: PlayerDTO, company_id: int, request: CompanyPlanRequest
    ) -> CompanyPanelDTO:
        company = self._managed(self._ensure_companies().market, player, company_id)
        self._ensure_companies().change_plan(
            company, CompanyPlanDTO(**request.model_dump())
        )
        self._notify_companies_update()
        return self._company_panel(player, company)

    @synchronized
    def preview_company_plan(
        self, player: PlayerDTO, company_id: int, plan: CompanyPlanDTO
    ) -> CompanyPlanPreviewDTO:
        company = self._owned(self._ensure_companies().market, player, company_id)
        return self._ensure_companies().preview(company, plan)

    @synchronized
    def open_company_factory(
        self, player: PlayerDTO, company_id: int
    ) -> CompanyPanelDTO:
        company = self._managed(self._ensure_companies().market, player, company_id)
        self._ensure_companies().open_factory(company)
        EventManager.flush()
        self._notify_companies_update()
        return self._company_panel(player, company)

    @synchronized
    def close_company_factory(
        self, player: PlayerDTO, company_id: int, factory_id: int
    ) -> CompanyPanelDTO:
        company = self._managed(self._ensure_companies().market, player, company_id)
        self._ensure_companies().close_factory(company, factory_id)
        EventManager.flush()
        self._notify_companies_update()
        return self._company_panel(player, company)

    @synchronized
    def get_company_debt(self, player: PlayerDTO, company_id: int) -> CompanyDebtDTO:
        company = self._owned(self._ensure_companies().market, player, company_id)
        return self._ensure_companies().debt.view(company)

    @synchronized
    def preview_company_debt(
        self, player: PlayerDTO, company_id: int, volume: Decimal
    ) -> CompanyDebtPreviewDTO:
        company = self._owned(self._ensure_companies().market, player, company_id)
        return self._ensure_companies().debt.preview(company, volume)

    @synchronized
    def issue_company_debentures(
        self, player: PlayerDTO, company_id: int, request: CompanyDebentureRequest
    ) -> CompanyDebtDTO:
        company = self._managed(self._ensure_companies().market, player, company_id)
        debt = self._ensure_companies().debt
        debt.issue(company, request.volume, request.term_months)
        EventManager.flush()
        self._notify_companies_update()
        return debt.view(company)

    @synchronized
    def get_company_contracts(
        self, player: PlayerDTO, company_id: int
    ) -> CompanyContractsDTO:
        return self._company_contracts(
            self._owned(self._ensure_companies().market, player, company_id)
        )

    @synchronized
    def propose_supply_contract(
        self, player: PlayerDTO, company_id: int, request: SupplyContractRequest
    ) -> CompanyContractsDTO:
        company = self._managed(self._ensure_companies().market, player, company_id)
        other = self._ensure_companies().propose_contract(
            company, request.partner_id, request.price, request.units_per_month
        )
        self._supply_contracts_changed(other)
        self._answer_bot_proposals()
        return self._company_contracts(company)

    @synchronized
    def accept_supply_contract(
        self, player: PlayerDTO, company_id: int, contract_id: int
    ) -> CompanyContractsDTO:
        company = self._managed(self._ensure_companies().market, player, company_id)
        other = self._ensure_companies().accept_contract(company, contract_id)
        self._supply_contracts_changed(company, other)
        return self._company_contracts(company)

    @synchronized
    def refuse_supply_contract(
        self, player: PlayerDTO, company_id: int, contract_id: int
    ) -> CompanyContractsDTO:
        # Recusar não compromete a empresa: vale também para o dono que governa
        company = self._owned(self._ensure_companies().market, player, company_id)
        other = self._ensure_companies().refuse_contract(company, contract_id)
        self._supply_contracts_changed(company, other)
        return self._company_contracts(company)

    @synchronized
    def break_supply_contract(
        self, player: PlayerDTO, company_id: int, contract_id: int
    ) -> CompanyContractsDTO:
        company = self._managed(self._ensure_companies().market, player, company_id)
        self._ensure_companies().break_contract(company, contract_id)
        EventManager.flush()
        self._notify_companies_update()
        return self._company_contracts(company)

    def _supply_contracts_changed(self, *responders: Company) -> None:
        """Uma proposta nasceu ou foi respondida: muda a pendência dos donos de `responders`
        e os contratos das duas pontas."""
        for company in responders:
            self._pending_changed(
                self._client_of_player(company.terms.manager_player_id)
            )
        self._notify_companies_update()

    def _company_contracts(self, company: Company) -> CompanyContractsDTO:
        return company_views.contracts(
            self._ensure_companies(),
            company,
            self._current_date,
            lambda player_id: self._nickname_of(player_id) or "",
        )

    def _supply_proposal_pending(self, player: PlayerDTO) -> list[PendingDTO]:
        """As propostas de contrato que esperam a resposta do jogador."""
        book = self._companies
        if book is None:
            return []
        items: list[PendingDTO] = []
        for record in book.contracts.proposals():
            proposer = book.market.by_id(record.proposed_by_id)
            receiver = book.market.by_id(
                supply_ledger.other_side(record, record.proposed_by_id)
            )
            if receiver.terms.manager_player_id != player.id:
                continue
            verb = (
                "fornecer" if record.proposed_by_id == record.supplier_id else "comprar"
            )
            items.append(
                registry.pending(
                    PendingType.SUPPLY_PROPOSAL,
                    f"A {proposer.ticker} quer {verb} {format_quantity(Decimal(record.units_per_month))} unidades por mês a {format_money(record.price)} cada, por {CONTRACT_MONTHS} meses · responda até o fim do mês",
                    # A empresa que recebe vem primeiro: é por ela que a tela abre a resposta
                    ref=f"{receiver.terms.id}:{record.contract_id}",
                    title=f"Proposta de contrato para a {receiver.ticker}",
                )
            )
        return items

    def _company_summary(
        self, book: CompanyBook, terms: CompanyDTO, player: PlayerDTO
    ) -> CompanySummaryDTO:
        owner = self._nickname_of(terms.manager_player_id) or ""
        return company_views.summary(book, terms, owner, player.id)

    def _company_panel(self, player: PlayerDTO, company: Company) -> CompanyPanelDTO:
        book = self._ensure_companies()
        return company_views.panel(
            book,
            company,
            self._company_summary(book, company.terms, player),
            self._current_date,
        )

    @synchronized
    def get_company_shares(
        self, player: PlayerDTO, company_id: int
    ) -> CompanySharesDTO:
        """As ações de uma empresa, que qualquer jogador da sala consulta."""
        book = self._ensure_companies()
        company = book.market.by_id(company_id)
        owner_id = company.terms.manager_player_id
        return company_share_views.shares(
            book,
            company,
            player,
            self._participants(),
            repository.player.player_colors(self.settings.id),
            self._current_date,
            owner=self._nickname_of(owner_id) or "",
            frozen_until=self._manager_frozen_until(owner_id),
        )

    @synchronized
    def open_company_offer(
        self, player: PlayerDTO, company_id: int, request: FundOfferRequest
    ) -> CompanySharesDTO:
        company = self._managed(self._ensure_companies().market, player, company_id)
        if company.listed:
            raise ConflictError("A oferta pública abre uma vez só.")
        self._ensure_companies().market.offer.open(company, Decimal(request.quotas))
        EventManager.flush()
        self._notify_companies_update()
        return self.get_company_shares(player, company_id)

    @synchronized
    def close_company_offer(self, player: PlayerDTO, company_id: int) -> None:
        company = self._managed(self._ensure_companies().market, player, company_id)
        if company.account.offer_remaining is None:
            raise ConflictError("A empresa não tem oferta aberta.")
        self._ensure_companies().market.offer.end(company)
        EventManager.flush()
        self._notify_companies_update()

    @synchronized
    def announce_company_issuance(
        self, player: PlayerDTO, company_id: int, request: FundIssuanceRequest
    ) -> FundIssuanceDTO:
        company = self._managed(self._ensure_companies().market, player, company_id)
        issuance = self._ensure_companies().market.issuance.announce(
            company, Decimal(request.quotas)
        )
        EventManager.flush()
        self._notify_companies_update()
        return issuance

    @synchronized
    def subscribe_company_issuance(
        self,
        player: PlayerDTO,
        company_id: int,
        request: FundIssuanceSubscriptionRequest,
    ) -> None:
        market = self._ensure_companies().market
        company = market.by_id(company_id)
        self._ensure_can_operate(player.client_id)
        market.issuance.subscribe(company, player, Decimal(request.quotas))
        EventManager.flush()
        self._notify_companies_update()

    @synchronized
    def open_company_buyback(
        self, player: PlayerDTO, company_id: int, request: FundBuybackRequest
    ) -> FundBuybackDTO:
        company = self._managed(self._ensure_companies().market, player, company_id)
        buyback = self._ensure_companies().market.buyback.open(
            company, Decimal(request.quantity), request.max_price
        )
        EventManager.flush()
        self._notify_companies_update()
        return buyback

    @synchronized
    def cancel_company_buyback(self, player: PlayerDTO, company_id: int) -> None:
        company = self._managed(self._ensure_companies().market, player, company_id)
        self._ensure_companies().market.buyback.cancel(company)
        EventManager.flush()
        self._notify_companies_update()

    @synchronized
    def convene_company_assembly(
        self, player: PlayerDTO, company_id: int, request: FundAssemblyConveneRequest
    ) -> None:
        self._ensure_not_eliminated(player)
        assemblies = self._ensure_companies().market.assemblies
        company = assemblies.market.by_id(company_id)
        assemblies.convene(
            company, player, request.candidate_nickname, self._current_date
        )
        self._company_assembly_changed()

    @synchronized
    def cancel_company_assembly(self, player: PlayerDTO, company_id: int) -> None:
        assemblies = self._ensure_companies().market.assemblies
        assemblies.cancel(
            assemblies.market.by_id(company_id), player, self._current_date
        )
        self._company_assembly_changed()

    @synchronized
    def answer_company_assembly_invite(
        self, player: PlayerDTO, company_id: int, accept: bool
    ) -> None:
        self._ensure_not_eliminated(player)
        assemblies = self._ensure_companies().market.assemblies
        assemblies.answer(
            assemblies.market.by_id(company_id), player, accept, self._current_date
        )
        self._company_assembly_changed()

    @synchronized
    def vote_company_assembly(
        self, player: PlayerDTO, company_id: int, request: FundAssemblyVoteRequest
    ) -> None:
        self._ensure_not_eliminated(player)
        assemblies = self._ensure_companies().market.assemblies
        assemblies.vote(
            assemblies.market.by_id(company_id),
            request.agenda,
            player,
            request.in_favor,
            self._current_date,
        )
        self._company_assembly_changed()

    def _company_assembly_changed(self) -> None:
        """A assembleia mudou pela ação de um jogador: os convites e as votações que esperam
        cada um mudam junto."""
        EventManager.flush()
        with self.lock:
            self._cash_feed.pending_changed(
                [player.client_id for player in self._participants()]
            )
        self._notify_companies_update()

    @synchronized
    def preview_company_offer(
        self, player: PlayerDTO, company_id: int, quotas: int
    ) -> CompanyOfferPreviewDTO:
        company = self._managed(self._ensure_companies().market, player, company_id)
        return company_share_views.offer_preview(
            self._ensure_companies(), company, player, Decimal(quotas)
        )

    @synchronized
    def preview_company_issuance(
        self, player: PlayerDTO, company_id: int, quotas: int
    ) -> CompanyIssuancePreviewDTO:
        company = self._managed(self._ensure_companies().market, player, company_id)
        return company_share_views.issuance_preview(
            self._ensure_companies(), company, player, Decimal(quotas)
        )

    @synchronized
    def preview_company_subscription(
        self, player: PlayerDTO, company_id: int, quotas: int
    ) -> FundIssuanceSubscriptionPreviewDTO:
        company = self._ensure_companies().market.by_id(company_id)
        if company.issuance is None:
            raise ConflictError("A empresa não tem emissão aberta")
        return venture_views.subscription_preview(
            self._engine, company, player, Decimal(quotas)
        )

    @synchronized
    def preview_company_buyback(
        self, player: PlayerDTO, company_id: int, quantity: int, max_price: Decimal
    ) -> CompanyBuybackPreviewDTO:
        company = self._managed(self._ensure_companies().market, player, company_id)
        return company_share_views.buyback_preview(
            self._ensure_companies(), company, player, Decimal(quantity), max_price
        )

    @synchronized
    def found_fund(
        self, player: PlayerDTO, request: FundFoundRequest
    ) -> FundSummaryDTO:
        self._ensure_not_eliminated(player)
        book = self._ensure_funds()
        if self._government is not None and self._government.founding_reserves(
            request.ticker
        ):
            raise ConflictError("As quatro letras deste ticker já são de um ativo")
        # Quem tem gestora, inclusive a congelada ou em licença pela presidência, não funda outra
        if book.held_by(player.id):
            raise ConflictError(
                "Fundar exige não ter gestora: você já tem uma. Quem perde a gestora "
                "(quebra, assembleia ou compra do controle) pode fundar outra."
            )
        blocked_until = book.founding_blocked_until(player.id)
        if blocked_until is not None:
            raise ConflictError(
                "Quem perdeu a gestora por assembleia ou quebra só funda outra "
                f"em {short_date(blocked_until)}."
            )
        self._ensure_fees_within_ceiling(
            request.management_fee, request.performance_fee
        )
        fund = book.found(
            ticker=request.ticker,
            name=request.name,
            founder_player_id=player.id,
            manager_player_id=player.id,
            management_fee=request.management_fee,
            performance_fee=request.performance_fee,
            risk_type=request.risk_type,
        )
        self._notify_funds_update()
        return book.summary(fund)

    @synchronized
    def contribute_to_fund(
        self, player: PlayerDTO, fund_id: int, request: FundContributionRequest
    ) -> FundContributionResponse:
        book = self._ensure_funds()
        fund = self._managed_fund(player, fund_id)
        stocks = {item.ticker: item.quantity for item in request.stocks}
        if len(stocks) != len(request.stocks):
            raise UnprocessableEntityError(
                "Cada ativo entra uma vez só na integralização"
            )
        quotas = book.contribute(fund.ticker, player.client_id, request.cash, stocks)
        EventManager.flush()
        self._notify_funds_update()
        return FundContributionResponse(quotas=quotas)

    @synchronized
    def pool_cash_into_fund(self, fund_id: int, player: PlayerDTO) -> None:
        """O caixa de um co-gestor da equipe entra na gestora no 1º dia e vira cotas dele."""
        book = self._ensure_funds()
        cash = self.get_cash(player.client_id)
        if cash > 0:
            book.contribute(book.by_id(fund_id).ticker, player.client_id, cash, {})
        EventManager.flush()
        self._notify_funds_update()

    @synchronized
    def open_fund_offer(
        self, player: PlayerDTO, fund_id: int, quotas: int
    ) -> FundSummaryDTO:
        book = self._ensure_funds()
        fund = self._managed_fund(player, fund_id)
        if fund.listed:
            raise ConflictError("A oferta pública abre uma vez só.")
        if fund.account.quotas <= 0:
            raise ConflictError("Integralize antes de abrir a oferta.")
        book.open_offer(fund.ticker, Decimal(quotas))
        EventManager.flush()
        self._notify_funds_update()
        return book.summary(fund)

    @synchronized
    def close_fund_offer(self, player: PlayerDTO, fund_id: int) -> None:
        fund = self._managed_fund(player, fund_id)
        if fund.account.offer_remaining is None:
            raise ConflictError("A gestora não tem oferta aberta.")
        self._ensure_funds().close_offer(fund.ticker)
        self._notify_funds_update()

    @synchronized
    def announce_fund_issuance(
        self, player: PlayerDTO, fund_id: int, request: FundIssuanceRequest
    ) -> FundIssuanceDTO:
        book = self._ensure_funds()
        fund = self._managed_fund(player, fund_id)
        issuance = book.announce_issuance(fund.ticker, Decimal(request.quotas))
        EventManager.flush()
        self._notify_funds_update()
        return issuance

    @synchronized
    def subscribe_fund_issuance(
        self, player: PlayerDTO, fund_id: int, request: FundIssuanceSubscriptionRequest
    ) -> None:
        book = self._ensure_funds()
        fund = book.by_id(fund_id)
        self._ensure_can_operate(player.client_id)
        book.subscribe_issuance(fund.ticker, player, Decimal(request.quotas))
        EventManager.flush()
        self._notify_funds_update()

    @synchronized
    def open_fund_buyback(
        self, player: PlayerDTO, fund_id: int, request: FundBuybackRequest
    ) -> FundBuybackDTO:
        book = self._ensure_funds()
        fund = self._managed_fund(player, fund_id)
        buyback = book.open_buyback(
            fund.ticker, Decimal(request.quantity), request.max_price
        )
        EventManager.flush()
        self._notify_funds_update()
        return buyback

    @synchronized
    def cancel_fund_buyback(self, player: PlayerDTO, fund_id: int) -> None:
        fund = self._managed_fund(player, fund_id)
        self._ensure_funds().cancel_buyback(fund.ticker)
        EventManager.flush()
        self._notify_funds_update()

    @synchronized
    def convene_fund_assembly(
        self, player: PlayerDTO, fund_id: int, request: FundAssemblyConveneRequest
    ) -> None:
        self._ensure_not_eliminated(player)
        book = self._ensure_funds()
        fund = book.by_id(fund_id)
        book.convene_assembly(fund.ticker, player, request.candidate_nickname)
        EventManager.flush()
        self._notify_funds_update()

    @synchronized
    def propose_fund_fee_increase(
        self, player: PlayerDTO, fund_id: int, request: FundAssemblyFeeProposalRequest
    ) -> None:
        book = self._ensure_funds()
        fund = self._managed_fund(player, fund_id)
        self._ensure_fees_within_ceiling(
            request.management_fee, request.performance_fee
        )
        book.propose_fee_increase(
            fund.ticker, player, request.management_fee, request.performance_fee
        )
        EventManager.flush()
        self._notify_funds_update()

    @synchronized
    def propose_fund_risk_type(
        self, player: PlayerDTO, fund_id: int, request: FundRiskTypeRequest
    ) -> None:
        book = self._ensure_funds()
        fund = self._managed_fund(player, fund_id)
        book.propose_risk_type(fund.ticker, player, request.risk_type)
        EventManager.flush()
        self._notify_funds_update()

    @synchronized
    def propose_fund_merge(
        self, player: PlayerDTO, fund_id: int, request: FundMergeProposalRequest
    ) -> None:
        book = self._ensure_funds()
        mother = self._managed_fund(player, fund_id)
        daughter = self._managed_fund(player, request.daughter_fund_id)
        book.propose_merge(mother.terms.id, daughter.terms.id, player)
        EventManager.flush()
        self._notify_funds_update()

    @synchronized
    def preview_fund_merge(
        self, player: PlayerDTO, fund_id: int, daughter_fund_id: int
    ) -> FundMergePreviewDTO:
        book = self._ensure_funds()
        mother = self._managed_fund(player, fund_id)
        daughter = self._managed_fund(player, daughter_fund_id)
        return book.merge_preview(mother.terms.id, daughter.terms.id)

    @synchronized
    def cancel_fund_assembly(self, player: PlayerDTO, fund_id: int) -> None:
        book = self._ensure_funds()
        book.cancel_assembly(book.by_id(fund_id).ticker, player)
        EventManager.flush()
        self._notify_funds_update()

    @synchronized
    def answer_fund_assembly_invite(
        self, player: PlayerDTO, fund_id: int, accept: bool
    ) -> None:
        self._ensure_not_eliminated(player)
        book = self._ensure_funds()
        book.answer_assembly_invite(book.by_id(fund_id).ticker, player, accept)
        EventManager.flush()
        self._notify_funds_update()

    @synchronized
    def invite_fund_comanager(
        self, player: PlayerDTO, fund_id: int, request: FundComanagerInviteRequest
    ) -> None:
        book = self._ensure_funds()
        fund = self._managed_fund(player, fund_id, frozen_ok=True)
        invite = book.invite_comanager(fund.ticker, request.nickname, request.share)
        self._notify_comanager(
            invite.player_id, "invited", fund, player.nickname, invite.future_share
        )

    @synchronized
    def seat_fund_comanager(self, fund_id: int, player_id: int, share: Decimal) -> None:
        """Põe na gestora o co-gestor que o lobby combinou, ativo e com a parte já valendo."""
        book = self._ensure_funds()
        book.seat_comanager(book.by_id(fund_id).ticker, player_id, share)

    @synchronized
    def answer_fund_comanager_invite(
        self, player: PlayerDTO, fund_id: int, accept: bool
    ) -> None:
        book = self._ensure_funds()
        fund = book.by_id(fund_id)
        # O aceite na presidência passa a gestão ao co-gestor: o aviso vai a quem convidou
        inviter_id = fund.terms.manager_player_id
        answered = book.answer_comanager_invite(fund.ticker, player, accept)
        self._notify_comanager(
            inviter_id,
            "accepted" if accept else "declined",
            fund,
            player.nickname,
            answered.future_share,
        )
        self._notify_funds_update()

    @synchronized
    def change_fund_comanager_share(
        self,
        player: PlayerDTO,
        fund_id: int,
        comanager_player_id: int,
        request: FundComanagerShareRequest,
    ) -> None:
        fund = self._managed_fund(player, fund_id)
        self._ensure_funds().change_comanager_share(
            fund.ticker, comanager_player_id, request.share
        )
        self._notify_funds_update()

    @synchronized
    def remove_fund_comanager(
        self, player: PlayerDTO, fund_id: int, comanager_player_id: int
    ) -> None:
        book = self._ensure_funds()
        fund = self._managed_fund(player, fund_id, frozen_ok=True)
        removed = book.remove_comanager(fund.ticker, comanager_player_id)
        self._notify_comanager(
            removed.player_id, "removed", fund, player.nickname, removed.future_share
        )

    @synchronized
    def leave_fund_comanagement(self, player: PlayerDTO, fund_id: int) -> None:
        book = self._ensure_funds()
        fund = book.by_id(fund_id)
        book.leave_comanagement(fund.ticker, player)
        self._notify_comanager(
            fund.terms.manager_player_id, "left", fund, player.nickname, None
        )

    def _notify_comanager(
        self,
        recipient_player_id: int,
        kind: ComanagerEventKind,
        fund: Fund,
        nickname: str,
        share: Decimal | None,
    ) -> None:
        """Avisa quem a mudança de co-gestão atinge e atualiza as páginas das gestoras."""
        notify(
            "comanager_update",
            ComanagerEventDTO(
                kind=kind,
                fund_id=fund.terms.id,
                ticker=fund.ticker,
                nickname=nickname,
                share=share,
            ).to_json(),
            to=self._client_of_player(recipient_player_id),
        )
        self._notify_funds_update()

    @synchronized
    def issue_fund_directed(
        self, player: PlayerDTO, fund_id: int, request: FundDirectedIssuanceRequest
    ) -> FundDirectedIssuanceDTO | None:
        """Emissão dirigida: para si, liquida na hora e devolve nulo; para um co-gestor, devolve a oferta que espera a resposta dele."""
        book = self._ensure_funds()
        fund = self._managed_fund(player, fund_id)
        quotas = Decimal(request.quotas)
        if request.buyer_nickname is None:
            self._ensure_can_operate(player.client_id)
            book.issue_directed(fund.ticker, player, quotas)
            EventManager.flush()
            self._notify_funds_update()
            return None
        offer = book.offer_directed(fund.ticker, request.buyer_nickname, quotas)
        self._notify_comanager(
            offer.buyer_player_id, "directed_offered", fund, player.nickname, None
        )
        return offer

    @synchronized
    def accept_fund_directed(self, player: PlayerDTO, fund_id: int) -> None:
        self._ensure_not_eliminated(player)
        book = self._ensure_funds()
        fund = book.by_id(fund_id)
        self._ensure_can_operate(player.client_id)
        book.accept_directed(fund.ticker, player)
        EventManager.flush()
        self._notify_comanager(
            fund.terms.manager_player_id,
            "directed_accepted",
            fund,
            player.nickname,
            None,
        )

    @synchronized
    def decline_fund_directed(self, player: PlayerDTO, fund_id: int) -> None:
        book = self._ensure_funds()
        fund = book.by_id(fund_id)
        book.decline_directed(fund.ticker, player)
        self._notify_comanager(
            fund.terms.manager_player_id,
            "directed_declined",
            fund,
            player.nickname,
            None,
        )

    @synchronized
    def cancel_fund_directed(self, player: PlayerDTO, fund_id: int) -> None:
        book = self._ensure_funds()
        fund = self._managed_fund(player, fund_id)
        offer = book.cancel_directed(fund.ticker)
        self._notify_comanager(
            offer.buyer_player_id, "directed_cancelled", fund, player.nickname, None
        )

    @synchronized
    def preview_fund_directed(
        self, player: PlayerDTO, fund_id: int, quotas: int
    ) -> FundDirectedIssuancePreviewDTO:
        """A emissão dirigida vista por `player` como comprador: o principal e os co-gestores ativos a consultam."""
        book = self._ensure_funds()
        fund = book.by_id(fund_id)
        if player.id not in book.operators(fund):
            raise ForbiddenError("Só quem gere a gestora consulta a emissão dirigida.")
        return self._fund_previews(player).directed(fund, Decimal(quotas))

    @synchronized
    def vote_fund_assembly(
        self, player: PlayerDTO, fund_id: int, request: FundAssemblyVoteRequest
    ) -> None:
        self._ensure_not_eliminated(player)
        book = self._ensure_funds()
        book.cast_assembly_vote(
            book.by_id(fund_id).ticker, request.agenda, player, request.in_favor
        )
        EventManager.flush()
        self._notify_funds_update()

    @synchronized
    def preview_fund_issuance(
        self, player: PlayerDTO, fund_id: int, quotas: int
    ) -> FundIssuancePreviewDTO:
        fund = self._managed_fund(player, fund_id)
        return self._fund_previews(player).issuance(fund, Decimal(quotas))

    @synchronized
    def preview_fund_subscription(
        self, player: PlayerDTO, fund_id: int, quotas: int
    ) -> FundIssuanceSubscriptionPreviewDTO:
        fund = self._ensure_funds().by_id(fund_id)
        return self._fund_previews(player).subscription(fund, player, Decimal(quotas))

    @synchronized
    def preview_fund_buyback(
        self, player: PlayerDTO, fund_id: int, quantity: int, max_price: Decimal
    ) -> FundBuybackPreviewDTO:
        fund = self._managed_fund(player, fund_id)
        return self._fund_previews(player).buyback(fund, Decimal(quantity), max_price)

    @synchronized
    def preview_fund_audiences(
        self, player: PlayerDTO, fund_id: int, distribution_rate: Decimal
    ) -> FundAudiencesDTO:
        """O público das emissões com outra parte distribuída; o gestor o consulta também durante a presidência, como a aba dele."""
        fund = self._managed_fund(player, fund_id, frozen_ok=True)
        view = self._ensure_funds().audiences_view(fund, distribution_rate)
        if view is None:
            raise ConflictError(
                "O público das emissões só aparece com patrimônio na gestora."
            )
        return view

    @synchronized
    def watch_preview[T: BaseDTO](
        self,
        kind: PreviewKind[T],
        player: PlayerDTO,
        subject: str,
        params: tuple[Any, ...],
        account: int | None = None,
    ) -> T:
        """A prévia de agora; o pedido fica registrado e a prévia nova chega pelo aviso `{kind.prefix}:{subject}`."""
        return self._preview_feed.watch(kind, player, subject, params, account)

    def _fund_previews(self, manager: PlayerDTO) -> FundPreviewBuilder:
        book = self._ensure_funds()
        return FundPreviewBuilder(
            book, self._engine, manager, self._issuance_estimator(book)
        )

    def _issuance_estimator(self, book: FundBook) -> IssuanceEstimator:
        """A estimativa de captação da sobra: os bots da sala rodam a estratégia sobre o contexto de hoje."""

        def bot_demand(
            ticker: str, reference: FundReference, bias: float, quotas: Decimal
        ) -> Decimal:
            bots = [
                player
                for player in book.participants()
                if player.kind == PlayerKind.BOT
            ]
            return self._strategies.leftover_demand(
                bots, self._current_date, ticker, reference, bias, quotas
            )

        return IssuanceEstimator(book, self._engine, bot_demand)

    @synchronized
    def set_fund_fees(
        self, player: PlayerDTO, fund_id: int, request: FundFeesRequest
    ) -> FundSummaryDTO:
        book = self._ensure_funds()
        fund = self._managed_fund(player, fund_id)
        self._ensure_fees_within_ceiling(
            request.management_fee, request.performance_fee
        )
        book.set_fees(fund.ticker, request.management_fee, request.performance_fee)
        self._notify_funds_update()
        return book.summary(fund)

    @synchronized
    def set_fund_risk_type(
        self, player: PlayerDTO, fund_id: int, request: FundRiskTypeRequest
    ) -> FundSummaryDTO:
        book = self._ensure_funds()
        fund = self._managed_fund(player, fund_id)
        book.set_risk_type(fund.ticker, request.risk_type)
        self._notify_funds_update()
        return book.summary(fund)

    @synchronized
    def set_fund_distribution(
        self, player: PlayerDTO, fund_id: int, request: FundDistributionRequest
    ) -> FundSummaryDTO:
        book = self._ensure_funds()
        fund = self._managed_fund(player, fund_id)
        book.set_distribution(fund.ticker, request.distribution_rate)
        self._notify_funds_update()
        return book.summary(fund)

    def _companies_changed(self) -> None:
        """O livro das empresas mudou: o painel e as prévias que o leem saem ao fechar a operação em curso."""
        self._companies_feed.mark()
        self._offers_feed.mark()
        self._my_ventures_feed.mark()
        self._preview_feed.ventures_changed()

    def _banks_changed(self) -> None:
        """O livro dos bancos mudou: o painel e as prévias que o leem saem ao fechar a operação em curso."""
        self._banks_feed.mark()
        self._offers_feed.mark()
        self._my_ventures_feed.mark()
        self._preview_feed.ventures_changed()

    def _notify_banks_update(self) -> None:
        """Marca que os bancos mudaram pela ação de um dono; a publicação sai como a das
        gestoras."""
        with self.lock:
            self._banks_changed()
            if self._sync_depth == 0:
                self._publish_changed_screens()

    def _notify_companies_update(self) -> None:
        """Marca que as empresas mudaram pela ação de um dono; a publicação sai como a das
        gestoras."""
        with self.lock:
            self._companies_changed()
            if self._sync_depth == 0:
                self._publish_changed_screens()

    def _notify_funds_update(self) -> None:
        """Marca que as páginas das gestoras mudaram: toda mudança de gestora (pregão, negócio
        da cota, oferta, taxas, congelamento) passa por aqui. A publicação sai ao fechar a
        operação em curso e, sem operação em curso, na hora."""
        with self.lock:
            self._funds_feed.mark()
            self._offers_feed.mark()
            self._my_ventures_feed.mark()
            self._preview_feed.ventures_changed()
            if self._sync_depth == 0:
                self._publish_changed_screens()

    def _cash_moved(
        self,
        audience: tuple[UUID, ...],
        account: int | None,
        event_type: CashflowEventType,
    ) -> None:
        """O caixa de uma conta mexeu: quem a opera recebe o dado que depende dele ao fechar a operação em curso."""
        with self.lock:
            self._cash_feed.cash_moved(audience, account, event_type)
            self._preview_feed.cash_moved(audience, account)
            if self._sync_depth == 0:
                self._publish_changed_screens()

    def _credit_changed(self, client_id: UUID) -> None:
        """O crédito de uma conta mudou: quem a vê recebe o panorama e a lista de pendências ao fechar a operação em curso."""
        with self.lock:
            audience, account = self._engine.audience(client_id)
            self._cash_feed.credit_changed(client_id)
            self._cash_feed.pending_changed(audience[:1])
            self._preview_feed.credit_changed(audience, account)
            if self._sync_depth == 0:
                self._publish_changed_screens()

    def _pending_changed(self, client_id: UUID) -> None:
        """A lista de pendências do jogador mudou por algo que não é o caixa."""
        with self.lock:
            self._cash_feed.pending_changed([client_id])
            if self._sync_depth == 0:
                self._publish_changed_screens()

    def _holdings_changed(self, client_id: UUID) -> None:
        """A conta ganhou ou zerou um ativo: o aviso acompanha o que a transação confirmar."""
        after_commit(partial(self._mark_holdings, client_id))

    def _mark_holdings(self, client_id: UUID) -> None:
        with self.lock:
            self._cash_feed.holdings_changed(client_id)
            if self._sync_depth == 0:
                self._publish_changed_screens()

    def _participants(self) -> list[PlayerDTO]:
        """Os jogadores da partida, na ordem do id; a lista guardada vale até `refresh_participants`."""
        return self._participant_list

    def refresh_participants(self) -> None:
        """
        Refaz a lista guardada de participantes a partir do banco. Entrada em partida
        rodando, claim de conta (o client_id muda) e exclusão de conta (a linha some)
        são os pontos que mudam participante; cada um chama este método depois de gravar.
        """
        with self.lock:
            self._load_participants()

    def _load_participants(self) -> None:
        # A lista é trocada inteira: quem a itera no momento segue sobre a anterior
        participants = repository.player.participants(self.settings.id)
        self._participant_list = participants
        self._participant_by_id = {player.id: player for player in participants}

    def _publish_changed_screens(self) -> None:
        # A publicação roda dentro do lock, como uma operação sincronizada: as consultas
        # dela não disparam a publicação de novo
        self._sync_depth += 1
        try:
            self._funds_feed.flush()
            self._banks_feed.flush()
            self._debenture_feed.flush()
            # Depois dos bancos e das debêntures, que marcam a lista
            self._fixed_income_feed.flush()
            self._companies_feed.flush()
            self._offers_feed.flush()
            self._my_ventures_feed.flush()
            self._cash_feed.flush()
            self._preview_feed.flush()
        finally:
            self._sync_depth -= 1

    def _government_changed(self) -> None:
        """O livro do governo mudou: os painéis e as pendências dos jogadores saem ao fim da
        operação em curso e, sem operação em curso, na hora."""
        with self.lock:
            self._panels_stale = True
            # Convites, pedidos e votações do governo entram e saem da lista de pendências
            self._cash_feed.pending_changed(
                player.client_id for player in UserManager.list_active_players()
            )
            if self._sync_depth == 0:
                self._panels_stale = False
                self._publish_government_panels()
                self._publish_changed_screens()

    @synchronized
    def _publish_government_panels(self) -> None:
        """Leva ao vivo os painéis do país a quem está com a tela aberta (assina o evento do
        painel). O pregão publica uma vez ao fim do dia e cada ação do governo, uma vez ao
        fechar, com o estado já completo."""
        self._government_feed.publish()

    def _ensure_funds(self) -> FundBook:
        if self._funds is None:
            raise ConflictError("Esta partida não usa a expansão Gestoras.")
        return self._funds

    def _ensure_banks(self) -> BankBook:
        if self._banks is None:
            raise ConflictError("Esta partida não usa a expansão Banco.")
        return self._banks

    def _ensure_companies(self) -> CompanyBook:
        if self._companies is None:
            raise ConflictError("Esta partida não usa a expansão Empresas.")
        return self._companies

    def _managed[V: Venture](
        self, market: VentureMarket[V], player: PlayerDTO, venture_id: int
    ) -> V:
        """O banco ou a empresa de `venture_id` para o dono operar. Durante o mandato dele a
        entidade segue no automático, com o último plano, e as decisões e o aporte voltam
        depois."""
        venture = self._owned(market, player, venture_id)
        until = self._manager_frozen_until(player.id)
        if until is not None:
            noun = market.rules.words.venture
            raise ConflictError(
                f"{noun.the.capitalize()} segue no automático enquanto o dono governa: "
                f"você volta a operar {noun.in_it} em "
                f"{short_date(until + timedelta(days=1))}."
            )
        return venture

    def _owned[V: Venture](
        self, market: VentureMarket[V], player: PlayerDTO, venture_id: int
    ) -> V:
        """O banco ou a empresa de `venture_id`, que só o dono vê por dentro e opera."""
        self._ensure_not_eliminated(player)
        venture = market.by_id(venture_id)
        if venture.terms.manager_player_id != player.id:
            noun = market.rules.words.venture
            raise ForbiddenError(f"Só o dono vê e opera {noun.this}.")
        return venture

    def _ensure_not_eliminated(self, player: PlayerDTO) -> None:
        """Quem perdeu a assembleia da própria gestora no modo aquisição hostil só assiste."""
        if self._funds is not None and player.id in self._funds.eliminated:
            raise ConflictError(ELIMINATED_MESSAGE)

    def _managed_fund(
        self, player: PlayerDTO, fund_id: int, *, frozen_ok: bool = False
    ) -> Fund:
        """A gestora de `fund_id`, que só o gestor dela opera.

        Com `frozen_ok`, o gestor também a alcança durante a presidência: é o que convidar e retirar co-gestor pedem.
        """
        self._ensure_not_eliminated(player)
        fund = self._ensure_funds().by_id(fund_id)
        if fund.terms.manager_player_id != player.id:
            raise ForbiddenError("Só o gestor opera esta gestora.")
        if not frozen_ok:
            self._ensure_fund_active(fund)
        return fund

    def _ensure_fund_active(self, fund: Fund) -> None:
        """A gestora do gestor que governa fica congelada até o fim do mandato dele."""
        until = self._ensure_funds().frozen_until(fund)
        if until is not None:
            raise ConflictError(
                "A gestora está congelada enquanto o gestor governa: ela volta a "
                f"operar em {short_date(until + timedelta(days=1))}."
            )

    def _manager_frozen_until(self, player_id: int) -> date | None:
        """O último dia do mandato de `player_id` quando ele é o presidente; sem governo ou sem mandato, nulo."""
        government = self._government
        if government is None:
            return None
        president = government.president()
        if president is None or president.id != player_id:
            return None
        return government.term_end()

    def _nickname_of(self, player_id: int) -> str | None:
        player = self._participant_by_id.get(player_id)
        return player.nickname if player is not None else None

    def _ensure_fees_within_ceiling(
        self, management_fee: Decimal, performance_fee: Decimal
    ) -> None:
        """As taxas escolhidas cabem nos tetos que o host fixou na partida."""
        settings = self.settings
        if management_fee > settings.fund_max_management_fee:
            raise UnprocessableEntityError(
                "A taxa de administração desta partida vai até "
                f"{format_quantity(settings.fund_max_management_fee * 100)}% ao ano."
            )
        if performance_fee > settings.fund_max_performance_fee:
            raise UnprocessableEntityError(
                "A taxa de performance desta partida vai até "
                f"{format_quantity(settings.fund_max_performance_fee * 100)}% do que passar do CDI."
            )

    def _tax_policy(self) -> TaxPolicy:
        return self._engine.tax_policy_on(self._current_date)

    def _ensure_can_trade(self, client_id: UUID) -> None:
        """A carteira do presidente e a das gestoras dele ficam congeladas durante o mandato."""
        if self._government is not None:
            self._government.ensure_can_trade(client_id)
        if self._funds is not None:
            fund = self._funds.of_client(client_id)
            # Com a estratégia ligada a carteira da gestora opera, e a boleta manual recusa pelo automático
            if fund is not None and not self._funds.automatic(fund):
                self._ensure_fund_active(fund)
            if any(
                self._client_of_player(player_id) == client_id
                for player_id in self._funds.eliminated
            ):
                raise ConflictError(ELIMINATED_MESSAGE)

    def _ensure_can_operate(self, client_id: UUID) -> None:
        self._ensure_can_trade(client_id)
        self._strategies.ensure_manual(client_id)

    def _take_office(self, president: PlayerDTO, day: date) -> None:
        """Na posse as ordens abertas somem e o automático desliga: a carteira congela, com as gestoras do presidente."""
        self._engine.matching_engine.cancel_all(president.client_id)
        if self._funds is not None:
            self._funds.on_office(president.id)
            self._notify_funds_update()
        if self._banks is not None:
            self._notify_banks_update()
        if self._companies is not None:
            self._notify_companies_update()
        self._strategies.set_mode(
            StrategyAccount.of_player(president),
            None,
            {},
            day,
            reason="Você assumiu a presidência: a carteira fica congelada",
        )

    def _leave_office(self, president: PlayerDTO, day: date) -> None:
        """O presidente deixou a presidência sem reeleição: a gestão das gestoras dele volta a ele.

        É o ponto do fim do mandato, no dia em que o sucessor assume; o que a posse desligou para
        o presidente volta a ele aqui.
        """
        if self._funds is not None:
            self._funds.on_leave_office(president.id)
            self._notify_funds_update()
        if self._banks is not None:
            self._notify_banks_update()
        if self._companies is not None:
            self._notify_companies_update()

    def _presidential_pay(
        self, player: PlayerDTO, multiple: Decimal, day: date
    ) -> Decimal:
        """O que `multiple` salários do host valem em reais líquidos para `player` no dia; sem a expansão Vida e profissão não há salário."""
        if self._life is None:
            return Decimal(0)
        budget = self._life.for_profession(self._profession_of(player.id))
        return budget.as_president(multiple).net_salary_on(day)

    def _pay_legacy(self, president: PlayerDTO, salaries: Decimal) -> Decimal:
        """Credita ao ex-presidente o legado do mandato e devolve o valor pago em reais."""
        amount = self._presidential_pay(president, salaries, self._current_date)
        if amount > 0:
            self._engine.pay_legacy(president.client_id, amount)
        return amount

    def _life_budget(self, life: LifeBudget, player_id: int) -> LifeBudget:
        """O orçamento do jogador no dia: o da profissão dele ou, no cargo de presidente, o do salário da presidência."""
        # O salário do 1º pregão do mês (`_live`) sai antes de `GovernmentBook.on_tick` do mesmo
        # dia, e o governo só passa a valer a partir do dia seguinte à posse: a troca de
        # governo muda a renda do Comissionado no mês seguinte
        budget = self._with_mechanic(
            self._with_party(
                life.for_profession(self._profession_of(player_id)), player_id
            ),
            player_id,
        ).with_profession_start(self._profession_periods(player_id)[-1].start)
        if budget.profession is Profession.LANDLORD:
            budget = budget.with_rented_income(
                lambda day: self._rented_income_on(player_id, day)
            )
        president = self._government.president() if self._government else None
        if president is not None and president.id == player_id:
            return budget.as_president(presidency.SALARY_MULTIPLE)
        return budget

    # Console do modo debug: cada ação passa pelo caminho do jogo, sob o lock da partida

    @synchronized
    def debug_add_cash(self, player: PlayerDTO, amount: Decimal) -> Decimal:
        """Soma `amount` (negativo retira) ao caixa do jogador, com depósito ou saque no extrato; devolve o caixa novo."""
        if amount == 0:
            raise UnprocessableEntityError("O valor não pode ser zero.")
        cash = self._engine.get_cash(player.client_id)
        if cash + amount < 0:
            raise ConflictError(
                f"O caixa de {player.nickname} ficaria negativo: hoje ele tem "
                f"{format_money(cash)}."
            )
        self._engine.add_cash(
            player.client_id,
            amount,
            CashflowEventType.DEBUG_DEPOSIT
            if amount > 0
            else CashflowEventType.DEBUG_WITHDRAW,
        )
        EventManager.flush()
        return cash + amount

    @synchronized
    def debug_set_cash(self, player: PlayerDTO, amount: Decimal) -> Decimal:
        """Leva o caixa do jogador a `amount` gravando a diferença como depósito ou saque; devolve a diferença."""
        if amount < 0:
            raise UnprocessableEntityError("O caixa não pode ficar negativo.")
        difference = amount - self._engine.get_cash(player.client_id)
        if difference != 0:
            self._engine.add_cash(
                player.client_id,
                difference,
                CashflowEventType.DEBUG_DEPOSIT
                if difference > 0
                else CashflowEventType.DEBUG_WITHDRAW,
            )
            EventManager.flush()
        return difference

    @synchronized
    def debug_give_stock(
        self, player: PlayerDTO, ticker: str, quantity: Decimal
    ) -> Decimal:
        """Põe `quantity` do ativo na carteira do jogador pelo preço de fechamento do dia, sem debitar o caixa; devolve esse preço."""
        self._ensure_listed(ticker)
        if quantity <= 0:
            raise UnprocessableEntityError("A quantidade deve ser maior que zero.")
        self._engine.check_quantity(ticker, quantity)
        if self._engine.leverage.short_size(player.client_id, ticker) > 0:
            raise ConflictError(
                f"{player.nickname} tem uma venda a descoberto em {ticker}: "
                "recompre as ações antes de receber outras."
            )
        last = self._engine.matching_engine.market_data.get_last(ticker)
        if last is None:
            raise ConflictError(f"O ativo {ticker} ainda não tem preço hoje.")
        price = to_decimal(last.close)
        self._engine.broker.receive_position(player.client_id, ticker, quantity, price)
        EventManager.flush()
        return price

    @synchronized
    def debug_titles(self, client_id: UUID | None) -> dict[str, FixedIncomeAssetDTO]:
        """Os títulos de renda fixa em oferta, pelo código curto (8 primeiros caracteres do id); com `client_id`, também o CDB da casa dele."""
        market = self._engine.fixed_income_market
        offered = market.get_available_assets()
        if client_id is not None:
            offered = [*offered, *market.get_house_assets(client_id)]
        return {str(asset.asset_uuid)[:8]: asset for asset in offered}

    def debug_tickers(self) -> list[str]:
        """Os códigos dos ativos da partida, em ordem alfabética."""
        return sorted(self._engine.stocks)

    def debug_life_events(self) -> list[LifeEventTypeDTO]:
        """Os tipos de imprevisto da partida; vazio quando ela não tem imprevistos."""
        return list(self.settings.life_events) if self._life is not None else []

    @synchronized
    def debug_give_title(
        self, player: PlayerDTO, code: str, value: Decimal
    ) -> FixedIncomeAssetDTO:
        """Aplica `value` no título de código `code` sem debitar o caixa; recusa título fora da oferta."""
        asset = self.debug_titles(player.client_id).get(code)
        if asset is None:
            raise NotFoundError(f"O título {code} não está em oferta.")
        self._engine.fixed_broker.grant(player.client_id, asset, value)
        EventManager.flush()
        self._fixed_income_feed.mark()
        return asset

    @synchronized
    def debug_give_event(self, player: PlayerDTO, key: str) -> Decimal:
        """Aplica ao jogador o imprevisto `key` como se tivesse sido sorteado; devolve o valor aplicado."""
        if self._life is None:
            raise ConflictError("Esta partida não tem imprevistos.")
        event = next((e for e in self.settings.life_events if e.key.value == key), None)
        if event is None:
            raise NotFoundError(f"O imprevisto {key} não existe nesta partida.")
        budget = self._life_budget(self._life, player.id)
        if (
            event.effect is LifeEventEffect.SKIP_NEXT_SALARY
            and budget.income_loss() is None
        ):
            raise ConflictError(
                f"{player.nickname} não sente a demissão: a profissão, o cargo ou a "
                "bolsa dele não perde renda com ela."
            )
        if event.effect is LifeEventEffect.SKIP_NEXT_SALARY:
            self._record_forced_layoff(player.id)
        amount = self._apply_life_event(event, player, budget)
        EventManager.flush()
        return amount

    def _record_forced_layoff(self, player_id: int) -> None:
        """Grava o dia de hoje como demissão do jogador: o salário do mês seguinte e o resumo da vida a contam como uma sorteada."""
        day = self._current_date
        known = self._forced_layoffs_of(player_id)
        repository.player.add_forced_layoff(self.settings.id, player_id, day)
        self._forced_layoffs = {
            **(self._forced_layoffs or {}),
            player_id: (*known, day),
        }

    @synchronized
    def debug_pass_exam(self, player: PlayerDTO) -> None:
        """Garante a aprovação da inscrição aberta do Administrador no concurso; o resultado sai na data de sempre."""
        state = self._state_of(player.id, AdministratorState)
        if state is None:
            raise ConflictError(f"{player.nickname} não é Administrador.")
        if not state.studying:
            raise ConflictError(
                f"{player.nickname} não tem inscrição aberta no concurso."
            )
        self._profession_book.save_state(
            player.id, state.model_copy(update={"exam_approved": True})
        )

    @synchronized
    def debug_unlock_achievement(
        self, player: PlayerDTO, achievement: Achievement
    ) -> bool:
        """
        Desbloqueia a conquista para o jogador e avisa só ele, pelo mesmo evento do jogo;
        falso quando ele já a tinha, e nesse caso nada é avisado.
        """
        if player.user_id is None:
            raise ConflictError(f"{player.nickname} é um bot e não tem conta.")
        if not self._achievements.unlock(
            player.user_id, achievement, self._current_date
        ):
            return False
        notify(
            "achievement_unlocked",
            unlocked_event([achievement]).to_json(),
            to=player.client_id,
        )
        return True

    @synchronized
    def debug_reset_achievements(
        self, user_id: int, achievement: Achievement | None = None
    ) -> None:
        """Apaga as conquistas do jogador, todas ou só uma, para elas saírem de novo nesta partida."""
        self._achievements.reset(user_id, achievement)

    @synchronized
    def debug_unban_fund(self, player: PlayerDTO) -> None:
        """Encerra a quarentena de 6 meses de quem perdeu a gestora, o banco ou a empresa."""
        books = [
            book
            for book in (self._funds, self._banks, self._companies)
            if book is not None
        ]
        if not books:
            raise ConflictError("Esta partida não usa gestoras, bancos nem empresas.")
        if all(
            book.market.founding.blocked_until(player.id, self._engine.current_date)
            is None
            for book in books
        ):
            raise ConflictError(
                f"{player.nickname} não está em quarentena para fundar."
            )
        repository.player.lift_founding_ban(
            self.settings.id, player.id, self._current_date
        )
        self._my_ventures.forget_bans()
        self._my_ventures_feed.mark()

    @synchronized
    def debug_join_party(self, player: PlayerDTO, abbr: str) -> None:
        """Filia o jogador ao partido da sigla, já valendo para a eleição em curso."""
        if player.kind == PlayerKind.BOT:
            raise ConflictError("Bot não se filia.")
        self._ensure_government().join_for_next_election(
            player, self._current_date, abbr
        )

    @synchronized
    def debug_assume_presidency(self, player: PlayerDTO) -> None:
        """O jogador assume a presidência hoje pelo partido dele, até a próxima posse do calendário."""
        self._ensure_government().assume_presidency(player, self._current_date)

    @synchronized
    def debug_start_impeachment(self) -> None:
        """Abre o pedido de impeachment do presidente em exercício."""
        self._ensure_government().open_impeachment(self._current_date)

    @synchronized
    def debug_set_selic(self, selic: Decimal) -> None:
        """A decisão do Copom: `selic` vale de amanhã até a próxima reunião."""
        self._ensure_government().force_selic(self._current_date, selic)

    @synchronized
    def debug_set_grade(self, ticker: str, grade: CreditGrade) -> list[str]:
        """Dá hoje a nota à empresa da ação; devolve as ações dela que mudaram."""
        self._ensure_listed(ticker)
        changed = self._ensure_debentures().force_grade(ticker, grade)
        if not changed:
            raise ConflictError(
                f"A ação {ticker} está sem nota de risco: só a de empresa brasileira, "
                "com ao menos 6 meses de preço, tem nota."
            )
        return changed

    @synchronized
    def debug_force_default(self, ticker: str) -> tuple[int, date]:
        """Marca o calote da empresa da ação para o próximo pregão; devolve quantos títulos entram e o dia."""
        self._ensure_listed(ticker)
        day = next_business_day(self._current_date)
        if day > self.settings.end_date:
            raise ConflictError("A partida está no último pregão.")
        titles = self._ensure_debentures().force_default(ticker, day)
        if not titles:
            raise ConflictError(
                f"A empresa de {ticker} não tem debênture em aberto nesta partida."
            )
        return titles, day

    def _ensure_listed(self, ticker: str) -> None:
        if ticker not in self._engine.stocks:
            raise NotFoundError(f"O ativo {ticker} não existe nesta partida.")

    def _ensure_debentures(self) -> DebentureBook:
        if self._debentures is None:
            raise ConflictError("Esta partida não tem debêntures.")
        return self._debentures

    def debug_party_abbrs(self) -> list[str]:
        """As siglas dos partidos de jogadores que aceitam filiação; vazio sem o Governo & Política."""
        return [] if self._government is None else self._government.joinable_abbrs()

    def _ensure_government(self) -> GovernmentBook:
        if self._government is None:
            raise ConflictError("Esta partida não usa a expansão Governo & Política.")
        return self._government

    def _margin_call_pending(
        self, client_id: UUID, fund: tuple[int, str] | None = None
    ) -> list[PendingDTO]:
        """As operações chamadas de uma conta; `fund` é o id e o ticker da gestora dona dela."""
        deadline = next_business_day(self._current_date)
        items: list[PendingDTO] = []
        for call in self._engine.leverage.calls(client_id):
            lado = (
                "vendida a descoberto"
                if call.side is LeveragedSide.SHORT
                else "comprada com margem"
            )
            quem = "a sua parte" if fund is None else "a parte da gestora"
            onde = "" if fund is None else f" da {fund[1]}"
            items.append(
                registry.pending(
                    PendingType.MARGIN_CALL,
                    f"{call.ticker} {lado}{onde}: {quem} caiu a {format_quantity(call.share * 100)}% · "
                    f"a operação fecha inteira na abertura do pregão de {deadline:%d/%m} se o preço não voltar",
                    # O ticker vem primeiro na referência: é por ele que a tela abre o ativo
                    ref=call.ticker if fund is None else f"{call.ticker}:{fund[0]}",
                    title=f"Chamada de margem na {call.ticker}{onde}",
                    fund_id=None if fund is None else fund[0],
                )
            )
        return items

    def _derivative_call_pending(
        self, client_id: UUID, fund: tuple[int, str] | None = None
    ) -> list[PendingDTO]:
        """As chamadas de garantia de opções e contratos futuros que o dinheiro da conta não cobre."""
        calls = self._engine.derivatives.calls(client_id)
        owed = sum((call.amount for call in calls), Decimal(0))
        if not calls or self._engine.coverable_cash(client_id) >= owed:
            return []
        items: list[PendingDTO] = []
        for call in calls:
            if call.contract is not None:
                name, subject = call.contract.label, call.contract.value
            else:
                name = f"{required(call.kind).label} de {call.ticker}"
                subject = required(call.ticker)
            onde = "" if fund is None else f" da {fund[1]}"
            items.append(
                registry.pending(
                    PendingType.DERIVATIVE_CALL,
                    f"{name} ({call.code}){onde}: faltam {format_money(call.amount)} de garantia · "
                    f"sem o dinheiro a posição fecha inteira na abertura do pregão de {call.deadline:%d/%m}",
                    ref=f"{subject}:{call.code}"
                    + ("" if fund is None else f":{fund[0]}"),
                    title=f"Chamada de garantia na {call.code}{onde}",
                    fund_id=None if fund is None else fund[0],
                )
            )
        return items

    @synchronized
    def get_pending(self, player: PlayerDTO) -> list[PendingDTO]:
        """O que pede ação do jogador agora: as graves primeiro, cada uma some quando a condição acaba."""
        client_id, today = player.client_id, self._current_date
        items = self._engine.credit_book.pending(client_id, today)
        if self._funds is not None:
            # O atraso de parcela da gestora vai ao gestor principal e aponta para a gestora
            for fund in self._funds.managed_by(player.id):
                items += self._engine.credit_book.pending(
                    fund.account.client_id,
                    today,
                    fund=(fund.terms.id, fund.ticker),
                )
        cash = self._engine.get_cash(client_id)
        if cash < 0:
            detail = format_money(cash)
            if self._life is not None:
                detail += (
                    f" · cheque especial a {_overdraft_rate(today) * 100:.1f}% ao mês"
                )
            items.append(registry.pending(PendingType.NEGATIVE_CASH, detail))
        items += self._margin_call_pending(client_id)
        items += self._derivative_call_pending(client_id)
        if self._funds is not None:
            # A chamada da carteira de uma gestora vai a cada um que a opera
            for fund in self._funds.funds():
                if client_id in self._engine.audience(fund.account.client_id)[0]:
                    owner = (fund.terms.id, fund.ticker)
                    items += self._margin_call_pending(
                        fund.account.client_id, fund=owner
                    )
                    items += self._derivative_call_pending(
                        fund.account.client_id, fund=owner
                    )
        items += self._strategies.pending(player)
        items += self._share_assembly_pending(player)
        items += self._supply_proposal_pending(player)
        if self._funds is not None:
            items += [
                registry.pending(
                    PendingType.FUND_ASSEMBLY_INVITE,
                    f"{convener} convoca a assembleia da {fund.ticker} e indica você para a gestão · responda até {invite.ends_on:%d/%m}",
                    ref=str(fund.terms.id),
                    title=f"Convite para gerir a {fund.ticker}",
                    fund_id=fund.terms.id,
                )
                for fund, invite, convener in self._funds.invites_for(player)
            ]
            items += [
                registry.pending(
                    PendingType.FUND_ASSEMBLY_VOTE,
                    f"{_agenda_title(assembly)} na {fund.ticker} · vote até {assembly.ends_on:%d/%m}",
                    ref=str(assembly.id),
                    title=(
                        f"Votação na {fund.terms.name}: {self._funds.merge_title(assembly)}"
                        if assembly.agenda is FundAssemblyAgenda.MERGE
                        else f"Votação na {fund.ticker}"
                    ),
                    fund_id=fund.terms.id,
                )
                for fund, assembly in self._funds.open_votes_for(player)
            ]
            items += [
                registry.pending(
                    PendingType.COMANAGER_INVITE,
                    f"{manager} convida você a co-gerir a {fund.ticker} com {format_quantity(invite.future_share * 100)}% das taxas · responda até {last_day:%d/%m}",
                    ref=str(fund.terms.id),
                    title=f"Convite para co-gerir a {fund.ticker}",
                    fund_id=fund.terms.id,
                )
                for fund, invite, manager, last_day in self._funds.comanager_invites_for(
                    player
                )
            ]
            items += [
                registry.pending(
                    PendingType.DIRECTED_ISSUANCE_OFFER,
                    f"{manager} oferece {format_quantity(offer.quotas)} cotas novas da {fund.ticker} · responda até {last_day:%d/%m}",
                    ref=str(fund.terms.id),
                    title=f"Oferta de cotas da {fund.ticker}",
                    fund_id=fund.terms.id,
                )
                for fund, offer, manager, last_day in self._funds.directed_offers_for(
                    player
                )
            ]
            items += [
                registry.pending(
                    PendingType.FUND_DISTRIBUTION_SHORT_CASH,
                    f"O caixa tem {format_money(plan.cash)} e o rendimento projetado é {format_money(plan.projected)} · o pagamento de {plan.pay_on:%d/%m} sai só até o caixa",
                    ref=str(fund.terms.id),
                    title=f"Caixa curto para o rendimento da {fund.ticker}",
                )
                for fund, plan in self._funds.short_cash_plans(player)
            ]
        if self._government is not None:
            items += self._government.pending(player, today)
        return registry.sort_pending(items)

    def _credit_account(
        self, player: PlayerDTO, acting: UUID
    ) -> tuple[UUID, Fund | None]:
        """A conta do crédito e, na conta de gestora, a gestora: o crédito é da conta pessoal ou da gestora do gestor principal."""
        if acting == player.client_id:
            return acting, None
        government = self._government
        if government is not None and acting == government.sovereign_fund().client_id:
            raise ForbiddenError(
                "O Fundo Soberano não toma crédito.", code="credit_sovereign_fund"
            )
        self._ensure_not_eliminated(player)
        fund = self._funds.of_client(acting) if self._funds is not None else None
        if fund is None or fund.terms.manager_player_id != player.id:
            raise ForbiddenError(
                "Só o gestor principal toma crédito pela gestora.",
                code="credit_comanager",
            )
        return acting, fund

    @synchronized
    def get_credit(self, player: PlayerDTO, acting: UUID) -> CreditOverviewDTO:
        account, _ = self._credit_account(player, acting)
        return build_overview(self._engine.credit_book, account, self._current_date)

    @synchronized
    def quote_loan(
        self,
        player: PlayerDTO,
        acting: UUID,
        amount: Decimal,
        term_months: int,
        bank_id: int | None = None,
    ) -> LoanQuoteDTO:
        account, fund = self._credit_account(player, acting)
        if fund is not None:
            self._ensure_fund_borrows(fund)
        offers = (
            self._banks.lending.offers(account, self._current_date, amount, term_months)
            if self._banks is not None
            and amount > 0
            and MIN_TERM_MONTHS <= term_months <= MAX_TERM_MONTHS
            else []
        )
        return build_loan_quote(
            self._engine.credit_book,
            account,
            self._current_date,
            amount,
            term_months,
            fund.account.quotas if fund is not None else None,
            offers,
            bank_id,
        )

    @synchronized
    def preview_prepayment(
        self, player: PlayerDTO, acting: UUID, loan_id: UUID, amount: Decimal
    ) -> PrepaymentPreviewDTO:
        account, _ = self._credit_account(player, acting)
        return build_prepayment_preview(
            self._engine.credit_book, account, loan_id, self._current_date, amount
        )

    @synchronized
    def contract_loan(
        self,
        player: PlayerDTO,
        acting: UUID,
        amount: Decimal,
        term_months: int,
        bank_id: int | None = None,
    ) -> None:
        account, fund = self._credit_account(player, acting)
        if fund is not None:
            self._ensure_fund_borrows(fund)
            self._ensure_fund_active(fund)
        try:
            if bank_id is None:
                self._engine.credit_book.contract(account, amount, term_months)
            else:
                self._ensure_banks().lending.lend(account, bank_id, amount, term_months)
            if fund is not None:
                # A taxa a pagar sai do dinheiro novo logo na contratação
                self._ensure_funds().settle_payable(fund)
                self._notify_funds_update()
        finally:
            EventManager.flush()

    @synchronized
    def prepay_loan(
        self,
        player: PlayerDTO,
        acting: UUID,
        loan_id: UUID,
        amount: Decimal,
        mode: PrepaymentMode,
    ) -> None:
        account, fund = self._credit_account(player, acting)
        try:
            self._engine.credit_book.prepay(account, loan_id, amount, mode)
            self._after_fund_credit(fund)
        finally:
            EventManager.flush()

    @synchronized
    def payoff_loan(self, player: PlayerDTO, acting: UUID, loan_id: UUID) -> None:
        account, fund = self._credit_account(player, acting)
        try:
            self._engine.credit_book.payoff(account, loan_id)
            self._after_fund_credit(fund)
        finally:
            EventManager.flush()

    def _payroll_salary(self, player: PlayerDTO, acting: UUID) -> Decimal:
        """O salário líquido do mês de quem pode tomar o consignado: o Servidor, na conta pessoal e na partida com profissões."""
        if acting != player.client_id:
            raise ConflictError("O consignado é da conta pessoal, não da gestora.")
        if (
            self._life is None
            or not self.settings.uses_professions
            or self._profession_of(player.id) is not Profession.PUBLIC_SERVANT
        ):
            raise ConflictError("O consignado é exclusivo do Servidor Público.")
        budget = self._life_budget(self._life, player.id)
        return budget.net_salary_on(self._current_date)

    @synchronized
    def quote_payroll(
        self, player: PlayerDTO, acting: UUID, amount: Decimal, term_months: int
    ) -> PayrollQuoteDTO:
        net_salary = self._payroll_salary(player, acting)
        return build_payroll_quote(
            self._engine.credit_book,
            player.client_id,
            self._current_date,
            amount,
            term_months,
            net_salary,
        )

    @synchronized
    def contract_payroll(
        self, player: PlayerDTO, acting: UUID, amount: Decimal, term_months: int
    ) -> PayrollLoanDTO:
        net_salary = self._payroll_salary(player, acting)
        try:
            loan = self._engine.credit_book.contract_payroll(
                player.client_id, amount, term_months, net_salary
            )
            return build_payroll_loan(loan, self._current_date)
        finally:
            EventManager.flush()

    @synchronized
    def pay_overdue(self, player: PlayerDTO, acting: UUID, loan_id: UUID) -> None:
        account, fund = self._credit_account(player, acting)
        try:
            self._engine.credit_book.pay_overdue(account, loan_id)
            self._after_fund_credit(fund)
        finally:
            EventManager.flush()

    def _ensure_fund_borrows(self, fund: Fund) -> None:
        """A gestora toma empréstimo depois da oferta pública, quando já está listada."""
        if not fund.listed:
            raise ConflictError(
                "A gestora toma empréstimo depois da oferta pública, quando já está listada."
            )

    def _after_fund_credit(self, fund: Fund | None) -> None:
        """O pagamento de empréstimo mexe no caixa da gestora: as páginas dela se atualizam."""
        if fund is not None:
            self._notify_funds_update()

    @synchronized
    def get_fixed_offers(self, client_id: UUID) -> list[FixedIncomeListingDTO]:
        """A renda fixa da conta numa lista só: o catálogo público, o CDB da casa do Bancário,
        os títulos dos bancos da sala, as debêntures à venda e o que a conta tem fora disso.
        O Tesouro tem a tela dele."""
        market = self._engine.fixed_income_market
        today = self._current_date
        quotes = self._engine.fixed_quotes()
        positions = self.get_fixed_positions(client_id)
        assets = {
            asset.asset_uuid: asset
            for asset in (
                *self.get_fixed_assets(),
                *market.get_house_assets(client_id),
                *self.get_bank_assets(),
                *(
                    issuance.asset
                    for issuance in (
                        [] if self._debentures is None else self._debentures.offers()
                    )
                ),
                *(position.asset for position in positions.values()),
            )
            if asset.investment_type is not FixedIncomeType.TESOURO_DIRETO
        }
        return [
            FixedIncomeListingDTO(
                **self.offer_of(asset).model_dump(),
                held_value=None
                if (position := positions.get(uuid)) is None
                else position.market_value(today, quotes).quantize(
                    CENT, ROUND_HALF_EVEN
                ),
            )
            for uuid, asset in assets.items()
        ]

    @synchronized
    def get_bank_assets(self) -> list[FixedIncomeAssetDTO]:
        return [] if self._banks is None else self._banks.offered_assets()

    @synchronized
    def get_debenture_assets(self) -> list[FixedIncomeAssetDTO]:
        """Os títulos de todas as emissões, à venda ou encerradas."""
        return [] if self._debentures is None else self._debentures.assets()

    @synchronized
    def get_fixed_offer(
        self, client_id: UUID, asset_uuid: str
    ) -> FixedIncomeOfferDTO | None:
        asset = self.get_fixed_asset(client_id, asset_uuid)
        if not asset:
            return None
        return self.offer_of(asset)

    @synchronized
    def offer_of(self, asset: FixedIncomeAssetDTO) -> FixedIncomeOfferDTO:
        dto = apply_offer_assistance(
            offer(
                asset,
                self._current_date,
                self._tax_policy(),
                self._engine.dollar_today(),
            ),
            self.settings,
        )
        market = self._engine.fixed_income_market
        uuid = str(asset.asset_uuid)
        bank = self._banks.offer_terms(asset) if self._banks else None
        # O selo da profissão marca o CDB da casa, que o jogador só recebe pela profissão dele
        update: dict[str, object] = {
            "profession_offer": market.is_house_asset(uuid),
            "bank_id": bank[0] if bank else None,
            "available": bank[1] if bank else None,
            "fgc_covered": asset.investment_type
            in (FixedIncomeType.CDB, FixedIncomeType.LCI, FixedIncomeType.LCA),
        }
        book = self._debentures
        issuance = None if book is None else book.find(asset.asset_uuid)
        if book is not None and issuance is not None:
            update |= {
                "in_catalog": book.on_offer(issuance),
                "available": book.available(issuance).quantize(CENT, ROUND_HALF_EVEN),
                "credit_grade": book.current_grade(issuance),
                "ticker": book.issuer_of_title(issuance).ticker,
                "min_amount": DEBENTURE_MIN_AMOUNT,
                "defaulted_on": issuance.defaulted_on,
            }
        elif self._banks is not None and bank is not None:
            update["in_catalog"] = self._banks.on_offer(asset)
        else:
            left = (
                asset.offered_until is not None
                and self._current_date > asset.offered_until
            )
            update["in_catalog"] = market.in_catalog(uuid) and not left
        return dto.model_copy(update=update)

    @synchronized
    def get_house_offers(self) -> list[tuple[UUID, FixedIncomeOfferDTO]]:
        """Cada CDB da casa do mês com o cliente que o recebeu, para o aviso ir só a ele."""
        return [
            (owner, self.offer_of(asset))
            for owner, asset in self._engine.fixed_income_market.house_catalog()
        ]

    @synchronized
    def quote_fixed_income(
        self, client_id: UUID, asset: FixedIncomeAssetDTO, amount: Decimal
    ) -> FixedIncomeQuoteDTO:
        if self._current_date >= asset.maturity_date:
            raise ConflictError("Esse título já venceu. Escolha uma oferta atual.")
        cash = self.get_cash(client_id)
        applied = self._applied(client_id, asset)
        max_amount = cash
        if asset.player_cap is not None:
            max_amount = min(cash, max(asset.player_cap - applied, Decimal(0)))
        if asset.offered_until is not None and self._current_date > asset.offered_until:
            max_amount = Decimal(0)
        bank = self._banks.offer_terms(asset) if self._banks else None
        if bank is not None:
            max_amount = min(max_amount, bank[1])
        return build_quote(
            project(asset, amount, self._current_date, self._tax_policy()),
            self.settings,
            cash_before=cash,
            cash_after=cash - amount,
            max_amount=max_amount,
            cap_used=None if asset.player_cap is None else applied,
            income_tax_brackets=income_tax_brackets(self._tax_policy()),
            bank_guarantee=self._banks.guarantee(client_id, asset, amount)
            if self._banks
            else None,
        )

    def _applied(self, client_id: UUID, asset: FixedIncomeAssetDTO) -> Decimal:
        """Capital que `client_id` mantém aplicado no título; zero sem posição."""
        position = self.get_fixed_positions(client_id).get(asset.asset_uuid)
        return position.total_applied if position else Decimal(0)

    def _held_value(self, client_id: UUID, asset: FixedIncomeAssetDTO) -> Decimal:
        """O que a posição de `client_id` no título vale hoje; zero sem posição."""
        position = self.get_fixed_positions(client_id).get(asset.asset_uuid)
        return (
            position.reais_value(self._engine.fixed_quotes())
            if position
            else Decimal(0)
        )

    @synchronized
    def quote_fixed_redemption(
        self, client_id: UUID, asset: FixedIncomeAssetDTO, amount: Decimal | None
    ) -> FixedIncomeRedemptionQuoteDTO:
        if not asset.daily_liquidity:
            raise ConflictError(f"{asset.name} só é resgatado no vencimento")
        position = self.get_fixed_positions(client_id).get(asset.asset_uuid)
        if position is None:
            raise NotFoundError(f"Você não tem posição em {asset.name}")

        today = self._current_date
        policy = self._tax_policy()
        quotes = self._engine.fixed_quotes()
        maximum = position.breakdown(today, None, policy, quotes).net
        available = min(maximum, self._engine.fixed_broker.unblocked_room(client_id))
        wanted = available if amount is None else amount
        redemption = (
            position.breakdown(today, wanted, policy, quotes)
            if 0 < wanted <= available
            else None
        )
        cash = self.get_cash(client_id)
        first = position.first_applied_date
        days_held = (today - first).days
        drop = next_tax_drop(asset.investment_type, first, today, policy)
        return FixedIncomeRedemptionQuoteDTO(
            amount=wanted,
            max_amount=maximum,
            available_amount=available,
            position_value=position.reais_value(quotes),
            total_applied=position.total_applied,
            first_applied_date=first,
            days_held=days_held,
            gross_amount=redemption and redemption.gross,
            yield_amount=redemption and redemption.yield_amount,
            iof_rate=iof_rate(asset.investment_type, days_held),
            iof=redemption and redemption.iof,
            income_tax_rate=income_tax_rate(asset.investment_type, days_held, policy),
            income_tax=redemption and redemption.income_tax,
            net_amount=redemption and redemption.net,
            cash_before=cash,
            cash_after=redemption and cash + redemption.net,
            remaining=redemption and redemption.remaining,
            full=redemption is not None and redemption.full,
            next_tax_drop=drop and NextTaxDropDTO(on=drop.on, rate=drop.rate),
            iof_free_date=iof_free_date(asset.investment_type, first, today),
        )

    @synchronized
    def get_treasury(self) -> TreasuryCatalogDTO:
        thermometer = (
            treasury_panel.build_thermometer(
                self._government.budget(), self._current_date
            )
            if self._government is not None
            else None
        )
        return treasury_panel.build_catalog(
            self.settings.start_date,
            self._current_date,
            self.get_fixed_assets(),
            thermometer,
            self.settings.show_equivalent_rate,
        )

    @synchronized
    def get_treasury_history(self) -> list[TreasuryHistoryPointDTO]:
        budget = self._government.budget() if self._government is not None else None
        points = treasury.history(
            self.settings.start_date,
            self._current_date,
            self._engine.risk_premium_on,
            None if budget is None else budget.debt_on,
        )
        return treasury_panel.build_history(points, self.settings.show_equivalent_rate)

    @synchronized
    def get_treasury_positions(self, client_id: UUID) -> list[TreasuryPositionDTO]:
        quotes = self._engine.fixed_quotes()
        return [
            treasury_panel.build_position(position, self._current_date, quotes)
            for position in self.get_fixed_positions(client_id).values()
            if position.asset.investment_type is FixedIncomeType.TESOURO_DIRETO
        ]

    def _treasury_position(
        self, client_id: UUID, asset_uuid: UUID
    ) -> FixedIncomePosition:
        position = self.get_fixed_positions(client_id).get(asset_uuid)
        if (
            position is None
            or position.asset.investment_type is not FixedIncomeType.TESOURO_DIRETO
        ):
            raise NotFoundError("Você não tem posição neste título do Tesouro")
        return position

    @synchronized
    def quote_treasury_sale(
        self, client_id: UUID, asset_uuid: UUID, gross: Decimal | None
    ) -> TreasurySaleQuoteDTO:
        return treasury_panel.build_sale_quote(
            self._treasury_position(client_id, asset_uuid),
            gross,
            self.get_cash(client_id),
            self._current_date,
            self._engine.fixed_quotes(),
            self._tax_policy(),
        )

    @synchronized
    def sell_treasury(
        self, client_id: UUID, asset_uuid: UUID, gross: Decimal | None
    ) -> None:
        self._ensure_can_operate(client_id)
        self._ensure_not_sovereign(client_id)
        asset = self._treasury_position(client_id, asset_uuid).asset
        self._engine.fixed_broker.sell_treasury(client_id, asset, gross)
        EventManager.flush()

    def _debenture_holders(self) -> list[UUID]:
        """As contas da sala que podem ter uma debênture na carteira."""
        funds = self._funds.client_ids if self._funds is not None else []
        return [player.client_id for player in self._participants()] + funds

    def _debenture_issuance(
        self, asset_uuid: UUID
    ) -> tuple[DebentureBook, DebentureIssuanceDTO]:
        book = self._debentures
        issuance = None if book is None else book.find(asset_uuid)
        if book is None or issuance is None:
            raise NotFoundError("Debênture não encontrada")
        return book, issuance

    def _debenture_position(
        self, client_id: UUID, asset_uuid: UUID
    ) -> FixedIncomePosition:
        self._debenture_issuance(asset_uuid)
        position = self.get_fixed_positions(client_id).get(asset_uuid)
        if position is None:
            raise NotFoundError("Você não tem posição nesta debênture")
        return position

    @synchronized
    def get_debentures(self, client_id: UUID) -> DebentureMarketDTO:
        book = self._debentures
        if book is None:
            return DebentureMarketDTO(offers=[], holdings=[], claims=[])
        today = self._current_date
        policy = self._tax_policy()
        quotes = self._engine.fixed_quotes()
        return DebentureMarketDTO(
            offers=[
                debenture_panel.build_offer(
                    issuance,
                    book.issuer_of_title(issuance),
                    today,
                    policy,
                    show_equivalent_rate=self.settings.show_equivalent_rate,
                )
                for issuance in book.offers()
            ],
            holdings=[
                debenture_panel.build_holding(
                    issuance,
                    book.issuer_of_title(issuance),
                    book.current_grade(issuance),
                    position,
                    today,
                    quotes,
                    policy,
                )
                for asset_uuid, position in self.get_fixed_positions(client_id).items()
                if (issuance := book.find(asset_uuid)) is not None
            ],
            claims=book.claims_of(client_id),
        )

    @synchronized
    def sell_debenture_claim(self, client_id: UUID, claim_id: int) -> None:
        """Aceita a oferta à vista pelo crédito de um calote."""
        self._ensure_can_operate(client_id)
        self._ensure_not_sovereign(client_id)
        book = self._debentures
        if book is None:
            raise NotFoundError("Crédito não encontrado")
        with unit_of_work():
            book.sell_claim(client_id, claim_id)
            EventManager.flush()

    @synchronized
    def get_stock_grade(self, ticker: str) -> StockGradeDTO:
        stock = self._engine.stocks.get(ticker)
        if stock is None:
            raise NotFoundError(f"Ativo {ticker} não encontrado")
        book = self._debentures
        record = None if book is None else book.current_record(stock.id)
        history = [] if book is None else book.grade_history(stock.id)
        return StockGradeDTO(
            ticker=ticker,
            can_issue=can_issue(stock),
            grade=record.grade if record else None,
            volatility=record.volatility if record else None,
            drawdown=record.drawdown if record else None,
            history=[
                StockGradeMonthDTO(month=month.month, grade=month.grade)
                for month in history
            ],
        )

    @synchronized
    def quote_debenture(self, asset_uuid: UUID, amount: Decimal) -> DebentureQuoteDTO:
        if not self.settings.show_maturity_projection:
            raise ConflictError(
                "A projeção no vencimento está desligada nesta partida."
            )
        book, issuance = self._debenture_issuance(asset_uuid)
        if issuance not in book.offers():
            raise ConflictError(
                "Essa debênture saiu da venda. Escolha uma oferta atual."
            )
        return debenture_panel.build_quote(
            issuance.asset, amount, self._current_date, self._tax_policy()
        )

    @synchronized
    def buy_debenture(self, client_id: UUID, asset_uuid: UUID, amount: Decimal) -> None:
        asset = self._debenture_issuance(asset_uuid)[1].asset
        self._ensure_can_operate(client_id)
        self._buy_fixed_income(client_id, asset, amount)

    @synchronized
    def preview_debenture_sale(
        self, client_id: UUID, asset_uuid: UUID, amount: Decimal | None
    ) -> DebentureSalePreviewDTO:
        return debenture_panel.build_sale_preview(
            self._debenture_position(client_id, asset_uuid),
            amount,
            self._current_date,
            self._engine.fixed_quotes(),
            self._tax_policy(),
        )

    @synchronized
    def sell_debenture(
        self, client_id: UUID, asset_uuid: UUID, amount: Decimal | None
    ) -> None:
        self._ensure_can_operate(client_id)
        self._ensure_not_sovereign(client_id)
        asset = self._debenture_position(client_id, asset_uuid).asset
        self._engine.fixed_broker.sell_debenture(client_id, asset, amount)
        EventManager.flush()
        self._debenture_feed.mark()

    @synchronized
    def get_patrimonial_history(
        self, client_id: UUID
    ) -> list[PortfolioHistoryPointDTO]:
        player_id = UserManager.get_player_id(client_id)
        return [
            self._history_point(point, player_id)
            for point in repository.portfolio.get_patrimonial_history(
                self.settings.id, player_id
            )
        ]

    def _nominal_growth(self, day: date) -> Decimal:
        """O PIB em 4 trimestres mais o IPCA em 12 meses, em fração ao ano: o ritmo em que o
        dinheiro de fora da sala cresce."""
        return self._macro.latest(day).growth + annual_index_rate(
            IndicatorSeries.IPCA, day
        )

    def _tops_bank_ranking(self, player_id: int) -> bool:
        return self._banks is not None and self._banks.tops_ranking(player_id)

    def _passed_stress_test(self, player_id: int) -> bool:
        return self._banks is not None and self._banks.passed_stress_test(
            player_id, self._macro.months_until(self._current_date)
        )

    def _company_facts(self, player_id: int) -> CompanyFacts:
        """O que o jogador fez com as empresas que comanda, contado desde que assumiu cada uma."""
        book = self._companies
        if book is None:
            return NO_COMPANY_FACTS
        records = []
        for terms in book.everyone:
            since = terms.manager_since
            if terms.manager_player_id != player_id or since is None:
                continue
            records.append(
                CompanyRecord(
                    terms.id,
                    terms.sector,
                    founded=since == terms.state.founded_on,
                    months=[m for m in book.months(terms.id) if m.closed_on > since],
                    sector_shares=book.sector_shares(terms.sector),
                    # O vencimento que caiu com o jogador no comando
                    debentures=[
                        OwnDebenture(
                            issuance.asset.maturity_date, paid_on, issuance.defaulted_on
                        )
                        for issuance, paid_on in book.debt.sold_issuances(terms.id)
                        if paid_on is None or paid_on >= since
                    ],
                )
            )
        return company_facts(
            records, recession_months(self._macro.months_until(self._current_date))
        )

    def _invested_by_player(self) -> dict[int, Decimal]:
        """O aportado de cada pessoa e bot da partida: o capital inicial mais o que recebeu depois."""
        return {
            player.id: self._portfolio_starting_cash(player.id)
            + self._engine.contributed(player.client_id)
            for player in self._participants()
        }

    def _portfolio_starting_cash(self, player_id: int) -> Decimal:
        """O capital inicial do jogador, lido da carteira dele uma vez."""
        if player_id not in self._portfolio_cash:
            self._portfolio_cash.update(repository.player.starting_cash([player_id]))
        return self._portfolio_cash[player_id]

    def _history_point(
        self, point: PatrimonialHistoryDTO, player_id: int
    ) -> PortfolioHistoryPointDTO:
        return PortfolioHistoryPointDTO(
            **point.model_dump(),
            total_provided=self._portfolio_starting_cash(player_id)
            + point.total_contribution,
        )

    @synchronized
    def next_tick(self):
        # As operações feitas entre os pregões gravam antes, na transação delas
        EventManager.flush()
        # O pregão grava numa transação só, com os eventos do fim do dia dentro: uma
        # falha no meio não deixa o dia pela metade, e a retomada o refaz inteiro
        try:
            with unit_of_work():
                self._simulate_day()
                EventManager.flush()
        except Exception:
            EventManager.discard()
            raise

    def _simulate_day(self) -> None:
        # O dia em que alguém chegou à meta foi processado inteiro; a partida acaba no seguinte
        if self._goal_reached:
            logger.info("Meta alcançada")
            raise StopIteration()
        # O dia da última eliminação foi processado inteiro; a partida acaba no seguinte
        if self._last_standing:
            logger.info("Restou um jogador ativo")
            raise StopIteration()

        # Avança para o próximo dia útil; passou do fim, a simulação terminou
        previous_date = self._current_date
        if self._current_date <= self.settings.end_date:
            self._current_date = next_business_day(self._current_date)
        if self._current_date > self.settings.end_date:
            logger.info("Fim da simulação")
            raise StopIteration()
        # O efeito do governo nas séries chega até hoje antes de o mês que fechou ontem
        # refazer os dias dele, e os dois valem nas séries e nos preços de hoje
        self._advance_economy(self._current_date)
        self._close_months(self._current_date)

        with metrics.measure("engine", ENGINE_PRICES):
            self._price_impact.refresh(self._current_date)

            # O matching pode executar ordens antigas durante a atualização do book.
            # Elas já pertencem ao dia novo, assim como os juros e as consultas.
            self._engine.current_date = self._current_date
            # Obtém os dados do dia atual e atualiza o buffer
            stocks = self.get_stocks()

            # Só quem estava na sala ao iniciar participa: é quem tem depósito e cor
            players = self._participants()

            # As operações chamadas ao fechamento de ontem, na unidade em que ele as mediu
            called = self._called_operations(self._leverage_accounts(players))

            # Desdobramentos e dividendos entram na abertura, antes de o book executar
            # qualquer ordem do dia: a posição e as ordens já valem na unidade nova
            corporate_actions = self._engine.apply_corporate_events(
                self._engine.corporate_events(
                    self._engine.event_log.between(previous_date, self._current_date)
                ),
                stocks,
                [player.client_id for player in players]
                + (self._funds.client_ids if self._funds is not None else []),
            )
            # A chamada de ontem corta com o preço de abertura de hoje, depois de os
            # candles entrarem e antes de o book executar a primeira ordem
            margin_cuts: dict[UUID, list[MarginCutLineDTO]] = {}

            def cut_margin_calls() -> None:
                margin_cuts.update(
                    self._enforce_margin_calls(
                        called, {c.ticker: to_decimal(c.open) for c in stocks}
                    )
                )
                self._engine.derivatives.cut_calls(self._leverage_accounts(players))

            self._engine.update_market_data(stocks, cut_margin_calls)

        # Juros da renda fixa e, em seguida, as estratégias ligadas operam o dia
        with metrics.measure("engine", ENGINE_FIXED_INCOME):
            self._engine.next(self._current_date)
            # A devolução vence antes do encargo do dia: a taxa do empréstimo não cobre o pregão da volta
            self._engine.broker.return_due_shares(
                player.client_id for player in players
            )
            self._engine.leverage.charge_day(self._leverage_accounts(players))
        # As notas e as emissões do mês saem antes de qualquer jogador ou bot operar
        if self._debentures is not None:
            with metrics.measure("engine", ENGINE_DEBENTURES):
                self._debentures.on_open(self._current_date)
        # O PL e as ordens do formador e da oferta valem antes de qualquer jogador ou bot operar
        if self._funds is not None:
            with metrics.measure("engine", ENGINE_FUNDS):
                self._funds.on_open(self._current_date)
        if self._banks is not None:
            with metrics.measure("engine", ENGINE_BANKS):
                self._banks.on_open(self._current_date)
        if self._companies is not None:
            with metrics.measure("engine", ENGINE_COMPANIES):
                self._companies.on_open(self._current_date)
        if self._government is not None:
            with metrics.measure("engine", ENGINE_GOVERNMENT):
                self._government.open_state_market(self._current_date)
        with metrics.measure("engine", ENGINE_BOTS):
            self._strategies.run(players, self._current_date)
        month_changed = self._has_month_changed()

        # O aporte (ou o salário, a despesa e o imprevisto) e o DARF que vence hoje
        # entram nos eventos antes do flush, para o snapshot do dia já contá-los; o
        # juro do cheque especial vem por último, sobre o caixa que sobrou do dia
        with metrics.measure("engine", ENGINE_CONTRIBUTION):
            if self._life is not None:
                self._live(self._life, players, month_changed)
            elif month_changed:
                self._apply_monthly_contributions(players)
            self._settle_credit(players, month_changed)
            # Vencimentos, acerto dos contratos futuros e garantia, ao preço de fechamento
            self._engine.derivatives.close_day(self._leverage_accounts(players))
        # O banqueiro bot decide com o salário e o aporte do mês já no caixa. A virada dele
        # fica entre dois pregões da partida: a primeira é a do segundo mês
        if (
            self._banks is not None
            and month_changed
            and previous_date >= self.settings.start_date
        ):
            with metrics.measure("engine", ENGINE_BANKS):
                self._run_bot_bankers(self._banks)
        # O empresário bot funda na mesma virada; as decisões dele saem no fechamento do mês
        if (
            self._companies is not None
            and month_changed
            and previous_date >= self.settings.start_date
        ):
            with metrics.measure("engine", ENGINE_COMPANIES):
                self._run_bot_founders(self._companies)
        if self._government is not None:
            with metrics.measure("engine", ENGINE_GOVERNMENT):
                reason = self._government.on_tick(
                    players, self._current_date, month_changed
                )
            if reason:
                self._pause_for_result(reason)
        if self._funds is not None and month_changed:
            with metrics.measure("engine", ENGINE_FUNDS):
                self._funds.on_month(self._current_date)
        with metrics.measure("engine", ENGINE_TAXES):
            self._collect_income_tax(players)
            if self._life is not None:
                self._charge_overdraft(players)
                self._run_welfare_savings(players)
                self._run_house_report(players, stocks)
            EventManager.flush()
        # A parte que fechou abaixo de 30% avisa o jogador e vira pendência até o próximo pregão
        self._announce_statement_news()
        self._announce_margin_calls(players, margin_cuts)
        with metrics.measure("engine", ENGINE_NEWS):
            self._publish_newsroom(stocks)

        # A vela das cotas fecha antes do snapshot: o preço de ranking do dia já vale nele
        fund_candles: list[CandleDTO] = []
        if self._funds is not None:
            with metrics.measure("engine", ENGINE_FUNDS):
                fund_candles = self._funds.on_close(self._current_date)
            self._advance_eliminations(players)
        bank_candles: list[CandleDTO] = []
        if self._banks is not None:
            with metrics.measure("engine", ENGINE_BANKS):
                bank_candles = self._banks.on_close(self._current_date)
        company_candles: list[CandleDTO] = []
        if self._companies is not None:
            with metrics.measure("engine", ENGINE_COMPANIES):
                company_candles = self._companies.on_close(self._current_date)
        share_candles = [*bank_candles, *company_candles]
        created_candles = [*fund_candles, *share_candles]
        if self._government is not None:
            with metrics.measure("engine", ENGINE_GOVERNMENT):
                created_candles += self._government.close_state_market(
                    self._current_date
                )

        if self.backtest is not None:
            with metrics.measure("engine", ENGINE_BACKTEST_DAY):
                self._record_backtest_day(players, month_changed)
            return

        with metrics.measure("engine", ENGINE_SNAPSHOTS):
            snapshots = self._create_daily_snapshots(players, month_changed)

        # Emite notificações
        logger.debug(
            "Dia simulado: %s (%s ativos, %s jogadores)",
            self.get_current_date_formatted(),
            len(stocks),
            len(players),
        )
        with metrics.measure("engine", ENGINE_PUBLISH):
            # As linhas do registro e o modo das estratégias do dia saem com tudo já gravado
            self._strategies.publish()
            for stock in [*stocks, *created_candles]:
                ticker = stock.ticker
                notify(
                    f"stock_update:{ticker}",
                    StockUpdateEventDTO(stock=stock).to_json(),
                )
            self._feed.publish_day([*stocks, *created_candles])
            self._derivative_feed.publish_day()
            notify(
                "simulation_update",
                SimulationTickUpdateEventDTO(current_date=self._current_date).to_json(),
            )
            # As cotas e as ações de banco e de empresa listadas andam junto das ações; as estatais seguem só no evento do ativo
            notify(
                "stocks_update",
                StocksUpdateEventDTO(
                    stocks=[*stocks, *fund_candles, *share_candles]
                ).to_json(),
            )
            if self._funds is not None:
                self._funds_feed.mark()
            if self._banks is not None:
                self._banks_feed.mark()
            if self._debentures is not None:
                self._debenture_feed.mark()
            self._fixed_income_feed.mark()
            if self._companies is not None:
                self._companies_feed.mark()
            if self._venture_markets():
                self._offers_feed.mark()
                self._my_ventures_feed.mark()
            self._preview_feed.day_passed()
            self._cash_feed.day_passed()
            self._day_feed.publish(month_changed=month_changed)
            self._publish_government_panels()
            # A carteira é montada só para quem a assina
            watching = subscribed_clients("portfolio_update")
            for player in UserManager.list_active_players():
                if player.client_id in watching:
                    notify(
                        "portfolio_update",
                        PortfolioUpdateEventDTO(
                            portfolio=self.get_portfolio(player.client_id),
                            account=None,
                        ).to_json(),
                        to=player.client_id,
                    )
                    # Cada gestora que o jogador gere vai ao gestor marcada com o id dela
                    for fund in (
                        self._funds.operated_by(
                            UserManager.get_player_id(player.client_id)
                        )
                        if self._funds
                        else []
                    ):
                        notify(
                            "portfolio_update",
                            PortfolioUpdateEventDTO(
                                portfolio=self.get_portfolio(fund.account.client_id),
                                account=fund.terms.id,
                            ).to_json(),
                            to=player.client_id,
                        )
                # Só quem tinha o ativo na abertura recebe o aviso do pregão
                actions = corporate_actions.get(player.client_id)
                if actions is not None:
                    notify(
                        "corporate_actions",
                        CorporateActionsEventDTO.from_actions(actions).to_json(),
                        to=player.client_id,
                    )
                    self._day_feed.publish_corporate_events(
                        player.client_id,
                        [
                            *(line.ticker for line in actions.dividends),
                            *(split.ticker for split in actions.splits),
                        ],
                    )
        if self.settings.game_type.has_goal:
            with metrics.measure("engine", ENGINE_GOAL):
                self._track_goal(players, snapshots)

        self._last_snapshots = {
            player.id: entry.snapshot
            for player, entry in zip(players, snapshots, strict=True)
        }
        if month_changed and self._current_date.month == 1:
            with metrics.measure("engine", ENGINE_SUMMARIES):
                self._deliver_summaries(players)
        with metrics.measure("engine", ENGINE_ACHIEVEMENTS):
            humans = self._human_snapshots(players)
            self._unlock_achievements(
                players, lambda: self._achievements.on_tick(humans, month_changed)
            )

    def _elimination_reason(self, book: FundBook, player_id: int) -> str:
        broke = book.eliminated_by_break(player_id)
        if self.settings.is_takeover_teams:
            what = (
                "A gestora da sua equipe quebrou"
                if broke
                else "Sua equipe perdeu a assembleia da gestora"
            )
        else:
            what = (
                "Sua gestora quebrou"
                if broke
                else "Você perdeu a assembleia da sua gestora"
            )
        return f"{what}: agora só assiste"

    def _advance_eliminations(self, players: list[PlayerDTO]) -> None:
        """Quem acabou de ser eliminado perde o automático; com um humano ativo só (em equipes, uma equipe só), a partida acaba."""
        funds = self._funds
        if funds is None or not funds.eliminated:
            return
        eliminated = funds.eliminated
        for player in players:
            if player.id in eliminated and player.id not in self._eliminations_handled:
                self._eliminations_handled.add(player.id)
                self._strategies.set_mode(
                    StrategyAccount.of_player(player),
                    None,
                    {},
                    self._current_date,
                    reason=self._elimination_reason(funds, player.id),
                )
        active = [
            u for u in players if u.kind != PlayerKind.BOT and u.id not in eliminated
        ]
        if self.settings.is_takeover_teams:
            # Quem joga sem equipe (chegou depois da largada) não sustenta a disputa
            teams = repository.player.player_teams(self.settings.id)
            self._last_standing = (
                len({teams[u.id] for u in active if u.id in teams}) <= 1
            )
        else:
            self._last_standing = len(active) <= 1

    def _fund_operators(self, client_id: UUID) -> list[int]:
        """Quem opera a gestora dona da conta; vazio quando a conta não é de gestora."""
        fund = self._funds.of_client(client_id) if self._funds else None
        return self._funds.operators(fund) if self._funds and fund else []

    def _fund_of(self, client_id: UUID) -> tuple[int, str] | None:
        """O gestor principal e o nome da gestora dona da conta; nulo na conta que não é de gestora."""
        fund = self._funds.of_client(client_id) if self._funds else None
        return None if fund is None else (fund.terms.manager_player_id, fund.terms.name)

    def _account_owners(self, client_id: UUID) -> frozenset[int] | None:
        """Os user_ids donos da conta `client_id`: quem opera a gestora para a conta de uma gestora, o próprio jogador para a pessoal."""
        if self._funds is not None:
            fund = self._funds.of_client(client_id)
            if fund is not None:
                return frozenset(self._funds.operators(fund))
        if self._banks is not None:
            bank = self._banks.of_client(client_id)
            if bank is not None:
                return frozenset({bank.terms.manager_player_id})
        if self._companies is not None:
            company = self._companies.of_client(client_id)
            if company is not None:
                return frozenset({company.terms.manager_player_id})
        player = UserManager.get_player(client_id)
        return frozenset({player.id}) if player is not None else None

    def _client_of_player(self, player_id: int) -> UUID:
        """O client_id do participante da partida."""
        player = self._participant_by_id.get(player_id)
        if player is None:
            raise NotFoundError("Jogador fora da partida")
        return player.client_id

    def _government_inflation(self, day: date) -> float:
        """Os pontos de IPCA que o governo soma à série no dia, pelas medidas e pelas ligações da economia; zero sem o governo."""
        if self._government is None:
            return 0.0
        return self._government.linked().layer.inflation_points(day)

    def _advance_economy(self, day: date) -> None:
        """As séries da partida passam a levar o efeito do governo até `day`."""
        if self._government is not None:
            self._government.linked().layer.advance_to(day)

    def _close_months(self, day: date) -> None:
        """Fecha os meses da economia até `day`; com o governo, na ordem da economia interligada."""
        if self._government is None:
            self._macro.months_until(day)
        else:
            self._government.close_months(day)

    def _publish_newsroom(self, stocks: list[CandleDTO]) -> None:
        """As manchetes do pregão; uma falha do noticiário desfaz só o que ele gravou e não para a partida."""
        if self._newsroom is None:
            return
        try:
            with savepoint():
                self._newsroom.on_tick(self._current_date, stocks)
        except Exception:
            logger.exception("Erro ao montar o noticiário do pregão")

    def _record_backtest_day(
        self, players: list[PlayerDTO], month_changed: bool
    ) -> None:
        """
        O snapshot do dia sai do balanço do motor e espera o fim do backtest para ser
        gravado; a memória do crédito o recebe no mesmo dia, e a sala é avisada a cada
        passo do gráfico.
        """
        backtest = required(self.backtest)
        contribution = (
            self.settings.monthly_contribution if month_changed else Decimal(0)
        )
        # Os jogadores do dia dividem as cotações da renda fixa e os fatores de marcação
        quotes = self._engine.fixed_quotes_with_marks()
        today = [self._balance_snapshot(player, quotes) for player in players]
        # O histórico do crédito lê o patrimônio do dia, no rascunho também; as linhas
        # gravadas e o estado diário são só da partida que fica
        if not backtest.draft:
            # O dia desfeito leva consigo os snapshots que pôs
            on_rollback(partial(self._drop_pending, len(self._pending_snapshots)))
            self._pending_snapshots.extend(today)
            self._pending_stats.extend(self._daily_stats(today))
        self._engine.credit_book.record_snapshots(today)
        if backtest.record_day(self._current_date, today, contribution):
            backtest.publish()

    def _drop_pending(self, kept: int) -> None:
        del self._pending_snapshots[kept:]
        del self._pending_stats[kept:]

    def _balance_snapshot(
        self, player: PlayerDTO, quotes: FixedIncomeQuotes | None = None
    ) -> SnapshotDTO:
        """A linha do dia do jogador, a única da partida e do backtest: o caixa e o aporte são do motor."""
        balance = self._engine.balance_sheet(player.client_id, quotes)
        return SnapshotDTO(
            player_id=player.id,
            snapshot_date=self._current_date,
            total_equity=balance.total_equity,
            total_fixed=balance.total_fixed,
            total_cash=balance.total_cash,
            total_contribution=self._engine.contributed(player.client_id),
            total_debt=balance.total_debt,
            total_locked=balance.total_locked,
            total_networth=networth(
                cash=balance.total_cash,
                equity=balance.total_equity,
                fixed=balance.total_fixed,
                locked=balance.total_locked,
                debt=balance.total_debt,
            ),
            equity_by_class=balance.equity_by_class,
            short_value=balance.short_value,
            collateral_cash=balance.collateral_cash,
            margin_loan=balance.margin_loan,
            derivative_value=balance.derivative_value,
            derivative_guarantee=balance.derivative_guarantee,
        )

    def _backtest_failed(self, nickname: str, day: date, message: str) -> None:
        required(self.backtest).fail(nickname, day, message)

    def flush_backtest(self) -> None:
        """Grava de uma vez, numa transação só, os eventos do backtest e os snapshots com o estado diário de cada um; o rascunho da rodada não grava nada."""
        if required(self.backtest).draft:
            return
        with unit_of_work():
            EventManager.write_deferred(self.settings.id)
            repository.snapshot.create_many(
                self.settings.id, self._pending_snapshots, self._pending_stats
            )
        self._pending_snapshots = []
        self._pending_stats = []

    def _daily_stats(self, snapshots: list[SnapshotDTO]) -> list[DailyStats]:
        """
        O estado diário de cada snapshot do dia corrente, pelo passo único da caminhada
        da nota. A base de cada jogador é a última linha anterior ao dia: gravar o
        mesmo dia duas vezes dá a mesma linha.
        """
        if not self._recent_days_loaded:
            self._recent_days = repository.snapshot.last_days(self.settings.id)
            self._recent_days_loaded = True
        market = market_on(self._current_date, self.settings.id)
        rows = []
        for snapshot in snapshots:
            today = snapshot.stored_balance()
            recent = self._recent_days.setdefault(snapshot.player_id, [])
            base = next((e for e in reversed(recent) if e[1].day < today.day), None)
            stats = day_stats(base, today, market)
            if recent and recent[-1][1].day == today.day:
                recent[-1] = (stats, today)
            else:
                recent.append((stats, today))
                del recent[:-2]
            rows.append(stats)
        return rows

    @synchronized
    def end_match(self) -> None:
        """
        Conquistas que dependem do resultado: roda com a partida ainda ativa, depois
        do último flush. A falha na avaliação de um jogador deixa as dos outros gravadas.
        """
        with unit_of_work():
            players = self._participants()
            humans = self._human_snapshots(players)
            self._unlock_achievements(
                players,
                lambda: self._achievements.on_match_end(
                    humans, match_result(self.settings.id, players, self._goal_reached)
                ),
            )

    def _human_snapshots(self, players: list[PlayerDTO]) -> dict[int, SnapshotDTO]:
        """Conquista é de pessoa e vive na conta: os snapshots dos bots não chegam ao avaliador, e os demais chegam pelo id do usuário."""
        return {
            player.user_id: snapshot
            for player in players
            if player.user_id is not None
            if (snapshot := self._last_snapshots.get(player.id)) is not None
        }

    def _unlock_achievements(
        self,
        players: list[PlayerDTO],
        evaluate: Callable[[], dict[int, list[Achievement]]],
    ) -> None:
        """
        Avalia (por id de usuário) e avisa cada jogador, uma vez, com tudo o que saiu agora (o toast é um
        só). As conquistas são um extra: um erro ao avaliá-las não interrompe a partida.
        """
        try:
            # O avaliador isola cada jogador; este savepoint cobre o que `evaluate` lê
            # antes deles, como o ranking do resultado da partida
            with savepoint():
                unlocked = evaluate()
        except Exception:
            logger.exception("Erro ao avaliar as conquistas")
            return
        for player in players:
            if player.user_id is not None and (
                achievements := unlocked.get(player.user_id)
            ):
                notify(
                    "achievement_unlocked",
                    unlocked_event(achievements).to_json(),
                    to=player.client_id,
                )

    def _deliver_summaries(self, players: list[PlayerDTO]) -> None:
        """
        A retrospectiva sai depois dos snapshots do dia. Ela é um extra: um erro
        ao montá-la desfaz só o que ela gravou e não interrompe a partida.
        """
        try:
            with savepoint():
                self._summaries.on_year_turn(players, self._current_date)
        except Exception:
            logger.exception("Erro ao montar a retrospectiva do ano")

    def get_goal_progress(self) -> GoalProgressDTO | None:
        return self._goal_progress

    def _track_goal(
        self, players: list[PlayerDTO], snapshots: list[StatisticsSnapshotEntryDTO]
    ) -> None:
        """Avisa onde cada um está na meta e marca o fim da partida quando alguém chega."""
        colors = repository.player.player_colors(self.settings.id)
        teams = repository.player.player_teams(self.settings.id)
        team_names = (
            repository.fund.team_names(self.settings.id)
            if self.settings.is_takeover_teams
            else {}
        )
        goal = goal_on(self.settings, self._current_date)
        # A tela refaz a busca do relatório quando a meta sobe: a meta em degraus é dele
        if self._goal_progress is not None and goal != self._goal_progress.goal:
            self.statistics.clear()
        self._goal_progress = GoalProgressDTO(
            goal=goal,
            players=[
                GoalRunnerDTO(
                    nickname=entry.player_nickname,
                    color=colors[player.id],
                    team=teams.get(player.id),
                    team_name=team_names.get(teams.get(player.id, 0)),
                    networth=entry.snapshot.total_networth,
                )
                for player, entry in zip(players, snapshots, strict=True)
            ],
        )
        notify("goal_progress_update", self._goal_progress.to_json())
        self._goal_reached = goal_reached(
            {
                player.id: entry.snapshot.total_networth
                for player, entry in zip(players, snapshots, strict=True)
            },
            teams,
            goal,
            self.settings.player_grouping is PlayerGrouping.TEAMS,
        )

    def _live(self, life: LifeBudget, players: list[PlayerDTO], month_changed: bool):
        """
        No 1º pregão do mês a renda de cada jogador entra pela profissão dele (menos
        depois de uma demissão sorteada, nas profissões que a sentem) e a despesa sai;
        todo pregão pode sortear um imprevisto, o mesmo para todos, que cada profissão
        sente à sua maneira. A carreira que pesa a demissão sorteia com a chance
        multiplicada pelo peso do dia: sobre o mesmo sorteio, quem pesa mais perde a
        renda em dias em que a sala não perde.
        """
        day = self._current_date
        per_year = self.settings.unexpected_per_year
        # O curso concluído troca a profissão e o degrau concluído abre o trecho novo da curva antes de montar os orçamentos: o primeiro salário do mês já é o novo
        if month_changed:
            self._conclude_courses(players, day)
            self._conclude_steps(players, day)
            self._run_administrator_month(players, day)
        self._conclude_property_sales(players, day)
        budgets = {
            player.client_id: self._life_budget(life, player.id) for player in players
        }
        skipped_by_key: dict[tuple[Decimal, tuple[date, ...]], bool] = {}
        event_by_weight: dict[Decimal, LifeEventTypeDTO | None] = {}

        def skipped_for(player: PlayerDTO, budget: LifeBudget) -> bool:
            # Jogadores com o mesmo peso e os mesmos dias forçados dividem o resultado
            forced = self._forced_layoffs_of(player.id)
            key = (budget.layoff_weight_on(day), forced)
            if key not in skipped_by_key:
                skipped_by_key[key] = salary_skipped(
                    self._random_seed,
                    day,
                    per_year,
                    self.settings.start_date,
                    self.settings.life_events,
                    layoff_factor_on=self._layoff_factor_for(budget),
                    frequencies=self.settings.life_frequencies,
                    forced=forced,
                )
            return skipped_by_key[key]

        def event_for(budget: LifeBudget) -> LifeEventTypeDTO | None:
            weight = budget.layoff_weight_on(day)
            if weight not in event_by_weight:
                event_by_weight[weight] = unexpected_on(
                    self._random_seed,
                    day,
                    per_year,
                    self.settings.life_events,
                    layoff_factor=self._layoff_factor_for(budget)(day),
                    frequencies=self.settings.life_frequencies,
                )
            return event_by_weight[weight]

        if month_changed:
            # A recessão desliga a hora extra e a política do bot age antes da renda do mês: o estado que ficam vale já neste mês
            self._end_overtime_in_recession(players, day)
            self._run_bot_policies(players, day, budgets)
            self._run_broker_month(players, day)
            self._run_landlord_month(players, day)
            for player in players:
                budget = budgets[player.client_id]
                loses_income = budget.income_loss() is not None and skipped_for(
                    player, budget
                )
                salary = budget.net_salary_on(day, income_lost=loses_income)
                self._run_welfare_month(player, budget, day)
                if salary > 0 or not loses_income:
                    self._engine.pay_salary(
                        player.client_id,
                        salary,
                        budget.broker_commission_on(day).capped
                        if budget.profession is Profession.BROKER
                        else None,
                    )
                if day.month == 12 and self.settings.uses_professions:
                    self._pay_thirteenth_salary(player, budget, day)
                self._run_capital_month(player, budget, day, profit=salary)
                self._run_pension_month(player, day)
                # A parcela do consignado sai do salário que acabou de entrar
                self._engine.credit_book.collect_payroll(player.client_id, self._speed)
                self._engine.pay_expense(player.client_id, budget.paid_expense_on(day))
                self._run_fgts_month(player, budget, day, salary_paid=salary > 0)
                self._run_exchange_lock_month(
                    player, budget, day, salary_paid=salary > 0
                )
            self._grow_administrator_experience(players)

        for player in players:
            budget = budgets[player.client_id]
            event = event_for(budget)
            if event is None:
                continue
            # A profissão que não sente a demissão sorteada não a registra
            if (
                event.effect is LifeEventEffect.SKIP_NEXT_SALARY
                and budget.income_loss() is None
            ):
                continue
            self._apply_life_event(event, player, budget)
        if not self.settings.uses_professions:
            budget = budgets[players[0].client_id] if players else life
            event = event_for(budget)
            if event is not None:
                amount = event.expense_multiple * budget.expense_on(day)
                self._notify_life_event(event, amount, budget)

    def _pay_thirteenth_salary(
        self, player: PlayerDTO, budget: LifeBudget, day: date
    ) -> None:
        """O 13º de quem o recebe na profissão, em lançamento próprio, com o aviso ao jogador."""
        amount = budget.thirteenth_salary_on(day)
        if amount <= 0:
            return
        self._engine.pay_thirteenth_salary(player.client_id, amount)
        if player.kind != PlayerKind.BOT:
            notify(
                "thirteenth_salary",
                ThirteenthSalaryEventDTO(
                    amount=amount,
                    months=budget.months_in_profession(day.year),
                    event_date=day,
                ).to_json(),
                to=player.client_id,
            )

    def _apply_life_event(
        self, event: LifeEventTypeDTO, player: PlayerDTO, budget: LifeBudget
    ) -> Decimal:
        """
        Um imprevisto na conta do jogador: o valor é o múltiplo da despesa do mês (vezes
        a saúde, no de saúde), entra ou sai do caixa pelo tipo, a demissão paga o FGTS e o
        aviso vai a quem vive de renda por profissão. O sorteio do pregão e o console do
        modo debug passam por aqui; devolve o valor aplicado.
        """
        health = budget.health_multiple if event.key is LifeEventKey.HEALTH else 1
        amount = event.expense_multiple * budget.expense_on(self._current_date) * health
        if event.effect is LifeEventEffect.CASH_IN:
            self._engine.receive_unexpected(player.client_id, amount, event.key)
        else:
            self._engine.charge_unexpected(player.client_id, amount, event.key)
        if event.effect is LifeEventEffect.SKIP_NEXT_SALARY:
            self._pay_out_fgts(player)
        if self.settings.uses_professions and player.kind != PlayerKind.BOT:
            self._notify_life_event(event, amount, budget, player)
        return amount

    def _notify_life_event(
        self,
        event: LifeEventTypeDTO,
        amount: Decimal,
        budget: LifeBudget,
        player: PlayerDTO | None = None,
    ):
        """O aviso do imprevisto: um só para a sala com salário igual, e o de cada jogador com profissões, com o nome, o valor e o efeito da dele."""
        profession = budget.profession if player is not None else None
        notify(
            "life_event",
            LifeEventDTO(
                key=event.key,
                label=life_event_label(event.key, event.label, profession),
                effect=event.effect,
                amount=amount,
                event_date=self._current_date,
                income_loss=budget.income_loss(),
            ).to_json(),
            to=player.client_id if player is not None else None,
        )

    def _unemployment_ratio_on(self, day: date) -> Decimal:
        """O desemprego da partida sobre o neutro: o que escala a perda de clientes do Autônomo."""
        return self._macro.latest(day).unemployment / NEUTRAL_UNEMPLOYMENT

    def _layoff_factor(self, day: date) -> float:
        """A chance de demissão em `day` segue o desemprego da partida."""
        return layoff_factor_of(self._macro.latest(day).unemployment)

    def _layoff_factor_for(self, budget: LifeBudget) -> Callable[[date], float]:
        """A chance de demissão da profissão: a da sala vezes o peso da carreira dela."""
        return lambda day: (
            self._layoff_factor(day) * float(budget.layoff_weight_on(day))
        )

    def _forced_layoffs_of(self, player_id: int) -> tuple[date, ...]:
        """Os dias em que o console do modo debug forçou uma demissão do jogador, em ordem; contam junto com as sorteadas em `layoff_in`."""
        if self._forced_layoffs is None:
            self._forced_layoffs = repository.player.forced_layoffs(self.settings.id)
        return self._forced_layoffs.get(player_id, ())

    def _dollar_change_on(self, day: date) -> Decimal:
        """A variação do dólar da partida em 12 meses; o dia consultado é o último a ficar no cache do motor."""
        before = self._engine.dollar_on(day - timedelta(days=DOLLAR_WINDOW_DAYS))
        return self._engine.dollar_on(day) / before - 1

    def _selic_on(self, day: date) -> Decimal:
        """A SELIC ao ano que a partida vive no dia, a mesma que o cheque especial cobra."""
        return annual_index_rate(IndicatorSeries.SELIC, day)

    def _levers_on(self, day: date) -> LifeLevers:
        """As medidas do governo que chegam à renda no dia; sem governo, o país padrão."""
        policy = self._engine.tax_policy_on(day)
        levers = LifeLevers(
            personal_rate=policy.personal_rate,
            corporate_rate=policy.corporate_rate,
            consumption_rate=policy.consumption_rate,
        )
        government = self._government
        if government is None:
            return levers
        return replace(
            levers,
            servant_raise=self._in_force(
                MeasureKind.SERVANT_RAISE, day, levers.servant_raise
            ),
            retiree_raise=self._in_force(
                MeasureKind.RETIREE_RAISE, day, levers.retiree_raise
            ),
            welfare_spending=self._in_force(
                MeasureKind.WELFARE_SPENDING, day, levers.welfare_spending
            ),
        )

    def _lever_author_on(
        self, kind: MeasureKind, day: date
    ) -> tuple[str | None, str | None]:
        """Quem propôs a medida de gasto em vigor no dia; sem governo na sala, ninguém."""
        government = self._government
        if government is None:
            return None, None
        return government.author_of_lever(kind, day)

    def _in_force(self, kind: MeasureKind, day: date, default: Decimal) -> Decimal:
        government = self._government
        value = None if government is None else government.value_in_force(kind, day)
        return default if value is None else value

    def _profession_of(self, player_id: int) -> Profession:
        """A profissão do jogador; sem o modo de profissões, todo mundo é CLT."""
        if not self.settings.uses_professions:
            return Profession.CLT
        if player_id not in self._professions:
            self._professions = repository.profession.current(self.settings.id)
        return self._professions[player_id]

    def _party_of(self, player_id: int) -> str | None:
        """A sigla do partido que o Comissionado escolheu ao entrar."""
        if player_id not in self._parties:
            self._parties = repository.player.player_parties(self.settings.id)
        return self._parties.get(player_id)

    def _with_party(self, budget: LifeBudget, player_id: int) -> LifeBudget:
        """A renda de quem tem profissão presa a partido acompanha se o partido escolhido está no governo."""
        government = self._government
        if government is None or not is_party_bound(budget.profession):
            return budget
        party = self._party_of(player_id)
        if party is None:
            return budget
        return budget.with_party(lambda day: government.is_aligned(party, day))

    def _mechanic_state_of(self, player_id: int) -> MechanicState:
        """O estado da mecânica da profissão que o jogador exerce agora; o saldo da previdência que ainda não abriu abre na primeira leitura."""
        profession = self._profession_of(player_id)
        state = self._profession_book.state_of(player_id, profession)
        if isinstance(state, RetireeState) and state.balance is None:
            return self._open_pension(player_id, state)
        if isinstance(state, LandlordState) and not state.seeded:
            return self._seed_properties(player_id, state)
        return state

    def _state_of[S: MechanicState](self, player_id: int, kind: type[S]) -> S | None:
        """O estado da mecânica do tipo `kind` de quem exerce a profissão dele; nulo para as demais ou sem profissões na partida."""
        if not self.settings.uses_professions:
            return None
        state = self._mechanic_state_of(player_id)
        return state if isinstance(state, kind) else None

    def _seed_properties(self, player_id: int, state: LandlordState) -> LandlordState:
        """Os 3 imóveis iniciais nascem na primeira leitura do Locador, alugados pelo preço do dia; a marca no estado impede que quem vendeu tudo os ganhe de novo."""
        if self._life is None or not self.settings.uses_professions:
            return state
        start = self.settings.start_date
        rule = PROFESSIONS[Profession.LANDLORD]
        drafts = initial_drafts(
            self._life.monthly_salary,
            rule.income_multiple * rule.rent_share,
            start,
            max(self._current_date, start),
        )
        self._property_book.add(player_id, drafts)
        seeded = state.model_copy(update={"seeded": True})
        self._profession_book.save_state(player_id, seeded)
        return seeded

    def _rented_income_on(self, player_id: int, day: date) -> Decimal:
        """A soma dos aluguéis que os imóveis do Locador pagam em `day`."""
        self._mechanic_state_of(player_id)
        return sum(
            (rent_on(item, day) for item in self._property_book.of(player_id)),
            Decimal(0),
        )

    def _property_offers(self, day: date) -> list[Offer]:
        """As 3 ofertas do mês, iguais para todos os Locadores da sala."""
        if self._life is None:
            raise ConflictError("A partida joga com salário igual: não há profissões.")
        return offers_of(
            self._random_seed,
            day.replace(day=1),
            self._life.monthly_salary,
            self.settings.start_date,
            day,
        )

    def _open_pension(self, player_id: int, state: RetireeState) -> RetireeState:
        """
        Abre o saldo da previdência em 24 rendas do mês de hoje e o guarda: o tempo no
        plano conta daqui. A renda vem do orçamento da profissão sem o estado da mecânica,
        que é o que está sendo aberto.
        """
        if self._life is None or not self.settings.uses_professions:
            return state
        income = self._life.for_profession(Profession.RETIREE).net_salary_on(
            self._current_date
        )
        opened = open_balance(state, income, self._current_date)
        self._profession_book.save_state(player_id, opened)
        return opened

    def _with_mechanic(self, budget: LifeBudget, player_id: int) -> LifeBudget:
        """A renda de quem tem mecânica acompanha o estado dela, lido a cada cálculo."""
        return budget.with_mechanic_state(lambda: self._mechanic_state_of(player_id))

    @synchronized
    def get_profession_state(self, client_id: UUID) -> ProfessionStateDTO:
        """A profissão de `client_id` e o estado da mecânica dela."""
        player_id = UserManager.get_player_id(client_id)
        return ProfessionStateDTO(
            profession=self._profession_of(player_id),
            state=self._mechanic_state_of(player_id),
        )

    @synchronized
    def get_profession_page(self, client_id: UUID) -> ProfessionPageDTO:
        """A página Profissão de `client_id`: o cabeçalho, os indicadores que mexem na renda e o bloco da mecânica."""
        if self._life is None or not self.settings.uses_professions:
            raise ConflictError("A partida joga com salário igual: não há profissões.")
        player_id = UserManager.get_player_id(client_id)
        day = self._current_date
        budget = self._life_budget(self._life, player_id)

        def unemployment_on(on: date) -> Decimal:
            return self._macro.latest(on).unemployment

        return ProfessionPageDTO(
            profession=budget.profession,
            header=build_header(budget, day, unemployment_on(day)),
            series=build_series(
                budget,
                day,
                unemployment_on,
                self._lever_author_on,
                lambda on: annual_index_rate(IndicatorSeries.IGP_M, on),
            ),
            mechanic=self._mechanic_block(client_id, player_id, budget, day),
        )

    def _mechanic_block(
        self, client_id: UUID, player_id: int, budget: LifeBudget, day: date
    ) -> MechanicBlockDTO:
        """O bloco da mecânica da profissão do jogador; as sem mecânica devolvem o bloco vazio."""
        match budget.profession:
            case Profession.CLT:
                state = self._state_of(player_id, CltState)
                if state is None:
                    return no_block()
                tr = last_known_rate(IndicatorSeries.TR, day)
                return clt_block(
                    state,
                    budget.salary_on(day),
                    Decimal(0) if tr is None else from_percent(tr),
                    budget.growth_on(day),
                )
            case Profession.ENTREPRENEUR:
                state = self._mechanic_state_of(player_id)
                if not isinstance(state, EntrepreneurState):
                    return no_block()
                return entrepreneur_block(
                    state,
                    budget,
                    day,
                    negative_quarters(self._gdp_quarters(day)),
                )
            case Profession.RETIREE:
                state = self._mechanic_state_of(player_id)
                if not isinstance(state, RetireeState):
                    return no_block()
                rate, expected, from_focus = self._pension_real_rate(day)
                return retiree_block(
                    state,
                    budget,
                    day,
                    annual_index_rate(IndicatorSeries.CDI, day),
                    self._selic_on(day),
                    expected,
                    from_focus,
                    rate,
                )
            case Profession.WELFARE:
                state = self._mechanic_state_of(player_id)
                if not isinstance(state, WelfareState):
                    return no_block()
                return welfare_block(
                    state,
                    budget,
                    day,
                    self.settings.start_date,
                    self._engine.liquid_wealth(client_id),
                )
            case Profession.NEW_GRADUATE:
                state = self._mechanic_state_of(player_id)
                if not isinstance(state, GraduateState):
                    return no_block()
                return graduate_block(
                    state, budget, day, self._macro.latest(day).unemployment
                )
            case Profession.BROKER:
                state = self._mechanic_state_of(player_id)
                if not isinstance(state, BrokerState):
                    return no_block()
                months = self._house_months_issued()
                ordered = sorted(months, reverse=True)
                return broker_block(
                    state,
                    budget,
                    day,
                    self._house_report_of(ordered[0]) if ordered else None,
                    self._house_report_of(ordered[1]) if len(ordered) > 1 else None,
                    repository.house_report.scoreboard(self.settings.id),
                    months,
                )
            case Profession.LANDLORD:
                state = self._mechanic_state_of(player_id)
                if not isinstance(state, LandlordState):
                    return no_block()
                macro = self._macro.latest(day)
                return landlord_block(
                    self._property_book.of(player_id),
                    self._property_offers(day),
                    self.settings.start_date,
                    day,
                    annual_index_rate(IndicatorSeries.CDI, day),
                    vacancy_chance(self._unemployment_ratio_on(day), macro.growth),
                )
            case Profession.ADMINISTRATOR:
                state = self._mechanic_state_of(player_id)
                if not isinstance(state, AdministratorState):
                    return no_block()
                return administrator_block(
                    state,
                    budget,
                    day,
                    self._exam_open(day),
                    self._government is not None,
                )
            case Profession.EXPORTER:
                state = self._mechanic_state_of(player_id)
                if not isinstance(state, ExporterState):
                    return no_block()
                return exporter_block(state, budget, day, self._exchange_quotes(day))
            case Profession.FREELANCER:
                state = self._mechanic_state_of(player_id)
                if not isinstance(state, FreelancerState):
                    return no_block()
                return freelancer_block(
                    state, budget, day, self._macro.latest(day).unemployment
                )
            case Profession.PUBLIC_SERVANT:
                book = self._engine.credit_book
                net_salary = budget.net_salary_on(day)
                return public_servant_block(
                    [
                        build_payroll_loan(loan, day)
                        for loan in book.payroll_loans(client_id)
                    ],
                    net_salary,
                    net_salary * PAYROLL_MARGIN,
                    book.payroll_used(client_id),
                    book.payroll_rate(day),
                )
            case Profession.BANKER:
                return banker_block(
                    self._engine.fixed_income_market.get_house_terms(client_id),
                    lambda asset: self._applied(client_id, asset),
                    lambda asset: self._held_value(client_id, asset),
                )
            case Profession.HEIR:
                periods = self._profession_periods(player_id)
                return heir_block(
                    budget,
                    day,
                    periods[-1].start,
                    self.settings.starting_cash,
                    self.settings.end_date,
                )
            case Profession.COMMISSIONED:
                government = self._government
                return appointee_block(
                    budget,
                    day,
                    self._party_of(player_id),
                    None if government is None else government.cycle().first_round,
                )
            case Profession.OFFERS_BANKER:
                events = repository.event.get_cashflow_events(
                    self.settings.id, UserManager.get_player_id(client_id)
                )
                return offers_banker_block(
                    [
                        (event.event_date, event.amount)
                        for event in events
                        if event.event_type is CashflowEventType.OFFER_COMMISSION
                    ],
                    day,
                )
            case _:
                return no_block()

    @synchronized
    def apply_profession_action(
        self,
        player: PlayerDTO,
        action: MechanicAction,
        payout: Decimal = Decimal(0),
        detail: ProfessionDetailDTO | None = None,
    ) -> MechanicState:
        """
        Aplica a ação de `player` na mecânica da profissão dele: valida pela regra da
        mecânica, guarda o estado novo e lança a ação no histórico da vida, com o
        `payout` que a ação deixa no caixa e o `detail` que ela grava junto. É o único caminho das ações: as rotas dos
        jogadores e a política dos bots passam por ele.
        """
        if not self.settings.uses_professions:
            raise ConflictError("A partida joga com salário igual: não há profissões.")
        self._ensure_not_eliminated(player)
        profession = self._profession_of(player.id)
        state = apply_action(
            profession,
            self._mechanic_state_of(player.id),
            action,
            self._current_date,
            self._macro.latest(self._current_date),
        )
        self._profession_book.save_state(player.id, state)
        self._engine.record_profession_action(
            player.client_id, action.kind, payout, profession_detail=detail
        )
        return state

    def _exchange_quotes(self, day: date) -> dict[int, Decimal]:
        """O dólar travado de cada prazo do câmbio futuro em `day`: o dólar do dia corrigido pelo CDI contra os Fed Funds."""
        spot = self._engine.dollar_on(day)
        cdi = annual_index_rate(IndicatorSeries.CDI, day)
        fed_funds = annual_index_rate(IndicatorSeries.FED_FUNDS, day)
        return {
            months: forward_dollar(spot, cdi, fed_funds, months)
            for months in LOCK_TERMS_MONTHS
        }

    @synchronized
    def lock_exchange(
        self, player: PlayerDTO, share: Decimal, months: int
    ) -> MechanicState:
        """Contrata a trava de câmbio do Exportador pelo dólar travado do dia, pelo mesmo caminho das ações da mecânica."""
        if self._profession_of(player.id) is not Profession.EXPORTER:
            raise ConflictError("Só o Exportador contrata trava de câmbio.")
        locked_dollar = forward_dollar(
            self._engine.dollar_on(self._current_date),
            annual_index_rate(IndicatorSeries.CDI, self._current_date),
            annual_index_rate(IndicatorSeries.FED_FUNDS, self._current_date),
            months,
        )
        return self.apply_profession_action(
            player,
            LockExchange(share=share, months=months, locked_dollar=locked_dollar),
        )

    @synchronized
    def set_export_mix(self, player: PlayerDTO, share: Decimal) -> MechanicState:
        """Muda a fração exportada do Exportador."""
        if self._profession_of(player.id) is not Profession.EXPORTER:
            raise ConflictError("Só o Exportador muda o mix de exportação.")
        return self.apply_profession_action(player, SetExportMix(share=share))

    @synchronized
    def set_price(self, player: PlayerDTO, price: Decimal) -> MechanicState:
        """Salva o preço por atendimento do Autônomo, com a referência do mercado do dia, pelo mesmo caminho das ações da mecânica."""
        if self._profession_of(player.id) is not Profession.FREELANCER:
            raise ConflictError("Só o Autônomo define o preço por atendimento.")
        if self._life is None:
            raise ConflictError("A partida joga com salário igual: não há profissões.")
        reference = self._life_budget(self._life, player.id).reference_price_on(
            self._current_date
        )
        return self.apply_profession_action(
            player,
            SetPrice(price=price, reference=reference),
            detail=ProfessionDetailDTO(
                price_deviation=price_deviation(
                    round_cents(price, ROUND_HALF_EVEN), reference
                )
            ),
        )

    @synchronized
    def set_reinvest_share(self, player: PlayerDTO, share: Decimal) -> MechanicState:
        """Salva a fração do lucro que o Empreendedor reinveste, pelo mesmo caminho das ações da mecânica."""
        if self._profession_of(player.id) is not Profession.ENTREPRENEUR:
            raise ConflictError("Só o Empreendedor reinveste o lucro na empresa.")
        return self.apply_profession_action(player, SetReinvestShare(share=share))

    @synchronized
    def sell_capital(self, player: PlayerDTO, share: Decimal) -> MechanicState:
        """Vende a fração do capital da empresa do Empreendedor: a parte vendida sai do capital e entra no caixa com o desconto, na linha do histórico da venda."""
        if self._profession_of(player.id) is not Profession.ENTREPRENEUR:
            raise ConflictError("Só o Empreendedor vende parte da empresa.")
        state = self._mechanic_state_of(player.id)
        payout = (
            sale_payout(state, share)
            if isinstance(state, EntrepreneurState)
            else Decimal(0)
        )
        return self.apply_profession_action(
            player,
            SellCapital(share=share),
            payout,
            ProfessionDetailDTO(sold_share=share),
        )

    def _pension_real_rate(self, day: date) -> tuple[Decimal, Decimal, bool]:
        """
        O juro real da previdência no dia, o IPCA esperado de que ele sai e se esse IPCA é
        o do Focus: a pesquisa de até 30 dias; sem ela vale o IPCA realizado em 12 meses.
        """
        expected = recent_focus_rate(IndicatorSeries.FOCUS_IPCA, day)
        from_focus = expected is not None
        if expected is None:
            expected = annual_index_rate(IndicatorSeries.IPCA, day)
        return real_rate(self._selic_on(day), expected), expected, from_focus

    @synchronized
    def convert_pension(self, player: PlayerDTO, amount: Decimal) -> MechanicState:
        """Converte parte do saldo da previdência do Aposentado em renda vitalícia, ao juro real do dia, pelo mesmo caminho das ações da mecânica."""
        if self._profession_of(player.id) is not Profession.RETIREE:
            raise ConflictError("Só o Aposentado converte a previdência em renda.")
        rate, _, _ = self._pension_real_rate(self._current_date)
        return self.apply_profession_action(
            player, ConvertPension(amount=amount, real_rate=rate)
        )

    @synchronized
    def redeem_pension(self, player: PlayerDTO, amount: Decimal) -> MechanicState:
        """Resgata parte do saldo da previdência do Aposentado: o valor sai do saldo e cai no caixa depois do IR regressivo, na linha do histórico do resgate."""
        if self._profession_of(player.id) is not Profession.RETIREE:
            raise ConflictError("Só o Aposentado resgata a previdência.")
        state = self._mechanic_state_of(player.id)
        payout = Decimal(0)
        if isinstance(state, RetireeState) and state.since is not None:
            months = months_in_plan(state.since, self._current_date)
            payout = redeem_net(amount, months)
        return self.apply_profession_action(
            player, RedeemPension(amount=amount), payout
        )

    @synchronized
    def switch_profession(self, player: PlayerDTO, profession: Profession) -> None:
        """
        A troca de profissão no meio da partida: o jogador mantém o caixa e o capital
        inicial, o período novo abre hoje com o estado inicial da mecânica nova e a
        troca entra no histórico da vida. Antes da troca cada patrimônio travado da
        profissão antiga vira caixa pela regra de saída do tipo. A profissão presa a
        partido não é destino: o partido se escolhe ao entrar.
        """
        if not self.settings.uses_professions:
            raise ConflictError("A partida joga com salário igual: não há profissões.")
        if profession not in available_professions(
            inflation_adjusted=self.settings.inflation_adjusted,
            government_enabled=self.settings.government_enabled,
            funds_enabled=self.settings.funds_enabled,
            start_date=self.settings.start_date,
        ):
            raise ConflictError("Essa profissão não existe nas regras desta partida.")
        if is_party_bound(profession):
            raise ConflictError(
                "A profissão presa a partido só se escolhe ao entrar na partida."
            )
        if self._profession_of(player.id) is profession:
            raise ConflictError("O jogador já exerce essa profissão.")
        payout = self._locked_exit_payout(player)
        self._profession_book.switch(player.id, profession, self._current_date)
        self._property_book.clear(player.id, self._current_date)
        self._professions = {**self._professions, player.id: profession}
        self._offer_bankers = None
        UserManager.replace_profession(player.client_id, profession)
        self._engine.record_profession_switch(player.client_id, profession, payout)

    def _locked_exit_payout(self, player: PlayerDTO) -> Decimal:
        """O que os patrimônios travados da profissão atual deixam no caixa na troca de profissão: cada saldo pela regra de saída do tipo, no dia da troca."""
        day = self._current_date
        return sum(
            (
                LOCKED_EXITS[asset.kind].payout(asset.value, asset.since, day)
                for asset in self._locked_assets_for(player.id)
            ),
            Decimal(0),
        )

    def _run_bot_policies(
        self, players: list[PlayerDTO], day: date, budgets: dict[UUID, LifeBudget]
    ) -> None:
        """Cada bot toma a ação que a política da profissão dele manda no mês, pelo mesmo caminho das ações dos jogadores."""
        if not self.settings.uses_professions:
            return
        macro = self._macro.latest(day)
        # O bot reserva para a saúde só enquanto o imprevisto de saúde pode sair
        health = next(
            (
                event
                for event in self.settings.life_events
                if event.key is LifeEventKey.HEALTH and event.enabled
            ),
            None,
        )
        health_multiple = health.expense_multiple if health else Decimal(0)
        # O bot eliminado só assiste, como o jogador
        eliminated = self._funds.eliminated if self._funds is not None else {}
        for player in players:
            if player.kind != PlayerKind.BOT or player.id in eliminated:
                continue
            reserve = Reserve(
                cash=self._engine.coverable_cash(player.client_id),
                health_cost=health_multiple
                * budgets[player.client_id].paid_expense_on(day),
            )
            action = policy_action(
                self._profession_of(player.id),
                self._mechanic_state_of(player.id),
                day,
                macro,
                reserve,
            )
            if action is not None:
                self.apply_profession_action(player, action)
            self._run_payroll_policy(player, budgets[player.client_id], day)
            self._run_house_cdb_policy(player, budgets[player.client_id], reserve, day)
            self._run_exporter_policy(player, day, macro)
            self._run_freelancer_policy(player, budgets[player.client_id], day, macro)
            self._run_entrepreneur_policy(player, budgets[player.client_id], day)
            self._run_retiree_policy(player, day)
            self._run_welfare_policy(player, day)
            self._run_graduate_policy(player, budgets[player.client_id], day, macro)
            self._run_landlord_policy(player, day, reserve)
            self._run_administrator_policy(player, budgets[player.client_id], day)

    def _is_landlord(self, player: PlayerDTO) -> bool:
        return (
            self.settings.uses_professions
            and self._profession_of(player.id) is Profession.LANDLORD
        )

    def _conclude_property_sales(self, players: list[PlayerDTO], day: date) -> None:
        """No dia em que a venda pedida vence, o imóvel sai da carteira e o valor do dia, menos o custo de transação, entra no caixa."""
        start = self.settings.start_date
        for player in players:
            due = [
                item
                for item in self._property_book.of(player.id)
                if item.sale_due is not None and item.sale_due <= day
            ]
            for item in due:
                self._engine.record_profession_action(
                    player.client_id,
                    PROPERTY_SOLD,
                    sale_proceeds(value_of(item, start, day)),
                    property_detail=PropertyDetailDTO(id=item.id, name=item.name),
                )
            if due:
                self._property_book.remove(player.id, [item.id for item in due], day)

    def _run_landlord_month(self, players: list[PlayerDTO], day: date) -> None:
        """
        Na virada do mês cada imóvel alugado do Locador sorteia a vacância e cada vago
        sorteia a volta ao aluguel, a 0,5% do valor de hoje num contrato novo. O contrato
        assinado no mês não sorteia vacância. O alugado que fez aniversário de contrato
        desde a virada anterior entra no histórico com o aluguel reajustado pelo IGP-M. Cada
        virada vai ao histórico da vida com o nome do imóvel e o aluguel.
        """
        month = day.replace(day=1)
        previous_turn = last_month_turn(day - timedelta(days=1))
        macro = self._macro.latest(day)
        chance = vacancy_chance(self._unemployment_ratio_on(day), macro.growth)
        start = self.settings.start_date
        for player in players:
            if not self._is_landlord(player):
                continue
            self._mechanic_state_of(player.id)
            for item in self._property_book.of(player.id):
                signed_now = item.contract_start.replace(day=1) == month
                if (
                    item.status is PropertyStatus.RENTED
                    and not signed_now
                    and becomes_vacant(
                        self._random_seed, player.id, month, item.id, chance
                    )
                ):
                    self._property_book.vacate(player.id, item.id, day)
                    self._engine.record_profession_action(
                        player.client_id,
                        PROPERTY_VACATED,
                        property_detail=PropertyDetailDTO(
                            id=item.id, name=item.name, rent=rent_on(item, day)
                        ),
                    )
                elif item.status is PropertyStatus.VACANT:
                    if is_rented_again(self._random_seed, player.id, month, item.id):
                        rent = rent_of(value_of(item, start, day))
                        self._property_book.rent(player.id, item.id, rent, day)
                        self._engine.record_profession_action(
                            player.client_id,
                            PROPERTY_RENTED,
                            property_detail=PropertyDetailDTO(
                                id=item.id, name=item.name, rent=rent
                            ),
                        )
                else:
                    rate = readjustment_rate(item.contract_start, previous_turn, day)
                    if rate is not None:
                        self._engine.record_profession_action(
                            player.client_id,
                            PROPERTY_READJUSTED,
                            property_detail=PropertyDetailDTO(
                                id=item.id,
                                name=item.name,
                                rent=rent_on(item, day),
                                igpm_rate=rate,
                            ),
                        )

    def _run_landlord_policy(
        self, player: PlayerDTO, day: date, reserve: Reserve
    ) -> None:
        """O Locador-bot vende o imóvel que rende abaixo do CDI e compra a oferta do mês quando o aluguel rende acima, pelas mesmas ações dos jogadores."""
        if not self._is_landlord(player):
            return
        self._mechanic_state_of(player.id)
        start = self.settings.start_date
        cdi = annual_index_rate(IndicatorSeries.CDI, day)
        for property_id in policy_sales(
            self._property_book.of(player.id), start, day, cdi
        ):
            self.sell_property(player, property_id)
        offer = policy_purchase(
            self._property_offers(day),
            bought_sizes(self._property_book.of(player.id), day.replace(day=1)),
            cdi,
            self.get_cash(player.client_id),
            reserve,
        )
        if offer is not None:
            self.buy_property(player, offer.size)

    @synchronized
    def buy_property(self, player: PlayerDTO, size: PropertySize) -> None:
        """
        Compra a oferta do mês do tamanho `size`: o caixa paga o preço mais 5% de ITBI e
        corretagem, e o imóvel entra alugado num contrato aberto hoje. Cada oferta se
        compra uma vez.
        """
        if not self._is_landlord(player):
            raise ConflictError("Só o Locador compra imóveis.")
        self._mechanic_state_of(player.id)
        day, start = self._current_date, self.settings.start_date
        month = day.replace(day=1)
        if size in bought_sizes(self._property_book.of(player.id), month):
            raise ConflictError("Você já comprou a oferta deste mês.")
        offer = next(
            offer for offer in self._property_offers(day) if offer.size is size
        )
        total = offer.price + offer.cost
        if self._engine.get_cash(player.client_id) < total:
            raise ConflictError(
                f"Caixa insuficiente: a compra custa {format_money(total)}, o preço mais 5% de ITBI e corretagem."
            )
        [bought] = self._property_book.add(
            player.id, [bought_draft(offer, month, start, day)]
        )
        self._engine.record_profession_action(
            player.client_id,
            PROPERTY_BOUGHT,
            -total,
            property_detail=PropertyDetailDTO(
                id=bought.id, name=bought.name, rent=bought.contract_rent
            ),
        )

    @synchronized
    def sell_property(self, player: PlayerDTO, property_id: int) -> None:
        """Põe o imóvel à venda: conclui em 1 mês, pelo valor do dia da conclusão menos 5%, e até lá segue rendendo. Não se desfaz."""
        if not self._is_landlord(player):
            raise ConflictError("Só o Locador vende imóveis.")
        item = next(
            (
                item
                for item in self._property_book.of(player.id)
                if item.id == property_id
            ),
            None,
        )
        if item is None:
            raise NotFoundError("Esse imóvel não está na sua carteira.")
        if item.status is PropertyStatus.SELLING:
            raise ConflictError("Esse imóvel já está à venda.")
        self._property_book.put_on_sale(
            player.id, property_id, add_months(self._current_date, SALE_MONTHS)
        )

    def _run_house_cdb_policy(
        self, player: PlayerDTO, budget: LifeBudget, reserve: Reserve, day: date
    ) -> None:
        """O Bancário-bot aplica no CDB da casa de 3 anos com a SELIC acima da média, pelo mesmo serviço da compra dos jogadores."""
        if self._profession_of(player.id) is not Profession.BANKER:
            return
        asset = self._engine.fixed_income_market.get_house_asset(
            player.client_id, BOT_HOUSE_CDB_YEARS
        )
        if asset is None or asset.player_cap is None:
            return
        amount = house_cdb_amount(
            annual_index_rate(IndicatorSeries.SELIC, day),
            monthly_average_rate(IndicatorSeries.SELIC, day, SELIC_AVERAGE_MONTHS),
            asset.player_cap - self._applied(player.client_id, asset),
            reserve,
        )
        # O caixa que a reserva enxerga é o que um débito alcança; a compra sai do caixa de fato
        amount = round_cents(
            min(amount, self.get_cash(player.client_id)), ROUND_HALF_EVEN
        )
        if amount <= 0:
            return
        self._buy_fixed_income(player.client_id, asset, amount)

    def _run_freelancer_policy(
        self, player: PlayerDTO, budget: LifeBudget, day: date, macro: MacroMonth
    ) -> None:
        """O Autônomo-bot reajusta o preço uma vez por ano pelo IPCA de 12 meses, com 5% a mais quando o desemprego está abaixo do neutro, dentro da faixa e pelas mesmas ações dos jogadores."""
        if self._profession_of(player.id) is not Profession.FREELANCER:
            return
        state = self._mechanic_state_of(player.id)
        if not isinstance(state, FreelancerState) or not price_due(
            state, self.settings.start_date, day
        ):
            return
        target = policy_price(
            budget.price_on(day),
            annual_index_rate(IndicatorSeries.IPCA, day),
            macro.unemployment,
            NEUTRAL_UNEMPLOYMENT,
        )
        low, high = budget.price_range_on(day)
        self.set_price(player, min(max(target, low), high))

    def _gdp_quarters(self, day: date) -> list[Decimal]:
        """O PIB de 12 meses de cada trimestre fechado até `day`, em ordem: o do último mês de cada trimestre, que o jogador vê no indicador."""
        return [
            month.growth
            for month in self._macro.months_until(day)
            if month.month_end.month % MONTHS_PER_QUARTER == 0
        ]

    def _run_entrepreneur_policy(
        self, player: PlayerDTO, budget: LifeBudget, day: date
    ) -> None:
        """O Empreendedor-bot reinveste 30% com o PIB de 12 meses acima do neutro e nada abaixo, e vende 25% do capital uma vez por recessão de dois trimestres negativos, pelas mesmas ações dos jogadores."""
        if self._profession_of(player.id) is not Profession.ENTREPRENEUR:
            return
        state = self._mechanic_state_of(player.id)
        if not isinstance(state, EntrepreneurState):
            return
        share = policy_reinvest_share(
            budget.growth_on(day), DRIVER_CURVES[IncomeDriver.GDP].neutral
        )
        if share != state.reinvest_share:
            state = self.set_reinvest_share(player, share)
        quarters = self._gdp_quarters(day)
        sold = isinstance(state, EntrepreneurState) and policy_sale_due(state, quarters)
        if sold:
            state = self.sell_capital(player, BOT_SELL_SHARE)
        if isinstance(state, EntrepreneurState):
            marked = policy_recession_flag(state, quarters, sold)
            if marked is not state:
                self._profession_book.save_state(player.id, marked)

    def _run_retiree_policy(self, player: PlayerDTO, day: date) -> None:
        """O Aposentado-bot resgata o saldo inteiro na faixa de menor IR e converte metade do saldo uma vez, no primeiro mês com o juro real acima de 6% ao ano, pelas mesmas ações dos jogadores."""
        if self._profession_of(player.id) is not Profession.RETIREE:
            return
        state = self._mechanic_state_of(player.id)
        if not isinstance(state, RetireeState):
            return
        redeem = policy_redeem_amount(state, day)
        if redeem is not None:
            self.redeem_pension(player, redeem)
            return
        rate, _, _ = self._pension_real_rate(day)
        convert = policy_convert_amount(state, rate)
        if convert is not None:
            self.convert_pension(player, convert)

    @synchronized
    def enroll_course(self, player: PlayerDTO) -> MechanicState:
        """Matricula o jogador do Auxílio no curso técnico, pelo mesmo caminho das ações da mecânica."""
        if self._profession_of(player.id) is not Profession.WELFARE:
            raise ConflictError("Só quem vive do Auxílio faz o curso técnico.")
        return self.apply_profession_action(player, EnrollCourse())

    @synchronized
    def enroll_step(self, player: PlayerDTO, step: AcademicStep) -> MechanicState:
        """Matricula o Recém-formado no degrau da escada acadêmica, pelo mesmo caminho das ações da mecânica."""
        if self._profession_of(player.id) is not Profession.NEW_GRADUATE:
            raise ConflictError("Só o Recém-formado sobe a escada acadêmica.")
        if step is AcademicStep.GRADUATION:
            raise ConflictError("A graduação já vem concluída no início da carreira.")
        return self.apply_profession_action(
            player, EnrollStep(kind=f"{ENROLL_PREFIX}{step.value.lower()}")
        )

    @synchronized
    def leave_home(self, player: PlayerDTO) -> MechanicState:
        """O Recém-formado sai da casa dos pais: a despesa volta ao normal, sem volta."""
        state = self._state_of(player.id, GraduateState)
        if state is None:
            raise ConflictError("Só o Recém-formado mora com os pais.")
        start = self._profession_periods(player.id)[-1].start
        if state.left_home_on is None and not lives_with_parents(
            start, None, self._current_date
        ):
            raise ConflictError(
                "O desconto da casa dos pais já acabou: a despesa já voltou ao normal."
            )
        return self.apply_profession_action(player, LeaveHome())

    def _conclude_steps(self, players: list[PlayerDTO], day: date) -> None:
        """Na virada do mês em que os meses do degrau fecham, ele conclui: nasce o trecho novo da curva, sem salto, e a conclusão vai ao histórico da vida."""
        for player in players:
            state = self._state_of(player.id, GraduateState)
            if state is None or state.current is None:
                continue
            if not step_concluded(state.current.enrolled_on, state.current.step, day):
                continue
            if self._life is None:
                continue
            budget = self._life_budget(self._life, player.id)
            self._profession_book.save_state(
                player.id,
                conclude_step(state, day, budget.multiple_on(day), budget.career_end),
            )
            self._engine.record_profession_action(
                player.client_id, f"{CONCLUDE_PREFIX}{state.current.step.value.lower()}"
            )

    def _run_graduate_policy(
        self, player: PlayerDTO, budget: LifeBudget, day: date, macro: MacroMonth
    ) -> None:
        """O Recém-formado-bot sobe o degrau seguinte só quando o que sobra da partida o paga, pela mesma ação dos jogadores."""
        state = self._state_of(player.id, GraduateState)
        if state is None:
            return
        step = policy_step(
            state,
            day,
            self.settings.end_date,
            budget.multiple_on,
            budget.base_income_on(day),
            inheritance_rate(self.settings.inflation_adjusted),
            macro.unemployment > NEUTRAL_UNEMPLOYMENT,
            budget.career_end,
        )
        if step is not None:
            self.enroll_step(player, step)

    def _conclude_courses(self, players: list[PlayerDTO], day: date) -> None:
        """Na virada do mês em que os 12 meses fecham, o curso técnico conclui: o jogador vira CLT e o Pé-de-Meia cai no caixa pela regra de saída."""
        for player in players:
            state = self._state_of(player.id, WelfareState)
            if (
                state is not None
                and state.course_enrolled_on is not None
                and course_concluded(state.course_enrolled_on, day)
            ):
                self.switch_profession(player, Profession.CLT)

    def _run_welfare_month(
        self, player: PlayerDTO, budget: LifeBudget, day: date
    ) -> None:
        """
        A virada do mês do Auxílio, antes da renda do mês cair: o Pé-de-Meia recebe o
        depósito da sobra do mês que fechou, e o patrimônio líquido de hoje fica
        guardado como o início do mês que abre. O dinheiro é do governo: o caixa não muda.
        """
        state = self._state_of(player.id, WelfareState)
        if state is None:
            return
        turn = month_turn(
            state,
            self._engine.liquid_wealth(player.client_id),
            budget.net_salary_on(day),
            budget.levers_on(day).welfare_spending,
        )
        self._profession_book.save_state(player.id, turn.state)

    def _run_welfare_savings(self, players: list[PlayerDTO]) -> None:
        """
        No fim do pregão, depois do juro do cheque especial: o caixa negativo do dia
        marca o período, e a data de liberação do Pé-de-Meia paga o saldo inteiro ou
        o adia, pela marca. Os dois casos entram no histórico da vida.
        """
        day = self._current_date
        start = self.settings.start_date
        for player in players:
            state = self._state_of(player.id, WelfareState)
            if state is None:
                continue
            marked = mark_negative_cash(state, self.get_cash(player.client_id))
            if release_due(marked, start, day):
                result = release(marked, start, day)
                self._profession_book.save_state(player.id, result.state)
                if result.postponed and marked.balance > 0:
                    self._engine.record_profession_action(
                        player.client_id, SAVINGS_POSTPONED
                    )
                elif result.released > 0:
                    self._engine.record_profession_action(
                        player.client_id, SAVINGS_RELEASED, result.released
                    )
            elif marked is not state:
                self._profession_book.save_state(player.id, marked)

    def _run_broker_month(self, players: list[PlayerDTO], day: date) -> None:
        """
        Na virada do mês cada Corretor, e cada Administrador, guarda o volume que a sala
        negociou no mês civil que fechou e quantos dividem a comissão: os Corretores mais
        os Administradores no setor Corretor. A comissão desse mês entra com o salário de
        hoje. O volume vem dos eventos já gravados, até o dia anterior.
        """
        holders = [
            (player, state)
            for player in players
            if (
                state := self._state_of(player.id, BrokerState)
                or self._state_of(player.id, AdministratorState)
            )
            is not None
        ]
        if not holders:
            return
        sharing = sum(
            1
            for _, state in holders
            if isinstance(state, BrokerState) or state.sector is Profession.BROKER
        )
        volume = repository.event.get_traded_volume(
            self.settings.id, previous_month_start(day), day.replace(day=1)
        )
        for player, state in holders:
            if isinstance(state, AdministratorState):
                updated = with_broker_volume(state, volume, sharing)
            else:
                updated = state.model_copy(
                    update={"volume": volume, "brokers": sharing}
                )
            self._profession_book.save_state(player.id, updated)

    @synchronized
    def switch_sector(self, player: PlayerDTO, sector: Profession) -> MechanicState:
        """O Administrador começa a troca para o setor, pelo mesmo caminho das ações da mecânica."""
        if self._state_of(player.id, AdministratorState) is None:
            raise ConflictError("Só o Administrador troca de setor.")
        if sector not in SECTORS:
            raise ConflictError("Esse setor não existe para o Administrador.")
        return self.apply_profession_action(
            player, SwitchSector(kind=f"{SECTOR_PREFIX}{sector.value.lower()}")
        )

    @synchronized
    def enroll_exam(self, player: PlayerDTO) -> MechanicState:
        """O Administrador se inscreve no concurso para Servidor, que só aceita inscrição no mês do edital."""
        if self._state_of(player.id, AdministratorState) is None:
            raise ConflictError("Só o Administrador presta o concurso.")
        if not self._exam_open(self._current_date):
            raise ConflictError("Não há edital aberto neste mês.")
        return self.apply_profession_action(player, EnrollExam())

    def _exam_open(self, day: date) -> bool:
        """Se há edital aberto no mês: abril e outubro; julho só quando o gasto do governo no dia 1º passa do normal. Sem governo na sala não há edital extra."""
        government = self._government
        extra = (
            government is not None
            and day.month == EXTRA_EXAM_MONTH
            and government.spending_on(day.replace(day=1)) > BASE_SPENDING
        )
        return exam_open(day, extra)

    def _run_administrator_month(self, players: list[PlayerDTO], day: date) -> None:
        """
        Na virada do mês, antes de montar os orçamentos, a troca de setor que chegou ao
        fim entra no setor novo e o concurso que fechou os meses de estudo sai: o
        aprovado vira Servidor e o reprovado volta ao setor com a inscrição livre.
        """
        for player in players:
            state = self._state_of(player.id, AdministratorState)
            if state is None:
                continue
            if switch_due(state, day):
                self._profession_book.save_state(player.id, conclude_switch(state))
                continue
            if not exam_due(state, day) or state.exam_enrolled_on is None:
                continue
            passed = state.exam_approved or exam_passed(
                self._random_seed, player.id, state.exam_enrolled_on
            )
            if player.kind != PlayerKind.BOT:
                notify(
                    "exam_result",
                    ExamResultEventDTO(event_date=day, passed=passed).to_json(),
                    to=player.client_id,
                )
            if not passed:
                self._profession_book.save_state(player.id, clear_exam(state))
            if player.kind != PlayerKind.BOT:
                self._engine.record_profession_action(
                    player.client_id, EXAM_PASSED if passed else EXAM_FAILED
                )
            if passed:
                self.switch_profession(player, Profession.PUBLIC_SERVANT)

    def _grow_administrator_experience(self, players: list[PlayerDTO]) -> None:
        """Depois do pagamento do mês, soma o mês trabalhado ao setor atual do Administrador; o mês da troca não soma."""
        for player in players:
            state = self._state_of(player.id, AdministratorState)
            if state is not None:
                self._profession_book.save_state(player.id, grow_experience(state))

    def _run_administrator_policy(
        self, player: PlayerDTO, budget: LifeBudget, day: date
    ) -> None:
        """O Administrador-bot troca de setor quando outro rende mais de 20% acima do atual, já sênior, e presta o concurso quando o Servidor paga mais; as duas pelas mesmas ações dos jogadores."""
        state = self._state_of(player.id, AdministratorState)
        if state is None:
            return
        sector = policy_sector(
            state, lambda option: budget.sector_income_on(option, day)
        )
        if sector is not None:
            self.switch_sector(player, sector)
            return
        servant = (
            budget.for_profession(Profession.PUBLIC_SERVANT)
            .with_mechanic_state(no_mechanic_state)
            .net_salary_on(day)
        )
        if policy_exam(
            state,
            self._exam_open(day),
            servant,
            budget.sector_income_on(state.sector, day),
        ):
            self.enroll_exam(player)

    def _house_months_issued(self) -> set[date]:
        """Os meses da sala que já têm relatório."""
        if self._house_months is None:
            self._house_months = set(repository.house_report.months(self.settings.id))
        return self._house_months

    def _house_open_ones(self) -> list[HouseRecommendationDTO]:
        """As recomendações da casa que ainda esperam o desfecho."""
        if self._house_open is None:
            self._house_open = repository.house_report.open_before(
                self.settings.id, date.max
            )
        return self._house_open

    def _house_report_of(self, month: date) -> HouseReportDTO:
        """O relatório do mês, como foi guardado."""
        items = repository.house_report.of_month(self.settings.id, month)
        return HouseReportDTO(month=month, issued_on=items[0].issued_on, items=items)

    @synchronized
    def get_house_picks(self, client_id: UUID) -> list[HousePickDTO]:
        """A ação e o lado de cada recomendação do relatório vigente; só o Corretor vê, e quem não é recebe a lista vazia."""
        player_id = UserManager.get_player_id(client_id)
        if (
            not self.settings.uses_professions
            or self._profession_of(player_id) is not Profession.BROKER
        ):
            return []
        months = self._house_months_issued()
        if not months:
            return []
        return picks_of(repository.house_report.of_month(self.settings.id, max(months)))

    def _run_house_report(
        self, players: list[PlayerDTO], candles: list[CandleDTO]
    ) -> None:
        """
        No fim do pregão, depois da gravação do dia: o desfecho das recomendações em
        aberto com a máxima, a mínima e o fechamento de hoje e, no 5º dia útil do mês, o
        relatório da casa da sala, que o Corretor-bot já age no mesmo dia. O relatório
        guardado nunca é recalculado.
        """
        if not self.settings.uses_professions:
            return
        day = self._current_date
        reports = repository.house_report
        verdicts = verdicts_of(
            self._house_open_ones(), candles, day, next_business_day(day)
        )
        if verdicts:
            reports.resolve(verdicts, day)
            self._house_open = [
                item for item in self._house_open_ones() if item.id not in verdicts
            ]
        month = day.replace(day=1)
        if day == report_day(month) and month not in self._house_months_issued():
            self._issue_house_report(players, candles, day, month)
        self._run_broker_bot_sales(players, day)

    def _issue_house_report(
        self, players: list[PlayerDTO], candles: list[CandleDTO], day: date, month: date
    ) -> None:
        """Sorteia o relatório do mês entre as ações negociadas hoje, guarda e avisa os Corretores."""
        tradable = tradable_today(candles, day)
        if not tradable:
            return
        future = repository.stock.get_highs_lows_between(
            [candle.ticker for candle in tradable],
            day,
            horizon_end(day, self.settings.end_date),
            self.settings.id,
        )
        drafts = draw_report(
            str(self._random_seed),
            day,
            self.settings.end_date,
            candidates_of(tradable, future),
        )
        if not drafts:
            return
        items = repository.house_report.insert_report(
            self.settings.id, month, day, drafts
        )
        self._house_months_issued().add(month)
        self._house_open = [*self._house_open_ones(), *items]
        for player in players:
            if (
                player.kind == PlayerKind.BOT
                or self._state_of(player.id, BrokerState) is None
            ):
                continue
            notify(
                "house_report_issued",
                HouseReportIssuedEventDTO(month=month, issued_on=day).to_json(),
                to=player.client_id,
            )
        self._run_broker_bot_buys(players, day, items)

    def _run_broker_bot_buys(
        self, players: list[PlayerDTO], day: date, items: list[HouseRecommendationDTO]
    ) -> None:
        """
        No dia do relatório o Corretor-bot compra as recomendações de compra com 20% do
        patrimônio (até o caixa livre), em partes iguais, por valor e pelo mesmo caminho das ordens dos
        jogadores; a quantidade que entrou de cada uma fica no estado dele para a venda
        no prazo. As recomendações de venda ele ignora.
        """
        buys = bot_buys(items)
        if not buys:
            return
        for player in players:
            state = self._state_of(player.id, BrokerState)
            if player.kind != PlayerKind.BOT or state is None:
                continue
            sheet = self._engine.balance_sheet(player.client_id)
            each = bot_budget_each(
                sheet.total_equity + sheet.total_fixed + sheet.total_cash,
                sheet.total_cash,
                len(buys),
            )
            if each <= 0:
                continue
            bought = dict(state.bought)
            for item in buys:
                order = MarketOrder(
                    placed_on=day,
                    client_id=player.client_id,
                    ticker=item.ticker,
                    size=Decimal(0),
                    action=OrderAction.BUY,
                    budget=each,
                )
                try:
                    self.create_order(order, by_policy=True)
                except (ConflictError, UnprocessableEntityError, InsufficentCashError):
                    continue
                # A compra por valor fecha com o tamanho que executou
                if order.size > 0:
                    bought[str(item.id)] = order.size
            self._profession_book.save_state(
                player.id, state.model_copy(update={"bought": bought})
            )

    def _run_broker_bot_sales(self, players: list[PlayerDTO], day: date) -> None:
        """O Corretor-bot vende o que comprou de cada recomendação no último pregão do prazo dela."""
        next_day = next_business_day(day)
        for player in players:
            state = self._state_of(player.id, BrokerState)
            if player.kind != PlayerKind.BOT or state is None or not state.bought:
                continue
            recommendations = repository.house_report.by_ids(
                [int(key) for key in state.bought]
            )
            bought = dict(state.bought)
            for key, quantity in state.bought.items():
                item = recommendations.get(int(key))
                if item is not None and next_day <= item.deadline:
                    continue
                if item is not None:
                    free = self._engine.broker.get_available_position(
                        player.client_id, item.ticker
                    )
                    size = min(quantity, free)
                    if size > 0:
                        try:
                            self.create_order(
                                MarketOrder(
                                    placed_on=day,
                                    client_id=player.client_id,
                                    ticker=item.ticker,
                                    size=size,
                                    action=OrderAction.SELL,
                                ),
                                by_policy=True,
                            )
                        except ConflictError:
                            continue
                        except UnprocessableEntityError:
                            pass
                del bought[key]
            if bought != state.bought:
                self._profession_book.save_state(
                    player.id, state.model_copy(update={"bought": bought})
                )

    def _run_welfare_policy(self, player: PlayerDTO, day: date) -> None:
        """O Auxílio-bot se matricula no curso técnico no primeiro mês da partida com 10 anos ou mais, pela mesma ação dos jogadores."""
        state = self._state_of(player.id, WelfareState)
        if state is not None and policy_enroll(
            state, self.settings.start_date, self.settings.end_date
        ):
            self.enroll_course(player)

    def _run_pension_month(self, player: PlayerDTO, day: date) -> None:
        """O saldo da previdência no pagamento do mês: rende o CDI menos 1% ao ano, sem IR."""
        state = (
            self._mechanic_state_of(player.id)
            if self.settings.uses_professions
            else None
        )
        if not isinstance(state, RetireeState):
            return
        self._profession_book.save_state(
            player.id,
            pay_pension_month(state, annual_index_rate(IndicatorSeries.CDI, day)),
        )

    def _run_capital_month(
        self, player: PlayerDTO, budget: LifeBudget, day: date, profit: Decimal
    ) -> None:
        """
        O capital da empresa no pagamento do mês: o rendimento sobre o capital do dia
        (positivo no caixa, negativo no capital) e a fração do lucro `profit` que sai do
        caixa para o capital.
        """
        state = (
            self._mechanic_state_of(player.id)
            if self.settings.uses_professions
            else None
        )
        if not isinstance(state, EntrepreneurState):
            return
        paid, reinvested, income = pay_month(state, budget.growth_on(day), profit)
        self._profession_book.save_state(player.id, paid)
        if income > 0:
            self._engine.pay_capital_income(player.client_id, income)
        if reinvested > 0:
            self._engine.reinvest_profit(player.client_id, reinvested)

    def _run_exporter_policy(
        self, player: PlayerDTO, day: date, macro: MacroMonth
    ) -> None:
        """O Exportador-bot ajusta o mix pelo dólar e pelo PIB de 12 meses e trava o dólar acima da média, pelas mesmas ações dos jogadores."""
        if self._profession_of(player.id) is not Profession.EXPORTER:
            return
        state = self._mechanic_state_of(player.id)
        if not isinstance(state, ExporterState):
            return
        target = mix_target(self._dollar_change_on(day), macro.growth)
        if target != state.export_share and mix_change_allowed(state, day):
            state = self.set_export_mix(player, target)
        dollar_start = self._dollar_history_start()
        turn_dollars = [
            self._engine.dollar_on(turn)
            for turn in month_turns(day, BOT_DOLLAR_AVERAGE_MONTHS)
            if dollar_start is not None and turn >= dollar_start
        ]
        if isinstance(state, ExporterState) and lock_wanted(
            state, self._engine.dollar_on(day), turn_dollars
        ):
            self.lock_exchange(player, BOT_LOCK_SHARE, BOT_LOCK_MONTHS)

    def _dollar_history_start(self) -> date | None:
        """O primeiro dia da série do dólar; antes dele o motor devolve paridade, que não entra na média do bot."""
        return repository.economic.get_history(IndicatorSeries.PTAX, stored=True).start

    def _run_exchange_lock_month(
        self, player: PlayerDTO, budget: LifeBudget, day: date, salary_paid: bool
    ) -> None:
        """
        O pagamento do mês com a trava de câmbio: soma o que a trava rendeu e conta o
        mês; no último pagamento a trava vence e o histórico registra o fim.
        """
        state = self._state_of(player.id, ExporterState)
        if state is None or state.lock is None or not salary_paid:
            return
        lock = state.lock
        state, ended = after_payment(state, budget.lock_gain_on(day))
        self._profession_book.save_state(player.id, state)
        if ended:
            self._engine.record_profession_action(
                player.client_id,
                EXCHANGE_LOCK_ENDED,
                profession_detail=ProfessionDetailDTO(
                    locked_dollar=lock.locked_dollar,
                    spot_dollar=self._engine.dollar_on(day),
                ),
            )

    def _house_cdb_caps(self, day: date) -> dict[UUID, Decimal]:
        """O teto do CDB da casa de cada Bancário da partida: um salário líquido do mês de `day`."""
        if self._life is None or not self.settings.uses_professions:
            return {}
        caps: dict[UUID, Decimal] = {}
        for player in self._participants():
            if self._profession_of(player.id) is not Profession.BANKER:
                continue
            salary = self._life_budget(self._life, player.id).net_salary_on(day)
            if salary > 0:
                caps[player.client_id] = salary
        return caps

    def _run_payroll_policy(
        self, player: PlayerDTO, budget: LifeBudget, day: date
    ) -> None:
        """O Servidor-bot contrata o consignado com o Ibovespa fundo e o quita na volta ao topo, pelo mesmo serviço das rotas dos jogadores."""
        if self._profession_of(player.id) is not Profession.PUBLIC_SERVANT:
            return
        book = self._engine.credit_book
        loans = book.payroll_loans(player.client_id)
        move = payroll_policy(stocks_drawdown(day), bool(loans))
        if move is PayrollMove.TAKE:
            margin = book.payroll_margin(player.client_id, budget.net_salary_on(day))
            amount = payroll_amount(margin, book.payroll_rate(day))
            if amount > 0:
                try:
                    self.contract_payroll(
                        player, player.client_id, amount, PAYROLL_TERM_MONTHS
                    )
                except ConflictError:
                    # O banco recusa o que passa da margem ou do limite de dívida: o bot fica sem o consignado no mês e decide de novo na virada seguinte
                    return
        elif move is PayrollMove.PAY_OFF:
            for loan in loans:
                self._engine.cover_before_debit(
                    player.client_id,
                    loan.payoff_on(day),
                    CashflowEventType.LOAN_PAYMENT,
                )
                try:
                    self.payoff_loan(player, player.client_id, loan.loan_id)
                except InsufficentCashError:
                    # Sem caixa nem renda fixa para vender, a quitação fica para o mês seguinte
                    return

    def _locked_assets_of(self, client_id: UUID) -> list[LockedAssetDTO]:
        """Os patrimônios travados da conta `client_id`, que entram no patrimônio dela; só o jogador com mecânica tem."""
        player = UserManager.get_player(client_id)
        if player is None or not self.settings.uses_professions:
            return []
        return self._locked_assets_for(player.id)

    def _locked_assets_for(self, player_id: int) -> list[LockedAssetDTO]:
        """Os patrimônios travados do jogador: os da mecânica e, no Locador, o valor dos imóveis pelo IVG-R de hoje."""
        state = self._mechanic_state_of(player_id)
        assets = state.locked_assets
        if not isinstance(state, LandlordState):
            return assets
        day, start = self._current_date, self.settings.start_date
        properties = self._property_book.of(player_id)
        value = sum((value_of(item, start, day) for item in properties), Decimal(0))
        if value <= 0:
            return assets
        count = len(properties)
        return [
            *assets,
            LockedAssetDTO(
                kind=LockedAssetKind.REAL_ESTATE,
                value=value,
                exit_rule=LOCKED_EXITS[LockedAssetKind.REAL_ESTATE].rule,
                note=(
                    f"{count} {'imóvel' if count == 1 else 'imóveis'} pelo preço do IVG-R · "
                    f"vender leva até 1 mês e custa {PROPERTY_COST_RATE:.0%}"
                ),
            ),
        ]

    def _end_overtime_in_recession(self, players: list[PlayerDTO], day: date) -> None:
        """
        Na virada do mês, a hora extra ligada acaba sozinha se o PIB de 12 meses ficou
        negativo, e a que a recessão desligou avisa o jogador quando volta a ser possível;
        os dois casos entram no histórico.
        """
        macro = self._macro.latest(day)
        for player in players:
            state = self._state_of(player.id, CltState)
            if state is None:
                continue
            if overtime_ends_with_recession(state, macro):
                self._profession_book.save_state(player.id, end_overtime(state))
                self._engine.record_profession_action(player.client_id, OVERTIME_ENDED)
            elif overtime_returns(state, macro):
                self._profession_book.save_state(
                    player.id, clear_overtime_waiting(state)
                )
                if player.kind == PlayerKind.BOT:
                    continue
                self._engine.record_profession_action(
                    player.client_id, OVERTIME_AVAILABLE
                )
                notify(
                    "overtime_available",
                    OvertimeAvailableEventDTO(event_date=day).to_json(),
                    to=player.client_id,
                )

    def _run_fgts_month(
        self, player: PlayerDTO, budget: LifeBudget, day: date, salary_paid: bool
    ) -> None:
        """O FGTS do mês: o saldo rende com a TR e, com o salário pago, recebe o depósito sobre o bruto da renda de CLT."""
        state = self._state_of(player.id, CltState)
        if state is None:
            return
        tr = last_known_rate(IndicatorSeries.TR, day)
        gross = (
            budget.salary_on(day) if budget.presidency_multiple is None else Decimal(0)
        )
        self._profession_book.save_state(
            player.id,
            after_month(
                state,
                gross,
                Decimal(0) if tr is None else from_percent(tr),
                salary_paid,
            ),
        )

    def _pay_out_fgts(self, player: PlayerDTO) -> None:
        """Na demissão sorteada o saldo do FGTS e a multa caem no caixa, a conta recomeça do zero e a hora extra desliga."""
        state = self._state_of(player.id, CltState)
        if state is None:
            return
        reset, payout = after_layoff(state)
        self._profession_book.save_state(player.id, reset)
        if payout > 0:
            self._engine.withdraw_fgts(player.client_id, payout)

    def party_abbrs(self) -> frozenset[str]:
        """As siglas dos partidos da partida; vazio sem o Governo & Política."""
        return (
            frozenset() if self._government is None else self._government.party_abbrs()
        )

    def _bankers_of_offers(self) -> list[UUID]:
        """Os jogadores que são Banqueiros de ofertas na partida."""
        if self._offer_bankers is None:
            professions = repository.profession.current(self.settings.id)
            self._offer_bankers = [
                player.client_id
                for player in self._participants()
                if professions[player.id] is Profession.OFFERS_BANKER
            ]
        return self._offer_bankers

    def _charge_overdraft(self, players: list[PlayerDTO]):
        rate = _overdraft_rate(self._current_date)
        for player in players:
            interest = overdraft_interest(self.get_cash(player.client_id), rate)
            if interest > 0:
                self._engine.charge_overdraft_interest(player.client_id, interest)

    @synchronized
    def get_life_status(self, client_id: UUID) -> LifeStatusDTO | None:
        """A vida financeira de `client_id` hoje; None sem a expansão Vida e profissão."""
        if self._life is None:
            return None
        day = self._current_date
        seed, per_year = self._random_seed, self.settings.unexpected_per_year
        start = self.settings.start_date
        player_id = UserManager.get_player_id(client_id)
        budget = self._life_budget(self._life, player_id)
        forced = self._forced_layoffs_of(player_id)
        loss = budget.income_loss()
        expense = budget.expense_on(day)
        cash = self.get_cash(client_id)
        rate = _overdraft_rate(day)
        # A reserva soma o caixa e a liquidez diária líquida, e nunca fica negativa
        positions = list(self.get_fixed_positions(client_id).values())
        policy = self._tax_policy()
        daily_liquidity = total_redeemable(
            positions, day, policy, self._engine.fixed_quotes()
        )
        reserve = max(cash + daily_liquidity, Decimal(0))
        reserve_cash = max(cash, Decimal(0))
        return LifeStatusDTO(
            monthly_salary=budget.net_salary_on(day),
            monthly_expense=expense,
            salary_skipped_by=layoff_in(
                seed,
                day.replace(day=1) - timedelta(days=1),
                per_year,
                start,
                self.settings.life_events,
                layoff_factor_on=self._layoff_factor_for(budget),
                frequencies=self.settings.life_frequencies,
                forced=forced,
            )
            if loss is not None
            else None,
            next_salary_skipped_by=layoff_in(
                seed,
                day,
                per_year,
                start,
                self.settings.life_events,
                until=day,
                layoff_factor_on=self._layoff_factor_for(budget),
                frequencies=self.settings.life_frequencies,
                forced=forced,
            )
            if loss is not None
            else None,
            goal=budget.goal_on(day)
            if self.settings.game_type.has_independence_goal
            else None,
            inflation_adjusted=self.settings.inflation_adjusted,
            withdrawal_rate=self.settings.withdrawal_rate,
            unexpected_per_year=per_year,
            overdraft_monthly_rate=rate,
            overdraft_daily_interest=overdraft_interest(cash, rate),
            reserve_months=reserve / expense,
            reserve_cash=reserve_cash,
            reserve_daily_liquidity=reserve - reserve_cash,
            cover_with_treasury=UserManager.cover_with_treasury(client_id),
            **self._profession_status(budget, day),
        )

    def _profession_status(self, budget: LifeBudget, day: date) -> dict:
        """O que a profissão do jogador sente no dia; vazio com salário igual."""
        if not self.settings.uses_professions:
            return {}
        rule = budget.rule
        levers = budget.levers_on(day)
        raised = rule.real_raise in (RealRaise.SERVANTS, RealRaise.RETIREES)
        return {
            "profession": budget.profession,
            "income_loss": budget.income_loss(),
            "health_multiple": budget.health_multiple,
            "tax": rule.tax,
            "tax_rate": budget.tax_rate_on(day),
            "tax_reference": budget.tax_reference(),
            "real_raise": levers.real_raise_of(rule.real_raise) if raised else None,
            "welfare_spending": levers.welfare_spending
            if rule.benefit_multiple > 0
            else None,
            "driver": rule.driver,
            "driver_value": budget.driver_value_on(day),
        }

    @synchronized
    def get_life_history(self, client_id: UUID) -> list[LifeHistoryRowDTO]:
        """O histórico da vida financeira de `client_id`: os eventos de caixa e, na ordem das datas, as mudanças do orçamento com a origem na economia."""
        events = repository.event.get_cashflow_events(
            self.settings.id, UserManager.get_player_id(client_id)
        )
        if self._life is None:
            return build_life_history(events, self.settings.life_events)
        player_id = UserManager.get_player_id(client_id)
        periods = self._profession_periods(player_id)
        changes: list[BudgetChange] = []
        history_periods: list[HistoryPeriod] = []
        for index, period in enumerate(periods):
            following = periods[index + 1].start if index + 1 < len(periods) else None
            # Só o trecho atual tem o estado da mecânica; os anteriores são de outra profissão
            budget = self._with_party(
                self._life.for_profession(period.profession), player_id
            ).with_profession_start(period.start)
            if following is None:
                budget = self._with_mechanic(budget, player_id)
            changes += budget_changes(
                budget,
                self._current_date if following is None else following,
                _overdraft_rate,
                since=None if index == 0 else period.start,
            )
            history_periods.append(
                HistoryPeriod(
                    period.start,
                    period.profession if self.settings.uses_professions else None,
                    budget.income_loss(),
                )
            )
        return build_life_history(
            events,
            self.settings.life_events,
            changes,
            lambda day: self._macro.latest(day).unemployment,
            history_periods,
        )

    def _announce_statement_news(self) -> None:
        """Cada jogador com lançamento novo no extrato recebe só a contagem; a lista ele relê quando quiser."""
        for client_id, count in self._engine.take_statement_news().items():
            player = UserManager.get_player(client_id)
            if player is None or player.kind == PlayerKind.BOT:
                continue
            notify(
                "statement_update",
                StatementUpdateEventDTO(count=count).to_json(),
                to=client_id,
            )

    @synchronized
    def _flush_cashflow_buffer(self) -> None:
        """Grava os lançamentos que o pregão ainda segura; sob o lock da partida, o tick não escreve junto."""
        EventManager.flush()

    def _statement_portfolio(self, client_id: UUID) -> int:
        """A carteira pessoal do jogador, com os lançamentos pendentes já gravados."""
        self._flush_cashflow_buffer()
        return UserManager.get_player_id(client_id)

    def get_statement_page(
        self,
        client_id: UUID,
        chosen: StatementFilter,
        offset: int,
        limit: int,
        as_of_id: int | None = None,
    ) -> StatementPageDTO:
        """Uma página do extrato do jogador; ler do começo zera a contagem de lançamentos novos."""
        player_id = self._statement_portfolio(client_id)
        if offset == 0:
            self._engine.clear_statement_news(client_id)
        page = repository.statement.page(
            self.settings.id, player_id, chosen, offset, limit, as_of_id
        )
        names = {event.key.value: event for event in self.settings.life_events}
        profession = (
            self._profession_of(UserManager.get_player_id(client_id))
            if self.settings.uses_professions
            else None
        )

        def detail(row: StatementRowDTO) -> str | None:
            kind = names.get(row.detail or "")
            if kind is None or row.event_type not in UNEXPECTED_TYPES:
                return None
            return life_event_label(kind.key, kind.label, profession)

        return page.model_copy(
            update={
                "items": [
                    row.model_copy(update={"detail": detail(row)}) for row in page.items
                ]
            }
        )

    def get_statement_summary(
        self, client_id: UUID, chosen: StatementFilter
    ) -> StatementSummaryDTO:
        player_id = self._statement_portfolio(client_id)
        return repository.statement.summary(self.settings.id, player_id, chosen)

    def get_statement_facets(self, client_id: UUID) -> StatementFacetsDTO:
        player_id = self._statement_portfolio(client_id)
        return repository.statement.facets(self.settings.id, player_id)

    def _profession_periods(self, player_id: int) -> list[ProfessionPeriodDTO]:
        """Os períodos de profissão do jogador, do mais antigo ao mais novo."""
        return self._profession_book.periods_of(player_id)

    @synchronized
    def get_current_date(self) -> date:
        return self._current_date

    @synchronized
    def next_statistics_update(self) -> date | None:
        """Dia em que as estatísticas fecham o mês de novo; nulo quando a partida acaba antes."""
        turn = next_month_turn(self._current_date)
        return turn if turn <= self.settings.end_date else None

    @synchronized
    def last_statistics_update(self) -> date | None:
        """Dia em que as estatísticas fecharam o mês pela última vez; nulo antes da primeira virada da partida."""
        turn = last_month_turn(self._current_date)
        return turn if turn > self.settings.start_date else None

    def get_current_date_formatted(self) -> str:
        return self._current_date.strftime("%d/%m/%Y")

    @synchronized
    def set_speed(self, speed: int, reason: PauseReason = PauseReason.HOST):
        logger.info("Velocidade da simulação alterada para %sx", speed)
        self._speed = speed
        if speed <= 0:
            self._pause_reason = reason

    def get_speed(self) -> int:
        return self._speed

    def get_pause_reason(self) -> PauseReason | None:
        """O motivo da pausa; nulo com a partida em andamento."""
        return self._pause_reason if self._speed <= 0 else None

    @synchronized
    def get_stocks(self) -> list[CandleDTO]:
        return [
            self._price_impact.apply(stock)
            for stock in self._engine.prices.candles_on(self._current_date)
        ]

    @synchronized
    def get_market(self) -> list[MarketQuoteDTO]:
        """As cotações do dia com os 30 pregões do mini gráfico; o último ponto é o de hoje, com impacto."""
        closes = repository.stock.get_recent_closes(
            self._current_date, SPARKLINE_DAYS, self.settings.id
        )
        classification = self._engine.classification
        state_tickers = (
            self._government.state_companies().state_tickers()
            if self._government
            else set()
        )

        def quote_of(candle: CandleDTO, *, fund: bool) -> MarketQuoteDTO:
            history = closes.get(candle.ticker, [])
            segment = classification.get(candle.ticker)
            return MarketQuoteDTO(
                **candle.model_dump(),
                sparkline=[*history[:-1], candle.close] if history else [candle.close],
                sector=segment.sector if segment else None,
                segment=segment.segment if segment else None,
                state_owned=candle.ticker in state_tickers,
                fund=fund,
            )

        quotes = [quote_of(candle, fund=False) for candle in self.get_stocks()]
        # As cotas de gestora com a oferta aberta ou já negociando; a gestora fechada fica fora
        quotes.extend(
            quote_of(candle, fund=True) for candle in self._listed_fund_candles()
        )
        quotes.extend(
            quote_of(candle, fund=False) for candle in self._listed_share_candles()
        )
        return quotes

    def _listed_fund_candles(self) -> list[CandleDTO]:
        """A última vela de cada cota listada."""
        if self._funds is None:
            return []
        return self._funds.listed_candles(self._current_date)

    def _listed_share_candles(self) -> list[CandleDTO]:
        """A última vela de cada ação de banco e de empresa listada."""
        candles: list[CandleDTO] = []
        if self._banks is not None:
            candles += self._banks.listed_candles(self._current_date)
        if self._companies is not None:
            candles += self._companies.market.listed_candles(self._current_date)
        return candles

    @synchronized
    def get_stock_details(self, ticker: str) -> StockDetailsDTO | None:
        fund = self._funds.find(ticker) if self._funds is not None else None
        # A cota só existe para a partida depois que a gestora abre a oferta
        if fund is not None and not fund.listed:
            return None
        bank = self._banks.market.find(ticker) if self._banks is not None else None
        if bank is not None and not bank.listed:
            return None
        company = (
            self._companies.market.find(ticker) if self._companies is not None else None
        )
        if company is not None and not company.listed:
            return None
        # A cota da gestora encerrada leva à página de consulta dela
        closed = self._funds.closed(ticker) if self._funds is not None else None
        terms = fund.terms if fund is not None else closed
        details = repository.stock.get_stock_details(
            ticker, self._current_date, self.settings.id
        )
        if details is None:
            return None
        # A cota no pregão da estreia ainda não tem vela salva: o preço é o da vela plana do motor
        venture = fund or bank or company
        if venture is not None and not details.history:
            listed = next(
                (
                    c
                    for c in [
                        *self._listed_fund_candles(),
                        *self._listed_share_candles(),
                    ]
                    if c.ticker == ticker
                ),
                None,
            )
            if listed is not None:
                details = details.model_copy(update=listed.model_dump())
        return self._price_impact.apply(details).model_copy(
            update={
                "history": self._price_impact.apply_history(ticker, details.history),
                "fund_id": terms.id if terms is not None else None,
            }
        )

    @synchronized
    def get_portfolio_ticker(self, client_id: UUID, ticker: str) -> PositionDTO:
        positions = self._engine.get_positions(client_id)
        position = positions.get(ticker)
        return (
            self._engine.position_dto(client_id, position)
            if position
            else PositionDTO(
                ticker=ticker,
                size=Decimal(0),
                reserved=Decimal(0),
                total_cost=Decimal(0),
                avg_price=Decimal(0),
                current_price=Decimal(0),
                current_value=Decimal(0),
                return_value=Decimal(0),
                return_pct=Decimal(0),
            )
        )

    @synchronized
    def get_dividends(self, client_id: UUID) -> PortfolioDividendsDTO:
        """Os proventos que o jogador recebeu na partida, até hoje."""
        payments = repository.portfolio.get_dividend_payments(
            self.settings.id, UserManager.get_player_id(client_id)
        )
        return build_portfolio_dividends(payments, self._current_date)

    @synchronized
    def get_asset_corporate_events(
        self, client_id: UUID, ticker: str
    ) -> AssetCorporateEventsDTO | None:
        """Proventos e desdobramentos do ativo até hoje, com o que cada um fez na carteira do jogador."""
        stock = self._engine.stocks.get(ticker)
        if stock is None:
            return None
        player_id = UserManager.get_player_id(client_id)
        position = self._engine.get_positions(client_id).get(ticker)
        last = self._engine.matching_engine.market_data.get_last(ticker)
        return build_asset_events(
            ticker=ticker,
            asset_class=stock.asset_class,
            events=self._engine.corporate_events(
                repository.corporate_event.get_for_stock(
                    stock.id, self._current_date, self.settings.id
                )
            ),
            equity_events=[
                e
                for e in repository.portfolio.get_equity_events(
                    self.settings.id, player_id
                )
                if e.ticker == ticker
            ],
            payments=[
                p
                for p in repository.portfolio.get_dividend_payments(
                    self.settings.id, player_id
                )
                if p.ticker == ticker
            ],
            match_start=self.settings.start_date,
            per_share=self._engine.dividends_per_share(self._current_date).get(
                stock.id, Decimal(0)
            ),
            price=to_decimal(last.close) if last else Decimal(0),
            avg_price=position.avg_price if position and position.size > 0 else None,
        )

    @synchronized
    def get_economic_indicators(self) -> EconomicIndicatorsDTO:
        return EconomicIndicatorsDTO(
            ipca=annual_index_rate(IndicatorSeries.IPCA, self._current_date),
            selic=annual_index_rate(IndicatorSeries.SELIC, self._current_date),
            cdi=annual_index_rate(IndicatorSeries.CDI, self._current_date),
            fed=annual_index_rate(IndicatorSeries.FED_FUNDS, self._current_date),
        )

    @synchronized
    def get_economy_panel(self) -> EconomyPanelDTO:
        return build_economy_panel(
            self.settings.start_date,
            self._current_date,
            self._macro,
            self._government.linked() if self._government is not None else None,
            self._government.economy() if self._government is not None else None,
            self._government.state.measures.values()
            if self._government is not None
            else (),
        )

    @synchronized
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
        preview = self._engine.preview_order(
            client_id,
            ticker,
            action,
            quantity,
            limit_price,
            amount,
            max_size,
            leveraged,
        )
        if action is not OrderAction.BUY:
            # O Fundo Soberano é do governo: a venda dele não paga IR e a prévia vem sem o bloco
            if self._is_sovereign_account(client_id):
                return preview.model_copy(
                    update={
                        "tax": None,
                        "tax_parts": [],
                        "tax_free_cause": None,
                        "month_sales_before": None,
                        "month_sales_after": None,
                        "tax_due_date": None,
                    }
                )
            return preview
        return preview.model_copy(
            update={
                "sovereign": self._sovereign_preview(
                    client_id, ticker, preview.quantity, preview.max_quantity
                )
            }
        )

    @synchronized
    def watch_order_preview(
        self,
        requester: UUID,
        account: int | None,
        ticker: str,
        request: OrderPreviewRequest,
    ) -> OrderPreviewDTO:
        """A prévia de agora; o pedido fica registrado e a prévia nova chega pelo aviso `order_preview:{ticker}`."""
        return self._feed.watch_preview(requester, account, ticker, request)

    @synchronized
    def watch_fixed_income_projection(
        self, requester: UUID, account: int | None, asset_id: str, amount: Decimal
    ) -> FixedIncomeQuoteDTO:
        """A cotação de agora; o valor fica registrado e a cotação nova chega pelo aviso `fixed_income_projection:{id}`."""
        return self._cash_feed.watch_projection(requester, account, asset_id, amount)

    @synchronized
    def watch_indicators(
        self, requester: UUID, ticker: str, request: IndicatorsRequestDTO
    ) -> TechnicalIndicatorsDTO | None:
        """Os indicadores de agora; o pedido fica registrado e o ponto novo chega pelo aviso `indicators_update:{ticker}`."""
        return self._feed.watch_indicators(requester, ticker, request)

    # =========================
    # Opções e contratos futuros
    # =========================

    def _derivatives_refusal(self, client_id: UUID, opening: bool) -> str | None:
        """Por que a conta não opera opções e contratos futuros; com `opening`, por que não abre posição."""
        player = UserManager.get_player(client_id)
        if player is not None and player.kind == PlayerKind.BOT:
            return "Bots não operam opções nem contratos futuros."
        if self._is_sovereign_account(client_id):
            return "O Fundo Soberano não opera opções nem contratos futuros."
        try:
            self._ensure_can_operate(client_id)
        except HTTPException as exc:
            return str(exc.detail)
        fund = None if self._funds is None else self._funds.of_client(client_id)
        if (
            opening
            and fund is not None
            and fund.terms.risk_type is not FundRiskType.MULTIMARKET
        ):
            return (
                "Só a gestora do tipo Multimercado abre posição em opções e "
                "contratos futuros."
            )
        return None

    @synchronized
    def watch_option_series(
        self,
        requester: UUID,
        account: int | None,
        ticker: str,
        strike: Decimal | None = None,
    ) -> OptionSeriesPageDTO:
        """As séries de agora; a tabela nova chega pelo aviso `option_series:{ticker}`."""
        return self._derivative_feed.watch_series(requester, account, ticker, strike)

    @synchronized
    def watch_option_preview(
        self, requester: UUID, account: int | None, order: OptionOrderDTO
    ) -> OptionPreviewDTO:
        """A prévia de agora; a prévia nova chega pelo aviso `option_preview:{ticker}`."""
        return self._derivative_feed.watch_option_preview(requester, account, order)

    @synchronized
    def get_futures(
        self, requester: UUID, account: int | None
    ) -> FutureContractsPageDTO:
        return derivative_views.futures_page(
            self._engine.derivatives, self.acting_client(requester, account)
        )

    @synchronized
    def watch_future_preview(
        self, requester: UUID, account: int | None, order: FutureContractOrderDTO
    ) -> FutureContractPreviewDTO:
        """A prévia de agora; a prévia nova chega pelo aviso `future_contract_preview:{contract}`."""
        return self._derivative_feed.watch_future_preview(requester, account, order)

    @synchronized
    def get_derivative_positions(
        self, requester: UUID, account: int | None
    ) -> DerivativePositionsDTO:
        return derivative_views.positions(
            self._engine.derivatives, self.acting_client(requester, account)
        )

    @synchronized
    def trade_option(
        self, client_id: UUID, order: OptionOrderDTO
    ) -> DerivativePositionsDTO:
        self._engine.derivatives.trade_option(client_id, order)
        return self._after_derivative_trade(client_id, order.ticker)

    @synchronized
    def trade_future(
        self, client_id: UUID, order: FutureContractOrderDTO
    ) -> DerivativePositionsDTO:
        self._engine.derivatives.trade_future(client_id, order)
        return self._after_derivative_trade(client_id, None)

    def _after_derivative_trade(
        self, client_id: UUID, ticker: str | None
    ) -> DerivativePositionsDTO:
        EventManager.flush()
        if self._funds is not None and self._funds.of_client(client_id) is not None:
            self._notify_funds_update()
        self._derivative_feed.traded(client_id, ticker)
        return derivative_views.positions(self._engine.derivatives, client_id)

    def _refresh_order_previews(self) -> None:
        # A varredura roda dentro do lock, como uma operação sincronizada: as consultas
        # dela não disparam a varredura de novo
        self._sync_depth += 1
        try:
            with savepoint():
                self._feed.refresh_previews()
        except Exception:
            logger.exception("Falha ao atualizar as prévias de ordem")
        finally:
            self._sync_depth -= 1

    @synchronized
    def get_orders(self, ticker: str) -> list[OrderDTO]:
        orders = self._engine.matching_engine.order_book.get_orders(ticker)
        return [o.to_dto() for o in orders]

    @synchronized
    def clear_user_cache(self, client_id: UUID) -> None:
        EventManager.flush()
        self._engine.forget(client_id)

    def _pause_for_result(self, reason: PauseReason) -> None:
        """O resultado de um turno pausa a partida para todos, com o dia já apurado."""
        self.set_speed(0, reason)
        simulation_controller.pause()
        notify(
            "speed_update",
            SpeedUpdateEventDTO(speed=0, pause_reason=reason).to_json(),
        )

    def _has_month_changed(self) -> bool:
        current_month = (self._current_date.year, self._current_date.month)

        if self._last_contribution_month != current_month:
            self._last_contribution_month = current_month
            return True

        return False

    def _apply_monthly_contributions(self, players: list[PlayerDTO]):
        if self.settings.monthly_contribution <= 0:
            return

        for player in players:
            self._engine.add_contribution(
                player.client_id, self.settings.monthly_contribution
            )

    def _settle_credit(self, players: list[PlayerDTO], month_changed: bool):
        """
        A nota do mês que fechou vale antes das parcelas do dia, e as parcelas saem
        do caixa antes do IR e do juro do cheque especial.
        """
        credit = self._engine.credit_book
        client_ids = [player.client_id for player in players]
        # As gestoras pagam as parcelas dos empréstimos pelo caixa delas
        if self._funds is not None:
            client_ids += self._funds.client_ids
        if month_changed:
            # A nota lê o histórico da memória do crédito, que tem os snapshots de todos os pregões até o anterior
            credit.close_month(client_ids, self._current_date)
        credit.process_due(client_ids, self._current_date, self._speed)
        credit.monthly_summary(client_ids, self._current_date, self._speed)

    def _leverage_accounts(self, players: list[PlayerDTO]) -> list[UUID]:
        """As contas que alavancam: a de cada participante e a de cada gestora, listada ou não."""
        funds = self._funds.client_ids if self._funds is not None else []
        return [player.client_id for player in players] + funds

    def _called_operations(self, client_ids: list[UUID]) -> dict[UUID, list[str]]:
        """Os ativos chamados ao fechamento anterior, por conta."""
        desk = self._engine.leverage
        called: dict[UUID, list[str]] = {}
        for client_id in client_ids:
            tickers = [call.ticker for call in desk.calls(client_id)]
            if tickers:
                called[client_id] = tickers
        return called

    def _enforce_margin_calls(
        self, called: dict[UUID, list[str]], open_prices: dict[str, Decimal]
    ) -> dict[UUID, list[MarginCutLineDTO]]:
        """
        A chamada do fechamento anterior roda na abertura: a operação cuja parte da conta
        continua abaixo de 30% ao preço de abertura fecha inteira a esse preço, sem travar
        caixa nem renda fixa. O ativo sem candle de abertura hoje segue medido pelo último preço.
        """
        desk = self._engine.leverage
        cuts: dict[UUID, list[MarginCutLineDTO]] = {}
        for client_id, tickers in called.items():
            for ticker in tickers:
                open_price = open_prices.get(ticker)
                status = (
                    desk.status_now(client_id, ticker)
                    if open_price is None
                    else desk.status(client_id, ticker, open_price)
                )
                if status is None or not status.called:
                    continue
                result = desk.closing_result(client_id, ticker, status.price)
                self._engine.broker.force_close(
                    client_id, ticker, status.size, status.price
                )
                cuts.setdefault(client_id, []).append(
                    MarginCutLineDTO(
                        ticker=ticker,
                        side=status.side,
                        quantity=status.size,
                        price=status.price,
                        result=result,
                    )
                )
        return cuts

    def _announce_margin_calls(
        self, players: list[PlayerDTO], cuts: dict[UUID, list[MarginCutLineDTO]]
    ) -> None:
        """Manda a quem opera a conta as operações chamadas ao fechamento de hoje e o que a chamada de ontem fez."""
        desk = self._engine.leverage
        deadline = next_business_day(self._current_date)
        for client_id in self._leverage_accounts(players):
            calls = [
                MarginCallLineDTO(
                    ticker=status.ticker,
                    side=status.side,
                    share=status.share,
                    deadline=deadline,
                    call_price=status.call_price,
                )
                for status in desk.calls(client_id)
            ]
            done = cuts.get(client_id, [])
            if calls or done:
                recipients, account = self._engine.audience(client_id)
                event = MarginCallEventDTO(calls=calls, cuts=done, account=account)
                for recipient in recipients:
                    notify("margin_call", event.to_json(), to=recipient)

    def _collect_income_tax(self, players: list[PlayerDTO]):
        """
        O DARF do mês anterior vence no último dia útil do mês. O evento TAX fica
        datado do vencimento e a retomada começa no dia seguinte ao último evento,
        então cada DARF sai do caixa uma vez só.
        """
        if next_business_day(self._current_date).month == self._current_date.month:
            return

        for player in players:
            months = self._engine.assess_income_tax(player.id)
            darf = next(
                (m.darf_amount for m in months if m.due_date == self._current_date),
                None,
            )
            if darf:
                self._engine.pay_income_tax(player.client_id, darf)

    def _create_daily_snapshots(
        self, players: list[PlayerDTO], month_changed: bool
    ) -> list[StatisticsSnapshotEntryDTO]:
        """
        `statistics_snapshot_update` faz a tela de Estatísticas buscar o histórico
        inteiro de novo, então sai só na virada do mês, depois de o relatório guardado
        do mês anterior sair; `snapshot_update` é um merge por data no cache da
        Carteira e sai todo dia.
        """
        snapshots_payload = self._snapshot_users(players)

        if month_changed:
            self.statistics.clear()
            notify(
                event="statistics_snapshot_update",
                payload=StatisticsSnapshotUpdateEventDTO(
                    snapshots=snapshots_payload
                ).to_json(),
            )
        return snapshots_payload

    def _snapshot_users(
        self, players: list[PlayerDTO]
    ) -> list[StatisticsSnapshotEntryDTO]:
        """Grava o snapshot do dia de `players` de uma vez, avisa a carteira de cada um e devolve as linhas das Estatísticas."""
        snapshots = [self._balance_snapshot(player) for player in players]
        stats = self._daily_stats(snapshots)
        repository.snapshot.upsert_many(self.settings.id, snapshots, stats)
        self._engine.credit_book.record_snapshots(snapshots)
        self._record_standing(players, snapshots, stats)

        entries = []
        for player, snapshot in zip(players, snapshots, strict=True):
            notify(
                event="snapshot_update",
                payload=SnapshotUpdateEventDTO(
                    snapshot=self._history_point(
                        PatrimonialHistoryDTO.model_validate(
                            snapshot.model_dump(
                                include=set(PatrimonialHistoryDTO.model_fields)
                            )
                        ),
                        snapshot.player_id,
                    )
                ).to_json(),
                to=player.client_id,
            )
            entries.append(
                StatisticsSnapshotEntryDTO(
                    player_nickname=player.nickname, snapshot=snapshot
                )
            )
        return entries

    def _record_standing(
        self,
        players: list[PlayerDTO],
        snapshots: list[SnapshotDTO],
        stats: list[DailyStats],
    ) -> None:
        """Grava a classificação do dia na transação dos snapshots, a partir da última linha de cada jogador."""
        today = [
            (player, snapshot, row, self._recent_days[player.id][-1][1])
            for player, snapshot, row in zip(players, snapshots, stats, strict=True)
        ]
        result = self._standing.record(
            self._participants(),
            today,
            self._funds.eliminated if self._funds is not None else {},
            self._portfolio_starting_cash,
        )
        repository.simulation.save_result(self.settings.id, self._current_date, result)

    def _party_standings(self) -> list[PartyRankingDTO]:
        """Os partidos no estado vivo do governo, pelo capital político."""
        if self._government is None:
            return []
        return party_standings(
            self._government.state,
            {player.id: player.nickname for player in self._participants()},
        )

    @synchronized
    def starting_cash_for(self, profession: Profession | None) -> Decimal:
        """O caixa com que quem entra hoje começa: o da profissão, ou o da sala sem profissões."""
        if self._life is None or profession is None:
            return self.settings.starting_cash
        return self._life.for_profession(profession).starting_capital(
            self.settings.starting_cash, self._current_date, self.settings.end_date
        )

    @synchronized
    def add_player(self, player: PlayerDTO, cash: Decimal) -> None:
        """
        Quem entra com a partida em andamento recebe o depósito inicial `cash` (o mesmo
        que a carteira dele guarda) no dia corrente e o snapshot desse dia; o aporte
        mensal e os snapshots seguintes já o incluem porque a lista de participantes é
        refeita com a linha dele em `players`.
        """
        self._load_participants()
        self._offer_bankers = None
        self._profession_book.forget()
        self._property_book.forget()
        if cash > 0:
            self._engine.add_cash(
                player.client_id, cash, CashflowEventType.INITIAL_DEPOSIT
            )
        EventManager.flush()
        self._snapshot_users([player])
        self.statistics.clear()
