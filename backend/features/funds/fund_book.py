from __future__ import annotations

import math
from collections.abc import Callable, Mapping
from dataclasses import dataclass, field, replace
from datetime import date, timedelta
from decimal import ROUND_FLOOR, ROUND_HALF_EVEN, Decimal
from functools import partial
from statistics import fmean
from typing import TYPE_CHECKING
from uuid import UUID, uuid4

from backend.core import repository
from backend.core.dates import months_between
from backend.core.dto.candle import CandleDTO
from backend.core.dto.fund import (
    DEFAULT_MAX_MANAGEMENT_FEE,
    DEFAULT_MAX_PERFORMANCE_FEE,
    FundAssemblyBlock,
    FundAssemblyDTO,
    FundAssemblyMergeDTO,
    FundAssemblyOptionDTO,
    FundAssemblyPanelDTO,
    FundAssemblyTallyDTO,
    FundAudiencesDTO,
    FundBuybackDTO,
    FundComanagerDTO,
    FundDayDTO,
    FundDirectedIssuanceDTO,
    FundDistributionDTO,
    FundDistributionPlanDTO,
    FundDTO,
    FundInvestorGroupDTO,
    FundInvestorMoneyDTO,
    FundIssuanceDTO,
    FundIssuancePhase,
    FundIssuanceRightDTO,
    FundMergePreviewDTO,
    FundMergeSideDTO,
    FundOfferSaleDTO,
    FundReportDTO,
    FundSummaryDTO,
    FundTermsDTO,
)
from backend.core.dto.player import PlayerDTO
from backend.core.dto.stock import StockDTO
from backend.core.enum import (
    AssetClass,
    CashflowEventType,
    FundAssemblyAgenda,
    FundAssemblyStatus,
    FundAudience,
    FundAudienceDrag,
    FundBuybackState,
    FundComanagerStatus,
    FundDirectedIssuanceStatus,
    FundRiskType,
    IndicatorSeries,
    OrderAction,
    OrderStatus,
    PlayerKind,
)
from backend.core.exceptions.http_exceptions import (
    ConflictError,
    ForbiddenError,
    NotFoundError,
    UnprocessableEntityError,
)
from backend.core.fund_account import FundAccount
from backend.core.fund_reference import (
    ASSUMED_PERFORMANCE,
    INCOME_WINDOW_MONTHS,
    INVESTOR_GROUPS,
    FundAudiences,
    FundReference,
    GrowthCosts,
    IncomeRecord,
    income_reach,
    income_share,
    maker_demand,
    maker_leftover,
    performance_premium,
    reached_groups,
    share_of_cap,
)
from backend.core.indicators import annual_index_rate, index_daily_rate
from backend.core.maker_account import DayTrades
from backend.core.money import RealizedKind, cents, round_cents, to_decimal
from backend.core.runtime.simulation_manager import SimulationManager
from backend.core.utils import (
    format_quantity,
    next_business_day,
    next_month_turn,
    ratio,
)
from backend.features.funds import headlines
from backend.features.funds.distribution import (
    drained_since,
    holder_payment,
    payout_per_quota,
    realized_profit,
    settle_month,
)
from backend.features.funds.eliminations import eliminations
from backend.features.funds.fees import (
    management_fee,
    performance_charge,
    split_payable,
)
from backend.features.funds.fund_assembly import (
    FEE,
    MANAGER_PROPOSALS,
    MERGE,
    RISK,
    SWAP,
    FundAssemblies,
    raises_fee,
)
from backend.features.funds.fund_assembly import block_message as assembly_block_message
from backend.features.funds.fund_comanagers import (
    FundComanagers,
    expires_on,
    heir_of,
    operators_of,
    split_fee,
)
from backend.features.funds.fund_directed import (
    FundDirectedIssuances,
    cap_room,
    directed_price,
)
from backend.features.funds.fund_directed import expires_on as directed_expires_on
from backend.features.funds.fund_ledger import PERFORMANCE_PERIOD_MONTHS
from backend.features.funds.fund_merge import (
    MergeExit,
    MergePlan,
    MergeValuation,
    circular_navs,
    conversion_remainder,
    converted_quotas,
    exchange_ratio,
    exit_price,
    settle_exits,
)
from backend.features.funds.fund_offer import FundOffer
from backend.features.funds.investor_pool import InvestorPool, QuotaGrant
from backend.features.funds.leverage_limit import FundExposure
from backend.features.funds.performance import (
    NAV_HISTORY,
    PERFORMANCE_WINDOW,
    PREMIUM_SESSIONS,
    NavPoint,
    cut_window,
    excess_return,
)
from backend.features.funds.ranking_price import (
    RANKING_WINDOW,
    TradedDay,
    ranking_price,
)
from backend.features.market_maker.candle import close_candle
from backend.features.market_maker.deviation import (
    Noise,
    next_deviation,
    seeded_noise,
    ticker_seed,
)
from backend.features.market_maker.maker import MarketMaker
from backend.features.market_maker.sessions import window_end, window_session
from backend.features.notifications.news import Headline
from backend.features.variable_income.entities.order import LimitOrder

if TYPE_CHECKING:
    from backend.features.simulation.simulation_engine import SimulationEngine

# Fração das cotas que o formador subscreve na oferta pública
STOCK_SHARE = 0.10

# O PL por cota da primeira integralização
FIRST_NAV = Decimal(100)

# Pregões da oferta pública, contando o da abertura: ao fim do último ela fecha sozinha
OFFER_SESSIONS = 5

# Pregões da emissão, contando o do anúncio: primeiro a preferência dos cotistas, depois a
# sobra aberta a todos. Ao fim do último, o que não vendeu não nasce
PREFERENCE_SESSIONS = 10
LEFTOVER_SESSIONS = 5

# O tamanho máximo de uma emissão, como fração das cotas em circulação no anúncio
ISSUANCE_LIMIT = Decimal(1)

# Os pregões cuja média de fechamentos é o preço de que sai o ágio da emissão
BOOK_PRICE_SESSIONS = 20


def nav_per_quota(
    cash: Decimal,
    equity: Decimal,
    fixed: Decimal,
    debt: Decimal,
    quotas: Decimal,
) -> Decimal | None:
    """O patrimônio líquido (PL) por cota: (caixa + ações + renda fixa - dívida) / cotas.

    Sem cota em circulação o PL por cota não existe.
    """
    if quotas <= 0:
        return None
    return (cash + equity + fixed - debt) / quotas


def _fee_event(performance: bool) -> CashflowEventType:
    """O tipo de lançamento da taxa, que o resgate automático usa para dizer o que cobriu."""
    return (
        CashflowEventType.FUND_PERFORMANCE_FEE
        if performance
        else CashflowEventType.FUND_MANAGEMENT_FEE
    )


def _payable_column(performance: bool) -> str:
    """O campo da gestora que guarda a taxa a pagar de cada tipo."""
    return "performance_fee_payable" if performance else "management_fee_payable"


def maker_stake(quotas: Decimal) -> Decimal:
    """As cotas que o formador subscreve na oferta de abertura: `STOCK_SHARE` do total, para baixo."""
    return Decimal(math.floor(float(quotas) * STOCK_SHARE))


def offer_size_within(quotas: Decimal, stake: Decimal) -> Decimal:
    """A maior oferta de abertura sobre `quotas` cotas em que a parte do formador não passa de `stake` cotas."""
    size = max(Decimal(0), Decimal(math.floor(float(stake + 1) / STOCK_SHARE)) - quotas)
    while size > 0 and maker_stake(quotas + size) > stake:
        size -= 1
    return size


def takeover_offer_size(held: Decimal, quotas: Decimal, cap: Decimal) -> Decimal:
    """As cotas novas que a oferta de abertura emite para o gestor, com `held` das `quotas`,
    ficar com `cap` ou menos do total final.

    O total final é o das cotas depois da oferta mais a subscrição do formador sobre ele, e
    o gestor mantém o que tem: a conta pede o menor total que dá `held / cap`.
    """
    needed = held / cap
    total = max(quotas + 1, Decimal(math.floor(float(needed) / (1 + STOCK_SHARE))))
    while total + maker_stake(total) < needed:
        total += 1
    return total - quotas


def selic_income_share(today: date) -> float:
    """A parte do público de renda no dinheiro dos investidores com a SELIC de `today`."""
    return income_share(float(annual_index_rate(IndicatorSeries.SELIC, today)))


def cdi_growth(start: date, end: date) -> Decimal:
    """O fator do CDI acumulado nos dias úteis depois de `start` até `end` (1,05 é 5% acumulados)."""
    factor = Decimal(1)
    day = next_business_day(start)
    while day <= end:
        rate = index_daily_rate(IndicatorSeries.CDI, day)
        if rate is not None:
            factor *= 1 + rate
        day = next_business_day(day)
    return factor


def offer_ends_on(listed_on: date) -> date:
    """O último pregão da oferta: o quinto dia útil a partir da abertura, contando o dia dela."""
    return window_end(listed_on, OFFER_SESSIONS)


def offer_session(listed_on: date, today: date) -> int:
    """O pregão da oferta em `today`: 1 no dia da abertura, até `OFFER_SESSIONS`."""
    return window_session(listed_on, today, OFFER_SESSIONS)


def issuance_price(nav: float | Decimal) -> Decimal:
    """O preço fixo da sobra de uma emissão: o PL por cota de hoje, arredondado ao centavo."""
    return Decimal(str(round(float(nav), 2)))


def issuance_windows(announced_on: date) -> tuple[date, date]:
    """O último pregão da preferência e o da sobra de uma emissão anunciada em `announced_on`."""
    preference_ends_on = window_end(announced_on, PREFERENCE_SESSIONS)
    leftover_starts_on = next_business_day(preference_ends_on)
    return preference_ends_on, window_end(leftover_starts_on, LEFTOVER_SESSIONS)


def is_cum_date(day: date) -> bool:
    """Se `day` é o último pregão do mês: o dia em que o lucro realizado do mês fecha."""
    return next_business_day(day).month != day.month


def cum_date_of_month(day: date) -> date:
    """O último pregão do mês de `day`."""
    last = day
    while not is_cum_date(last):
        last = next_business_day(last)
    return last


# O campo de `funds` em que cada origem de lucro realizado se acumula no mês
_REALIZED_FIELDS: dict[RealizedKind, str] = {
    "dividends": "month_dividends",
    "interest": "month_interest",
    "sales_gain": "month_sales_gain",
    "leverage_costs": "month_leverage_costs",
}


def with_requested(terms: FundDTO) -> FundDTO:
    """Os termos com as taxas e a parte distribuída já pedidas em vigor, e nenhum pedido pendente."""
    return terms.model_copy(
        update={
            "distribution_rate": terms.pending_distribution_rate
            if terms.pending_distribution_rate is not None
            else terms.distribution_rate,
            "pending_distribution_rate": None,
            "management_fee": terms.pending_management_fee
            if terms.pending_management_fee is not None
            else terms.management_fee,
            "performance_fee": terms.pending_performance_fee
            if terms.pending_performance_fee is not None
            else terms.performance_fee,
            "pending_management_fee": None,
            "pending_performance_fee": None,
            "pending_from": None,
        }
    )


def _decimal_or_none(value: float | None) -> Decimal | None:
    return None if value is None else Decimal(str(value))


@dataclass
class Fund:
    """O estado vivo de uma gestora: os termos gravados, a conta do motor e o último PL."""

    terms: FundDTO
    account: FundAccount
    # Os últimos pregões negociados, em ordem cronológica, para o preço de ranking
    days: list[TradedDay] = field(default_factory=list)
    # O PL por cota dos últimos pregões fechados, em ordem cronológica, para o desempenho
    navs: list[NavPoint] = field(default_factory=list)
    # O prêmio do desempenho de cada pregão fechado que entra na média do preço
    premiums: dict[date, float] = field(default_factory=dict)
    nav: Decimal | None = None
    # Os fechamentos da cota dos últimos pregões, do mais antigo ao mais novo
    closes: list[float] = field(default_factory=list)
    # O último pregão com o desvio do preço calculado e o desvio dele, em log; nulo antes do primeiro
    deviation: tuple[date, float] | None = None
    # O relatório mensal do último fechamento de mês, guardado pelo dia da virada que o gerou
    report: tuple[date, FundReportDTO] | None = None
    # A emissão aberta e o direito de preferência de cada jogador (por id de jogador)
    issuance: FundIssuanceDTO | None = None
    issuance_rights: dict[int, FundIssuanceRightDTO] = field(default_factory=dict)
    # A recompra aberta e a ordem de compra dela no livro
    buyback: FundBuybackDTO | None = None
    buyback_order: LimitOrder | None = None
    # A assembleia em andamento de cada pauta (convite ou votação), os votos dela por id de
    # jogador e as votações concluídas, da mais antiga à mais nova: delas sai o intervalo até
    # a próxima troca de gestor
    assemblies: dict[FundAssemblyAgenda, FundAssemblyDTO] = field(default_factory=dict)
    assembly_votes: dict[FundAssemblyAgenda, dict[int, bool]] = field(
        default_factory=dict
    )
    assembly_history: list[FundAssemblyDTO] = field(default_factory=list)
    # Os co-gestores: convites pendentes e ativos, que operam a carteira e dividem as taxas
    comanagers: list[FundComanagerDTO] = field(default_factory=list)
    # A oferta de cotas novas do principal que espera a resposta de um co-gestor
    directed: FundDirectedIssuanceDTO | None = None
    # Os rendimentos mensais já apurados, do mais antigo ao mais novo; o último ainda pode
    # estar sem pagamento (entre a data-com e o primeiro pregão do mês seguinte)
    distributions: list[FundDistributionDTO] = field(default_factory=list)
    # O CDI acumulado entre os dois dias do período de rendimentos já somado
    income_cdi: tuple[date, date, float] | None = None

    @property
    def ticker(self) -> str:
        return self.terms.ticker

    @property
    def last_close(self) -> float | None:
        return self.closes[-1] if self.closes else None

    @property
    def market_close(self) -> Decimal | None:
        """O último fechamento da cota; nulo antes do primeiro pregão."""
        return _decimal_or_none(self.last_close)

    @property
    def book_price(self) -> Decimal | None:
        """O preço da cota de que sai o ágio de uma emissão anunciada agora: a média simples dos fechamentos dos últimos `BOOK_PRICE_SESSIONS` pregões, ou dos que houver; nulo antes do primeiro."""
        if not self.closes:
            return None
        return Decimal(str(fmean(self.closes))).quantize(Decimal("0.000001"))

    @property
    def listed(self) -> bool:
        return self.terms.listed_on is not None

    @property
    def judged_terms(self) -> FundDTO:
        """Os termos que os públicos das emissões julgam: os em vigor e, antes de a cota ir ao mercado, com o que o gestor já pediu."""
        return self.terms if self.listed else with_requested(self.terms)

    @property
    def offer_issuance_id(self) -> int:
        """A oferta das vendas de agora: a emissão aberta ou, sem ela, a de abertura."""
        offer_id = self.issuance.id if self.issuance else self.terms.offer_id
        if offer_id is None:
            raise ValueError("A gestora vende cotas só com uma oferta aberta")
        return offer_id

    def issuance_phase(self, today: date) -> FundIssuancePhase | None:
        """A fase da emissão aberta em `today`; nula sem emissão aberta."""
        if self.issuance is None:
            return None
        return "preference" if today <= self.issuance.preference_ends_on else "leftover"


