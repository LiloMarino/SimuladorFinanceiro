from __future__ import annotations

import math
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass, field, replace
from datetime import date
from decimal import ROUND_FLOOR, Decimal
from statistics import fmean
from typing import TYPE_CHECKING, cast
from uuid import UUID, uuid4

from backend.core import repository
from backend.core.dates import months_between
from backend.core.decorators.transactional_method import unit_of_work
from backend.core.dto.candle import CandleDTO
from backend.core.dto.fund import (
    DEFAULT_MAX_MANAGEMENT_FEE,
    DEFAULT_MAX_PERFORMANCE_FEE,
    FundAssemblyDTO,
    FundAssemblyMergeDTO,
    FundAssemblyOptionDTO,
    FundAssemblyPanelDTO,
    FundAssemblyTallyDTO,
    FundAudiencesDTO,
    FundComanagerDTO,
    FundDirectedIssuanceDTO,
    FundDistributionDTO,
    FundDistributionPlanDTO,
    FundDTO,
    FundInvestorMoneyDTO,
    FundMergePreviewDTO,
    FundMergeSideDTO,
    FundReportDTO,
    FundSummaryDTO,
    FundTermsDTO,
)
from backend.core.dto.player import PlayerDTO
from backend.core.dto.venture import (
    FundAssemblyBlock,
    FundBuybackDTO,
    FundIssuanceDTO,
    VentureOfferSaleDTO,
)
from backend.core.enum import (
    AssetClass,
    CashflowEventType,
    FundAssemblyAgenda,
    FundAudience,
    FundAudienceDrag,
    FundComanagerStatus,
    FundDirectedIssuanceStatus,
    FundRiskType,
    IndicatorSeries,
    OrderAction,
    PlayerKind,
)
from backend.core.exceptions.http_exceptions import (
    ConflictError,
    ForbiddenError,
    NotFoundError,
    UnprocessableEntityError,
)
from backend.core.fund_reference import (
    ASSUMED_PERFORMANCE,
    INCOME_WINDOW_MONTHS,
    FundAudiences,
    FundReference,
    GrowthCosts,
    IncomeRecord,
    income_reach,
    income_share,
    maker_demand,
    maker_leftover,
    performance_premium,
    share_of_cap,
)
from backend.core.indicators import annual_index_rate, index_daily_rate
from backend.core.money import RealizedKind, cents, to_decimal
from backend.core.utils import (
    format_quantity,
    next_business_day,
    next_month_turn,
    ratio,
)
from backend.core.venture_account import VentureCashEvents
from backend.features.funds import headlines
from backend.features.funds.distribution import (
    drained_since,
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
    MANAGER_PROPOSALS,
    MERGE,
    WORDS,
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
from backend.features.funds.leverage_limit import FundExposure
from backend.features.funds.performance import (
    NAV_HISTORY,
    PERFORMANCE_WINDOW,
    PREMIUM_SESSIONS,
    NavPoint,
    cut_window,
    excess_return,
)
from backend.features.market_maker.deviation import (
    Noise,
    next_deviation,
    seeded_noise,
    ticker_seed,
)
from backend.features.notifications.news import Headline
from backend.features.variable_income.entities.order import LimitOrder
from backend.features.ventures.assembly import REPLACE_MANAGER
from backend.features.ventures.investor_pool import InvestorPool
from backend.features.ventures.issuance import ISSUANCE_LIMIT, assembly_running
from backend.features.ventures.market import VentureMarket
from backend.features.ventures.offer import (
    STOCK_SHARE,
    maker_stake,
    offer_ends_on,
    offer_session,
)
from backend.features.ventures.rules import (
    AgendaRules,
    AssemblyStore,
    LeftoverClaim,
    QuotaGrant,
)
from backend.features.ventures.share_headlines import ShareHeadlines
from backend.features.ventures.venture import Venture

if TYPE_CHECKING:
    from backend.features.simulation.simulation_engine import SimulationEngine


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


@dataclass
class Fund(Venture[FundDTO, FundAssemblyDTO]):
    """O estado vivo de uma gestora: a entidade com o desempenho, os co-gestores e os rendimentos."""

    # O PL por cota dos últimos pregões fechados, em ordem cronológica, para o desempenho
    navs: list[NavPoint] = field(default_factory=list)
    # O prêmio do desempenho de cada pregão fechado que entra na média do preço
    premiums: dict[date, float] = field(default_factory=dict)
    # O último pregão com o desvio do preço calculado e o desvio dele, em log; nulo antes do primeiro
    deviation: tuple[date, float] | None = None
    # O relatório mensal do último fechamento de mês, guardado pelo dia da virada que o gerou
    report: tuple[date, FundReportDTO] | None = None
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
    def judged_terms(self) -> FundDTO:
        """Os termos que os públicos das emissões julgam: os em vigor e, antes de a cota ir ao mercado, com o que o gestor já pediu."""
        return self.terms if self.listed else with_requested(self.terms)


class FundBook:
    """As gestoras da partida: o que é delas sobre o `VentureMarket`, que toca o PL do dia, o
    formador de mercado, a oferta pública, a emissão, a recompra e a vela da cota. Este livro
    é a regra do tipo que o mercado consulta.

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

    kind = PlayerKind.FUND
    asset_class = AssetClass.FUND
    words = WORDS
    assembly_dto = FundAssemblyDTO
    contributes_when_listed = False
    replacement_bans_founding = True
    capital_events: tuple[CashflowEventType, CashflowEventType] = (
        CashflowEventType.FUND_TRANSFER_OUT,
        CashflowEventType.FUND_TRANSFER_IN,
    )
    cash_events = VentureCashEvents(
        offer_proceeds=CashflowEventType.FUND_OFFER_PROCEEDS,
        maker_subscription=CashflowEventType.FUND_MAKER_SUBSCRIPTION,
        subscription=CashflowEventType.FUND_SUBSCRIPTION,
        buyback=CashflowEventType.FUND_BUYBACK,
    )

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
        self.market: VentureMarket[Fund] = VentureMarket(
            simulation_id, engine, self, lambda: self.participants(), publish
        )
        self.market.assemblies.grace_ends = grace_ends
        self._assemblies = FundAssemblies(self.market, self._beat_cdi)
        self._comanagers = FundComanagers(lambda: self.participants())
        self._directed = FundDirectedIssuances()
        engine.on_realized = self._record_realized
        engine.use_fund_exposure(self.leverage_exposure)
        engine.quota_records = self
        for terms in repository.fund.of_simulation(simulation_id):
            if terms.merged_into_fund_id is not None or terms.broken_on is not None:
                self.market.retire(terms)
                continue
            self._load(terms)

    @property
    def _closed(self) -> dict[int, FundDTO]:
        """As gestoras que saíram do mercado, incorporadas por fusão ou quebradas, por id."""
        return cast("dict[int, FundDTO]", self.market.closed)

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
        return self.market.client_ids

    def funds(self) -> list[Fund]:
        return list(self.market.ventures.values())

    def paid_per_quota(self, after: date, until: date) -> dict[int, Decimal]:
        paid: dict[int, Decimal] = {}
        for fund in self.market.ventures.values():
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
        fund = self.market.find(ticker)
        return None if fund is None else fund.terms.listed_on

    def get(self, ticker: str) -> Fund:
        return self.market.get(ticker)

    def find(self, ticker: str) -> Fund | None:
        """A gestora dona do ticker, ou nulo quando ele não é de cota."""
        return self.market.find(ticker)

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
        return self.market.by_id(fund_id)

    def founder_of(self, ticker: str) -> int | None:
        """O fundador da gestora que já tem este ticker na partida."""
        fund = self.market.find(ticker)
        return fund.terms.founder_player_id if fund else None

    def of_client(self, client_id: UUID) -> Fund | None:
        """A gestora dona da conta `client_id` no motor."""
        return self.market.of_client(client_id)

    def managed_by(self, player_id: int) -> list[Fund]:
        """As gestoras de que o jogador é o gestor principal."""
        return [
            f
            for f in self.market.ventures.values()
            if f.terms.manager_player_id == player_id
        ]

    def held_by(self, player_id: int) -> list[Fund]:
        """As gestoras que o jogador tem: as que gere e as que passou ao herdeiro e retoma no fim do mandato."""
        return [
            f
            for f in self.market.ventures.values()
            if player_id in (f.terms.manager_player_id, f.terms.leave_manager_player_id)
        ]

    def operated_by(self, player_id: int) -> list[Fund]:
        """As gestoras cuja carteira o jogador opera: como principal ou como co-gestor ativo."""
        return [
            f for f in self.market.ventures.values() if player_id in operators_of(f)
        ]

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
        return self.market.price(fund)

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
            nav=self.market.nav(fund),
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
        return [self.summary(fund, nicknames) for fund in self.market.ventures.values()]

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
        with unit_of_work():
            stock = self.market.founding.claim_stock(ticker, name)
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
        """Integraliza caixa e ações do gestor na gestora e devolve as cotas emitidas a ele."""
        return self.market.founding.contribute(
            self.market.get(ticker), manager, cash, stocks
        )

    def open_offer(self, ticker: str, size: Decimal) -> None:
        """Abre a oferta pública de `size` cotas novas ao PL de hoje e anuncia no jornal."""
        self.market.offer.open(self.market.get(ticker), size)

    def close_offer(self, ticker: str) -> None:
        """Encerra a oferta: o que não vendeu não é emitido."""
        self.market.offer.end(self.market.get(ticker))

    # =========================
    # Oferta automática do modo aquisição hostil
    # =========================

    def _advance_takeover(self, fund: Fund, today: date) -> None:
        """A abertura do dia da oferta automática: depois da carência, o gestor que passa do
        limite de cotas entra numa oferta ao PL de 5 pregões, uma vez por gestora.

        Com a oferta aberta, a venda das cotas do gestor é refeita todo dia ao PL novo.
        """
        cap, grace_ends = self._manager_cap, self.market.assemblies.grace_ends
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
        return self.market.assemblies.holdings(fund).get(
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
        self.market.buyback.sync(fund)
        if fund.buyback is not None:
            self.cancel_buyback(fund.ticker)
        excess = self._takeover_excess(fund, cap)
        if excess <= 0:
            return
        by_offer = not fund.listed
        if by_offer:
            size = takeover_offer_size(self._manager_held(fund), account.quotas, cap)
            # A oferta automática do modo fica fora do dinheiro dos investidores
            self.market.offer.list_quotas(fund, size, limited=False)
        else:
            size = excess
        fund.terms = fund.terms.model_copy(update={"takeover_offer_on": today})
        self.market.save(fund)
        if not by_offer:
            self._sell_takeover_excess(fund, cap, today)
        self.market.announce(today, headlines.takeover_offer_opened(fund.ticker, size))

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
            self.market.offer_orders.close(fund.ticker)
            account.subscribe_maker(left, price)
            self._engine.credit_fund_subscription(account.client_id, left * price)
            repository.venture.record_offer_sale(
                fund.terms.id,
                VentureOfferSaleDTO(
                    day=today,
                    buyer_player_id=None,
                    quotas=left,
                    price=price,
                    issuance_id=fund.offer_issuance_id,
                ),
            )
            self.market.offer.mark_closed(fund, today)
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
        """Anuncia a emissão de `size` cotas novas ao PL por cota de hoje."""
        return self.market.issuance.announce(self.market.get(ticker), size)

    # =========================
    # Emissão dirigida
    # =========================

    def directed_terms(self, fund: Fund) -> tuple[Decimal, Decimal, Decimal]:
        """O PL por cota, o preço de ranking e o preço da emissão dirigida: o maior dos dois, ao centavo."""
        nav = self.market.nav(fund)
        if nav is None or nav <= 0:
            raise ConflictError("A gestora ainda não tem PL por cota")
        ranking = self._engine.ranking_prices.get(fund.ticker, nav)
        return nav, ranking, directed_price(nav, ranking)

    def operators_quotas(self, fund: Fund) -> Decimal:
        """As cotas do principal e dos co-gestores ativos, somadas, nas carteiras pessoais deles."""
        held = self.market.assemblies.holdings(fund)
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
            net_worth=self.market.net_worth(client_id),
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
        self.market.buyback.sync(fund)
        if not fund.listed:
            raise ConflictError(
                "A emissão dirigida vale depois da oferta pública da gestora"
            )
        if fund.account.offer_remaining is not None or fund.issuance is not None:
            raise ConflictError("A gestora já tem uma oferta ou emissão em andamento")
        if fund.buyback is not None:
            raise ConflictError("Encerre a recompra antes de emitir cotas")
        if REPLACE_MANAGER in fund.assemblies or MERGE in fund.assemblies:
            raise ConflictError(
                "A gestora tem uma assembleia em andamento e não emite cotas até o resultado"
            )

    def offer_directed(
        self, ticker: str, buyer_nickname: str, quotas: Decimal
    ) -> FundDirectedIssuanceDTO:
        """O principal oferece `quotas` cotas novas a um co-gestor ativo; preço e teto nascem na aceitação."""
        fund = self.market.get(ticker)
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
        fund = self.market.get(ticker)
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
        fund = self.market.get(ticker)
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
        return self._directed.decline(self.market.get(ticker), buyer)

    def cancel_directed(self, ticker: str) -> FundDirectedIssuanceDTO:
        """O principal cancela a oferta que espera resposta."""
        offer = self._directed.cancel(self.market.get(ticker))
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
            for fund in self.market.ventures.values()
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

        engine.transfer_cash(
            buyer.client_id, fund.account.client_id, cost, self.capital_events
        )
        fund.account.subscribe(quotas)
        engine.broker.receive_position(buyer.client_id, fund.ticker, quotas, price)
        self.settle_payable(fund)
        self.market.revalue(fund)
        self.market.refresh_orders(fund, engine.current_date)
        self.market.save(fund)
        return price

    def subscribe_issuance(
        self, ticker: str, player: PlayerDTO, quotas: Decimal
    ) -> None:
        """O cotista compra `quotas` da preferência ao preço da emissão."""
        self.market.issuance.subscribe(self.market.get(ticker), player, quotas)

    def leftover_grants(
        self, claims: Sequence[LeftoverClaim[Fund]]
    ) -> list[QuotaGrant]:
        """O que o formador de mercado compra de cada sobra, pela referência de cada gestora."""
        today = self._engine.current_date
        sales: dict[str, tuple[Decimal, Decimal, FundReference]] = {}
        for claim in claims:
            fund = claim.venture
            if fund.nav is None:
                continue
            reference = self._reference(fund, fund.nav, today)
            if maker_leftover(claim.quotas, reference) > 0:
                sales[fund.ticker] = (claim.quotas, claim.price, reference)
        grants = dict(
            zip(sales, self.share_investor_money(list(sales.values())), strict=True)
        )
        return [
            grants.get(claim.venture.ticker, QuotaGrant(Decimal(0))) for claim in claims
        ]

    def share_investor_money(
        self, sales: list[tuple[Decimal, Decimal, FundReference]]
    ) -> list[QuotaGrant]:
        """O que o formador de mercado compra de cada sobra `(cotas, preço, referência)`, com o dinheiro dos investidores dividido entre elas; sem o limite, tudo o que os grupos pedem.

        Com desempenho acima do CDI, cada grupo alcançado pela gestora compra a parte dele no
        dinheiro na medida da atratividade da cota (o maior entre o prêmio do desempenho e o ágio
        da foto) vezes o fator do público dele.
        """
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
        return pool.view(
            fund.terms.risk_type,
            fund.account.quotas,
            None if fund.listed else self.market.nav(fund),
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
        nav = self.market.nav(fund)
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

    # =========================
    # Recompra
    # =========================

    def open_buyback(
        self, ticker: str, quantity: Decimal, max_price: Decimal
    ) -> FundBuybackDTO:
        """Abre a recompra: uma ordem de compra da gestora no livro, paga com o caixa dela."""
        return self.market.buyback.open(self.market.get(ticker), quantity, max_price)

    def cancel_buyback(self, ticker: str) -> None:
        """Cancela o resto da recompra."""
        self.market.buyback.cancel(self.market.get(ticker))

    def buyback_of(self, fund: Fund) -> FundBuybackDTO | None:
        """A recompra em aberto da gestora, com o estado de agora."""
        return self.market.buyback.current(fund)

    # =========================
    # Assembleia
    # =========================

    def convene_assembly(
        self, ticker: str, convener: PlayerDTO, candidate_nickname: str | None
    ) -> None:
        """Convoca a assembleia de troca de gestor; com o próprio convocador indicado a votação abre já."""
        fund = self.market.get(ticker)
        today = self._engine.current_date
        self._ensure_other_team(fund, convener, candidate_nickname)
        self.market.assemblies.convene(fund, convener, candidate_nickname, today)

    def answer_assembly_invite(
        self, ticker: str, player: PlayerDTO, accept: bool
    ) -> None:
        """O aliado indicado aceita (a votação abre) ou recusa o convite."""
        fund = self.market.get(ticker)
        today = self._engine.current_date
        self.market.assemblies.answer(fund, player, accept, today)

    def cancel_assembly(self, ticker: str, player: PlayerDTO) -> None:
        """Quem convocou cancela o convite que o aliado ainda não respondeu."""
        self.market.assemblies.cancel(
            self.market.get(ticker), player, self._engine.current_date
        )

    def propose_fee_increase(
        self,
        ticker: str,
        proposer: PlayerDTO,
        management_fee: Decimal,
        performance_fee: Decimal,
    ) -> None:
        """O gestor principal leva um aumento de taxa à votação dos cotistas."""
        fund = self.market.get(ticker)
        self._assemblies.propose_fee(
            fund, proposer, management_fee, performance_fee, self._engine.current_date
        )

    def propose_risk_type(
        self, ticker: str, proposer: PlayerDTO, risk_type: FundRiskType
    ) -> None:
        """O gestor principal leva a troca do tipo de risco à votação dos cotistas."""
        fund = self.market.get(ticker)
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
        block, next_allowed = self.market.assemblies.block_for(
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
        quotas_after: Decimal | None = None
        if ratio is not None:
            # Cada cotista troca as cotas dele e só recebe cotas inteiras
            exchanged = [
                quotas
                for client_id, quotas in self.market.holders(daughter)
                if client_id != mother.account.client_id
            ]
            quotas_after = (
                mother.account.quotas
                - valuation.cancelled_mother_quotas
                + sum(
                    (
                        converted_quotas(quotas, ratio)
                        for quotas in (*exchanged, daughter.account.maker_quotas)
                    ),
                    Decimal(0),
                )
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
        net = self.market.net_worth(fund.account.client_id)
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
        partner = self.market.find_by_id(partner_id)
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

    def _merge_plan(self, mother: Fund, daughter: Fund) -> MergePlan:
        """A troca de cotas e a saída de quem votou contra na incorporada, pelos números e votos de agora."""
        valuation = self._merge_valuation(mother, daughter)
        exits: list[MergeExit] = []
        if valuation.daughter_nav is not None:
            votes = daughter.assembly_votes.get(MERGE, {})
            price = exit_price(valuation.daughter_nav)
            exits = [
                MergeExit(player_id, quotas, price * quotas)
                for player_id, quotas in self.market.assemblies.holdings(
                    daughter
                ).items()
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
        other = self.market.find_by_id(assembly.partner_fund_id)
        if other is None:
            return None
        mother, daughter = (other, fund) if assembly.absorbed else (fund, other)
        plan = self._merge_plan(mother, daughter)
        partner_score = self.market.assemblies.score(other, MERGE)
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
            for f in self.market.ventures.values()
            if (a := f.assemblies.get(MERGE)) is not None
            and not a.absorbed
            and self._assemblies.merge_ready(f, today)
        ]:
            assembly = mother.assemblies[MERGE]
            daughter = (
                self.market.find_by_id(assembly.partner_fund_id)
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
            self.market.assemblies.score(mother, MERGE).wins
            and self.market.assemblies.score(daughter, MERGE).wins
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
        self._cancel_merge(daughter)
        self.market.assemblies.cancel_every_open(daughter, today)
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
        for holder, quotas in self.market.holders(daughter):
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
        self.market.publish_balances(daughter)
        self.market.publish_balances(mother)

        self._drop_invites(daughter)

        # A incorporada deixa o mercado: a gestora sai dos mapas vivos e guarda só o registro
        daughter.account.quotas = Decimal(0)
        daughter.account.maker_quotas = Decimal(0)
        daughter.terms = daughter.terms.model_copy(
            update={"merged_into_fund_id": mother.terms.id, "merged_on": today}
        )
        self.market.save(daughter)
        self.market.leave(daughter)

        mother.nav = self.market.nav(mother)
        self.market.save(mother)
        self.market.announce(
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
            self.market.find_by_id(assembly.partner_fund_id)
            if assembly.partner_fund_id is not None
            else None
        )
        self.market.assemblies.cancel_open(fund, MERGE, today)
        if partner is not None:
            self.market.assemblies.cancel_open(partner, MERGE, today)

    def _drop_invites(self, fund: Fund) -> None:
        """Os convites de co-gestão sem resposta caem com a gestora."""
        for invited in [
            c for c in fund.comanagers if c.status is FundComanagerStatus.INVITED
        ]:
            self._comanagers.drop(fund, invited.player_id)

    def cast_assembly_vote(
        self, ticker: str, agenda: FundAssemblyAgenda, player: PlayerDTO, in_favor: bool
    ) -> None:
        """O cotista vota na pauta aberta; mudar o voto vale até o fim."""
        self.market.assemblies.vote(
            self.market.get(ticker), agenda, player, in_favor, self._engine.current_date
        )

    def open_votes_for(self, player: PlayerDTO) -> list[tuple[Fund, FundAssemblyDTO]]:
        """As votações abertas em que `player` pode votar e ainda não votou, com a gestora de cada uma."""
        return self.market.assemblies.open_votes_for(player)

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
            for other in self.market.ventures.values()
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
            if option.agenda is REPLACE_MANAGER and own_team
            else option
            for option in panel.options
        ]
        return panel.model_copy(update={"options": options})

    def invites_for(self, player: PlayerDTO) -> list[tuple[Fund, FundAssemblyDTO, str]]:
        """Os convites de assembleia que esperam a resposta de `player`: a gestora, o convite e o apelido de quem convocou."""
        names = self._nicknames()
        return [
            (fund, invite, names.get(invite.convener_player_id, "?"))
            for fund, invite in self.market.assemblies.invites_for(player)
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
            self.market.get(ticker), nickname, share, self._engine.current_date
        )

    def seat_comanager(self, ticker: str, player_id: int, share: Decimal) -> None:
        """O co-gestor combinado no lobby entra ativo na gestora recém-fundada."""
        self._comanagers.seat(
            self.market.get(ticker), player_id, share, self._engine.current_date
        )

    def answer_comanager_invite(
        self, ticker: str, player: PlayerDTO, accept: bool
    ) -> FundComanagerDTO:
        """O convidado aceita (a parte vale nas taxas do mês seguinte) ou recusa.

        Com a gestora congelada pela presidência do principal, o co-gestor que aceita assume
        na hora, com o presidente em licença, e a carteira descongela.
        """
        self._ensure_teams_open()
        fund = self.market.get(ticker)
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
            self.market.get(ticker), player_id, share, self._engine.current_date
        )

    def remove_comanager(self, ticker: str, player_id: int) -> FundComanagerDTO:
        """O principal tira o co-gestor ou retira o convite; o acesso acaba no mesmo pregão."""
        self._ensure_teams_open()
        fund = self.market.get(ticker)
        removed = self._comanagers.remove(fund, player_id, self._engine.current_date)
        self._directed.cancel_of(fund, player_id)
        return removed

    def leave_comanagement(self, ticker: str, player: PlayerDTO) -> None:
        """O co-gestor deixa a gestão; o acesso acaba no mesmo pregão."""
        self._ensure_teams_open()
        fund = self.market.get(ticker)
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
            for fund in self.market.ventures.values()
            for comanager in fund.comanagers
            if comanager.player_id == player.id
            and comanager.status is FundComanagerStatus.INVITED
        ]

    def founding_blocked_until(self, player_id: int) -> date | None:
        """Até quando o gestor que perdeu a gestora, por assembleia ou quebra, não funda outra."""
        return self.market.founding.blocked_until(player_id, self._engine.current_date)

    def _eliminate(self, player_id: int, lost: Fund, today: date) -> None:
        """Quem perde a gestora que fundou, por assembleia ou quebra, sai da disputa, e em
        equipes a equipe inteira com ele: as ordens saem do livro e as outras gestoras que
        gerem passam ao maior cotista ativo de cada uma."""
        for loser in self._team_of(player_id):
            self._eliminated.setdefault(loser, today)
            self._engine.matching_engine.cancel_all(self._client_of_player(loser))
        for fund in self.market.ventures.values():
            if fund is lost or fund.terms.manager_player_id not in self._eliminated:
                continue
            holders = {
                holder: size
                for holder, size in self.market.assemblies.holdings(fund).items()
                if holder not in self._eliminated
            }
            if holders:
                self.market.assemblies.replace_manager(
                    fund, max(holders, key=lambda h: holders[h])
                )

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
        for fund in self.market.ventures.values():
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
        self.market.assemblies.replace_manager(fund, heir.player_id)
        fund.terms = fund.terms.model_copy(
            update={
                "leave_manager_player_id": president_id,
                "leave_heir_share": heir_share,
            }
        )
        self.market.save(fund)

    def on_leave_office(self, president_id: int) -> None:
        """O presidente deixou a presidência sem reeleição (fim do mandato ou impeachment): a gestão volta a ele.

        Retoma a gestora que passou ao herdeiro, desde que o gestor de hoje ainda seja o herdeiro
        da posse (a troca por assembleia encerra a licença). O herdeiro volta a co-gestor com a
        parte de antes. A gestora que congelou sem herdeiro já volta a operar sozinha, porque o
        congelamento acaba junto com o mandato.
        """
        today = self._engine.current_date
        for fund in self.market.ventures.values():
            # A gestora que seguiu no automático sob o presidente volta ao manual com o fim do mandato
            if fund.terms.manager_player_id == president_id:
                self._stop_automatic(
                    fund, "O mandato acabou: a gestora voltou ao manual"
                )
            if fund.terms.leave_manager_player_id != president_id:
                continue
            heir_id = fund.terms.manager_player_id
            heir_share = fund.terms.leave_heir_share
            self.market.assemblies.replace_manager(fund, president_id)
            if heir_share is not None:
                self._comanagers.restore(fund, heir_id, heir_share, today)
            self.market.save(fund)

    def set_fees(
        self, ticker: str, management_fee: Decimal, performance_fee: Decimal
    ) -> None:
        """Pede as taxas novas, que valem no primeiro dia útil do mês seguinte.

        Pedir as taxas de hoje desfaz o pedido pendente. Cada taxa que muda vira manchete quando
        a gestora já é pública. Subir taxa de gestora com cotistas passa pela assembleia
        (`propose_fee_increase`); baixar vale sem votação.
        """
        fund = self.market.get(ticker)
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
        self.market.save(fund)
        if not fund.listed:
            return
        if management_changed:
            self.market.announce(
                today, headlines.management_fee_changed(ticker, management_fee)
            )
        if performance_changed:
            self.market.announce(
                today, headlines.performance_fee_changed(ticker, performance_fee)
            )

    def set_risk_type(self, ticker: str, risk_type: FundRiskType) -> None:
        """Troca o tipo de risco antes da listagem; com cotistas, a troca passa pela assembleia (`propose_risk_type`)."""
        fund = self.market.get(ticker)
        if fund.listed:
            raise ConflictError(
                "Trocar o tipo de uma gestora com cotistas vai à assembleia: leve a proposta à votação"
            )
        fund.terms = fund.terms.model_copy(update={"risk_type": risk_type})
        self.market.save(fund)

    def set_distribution(self, ticker: str, rate: Decimal) -> None:
        """Pede a nova parte distribuída do lucro realizado, que vale no primeiro dia útil do mês seguinte.

        Pedir a parte de hoje desfaz o pedido pendente.
        """
        fund = self.market.get(ticker)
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
        self.market.save(fund)

    # =========================
    # Dia
    # =========================

    def on_open(self, today: date) -> None:
        """O PL de cada gestora com cota e as ordens do formador e da oferta, refeitas em volta dele.

        O preço de ranking vale desde já na carteira de quem tem a cota.
        """
        for fund in self.market.ventures.values():
            # A gestora sem patrimônio quebra no fechamento, e até lá o dinheiro fica nela
            insolvent = self.market.bankruptcy.insolvent(fund)
            if not insolvent:
                # A taxa a pagar é a primeira a sair do caixa; o rendimento apurado na data-com
                # paga só o que sobra, e os dois saem antes de o PL do dia ser calculado
                self.settle_payable(fund)
                self._pay_distribution(fund, today)
            nav = self.market.open_day(fund, today)
            if nav is not None and fund.listed:
                self._engine.fund_references[fund.ticker] = self._reference(
                    fund, nav, today
                )
            else:
                self._engine.fund_references.pop(fund.ticker, None)
            if nav is not None and not insolvent:
                self._advance_takeover(fund, today)

    def on_close(self, today: date) -> list[CandleDTO]:
        """Fecha o pregão das gestoras listadas: vela, fechamento do dia, preço de ranking e estado.

        Devolve as velas do dia, para o tempo real das cotas.
        """
        # A quebra é decidida antes de tudo: a quebrada não distribui nem conclui votação hoje
        self.market.bankruptcy.close_broken(today)
        # As compras do formador saem antes do laço: as emissões do mesmo dia dividem o bolso
        leftovers = self.market.issuance.leftover_purchases(today)
        candles: list[CandleDTO] = []
        for fund in self.market.ventures.values():
            # O convite de co-gestão vence também na gestora que ainda não abriu a oferta
            invites = self._comanagers.expire_invites(fund, today)
            if self._directed.expire(fund, today) or invites:
                self.market.save(fund)
            if fund.nav is None or not fund.listed:
                continue
            self._settle_takeover(fund, today)
            self.market.issuance.buy_leftover(
                fund, leftovers.get(fund.ticker, QuotaGrant(Decimal(0)))
            )
            nav = fund.nav
            candle = self.market.close_day(fund, nav, today)
            fund.navs = cut_window([*fund.navs, NavPoint(today, nav)])
            self.market.end_day(fund, today)
            self._settle_distribution(fund, today)
            self.market.save(fund)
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
        self.market.bankruptcy.close_broken(today)
        for fund in self.market.ventures.values():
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
            self.market.save(fund)

    # =========================
    # Taxas
    # =========================

    def _apply_pending(self, fund: Fund, today: date) -> None:
        terms = fund.terms
        if terms.pending_from is None or terms.pending_from > today:
            return
        fund.terms = with_requested(terms)
        self.market.save(fund)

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
            self.market.save(fund)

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
        total, maker_payment = self.market.pay_per_quota(
            fund, paid_per_quota, self._engine.charge_fund_distribution
        )
        if self._investor_pool is not None and maker_payment > 0:
            self._investor_pool.receive(maker_payment)
        if total > 0:
            self.market.save(fund)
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
        """Põe a gestora no motor, com o que é dela lido do banco."""
        after = self.market.resume_date()
        days = self.market.rewind(terms, NAV_HISTORY)
        repository.fund.drop_distributions_from(terms.id, after)
        assemblies, assembly_votes, assembly_history = self.market.assemblies.load(
            terms.id
        )
        fund = Fund(
            terms=terms,
            account=self.market.account_of(terms),
            assemblies=assemblies,
            assembly_votes=assembly_votes,
            assembly_history=assembly_history,
            comanagers=self._comanagers.load(terms.id),
            directed=self._directed.load(terms.id),
            distributions=repository.fund.distributions(terms.id, after),
            navs=cut_window([NavPoint(d.day, d.nav) for d in days]),
        )
        self.market.register(fund, days)
        return fund

    def nav_of(self, fund: Fund) -> Decimal | None:
        """O PL por cota de agora, com a reserva da recompra contada."""
        return self.market.nav(fund)

    def leftover_reference(
        self, fund: Fund, price: Decimal, book_price: Decimal | None
    ) -> FundReference | None:
        """A referência da cota no último pregão da sobra de uma emissão a `price`, com a foto `book_price`; nula sem PL por cota."""
        nav = self.market.nav(fund)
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

    def listed_candles(self, today: date) -> list[CandleDTO]:
        """A última vela de cada cota listada, da memória do motor."""
        return self.market.listed_candles(today)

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

    def reference_price(self, fund: Fund, nav: Decimal, today: date) -> Decimal:
        """O PL por cota com o prêmio médio do desempenho e o desvio do dia."""
        factor = (1 + self._premium(fund, nav, today)) * math.exp(
            self._deviation(fund, today)
        )
        return cents(nav * to_decimal(factor))

    def on_maker_trade(self, fund: Fund, action: OrderAction, value: Decimal) -> None:
        """O negócio do formador de mercado com a cota passa pelo dinheiro dos investidores: a compra sai dele e a venda volta."""
        pool = self._investor_pool
        if pool is None:
            return
        risk_type = fund.terms.risk_type
        if action == OrderAction.BUY:
            pool.maker_bought(risk_type, value)
        else:
            pool.maker_sold(risk_type, value)

    def opening_grant(self, fund: Fund, wanted: Decimal, nav: Decimal) -> QuotaGrant:
        """O formador subscreve o que o dinheiro dos investidores paga."""
        pool = self._investor_pool
        if pool is None:
            return QuotaGrant(wanted)
        return pool.draw(fund.terms.risk_type, wanted, nav)

    def grant_paid(self, grant: QuotaGrant) -> None:
        if self._investor_pool is not None:
            self._investor_pool.spend(grant.paid)

    def on_listed(self, fund: Fund, nav: Decimal, today: date) -> None:
        """A marca d'água da performance nasce no PL da abertura."""
        fund.terms = fund.terms.model_copy(
            update={"high_water_mark": nav, "high_water_mark_on": today}
        )

    def payable(self, fund: Fund) -> Decimal:
        return fund.terms.fee_payable

    def receivables(self, fund: Fund) -> Decimal:
        return Decimal(0)

    def issuance_block(self, fund: Fund) -> str | None:
        return assembly_running(self.words) if MERGE in fund.assemblies else None

    def buyback_block(self, fund: Fund) -> str | None:
        if MERGE in fund.assemblies:
            return "A gestora tem uma fusão em votação e não recompra cotas até o resultado"
        return None

    def buyback_cost_block(self, fund: Fund, cost: Decimal) -> str | None:
        return None

    def maker_budget(self, fund: Fund) -> Decimal | None:
        return None

    def contribution_price(
        self, fund: Fund, nav: Decimal, value: Decimal, today: date
    ) -> Decimal:
        return nav

    def outside_holders(self) -> list[UUID]:
        """O Fundo Soberano compra cota de fora da sala."""
        return [] if self._sovereign_client is None else [self._sovereign_client]

    def before_liquidation(self, fund: Fund) -> None:
        """A estratégia, a fusão, a oferta de cotas e os convites acabam com a gestora."""
        self._stop_automatic(fund, "A gestora quebrou: o automático acabou")
        self._cancel_merge(fund)
        self._directed.cancel(fund)
        self._drop_invites(fund)

    def settle_debts(self, fund: Fund) -> None:
        """A taxa a pagar morre com a gestora."""
        fund.terms = fund.terms.model_copy(
            update={
                "management_fee_payable": Decimal(0),
                "performance_fee_payable": Decimal(0),
            }
        )

    def close_account(self, fund: Fund) -> None:
        """A corretora cobre o que ficou negativo ou recolhe o que sobrou."""
        self._engine.close_cash(fund.account.client_id)

    def broke_headline(self, fund: Fund) -> Headline:
        return headlines.broke(fund.terms.name, fund.ticker)

    def after_break(self, fund: Fund, today: date) -> None:
        """Na aquisição hostil, o fundador que a gestora quebrou nas mãos dele sai da disputa;
        os postos que sobram vão a quem tem cota."""
        manager = fund.terms.manager_player_id
        if self._manager_cap is not None and manager == fund.terms.founder_player_id:
            self._eliminate(manager, fund, today)

    def on_leave(self, fund: Fund) -> None:
        self._engine.fund_references.pop(fund.ticker, None)
        self._takeover_orders.pop(fund.ticker, None)

    def save(self, fund: Fund) -> None:
        repository.fund.save(fund.terms)

    def headlines(self) -> ShareHeadlines:
        return headlines.FundHeadlines(WORDS)

    def agendas(
        self,
    ) -> Mapping[FundAssemblyAgenda, AgendaRules[Fund, FundAssemblyDTO]]:
        return self._assemblies.agendas

    def assembly_store(self) -> AssemblyStore[FundAssemblyDTO]:
        return repository.fund

    def block_message(self, block: FundAssemblyBlock, next_allowed: date | None) -> str:
        return assembly_block_message(block, next_allowed)

    def candidate_block(self, player_id: int) -> str | None:
        """Um jogador pode gerir várias gestoras."""
        return None

    def before_control_change(self, fund: Fund, new_manager_id: int) -> None:
        """A estratégia, as propostas, a fusão e a oferta de cotas são do principal que sai."""
        # A estratégia da carteira é do principal que sai: a gestora volta ao manual
        self._stop_automatic(fund, "A gestão mudou de mãos: a gestora voltou ao manual")
        for agenda in MANAGER_PROPOSALS:
            self.market.assemblies.cancel_open(fund, agenda, self._engine.current_date)
        self._cancel_merge(fund)
        # A oferta de cotas é do principal que sai
        self._directed.cancel(fund)
        # O candidato que já era co-gestor passa a principal e deixa a lista deles
        if any(c.player_id == new_manager_id for c in fund.comanagers):
            self._comanagers.drop(fund, new_manager_id)
        # Quem estava em licença só retoma por `on_leave_office`: qualquer outra troca encerra
        # a licença
        fund.terms = fund.terms.model_copy(
            update={"leave_manager_player_id": None, "leave_heir_share": None}
        )

    def after_assembly_replacement(
        self, fund: Fund, previous_manager_id: int, today: date
    ) -> None:
        """A gestora tomada perde os co-gestores, e o fundador que a perdeu na aquisição hostil sai da disputa."""
        if self._teams is not None:
            self._release_comanagers(fund, today)
        if (
            self._manager_cap is not None
            and previous_manager_id == fund.terms.founder_player_id
        ):
            self._eliminate(previous_manager_id, fund, today)