class FundBook:
    """As gestoras da partida, ligadas ao motor: o PL do dia, o formador de mercado, a oferta
    pública, a vela da cota e as taxas.

    O dia tem duas pontas, na ordem do tick: `on_open` recalcula o PL e refaz as ordens do
    formador e da oferta antes de qualquer jogador ou bot operar; `on_close` fecha a vela com
    os negócios do pregão, fecha a oferta que chegou ao último pregão, grava e deixa o preço de
    ranking pronto para o snapshot.

    A gestora congela enquanto o gestor governa o país: `frozen_until` devolve o último dia do
    mandato dele, lido do governo a cada consulta. A sala segue negociando a cota; só a conta da
    gestora e o que o gestor decide nela (aporte, oferta, taxas) param, e as taxas não correm.
    Com uma estratégia ligada na carteira, a gestora segue operando por ela: a carteira descongela
    (`portfolio_frozen_until`) e as decisões do gestor continuam congeladas.
    """

    def __init__(
        self,
        simulation_id: int,
        engine: SimulationEngine,
        client_of_player: Callable[[int], UUID],
        publish: Callable[[date, Headline], None] | None = None,
        frozen_until: Callable[[int], date | None] | None = None,
        participants: Callable[[], list[PlayerDTO]] | None = None,
        grace_ends: date | None = None,
        manager_cap: Decimal | None = None,
        automatic: Callable[[UUID], bool] | None = None,
        stop_automatic: Callable[[Fund, str], None] | None = None,
        teams: Callable[[], dict[int, int]] | None = None,
        seed: int = 0,
        noise: Noise = seeded_noise,
        investor_pool: InvestorPool | None = None,
        max_management_fee: Decimal = DEFAULT_MAX_MANAGEMENT_FEE,
        max_performance_fee: Decimal = DEFAULT_MAX_PERFORMANCE_FEE,
        sovereign_client: UUID | None = None,
    ) -> None:
        self._simulation_id = simulation_id
        # A conta do Fundo Soberano, que também compra cota; nula sem a expansão de governo
        self._sovereign_client = sovereign_client
        # Os tetos das taxas da sala, contra os quais o público de crescimento mede as da gestora
        self._max_management_fee = max_management_fee
        self._max_performance_fee = max_performance_fee
        # O dinheiro dos investidores de onde o formador de mercado paga o que compra nas emissões
        # e nas ofertas de abertura; nulo sem o limite
        self._investor_pool = investor_pool
        # A semente da partida e o ruído diário do preço de cada cota
        self._seed = seed
        self._noise = noise
        self._engine = engine
        self._client_of_player = client_of_player
        self._publish = publish
        # O último dia do mandato do gestor que governa, por id de jogador; nulo se ele não governa
        self._manager_frozen_until = frozen_until or (lambda _player_id: None)
        # Se a conta da gestora (por client_id) tem uma estratégia ligada, e como desligá-la com o motivo
        self._automatic = automatic or (lambda _client_id: False)
        self._stop_automatic = stop_automatic or (lambda _fund, _reason: None)
        # Os jogadores e bots da partida, lidos a cada consulta
        self.participants = participants or (lambda: [])
        # Na aquisição hostil em equipes, a equipe de cada jogador (por id de jogador), lida a
        # cada consulta; nulo fora dela. Com ela, a equipe é a gestora e os times são fixos
        self._teams = teams
        # No modo aquisição hostil, a fração das cotas que o gestor mantém depois da carência;
        # nulo sem o modo
        self._manager_cap = manager_cap
        # A ordem de venda das cotas do gestor acima do limite, por ticker
        self._takeover_orders: dict[str, LimitOrder] = {}
        # No modo aquisição hostil, o dia em que cada fundador (e, em equipes, a equipe dele)
        # perdeu a própria gestora, por assembleia ou quebra, e passou a só assistir, por id de jogador
        self._eliminated: dict[int, date] = {}
        if manager_cap is not None:
            self._eliminated = {
                player_id: day for _, player_id, _, day in eliminations([simulation_id])
            }
        self._funds: dict[str, Fund] = {}
        # As gestoras que saíram do mercado, incorporadas por fusão ou quebradas, por id
        self._closed: dict[int, FundDTO] = {}
        self._accounts: dict[str, FundAccount] = {}
        self._maker = MarketMaker(engine.matching_engine, engine.broker.maker_accounts)
        self._offer = FundOffer(engine.matching_engine, self._accounts)
        self._assemblies = FundAssemblies(
            simulation_id,
            engine,
            lambda: self.participants(),
            self._beat_cdi,
            grace_ends,
        )
        self._comanagers = FundComanagers(lambda: self.participants())
        self._directed = FundDirectedIssuances()
        engine.broker.on_fund_offer_sale = self._record_offer_sale
        engine.broker.on_fund_buyback = self._record_buyback
        engine.on_realized = self._record_realized
        engine.use_fund_exposure(self.leverage_exposure)
        engine.quota_records = self
        for terms in repository.fund.of_simulation(simulation_id):
            if terms.merged_into_fund_id is not None or terms.broken_on is not None:
                self._closed[terms.id] = terms
                self._register_quota(terms)
                continue
            self._load(terms)

    @property
    def eliminated(self) -> dict[int, date]:
        """Os eliminados do modo aquisição hostil e o dia da eliminação, por id de jogador."""
        return dict(self._eliminated)

    def eliminated_by_break(self, player_id: int) -> bool:
        """Se o que tirou o jogador da disputa foi a quebra da gestora, dele ou da equipe."""
        day = self._eliminated.get(player_id)
        if day is None:
            return False
        team = self._team_of(player_id)
        return any(
            terms.broken_on == day and terms.founder_player_id in team
            for terms in self._closed.values()
        )

    @property
    def manager_cap(self) -> Decimal | None:
        """No modo aquisição hostil, a fração das cotas que o principal e os co-gestores mantêm; nulo sem o modo."""
        return self._manager_cap

    @property
    def client_ids(self) -> list[UUID]:
        """As contas das gestoras no motor."""
        return [fund.account.client_id for fund in self._funds.values()]

    def funds(self) -> list[Fund]:
        return list(self._funds.values())

    def paid_per_quota(self, after: date, until: date) -> dict[int, Decimal]:
        paid: dict[int, Decimal] = {}
        for fund in self._funds.values():
            total = sum(
                (
                    d.paid_per_quota
                    for d in fund.distributions
                    if d.paid_on is not None
                    and d.paid_per_quota is not None
                    and after < d.paid_on <= until
                ),
                Decimal(0),
            )
            if total > 0:
                paid[fund.terms.stock_id] = total
        return paid

    def listed_on(self, ticker: str) -> date | None:
        fund = self._funds.get(ticker)
        return None if fund is None else fund.terms.listed_on

    def get(self, ticker: str) -> Fund:
        return self._funds[ticker]

    def find(self, ticker: str) -> Fund | None:
        """A gestora dona do ticker, ou nulo quando ele não é de cota."""
        return self._funds.get(ticker)

    def closed(self, ticker: str) -> FundDTO | None:
        """A gestora encerrada dona do ticker, cuja cota deixou o mercado; nulo para qualquer outro."""
        return next((t for t in self._closed.values() if t.ticker == ticker), None)

    def closed_by_id(self, fund_id: int) -> FundDTO | None:
        return self._closed.get(fund_id)

    def closed_funds(self) -> list[FundDTO]:
        return list(self._closed.values())

    def is_merged(self, ticker: str) -> bool:
        """Se o ticker é de uma gestora incorporada por fusão."""
        terms = self.closed(ticker)
        return terms is not None and terms.merged_into_fund_id is not None

    def by_id(self, fund_id: int) -> Fund:
        for fund in self._funds.values():
            if fund.terms.id == fund_id:
                return fund
        raise NotFoundError("Gestora não encontrada")

    def founder_of(self, ticker: str) -> int | None:
        """O fundador da gestora que já tem este ticker na partida."""
        fund = self._funds.get(ticker)
        return fund.terms.founder_player_id if fund else None

    def of_client(self, client_id: UUID) -> Fund | None:
        """A gestora dona da conta `client_id` no motor."""
        for fund in self._funds.values():
            if fund.account.client_id == client_id:
                return fund
        return None

    def managed_by(self, player_id: int) -> list[Fund]:
        """As gestoras de que o jogador é o gestor principal."""
        return [
            f for f in self._funds.values() if f.terms.manager_player_id == player_id
        ]

    def held_by(self, player_id: int) -> list[Fund]:
        """As gestoras que o jogador tem: as que gere e as que passou ao herdeiro e retoma no fim do mandato."""
        return [
            f
            for f in self._funds.values()
            if player_id in (f.terms.manager_player_id, f.terms.leave_manager_player_id)
        ]

    def operated_by(self, player_id: int) -> list[Fund]:
        """As gestoras cuja carteira o jogador opera: como principal ou como co-gestor ativo."""
        return [f for f in self._funds.values() if player_id in operators_of(f)]

    def operators(self, fund: Fund) -> list[int]:
        """Os ids de quem opera a carteira da gestora: o principal e os co-gestores ativos."""
        return operators_of(fund)

    def audience_of(self, client_id: UUID) -> tuple[tuple[UUID, ...], int] | None:
        """Para a conta de uma gestora: o client_id de cada operador e o id dela; nulo para qualquer outra conta."""
        fund = self.of_client(client_id)
        if fund is None:
            return None
        clients = tuple(self._client_of_player(u) for u in operators_of(fund))
        return clients, fund.terms.id

    def frozen_until(self, fund: Fund) -> date | None:
        """O último dia em que a gestora fica congelada: o fim do mandato do gestor presidente."""
        return self._manager_frozen_until(fund.terms.manager_player_id)

    def automatic(self, fund: Fund) -> bool:
        """Se uma estratégia opera a carteira da gestora."""
        return self._automatic(fund.account.client_id)

    def portfolio_frozen_until(self, fund: Fund) -> date | None:
        """O último dia em que a carteira da gestora fica sem operar: o do congelamento, e nenhum com a estratégia ligada."""
        return None if self.automatic(fund) else self.frozen_until(fund)

    def price(self, fund: Fund) -> Decimal | None:
        """O preço da cota no mercado: o último negócio de hoje, senão o último fechamento."""
        today = fund.account.day
        return today.close if today.open is not None else fund.market_close

    def summary(
        self, fund: Fund, nicknames: Mapping[int, str] | None = None
    ) -> FundSummaryDTO:
        """A gestora com o PL por cota de agora, o preço de ranking, o preço no mercado, a oferta e o congelamento.

        `nicknames` são os apelidos por id de jogador; sem eles a consulta lê os participantes.
        """
        if nicknames is None:
            nicknames = {player.id: player.nickname for player in self.participants()}
        listed_on = fund.terms.listed_on
        # A oferta de abertura é a única que o resumo mostra; a emissão tem estado próprio,
        # e a sobra dela não faz a gestora voltar ao estágio de oferta
        opening_offer = fund.issuance is None
        open_on = (
            listed_on
            if fund.account.offer_remaining is not None and opening_offer
            else None
        )
        terms = fund.terms.model_dump(include=set(FundTermsDTO.model_fields))
        if not opening_offer:
            terms["offer_remaining"] = None
        return FundSummaryDTO(
            **terms,
            nav=self._nav(fund),
            ranking_price=self._engine.ranking_prices.get(fund.ticker),
            price=self.price(fund),
            manager_nickname=nicknames.get(fund.terms.manager_player_id),
            offer_session=(
                offer_session(open_on, self._engine.current_date) if open_on else None
            ),
            offer_ends_on=offer_ends_on(open_on) if open_on else None,
            frozen_until=self.frozen_until(fund),
            automatic=self.automatic(fund),
            leave_until=(
                self._manager_frozen_until(fund.terms.leave_manager_player_id)
                if fund.terms.leave_manager_player_id is not None
                else None
            ),
        )

    def summaries(self) -> list[FundSummaryDTO]:
        """A lista de gestoras da partida, com os apelidos lidos uma vez."""
        nicknames = {player.id: player.nickname for player in self.participants()}
        return [self.summary(fund, nicknames) for fund in self._funds.values()]

    # =========================
    # Criação e oferta
    # =========================

    def found(
        self,
        *,
        ticker: str,
        name: str,
        founder_player_id: int,
        manager_player_id: int,
        management_fee: Decimal,
        performance_fee: Decimal,
        risk_type: FundRiskType = FundRiskType.CONSERVATIVE,
    ) -> Fund:
        """Cria a gestora vazia: a cota entra no catálogo da partida e a carteira dela, no motor."""
        if ticker in self._funds:
            raise ConflictError("Já existe uma gestora com este ticker na partida")
        stock = repository.fund.claim_stock(self._simulation_id, ticker, name)
        if stock is None:
            raise ConflictError("As quatro letras deste ticker já são de um ativo")
        terms = repository.fund.create(
            simulation_id=self._simulation_id,
            stock=stock,
            client_id=uuid4(),
            founder_player_id=founder_player_id,
            manager_player_id=manager_player_id,
            management_fee=management_fee,
            performance_fee=performance_fee,
            risk_type=risk_type,
            manager_since=self._engine.current_date,
        )
        return self._load(terms)

    def contribute(
        self,
        ticker: str,
        manager: UUID,
        cash: Decimal,
        stocks: Mapping[str, Decimal],
    ) -> Decimal:
        """Integraliza caixa e ações do gestor na gestora e devolve as cotas emitidas a ele.

        As cotas valem o que foi levado a preço de mercado, ao PL do dia (R$ 100 na primeira
        integralização), arredondadas para baixo; a sobra fica na gestora. O custo médio das
        ações vai junto e as cotas nascem com o custo contábil do que foi levado, de modo que a
        integralização não gera venda nem DARF.
        """
        fund = self._funds[ticker]
        if fund.listed:
            raise ConflictError("A integralização só vale antes da oferta pública")
        if cash <= 0 and not stocks:
            raise UnprocessableEntityError("Informe o que integralizar")
        engine = self._engine
        if engine.get_cash(manager) < cash:
            raise UnprocessableEntityError("Caixa insuficiente para integralizar")

        # Confere tudo antes de mover qualquer coisa
        value = cost = cash
        positions = engine.broker.get_positions(manager)
        for held_ticker, quantity in stocks.items():
            stock = engine.stocks.get(held_ticker)
            if stock is None or stock.asset_class is AssetClass.FUND:
                raise UnprocessableEntityError(
                    f"{held_ticker} não pode ser integralizado"
                )
            if quantity <= 0:
                raise UnprocessableEntityError(
                    "A quantidade precisa ser maior que zero"
                )
            engine.check_quantity(held_ticker, quantity)
            position = positions.get(held_ticker)
            if position is None or position.free < quantity:
                raise UnprocessableEntityError(f"Posição insuficiente em {held_ticker}")
            value += engine.get_current_price(position) * quantity
            cost += position.avg_price * quantity

        nav = self._nav(fund) if fund.account.quotas > 0 else FIRST_NAV
        if nav is None or nav <= 0:
            raise ConflictError("A gestora não tem patrimônio para emitir cotas")
        issued = (value / nav).to_integral_value(rounding=ROUND_FLOOR)
        if issued <= 0:
            raise UnprocessableEntityError("O valor não chega a uma cota")

        fund_client = fund.account.client_id
        if cash > 0:
            engine.transfer_cash(manager, fund_client, cash)
        for held_ticker, quantity in stocks.items():
            engine.broker.transfer_position(manager, fund_client, held_ticker, quantity)
        fund.account.quotas += issued
        engine.broker.receive_position(manager, ticker, issued, cost / issued)
        # O preço de ranking da cota já vale na carteira do gestor
        fund.nav = self._nav(fund)
        if fund.nav is not None:
            engine.ranking_prices[ticker] = ranking_price(fund.days, fund.nav)
        self._save(fund)
        return issued

    def open_offer(self, ticker: str, size: Decimal) -> None:
        """Abre a oferta pública de `size` cotas novas ao PL de hoje e anuncia no jornal."""
        self._open_offer(ticker, size)
        fund = self._funds[ticker]
        today = self._engine.current_date
        manager = next(
            (
                player.nickname
                for player in self.participants()
                if player.id == fund.terms.manager_player_id
            ),
            None,
        )
        self._announce(
            today,
            headlines.offer_opened(
                fund.terms.name,
                ticker,
                manager,
                size,
                fund.terms.offer_price or Decimal(0),
                offer_ends_on(today),
                OFFER_SESSIONS,
            ),
        )

    def _open_offer(self, ticker: str, size: Decimal, pooled: bool = True) -> None:
        """Lista a gestora com a oferta pública de `size` cotas novas ao PL de hoje.

        O formador subscreve `STOCK_SHARE x (cotas + size)` ao PL de antes da subscrição e paga
        as cotas dele ao PL em dinheiro sintético, que entra no caixa da gestora: o PL por cota segue o
        mesmo e é ele que vale dali em diante, na oferta, nas ordens e na marca d'água da
        performance. Com `pooled`, ele subscreve o que o dinheiro dos investidores paga.
        """
        fund = self._funds[ticker]
        nav = self._nav(fund)
        if nav is None or fund.listed:
            raise ValueError("A oferta abre uma vez, numa gestora com cotas")
        today = self._engine.current_date
        account = fund.account
        account.offer_remaining = size
        grant = QuotaGrant(maker_stake(account.quotas + size))
        pool = self._investor_pool if pooled else None
        if pool is not None:
            grant = pool.draw(fund.terms.risk_type, grant.quotas, nav)
        if grant.quotas > 0:
            account.subscribe_maker(grant.quotas, nav)
            self._engine.credit_fund_subscription(account.client_id, grant.quotas * nav)
            if pool is not None:
                pool.spend(grant.paid)
        fund.nav = nav
        price = Decimal(str(round(float(nav), 2)))
        offer_id = repository.fund.open_offer(
            fund.terms.id,
            listed_on=today,
            quotas=size,
            price=price,
            ends_on=offer_ends_on(today),
        )
        fund.terms = fund.terms.model_copy(
            update={
                "offer_id": offer_id,
                "listed_on": today,
                "offer_quotas": size,
                "offer_price": price,
                "high_water_mark": nav,
                "high_water_mark_on": today,
            }
        )
        self._refresh_orders(fund, today)
        self._save(fund)

    def close_offer(self, ticker: str) -> None:
        """Encerra a oferta: o que não vendeu não é emitido."""
        fund = self._funds[ticker]
        if fund.issuance is not None:
            raise ConflictError("A emissão encerra sozinha ao fim dos pregões dela")
        self._close_offer(fund, self._engine.current_date)

    # =========================
    # Oferta automática do modo aquisição hostil
    # =========================

    def _advance_takeover(self, fund: Fund, today: date) -> None:
        """A abertura do dia da oferta automática: depois da carência, o gestor que passa do
        limite de cotas entra numa oferta ao PL de 5 pregões, uma vez por gestora.

        Com a oferta aberta, a venda das cotas do gestor é refeita todo dia ao PL novo.
        """
        cap, grace_ends = self._manager_cap, self._assemblies.grace_ends
        if cap is None or grace_ends is None or today < grace_ends:
            return
        started = fund.terms.takeover_offer_on
        if started is None:
            self._open_takeover_offer(fund, cap, today)
        elif not self._takeover_by_offer(fund) and today <= offer_ends_on(started):
            self._sell_takeover_excess(fund, cap, today)

    def _takeover_by_offer(self, fund: Fund) -> bool:
        """A oferta automática foi a de abertura da gestora (cotas novas), e não a venda das
        cotas do gestor: a gestora listou no mesmo dia em que a oferta automática abriu."""
        return fund.terms.listed_on == fund.terms.takeover_offer_on

    def _manager_held(self, fund: Fund) -> Decimal:
        """As cotas do gestor na carteira pessoal dele."""
        return self._assemblies.holdings(fund).get(
            fund.terms.manager_player_id, Decimal(0)
        )

    def _takeover_excess(self, fund: Fund, cap: Decimal) -> Decimal:
        """As cotas do gestor acima do limite, em cotas inteiras; zero ou menos dentro dele."""
        limit = (cap * fund.account.quotas).to_integral_value(rounding=ROUND_FLOOR)
        return self._manager_held(fund) - limit

    def _open_takeover_offer(self, fund: Fund, cap: Decimal, today: date) -> None:
        """Abre a oferta automática se o gestor passa do limite e a gestora não está em oferta
        ou emissão (que correm até o fim; a conferência volta no pregão seguinte)."""
        account = fund.account
        if account.offer_remaining is not None or fund.issuance is not None:
            return
        # A recompra queima cotas e levaria o gestor de volta acima do limite
        self._sync_buyback(fund)
        if fund.buyback is not None:
            self.cancel_buyback(fund.ticker)
        excess = self._takeover_excess(fund, cap)
        if excess <= 0:
            return
        by_offer = not fund.listed
        if by_offer:
            size = takeover_offer_size(self._manager_held(fund), account.quotas, cap)
            # A oferta automática do modo fica fora do dinheiro dos investidores
            self._open_offer(fund.ticker, size, pooled=False)
        else:
            size = excess
        fund.terms = fund.terms.model_copy(update={"takeover_offer_on": today})
        self._save(fund)
        if not by_offer:
            self._sell_takeover_excess(fund, cap, today)
        self._announce(today, headlines.takeover_offer_opened(fund.ticker, size))

    def _sell_takeover_excess(self, fund: Fund, cap: Decimal, today: date) -> None:
        """Refaz a ordem de venda das cotas do gestor acima do limite, ao PL do dia.

        O excesso sai das posições de agora do gestor, e por isso a ordem refeita cobre só o
        que ainda não vendeu, também depois de parar e retomar a partida.
        """
        ticker = fund.ticker
        self._cancel_takeover_order(ticker)
        excess = self._takeover_excess(fund, cap)
        if excess <= 0 or fund.nav is None:
            return
        manager_client = self._client_of_player(fund.terms.manager_player_id)
        # A posição do gestor na cota fica livre para a ordem: as outras vendas dele saem
        matching = self._engine.matching_engine
        for order in matching.order_book.orders_of(manager_client):
            if order.ticker == ticker and order.action == OrderAction.SELL:
                matching.cancel(order_id=order.id, client_id=order.client_id)
        order = LimitOrder(
            client_id=manager_client,
            ticker=ticker,
            size=excess,
            action=OrderAction.SELL,
            placed_on=today,
            price=round(float(fund.nav), 2),
        )
        matching.submit(order)
        if order.remaining > 0:
            self._takeover_orders[ticker] = order

    def _cancel_takeover_order(self, ticker: str) -> None:
        order = self._takeover_orders.pop(ticker, None)
        if order is not None:
            self._engine.matching_engine.cancel(
                order_id=order.id, client_id=order.client_id
            )

    def _settle_takeover(self, fund: Fund, today: date) -> None:
        """No último pregão da oferta automática, o formador compra ao PL o que não vendeu."""
        cap, started = self._manager_cap, fund.terms.takeover_offer_on
        if (
            cap is None
            or started is None
            or fund.nav is None
            or today != offer_ends_on(started)
        ):
            return
        account = fund.account
        price = Decimal(str(round(float(fund.nav), 2)))
        if self._takeover_by_offer(fund):
            left = account.offer_remaining
            if left is None:
                return
            # A sobra da oferta nasce já nas mãos do formador, paga em dinheiro sintético
            self._offer.close(fund.ticker)
            account.subscribe_maker(left, price)
            self._engine.credit_fund_subscription(account.client_id, left * price)
            repository.fund.record_offer_sale(
                fund.terms.id,
                FundOfferSaleDTO(
                    day=today,
                    buyer_player_id=None,
                    quotas=left,
                    price=price,
                    issuance_id=fund.offer_issuance_id,
                ),
            )
            self._mark_offer_closed(fund, today)
        else:
            self._cancel_takeover_order(fund.ticker)
            left = self._takeover_excess(fund, cap)
            if left <= 0:
                return
            # As cotas que o gestor não vendeu passam ao formador
            manager_client = self._client_of_player(fund.terms.manager_player_id)
            self._engine.broker.sell_to_fund(manager_client, fund.ticker, left, price)
            account.maker_trade(OrderAction.BUY, left, price)
        account.record_trade(left, price)

    # =========================
    # Emissão
    # =========================

    def announce_issuance(self, ticker: str, size: Decimal) -> FundIssuanceDTO:
        """Anuncia a emissão de `size` cotas novas ao PL por cota de hoje, que fica fixo até o fim.

        Cada jogador cotista ganha o direito de comprar `size x (cotas dele / cotas em
        circulação)` cotas, arredondado para baixo, nos primeiros pregões; o que sobra abre a todos.
        O caixa recebido sobe junto com as cotas, e por isso o PL por cota de quem não comprou
        segue o mesmo.
        """
        fund = self._funds[ticker]
        self._sync_buyback(fund)
        nav = self._nav(fund)
        account = fund.account
        if nav is None or not fund.listed:
            raise ConflictError(
                "A emissão vale para uma gestora com a oferta pública aberta"
            )
        if account.offer_remaining is not None or fund.issuance is not None:
            raise ConflictError("A gestora já tem uma oferta ou emissão em andamento")
        if fund.buyback is not None:
            raise ConflictError("Encerre a recompra antes de emitir cotas")
        if SWAP in fund.assemblies or MERGE in fund.assemblies:
            raise ConflictError(
                "A gestora tem uma assembleia em andamento e não emite cotas até o resultado"
            )
        if size <= 0 or size != size.to_integral_value():
            raise UnprocessableEntityError("Informe uma quantidade inteira de cotas")
        if size > account.quotas * ISSUANCE_LIMIT:
            raise UnprocessableEntityError(
                f"Uma emissão vai até {format_quantity(account.quotas * ISSUANCE_LIMIT)} cotas"
            )

        today = self._engine.current_date
        preference_ends_on, ends_on = issuance_windows(today)
        rights = self._rights_of(fund, size)
        issuance = repository.fund.create_issuance(
            fund.terms.id,
            FundIssuanceDTO(
                id=0,
                announced_on=today,
                quotas=size,
                price=issuance_price(nav),
                preference_ends_on=preference_ends_on,
                ends_on=ends_on,
                sold=Decimal(0),
                closed_on=None,
                book_price=fund.book_price,
            ),
            rights,
        )
        fund.issuance = issuance
        fund.issuance_rights = {right.player_id: right for right in rights}
        self._announce(today, headlines.issuance_opened(ticker, size, issuance.price))
        return issuance

    # =========================
    # Emissão dirigida
    # =========================

    def directed_terms(self, fund: Fund) -> tuple[Decimal, Decimal, Decimal]:
        """O PL por cota, o preço de ranking e o preço da emissão dirigida: o maior dos dois, ao centavo."""
        nav = self._nav(fund)
        if nav is None or nav <= 0:
            raise ConflictError("A gestora ainda não tem PL por cota")
        ranking = self._engine.ranking_prices.get(fund.ticker, nav)
        return nav, ranking, directed_price(nav, ranking)

    def operators_quotas(self, fund: Fund) -> Decimal:
        """As cotas do principal e dos co-gestores ativos, somadas, nas carteiras pessoais deles."""
        held = self._assemblies.holdings(fund)
        return sum((held.get(u, Decimal(0)) for u in operators_of(fund)), Decimal(0))

    def leverage_exposure(
        self, client_id: UUID, skip_order_id: str | None = None
    ) -> FundExposure | None:
        """O limite de alavancagem da gestora dona da conta e o quanto está em uso agora; nulo na conta pessoal."""
        fund = self.of_client(client_id)
        if fund is None:
            return None
        engine = self._engine
        quotas = fund.account.quotas
        return FundExposure(
            risk_type=fund.terms.risk_type,
            net_worth=self._net_worth(client_id),
            used=engine.leverage.own_money(client_id)
            + engine.derivatives.exposure(client_id),
            pending=engine.broker.pending_own_money(client_id, skip_order_id),
            operators_share=self.operators_quotas(fund) / quotas
            if quotas
            else Decimal(0),
            merging=fund.assemblies.get(MERGE) is not None,
        )

    def directed_room(self, fund: Fund) -> Decimal:
        """O máximo de cotas novas de uma emissão dirigida agora.

        Fora do modo aquisição hostil, uma emissão vai até o total de cotas em circulação; no
        modo, o teto vale para o principal e os co-gestores somados e a conta é a de `cap_room`.
        """
        total = fund.account.quotas
        cap = self._manager_cap
        if cap is None:
            return total * ISSUANCE_LIMIT
        return cap_room(self.operators_quotas(fund), total, cap)

    def ensure_directed_open(self, fund: Fund) -> None:
        """A emissão dirigida vale numa gestora listada, sem oferta, emissão, recompra nem assembleia em andamento."""
        self._sync_buyback(fund)
        if not fund.listed:
            raise ConflictError(
                "A emissão dirigida vale depois da oferta pública da gestora"
            )
        if fund.account.offer_remaining is not None or fund.issuance is not None:
            raise ConflictError("A gestora já tem uma oferta ou emissão em andamento")
        if fund.buyback is not None:
            raise ConflictError("Encerre a recompra antes de emitir cotas")
        if SWAP in fund.assemblies or MERGE in fund.assemblies:
            raise ConflictError(
                "A gestora tem uma assembleia em andamento e não emite cotas até o resultado"
            )

    def offer_directed(
        self, ticker: str, buyer_nickname: str, quotas: Decimal
    ) -> FundDirectedIssuanceDTO:
        """O principal oferece `quotas` cotas novas a um co-gestor ativo; preço e teto nascem na aceitação."""
        fund = self._funds[ticker]
        buyer = next(
            (
                u
                for u in self.participants()
                if u.nickname == buyer_nickname and u.kind != PlayerKind.BOT
            ),
            None,
        )
        if buyer is None:
            raise UnprocessableEntityError("O comprador precisa ser um jogador da sala")
        self._ensure_directed_quantity(fund, quotas)
        return self._directed.offer(fund, buyer.id, quotas, self._engine.current_date)

    def issue_directed(self, ticker: str, buyer: PlayerDTO, quotas: Decimal) -> Decimal:
        """O principal emite `quotas` cotas novas para si e devolve o preço pago por cota."""
        fund = self._funds[ticker]
        if fund.directed is not None:
            raise ConflictError(
                "A gestora já tem uma oferta de cotas esperando resposta"
            )
        self._ensure_directed_quantity(fund, quotas)
        price = self._settle_directed(fund, buyer, quotas)
        self._directed.record_settled(
            fund, buyer.id, quotas, price, self._engine.current_date
        )
        return price

    def accept_directed(self, ticker: str, buyer: PlayerDTO) -> FundDirectedIssuanceDTO:
        """O co-gestor aceita a oferta: a emissão liquida ao preço e ao teto de agora."""
        fund = self._funds[ticker]
        offer = self._directed.pending_for(fund, buyer)
        price = self._settle_directed(fund, buyer, offer.quotas)
        today = self._engine.current_date
        self._directed.settle(fund, price, today)
        return offer.model_copy(
            update={
                "price": price,
                "settled_on": today,
                "status": FundDirectedIssuanceStatus.ACCEPTED,
            }
        )

    def decline_directed(
        self, ticker: str, buyer: PlayerDTO
    ) -> FundDirectedIssuanceDTO:
        """O co-gestor recusa a oferta."""
        return self._directed.decline(self._funds[ticker], buyer)

    def cancel_directed(self, ticker: str) -> FundDirectedIssuanceDTO:
        """O principal cancela a oferta que espera resposta."""
        offer = self._directed.cancel(self._funds[ticker])
        if offer is None:
            raise NotFoundError("A gestora não tem oferta de cotas esperando resposta")
        return offer

    def directed_offers_for(
        self, player: PlayerDTO
    ) -> list[tuple[Fund, FundDirectedIssuanceDTO, str, date]]:
        """As ofertas de cotas que esperam `player`: a gestora, a oferta, o apelido do principal e o último dia dela."""
        names = self._nicknames()
        return [
            (
                fund,
                fund.directed,
                names.get(fund.terms.manager_player_id, "?"),
                directed_expires_on(fund.directed),
            )
            for fund in self._funds.values()
            if fund.directed is not None and fund.directed.buyer_player_id == player.id
        ]

    def _ensure_directed_quantity(self, fund: Fund, quotas: Decimal) -> None:
        self.ensure_directed_open(fund)
        if quotas <= 0 or quotas != quotas.to_integral_value():
            raise UnprocessableEntityError("Informe uma quantidade inteira de cotas")
        room = self.directed_room(fund)
        if quotas > room:
            raise UnprocessableEntityError(
                f"Uma emissão dirigida vai até {format_quantity(room)} cotas agora"
            )

    def _settle_directed(
        self, fund: Fund, buyer: PlayerDTO, quotas: Decimal
    ) -> Decimal:
        """Liquida a emissão dirigida ao preço e ao teto de agora e devolve o preço por cota.

        O caixa do comprador entra na gestora, a taxa a pagar sai primeiro dele e as cotas
        nascem na carteira do comprador ao preço pago. Sem comissão de banqueiro.
        """
        self.ensure_directed_open(fund)
        _, _, price = self.directed_terms(fund)
        room = self.directed_room(fund)
        if quotas > room:
            raise ConflictError(
                f"Uma emissão dirigida vai até {format_quantity(room)} cotas agora"
            )
        cost = price * quotas
        engine = self._engine
        if engine.get_cash(buyer.client_id) < cost:
            raise ConflictError("Caixa insuficiente para comprar as cotas")

        engine.transfer_cash(buyer.client_id, fund.account.client_id, cost)
        fund.account.subscribe(quotas)
        engine.broker.receive_position(buyer.client_id, fund.ticker, quotas, price)
        self.settle_payable(fund)
        fund.nav = self._nav(fund)
        if fund.nav is not None:
            engine.ranking_prices[fund.ticker] = ranking_price(fund.days, fund.nav)
        self._refresh_orders(fund, engine.current_date)
        self._save(fund)
        return price

    def subscribe_issuance(
        self, ticker: str, player: PlayerDTO, quotas: Decimal
    ) -> None:
        """O cotista compra `quotas` da preferência ao preço da emissão, dentro do direito que resta.

        A compra é direta: o caixa dele paga, a cota vira posição e o dinheiro entra no caixa da
        gestora junto com a cota nova.
        """
        fund = self._funds[ticker]
        issuance = fund.issuance
        today = self._engine.current_date
        if issuance is None or fund.issuance_phase(today) != "preference":
            raise ConflictError("A preferência desta emissão não está aberta")
        if quotas <= 0 or quotas != quotas.to_integral_value():
            raise UnprocessableEntityError("Informe uma quantidade inteira de cotas")
        right = fund.issuance_rights.get(player.id)
        left = right.rights - right.bought if right else Decimal(0)
        if right is None or quotas > left:
            raise UnprocessableEntityError(
                f"Você tem direito a mais {format_quantity(left)} cotas nesta emissão"
            )
        cost = issuance.price * quotas
        if self._engine.get_cash(player.client_id) < cost:
            raise UnprocessableEntityError("Caixa insuficiente para comprar as cotas")

        account = fund.account
        self._engine.broker.buy_from_fund(
            player.client_id, ticker, quotas, issuance.price
        )
        account.subscribe(quotas)
        self._engine.credit_fund_offer(account.client_id, cost)
        repository.fund.record_offer_sale(
            fund.terms.id,
            FundOfferSaleDTO(
                day=today,
                buyer_player_id=player.id,
                quotas=quotas,
                price=issuance.price,
                issuance_id=issuance.id,
            ),
        )
        fund.issuance_rights[player.id] = right.model_copy(
            update={"bought": right.bought + quotas}
        )
        self._add_issuance_sold(fund, quotas)
        repository.fund.save_issuance(issuance, list(fund.issuance_rights.values()))
        # A preferência que esgota a emissão a encerra na hora
        if fund.issuance is not None and fund.issuance.sold >= fund.issuance.quotas:
            self._close_issuance(fund, today)
        self._save(fund)

    def _rights_of(self, fund: Fund, size: Decimal) -> list[FundIssuanceRightDTO]:
        """O retrato dos cotistas no anúncio: o direito de cada jogador pela proporção que ele tem.

        Bots e formador de mercado ficam sem preferência e compram a sobra pelo livro.
        """
        total = fund.account.quotas
        rights: list[FundIssuanceRightDTO] = []
        for player in self.participants():
            if player.kind == PlayerKind.BOT:
                continue
            position = self._engine.broker.get_positions(player.client_id).get(
                fund.ticker
            )
            if position is None or position.size <= 0:
                continue
            quotas = (size * position.size / total).to_integral_value(
                rounding=ROUND_FLOOR
            )
            if quotas > 0:
                rights.append(
                    FundIssuanceRightDTO(
                        player_id=player.id, rights=quotas, bought=Decimal(0)
                    )
                )
        return rights

    def _add_issuance_sold(self, fund: Fund, quotas: Decimal) -> None:
        """Soma as cotas que acabaram de nascer no contador da emissão; o que persiste é a venda gravada em `fund_offer_sales`."""
        issuance = fund.issuance
        if issuance is None:
            return
        fund.issuance = issuance.model_copy(update={"sold": issuance.sold + quotas})

    def _advance_issuance(self, fund: Fund, today: date) -> None:
        """A virada do dia da emissão: a sobra vira a oferta do emissor; passado o fim, ela encerra.

        O saldo da sobra sai de `quotas - sold`, gravados, e por isso a emissão em andamento
        sobrevive a parar e retomar a partida.
        """
        issuance = fund.issuance
        if issuance is None:
            return
        if today > issuance.ends_on:
            self._close_issuance(fund, today)
        elif fund.issuance_phase(today) == "leftover":
            leftover = issuance.quotas - issuance.sold
            fund.account.offer_remaining = leftover if leftover > 0 else None

    def leftover_grants(
        self, sales: list[tuple[Decimal, Decimal, FundReference]]
    ) -> list[QuotaGrant]:
        """O que o formador de mercado compra de cada sobra `(cotas, preço, referência)`, com o dinheiro dos investidores dividido entre elas; sem o limite, tudo o que os grupos pedem."""
        if self._investor_pool is None:
            return [
                QuotaGrant(maker_leftover(left, reference))
                for left, _, reference in sales
            ]
        return self._investor_pool.allot(
            [
                (
                    price,
                    {
                        group: quotas * price
                        for group, quotas in maker_demand(left, reference).items()
                    },
                )
                for left, price, reference in sales
            ]
        )

    def investor_money(self, fund: Fund) -> FundInvestorMoneyDTO | None:
        """O dinheiro dos investidores como o gestor o vê antes de emitir ou de abrir a oferta; nulo sem o limite."""
        pool = self._investor_pool
        if pool is None:
            return None
        risk_type = fund.terms.risk_type
        free = pool.free(risk_type)
        covered = None
        nav = None if fund.listed else self._nav(fund)
        if nav is not None and nav > 0:
            affordable = (free / nav).to_integral_value(rounding=ROUND_FLOOR)
            covered = offer_size_within(fund.account.quotas, affordable)
        reached = reached_groups(risk_type)
        return FundInvestorMoneyDTO(
            total=pool.total,
            free=free,
            offer_quotas_covered=covered,
            groups=[
                FundInvestorGroupDTO(
                    group=group,
                    audience=INVESTOR_GROUPS[group].audience,
                    risk_types=list(INVESTOR_GROUPS[group].risk_types),
                    total=money.total,
                    free=money.free,
                    reached=group in reached,
                )
                for group, money in pool.groups().items()
            ],
        )

    def audiences_view(
        self, fund: Fund, distribution_rate: Decimal | None = None
    ) -> FundAudiencesDTO | None:
        """Como os dois públicos da sobra veem a gestora hoje; nulo na negociada sem PL por cota.

        A gestora que ainda não foi ao mercado é vista com o desempenho suposto
        `ASSUMED_PERFORMANCE` e com o que o gestor já pediu. Com `distribution_rate`, a visão é
        a de quem distribui essa parte do lucro, com o rendimento já pago como está.
        """
        today = self._engine.current_date
        nav = self._nav(fund)
        if not fund.listed:
            reference = FundReference(
                nav=float(nav or 0),
                performance=ASSUMED_PERFORMANCE,
                fixed_price=None,
                fixed_price_last_session=False,
                audiences=self.audiences(fund, nav or Decimal(0), today),
            )
        elif nav is None:
            return None
        else:
            reference = self._reference(fund, nav, today)
        terms = fund.judged_terms
        if distribution_rate is not None:
            costs = replace(
                reference.audiences.costs, distribution=float(distribution_rate)
            )
            reference = replace(
                reference, audiences=replace(reference.audiences, costs=costs)
            )
        audiences, attracts = reference.audiences, reference.attracts
        others = [audience for audience in FundAudience if audience not in attracts]
        drag = audiences.drag(others[0]) if len(others) == 1 else None
        fee_fractions = {
            FundAudienceDrag.MANAGEMENT_FEE: audiences.costs.management_fee,
            FundAudienceDrag.PERFORMANCE_FEE: audiences.costs.performance_fee,
        }
        return FundAudiencesDTO(
            assumed_performance=None if fund.listed else ASSUMED_PERFORMANCE,
            management_fee=terms.management_fee,
            performance_fee=terms.performance_fee,
            distribution_rate=(
                terms.distribution_rate
                if distribution_rate is None
                else distribution_rate
            ),
            attracts=attracts,
            income_share=audiences.income_share,
            income_reach=income_reach(audiences.risk_type),
            income_interest=reference.interest(FundAudience.INCOME),
            growth_interest=reference.interest(FundAudience.GROWTH),
            drag=drag,
            drag_cap_fraction=None if drag is None else fee_fractions.get(drag),
            income_months=audiences.income.months,
            income_paid_months=audiences.income.paid_months,
            income_yield=audiences.income.paid_yield,
            income_cdi=audiences.income.cdi,
        )

    def _leftover_claim(
        self, fund: Fund, today: date
    ) -> tuple[Decimal, Decimal, FundReference] | None:
        """A sobra, o preço e a referência da emissão em que o formador de mercado compra hoje, o último pregão dela; ou nulo.

        Com desempenho acima do CDI, cada grupo alcançado pela gestora compra a parte dele no
        dinheiro na medida da atratividade da cota (o maior entre o prêmio do desempenho e o ágio
        da foto) vezes o fator do público dele.
        """
        issuance, left = fund.issuance, fund.account.offer_remaining
        if issuance is None or fund.nav is None or not left or today < issuance.ends_on:
            return None
        reference = self._reference(fund, fund.nav, today)
        if maker_leftover(left, reference) <= 0:
            return None
        return left, issuance.price, reference

    def _leftover_purchases(self, today: date) -> dict[str, QuotaGrant]:
        """O que o formador de mercado compra em cada emissão que fecha hoje, por ticker.

        As emissões do mesmo dia dividem o dinheiro de cada grupo na proporção do que cada uma
        pede a ele.
        """
        claims = {
            fund.ticker: claim
            for fund in self._funds.values()
            if fund.listed and (claim := self._leftover_claim(fund, today)) is not None
        }
        grants = self.leftover_grants(list(claims.values()))
        return dict(zip(claims, grants, strict=True))

    def _maker_buys_leftover(self, fund: Fund, grant: QuotaGrant) -> None:
        """Depois dos jogadores e dos bots, as cotas que o formador de mercado compra da sobra nascem nas mãos dele ao preço fixo da emissão, pagas com o caixa sintético dele."""
        issuance, account = fund.issuance, fund.account
        left, quotas = account.offer_remaining, grant.quotas
        if issuance is None or not left or quotas <= 0:
            return
        price = issuance.price
        account.offer_remaining = left - quotas if left > quotas else None
        account.subscribe_maker(quotas, price)
        self._engine.credit_fund_subscription(account.client_id, quotas * price)
        if self._investor_pool is not None:
            self._investor_pool.spend(grant.paid)
        account.record_trade(quotas, price)
        self._record_offer_sale(fund.ticker, None, quotas, price)

    def _close_issuance(self, fund: Fund, day: date) -> None:
        """Encerra a emissão: tira a sobra do livro e grava o fechamento; o que não vendeu não nasce."""
        issuance = fund.issuance
        if issuance is None:
            return
        self._offer.close(fund.ticker)
        closed = issuance.model_copy(update={"closed_on": day})
        repository.fund.save_issuance(closed, list(fund.issuance_rights.values()))
        fund.issuance = None
        fund.issuance_rights = {}
        self._save(fund)
        self._announce(
            day, headlines.issuance_closed(fund.ticker, closed.sold, closed.quotas)
        )

    # =========================
    # Recompra
    # =========================

    def open_buyback(
        self, ticker: str, quantity: Decimal, max_price: Decimal
    ) -> FundBuybackDTO:
        """Abre a recompra: uma ordem de compra da gestora no livro, paga com o caixa dela.

        As cotas compradas deixam de existir. O PL por cota conta o caixa reservado da ordem,
        e por isso ele só se move com o negócio.
        """
        fund = self._funds[ticker]
        self._sync_buyback(fund)
        account = fund.account
        if fund.nav is None or not fund.listed:
            raise ConflictError(
                "A recompra vale para uma gestora com a oferta pública aberta"
            )
        if account.offer_remaining is not None or fund.issuance is not None:
            raise ConflictError("Encerre a oferta ou a emissão antes de recomprar")
        if fund.buyback is not None:
            raise ConflictError("A gestora já tem uma recompra em aberto")
        if MERGE in fund.assemblies:
            raise ConflictError(
                "A gestora tem uma fusão em votação e não recompra cotas até o resultado"
            )
        if quantity <= 0 or quantity != quantity.to_integral_value():
            raise UnprocessableEntityError("Informe uma quantidade inteira de cotas")
        if quantity >= account.quotas:
            raise UnprocessableEntityError("A recompra não pode levar todas as cotas")
        price = round_cents(max_price, ROUND_HALF_EVEN)
        if price <= 0:
            raise UnprocessableEntityError("O preço máximo precisa ser maior que zero")
        if self._engine.get_cash(account.client_id) < price * quantity:
            raise UnprocessableEntityError(
                "O caixa da gestora não cobre a recompra ao preço máximo"
            )

        today = self._engine.current_date
        buyback = repository.fund.create_buyback(
            fund.terms.id,
            FundBuybackDTO(
                id=0,
                announced_on=today,
                quantity=quantity,
                max_price=price,
                bought=Decimal(0),
                paid=Decimal(0),
                state=FundBuybackState.OPEN,
            ),
        )
        order = LimitOrder(
            client_id=account.client_id,
            ticker=ticker,
            size=quantity,
            action=OrderAction.BUY,
            placed_on=today,
            price=float(price),
        )
        # A recompra existe antes do envio: a ordem pode casar já na submissão
        fund.buyback = buyback
        fund.buyback_order = order
        try:
            self._engine.matching_engine.submit(order)
        except Exception:
            self._finish_buyback(fund, FundBuybackState.CANCELED)
            raise
        self._announce(today, headlines.buyback_opened(ticker, quantity, price))
        self._sync_buyback(fund)
        return buyback

    def cancel_buyback(self, ticker: str) -> None:
        """Cancela o resto da recompra: o caixa reservado volta e o que já foi comprado fica queimado."""
        fund = self._funds[ticker]
        self._sync_buyback(fund)
        order = fund.buyback_order
        if fund.buyback is None or order is None:
            raise ConflictError("A gestora não tem recompra em aberto")
        self._engine.matching_engine.cancel(
            order_id=order.id, client_id=order.client_id
        )
        self._sync_buyback(fund)

    def buyback_of(self, fund: Fund) -> FundBuybackDTO | None:
        """A recompra em aberto da gestora, com o estado de agora."""
        self._sync_buyback(fund)
        return fund.buyback

    def _sync_buyback(self, fund: Fund) -> None:
        """A recompra termina quando a ordem sai do livro: executada por inteiro ou cancelada."""
        order = fund.buyback_order
        if fund.buyback is None or order is None:
            return
        if order.status in (OrderStatus.PENDING, OrderStatus.PARTIAL):
            return
        self._finish_buyback(
            fund,
            FundBuybackState.DONE
            if order.status is OrderStatus.EXECUTED
            else FundBuybackState.CANCELED,
        )

    def _finish_buyback(self, fund: Fund, state: FundBuybackState) -> None:
        buyback = fund.buyback
        if buyback is None:
            return
        repository.fund.save_buyback(buyback.model_copy(update={"state": state}))
        fund.buyback = None
        fund.buyback_order = None

    def _record_buyback(self, ticker: str, size: Decimal, price: Decimal) -> None:
        """Cada compra da recompra soma as cotas queimadas e o que foi pago por elas."""
        fund = self._funds[ticker]
        buyback = fund.buyback
        if buyback is None:
            return
        fund.buyback = buyback.model_copy(
            update={
                "bought": buyback.bought + size,
                "paid": buyback.paid + size * price,
            }
        )
        repository.fund.save_buyback(fund.buyback)
        self._save(fund)

    # =========================
    # Assembleia
    # =========================

    def convene_assembly(
        self, ticker: str, convener: PlayerDTO, candidate_nickname: str | None
    ) -> None:
        """Convoca a assembleia de troca de gestor; com o próprio convocador indicado a votação abre já."""
        fund = self._funds[ticker]
        today = self._engine.current_date
        self._ensure_other_team(fund, convener, candidate_nickname)
        self._assemblies.convene(fund, convener, candidate_nickname, today)
        self._announce_voting_opened(fund, today)

    def answer_assembly_invite(
        self, ticker: str, player: PlayerDTO, accept: bool
    ) -> None:
        """O aliado indicado aceita (a votação abre) ou recusa o convite."""
        fund = self._funds[ticker]
        today = self._engine.current_date
        self._assemblies.answer(fund, player, accept, today)
        self._announce_voting_opened(fund, today)

    def cancel_assembly(self, ticker: str, player: PlayerDTO) -> None:
        """Quem convocou cancela o convite que o aliado ainda não respondeu."""
        self._assemblies.cancel(self._funds[ticker], player, self._engine.current_date)

    def propose_fee_increase(
        self,
        ticker: str,
        proposer: PlayerDTO,
        management_fee: Decimal,
        performance_fee: Decimal,
    ) -> None:
        """O gestor principal leva um aumento de taxa à votação dos cotistas."""
        fund = self._funds[ticker]
        self._assemblies.propose_fee(
            fund, proposer, management_fee, performance_fee, self._engine.current_date
        )

    def propose_risk_type(
        self, ticker: str, proposer: PlayerDTO, risk_type: FundRiskType
    ) -> None:
        """O gestor principal leva a troca do tipo de risco à votação dos cotistas."""
        fund = self._funds[ticker]
        self._assemblies.propose_risk_type(
            fund, proposer, risk_type, self._engine.current_date
        )

    # =========================
    # Fusão
    # =========================

    def merge_block(
        self, fund: Fund, player: PlayerDTO
    ) -> tuple[FundAssemblyBlock | None, date | None]:
        """Por que `player` não propõe a fusão a partir desta gestora; nulo quando pode.

        Vale a gestora e a existência de outra que o mesmo gestor gere e que também esteja livre.
        """
        block, next_allowed = self._merge_fund_block(fund, player)
        if block is not None:
            return block, next_allowed
        if not self.merge_partners(fund, player):
            return "no_partner", None
        return None, None

    def _merge_fund_block(
        self, fund: Fund, player: PlayerDTO
    ) -> tuple[FundAssemblyBlock | None, date | None]:
        """Os impedimentos desta gestora para entrar numa fusão: os da assembleia, o congelamento do gestor e as ofertas em aberto."""
        block, next_allowed = self._assemblies.block_for(
            fund, player, self._engine.current_date, MERGE
        )
        if block is not None:
            return block, next_allowed
        frozen_until = self.frozen_until(fund)
        if frozen_until is not None:
            return "frozen", frozen_until
        if self._merge_busy(fund):
            return "busy", None
        return None, None

    def merge_partners(self, fund: Fund, player: PlayerDTO) -> list[Fund]:
        """As outras gestoras que `player` gere e que podem se fundir com esta: as duas livres de impedimento para a fusão."""
        if self._merge_fund_block(fund, player)[0] is not None:
            return []
        return [
            other
            for other in self.managed_by(player.id)
            if other is not fund and self._merge_fund_block(other, player)[0] is None
        ]

    def _merge_busy(self, fund: Fund) -> bool:
        """Se a gestora tem emissão, oferta, recompra, oferta dirigida ou operação alavancada (aberta ou em ordem pendente) em aberto."""
        client_id = fund.account.client_id
        return (
            fund.issuance is not None
            or fund.account.offer_remaining is not None
            or fund.buyback is not None
            or fund.directed is not None
            or bool(self._engine.leverage.book(client_id))
            or self._engine.broker.pending_own_money(client_id) > 0
        )

    def propose_merge(
        self, mother_id: int, daughter_id: int, proposer: PlayerDTO
    ) -> None:
        """O gestor principal das duas leva a fusão às duas assembleias: a primeira incorpora a segunda."""
        if mother_id == daughter_id:
            raise UnprocessableEntityError("A fusão junta duas gestoras diferentes")
        mother = self.by_id(mother_id)
        daughter = self.by_id(daughter_id)
        for fund in (mother, daughter):
            block, next_allowed = self._merge_fund_block(fund, proposer)
            if block == "manager_only":
                raise ForbiddenError("Só o gestor propõe a fusão.")
            if block is not None:
                raise ConflictError(assembly_block_message(block, next_allowed))
        self._assemblies.propose_merge(
            mother, daughter, proposer, self._engine.current_date
        )

    def merge_preview(self, mother_id: int, daughter_id: int) -> FundMergePreviewDTO:
        """A troca de cotas e a incorporadora depois da fusão, pelos números de hoje."""
        mother = self.by_id(mother_id)
        daughter = self.by_id(daughter_id)
        valuation = self._merge_valuation(mother, daughter)
        ratio = self._merge_ratio(valuation.mother_nav, valuation.daughter_nav)
        quotas_after = (
            mother.account.quotas
            - valuation.cancelled_mother_quotas
            + converted_quotas(
                daughter.account.quotas - valuation.cancelled_daughter_quotas, ratio
            )
            if ratio is not None
            else None
        )
        return FundMergePreviewDTO(
            mother=self._merge_side(mother, valuation.mother_nav),
            daughter=self._merge_side(daughter, valuation.daughter_nav),
            ratio=ratio,
            mother_quotas=mother.account.quotas,
            daughter_quotas=daughter.account.quotas,
            quotas_after=quotas_after,
            equity_after=quotas_after * valuation.mother_nav
            if quotas_after is not None and valuation.mother_nav is not None
            else None,
        )

    @staticmethod
    def _merge_ratio(
        mother_nav: Decimal | None, daughter_nav: Decimal | None
    ) -> Decimal | None:
        if mother_nav is None or daughter_nav is None or mother_nav <= 0:
            return None
        return exchange_ratio(daughter_nav, mother_nav)

    def _merge_valuation(self, mother: Fund, daughter: Fund) -> MergeValuation:
        """O PL por cota das duas e as cotas cruzadas que a fusão cancela.

        A cota de uma que está na carteira da outra vale o PL por cota da primeira, e não o
        preço de mercado: o PL por cota de cada gestora sai das duas contas resolvidas juntas.
        """
        held_by_mother = self._held_quotas(mother, daughter)
        held_by_daughter = self._held_quotas(daughter, mother)
        navs = circular_navs(
            self._assets_without(mother, daughter),
            self._assets_without(daughter, mother),
            mother.account.quotas,
            daughter.account.quotas,
            held_by_mother,
            held_by_daughter,
        )
        mother_nav, daughter_nav = navs if navs is not None else (None, None)
        return MergeValuation(
            mother_nav=mother_nav,
            daughter_nav=daughter_nav,
            cancelled_daughter_quotas=held_by_mother,
            cancelled_mother_quotas=held_by_daughter,
        )

    def _held_quotas(self, holder: Fund, other: Fund) -> Decimal:
        """As cotas de `other` na carteira da gestora `holder`."""
        position = self._engine.broker.get_positions(holder.account.client_id).get(
            other.ticker
        )
        return position.size if position is not None else Decimal(0)

    def _assets_without(self, fund: Fund, other: Fund) -> Decimal:
        """O patrimônio líquido da carteira de `fund` sem as cotas de `other` que ela tenha."""
        engine = self._engine
        net = self._net_worth(fund.account.client_id)
        position = engine.broker.get_positions(fund.account.client_id).get(other.ticker)
        if position is not None and position.size > 0:
            net -= engine.get_current_price(position) * position.size
        return net

    def _merge_side(self, fund: Fund, nav: Decimal | None) -> FundMergeSideDTO:
        return FundMergeSideDTO(
            fund_id=fund.terms.id,
            ticker=fund.ticker,
            name=fund.terms.name,
            nav=nav,
            cash=self._engine.get_cash(fund.account.client_id),
        )

    def merge_title(self, assembly: FundAssemblyDTO) -> str:
        """O que a fusão da votação faz com esta gestora, para o título da pendência: incorporar a outra ou ser incorporada por ela."""
        partner_id = assembly.partner_fund_id or 0
        partner = self._fund_by_id(partner_id)
        merged = self._closed.get(partner_id)
        name = (
            partner.terms.name
            if partner is not None
            else merged.name
            if merged is not None
            else "outra gestora"
        )
        return (
            f"ser incorporada pela {name}"
            if assembly.absorbed
            else f"incorporar a {name}"
        )

    def _fund_by_id(self, fund_id: int) -> Fund | None:
        return next((f for f in self._funds.values() if f.terms.id == fund_id), None)

    def _merge_plan(self, mother: Fund, daughter: Fund) -> MergePlan:
        """A troca de cotas e a saída de quem votou contra na incorporada, pelos números e votos de agora."""
        valuation = self._merge_valuation(mother, daughter)
        exits: list[MergeExit] = []
        if valuation.daughter_nav is not None:
            votes = daughter.assembly_votes.get(MERGE, {})
            price = exit_price(valuation.daughter_nav)
            exits = [
                MergeExit(player_id, quotas, price * quotas)
                for player_id, quotas in self._assemblies.holdings(daughter).items()
                if votes.get(player_id) is False
            ]
        return MergePlan(
            mother_nav=valuation.mother_nav,
            daughter_nav=valuation.daughter_nav,
            ratio=self._merge_ratio(valuation.mother_nav, valuation.daughter_nav),
            exits=exits,
            cash=settle_exits(
                sum((e.amount for e in exits), Decimal(0)),
                self._engine.coverable_cash(daughter.account.client_id),
                self._engine.coverable_cash(mother.account.client_id),
            ),
            cancelled_daughter_quotas=valuation.cancelled_daughter_quotas,
            cancelled_mother_quotas=valuation.cancelled_mother_quotas,
        )

    def _merge_view(
        self, fund: Fund, assembly: FundAssemblyDTO
    ) -> FundAssemblyMergeDTO | None:
        """A fusão da votação como a gestora `fund` a vê: as duas pontas, a troca e a saída de quem vota contra."""
        if assembly.agenda is not MERGE or assembly.partner_fund_id is None:
            return None
        other = self._fund_by_id(assembly.partner_fund_id)
        if other is None:
            return None
        mother, daughter = (other, fund) if assembly.absorbed else (fund, other)
        plan = self._merge_plan(mother, daughter)
        partner_score = self._assemblies.score(other, MERGE)
        voted = partner_score.in_favor + partner_score.against
        return FundAssemblyMergeDTO(
            mother=self._merge_side(mother, plan.mother_nav),
            daughter=self._merge_side(daughter, plan.daughter_nav),
            is_mother=fund is mother,
            ratio=plan.ratio,
            partner_tally=FundAssemblyTallyDTO(
                in_favor=partner_score.in_favor,
                against=partner_score.against,
                abstention=partner_score.abstention,
                total=partner_score.total,
                missing_to_win=partner_score.missing_to_win,
            ),
            partner_voted_share=ratio(voted, partner_score.total),
            partner_in_favor_share=partner_score.in_favor / voted
            if voted > 0
            else None,
            exit_quotas=plan.exit_quotas,
            exit_amount=plan.cash.total,
            shortfall=plan.cash.shortfall,
        )

    def _advance_merges(self, today: date) -> None:
        """O fechamento das fusões que chegaram ao último pregão: as duas assembleias apuradas juntas."""
        for mother in [
            f
            for f in self._funds.values()
            if (a := f.assemblies.get(MERGE)) is not None
            and not a.absorbed
            and self._assemblies.merge_ready(f, today)
        ]:
            assembly = mother.assemblies[MERGE]
            daughter = (
                self._fund_by_id(assembly.partner_fund_id)
                if assembly.partner_fund_id is not None
                else None
            )
            if daughter is None or MERGE not in daughter.assemblies:
                self._assemblies.close_merge(mother, today, approved=False)
                continue
            self._close_merge(mother, daughter, today)

    def _close_merge(self, mother: Fund, daughter: Fund, today: date) -> None:
        """A fusão passa quando as duas assembleias aprovam e o caixa das duas, com a renda fixa que a cobertura vende, paga a saída de quem votou contra; senão as gestoras seguem separadas."""
        # A taxa a pagar sai do caixa antes de a saída ser calculada sobre ele
        self.settle_payable(mother)
        self.settle_payable(daughter)
        won = (
            self._assemblies.score(mother, MERGE).wins
            and self._assemblies.score(daughter, MERGE).wins
        )
        # Com as duas assembleias a favor, o rendimento já apurado das duas é pago aos cotistas de
        # hoje antes de o plano medir caixa e PL por cota: a saída e a razão de troca partem do
        # patrimônio sem esse dinheiro, e as cotas convertidas nascem sem direito a ele
        if won:
            self._pay_distribution(daughter, today)
            self._pay_distribution(mother, today)
        plan = self._merge_plan(mother, daughter)
        voted = won and plan.ratio is not None
        approved = voted and plan.cash.shortfall == 0
        # A fusão que ganhou no voto e caiu por falta de caixa guarda o quanto faltou
        shortfall = plan.cash.shortfall if voted else Decimal(0)
        self._assemblies.close_merge(mother, today, approved, shortfall)
        self._assemblies.close_merge(daughter, today, approved, shortfall)
        if approved:
            self._merge(mother, daughter, plan, today)

    def _merge(
        self, mother: Fund, daughter: Fund, plan: MergePlan, today: date
    ) -> None:
        """A incorporadora fica com tudo da incorporada e os cotistas dela trocam as cotas; a incorporada deixa o mercado.

        A ordem é a do dinheiro: quem votou contra sai pelo caixa da incorporada, o caixa que
        sobra passa à incorporadora, que completa o que faltou do próprio, e só depois entram as
        posições, a renda fixa e as dívidas. As cotas que uma gestora tinha da outra são
        canceladas antes da troca: a incorporadora não recebe conversão por elas e o PL por cota
        do plano já as contou pelo valor patrimonial, o que deixa quem fica sem ganho nem perda.
        """
        if plan.ratio is None or plan.daughter_nav is None or plan.mother_nav is None:
            return
        engine = self._engine
        broker = engine.broker
        d_client = daughter.account.client_id
        m_client = mother.account.client_id
        engine.matching_engine.cancel_ticker(daughter.ticker)
        engine.matching_engine.cancel_all(d_client)
        self._close_assemblies(daughter, today)
        # A estratégia automática da incorporada acaba com ela
        self._stop_automatic(daughter, "A gestora foi incorporada: o automático acabou")
        # Saída de quem votou contra: venda das cotas ao PL por cota, paga pelo caixa da incorporada
        price = exit_price(plan.daughter_nav)
        for leaving in plan.exits:
            broker.sell_to_fund(
                self._client_of_player(leaving.player_id),
                daughter.ticker,
                leaving.quotas,
                price,
            )
        if plan.cash.from_daughter > 0:
            engine.cover_before_debit(
                d_client, plan.cash.from_daughter, CashflowEventType.FUND_MERGE_EXIT
            )
            engine.charge_fund_merge_exit(d_client, plan.cash.from_daughter)
        # A série em lados opostos fecha com o caixa da incorporada ainda nela
        engine.derivatives.close_opposing(d_client, m_client)
        # O caixa que sobrou na incorporada passa à incorporadora, e ela completa a saída
        leftover = engine.get_cash(d_client)
        if leftover > 0:
            engine.merge_cash(d_client, m_client, leftover)
        elif leftover < 0:
            engine.merge_cash(m_client, d_client, -leftover)
        if plan.cash.from_mother > 0:
            engine.cover_before_debit(
                m_client, plan.cash.from_mother, CashflowEventType.FUND_MERGE_EXIT
            )
            engine.charge_fund_merge_exit(m_client, plan.cash.from_mother)

        # As cotas cruzadas deixam de existir, uma em cada lado
        daughter.account.burn(broker.cancel_position(m_client, daughter.ticker))
        mother.account.burn(broker.cancel_position(d_client, mother.ticker))

        # A carteira: ações, renda fixa e empréstimos
        for ticker, position in list(broker.get_positions(d_client).items()):
            if position.size > 0:
                broker.merge_position(d_client, m_client, ticker, position.size)
        engine.derivatives.transfer(d_client, m_client)
        engine.fixed_broker.transfer_all(d_client, m_client)
        engine.credit_book.transfer_loans(d_client, m_client)

        # Os cotistas da incorporada trocam as cotas; o que não fecha uma cota inteira vem em dinheiro
        issued = Decimal(0)
        for holder, quotas in self._holders(daughter):
            converted = converted_quotas(quotas, plan.ratio)
            remainder = conversion_remainder(
                quotas, plan.daughter_nav, converted, plan.mother_nav
            )
            broker.convert_position(holder, daughter.ticker, mother.ticker, converted)
            if remainder > 0:
                engine.merge_cash(m_client, holder, remainder)
            issued += converted
        maker_issued = converted_quotas(daughter.account.maker_quotas, plan.ratio)
        mother.account.quotas += issued + maker_issued
        mother.account.receive_maker(maker_issued)

        # A taxa que a incorporada ainda devia passa a dever à incorporadora
        mother.terms = mother.terms.model_copy(
            update={
                "management_fee_payable": mother.terms.management_fee_payable
                + daughter.terms.management_fee_payable,
                "performance_fee_payable": mother.terms.performance_fee_payable
                + daughter.terms.performance_fee_payable,
            }
        )
        daughter.terms = daughter.terms.model_copy(
            update={
                "management_fee_payable": Decimal(0),
                "performance_fee_payable": Decimal(0),
            }
        )
        self._publish_fee_payable(daughter)
        self._publish_fee_payable(mother)

        self._drop_invites(daughter)

        # A incorporada deixa o mercado: a gestora sai dos mapas vivos e guarda só o registro
        daughter.account.quotas = Decimal(0)
        daughter.account.maker_quotas = Decimal(0)
        daughter.terms = daughter.terms.model_copy(
            update={"merged_into_fund_id": mother.terms.id, "merged_on": today}
        )
        self._save(daughter)
        self._leave_market(daughter)

        mother.nav = self._nav(mother)
        self._save(mother)
        self._announce(
            today,
            headlines.funds_merged(
                mother.ticker, daughter.ticker, plan.ratio, plan.exit_quotas
            ),
        )

    def _cancel_merge(self, fund: Fund) -> None:
        """A fusão é do gestor principal das duas: com a gestão mudando de mãos as duas votações encerram sem resultado."""
        assembly = fund.assemblies.get(MERGE)
        if assembly is None:
            return
        today = self._engine.current_date
        partner = (
            self._fund_by_id(assembly.partner_fund_id)
            if assembly.partner_fund_id is not None
            else None
        )
        self._assemblies.cancel_open(fund, MERGE, today)
        if partner is not None:
            self._assemblies.cancel_open(partner, MERGE, today)

    def _close_assemblies(self, fund: Fund, today: date) -> None:
        """As assembleias abertas da gestora que sai do mercado encerram sem resultado, e a
        parceira de uma fusão em votação volta ao normal."""
        self._cancel_merge(fund)
        for agenda in FundAssemblyAgenda:
            self._assemblies.cancel_open(fund, agenda, today)

    def _drop_invites(self, fund: Fund) -> None:
        """Os convites de co-gestão sem resposta caem com a gestora."""
        for invited in [
            c for c in fund.comanagers if c.status is FundComanagerStatus.INVITED
        ]:
            self._comanagers.drop(fund, invited.player_id)

    def _leave_market(self, fund: Fund) -> None:
        """A gestora encerrada sai dos mapas vivos e guarda só o registro."""
        ticker = fund.ticker
        self._funds.pop(ticker, None)
        self._accounts.pop(ticker, None)
        self._engine.broker.maker_accounts.pop(ticker, None)
        self._engine.fund_references.pop(ticker, None)
        self._engine.ranking_prices.pop(ticker, None)
        self._takeover_orders.pop(ticker, None)
        self._closed[fund.terms.id] = fund.terms

    # =========================
    # Quebra
    # =========================

    def close_broken(self, today: date) -> None:
        """Fecha as gestoras sem patrimônio. A quebra de uma zera as cotas dela na carteira das
        outras, e a que isso deixa sem patrimônio quebra junto."""
        lost: list[Fund] = []
        while broken := [f for f in self._funds.values() if self._is_insolvent(f)]:
            # As cotas de todas saem a zero antes da liquidação: uma não vende a cota da outra
            for fund in broken:
                self._write_off_quota(fund, today)
            for fund in broken:
                self._liquidate(fund, today)
            lost += broken
        # A eliminação vem com o mercado já acertado: os postos que sobram vão a quem tem cota
        for fund in lost:
            manager = fund.terms.manager_player_id
            if (
                self._manager_cap is not None
                and manager == fund.terms.founder_player_id
            ):
                self._eliminate(manager, fund, today)

    def _net_worth(self, client_id: UUID) -> Decimal:
        """O patrimônio líquido da gestora; o caixa que as ordens pendentes seguram é dela."""
        balance = self._engine.balance_sheet(client_id)
        return (
            balance.total_cash
            + self._engine.broker.reserved_cash_of(client_id)
            + balance.total_equity
            + balance.total_fixed
            - balance.total_debt
        )

    def _is_insolvent(self, fund: Fund) -> bool:
        """Sem patrimônio: abaixo de zero, ou zerado com cota em circulação."""
        net_worth = self._net_worth(fund.account.client_id)
        return net_worth < 0 or (net_worth == 0 and fund.account.quotas > 0)

    def _write_off_quota(self, fund: Fund, today: date) -> None:
        """A cota sai do mercado a zero: as ordens dela caem com o dinheiro reservado de volta,
        a oferta, a emissão e a recompra encerram, e cada cotista a vende a zero."""
        ticker = fund.ticker
        self._cancel_takeover_order(ticker)
        if fund.issuance is not None:
            self._close_issuance(fund, today)
        elif fund.account.offer_remaining is not None:
            self._close_offer(fund, today)
        self._maker.withdraw(ticker)
        self._engine.matching_engine.cancel_ticker(ticker)
        self._finish_buyback(fund, FundBuybackState.CANCELED)
        for client_id in self._holding_accounts(fund):
            self._engine.broker.write_off(client_id, ticker)

    def _liquidate(self, fund: Fund, today: date) -> None:
        """A carteira da quebrada é encerrada ao preço do dia, e a corretora fica com o que
        sobra e absorve o que falta: empréstimo, margem e taxa a pagar."""
        engine = self._engine
        client_id = fund.account.client_id
        self._stop_automatic(fund, "A gestora quebrou: o automático acabou")
        engine.matching_engine.cancel_all(client_id)
        self._close_assemblies(fund, today)
        self._directed.cancel(fund)
        self._drop_invites(fund)

        # As opções e os contratos fecham antes: soltam as ações presas
        engine.derivatives.close_all(client_id)
        self._close_positions(client_id)
        engine.fixed_broker.seize_all(client_id)
        engine.credit_book.write_off(client_id)
        fund.terms = fund.terms.model_copy(
            update={
                "management_fee_payable": Decimal(0),
                "performance_fee_payable": Decimal(0),
                "broken_on": today,
            }
        )
        engine.close_cash(client_id)

        fund.account.quotas = Decimal(0)
        fund.account.maker_quotas = Decimal(0)
        self._save(fund)
        engine.fund_fee_payable.pop(client_id, None)
        self._leave_market(fund)
        self._announce(today, headlines.fund_broke(fund.terms.name, fund.ticker))

    def _close_positions(self, client_id: UUID) -> None:
        """A operação alavancada encerra pelo corte forçado, e o resto é vendido ao formador."""
        engine = self._engine
        broker = engine.broker
        for ticker, position in list(broker.get_positions(client_id).items()):
            size = position.size
            if size == 0:
                continue
            price = engine.get_current_price(position)
            if engine.leverage.side(client_id, ticker) is not None:
                broker.force_close(client_id, ticker, abs(size), price)
                continue
            broker.sell_to_fund(client_id, ticker, size, price)
            # O papel com formador próprio (cota de gestora, estatal) passa ao estoque dele
            if (account := broker.maker_accounts.get(ticker)) is not None:
                account.maker_trade(OrderAction.BUY, size, price)
                if (other := self._funds.get(ticker)) is not None:
                    self._save(other)

    def cast_assembly_vote(
        self, ticker: str, agenda: FundAssemblyAgenda, player: PlayerDTO, in_favor: bool
    ) -> None:
        """O cotista vota na pauta aberta; mudar o voto vale até o fim."""
        self._assemblies.vote(
            self._funds[ticker], agenda, player, in_favor, self._engine.current_date
        )

    def open_votes_for(self, player: PlayerDTO) -> list[tuple[Fund, FundAssemblyDTO]]:
        """As votações abertas em que `player` pode votar e ainda não votou, com a gestora de cada uma."""
        return [
            (fund, assembly)
            for fund in self._funds.values()
            for assembly in self._assemblies.open_votes_for(fund, player)
        ]

    def assembly_panel(
        self,
        fund: Fund,
        viewer: PlayerDTO,
        nicknames: Mapping[int, str],
        colors: Mapping[int, str],
    ) -> FundAssemblyPanelDTO:
        """A seção Assembleia da gestora como `viewer` a vê."""
        partners = {
            other.terms.id: (other.ticker, other.terms.name)
            for other in self._funds.values()
        } | {terms.id: (terms.ticker, terms.name) for terms in self._closed.values()}
        panel = self._assemblies.panel(
            fund,
            viewer,
            self._engine.current_date,
            nicknames,
            colors,
            self._merge_view,
            partners,
            [
                self._merge_side(other, self._merge_valuation(fund, other).daughter_nav)
                for other in self.merge_partners(fund, viewer)
            ],
        )
        # A fusão depende da outra gestora: o bloqueio dela vem daqui
        block, next_allowed = self.merge_block(fund, viewer)
        own_team = self._on_managers_team(fund, viewer)
        options = [
            FundAssemblyOptionDTO(
                agenda=MERGE,
                can_convene=block is None,
                block=block,
                next_allowed_on=next_allowed,
            )
            if option.agenda is MERGE
            else option.model_copy(update={"can_convene": False, "block": "team"})
            if option.agenda is SWAP and own_team
            else option
            for option in panel.options
        ]
        return panel.model_copy(update={"options": options})

    def invites_for(self, player: PlayerDTO) -> list[tuple[Fund, FundAssemblyDTO, str]]:
        """Os convites de assembleia que esperam a resposta de `player`: a gestora, o convite e o apelido de quem convocou."""
        names = self._nicknames()
        return [
            (fund, invite, names.get(invite.convener_player_id, "?"))
            for fund in self._funds.values()
            if (invite := fund.assemblies.get(SWAP)) is not None
            and invite.status is FundAssemblyStatus.INVITED
            and invite.candidate_player_id == player.id
        ]

    # =========================
    # Co-gestores
    # =========================

    def invite_comanager(
        self, ticker: str, nickname: str, share: Decimal
    ) -> FundComanagerDTO:
        """O principal convida um jogador a co-gestor, reservando a parte dele nas taxas."""
        self._ensure_teams_open()
        return self._comanagers.invite(
            self._funds[ticker], nickname, share, self._engine.current_date
        )

    def seat_comanager(self, ticker: str, player_id: int, share: Decimal) -> None:
        """O co-gestor combinado no lobby entra ativo na gestora recém-fundada."""
        self._comanagers.seat(
            self._funds[ticker], player_id, share, self._engine.current_date
        )

    def answer_comanager_invite(
        self, ticker: str, player: PlayerDTO, accept: bool
    ) -> FundComanagerDTO:
        """O convidado aceita (a parte vale nas taxas do mês seguinte) ou recusa.

        Com a gestora congelada pela presidência do principal, o co-gestor que aceita assume
        na hora, com o presidente em licença, e a carteira descongela.
        """
        self._ensure_teams_open()
        fund = self._funds[ticker]
        answered = self._comanagers.answer(
            fund, player, accept, self._engine.current_date
        )
        president_id = fund.terms.manager_player_id
        if (
            accept
            and self.frozen_until(fund) is not None
            and self._manager_frozen_until(player.id) is None
        ):
            self._hand_over(fund, answered, answered.future_share, president_id)
        return answered

    def change_comanager_share(
        self, ticker: str, player_id: int, share: Decimal
    ) -> FundComanagerDTO:
        """Pede a parte nova do co-gestor, que vale nas taxas do mês seguinte."""
        return self._comanagers.change_share(
            self._funds[ticker], player_id, share, self._engine.current_date
        )

    def remove_comanager(self, ticker: str, player_id: int) -> FundComanagerDTO:
        """O principal tira o co-gestor ou retira o convite; o acesso acaba no mesmo pregão."""
        self._ensure_teams_open()
        fund = self._funds[ticker]
        removed = self._comanagers.remove(fund, player_id, self._engine.current_date)
        self._directed.cancel_of(fund, player_id)
        return removed

    def leave_comanagement(self, ticker: str, player: PlayerDTO) -> None:
        """O co-gestor deixa a gestão; o acesso acaba no mesmo pregão."""
        self._ensure_teams_open()
        fund = self._funds[ticker]
        self._comanagers.leave(fund, player, self._engine.current_date)
        self._directed.cancel_of(fund, player.id)

    def comanager_invites_for(
        self, player: PlayerDTO
    ) -> list[tuple[Fund, FundComanagerDTO, str, date]]:
        """Os convites de co-gestão que esperam `player`: a gestora, o convite, o apelido do principal e o último dia dele."""
        names = self._nicknames()
        return [
            (
                fund,
                comanager,
                names.get(fund.terms.manager_player_id, "?"),
                expires_on(comanager),
            )
            for fund in self._funds.values()
            for comanager in fund.comanagers
            if comanager.player_id == player.id
            and comanager.status is FundComanagerStatus.INVITED
        ]

    def founding_blocked_until(self, player_id: int) -> date | None:
        """Até quando o gestor que perdeu a gestora, por assembleia ou quebra, não funda outra."""
        return self._assemblies.founding_blocked_until(
            player_id, self._engine.current_date
        )

    def _announce_voting_opened(self, fund: Fund, today: date) -> None:
        """A manchete da convocação sai quando a votação abre."""
        assembly = fund.assemblies.get(SWAP)
        if (
            assembly is None
            or assembly.status is not FundAssemblyStatus.VOTING
            or assembly.candidate_player_id is None
        ):
            return
        names = self._nicknames()
        self._announce(
            today,
            headlines.assembly_called(
                fund.ticker,
                names.get(assembly.convener_player_id, "?"),
                names.get(assembly.candidate_player_id, "?"),
                assembly.ends_on,
            ),
        )

    def _advance_assembly(self, fund: Fund, today: date) -> None:
        """O fechamento do pregão da assembleia: o convite sem resposta cai e a votação do
        último pregão é apurada; se a troca vence, o candidato assume na hora, e o aumento de
        taxa aprovado vale no mês seguinte ao resultado."""
        self._assemblies.expire_invite(fund, today)
        for agenda in FundAssemblyAgenda:
            closed = self._assemblies.close_voting(fund, agenda, today)
            if closed is not None:
                self._apply_outcome(fund, closed[0], today)

    def _apply_outcome(
        self, fund: Fund, assembly: FundAssemblyDTO, today: date
    ) -> None:
        """Aplica o desfecho da pauta que acabou de fechar."""
        if assembly.agenda is FEE:
            self._apply_fee_outcome(fund, assembly, today)
            return
        if assembly.agenda is RISK:
            self._apply_risk_type_outcome(fund, assembly, today)
            return
        candidate_id = assembly.candidate_player_id
        if candidate_id is None:
            return
        names = self._nicknames()
        if assembly.status is FundAssemblyStatus.REPLACED:
            self._replace_manager(fund, candidate_id)
            if self._teams is not None:
                self._release_comanagers(fund, today)
            self._announce(
                today,
                headlines.assembly_replaced(
                    fund.ticker,
                    names.get(assembly.previous_manager_player_id, "?"),
                    names.get(candidate_id, "?"),
                ),
            )
            if (
                self._manager_cap is not None
                and assembly.previous_manager_player_id == fund.terms.founder_player_id
            ):
                self._eliminate(assembly.previous_manager_player_id, fund, today)
        else:
            self._announce(
                today,
                headlines.assembly_kept(
                    fund.ticker, names.get(assembly.previous_manager_player_id, "?")
                ),
            )

    def _apply_fee_outcome(
        self, fund: Fund, assembly: FundAssemblyDTO, today: date
    ) -> None:
        """A taxa aprovada fica pendente e vale no primeiro dia útil do mês seguinte ao resultado."""
        if (
            assembly.status is not FundAssemblyStatus.APPROVED
            or assembly.closed_on is None
            or assembly.proposed_management_fee is None
            or assembly.proposed_performance_fee is None
        ):
            return
        fund.terms = fund.terms.model_copy(
            update={
                "pending_management_fee": assembly.proposed_management_fee,
                "pending_performance_fee": assembly.proposed_performance_fee,
                "pending_from": next_month_turn(assembly.closed_on),
            }
        )
        self._save(fund)
        if assembly.proposed_management_fee != assembly.previous_management_fee:
            self._announce(
                today,
                headlines.management_fee_changed(
                    fund.ticker, assembly.proposed_management_fee
                ),
            )
        if assembly.proposed_performance_fee != assembly.previous_performance_fee:
            self._announce(
                today,
                headlines.performance_fee_changed(
                    fund.ticker, assembly.proposed_performance_fee
                ),
            )

    def _apply_risk_type_outcome(
        self, fund: Fund, assembly: FundAssemblyDTO, today: date
    ) -> None:
        """O tipo aprovado vale no próprio fechamento; o uso acima do limite novo segue aberto."""
        risk_type = assembly.proposed_risk_type
        if assembly.status is not FundAssemblyStatus.APPROVED or risk_type is None:
            return
        fund.terms = fund.terms.model_copy(update={"risk_type": risk_type})
        self._save(fund)
        self._announce(today, headlines.risk_type_changed(fund.ticker, risk_type))

    def _eliminate(self, player_id: int, lost: Fund, today: date) -> None:
        """Quem perde a gestora que fundou, por assembleia ou quebra, sai da disputa, e em
        equipes a equipe inteira com ele: as ordens saem do livro e as outras gestoras que
        gerem passam ao maior cotista ativo de cada uma."""
        for loser in self._team_of(player_id):
            self._eliminated.setdefault(loser, today)
            self._engine.matching_engine.cancel_all(self._client_of_player(loser))
        for fund in self._funds.values():
            if fund is lost or fund.terms.manager_player_id not in self._eliminated:
                continue
            holders = {
                holder: size
                for holder, size in self._assemblies.holdings(fund).items()
                if holder not in self._eliminated
            }
            if holders:
                self._replace_manager(fund, max(holders, key=lambda h: holders[h]))

    def _team_of(self, player_id: int) -> set[int]:
        """O jogador e, em equipes, os colegas de equipe dele."""
        if self._teams is None:
            return {player_id}
        teams = self._teams()
        team = teams.get(player_id)
        return {player_id} | {
            u for u, t in teams.items() if team is not None and t == team
        }

    def _release_comanagers(self, fund: Fund, today: date) -> None:
        """A gestora tomada perde os co-gestores da equipe que a perdeu: perdem o posto."""
        for comanager in list(fund.comanagers):
            self._comanagers.remove(fund, comanager.player_id, today)

    def _replace_manager(self, fund: Fund, manager_player_id: int) -> None:
        """O candidato assume: as ordens do gestor afastado saem do livro e a recompra dele cai.

        As propostas de taxa e de tipo de risco são do gestor que sai: as votações delas encerram
        sem resultado.
        """
        self._sync_buyback(fund)
        # A estratégia da carteira é do principal que sai: a gestora volta ao manual
        self._stop_automatic(fund, "A gestão mudou de mãos: a gestora voltou ao manual")
        for agenda in MANAGER_PROPOSALS:
            self._assemblies.cancel_open(fund, agenda, self._engine.current_date)
        self._cancel_merge(fund)
        # A oferta de cotas é do principal que sai
        self._directed.cancel(fund)
        # O candidato que já era co-gestor passa a principal e deixa a lista deles
        if any(c.player_id == manager_player_id for c in fund.comanagers):
            self._comanagers.drop(fund, manager_player_id)
        # A gestão muda de mão no dia de hoje: o "desde" do novo gestor começa aqui. Quem
        # estava em licença só retoma por `on_leave_office`: qualquer outra troca encerra a licença
        fund.terms = fund.terms.model_copy(
            update={
                "manager_player_id": manager_player_id,
                "manager_since": self._engine.current_date,
                "leave_manager_player_id": None,
                "leave_heir_share": None,
            }
        )
        self._engine.matching_engine.cancel_all(fund.account.client_id)
        self._finish_buyback(fund, FundBuybackState.CANCELED)

    def _ensure_teams_open(self) -> None:
        """Na aquisição hostil em equipes os co-gestores são os do lobby até o fim da partida."""
        if self._teams is not None:
            raise ConflictError(
                "Na aquisição hostil em equipes os times são fixos: não há convite, saída nem remoção de co-gestor."
            )

    def _on_managers_team(self, fund: Fund, player: PlayerDTO) -> bool:
        """Em equipes, `player` é da equipe de quem gere a gestora."""
        if self._teams is None:
            return False
        teams = self._teams()
        owner_team = teams.get(fund.terms.manager_player_id)
        return owner_team is not None and teams.get(player.id) == owner_team

    def _ensure_other_team(
        self, fund: Fund, convener: PlayerDTO, candidate_nickname: str | None
    ) -> None:
        """Em equipes a assembleia serve para tomar a gestora de outra equipe: quem é da equipe de quem gere a gestora não convoca nela nem é o indicado."""
        if self._teams is None:
            return
        candidate = next(
            (u for u in self.participants() if u.nickname == candidate_nickname), None
        )
        for member in (convener, candidate):
            if member is not None and self._on_managers_team(fund, member):
                raise ConflictError(
                    "Em equipes a assembleia serve para tomar a gestora de outra equipe: "
                    "quem é da equipe da gestora não convoca nela nem é o indicado."
                )

    def _nicknames(self) -> dict[int, str]:
        return {player.id: player.nickname for player in self.participants()}

    def on_office(self, manager_player_id: int) -> None:
        """O gestor assumiu a presidência: as ordens abertas das gestoras dele saem do livro.

        Com co-gestor ativo a gestora segue operando: o de maior parte vira o principal e o
        presidente sai da gestão em licença, com a parte do herdeiro guardada para `on_leave_office`.
        Sem co-gestor ela congela até o fim do mandato, salvo com a estratégia ligada, que mantém
        a carteira operando.
        """
        for fund in self._funds.values():
            if fund.terms.manager_player_id != manager_player_id:
                continue
            self._engine.matching_engine.cancel_all(fund.account.client_id)
            heir = heir_of(fund)
            if heir is None:
                continue
            self._hand_over(fund, heir, heir.share, manager_player_id)

    def _hand_over(
        self,
        fund: Fund,
        heir: FundComanagerDTO,
        heir_share: Decimal,
        president_id: int,
    ) -> None:
        """O herdeiro vira o principal e o presidente sai em licença, com a parte do herdeiro guardada para o retorno."""
        self._comanagers.succeed(fund, heir, self._engine.current_date)
        self._replace_manager(fund, heir.player_id)
        fund.terms = fund.terms.model_copy(
            update={
                "leave_manager_player_id": president_id,
                "leave_heir_share": heir_share,
            }
        )
        self._save(fund)

    def on_leave_office(self, president_id: int) -> None:
        """O presidente deixou a presidência sem reeleição (fim do mandato ou impeachment): a gestão volta a ele.

        Retoma a gestora que passou ao herdeiro, desde que o gestor de hoje ainda seja o herdeiro
        da posse (a troca por assembleia encerra a licença). O herdeiro volta a co-gestor com a
        parte de antes. A gestora que congelou sem herdeiro já volta a operar sozinha, porque o
        congelamento acaba junto com o mandato.
        """
        today = self._engine.current_date
        for fund in self._funds.values():
            # A gestora que seguiu no automático sob o presidente volta ao manual com o fim do mandato
            if fund.terms.manager_player_id == president_id:
                self._stop_automatic(
                    fund, "O mandato acabou: a gestora voltou ao manual"
                )
            if fund.terms.leave_manager_player_id != president_id:
                continue
            heir_id = fund.terms.manager_player_id
            heir_share = fund.terms.leave_heir_share
            self._replace_manager(fund, president_id)
            if heir_share is not None:
                self._comanagers.restore(fund, heir_id, heir_share, today)
            self._save(fund)

    def set_fees(
        self, ticker: str, management_fee: Decimal, performance_fee: Decimal
    ) -> None:
        """Pede as taxas novas, que valem no primeiro dia útil do mês seguinte.

        Pedir as taxas de hoje desfaz o pedido pendente. Cada taxa que muda vira manchete quando
        a gestora já é pública. Subir taxa de gestora com cotistas passa pela assembleia
        (`propose_fee_increase`); baixar vale sem votação.
        """
        fund = self._funds[ticker]
        if fund.listed and raises_fee(fund, management_fee, performance_fee):
            raise ConflictError(
                "Subir taxa de uma gestora com cotistas vai à assembleia: leve a proposta à votação"
            )
        terms = fund.terms
        today = self._engine.current_date
        management_changed = management_fee != terms.management_fee
        performance_changed = performance_fee != terms.performance_fee
        changed = management_changed or performance_changed
        # A data de vigência é uma só para tudo o que está pendente, o rendimento incluído
        rate_pending = terms.pending_distribution_rate is not None
        fund.terms = terms.model_copy(
            update={
                "pending_management_fee": management_fee if changed else None,
                "pending_performance_fee": performance_fee if changed else None,
                "pending_from": next_month_turn(today)
                if changed or rate_pending
                else None,
            }
        )
        self._save(fund)
        if not fund.listed:
            return
        if management_changed:
            self._announce(
                today, headlines.management_fee_changed(ticker, management_fee)
            )
        if performance_changed:
            self._announce(
                today, headlines.performance_fee_changed(ticker, performance_fee)
            )

    def set_risk_type(self, ticker: str, risk_type: FundRiskType) -> None:
        """Troca o tipo de risco antes da listagem; com cotistas, a troca passa pela assembleia (`propose_risk_type`)."""
        fund = self._funds[ticker]
        if fund.listed:
            raise ConflictError(
                "Trocar o tipo de uma gestora com cotistas vai à assembleia: leve a proposta à votação"
            )
        fund.terms = fund.terms.model_copy(update={"risk_type": risk_type})
        self._save(fund)

    def set_distribution(self, ticker: str, rate: Decimal) -> None:
        """Pede a nova parte distribuída do lucro realizado, que vale no primeiro dia útil do mês seguinte.

        Pedir a parte de hoje desfaz o pedido pendente.
        """
        fund = self._funds[ticker]
        terms = fund.terms
        today = self._engine.current_date
        changed = rate != terms.distribution_rate
        fees_pending = terms.pending_management_fee is not None
        fund.terms = terms.model_copy(
            update={
                "pending_distribution_rate": rate if changed else None,
                "pending_from": next_month_turn(today)
                if changed or fees_pending
                else None,
            }
        )
        self._save(fund)

    # =========================
    # Dia
    # =========================

    def on_open(self, today: date) -> None:
        """O PL de cada gestora com cota e as ordens do formador e da oferta, refeitas em volta dele.

        O preço de ranking vale desde já na carteira de quem tem a cota.
        """
        for fund in self._funds.values():
            # A gestora sem patrimônio quebra no fechamento, e até lá o dinheiro fica nela
            insolvent = self._is_insolvent(fund)
            if not insolvent:
                # A taxa a pagar é a primeira a sair do caixa; o rendimento apurado na data-com
                # paga só o que sobra, e os dois saem antes de o PL do dia ser calculado
                self.settle_payable(fund)
                self._pay_distribution(fund, today)
            nav = self._nav(fund)
            if nav is None:
                self._engine.fund_references.pop(fund.ticker, None)
                continue
            fund.nav = nav
            self._engine.ranking_prices[fund.ticker] = ranking_price(fund.days, nav)
            if fund.listed:
                self._sync_buyback(fund)
                self._advance_issuance(fund, today)
                self._refresh_orders(fund, today)
                self._engine.fund_references[fund.ticker] = self._reference(
                    fund, nav, today
                )
                self._seed_candle(fund, nav, today)
            else:
                self._engine.fund_references.pop(fund.ticker, None)
            if not insolvent:
                self._advance_takeover(fund, today)

    def on_close(self, today: date) -> list[CandleDTO]:
        """Fecha o pregão das gestoras listadas: vela, fechamento do dia, preço de ranking e estado.

        Devolve as velas do dia, para o tempo real das cotas.
        """
        # A quebra é decidida antes de tudo: a quebrada não distribui nem conclui votação hoje
        self.close_broken(today)
        # As compras do formador saem antes do laço: as emissões do mesmo dia dividem o bolso
        leftovers = self._leftover_purchases(today)
        candles: list[CandleDTO] = []
        for fund in self._funds.values():
            # O convite de co-gestão vence também na gestora que ainda não abriu a oferta
            invites = self._comanagers.expire_invites(fund, today)
            if self._directed.expire(fund, today) or invites:
                self._save(fund)
            if fund.nav is None or not fund.listed:
                continue
            self._settle_takeover(fund, today)
            self._maker_buys_leftover(
                fund, leftovers.get(fund.ticker, QuotaGrant(Decimal(0)))
            )
            trades = fund.account.take_day()
            stock = self._engine.stocks[fund.ticker]
            candle = close_candle(
                stock,
                today,
                trades,
                fund.last_close,
                fund.nav,
                idle_close=self._reference_price(fund, fund.nav, today),
            )
            fund.closes = [*fund.closes, candle.close][-BOOK_PRICE_SESSIONS:]
            fund.days = [*fund.days, TradedDay(trades.quantity, trades.value)][
                -RANKING_WINDOW:
            ]
            fund.navs = cut_window([*fund.navs, NavPoint(today, fund.nav)])
            ranking = ranking_price(fund.days, fund.nav)
            self._engine.ranking_prices[fund.ticker] = ranking

            self._engine.save_candle(candle)
            repository.fund.save_day(
                fund.terms.id,
                FundDayDTO(
                    day=today,
                    nav=fund.nav,
                    quotas=fund.account.quotas,
                    traded_quantity=trades.quantity,
                    traded_value=trades.value,
                    ranking_price=ranking,
                    fee_payable=fund.terms.fee_payable,
                    loan_debt=self._engine.credit_book.loan_debt(
                        fund.account.client_id, today
                    ),
                ),
            )
            self._engine.update_market_data([candle])
            # A oferta vale até o fim do último pregão dela; o que não vendeu não nasce
            listed_on = fund.terms.listed_on
            if (
                listed_on is not None
                and fund.issuance is None
                and fund.account.offer_remaining is not None
                and today >= offer_ends_on(listed_on)
            ):
                self._close_offer(fund, today)
            # A emissão vale até o fim do último pregão da sobra, ou até vender tudo
            issuance = fund.issuance
            if issuance is not None and (
                today >= issuance.ends_on or issuance.sold >= issuance.quotas
            ):
                self._close_issuance(fund, today)
            self._advance_assembly(fund, today)
            self._sync_buyback(fund)
            self._settle_distribution(fund, today)
            self._save(fund)
            candles.append(candle)
        self._advance_merges(today)
        # O aportado do dia e os negócios do formador no pregão se gravam uma vez só
        if self._investor_pool is not None:
            self._investor_pool.settle()
        return candles

    def on_month(self, today: date) -> None:
        """Vira as taxas pedidas e cobra as do mês: administração todo mês e performance a cada semestre."""
        if self._investor_pool is not None:
            self._investor_pool.close_month(today)
        # A quebra é decidida antes das taxas: a quebrada não cobra hoje
        self.close_broken(today)
        for fund in self._funds.values():
            self._apply_pending(fund, today)
            self._comanagers.apply_pending(fund, today)
            if (
                not fund.listed
                or fund.nav is None
                or self.frozen_until(fund) is not None
            ):
                continue
            self._charge_management(fund)
            self._charge_performance(fund, today)
            self._save(fund)

    # =========================
    # Taxas
    # =========================

    def _apply_pending(self, fund: Fund, today: date) -> None:
        terms = fund.terms
        if terms.pending_from is None or terms.pending_from > today:
            return
        fund.terms = with_requested(terms)
        self._save(fund)

    def _charge_management(self, fund: Fund) -> None:
        if fund.nav is None:
            return
        fee = management_fee(fund.nav, fund.account.quotas, fund.terms.management_fee)
        self._pay(fund, fee, performance=False)

    def _charge_performance(self, fund: Fund, today: date) -> None:
        terms = fund.terms
        if (
            fund.nav is None
            or terms.listed_on is None
            or terms.high_water_mark is None
            or terms.high_water_mark_on is None
        ):
            return
        base = terms.last_performance_on or terms.listed_on
        if months_between(base, today) < PERFORMANCE_PERIOD_MONTHS:
            return
        charge = performance_charge(
            nav=fund.nav,
            quotas=fund.account.quotas,
            rate=terms.performance_fee,
            high_water_mark=terms.high_water_mark,
            high_water_mark_on=terms.high_water_mark_on,
            today=today,
            cdi_growth=cdi_growth(terms.high_water_mark_on, today),
            drained_per_quota=drained_since(
                fund.distributions, terms.high_water_mark_on, fund.account.quotas
            ),
        )
        self._pay(fund, charge.fee, performance=True)
        fund.terms = fund.terms.model_copy(
            update={
                "high_water_mark": charge.high_water_mark,
                "high_water_mark_on": charge.high_water_mark_on,
                "last_performance_on": today,
            }
        )

    def _pay(self, fund: Fund, fee: Decimal, *, performance: bool) -> None:
        """A taxa sai do caixa da gestora até onde o caixa alcança; o resto vira taxa a pagar.

        A taxa inteira abate o lucro realizado do mês.
        """
        if fee <= 0:
            return
        client_id = fund.account.client_id
        # A renda fixa de liquidez diária cobre a taxa antes de o caixa decidir o que sobra a pagar
        self._engine.cover_before_debit(client_id, fee, _fee_event(performance))
        paid, owed = split_payable(fee, self._engine.get_cash(client_id))
        self._transfer_fee(fund, paid, performance=performance)
        update = {"month_fees": fund.terms.month_fees + fee}
        if owed > 0:
            column = _payable_column(performance)
            update[column] = getattr(fund.terms, column) + owed
        fund.terms = fund.terms.model_copy(update=update)

    def settle_payable(self, fund: Fund) -> None:
        """A taxa a pagar sai do caixa positivo antes de qualquer outro uso: administração primeiro, depois performance."""
        client_id = fund.account.client_id
        update: dict[str, Decimal] = {}
        for performance in (False, True):
            column = _payable_column(performance)
            payable = getattr(fund.terms, column)
            self._engine.cover_before_debit(client_id, payable, _fee_event(performance))
            paid, rest = split_payable(payable, self._engine.get_cash(client_id))
            if paid > 0:
                self._transfer_fee(fund, paid, performance=performance)
                update[column] = rest
        if update:
            fund.terms = fund.terms.model_copy(update=update)
            self._save(fund)

    def _transfer_fee(self, fund: Fund, amount: Decimal, *, performance: bool) -> None:
        """O valor sai do caixa da gestora e entra, dividido pelas partes, no caixa pessoal de quem a gere."""
        if amount <= 0:
            return
        self._engine.charge_fund_fee(fund.account.client_id, amount, performance)
        for player_id, share in split_fee(fund, amount):
            if share > 0:
                self._engine.receive_fund_fee(
                    self._client_of_player(player_id), share, performance
                )

    # =========================
    # Rendimentos mensais
    # =========================

    def _record_realized(
        self, client_id: UUID, kind: RealizedKind, amount: Decimal
    ) -> None:
        """Soma ao mês da gestora o lucro que a carteira dela acabou de realizar."""
        fund = self.of_client(client_id)
        if fund is None or not fund.listed:
            return
        column = _REALIZED_FIELDS[kind]
        fund.terms = fund.terms.model_copy(
            update={column: getattr(fund.terms, column) + amount}
        )

    def _settle_distribution(self, fund: Fund, today: date) -> None:
        """A data-com, no último pregão do mês: apura o rendimento por cota e zera o mês."""
        if not is_cum_date(today):
            return
        terms = fund.terms
        settlement = settle_month(
            dividends=terms.month_dividends,
            interest=terms.month_interest,
            sales_gain=terms.month_sales_gain,
            leverage_costs=terms.month_leverage_costs,
            fees=terms.month_fees,
            rate=terms.distribution_rate,
            quotas=fund.account.quotas,
        )
        distribution = FundDistributionDTO(
            cum_date=today,
            realized_profit=settlement.realized_profit,
            rate=terms.distribution_rate,
            quotas=fund.account.quotas,
            per_quota=settlement.per_quota,
            paid_per_quota=None,
            paid=None,
            paid_on=None,
        )
        repository.fund.save_distribution(terms.id, distribution)
        fund.distributions = [*fund.distributions, distribution]
        fund.terms = terms.model_copy(
            update={
                "month_dividends": Decimal(0),
                "month_interest": Decimal(0),
                "month_sales_gain": Decimal(0),
                "month_leverage_costs": Decimal(0),
                "month_fees": Decimal(0),
            }
        )

    def _holding_accounts(self, fund: Fund) -> list[UUID]:
        """As contas que podem ter cota da gestora: jogadores, bots, outras gestoras e o Fundo Soberano."""
        accounts = [player.client_id for player in self.participants()]
        accounts += [c for c in self.client_ids if c != fund.account.client_id]
        if self._sovereign_client is not None:
            accounts.append(self._sovereign_client)
        return accounts

    def _holders(self, fund: Fund) -> list[tuple[UUID, Decimal]]:
        """Quem tem cota na corretora, com a posição de cada um. O formador não tem posição: as cotas dele moram na conta da gestora."""
        positions = self._engine.broker
        holders: list[tuple[UUID, Decimal]] = []
        for client_id in self._holding_accounts(fund):
            position = positions.get_positions(client_id).get(fund.ticker)
            if position is not None and position.size > 0:
                holders.append((client_id, position.size))
        return holders

    def _pay_distribution(self, fund: Fund, today: date) -> None:
        """Paga o rendimento apurado na última data-com, no primeiro pregão depois dela.

        O valor por cota sai de `payout_per_quota`: o apurado, ou o caixa dividido por todas as
        cotas em circulação quando o caixa não cobre. Cada cotista recebe como provento da cota
        e o formador recebe pelas cotas dele no caixa sintético, com o mesmo valor por cota.
        """
        pending = fund.distributions[-1] if fund.distributions else None
        if pending is None or pending.paid_on is not None or not fund.listed:
            return
        account = fund.account
        # O rendimento apurado inteiro é coberto pela renda fixa de liquidez diária antes de o caixa limitar o pagamento
        self._engine.cover_before_debit(
            account.client_id,
            pending.per_quota * account.quotas,
            CashflowEventType.FUND_DISTRIBUTION,
        )
        cash = self._engine.get_cash(account.client_id)
        paid_per_quota = payout_per_quota(pending.per_quota, account.quotas, cash)
        payments = [
            (client_id, holder_payment(quotas, paid_per_quota))
            for client_id, quotas in self._holders(fund)
        ]
        maker_payment = holder_payment(account.maker_quotas, paid_per_quota)
        total = sum((amount for _, amount in payments), maker_payment)
        if total > 0:
            # O caixa da gestora paga o total de uma vez: os cotistas e o formador
            self._engine.charge_fund_distribution(account.client_id, total)
            account.receive_yield(maker_payment)
            if self._investor_pool is not None and maker_payment > 0:
                self._investor_pool.receive(maker_payment)
            for client_id, amount in payments:
                if amount > 0:
                    self._engine.pay_dividend(client_id, fund.ticker, amount)
            self._save(fund)
        paid = pending.model_copy(
            update={"paid_per_quota": paid_per_quota, "paid": total, "paid_on": today}
        )
        repository.fund.save_distribution(fund.terms.id, paid)
        fund.distributions = [*fund.distributions[:-1], paid]

    def short_cash_plans(
        self, player: PlayerDTO
    ) -> list[tuple[Fund, FundDistributionPlanDTO]]:
        """As gestoras do jogador cujo caixa não cobre o rendimento projetado do mês."""
        plans = [
            (fund, self.distribution_plan(fund)) for fund in self.managed_by(player.id)
        ]
        return [(f, p) for f, p in plans if p.projected > 0 and not p.cash_enough]

    def distribution_plan(self, fund: Fund) -> FundDistributionPlanDTO:
        """O rendimento do mês corrente: o realizado até hoje, o que ele distribuiria e se o caixa cobre."""
        terms = fund.terms
        today = self._engine.current_date
        quotas = fund.account.quotas
        settlement = settle_month(
            dividends=terms.month_dividends,
            interest=terms.month_interest,
            sales_gain=terms.month_sales_gain,
            leverage_costs=terms.month_leverage_costs,
            fees=terms.month_fees,
            rate=terms.distribution_rate,
            quotas=quotas,
        )
        projected = settlement.per_quota * quotas
        cash = self._engine.get_cash(fund.account.client_id)
        cum_date_on = cum_date_of_month(today)
        return FundDistributionPlanDTO(
            rate=terms.distribution_rate,
            pending_rate=terms.pending_distribution_rate,
            pending_from=terms.pending_from
            if terms.pending_distribution_rate is not None
            else None,
            dividends=terms.month_dividends,
            interest=terms.month_interest,
            sales_gain=terms.month_sales_gain,
            leverage_costs=terms.month_leverage_costs,
            fees=-terms.month_fees,
            realized_profit=realized_profit(
                terms.month_dividends,
                terms.month_interest,
                terms.month_sales_gain,
                terms.month_leverage_costs,
                terms.month_fees,
            ),
            projected=projected,
            projected_per_quota=settlement.per_quota,
            cash=cash,
            cash_enough=cash - terms.fee_payable >= projected,
            cum_date_on=cum_date_on,
            pay_on=next_business_day(cum_date_on),
        )

    # =========================
    # Apoio
    # =========================

    def _load(self, terms: FundDTO) -> Fund:
        """Põe a gestora no motor: conta, carteira, cota no catálogo e a janela do preço de ranking."""
        account = FundAccount(
            client_id=terms.client_id,
            quotas=terms.quotas,
            maker_quotas=terms.maker_quotas,
            maker_cash=terms.maker_cash,
            offer_remaining=terms.offer_remaining,
            on_maker_trade=partial(self._maker_traded, terms.ticker),
        )
        # Os dias depois do último processado são refeitos pelo tick
        after = self._engine.current_date + timedelta(days=1)
        repository.fund.drop_days_from(terms.id, after)
        repository.fund.drop_offer_sales_from(terms.id, after)
        repository.fund.drop_distributions_from(terms.id, after)
        days = repository.fund.days(terms.id, after, max(RANKING_WINDOW, NAV_HISTORY))
        # A retomada desfaz as ordens abertas: a recompra em aberto fica cancelada
        repository.fund.cancel_open_buybacks(terms.id)
        issuance = next(
            (i for i in repository.fund.issuances(terms.id) if i.closed_on is None),
            None,
        )
        assemblies, assembly_votes, assembly_history = self._assemblies.load(terms.id)
        fund = Fund(
            terms=terms,
            account=account,
            assemblies=assemblies,
            assembly_votes=assembly_votes,
            assembly_history=assembly_history,
            comanagers=self._comanagers.load(terms.id),
            directed=self._directed.load(terms.id),
            distributions=repository.fund.distributions(terms.id, after),
            days=[
                TradedDay(d.traded_quantity, d.traded_value)
                for d in days[-RANKING_WINDOW:]
            ],
            navs=cut_window([NavPoint(d.day, d.nav) for d in days]),
            closes=repository.fund.closes(
                self._simulation_id,
                terms.stock_id,
                self._engine.current_date,
                BOOK_PRICE_SESSIONS,
            ),
            issuance=issuance,
            issuance_rights={
                right.player_id: right
                for right in (
                    repository.fund.issuance_rights(issuance.id) if issuance else []
                )
            },
        )
        # Na sobra da emissão aberta, o saldo à venda é o que as vendas dela não levaram
        if issuance is not None and fund.issuance_phase(self._engine.current_date) == (
            "leftover"
        ):
            left = issuance.quotas - issuance.sold
            account.offer_remaining = left if left > 0 else None
            fund.terms = terms.model_copy(
                update={"offer_remaining": account.offer_remaining}
            )
        self._funds[terms.ticker] = fund
        self._publish_fee_payable(fund)
        self._accounts[terms.ticker] = account
        self._engine.broker.maker_accounts[terms.ticker] = account
        SimulationManager.add_fund_players({terms.client_id: terms.player_id})
        SimulationManager.add_fund_names({terms.client_id: terms.name})
        self._register_quota(terms)
        return fund

    def _register_quota(self, terms: FundDTO) -> None:
        """A cota da gestora, viva ou incorporada, fica no catálogo do motor como FUND: o histórico dela (IR, extrato, relatórios) a lê por ali."""
        self._engine.add_created_stock(
            StockDTO(
                id=terms.stock_id,
                ticker=terms.ticker,
                name=terms.name,
                asset_class=AssetClass.FUND,
            )
        )

    def _announce(self, day: date, headline: Headline) -> None:
        if self._publish is not None:
            self._publish(day, headline)

    def nav_of(self, fund: Fund) -> Decimal | None:
        """O PL por cota de agora, com a reserva da recompra contada."""
        return self._nav(fund)

    def leftover_reference(
        self, fund: Fund, price: Decimal, book_price: Decimal | None
    ) -> FundReference | None:
        """A referência da cota no último pregão da sobra de uma emissão a `price`, com a foto `book_price`; nula sem PL por cota."""
        nav = self._nav(fund)
        if nav is None:
            return None
        return FundReference(
            nav=float(nav),
            performance=float(self._performance(fund, nav, self._engine.current_date)),
            fixed_price=float(price),
            fixed_price_last_session=True,
            book_price=None if book_price is None else float(book_price),
            audiences=self.audiences(fund, nav, self._engine.current_date),
        )

    def quotas_of(self, fund: Fund, player: PlayerDTO) -> Decimal:
        """As cotas da gestora que `player` tem na carteira pessoal."""
        position = self._engine.broker.get_positions(player.client_id).get(fund.ticker)
        return position.size if position else Decimal(0)

    def _nav(self, fund: Fund) -> Decimal | None:
        """O PL por cota pelo balanço da carteira da gestora, com o caixa que as ordens
        pendentes seguram: ele ainda é patrimônio dela."""
        client_id = fund.account.client_id
        balance = self._engine.balance_sheet(client_id)
        return nav_per_quota(
            balance.total_cash + self._engine.broker.reserved_cash_of(client_id),
            balance.total_equity,
            balance.total_fixed,
            balance.total_debt,
            fund.account.quotas,
        )

    def listed_candles(self, today: date) -> list[CandleDTO]:
        """A última vela de cada cota listada, da memória do motor.

        A cota que ainda não fechou pregão desde a estreia ou desde a retomada ganha a vela
        plana do dia: ao último fechamento, ou ao PL na estreia.
        """
        candles = []
        for fund in self._funds.values():
            if not fund.listed or fund.nav is None:
                continue
            stock = self._engine.stocks[fund.ticker]
            last = self._engine.matching_engine.market_data.get_last(fund.ticker)
            if last is None:
                candles.append(self._flat_candle(fund, fund.nav, today))
                continue
            change = last.close - last.open
            candles.append(
                CandleDTO(
                    **stock.model_dump(),
                    open=last.open,
                    high=last.high,
                    low=last.low,
                    close=last.close,
                    volume=last.volume,
                    price_date=last.price_date,
                    change=round(change, 2),
                    change_pct=change / last.open if last.open else 0,
                )
            )
        return candles

    def _flat_candle(self, fund: Fund, nav: Decimal, today: date) -> CandleDTO:
        """A vela sem negócio do dia: o último fechamento, ou o PL na estreia."""
        stock = self._engine.stocks[fund.ticker]
        return close_candle(stock, today, DayTrades(), fund.last_close, nav)

    def _seed_candle(self, fund: Fund, nav: Decimal, today: date) -> None:
        """A vela plana da cota sem vela na memória do motor, para os bots do pregão a verem.

        A vela de verdade do pregão a substitui no fechamento.
        """
        if self._engine.matching_engine.market_data.get_last(fund.ticker) is None:
            self._engine.update_market_data([self._flat_candle(fund, nav, today)])

    def _performance(self, fund: Fund, nav: Decimal, today: date) -> Decimal:
        """O retorno da cota acima do CDI na janela de desempenho, com os rendimentos pagos.

        A janela termina no pregão anterior a `today`, de manhã e no fechamento do dia.
        """
        points = [point for point in fund.navs if point.day < today]
        return excess_return(
            points[-PERFORMANCE_WINDOW:], nav, today, fund.distributions, cdi_growth
        )

    def _beat_cdi(self, fund: Fund, today: date) -> bool:
        """Se a gestora rendeu acima do CDI na janela de desempenho; igual ao CDI, ou sem PL, é não."""
        return fund.nav is not None and self._performance(fund, fund.nav, today) > 0

    def _reference(self, fund: Fund, nav: Decimal, today: date) -> FundReference:
        """A referência de negociação da cota no pregão de hoje.

        O preço fixo é o da ordem do emissor no livro: o PL na oferta de abertura e o preço
        anunciado na sobra da emissão. O último pregão da janela é o fim dela.
        """
        issuance = fund.issuance
        selling = bool(fund.account.offer_remaining)
        fixed_price: float | None = None
        last_session = False
        if selling:
            fixed_price = round(float(issuance.price if issuance else nav), 2)
            listed_on = fund.terms.listed_on
            if issuance is not None:
                last_session = today >= issuance.ends_on
            elif listed_on is not None:
                last_session = today >= offer_ends_on(listed_on)
        performance = self._performance(fund, nav, today)
        return FundReference(
            nav=float(nav),
            performance=float(performance),
            fixed_price=fixed_price,
            fixed_price_last_session=last_session,
            book_price=(
                float(issuance.book_price)
                if issuance is not None and issuance.book_price is not None
                else None
            ),
            audiences=self.audiences(fund, nav, today),
        )

    def audiences(self, fund: Fund, nav: Decimal, today: date) -> FundAudiences:
        """Os públicos da sobra em `today`: a parte de cada um pela SELIC do dia, e as taxas, a parte distribuída, o tipo e os rendimentos da gestora."""
        terms = fund.judged_terms
        return FundAudiences(
            income_share=selic_income_share(today),
            income=self._income_record(fund, nav),
            costs=GrowthCosts(
                management_fee=share_of_cap(
                    terms.management_fee, self._max_management_fee
                ),
                performance_fee=share_of_cap(
                    terms.performance_fee, self._max_performance_fee
                ),
                distribution=float(terms.distribution_rate),
            ),
            risk_type=terms.risk_type,
        )

    def _income_record(self, fund: Fund, nav: Decimal) -> IncomeRecord:
        """Os últimos `INCOME_WINDOW_MONTHS` meses fechados desde a estreia; o mês fecha no pagamento do rendimento dele."""
        closed = [d for d in fund.distributions if d.paid_on is not None]
        window = closed[-INCOME_WINDOW_MONTHS:]
        listed_on = fund.terms.listed_on
        if not window or listed_on is None:
            return IncomeRecord()
        before = closed[: -len(window)]
        start, end = before[-1].cum_date if before else listed_on, window[-1].cum_date
        if fund.income_cdi is None or fund.income_cdi[:2] != (start, end):
            fund.income_cdi = (start, end, float(cdi_growth(start, end) - 1))
        paid = [d.paid_per_quota or Decimal(0) for d in window]
        return IncomeRecord(
            months=len(window),
            paid_months=sum(value > 0 for value in paid),
            paid_yield=float(sum(paid, Decimal(0)) / nav) if nav > 0 else 0.0,
            cdi=fund.income_cdi[2],
        )

    def _deviation(self, fund: Fund, today: date) -> float:
        """O desvio em log do preço da cota no pregão de `today`; 0 na estreia.

        Sai só da semente e dos dias úteis desde a estreia: a partida retomada refaz o mesmo
        desvio que teria ao vivo.
        """
        if fund.terms.listed_on is None:
            return 0.0
        day, value = fund.deviation or (fund.terms.listed_on, 0.0)
        seed = ticker_seed(self._seed, fund.ticker)
        while (session := next_business_day(day)) <= today:
            day = session
            value = next_deviation(value, self._noise(seed, day))
        fund.deviation = (day, value)
        return value

    def _premium(self, fund: Fund, nav: Decimal, today: date) -> float:
        """O prêmio do desempenho no preço da cota: a média dos últimos `PREMIUM_SESSIONS`
        pregões, contando o de hoje.

        O prêmio de um pregão fechado sai do PL por cota e da janela dele: a partida retomada
        chega à mesma média que teria ao vivo.
        """
        closed = [point for point in fund.navs if point.day < today]
        fund.premiums = {
            point.day: fund.premiums[point.day]
            if point.day in fund.premiums
            else self._day_premium(fund, point.nav, point.day)
            for point in closed[1 - PREMIUM_SESSIONS :]
        }
        return fmean([*fund.premiums.values(), self._day_premium(fund, nav, today)])

    def _day_premium(self, fund: Fund, nav: Decimal, day: date) -> float:
        return performance_premium(float(self._performance(fund, nav, day)))

    def _reference_price(self, fund: Fund, nav: Decimal, today: date) -> Decimal:
        """O preço em volta do qual a cota negocia hoje: o PL por cota com o prêmio médio do
        desempenho e o desvio do dia.

        Com o emissor vendendo a preço fixo, ele é o teto: a cota está à venda por ele no livro.
        """
        factor = (1 + self._premium(fund, nav, today)) * math.exp(
            self._deviation(fund, today)
        )
        price = cents(nav * to_decimal(factor))
        if fund.account.offer_remaining is not None:
            price = min(price, fund.issuance.price if fund.issuance else nav)
        return price

    def _refresh_orders(self, fund: Fund, today: date) -> None:
        """A escada do formador, em volta do preço de referência do dia, e a ordem de venda do
        emissor: ao PL do dia na oferta de abertura, ao preço fixo do anúncio na sobra da emissão."""
        if fund.nav is None:
            return
        issuance = fund.issuance
        fair_value = float(issuance.price) if issuance else float(fund.nav)
        selling = fund.account.offer_remaining is not None
        self._maker.refresh(
            fund.ticker,
            float(self._reference_price(fund, fund.nav, today)),
            fund.account.quotas,
            today,
            bid_ceiling=fair_value if selling else None,
        )
        self._offer.refresh(fund.ticker, fair_value, today)

    def _close_offer(self, fund: Fund, day: date) -> None:
        """Fecha a oferta e grava o dia em que fechou."""
        self._offer.close(fund.ticker)
        self._mark_offer_closed(fund, day)
        self._save(fund)

    def _mark_offer_closed(self, fund: Fund, day: date) -> None:
        """Grava o dia em que a oferta de abertura fechou."""
        fund.terms = fund.terms.model_copy(update={"offer_closed_on": day})
        if fund.terms.offer_id is not None:
            repository.fund.close_offer(fund.terms.offer_id, day)

    def _record_offer_sale(
        self,
        ticker: str,
        buyer_player_id: int | None,
        quotas: Decimal,
        price: Decimal,
    ) -> None:
        """Grava a venda da oferta no dia dela, junto das cotas emitidas; a que zera o saldo
        fecha a oferta nesse mesmo dia."""
        fund = self._funds[ticker]
        today = self._engine.current_date
        issuance = fund.issuance
        repository.fund.record_offer_sale(
            fund.terms.id,
            FundOfferSaleDTO(
                day=today,
                buyer_player_id=buyer_player_id,
                quotas=quotas,
                price=price,
                issuance_id=fund.offer_issuance_id,
            ),
        )
        if issuance is not None:
            # A venda da sobra soma na emissão; quem a encerra é o fim do pregão
            self._add_issuance_sold(fund, quotas)
        elif fund.account.offer_remaining is None:
            self._mark_offer_closed(fund, today)
        self._save(fund)

    def _maker_traded(self, ticker: str, action: OrderAction, value: Decimal) -> None:
        """O negócio do formador de mercado com a cota passa pelo dinheiro dos investidores: a compra sai dele e a venda volta."""
        pool = self._investor_pool
        if pool is None:
            return
        risk_type = self._funds[ticker].terms.risk_type
        if action == OrderAction.BUY:
            pool.maker_bought(risk_type, value)
        else:
            pool.maker_sold(risk_type, value)

    def _publish_fee_payable(self, fund: Fund) -> None:
        """A taxa a pagar é dívida da conta da gestora no motor, e o balanço da carteira a soma."""
        self._engine.fund_fee_payable[fund.account.client_id] = fund.terms.fee_payable

    def _save(self, fund: Fund) -> None:
        account = fund.account
        fund.terms = fund.terms.model_copy(
            update={
                "quotas": account.quotas,
                "maker_quotas": account.maker_quotas,
                "maker_cash": account.maker_cash,
                "offer_remaining": account.offer_remaining,
            }
        )
        self._publish_fee_payable(fund)
        repository.fund.save(fund.terms)
