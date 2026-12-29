"""
Dono do estado político da partida: recebe as ações dos jogadores, roda o calendário
da eleição a cada pregão e grava cada fato como evento. O estado nasce do replay dos
eventos e só muda por `_emit`, que grava o evento e o aplica.
"""

from __future__ import annotations

import logging
from collections.abc import Callable, Iterable, Mapping
from dataclasses import dataclass
from datetime import date, timedelta
from decimal import Decimal
from functools import partial
from itertools import count
from typing import TYPE_CHECKING
from uuid import UUID

from backend.core import repository
from backend.core.copom import SELIC_STEP, meeting_days, next_meeting, to_step
from backend.core.dates import MONTH_NAMES, short_date
from backend.core.decorators.transactional_method import on_rollback, unit_of_work
from backend.core.dto.candle import CandleDTO
from backend.core.dto.events.government import GovernmentEventDTO
from backend.core.dto.government import (
    PARTY_ABBR_MAX_LENGTH,
    PARTY_ABBR_MIN_LENGTH,
    PARTY_ABBR_PATTERN,
    MeasurePreviewDTO,
    ValueMoveDTO,
)
from backend.core.dto.pending import PendingDTO
from backend.core.dto.player import PlayerDTO
from backend.core.dto.promises import PromiseRequest
from backend.core.dto.simulation import SimulationDTO
from backend.core.dto.sovereign_fund import (
    SovereignContributionPreviewDTO,
    SovereignFlowDTO,
    SovereignFundDTO,
    SovereignFundPanelDTO,
)
from backend.core.dto.state_company import (
    StateCompaniesPanelDTO,
    StateCompanyDetailDTO,
    StateCompanyDTO,
    StateCompanyYearDTO,
    StateFoundingPreviewDTO,
    StateOrderPreviewDTO,
    StatePricePointDTO,
)
from backend.core.enum import (
    CampaignActionKind,
    CashflowEventType,
    ComputerDifficulty,
    DealBreaker,
    DealStatus,
    DiceBand,
    DividendPolicy,
    EquityEventType,
    FederationStatus,
    GovernmentEventType,
    GovernmentNoticeKind,
    GroupVerdict,
    IndicatorSeries,
    MeasureKind,
    MeasureStatus,
    Ministry,
    PauseReason,
    PendingType,
    PlayerKind,
    SelicControl,
    SovereignFlowKind,
    StateCompanyOrigin,
    StateCompanySize,
    StateCompanyStatus,
    StateControl,
    StateLever,
    VoterGroup,
    VoterValue,
)
from backend.core.exceptions.http_exceptions import (
    ConflictError,
    ForbiddenError,
    NotFoundError,
    UnprocessableEntityError,
)
from backend.core.indicators import (
    annual_index_rate,
    inflation_target,
    inflation_tolerance,
)
from backend.core.money import to_decimal
from backend.core.runtime.realtime import notify
from backend.core.runtime.simulation_manager import SimulationManager
from backend.core.utils import (
    format_money,
    format_quantity,
    next_business_day,
    required,
)
from backend.features.economy import monetary
from backend.features.economy.growth import TREND, MacroCourse
from backend.features.economy.layer import StateFactors
from backend.features.government import approval as approval_rules
from backend.features.government import budget as budget_rules
from backend.features.government import (
    budget_panel,
    campaign,
    caretaker,
    congress,
    deals,
    election,
    federations,
    headlines,
    house,
    presidency,
    promises,
    second_round,
    sector_boost,
    spending,
    spending_effects,
    spending_panel,
    voters,
)
from backend.features.government import measures as rules
from backend.features.government.budget import BudgetCourse
from backend.features.government.calendar import ElectionCycle, election_cycle
from backend.features.government.computer_parties import (
    COMPUTER_FLAGS,
    COMPUTER_PARTIES,
)
from backend.features.government.linked_economy import LinkedEconomy, StateFeed
from backend.features.government.measures import PolicyTimeline
from backend.features.government.preparation import Prepared
from backend.features.government.promises import Promise
from backend.features.government.spending import SpendingTimeline
from backend.features.government.spending_effects import SpendingEconomy
from backend.features.government.state import (
    VIGENCE_DAYS,
    CampaignRecord,
    GovernmentState,
    Impeachment,
    Measure,
    Party,
    RoundResult,
    Term,
    apply,
    replay,
)
from backend.features.notifications import registry
from backend.features.notifications.news import Headline
from backend.features.realtime.schemas import GovernmentUpdateEventDTO
from backend.features.sovereign_fund import headlines as fund_headlines
from backend.features.sovereign_fund import panel as fund_panel
from backend.features.sovereign_fund import rules as fund_rules
from backend.features.sovereign_fund.book import FundLookup, SovereignFundBook
from backend.features.state_companies import detail as state_detail
from backend.features.state_companies import headlines as state_headlines
from backend.features.state_companies import levers as state_levers
from backend.features.state_companies import panel as state_panel
from backend.features.state_companies.accounts import EngineOfferAccounts
from backend.features.state_companies.book import (
    TICKER_DIGITS,
    TICKER_LETTERS,
    TICKER_PATTERN,
    StateCompanyBook,
    invested_by,
)
from backend.features.state_companies.market import StateCompanyMarket
from backend.features.state_companies.orders import order_changes
from backend.features.tax_policy import TaxPolicy

if TYPE_CHECKING:
    from backend.features.simulation.simulation_engine import SimulationEngine

logger = logging.getLogger(__name__)

# A orientação do pedido de impeachment aberto; a das medidas é "measure:<id>"
IMPEACHMENT_REF = "impeachment"
# A reunião do Copom sem SELIC marcada vira pendência do presidente nos 7 dias antes
SELIC_REMINDER_DAYS = 7
# O passo da SELIC dito em pontos percentuais
SELIC_STEP_MESSAGE = (
    f"A Selic anda em passos de {format_quantity(SELIC_STEP * 100)} ponto."
)
# As regras do texto livre que o jogador digita, ditas com os mesmos limites que as validam
PARTY_ABBR_MESSAGE = (
    f"A sigla tem de {PARTY_ABBR_MIN_LENGTH} a {PARTY_ABBR_MAX_LENGTH} letras."
)
STATE_TICKER_MESSAGE = f"O código da ação tem {TICKER_LETTERS} letras e {TICKER_DIGITS} número, como PNOV3."


def measure_ref(measure_id: int | None) -> str:
    """A chave da votação em que o líder orienta: a medida ou, sem id, o pedido de impeachment."""
    return IMPEACHMENT_REF if measure_id is None else f"measure:{measure_id}"


# A alíquota de um setor fica até 20 pontos acima da geral; abaixo, vai até 0%
SECTOR_EXTRA_LIMIT = Decimal("0.2")


@dataclass(frozen=True)
class CampaignResult:
    """A ação rolada e o apoio e a rejeição de antes, no grupo que ela atingiu."""

    record: CampaignRecord
    # Apoio de quem a ação atinge e rejeição do partido que agiu, antes de rolar; nulos na TV
    support_before: Decimal | None
    rejection_before: Decimal | None


class GovernmentBook:
    def __init__(
        self,
        settings: SimulationDTO,
        engine: SimulationEngine,
        on_office: Callable[[PlayerDTO, date], None],
        on_legacy: Callable[[PlayerDTO, Decimal], Decimal],
        on_news: Callable[[date, Headline], None],
        random_seed: int,
        sovereign_fund: SovereignFundDTO,
        macro: MacroCourse | None = None,
        on_change: Callable[[], None] | None = None,
        state_companies: Iterable[StateCompanyDTO] = (),
        sovereign_flows: Iterable[SovereignFlowDTO] = (),
        on_leave_office: Callable[[PlayerDTO, date], None] | None = None,
    ):
        """
        `on_office` roda na posse de cada presidente jogador: a carteira dele congela.
        `on_leave_office` roda quando o presidente jogador deixa a presidência sem reeleição,
        no fim normal do mandato ou no impeachment, no dia em que o sucessor assume: o que
        a posse congelou ou passou adiante volta a ele. Na reeleição não roda.
        `on_legacy` roda quando o mandato do jogador acaba na posse do sucessor: recebe o
        legado em salários, o credita ao ex-presidente e devolve o valor pago em reais.
        `on_news` publica no jornal da partida a manchete de cada fato político.
        `macro` é o crescimento e o desemprego do país, que o orçamento e a aprovação leem.
        A economia interligada fecha os meses: quem lê o país ou o orçamento num dia passa
        antes por `close_months`, que o tick chama a cada pregão.
        `on_change` roda depois de cada evento gravado fora do tick: o fim do dia publica
        os painéis uma vez só, então o tick não a chama.
        `state_companies` são as estatais da partida que já existem, importadas ou fundadas.
        `sovereign_fund` e `sovereign_flows` são o jogador do Fundo Soberano e o que ele já
        trocou com o Tesouro.
        """
        self._on_change = on_change
        self._ticking = False
        self._settings = settings
        self._engine = engine
        self._on_office = on_office
        self._on_leave_office = on_leave_office or (lambda _user, _day: None)
        self._on_legacy = on_legacy
        self._on_news = on_news
        self._seed = random_seed
        self._first_election = required(settings.first_election)
        self._factor = settings.computer_difficulty.budget_factor
        self.state: GovernmentState = replay(
            repository.government.get_events(settings.id)
        )
        self._previous_day: date | None = None
        self._people: dict[int, PlayerDTO] = {}
        self._timeline = PolicyTimeline(self.state.measures.values())
        self._spending = SpendingTimeline(self.state.measures.values())
        # As séries e os preços da partida levam o efeito das medidas de gasto aprovadas
        # e das ligações da economia; o orçamento lê a política e o gasto de cada dia e a
        # conta de largada da sala
        intensity = settings.government_intensity.factor
        self._economy = SpendingEconomy(intensity=float(intensity))
        self._linked = LinkedEconomy(
            settings.id,
            settings.start_date,
            macro or MacroCourse(settings.start_date),
            budget_rules.initial_account(settings.start_date, settings.initial_account),
            self.policy,
            self.spending_on,
            self.works_on,
            self._economy,
            lambda: self.state.selic_board,
            # O livro das estatais nasce depois da economia; as contas o leem já pronto
            StateFeed(
                dividends_on=lambda day: (
                    self._state_companies.budget_dividends(day)
                    + self._sovereign_fund.dividends_in(day)
                ),
                spending_on=lambda day: self._state_companies.founding_spending(day),
                assets_on=lambda day: (
                    self._state_companies.assets_in(day)
                    + self._sovereign_fund.assets_in(day)
                ),
                inflation_on=lambda day: self._state_companies.inflation_points(day),
                credit_on=lambda day: self._state_companies.credit_points(day),
                gdp_push_on=lambda day: self._state_companies.gdp_push(day),
            ),
            intensity,
        )
        self._economy.update(self.state.measures.values())
        self._linked.layer.use_sector_boost(self.sector_boost_on)
        self._macro = self._linked.macro
        self._budget = self._linked.budget
        # As ordens que valem em cada mês vêm do histórico do estado, que o replay refaz
        self._state_companies = StateCompanyBook(
            settings.id,
            random_seed,
            lambda: self.state.state_order_history,
            state_companies,
            self._market_price,
            # O valor justo da fundada lê o PIB do último mês fechado antes de cada mês
            lambda day: self._macro.latest(day).growth - TREND,
            engine.event_log,
        )
        self._linked.layer.use_state_companies(
            StateFactors(
                self._state_companies.is_founded,
                self._state_companies.price_factor,
                self._state_companies.dividend_factor,
            )
        )
        # O pregão das ações de estatal fundada: o formador negocia o que o governo não guarda
        self._state_market = StateCompanyMarket(
            settings.id, engine, self._state_companies
        )
        # O Fundo Soberano é um jogador sem usuário dono, e o que a conta dele compra,
        # vende e recebe de provento passa por aqui
        self._sovereign_fund = SovereignFundBook(
            settings.id, sovereign_fund, sovereign_flows
        )
        SimulationManager.add_fund_players(
            {sovereign_fund.client_id: sovereign_fund.player_id}
        )
        SimulationManager.add_fund_names(
            {sovereign_fund.client_id: fund_headlines.FUND}
        )
        self._fund_lookup: FundLookup = lambda _ticker: None
        self._fund_bought: dict[str, tuple[Decimal, Decimal]] = {}
        self._fund_sold: dict[str, Decimal] = {}
        engine.on_settled = self._fund_settled
        engine.on_dividend = self._fund_dividend
        # O engine lê os impostos, o prêmio de risco, o prêmio a mais do crédito e o desvio do dólar de cada dia
        engine.use_tax_policy(self.policy)
        engine.use_dollar_factor(self._linked.layer.dollar_factor)
        engine.use_risk_premium(self._linked.premium_on)
        engine.use_premium_gap(self._linked.credit_premium_on)

    def close_months(self, day: date) -> None:
        """Fecha os meses da economia cujo último dia já chegou."""
        self._linked.close_until(day)

    def linked(self) -> LinkedEconomy:
        return self._linked

    def state_companies(self) -> StateCompanyBook:
        return self._state_companies

    def open_state_market(self, today: date) -> None:
        """A escada de ordens das estatais fundadas, refeita em volta do preço do dia."""
        self._state_market.on_open(today)

    def sovereign_fund(self) -> SovereignFundBook:
        return self._sovereign_fund

    def use_fund_lookup(self, lookup: FundLookup) -> None:
        """Quem acha a gestora de uma cota: o nome, as cotas que existem e o partido do gestor."""
        self._fund_lookup = lookup

    def issued_of(self, ticker: str) -> tuple[str, Decimal | None, bool]:
        """O nome, o total de papéis em circulação (nulo se desconhecido) e se é cota de gestora."""
        fund = self._fund_lookup(ticker)
        if fund is not None:
            return fund.name, fund.quotas or None, True
        return self._stock_name(ticker), self._shares_outstanding(ticker), False

    def _shares_outstanding(self, ticker: str) -> Decimal | None:
        """Os papéis em circulação da ação: a estatal da partida, a marcação de estatal da
        base e o perfil do yFinance, nessa ordem; nulo quando nenhuma fonte tem o número."""
        company = self._state_companies.company(ticker)
        if company is not None and company.shares:
            return Decimal(
                self._state_companies.shares_on(company, self._engine.current_date)
            )
        mark = repository.state_company.get_mark(ticker)
        if mark is not None and mark.shares:
            return Decimal(mark.shares)
        profile = repository.stock.get_ticker_profile(ticker)
        if profile is not None and profile.shares_outstanding:
            return Decimal(profile.shares_outstanding)
        return None

    def is_allied_manager(self, ticker: str, day: date) -> bool:
        """O ticker é cota de gestora cujo gestor é do partido que governa ou da base no dia."""
        fund = self._fund_lookup(ticker)
        return (
            fund is not None
            and fund.manager_party is not None
            and self.is_aligned(fund.manager_party, day)
        )

    def sovereign_panel(self, player: PlayerDTO) -> SovereignFundPanelDTO:
        """O fundo como a sala vê: caixa, carteira com a fatia de cada ativo e o que foi e voltou do Tesouro."""
        book = self._sovereign_fund
        positions = fund_panel.build_positions(
            self._engine.equity_positions(book.client_id), self.issued_of
        )
        president = self.president()
        return SovereignFundPanelDTO(
            is_president=president is not None and president.id == player.id,
            cash=self._engine.get_cash(book.client_id),
            contributed=book.contributed(),
            returned=book.returned(),
            ceiling=fund_rules.CEILING,
            invested=sum((p.current_value for p in positions), Decimal(0)),
            positions=positions,
        )

    def sovereign_contribution_preview(
        self, player: PlayerDTO, today: date, value: Decimal
    ) -> SovereignContributionPreviewDTO:
        """A medida de aportar com o caixa do fundo antes e depois."""
        measure = self.preview(
            player,
            today,
            MeasureKind.CONTRIBUTE_SOVEREIGN_FUND,
            value,
            None,
            None,
        )
        cash = self._engine.get_cash(self._sovereign_fund.client_id)
        return SovereignContributionPreviewDTO(
            measure=measure, cash_before=cash, cash_after=cash + value
        )

    def _fund_settled(
        self,
        client_id: UUID,
        side: EquityEventType,
        ticker: str,
        size: Decimal,
        price: Decimal,
    ) -> None:
        """A compra do fundo espera o fim do dia para virar manchete; a venda sai do caixa dele para o Tesouro na hora."""
        if client_id != self._sovereign_fund.client_id:
            return
        amount = size * price
        if side is EquityEventType.BUY:
            held, spent = self._fund_bought.get(ticker, (Decimal(0), Decimal(0)))
            self._fund_bought[ticker] = (held + size, spent + amount)
        elif side is EquityEventType.SELL:
            self._return_to_treasury(SovereignFlowKind.SALE, amount)
            self._fund_sold[ticker] = self._fund_sold.get(ticker, Decimal(0)) + amount

    def _fund_dividend(self, client_id: UUID, _ticker: str, amount: Decimal) -> None:
        """O dividendo que o fundo recebe vai ao Tesouro no mesmo dia."""
        if client_id == self._sovereign_fund.client_id:
            self._return_to_treasury(SovereignFlowKind.DIVIDEND, amount)

    def _return_to_treasury(self, kind: SovereignFlowKind, amount: Decimal) -> None:
        """O caixa do fundo só cresce com aporte: o que entra por venda ou dividendo sai para o Tesouro."""
        self._engine.add_cash(
            self._sovereign_fund.client_id,
            -amount,
            CashflowEventType.SOVEREIGN_FUND_RETURN,
        )
        self._sovereign_fund.record(self._engine.current_date, kind, amount)

    def _flush_fund_orders(self, today: date) -> None:
        """No fim do dia, uma manchete por ativo comprado ou vendido pelo fundo; a gestora de aliado vira favorecimento."""
        party = self._governing_party_abbr()
        for ticker, (held, spent) in self._fund_bought.items():
            fund = self._fund_lookup(ticker)
            if fund is None or not self.is_allied_manager(ticker, today):
                self._on_news(today, fund_headlines.bought(ticker, spent, party))
                continue
            gained = fund_rules.stake(held, fund.quotas)
            self._on_news(
                today, fund_headlines.favoritism(fund.name, ticker, gained, party)
            )
            self._emit(
                GovernmentEventType.SOVEREIGN_FAVORITISM,
                today,
                points=str(fund_rules.favoritism_points(gained)),
            )
        for ticker, amount in self._fund_sold.items():
            self._on_news(today, fund_headlines.sold(ticker, amount, party))
        self._fund_bought.clear()
        self._fund_sold.clear()

    def close_state_market(self, today: date) -> list[CandleDTO]:
        """Fecha as ofertas de privatização que chegaram ao último pregão e o pregão das estatais fundadas."""
        self.close_privatizations(today)
        self._flush_fund_orders(today)
        return self._state_market.on_close(today)

    def _market_price(self, ticker: str) -> Decimal | None:
        """O último fechamento da ação importada, que é o preço da oferta de privatização dela."""
        candle = self._engine.matching_engine.market_data.get_last(ticker)
        return None if candle is None else to_decimal(candle.close)

    def _offer_client(self, player_id: int) -> UUID | None:
        """A conta que opera a carteira na oferta: a da gestora, ou a do jogador da partida."""
        fund_client = SimulationManager.find_fund_client(player_id)
        if fund_client is not None:
            return fund_client
        person = self._people.get(player_id)
        return None if person is None else person.client_id

    def close_privatizations(self, today: date) -> None:
        """
        No último pregão da oferta as ações do governo vão aos pedidos. A sobra da fundada
        fica com o formador; a ordem em vigor acaba, e o efeito dela e o atraso do IPCA
        mudam no mês seguinte.
        """
        accounts = EngineOfferAccounts(self._engine, self._offer_client)
        for company in self._state_companies.companies():
            ends_on = self._state_companies.offer_ends_on(company.ticker)
            if ends_on is None or today < ends_on:
                continue
            demand = sum(
                self._state_companies.reserved_shares(company, today).values(),
                Decimal(0),
            )
            result = self._state_companies.close_privatization(
                company.ticker, today, accounts
            )
            self._on_news(
                today,
                state_headlines.privatized(
                    company.ticker,
                    result.price,
                    result.proceeds,
                    demand > self._state_companies.government_shares(company, today),
                    self._governing_party_abbr(),
                ),
            )
            if company.origin is StateCompanyOrigin.FOUNDED:
                self._state_market.add_leftover(company.ticker, result.leftover)
            if company.ticker in self.state.state_orders:
                self._emit(
                    GovernmentEventType.STATE_ORDER_SET,
                    today,
                    ticker=company.ticker,
                    control=StateControl.NONE.value,
                    dividend_policy=DividendPolicy.NORMAL.value,
                )

    def founding_reserves(self, ticker: str) -> bool:
        """As quatro letras são de uma fundação que ainda vai ter efeito: na votação ou aprovada à espera da vigência."""
        return any(
            m.ticker is not None and m.ticker[:4] == ticker[:4]
            for m in self._pending_state_measures(MeasureKind.FOUND_STATE_COMPANY)
        )

    def budget(self) -> BudgetCourse:
        return self._budget

    def latest_policy(self) -> TaxPolicy:
        """A política depois de todas as medidas aprovadas valerem."""
        return self._timeline.latest

    def policy_before(self, measure: Measure) -> TaxPolicy:
        """A política em que a medida cai: a do dia anterior à vigência, ou a final para a que ainda não vale."""
        if measure.status is MeasureStatus.APPROVED and measure.effective is not None:
            return self.policy(measure.effective - timedelta(days=1))
        return self._timeline.latest

    def economy(self) -> SpendingEconomy:
        return self._economy

    def spending_timeline(self) -> SpendingTimeline:
        return self._spending

    def spending_on(self, day: date) -> Decimal:
        """O gasto total do governo no dia, em fração do PIB por ano: as medidas de gasto e as emendas dos acordos."""
        return self._spending.spending_on(day) + self.state.amendments_on(day)

    def works_on(self, day: date) -> Decimal:
        """O gasto com obras acima do padrão no dia, em fração do PIB por ano."""
        kind = MeasureKind.PUBLIC_WORKS
        return self._spending.cost_on(kind, day) - spending.DEFAULT_COSTS[kind]

    def value_in_force(self, kind: MeasureKind, day: date) -> Decimal | None:
        """O valor que a medida geral tem no país no dia; nulo na medida de setor."""
        if kind.is_spending:
            return self._spending.value_on(kind, day)
        return rules.general_value(self.policy(day), kind)

    def author_of_lever(
        self, kind: MeasureKind, day: date
    ) -> tuple[str | None, str | None]:
        """Quem propôs a medida de gasto em vigor no dia: o nome e a sigla do partido; nulos quando vale o padrão."""
        measure = self._spending.measure_on(kind, day) if kind.is_spending else None
        if measure is None:
            return None, None
        party = self.proposer_party(measure)
        return self.proposer_name(measure), party.abbr if party else None

    def latest_value(self, kind: MeasureKind) -> Decimal | None:
        """O valor da medida geral depois de todas as aprovadas valerem."""
        if kind.is_spending:
            return self._spending.latest(kind)
        return rules.general_value(self._timeline.latest, kind)

    # Impostos e carteira do presidente

    def policy(self, day: date) -> TaxPolicy:
        """A política de impostos que vale no dia: a padrão mais as medidas já em vigor."""
        return self._timeline.on(day)

    def term_end(self) -> date | None:
        """O último dia do mandato em curso: a véspera da próxima posse."""
        if self.state.term is None:
            return None
        pending = self.state.pending_term
        # Eleito o sucessor, a posse dele já está marcada; antes disso, a da próxima eleição
        inauguration = pending.start if pending else self.cycle().inauguration
        return inauguration - timedelta(days=1)

    def president(self) -> PlayerDTO | None:
        term = self.state.term
        if term is None or term.president_id is None:
            return None
        return self._people.get(term.president_id)

    def caretaker(self) -> Party | None:
        """O partido do computador que governa sem presidente jogador: eleito ou herdeiro de um impeachment sem vice."""
        term = self.state.term
        if term is None or term.president_id is not None:
            return None
        party = self.state.parties.get(term.party_id) if term.party_id else None
        return party if party is not None and party.is_computer else None

    def governs(self) -> bool:
        """Se alguém governa de fato: o presidente jogador ou o partido do computador que assumiu."""
        term = self.state.term
        if term is None:
            return False
        return term.president_id is not None or self.caretaker() is not None

    def proposer_party(self, measure: Measure) -> Party | None:
        """O partido de quem propôs: o do presidente jogador ou o do computador que governava."""
        if measure.proposer_id is not None:
            return self.state.party_of(measure.proposer_id)
        return self.state.parties.get(measure.party_id) if measure.party_id else None

    def proposer_name(self, measure: Measure) -> str | None:
        """Quem propôs, como aparece na fila: o apelido do jogador ou o candidato do computador."""
        if measure.proposer_id is not None:
            person = self._people.get(measure.proposer_id)
            return person.nickname if person else None
        party = self.proposer_party(measure)
        return (party.candidate_name or party.abbr) if party else None

    def ensure_can_trade(self, client_id: UUID) -> None:
        """A carteira do presidente fica congelada até o fim do mandato."""
        president = self.president()
        if president is None or president.client_id != client_id:
            return
        end = required(self.term_end())
        raise ConflictError(
            "Presidente não compra nem vende enquanto governa: sua carteira volta a "
            f"operar em {short_date(end + timedelta(days=1))}."
        )

    def approval(self, today: date) -> approval_rules.Approval | None:
        """A satisfação de hoje e o alvo de cada grupo; existe enquanto alguém governa de fato."""
        term = self.state.term
        if term is None or not self.governs():
            return None
        self.close_months(today)
        return approval_rules.assess(
            term,
            self.state.satisfaction,
            self.state.measures.values(),
            approval_rules.market_on(
                today,
                self._macro.latest(today).unemployment,
                self._linked.premium_on(today),
            ),
            today,
            self._minister_stakes(today),
        )

    def pending(self, player: PlayerDTO, today: date) -> list[PendingDTO]:
        """
        Risco de impeachment (só o presidente), acordo, votações sem orientação, contribuição
        não paga, convite de vice e campanha aberta sem filiação.
        """
        items: list[PendingDTO] = []
        if risk := self._impeachment_risk(player, today):
            items.append(risk)
        if proposal := self._deal_proposal(player):
            items.append(proposal)
        items.extend(self._federation_proposals(player, today))
        items.extend(self._deal_demands(player, today))
        items.extend(self._unguided_votes(player, today))
        if unpaid := self._unpaid_contribution(player, today):
            items.append(unpaid)
        if meeting := self._selic_meeting_pending(player, today):
            items.append(meeting)
        if not self._ticket_open(today):
            return items
        # Um convite por chapa; a chave leva o partido de quem convidou
        deadline = self.cycle().ticket_deadline
        for party in self.state.player_parties():
            if party.vice_id != player.id or party.vice_accepted:
                continue
            founder = self._people.get(party.founder_id) if party.founder_id else None
            inviter = founder.nickname if founder else party.name
            items.append(
                registry.pending(
                    PendingType.VICE_INVITE,
                    f"{inviter} quer você na chapa do {party.abbr} · responda até {deadline:%d/%m}",
                    ref=str(party.id),
                    title=f"Convite para vice de {inviter}",
                )
            )
        if self.state.party_of(player.id) is None and player.kind != PlayerKind.BOT:
            items.append(
                registry.pending(
                    PendingType.CAMPAIGN_OPEN,
                    f"As chapas fecham em {self.cycle().ticket_deadline:%d/%m}",
                )
            )
        return items

    def _federation_proposals(self, player: PlayerDTO, today: date) -> list[PendingDTO]:
        """As propostas de federação que esperam a resposta do fundador do partido convidado, uma pendência por proposta."""
        party = self.state.party_of(player.id)
        if party is None or party.founder_id != player.id:
            return []
        items = []
        for proposal in self.received_federations(party, today):
            sender = self._party(proposal.from_party_id)
            proposer = self._founder_of(sender)
            items.append(
                registry.pending(
                    PendingType.FEDERATION_PROPOSAL,
                    f"{proposer.nickname if proposer else sender.name} propõe federar o "
                    f"{sender.abbr} com o {party.abbr} · responda até {proposal.expires_on:%d/%m}",
                    ref=str(proposal.id),
                    title=f"Proposta de federação do {sender.abbr}",
                )
            )
        return items

    def _unpaid_contribution(self, player: PlayerDTO, today: date) -> PendingDTO | None:
        """A contribuição que a última cobrança da campanha não conseguiu tirar do caixa."""
        missed = self.state.unpaid.get(player.id)
        cycle = self.cycle()
        if missed is None or not cycle.campaign_start <= today < cycle.first_round:
            return None
        month, amount = missed
        return registry.pending(
            PendingType.UNPAID_CONTRIBUTION,
            f"Sua contribuição de {format_money(amount)} não foi paga em {MONTH_NAMES[month.month - 1]}, por falta de caixa",
        )

    def _selic_meeting_pending(
        self, player: PlayerDTO, today: date
    ) -> PendingDTO | None:
        """A reunião do Copom chegando sem a SELIC que o presidente quer."""
        president = self.president()
        if (
            president is None
            or president.id != player.id
            or not self.selic_by_government()
            or self.state.selic_plan is not None
        ):
            return None
        meeting = self.next_selic_meeting(today)
        if (meeting - today).days > SELIC_REMINDER_DAYS:
            return None
        return registry.pending(
            PendingType.SELIC_MEETING,
            f"O Copom se reúne em {meeting:%d/%m}: sem decisão, a Selic fica em "
            f"{rules.percent(self.selic_now(today))}",
        )

    def _deal_proposal(self, player: PlayerDTO) -> PendingDTO | None:
        """A proposta de acordo que espera a resposta do líder do partido."""
        deal = self.incoming_deal(player)
        if deal is None or deal.answer_by is None:
            return None
        president = self._people.get(deal.proposer_id)
        who = president.nickname if president else "O governo"
        offer = f" com o {deals.MINISTRY_NAMES[deal.ministry]}" if deal.ministry else ""
        return registry.pending(
            PendingType.DEAL_PROPOSAL,
            f"{who} propõe que o {deal.abbr} entre na base{offer} · responda até {deal.answer_by:%d/%m}",
        )

    def _deal_demands(self, player: PlayerDTO, today: date) -> list[PendingDTO]:
        """A cobrança de cada bancada da base, que o presidente aceita ou recusa até o prazo."""
        president = self.president()
        if president is None or president.id != player.id:
            return []
        return [
            registry.pending(
                PendingType.DEAL_DEMAND,
                f"O {deal.abbr} cobra {format_money(self.monthly(deal.demand_ratio, today))} por mês para seguir na base · responda até {deal.demand_by:%d/%m}",
                ref=f"deal-{deal.id}",
            )
            for deal in sorted(self.state.deals_in_force(today), key=lambda d: d.id)
            if deal.demand_ratio is not None and deal.demand_by is not None
        ]

    def _unguided_votes(self, player: PlayerDTO, today: date) -> list[PendingDTO]:
        """Uma pendência por votação aberta em que o líder ainda não orientou a bancada."""
        party = self.state.party_of(player.id)
        if party is None or party.founder_id != player.id:
            return []
        bloc = self.state.house_on(today).of_party(party.id)
        if bloc is None or bloc.seats == 0:
            return []
        if self.orienting_party(bloc, today) != party.id:
            return []
        items = []
        vote_day = congress.next_vote_date(today)
        for measure in self._queue():
            orientation, guided, _ = self.measure_orientations(measure, today)
            if not guided.get(bloc.key, False):
                items.append(
                    self._unguided_item(
                        rules.title(measure),
                        vote_day,
                        party,
                        orientation[bloc.key],
                        measure_ref(measure.id),
                    )
                )
        request = self.state.request
        if request is not None:
            orientation, guided, _ = self.impeachment_orientations(today)
            if not guided.get(bloc.key, False):
                items.append(
                    self._unguided_item(
                        "Pedido de impeachment",
                        request.vote_day,
                        party,
                        orientation[bloc.key],
                        IMPEACHMENT_REF,
                    )
                )
        return items

    def _unguided_item(
        self, title: str, vote_day: date, party: Party, standard: bool, ref: str
    ) -> PendingDTO:
        return registry.pending(
            PendingType.UNGUIDED_VOTE,
            f"{title} · a casa vota em {vote_day:%d/%m}. Sem você, o {party.abbr} "
            f"vota pelo padrão: {'Sim' if standard else 'Não'}.",
            ref=ref,
        )

    def _ticket_open(self, today: date) -> bool:
        """A campanha está aberta e as chapas ainda não fecharam."""
        cycle = self.cycle()
        return (
            self.state.runoff is None
            and self.state.pending_term is None
            and cycle.campaign_start <= today <= cycle.ticket_deadline
        )

    def _impeachment_risk(self, player: PlayerDTO, today: date) -> PendingDTO | None:
        term = self.state.term
        if term is None or term.president_id != player.id:
            return None
        current = required(self.approval(today))
        if approval_rules.in_grace(term, today.replace(day=1)):
            return None
        streak = self.state.low_streak
        if streak == 0 and current.value >= approval_rules.RISK_LIMIT:
            return None
        floor = approval_rules.FLOOR
        months = approval_rules.IMPEACHMENT_MONTHS
        detail = (
            f"Aprovação em {current.value}% e {streak} de {months} fechamentos abaixo de {floor}%"
            if streak
            else f"Aprovação em {current.value}%; {months} fechamentos abaixo de {floor}% abrem o pedido de impeachment"
        )
        return registry.pending(PendingType.IMPEACHMENT_RISK, detail)

    def sector_boost_on(self, sector: str, segment: str, day: date) -> float:
        """
        A alta do preço das ações do (setor, segmento) em `day`: desconto de IR (isenção
        ou alíquota abaixo da geral), obra e emendas com endereço somadas, com o teto do
        conjunto. As emendas contam enquanto o acordo cobria o dia, então o histórico dos
        preços não muda quando o acordo acaba.
        """
        return sector_boost.combined(
            sector_boost.exemption_boost(
                self._timeline.benefit_since(sector, segment, day),
                day,
                float(self.policy(day).sector_discount(sector, segment)),
            ),
            sector_boost.works_boost(
                self._spending.works_since(sector, segment, day), day
            ),
            sector_boost.amendment_boost(
                list(self.state.deals.values()), sector, segment, day
            ),
            self._economy.intensity,
        )

    def sector_names(self) -> list[str]:
        """Os setores da bolsa em ordem alfabética, os endereços possíveis de obra e de emenda."""
        return sorted({c.sector for c in self._engine.classification.values()})

    def computer_sector(self, abbr: str) -> str | None:
        """O setor para onde o partido do computador leva a emenda."""
        return sector_boost.computer_sector(abbr, self.sector_names())

    def tickers(self, measure: Measure) -> list[str]:
        """Os ativos que a medida com endereço (de setor ou obra) atinge."""
        if measure.sector is None:
            return []
        return sorted(
            ticker
            for ticker, located in self._engine.classification.items()
            if located.sector == measure.sector
            and measure.segment in (None, located.segment)
        )

    # Calendário

    @property
    def seed(self) -> int:
        """A semente da partida: sorteia o voto do Congresso e o erro das pesquisas."""
        return self._seed

    def cycle(self, index: int | None = None) -> ElectionCycle:
        """A eleição em curso (ou a de índice `index`)."""
        return election_cycle(
            self._first_election,
            self.state.cycle if index is None else index,
            self._settings.start_date,
        )

    def on_tick(
        self, players: list[PlayerDTO], today: date, month_changed: bool
    ) -> PauseReason | None:
        """
        Roda o calendário do dia: apuração do dia de votação anterior, posse, contribuição
        do mês, fechamento do mês do governo e apuração. Devolve o motivo da pausa quando o
        dia trouxe a abertura da campanha, um resultado de turno ou um impeachment, que
        pausam a partida para todos.
        """
        self._ticking = True
        try:
            return self._run_tick(players, today, month_changed)
        finally:
            self._ticking = False

    def _run_tick(
        self, players: list[PlayerDTO], today: date, month_changed: bool
    ) -> PauseReason | None:
        people = {player.id: player for player in players}
        self._people = people
        # O apoio de campanha chega ao dia de hoje com a queda do tempo aplicada
        self.state.advance(today)
        if month_changed:
            self._record_budget_month(today)
        previous, self._previous_day = self._previous_day, today
        # A casa apura no fim do dia de votação: o primeiro tick depois dele conta os votos,
        # datados nesse dia, com as orientações que o líder deu até a meia-noite.
        if self._count_votes(previous or today - timedelta(days=1)):
            return PauseReason.IMPEACHMENT
        self._settle_term_end(today)
        pending = self.state.pending_term
        if pending is not None and today >= pending.start:
            self._start_term(today, people, pending)

        cycle = self.cycle()
        self._weigh_promises(cycle, today)
        campaign_opened = self._announce_calendar(cycle, previous, today)
        self._announce_in_force(previous, today)
        self._announce_state_orders(previous, today)
        self._put_state_measures_in_force(today)
        self._release_state_companies(today)
        self._resolve_deals(today)
        self._announce_deals_ended(previous, today)
        self._resolve_federations(today)
        if (
            month_changed
            and self.state.runoff is None
            and cycle.campaign_start <= today < cycle.first_round
        ):
            self._collect(people, today)

        self._hold_selic_meeting(today)
        self._close_month(today)
        self._propose_as_caretaker(today)

        if self.state.runoff is not None:
            if today >= cycle.runoff:
                self._hold_runoff(cycle, today)
                return PauseReason.RUNOFF_RESULT
            self._run_between_rounds(cycle, today)
        elif today >= cycle.first_round:
            self._hold_first_round(cycle, today)
            return PauseReason.FIRST_ROUND_RESULT
        return PauseReason.CAMPAIGN_OPENED if campaign_opened else None

    def _announce_calendar(
        self, cycle: ElectionCycle, previous: date | None, today: date
    ) -> bool:
        """
        Avisa a sala dos marcos do calendário: a abertura da campanha (que pausa a partida),
        os lembretes das chapas e da véspera do 1º turno e a página que renova quando as
        chapas fecham. No 1º dia de uma partida nova, os partidos preparados no lobby nascem.
        Devolve se a campanha abriu hoje.
        """
        if previous is None:
            # Numa partida nova o primeiro dia simulado é o primeiro dia útil da data inicial,
            # e a campanha que já abre nele também é anunciada; numa retomada não há o que anunciar
            first_day = next_business_day(self._settings.start_date - timedelta(days=1))
            if today != first_day:
                return False
            previous = self._settings.start_date - timedelta(days=1)
            self._apply_prepared_parties(today)

        if previous < cycle.campaign_start <= today:
            self._notice(
                GovernmentNoticeKind.CAMPAIGN_OPENED,
                ticket_deadline=cycle.ticket_deadline,
                first_round=cycle.first_round,
            )
            self._on_news(
                today,
                headlines.campaign_opened(
                    cycle.first_round,
                    cycle.ticket_deadline,
                    seed=self._headline_seed(today, cycle.first_round),
                ),
            )
            self._apply_prepared_tickets(today)
            return True
        if previous < cycle.ticket_deadline + timedelta(days=1) <= today:
            self._notice(GovernmentNoticeKind.UPDATED)
            self._on_news(
                today,
                headlines.tickets_closed(
                    self._tickets(),
                    (cycle.first_round - today).days,
                    seed=self._headline_seed(today, cycle.first_round),
                ),
            )
        if previous < cycle.ticket_reminder <= today:
            self._on_news(
                today,
                headlines.tickets_closing(
                    cycle.ticket_deadline,
                    seed=self._headline_seed(today, cycle.first_round),
                ),
            )
            self._notice(
                GovernmentNoticeKind.TICKETS_CLOSING,
                ticket_deadline=cycle.ticket_deadline,
                first_round=cycle.first_round,
            )
        if previous < cycle.eve <= today:
            self._on_news(
                today,
                headlines.election_eve(
                    cycle.first_round,
                    seed=self._headline_seed(today, cycle.first_round),
                ),
            )
            self._notice(
                GovernmentNoticeKind.ELECTION_EVE,
                ticket_deadline=cycle.ticket_deadline,
                first_round=cycle.first_round,
            )
        return False

    def _prepared(self) -> list[Prepared]:
        """O que os jogadores presentes prepararam no lobby; quem não está na partida fica de fora."""
        prepared = (Prepared.from_payload(d) for d in self.state.preparations)
        return [p for p in prepared if p.player_id in self._people]

    def _attempt(self, action: Callable[[], None]) -> None:
        """Um pedido da preparação que a regra de hoje recusa é descartado sem travar o resto."""
        try:
            action()
        except (
            ConflictError,
            ForbiddenError,
            NotFoundError,
            UnprocessableEntityError,
        ) as error:
            logger.info("Preparação do lobby descartada: %s", error)

    def _apply_prepared_parties(self, today: date) -> None:
        """No 1º dia da partida, os partidos preparados nascem: fundações e depois filiações."""
        present = self._prepared()
        for item in (p for p in present if p.found is not None):
            identity = required(item.found)
            self._attempt(
                lambda item=item, identity=identity: self.found_party(
                    self._people[item.player_id],
                    today,
                    name=identity.name,
                    abbr=identity.abbr,
                    color=identity.color,
                    flags=list(identity.flags),
                    contribution=item.contribution,
                )
            )
        for item in (p for p in present if p.join_id is not None):
            founded = self.state.party_of(required(item.join_id))
            if founded is not None:
                self._attempt(
                    lambda item=item, founded=founded: self.join_party(
                        self._people[item.player_id],
                        today,
                        founded.id,
                        item.contribution,
                    )
                )
        self._apply_prepared_federations(today, present)

    def _apply_prepared_federations(self, today: date, present: list[Prepared]) -> None:
        """A federação combinada no lobby nasce já no 1º dia: o fundador propõe e o parceiro aceita."""
        for item in (p for p in present if p.federation_accepted):
            self._apply_prepared_federation(item, today)

    def _apply_prepared_federation(self, item: Prepared, today: date) -> None:
        proposer = self._people.get(item.player_id)
        partner = self._people.get(item.federation_partner_id or 0)
        partner_party = self.state.party_of(item.federation_partner_id or 0)
        nominee = self._people.get(item.federation_candidate_id or item.player_id)
        nominee_party = self.state.party_of(nominee.id) if nominee else None
        if (
            proposer is None
            or partner is None
            or partner_party is None
            or nominee is None
            or nominee_party is None
        ):
            return
        self._attempt(
            lambda: self.propose_federation(
                proposer,
                today,
                partner_party.id,
                item.federation_name or "",
                nominee_party.id,
                nominee.nickname,
                list(self._people.values()),
            )
        )
        proposer_party = self.state.party_of(proposer.id)
        sent = (
            self.state.sent_proposal_of(proposer_party.id, today)
            if proposer_party is not None
            else None
        )
        if sent is not None:
            self._attempt(lambda: self.answer_federation(partner, today, True, sent.id))

    def _apply_prepared_tickets(self, today: date) -> None:
        """
        Na abertura da campanha, cada fundador inscreve a chapa que preparou no lobby e envia
        o convite ao vice; o vice que já aceitou na sala fica aceito. Depois disso a preparação se encerra.
        """
        if not self.state.preparations:
            return
        present = self._prepared()
        players = list(self._people.values())
        for item in (p for p in present if p.found is not None):
            founder = self._people[item.player_id]
            candidate = self._people.get(item.candidate_id or item.player_id)
            vice = self._people.get(item.vice_id) if item.vice_id else None
            if candidate is None:
                continue
            self._attempt(
                lambda founder=founder, candidate=candidate: self.set_ticket(
                    founder, today, candidate.nickname, players
                )
            )
            if vice is None:
                continue
            self._attempt(
                lambda founder=founder, vice=vice: self.invite_vice(
                    founder, today, vice.nickname, players
                )
            )
            party = self.state.party_of(founder.id)
            if item.vice_accepted and party is not None:
                self._attempt(
                    lambda vice=vice, party=party: self.answer_vice(
                        vice, today, True, party.id
                    )
                )
        self._emit(GovernmentEventType.PARTIES_PREPARED, today, players=[])

    # Ações dos jogadores

    def found_party(
        self,
        player: PlayerDTO,
        today: date,
        *,
        name: str,
        abbr: str,
        color: str,
        flags: list[VoterValue],
        contribution: Decimal,
        congress: Decimal = Decimal(0),
    ) -> None:
        self._ensure_person(player)
        self._ensure_membership_open()
        self._ensure_without_party(player)
        self._ensure_valid_flags(flags)
        self._ensure_contribution(contribution, congress)
        if not PARTY_ABBR_PATTERN.match(abbr):
            raise UnprocessableEntityError(PARTY_ABBR_MESSAGE)
        parties = self.state.parties.values()
        if abbr in house.COMPUTER_KEYS or any(p.abbr == abbr for p in parties):
            raise ConflictError(f"Já existe um partido com a sigla {abbr}.")
        if any(p.name.casefold() == name.casefold() for p in parties):
            raise ConflictError("Já existe um partido com esse nome.")
        if any(p.color and p.color.lower() == color.lower() for p in parties):
            raise ConflictError("Essa cor já é de outro partido.")
        self._emit(
            GovernmentEventType.PARTY_FOUNDED,
            today,
            party_id=self.state.next_party_id,
            name=name,
            abbr=abbr,
            color=color.lower(),
            flags=[v.value for v in flags],
            founder_id=player.id,
            contribution=str(contribution),
            congress=str(congress),
        )
        self._ensure_computers(today)
        self._notice(GovernmentNoticeKind.PARTY_FOUNDED, player, party_abbr=abbr)
        self._on_news(
            today,
            headlines.party_founded(
                player.nickname, abbr, name, seed=self._headline_seed(today, abbr)
            ),
        )

    def _ensure_valid_flags(self, flags: list[VoterValue]) -> None:
        if not voters.is_valid_flags(flags):
            raise UnprocessableEntityError(
                "Escolha 3 bandeiras diferentes; Mercado livre e Justiça social não "
                "andam juntas."
            )

    def join_party(
        self,
        player: PlayerDTO,
        today: date,
        party_id: int,
        contribution: Decimal,
        congress: Decimal = Decimal(0),
        joined_on: date | None = None,
    ) -> None:
        """Filia o jogador; `joined_on` é o dia que a filiação conta para o prazo da eleição (hoje, quando omitido)."""
        self._ensure_person(player)
        self._ensure_membership_open()
        self._ensure_without_party(player)
        self._ensure_contribution(contribution, congress)
        party = self._party(party_id)
        if party.is_computer:
            raise ConflictError("O partido do computador não aceita filiados.")
        self._emit(
            GovernmentEventType.PARTY_JOINED,
            joined_on or today,
            party_id=party.id,
            player_id=player.id,
            contribution=str(contribution),
            congress=str(congress),
        )
        self._ensure_computers(today)
        self._notice(GovernmentNoticeKind.UPDATED, player, party_abbr=party.abbr)

    def leave_party(self, player: PlayerDTO, today: date) -> None:
        self._ensure_membership_open()
        party = self._my_party(player)
        self._emit(GovernmentEventType.PARTY_LEFT, today, player_id=player.id)
        self._ensure_computers(today)
        self._notice(GovernmentNoticeKind.UPDATED, player, party_abbr=party.abbr)

    def set_contribution(
        self,
        player: PlayerDTO,
        today: date,
        contribution: Decimal,
        congress: Decimal = Decimal(0),
    ) -> None:
        self._ensure_membership_open()
        self._ensure_contribution(contribution, congress)
        party = self._my_party(player)
        self._emit(
            GovernmentEventType.CONTRIBUTION_SET,
            today,
            player_id=player.id,
            contribution=str(contribution),
            congress=str(congress),
        )
        self._notice(GovernmentNoticeKind.UPDATED, player, party_abbr=party.abbr)

    def _ensure_contribution(self, contribution: Decimal, congress: Decimal) -> None:
        if not 0 <= congress <= contribution:
            raise UnprocessableEntityError(
                "A parte do Congresso fica entre zero e a contribuição inteira."
            )

    # Congresso: a orientação do líder

    def guide(
        self,
        player: PlayerDTO,
        today: date,
        measure_id: int | None,
        yes: bool,
        breaks_deal: bool = False,
    ) -> None:
        """
        O líder orienta a bancada numa votação aberta, até o fim do dia da votação; sem `measure_id`, é o
        pedido de impeachment. Orientar Não numa medida com o acordo em vigor rompe o
        acordo, e o líder confirma isso com `breaks_deal`.
        """
        party = self._leader_party(player)
        self._ensure_orients(party, today)
        bloc = self.state.house_on(today).of_party(party.id)
        if bloc is None or bloc.seats == 0:
            raise ConflictError("O partido não tem bancada na casa.")
        if measure_id is None:
            request = self.state.request
            if request is None:
                raise ConflictError("Não há pedido de impeachment aberto.")
            vote_day = request.vote_day
        else:
            measure = self._measure(measure_id)
            if measure.status is not MeasureStatus.QUEUED:
                raise ConflictError("A medida já foi votada ou retirada.")
            vote_day = congress.next_vote_date(today)
        if today > vote_day:
            raise ConflictError(
                "A casa já votou: a orientação fechou no dia da votação."
            )
        deal = self.state.deal_of(bloc.key, today)
        if deal is not None and measure_id is not None and not yes:
            if not breaks_deal:
                raise ConflictError(
                    f"Orientar Não rompe o acordo do {party.abbr} com o governo: confirme para romper."
                )
            self._break(deal, today, DealBreaker.ALLY, player, oriented_no=True)
        self._emit(
            GovernmentEventType.BLOC_GUIDED,
            today,
            ref=measure_ref(measure_id),
            party_id=party.id,
            yes=yes,
            player_id=player.id,
        )
        self._notice(GovernmentNoticeKind.UPDATED, player, party_abbr=party.abbr)

    def request_impeachment(self, player: PlayerDTO, today: date) -> None:
        """O líder de um partido com bancada abre o pedido de impeachment; a casa vota no dia de votação do mês seguinte."""
        party = self._my_party(player)
        if party.founder_id != player.id:
            raise ForbiddenError("Só o líder do partido pede o impeachment.")
        reason = self.impeachment_block(party, today)
        if reason is not None:
            raise ConflictError(reason)
        self._request_impeachment(today, party)

    # Console do modo debug: cada ação segue o caminho do jogo e grava o evento dele

    def join_for_next_election(self, player: PlayerDTO, today: date, abbr: str) -> None:
        """Filia o jogador ao partido da sigla com a filiação já valendo para a eleição em curso: conta como feita no último dia do prazo."""
        party = next((p for p in self.state.parties.values() if p.abbr == abbr), None)
        if party is None:
            raise NotFoundError(f"Não existe partido com a sigla {abbr}.")
        deadline = self.cycle().affiliation_deadline
        self.join_party(
            player, today, party.id, Decimal(0), joined_on=min(today, deadline)
        )

    def assume_presidency(self, player: PlayerDTO, today: date) -> None:
        """
        O jogador assume hoje pelo partido dele, com os efeitos de uma troca de mandato, e
        governa até a próxima posse do calendário.
        """
        party = self.state.party_of(player.id)
        if party is None:
            raise ConflictError(
                f"{player.nickname} não está em um partido: filie-se com join_party antes."
            )
        president = self.president()
        if president is not None and president.id == player.id:
            raise ConflictError(f"{player.nickname} já é o presidente.")
        pending = self.state.pending_term
        if pending is not None:
            raise ConflictError(
                f"O sucessor eleito toma posse em {pending.start:%d/%m/%Y}: a "
                "presidência só muda depois dela."
            )
        self._people[player.id] = player
        incoming = Term(
            party_id=party.id,
            president_id=player.id,
            vice_id=None,
            start=today,
            consecutive=1,
        )
        self._start_term(today, self._people, incoming)

    def open_impeachment(self, today: date) -> None:
        """Abre o pedido de impeachment como no 6º fechamento abaixo do piso; a casa vota no dia de votação do mês seguinte."""
        term = self.state.term
        if term is None or term.president_id is None:
            raise ConflictError(
                "Não há presidente jogador em exercício para sofrer o impeachment."
            )
        if self.state.request is not None:
            raise ConflictError("Já há um pedido de impeachment aberto.")
        self._request_impeachment(today)

    def force_selic(self, today: date, selic: Decimal) -> None:
        """
        Grava uma decisão do Copom valendo a partir de amanhã, com a credibilidade de
        hoje. O calendário das reuniões segue o mesmo: a decisão conta como tomada na
        reunião anterior à próxima, e a regra normal decide de novo nela.
        """
        if self._settings.selic_control is not SelicControl.GOVERNMENT:
            raise ConflictError(
                "Nesta partida a Selic é do Banco Central autônomo: o Copom do "
                "governo não decide."
            )
        if selic != to_step(selic):
            raise UnprocessableEntityError(SELIC_STEP_MESSAGE)
        floor = self.selic_floor(today)
        if selic < floor:
            raise UnprocessableEntityError(
                f"A Selic não desce de {rules.percent(floor)} hoje."
            )
        tomorrow = today + timedelta(days=1)
        upcoming = next_meeting(tomorrow)
        held = max(
            day
            for year in (upcoming.year - 1, upcoming.year)
            for day in meeting_days(year)
            if day < upcoming
        )
        marked = self.state.selic_plan
        self._emit(
            GovernmentEventType.SELIC_DECIDED,
            today,
            selic=str(selic),
            previous=str(self.selic_now(today)),
            credibility=str(self.state.selic_board.credibility_on(tomorrow)),
            meeting=held.isoformat(),
        )
        # A SELIC que o presidente marcou para a próxima reunião continua marcada
        if marked is not None:
            self._emit(GovernmentEventType.SELIC_SET, today, selic=str(marked))
        self._linked.layer.refresh_from(tomorrow)
        self._notice(GovernmentNoticeKind.UPDATED)

    def impeachment_block(self, party: Party, today: date) -> str | None:
        """Por que o partido não pode pedir o impeachment hoje; nulo quando pode."""
        term = self.state.term
        if term is None or term.president_id is None:
            return "Só o governo de um presidente jogador sofre pedido de impeachment."
        # A aprovação de hoje fecha os meses vencidos, que podem abrir o pedido do piso
        current = required(self.approval(today))
        if self.state.request is not None:
            return "Já há um pedido de impeachment aberto."
        if term.party_id == party.id:
            return "O partido do presidente não pede o impeachment do próprio governo."
        if party.id in self.state.requesters:
            return f"O {party.abbr} já pediu o impeachment neste mandato."
        if approval_rules.in_grace(term, today.replace(day=1)):
            return f"O piso de aprovação só vale a partir do {approval_rules.GRACE_MONTHS + 1}º mês de mandato."
        if current.value >= approval_rules.FLOOR:
            return (
                f"A aprovação está em {current.value}%: o pedido só abre "
                f"abaixo de {approval_rules.FLOOR}%."
            )
        bloc = self.state.house_on(today).of_party(party.id)
        if bloc is None or bloc.seats == 0:
            return "O partido não tem bancada na casa."
        return None

    def set_guidance_rule(
        self, player: PlayerDTO, today: date, value: VoterValue, yes: bool
    ) -> None:
        """O líder troca a orientação padrão do partido para um valor."""
        party = self._leader_party(player)
        self._ensure_orients(party, today)
        self._emit(
            GovernmentEventType.GUIDANCE_RULE_SET,
            today,
            party_id=party.id,
            value=value.value,
            yes=yes,
            player_id=player.id,
        )
        self._notice(GovernmentNoticeKind.UPDATED, player, party_abbr=party.abbr)

    def _ensure_orients(self, party: Party, today: date) -> None:
        """Na federação com Congresso em exercício a orientação é de um partido só; o outro segue."""
        federation = self.state.congress_federation(party.id, today)
        if federation is None:
            return
        bloc = self.state.house_on(today).of_party(party.id)
        lead = self.orienting_party(bloc, today) if bloc else None
        if lead is not None and lead != party.id:
            raise ForbiddenError(
                f"A orientação da federação é do {self._party(lead).abbr}."
            )

    def _leader_party(self, player: PlayerDTO) -> Party:
        party = self._my_party(player)
        if party.founder_id != player.id:
            raise ForbiddenError("Só o líder do partido orienta a bancada.")
        return party

    def effects_of(self, measure: Measure) -> dict[VoterValue, Decimal]:
        """O que a medida avança (+) ou recua (-) nos valores; a de gasto e a de estatal não mexem neles."""
        if measure.kind.is_spending or measure.kind.is_state_measure:
            return {}
        return voters.measure_effects(measure.kind, measure.value, measure.before)

    def orienting_party(self, bloc: house.Bloc, day: date) -> int | None:
        """O partido que orienta a bancada: o dela, ou o da federação com mais cadeiras (o proponente em empate)."""
        if bloc.party_id is None:
            return None
        federation = self.state.congress_federation(bloc.party_id, day)
        if federation is None:
            return bloc.party_id
        seats = {
            b.party_id: b.seats
            for b in self.state.house_on(day).blocs
            if b.party_id is not None
        }
        return federations.orientation_party(federation.parties, seats)

    def bloc_orientation(
        self,
        bloc: house.Bloc,
        ref: str,
        default: Callable[[dict[VoterValue, bool]], bool],
        day: date,
    ) -> tuple[bool, bool]:
        """A orientação da bancada numa votação e se o líder a deu; sem ela vale a regra padrão de quem orienta."""
        lead = self.orienting_party(bloc, day)
        chosen = self.state.orientations.get(ref, {}).get(lead) if lead else None
        if chosen is not None:
            return chosen, True
        return default(self._bloc_rules(bloc, lead)), False

    def _bloc_rules(self, bloc: house.Bloc, lead: int | None) -> dict[VoterValue, bool]:
        """A regra de orientação da bancada: a de quem orienta (jogador ou computador) ou, sem partido, Não em tudo."""
        party = self.state.parties.get(lead) if lead else None
        if party is not None:
            return party.rules
        flags = COMPUTER_FLAGS.get(bloc.abbr) if bloc.is_computer else None
        return house.flag_rules(flags)

    def measure_orientations(
        self, measure: Measure, day: date
    ) -> tuple[dict[int, bool], dict[int, bool], dict[int, Decimal]]:
        """Por bancada da casa em exercício: a orientação, se o líder já decidiu e o que os eleitores querem."""
        effects = self.effects_of(measure)
        by_group = house.reactions(effects)
        proposer = self.proposer_party(measure)
        orientations, guided, wanted = {}, {}, {}
        for bloc in self.state.house_on(day).seated:
            # A bancada com acordo em vigor orienta Sim em tudo o que o governo propõe
            if self.state.deal_of(bloc.key, day) is not None:
                orientations[bloc.key], guided[bloc.key] = True, True
                wanted[bloc.key] = house.wants(bloc.mix, by_group)
                continue
            # A bancada do partido que propôs a medida vota Sim sem orientação
            lead = self.orienting_party(bloc, day)
            own = proposer is not None and proposer.id in (bloc.party_id, lead)
            orientations[bloc.key], chosen = self.bloc_orientation(
                bloc,
                measure_ref(measure.id),
                lambda rules, effects=effects, own=own: (
                    own or house.default_orientation(rules, effects)
                ),
                day,
            )
            # Propor já vale como o Sim de quem orienta, quando é o próprio partido proponente
            proposed = (
                measure.proposer_id is not None
                and proposer is not None
                and lead == proposer.id
            )
            guided[bloc.key] = chosen or proposed
            wanted[bloc.key] = house.wants(bloc.mix, by_group)
        return orientations, guided, wanted

    def impeachment_orientations(
        self, day: date
    ) -> tuple[dict[int, bool], dict[int, bool], dict[int, Decimal]]:
        """O mesmo para o pedido de impeachment: pelos eleitores, e a bancada do presidente vota Não."""
        term = self.state.term
        by_group = house.impeachment_reactions(self.state.satisfaction)
        orientations, guided, wanted = {}, {}, {}
        for bloc in self.state.house_on(day).seated:
            mood = house.mood(bloc.mix, self.state.satisfaction)
            lead = self.orienting_party(bloc, day)
            governing = term is not None and term.party_id in (bloc.party_id, lead)
            orientations[bloc.key], guided[bloc.key] = self.bloc_orientation(
                bloc,
                IMPEACHMENT_REF,
                lambda _rules, mood=mood, governing=governing: (
                    not governing and house.impeachment_orientation(mood)
                ),
                day,
            )
            wanted[bloc.key] = house.wants(bloc.mix, by_group)
        return orientations, guided, wanted

    # Acordos de apoio por emenda

    def governing_bloc(self, day: date) -> house.Bloc | None:
        term = self.state.term
        if term is None or term.party_id is None:
            return None
        return self.state.house_on(day).of_party(term.party_id)

    def party_abbrs(self) -> frozenset[str]:
        """As siglas dos partidos da partida: os do computador e os fundados por jogadores."""
        return frozenset(
            {*house.COMPUTER_KEYS, *(p.abbr for p in self.state.player_parties())}
        )

    def joinable_abbrs(self) -> list[str]:
        """As siglas dos partidos fundados por jogadores, os únicos que aceitam filiado."""
        return sorted(p.abbr for p in self.state.player_parties())

    def is_aligned(self, abbr: str, day: date) -> bool:
        """O partido da sigla governa ou tem acordo de apoio em vigor no dia; a posse do dia só vale a partir do seguinte."""
        return self.state.is_aligned(abbr, day)

    def base_seats(self, day: date) -> int:
        """As cadeiras da base: a bancada do governo mais as dos acordos em vigor."""
        current = self.state.house_on(day)
        own = self.governing_bloc(day)
        seats = own.seats if own is not None else 0
        for deal in self.state.deals_in_force(day):
            bloc = current.bloc(deal.bloc_key)
            seats += bloc.seats if bloc is not None else 0
        return seats

    def amendment_lines(self, day: date) -> list[tuple[str, Decimal]]:
        """As emendas que o último fechamento de mês contou, por partido (fração do PIB por ano)."""
        month = self._budget.latest(day)
        eve = month.month_end - timedelta(days=1)
        return [
            (d.abbr, d.ratio)
            for d in sorted(self.state.deals.values(), key=lambda d: d.id)
            if d.covers(eve)
        ]

    def monthly(self, ratio: Decimal, day: date) -> Decimal:
        """Uma fração do PIB por ano, no mês, em reais."""
        return self._budget.latest(day).monthly(ratio)

    def ally_leader(self, deal: deals.Deal) -> PlayerDTO | None:
        party = self.state.parties.get(deal.party_id) if deal.party_id else None
        if party is None or party.founder_id is None:
            return None
        return self._people.get(party.founder_id)

    def incoming_deal(self, player: PlayerDTO) -> deals.Deal | None:
        """A proposta que espera a resposta do partido de quem é líder."""
        party = self.state.party_of(player.id)
        if party is None or party.founder_id != player.id:
            return None
        return next(
            (
                d
                for d in self.state.deals.values()
                if d.party_id == party.id and d.status is DealStatus.PENDING
            ),
            None,
        )

    def deal_blocker(
        self, bloc: house.Bloc, today: date
    ) -> tuple[str, date | None] | None:
        """Por que ainda não dá para propor à bancada: a razão e, quando é espera, o dia em que abre."""
        if self.state.request is not None:
            return (
                "O impeachment está em votação: nenhum acordo novo até o resultado.",
                None,
            )
        if self.state.pending_deal_of(bloc.key) is not None:
            return (f"A proposta ao {bloc.abbr} espera a resposta.", None)
        active = self.state.deal_of(bloc.key, today)
        if active is not None and active.end is not None:
            return (
                f"O {bloc.abbr} já está na base até {short_date(active.end)}.",
                None,
            )
        refused = self.state.last_refusal(bloc.key)
        if refused is not None and (retry := deals.retry_from(refused)) > today:
            return (
                f"O {bloc.abbr} recusou: nova proposta a partir de {short_date(retry)}.",
                retry,
            )
        return None

    def deal_price(self, abbr: str, seats: int, today: date) -> Decimal:
        """O preço da bancada hoje: com o governo fraco, a proposta já vem com os 50% da cobrança."""
        ratio = deals.price(abbr, seats)
        current = self.approval(today)
        if current is not None and deals.is_weak(
            current.value, approval_rules.RISK_LIMIT
        ):
            return deals.demanded(ratio)
        return ratio

    def deal_odds(
        self, abbr: str, party_id: int | None
    ) -> tuple[bool | None, int | None]:
        """Se o partido do computador aceita o governo de hoje e quantas bandeiras eles dividem; nulo no partido de jogador."""
        ally = self.state.parties.get(party_id) if party_id else None
        if ally is not None and not ally.is_computer:
            return None, None
        term = self.state.term
        government = (
            self.state.parties.get(term.party_id) if term and term.party_id else None
        )
        government_flags = government.flags if government else None
        flags = ally.flags if ally else COMPUTER_FLAGS.get(abbr)
        shared = voters.shared_flags(flags, government_flags)
        return deals.computer_accepts(abbr, flags, government_flags), shared

    def propose_deal(
        self,
        player: PlayerDTO,
        today: date,
        bloc_key: int,
        ministry: Ministry | None = None,
    ) -> None:
        """O presidente propõe à bancada entrar na base até o fim do mandato, pelo preço do dia, com ou sem uma pasta."""
        self._ensure_president(player)
        term = required(self.state.term)
        bloc = self.state.house_on(today).bloc(bloc_key)
        if bloc is None or bloc.seats == 0:
            raise NotFoundError("Esse partido não tem bancada na casa.")
        if bloc.party_id is not None and bloc.party_id == term.party_id:
            raise ConflictError("O partido do governo já é a base.")
        party = self.state.parties.get(bloc.party_id) if bloc.party_id else None
        if not bloc.is_computer and party is None:
            raise ConflictError(f"O {bloc.abbr} não existe mais.")
        if blocker := self.deal_blocker(bloc, today):
            raise ConflictError(blocker[0])
        human = party is not None and not party.is_computer
        if ministry is not None:
            if not human:
                raise UnprocessableEntityError("Só partido de jogador leva ministério.")
            if blocker := self.ministry_blocker(ministry, today):
                raise ConflictError(blocker)
        deal_id = self.state.next_deal_id
        self._emit(
            GovernmentEventType.DEAL_PROPOSED,
            today,
            deal_id=deal_id,
            ministry=ministry.value if ministry else None,
            bloc_key=bloc.key,
            party_id=bloc.party_id,
            abbr=bloc.abbr,
            seats=bloc.seats,
            ratio=str(self.deal_price(bloc.abbr, bloc.seats, today)),
            proposer_id=player.id,
            answer_by=(
                (today + timedelta(days=deals.ANSWER_DAYS)).isoformat()
                if human
                else None
            ),
        )
        deal = self.state.deals[deal_id]
        self._notice(
            GovernmentNoticeKind.DEAL_PROPOSED,
            player,
            target=self.ally_leader(deal) if human else None,
            party_abbr=bloc.abbr,
            amount=self.monthly(deal.ratio, today),
            effective=deal.answer_by,
            ministry=deal.ministry,
        )

    def withdraw_deal(self, player: PlayerDTO, today: date, deal_id: int) -> None:
        """O presidente cancela a proposta antes da resposta."""
        self._ensure_president(player)
        deal = self.state.deals.get(deal_id)
        if deal is None or deal.status is not DealStatus.PENDING:
            raise ConflictError("Essa proposta não espera mais resposta.")
        self._emit(GovernmentEventType.DEAL_WITHDRAWN, today, deal_id=deal.id)
        self._notice(GovernmentNoticeKind.UPDATED, player, party_abbr=deal.abbr)

    def answer_deal(
        self,
        player: PlayerDTO,
        today: date,
        accept: bool,
        sector: str | None = None,
        segment: str | None = None,
    ) -> None:
        """O líder do partido aceita (podendo endereçar a emenda a um setor) ou recusa a proposta; recusar não custa nada."""
        deal = self.incoming_deal(player)
        if deal is None:
            raise NotFoundError("Você não tem proposta de acordo para responder.")
        if deal.answer_by is not None and today > deal.answer_by:
            raise ConflictError("O prazo para responder já passou.")
        if sector is not None or segment is not None:
            if not accept:
                raise UnprocessableEntityError("A recusa não leva endereço de emenda.")
            self._ensure_located(sector, segment)
        self._answer(deal, today, accept, player, sector, segment)

    def _answer(
        self,
        deal: deals.Deal,
        today: date,
        accept: bool,
        player: PlayerDTO | None,
        sector: str | None = None,
        segment: str | None = None,
    ) -> None:
        end = required(self.term_end())
        before = self.base_seats(today)
        self._emit(
            GovernmentEventType.DEAL_ANSWERED,
            today,
            deal_id=deal.id,
            accepted=accept,
            by=player.id if player else None,
            end=end.isoformat() if accept else None,
            sector=sector,
            segment=segment,
        )
        self._notice(
            GovernmentNoticeKind.DEAL_ANSWERED,
            player,
            target=self._people.get(deal.proposer_id),
            party_abbr=deal.abbr,
            accepted=accept,
            amount=self.monthly(deal.ratio, today),
            effective=end if accept else deals.retry_from(today),
            ministry=deal.ministry,
            seats_before=before,
            seats_after=self.base_seats(today),
        )
        if accept:
            self._announce_deal_made(deal, today, end)

    def answer_demand(
        self, player: PlayerDTO, today: date, deal_id: int, accept: bool
    ) -> None:
        """O presidente aceita a cobrança (o acordo segue até o fim do mandato, no preço novo) ou recusa (a bancada sai da base)."""
        self._ensure_president(player)
        deal = self.state.deals.get(deal_id)
        if (
            deal is None
            or not deal.in_force(today)
            or deal.demand_ratio is None
            or deal.demand_by is None
        ):
            raise ConflictError("Essa bancada não está cobrando nada agora.")
        if today > deal.demand_by:
            raise ConflictError("O prazo para responder já passou.")
        if accept:
            self._renew_at_demand(deal, today, player, deal.demand_ratio)
        else:
            self._leave_by_approval(deal, today)

    def _renew_at_demand(
        self, deal: deals.Deal, today: date, player: PlayerDTO, ratio: Decimal
    ) -> None:
        """O acordo com o preço novo substitui o anterior da bancada e vale até o mesmo fim de mandato."""
        party = self.state.parties.get(deal.party_id) if deal.party_id else None
        human = party is not None and not party.is_computer
        deal_id = self.state.next_deal_id
        self._emit(
            GovernmentEventType.DEAL_PROPOSED,
            today,
            deal_id=deal_id,
            bloc_key=deal.bloc_key,
            party_id=deal.party_id,
            abbr=deal.abbr,
            seats=deal.seats,
            ratio=str(ratio),
            proposer_id=player.id,
            answer_by=today.isoformat() if human else None,
            ministry=deal.ministry.value if deal.ministry else None,
        )
        renewed = self.state.deals[deal_id]
        self._emit(
            GovernmentEventType.DEAL_ANSWERED,
            today,
            deal_id=renewed.id,
            accepted=True,
            by=None,
            end=required(deal.end).isoformat(),
            sector=deal.sector,
            segment=deal.segment,
        )
        self._notice(GovernmentNoticeKind.UPDATED, player, party_abbr=deal.abbr)

    def _leave_by_approval(self, deal: deals.Deal, today: date) -> None:
        """A cobrança recusada ou vencida tira a bancada da base, sem quebra: ninguém soma rejeição."""
        ally = self.state.house_on(today).bloc(deal.bloc_key)
        before = self.base_seats(today)
        self._emit(
            GovernmentEventType.DEAL_BROKEN,
            today,
            deal_id=deal.id,
            by=DealBreaker.APPROVAL.value,
            oriented_no=False,
        )
        after = self.base_seats(today)
        president = self.president()
        if president is None:
            return
        self._notice(
            GovernmentNoticeKind.DEAL_LEFT,
            president,
            target=president,
            party_abbr=deal.abbr,
            seats_before=before,
            seats_after=after,
        )
        self._on_news(
            today,
            headlines.deal_left(
                president.nickname,
                deal.abbr,
                ally.seats if ally else deal.seats,
                after,
                house.MAJORITY,
                seed=self._headline_seed(today, deal.id),
            ),
        )

    def _announce_deal_made(self, deal: deals.Deal, today: date, end: date) -> None:
        """O acordo fechado vai ao jornal com o tamanho da base que ele deixa."""
        bloc = self.state.house_on(today).bloc(deal.bloc_key)
        proposer = self._people.get(deal.proposer_id)
        self._on_news(
            today,
            headlines.deal_made(
                proposer.nickname if proposer else "o presidente",
                deal.abbr,
                bloc.seats if bloc else deal.seats,
                self.base_seats(today),
                house.MAJORITY,
                end,
                deal.sector,
                deals.MINISTRY_NAMES[deal.ministry] if deal.ministry else None,
                seed=self._headline_seed(today, deal.id),
            ),
        )

    def break_deal(self, player: PlayerDTO, today: date, deal_id: int) -> None:
        """O governo para de pagar: os grupos do aliado somam rejeição ao partido do presidente."""
        self._ensure_president(player)
        deal = self.state.deals.get(deal_id)
        if deal is None or not deal.in_force(today):
            raise ConflictError("Esse acordo não está em vigor.")
        self._break(deal, today, DealBreaker.GOVERNMENT, player)

    def leave_base(self, player: PlayerDTO, today: date) -> None:
        """O líder do partido aliado sai da base: os grupos do governo somam rejeição ao aliado."""
        party = self._leader_party(player)
        deal = next(
            (d for d in self.state.deals_in_force(today) if d.party_id == party.id),
            None,
        )
        if deal is None:
            raise ConflictError("O partido não está na base do governo.")
        self._break(deal, today, DealBreaker.ALLY, player)

    # Ministérios

    def ministry_deal(self, ministry: Ministry, day: date) -> deals.Deal | None:
        """O acordo em vigor que leva a pasta."""
        return next(
            (d for d in self.state.deals_in_force(day) if d.ministry is ministry),
            None,
        )

    def minister(self, ministry: Ministry, day: date) -> PlayerDTO | None:
        """O líder do partido com a pasta; nulo enquanto ela é do presidente."""
        deal = self.ministry_deal(ministry, day)
        return self.ally_leader(deal) if deal else None

    def ministry_of(self, player: PlayerDTO, day: date) -> Ministry | None:
        """A pasta que o jogador comanda hoje."""
        return next(
            (
                m
                for m in Ministry
                if (holder := self.minister(m, day)) and holder.id == player.id
            ),
            None,
        )

    def ministry_blocker(self, ministry: Ministry, day: date) -> str | None:
        """Por que a pasta não entra numa proposta: já está entregue ou oferecida, ou as duas vagas já saíram."""
        taken = {
            d.ministry: d
            for d in self.state.deals.values()
            if d.ministry is not None
            and (d.status is DealStatus.PENDING or d.in_force(day))
        }
        if holder := taken.get(ministry):
            name = deals.MINISTRY_NAMES[ministry]
            if holder.status is DealStatus.PENDING:
                return f"O {name} foi oferecido ao {holder.abbr} e espera a resposta."
            return f"O {name} já está com o {holder.abbr}."
        if len(taken) >= deals.MAX_MINISTRIES:
            return "O governo já entregou ou ofereceu duas pastas."
        return None

    def dismiss_minister(self, player: PlayerDTO, today: date, deal_id: int) -> None:
        """O presidente tira a pasta do aliado, que segue na base; os grupos do aliado somam rejeição ao partido do presidente."""
        self._ensure_president(player)
        deal = self.state.deals.get(deal_id)
        if deal is None or not deal.in_force(today) or deal.ministry is None:
            raise ConflictError("Esse partido não tem ministro no cargo.")
        ministry = deal.ministry
        minister = self.ally_leader(deal)
        ally = self.state.house_on(today).bloc(deal.bloc_key)
        affected = deals.strongest_groups(ally.mix if ally else {})
        self._emit(GovernmentEventType.MINISTER_DISMISSED, today, deal_id=deal.id)
        self._notice(
            GovernmentNoticeKind.MINISTER_DISMISSED,
            player,
            target=minister,
            party_abbr=deal.abbr,
            ministry=ministry,
            groups_reproved=affected,
        )
        self._on_news(
            today,
            headlines.minister_dismissed(
                player.nickname,
                deal.abbr,
                deals.MINISTRY_NAMES[ministry],
                affected,
                seed=self._headline_seed(today, deal.id),
            ),
        )

    def resign_ministry(self, player: PlayerDTO, today: date) -> None:
        """O ministro entrega o cargo e o partido segue na base: a pasta volta ao presidente, sem rejeição para ninguém."""
        party = self._leader_party(player)
        deal = next(
            (
                d
                for d in self.state.deals_in_force(today)
                if d.party_id == party.id and d.ministry is not None
            ),
            None,
        )
        if deal is None or deal.ministry is None:
            raise ConflictError("O partido não tem ministério.")
        ministry = deal.ministry
        self._emit(GovernmentEventType.MINISTER_RESIGNED, today, deal_id=deal.id)
        president = self.president()
        self._notice(
            GovernmentNoticeKind.MINISTER_RESIGNED,
            player,
            target=president,
            party_abbr=deal.abbr,
            ministry=ministry,
        )
        self._on_news(
            today,
            headlines.minister_resigned(
                player.nickname,
                deal.abbr,
                deals.MINISTRY_NAMES[ministry],
                seed=self._headline_seed(today, deal.id),
            ),
        )

    def _break(
        self,
        deal: deals.Deal,
        today: date,
        by: DealBreaker,
        player: PlayerDTO,
        oriented_no: bool = False,
    ) -> None:
        current = self.state.house_on(today)
        ally = current.bloc(deal.bloc_key)
        governing = self.governing_bloc(today)
        before = self.base_seats(today)
        self._emit(
            GovernmentEventType.DEAL_BROKEN,
            today,
            deal_id=deal.id,
            by=by.value,
            oriented_no=oriented_no,
        )
        after = self.base_seats(today)
        term = required(self.state.term)
        president = self.president()
        government_abbr = self._party_abbr(term.party_id) or ""
        # Os grupos que sofrem a quebra: os do aliado quando o governo corta, os do governo quando o aliado rompe
        affected = (
            deals.strongest_groups(ally.mix if ally else {})
            if by is DealBreaker.GOVERNMENT
            else deals.strongest_groups(governing.mix if governing else {})
        )
        other = (
            self.ally_leader(deal)
            if by is DealBreaker.GOVERNMENT
            else self._people.get(deal.proposer_id)
        )
        self._notice(
            GovernmentNoticeKind.DEAL_BROKEN,
            player,
            target=other,
            party_abbr=deal.abbr,
            rival_abbr=government_abbr,
            amount=self.monthly(deal.ratio, today),
            groups_reproved=affected,
            seats_before=before,
            seats_after=after,
            broken_by_ally=by is DealBreaker.ALLY,
        )
        if president is not None:
            self._on_news(
                today,
                headlines.deal_broken(
                    president.nickname,
                    deal.abbr,
                    by is DealBreaker.ALLY,
                    oriented_no,
                    ally.seats if ally else deal.seats,
                    after,
                    house.MAJORITY,
                    affected,
                    seed=self._headline_seed(today, deal.id),
                ),
            )

    def _resolve_deals(self, today: date) -> None:
        """O computador responde no pregão seguinte à proposta; o partido de jogador que deixa o prazo vencer recusa, e a cobrança sem resposta tira a bancada da base."""
        for deal in sorted(self.state.deals_in_force(today), key=lambda d: d.id):
            if deal.demand_by is not None and today > deal.demand_by:
                self._leave_by_approval(deal, today)
        for deal in sorted(self.state.deals.values(), key=lambda d: d.id):
            if deal.status is not DealStatus.PENDING:
                continue
            if deal.answer_by is not None:
                if today > deal.answer_by:
                    self._answer(deal, today, False, None)
                continue
            if deal.proposed >= today:
                continue
            accepts, _ = self.deal_odds(deal.abbr, deal.party_id)
            self._answer(
                deal,
                today,
                bool(accepts),
                None,
                self.computer_sector(deal.abbr) if accepts else None,
            )

    def _announce_deals_ended(self, previous: date | None, today: date) -> None:
        """Conta à sala os acordos que acabaram sem quebra: pelo prazo ou na posse do novo Congresso."""
        if previous is None:
            return
        ended = [
            d
            for d in self.state.deals.values()
            if d.status in (DealStatus.ACTIVE, DealStatus.CUT)
            and d.end is not None
            and previous <= d.end < today
            and self.state.deal_of(d.bloc_key, today) is None
            and self.state.pending_deal_of(d.bloc_key) is None
        ]
        if not ended:
            return
        abbrs = [d.abbr for d in sorted(ended, key=lambda d: d.id)]
        term = self.state.term
        # O Congresso novo senta no primeiro dia simulado a partir da posse
        new_congress = term is not None and previous < term.start <= today
        self._notice(
            GovernmentNoticeKind.DEAL_ENDED,
            party_abbr=", ".join(abbrs),
            accepted=new_congress,
            to=[president] if (president := self.president()) else [],
        )
        self._on_news(
            today,
            headlines.deals_ended(
                abbrs, new_congress, seed=self._headline_seed(today, *abbrs)
            ),
        )

    def deal_debt(
        self, ratio: Decimal, today: date, replaces: deals.Deal | None = None
    ) -> tuple[Decimal, Decimal, date] | None:
        """A dívida no fim do mandato sem o acordo e com ele (em fração do PIB) e o dia da conta; a renovação troca o acordo que `replaces`."""
        end = self.term_end()
        if end is None:
            return None

        def with_deal(day: date) -> Decimal:
            eve = day - timedelta(days=1)
            extra = ratio if today <= eve <= end else Decimal(0)
            if replaces is not None and replaces.covers(eve) and eve >= today:
                extra -= replaces.ratio
            return self.spending_on(day) + extra

        before = self._budget.project(today, end)
        after = self._budget.project(today, end, spending_on=with_deal)
        if not before or not after:
            return None
        return before[-1].debt, after[-1].debt, end

    def expel(
        self, founder: PlayerDTO, today: date, nickname: str, players: list[PlayerDTO]
    ) -> None:
        self._ensure_membership_open()
        party = self._founded_party(founder)
        target = next((u for u in players if u.nickname == nickname), None)
        if target is None or target.id not in party.members:
            raise NotFoundError("Esse jogador não é filiado ao seu partido.")
        if target.id == founder.id:
            raise ConflictError("Você não pode se expulsar do próprio partido.")
        self._emit(
            GovernmentEventType.MEMBER_EXPELLED,
            today,
            player_id=target.id,
            by=founder.id,
        )
        self._ensure_computers(today)
        self._notice(
            GovernmentNoticeKind.EXPELLED, founder, target=target, party_abbr=party.abbr
        )
        self._on_news(
            today,
            headlines.expelled(
                target.nickname, party.abbr, seed=self._headline_seed(today, target.id)
            ),
        )

    def _ticket_party(
        self, founder: PlayerDTO, today: date
    ) -> tuple[Party, federations.Federation | None, ElectionCycle]:
        """A chapa que a fundadora monta: só na janela de inscrição e, na federação, só a do líder."""
        self._ensure_membership_open()
        party = self._founded_party(founder)
        federation = self.state.federation_of(party.id, self.state.cycle)
        if federation is not None and federation.candidate_party_id != party.id:
            raise ConflictError(
                f"A chapa da federação é do {self._party(federation.candidate_party_id).abbr}."
            )
        cycle = self.cycle()
        if today < cycle.campaign_start:
            raise ConflictError(
                f"A chapa se inscreve na campanha, a partir de "
                f"{short_date(cycle.campaign_start)}."
            )
        if today > cycle.ticket_deadline:
            raise ConflictError("A inscrição de chapas já fechou.")
        return party, federation, cycle

    def set_ticket(
        self,
        founder: PlayerDTO,
        today: date,
        candidate: str,
        players: list[PlayerDTO],
    ) -> None:
        """Inscreve o candidato; o vice já convidado segue como está, e convidar é outro comando."""
        party, federation, cycle = self._ticket_party(founder, today)
        members = {u.nickname: u for u in players if u.id in party.members}
        candidate_player = members.get(candidate)
        if candidate_player is None:
            raise NotFoundError("O candidato precisa ser filiado ao partido.")
        if (
            federation is not None
            and federation.candidate_id is not None
            and federation.candidate_id != candidate_player.id
        ):
            raise ConflictError("O candidato da federação foi nomeado na proposta.")
        self._ensure_can_run(candidate_player, party, cycle)
        if party.vice_id == candidate_player.id:
            raise ConflictError(
                "Candidato e vice precisam ser pessoas diferentes: retire o convite do vice."
            )
        self._emit(
            GovernmentEventType.TICKET_SET,
            today,
            party_id=party.id,
            candidate_id=candidate_player.id,
            vice_id=party.vice_id,
            vice_accepted=party.vice_accepted,
        )
        self._notice(GovernmentNoticeKind.UPDATED, founder, party_abbr=party.abbr)

    def invite_vice(
        self, founder: PlayerDTO, today: date, vice: str, players: list[PlayerDTO]
    ) -> None:
        """Convida o jogador para vice da chapa; a chapa tem uma vaga, então o convite novo ocupa o lugar do anterior."""
        party, _, _ = self._ticket_party(founder, today)
        candidate_id = election.effective_ticket(self.state, party)[0]
        person = self._pick_vice(party, vice, candidate_id, players)
        if party.vice_id == person.id:
            raise ConflictError(
                f"{vice} já é o vice da chapa."
                if party.vice_accepted
                else f"{vice} já foi convidado e ainda não respondeu."
            )
        previous = self._people.get(party.vice_id) if party.vice_id else None
        self._emit(
            GovernmentEventType.VICE_INVITED,
            today,
            party_id=party.id,
            vice_id=person.id,
        )
        if previous is not None:
            self._notice(
                GovernmentNoticeKind.VICE_WITHDRAWN,
                founder,
                target=previous,
                party_abbr=party.abbr,
            )
        self._notice(
            GovernmentNoticeKind.VICE_INVITED,
            founder,
            target=person,
            party_abbr=party.abbr,
        )

    def withdraw_vice(self, founder: PlayerDTO, today: date) -> None:
        """Retira o convite aguardando, o vice já aceito ou a marca de convite recusado."""
        party, _, _ = self._ticket_party(founder, today)
        if party.vice_id is None and party.vice_declined_id is None:
            raise ConflictError("A chapa não tem convite de vice para retirar.")
        previous = self._people.get(party.vice_id) if party.vice_id else None
        self._emit(GovernmentEventType.VICE_WITHDRAWN, today, party_id=party.id)
        if previous is not None:
            self._notice(
                GovernmentNoticeKind.VICE_WITHDRAWN,
                founder,
                target=previous,
                party_abbr=party.abbr,
            )
        else:
            self._notice(GovernmentNoticeKind.UPDATED, founder, party_abbr=party.abbr)

    def _ensure_can_run(
        self, person: PlayerDTO, party: Party, cycle: ElectionCycle
    ) -> None:
        """Quem concorre à presidência se filiou a tempo, ainda é elegível e não é vice de outra chapa."""
        self._ensure_affiliated_in_time(person, cycle)
        if not election.is_eligible(self.state, person.id):
            raise ConflictError(
                f"{person.nickname} cumpriu dois mandatos seguidos e não concorre de novo."
            )
        rival = election.vice_of_other(self.state, party, person.id)
        if rival is not None:
            raise ConflictError(
                f"{person.nickname} é vice do {rival.abbr} e não concorre."
            )

    def _ensure_affiliated_in_time(
        self, player: PlayerDTO, cycle: ElectionCycle
    ) -> None:
        """Quem concorre, como candidato ou vice, se filiou até o prazo desta eleição."""
        party = self.state.party_of(player.id)
        joined = party.joined.get(player.id) if party is not None else None
        if joined is not None and joined > cycle.affiliation_deadline:
            raise ConflictError(
                f"{player.nickname} se filiou depois de "
                f"{short_date(cycle.affiliation_deadline)}: é filiado, mas não "
                "concorre nesta eleição."
            )

    def _pick_vice(
        self,
        party: Party,
        nickname: str,
        candidate_id: int | None,
        players: list[PlayerDTO],
    ) -> PlayerDTO:
        """O vice é qualquer jogador da sala que a regra da chapa deixa convidar."""
        person = next((u for u in players if u.nickname == nickname), None)
        if person is None:
            raise NotFoundError("Esse jogador não está na sala.")
        if person.kind == PlayerKind.BOT:
            raise ForbiddenError("Bot não é vice.")
        if person.id == candidate_id:
            raise ConflictError("Candidato e vice precisam ser pessoas diferentes.")
        blocker = election.vice_blocker(self.state, party, person.id)
        if blocker is not None:
            raise ConflictError(f"{nickname} não pode ser vice: {blocker}.")
        self._ensure_affiliated_in_time(person, self.cycle())
        return person

    def answer_vice(
        self, player: PlayerDTO, today: date, accept: bool, party_id: int
    ) -> None:
        """Responde ao convite de uma chapa; aceitar um recusa os outros convites abertos do mesmo jogador."""
        party = self.state.parties.get(party_id)
        if party is None or party.vice_id != player.id or party.vice_accepted:
            raise NotFoundError("Você não tem esse convite de vice para responder.")
        if accept and (blocker := election.vice_blocker(self.state, party, player.id)):
            raise ConflictError(f"Você não pode ser vice do {party.abbr}: {blocker}.")
        self._emit(
            GovernmentEventType.VICE_ANSWERED, today, party_id=party.id, accepted=accept
        )
        self._notice(
            GovernmentNoticeKind.VICE_ANSWERED,
            player,
            target=self._founder_of(party),
            party_abbr=party.abbr,
            accepted=accept,
        )
        if not accept:
            return
        # Os outros convites abertos caem com o mesmo evento da recusa, marcado como automático
        for other in self.state.player_parties():
            if (
                other.id == party.id
                or other.vice_id != player.id
                or other.vice_accepted
            ):
                continue
            self._emit(
                GovernmentEventType.VICE_ANSWERED,
                today,
                party_id=other.id,
                accepted=False,
                auto=True,
            )
            self._notice(
                GovernmentNoticeKind.VICE_TAKEN,
                player,
                target=self._founder_of(other),
                party_abbr=other.abbr,
            )

    # Federações partidárias

    def federation_cycle(self, party: Party, partner: Party) -> int | None:
        """A eleição para a qual os dois se federam: a em curso ou, se um deles já tem federação nela, a seguinte; nulo com as duas preenchidas."""
        for cycle in (self.state.cycle, self.state.cycle + 1):
            if not any(self.state.federation_of(p.id, cycle) for p in (party, partner)):
                return cycle
        return None

    def federation_ban(self, party: Party, cycle: int) -> str | None:
        """Por que o partido que saiu de uma federação não se federa para a eleição `cycle`; nulo quando pode."""
        if not self.state.federation_blocked(party.id, cycle):
            return None
        return (
            f"O {party.abbr} saiu de uma federação e só volta a se federar "
            "depois da eleição seguinte."
        )

    def federation_blocker(
        self, party: Party, partner: Party, today: date, answering: bool = False
    ) -> str | None:
        """Por que os dois não se federam hoje; nulo quando podem. Quem responde já conta com a proposta aberta."""
        if party.id == partner.id:
            return "Um partido não se federa com ele mesmo."
        cycle = self.federation_cycle(party, partner)
        if cycle is None:
            return "Um dos dois já tem federação para esta eleição e para a seguinte."
        for side in (party, partner):
            if ban := self.federation_ban(side, cycle):
                return ban
        # Cada partido envia uma proposta por vez e pode receber várias
        if not answering and self.state.sent_proposal_of(party.id, today):
            return f"O {party.abbr} já tem uma proposta de federação enviada."
        return None

    def sent_federation(
        self, party: Party, today: date
    ) -> federations.FederationProposal | None:
        """A proposta aberta que o partido enviou."""
        return self.state.sent_proposal_of(party.id, today)

    def received_federations(
        self, party: Party, today: date
    ) -> list[federations.FederationProposal]:
        """As propostas abertas que esperam a resposta do partido, na ordem em que chegaram."""
        return self.state.received_proposals_of(party.id, today)

    def federation_in_effect(
        self, party_id: int, today: date
    ) -> federations.Federation | None:
        """A federação de pé do partido; com duas (a atual e a agendada), a atual."""
        standing = [
            f
            for f in self.state.federations.values()
            if f.includes(party_id) and f.stands(today)
        ]
        return min(standing, key=lambda f: f.cycle, default=None)

    def propose_federation(
        self,
        founder: PlayerDTO,
        today: date,
        partner_id: int,
        name: str,
        candidate_party_id: int,
        candidate: str | None,
        players: list[PlayerDTO],
    ) -> None:
        """O fundador propõe a federação a outro partido, nomeando o partido do candidato e o candidato; a proposta vale 7 dias."""
        self._ensure_person(founder)
        self._ensure_membership_open()
        party = self._founded_party(founder)
        partner = self._party(partner_id)
        if blocker := self.federation_blocker(party, partner, today):
            raise ConflictError(blocker)
        if candidate_party_id not in (party.id, partner.id):
            raise UnprocessableEntityError(
                "O candidato é de um dos dois partidos da federação."
            )
        label = name.strip()
        if not label:
            raise UnprocessableEntityError("Dê um nome à federação.")
        cycle = required(self.federation_cycle(party, partner))
        leader = party if candidate_party_id == party.id else partner
        candidate_id = self._federation_candidate(leader, candidate, players, cycle)
        expires = federations.expires_on(today)
        self._emit(
            GovernmentEventType.FEDERATION_PROPOSED,
            today,
            proposal_id=self.state.next_proposal_id,
            from_party_id=party.id,
            to_party_id=partner.id,
            name=label,
            candidate_party_id=leader.id,
            candidate_id=candidate_id,
            cycle=cycle,
            expires_on=expires.isoformat(),
        )
        self._notice(
            GovernmentNoticeKind.FEDERATION_PROPOSED,
            founder,
            target=self._founder_of(partner),
            party_abbr=party.abbr,
            partner_abbr=partner.abbr,
            federation_name=label,
            effective=expires,
        )

    def _federation_candidate(
        self, leader: Party, nickname: str | None, players: list[PlayerDTO], cycle: int
    ) -> int | None:
        """O candidato da federação: um filiado do partido líder que pode concorrer; o partido do computador traz o dele."""
        if leader.is_computer:
            if nickname is not None:
                raise UnprocessableEntityError(
                    "O candidato do partido do computador já vem com ele."
                )
            return None
        person = next(
            (u for u in players if u.id in leader.members and u.nickname == nickname),
            None,
        )
        if person is None:
            raise NotFoundError("O candidato precisa ser filiado ao partido.")
        self._ensure_can_run(person, leader, self.cycle(cycle))
        return person.id

    def withdraw_federation(self, founder: PlayerDTO, today: date) -> None:
        """O fundador retira a proposta enviada antes da resposta."""
        self._ensure_person(founder)
        party = self._founded_party(founder)
        proposal = self.sent_federation(party, today)
        if proposal is None:
            raise ConflictError("Você não tem proposta de federação para retirar.")
        self._emit(
            GovernmentEventType.FEDERATION_WITHDRAWN, today, proposal_id=proposal.id
        )
        self._notice(GovernmentNoticeKind.UPDATED, founder, party_abbr=party.abbr)

    def answer_federation(
        self, player: PlayerDTO, today: date, accept: bool, proposal_id: int
    ) -> None:
        """O fundador do partido convidado aceita ou recusa uma das propostas recebidas; recusar não custa nada."""
        self._ensure_person(player)
        self._ensure_membership_open()
        party = self._founded_party(player)
        proposal = next(
            (p for p in self.received_federations(party, today) if p.id == proposal_id),
            None,
        )
        if proposal is None:
            raise NotFoundError(
                "Você não tem essa proposta de federação para responder."
            )
        if accept:
            self._ensure_federation_valid(proposal, today)
        self._answer_federation(proposal, today, accept, player)

    def _ensure_federation_valid(
        self, proposal: federations.FederationProposal, today: date
    ) -> None:
        """A proposta só vira federação se os dois ainda podem se federar para a mesma eleição e o candidato segue apto."""
        sender = self._party(proposal.from_party_id)
        receiver = self._party(proposal.to_party_id)
        blocker = self.federation_blocker(sender, receiver, today, answering=True)
        if blocker is not None:
            raise ConflictError(blocker)
        if self.federation_cycle(sender, receiver) != proposal.cycle:
            raise ConflictError("A proposta era para outra eleição e não vale mais.")
        leader = self._party(proposal.candidate_party_id)
        if proposal.candidate_id is not None and (
            proposal.candidate_id not in leader.members
            or not election.is_eligible(self.state, proposal.candidate_id)
        ):
            raise ConflictError("O candidato da proposta não concorre mais.")

    def _answer_federation(
        self,
        proposal: federations.FederationProposal,
        today: date,
        accept: bool,
        player: PlayerDTO | None,
    ) -> None:
        in_force, ends = self._federation_dates(
            proposal.cycle, (proposal.from_party_id, proposal.to_party_id), today
        )
        # As outras propostas abertas dos dois para a mesma eleição caem com a federação
        fallen = [
            other
            for other in self.state.proposals.values()
            if accept
            and other.id != proposal.id
            and other.is_open(today)
            and other.cycle == proposal.cycle
            and (
                other.involves(proposal.from_party_id)
                or other.involves(proposal.to_party_id)
            )
        ]
        self._emit(
            GovernmentEventType.FEDERATION_ANSWERED,
            today,
            proposal_id=proposal.id,
            accepted=accept,
            federation_id=self.state.next_federation_id if accept else None,
            in_force_from=in_force.isoformat(),
            ends_on=ends.isoformat(),
        )
        sender = self._party(proposal.from_party_id)
        receiver = self._party(proposal.to_party_id)
        self._notice(
            GovernmentNoticeKind.FEDERATION_ANSWERED,
            player,
            target=self._founder_of(sender),
            party_abbr=receiver.abbr,
            partner_abbr=sender.abbr,
            federation_name=proposal.name,
            accepted=accept,
            effective=ends if accept else None,
        )
        if accept:
            leader = self._party(proposal.candidate_party_id)
            self._on_news(
                today,
                headlines.federation_formed(
                    sender.name,
                    receiver.name,
                    self.candidate_name(leader, proposal.candidate_id),
                    ends,
                    seed=self._headline_seed(today, sender.id, receiver.id),
                ),
            )
            self._drop_fallen_proposals(fallen, (sender, receiver), today)

    def _drop_fallen_proposals(
        self,
        fallen: list[federations.FederationProposal],
        formed: tuple[Party, Party],
        today: date,
    ) -> None:
        """A proposta recebida por um dos dois é recusada e a enviada por um deles é retirada, ambas como automáticas, avisando o outro lado."""
        in_formed = {p.id for p in formed}
        for proposal in fallen:
            sender = self._party(proposal.from_party_id)
            receiver = self._party(proposal.to_party_id)
            if proposal.from_party_id in in_formed:
                self._emit(
                    GovernmentEventType.FEDERATION_WITHDRAWN,
                    today,
                    proposal_id=proposal.id,
                    auto=True,
                )
                outsider, closed = receiver, sender
            else:
                self._emit(
                    GovernmentEventType.FEDERATION_ANSWERED,
                    today,
                    proposal_id=proposal.id,
                    accepted=False,
                    federation_id=None,
                    in_force_from=today.isoformat(),
                    ends_on=today.isoformat(),
                    auto=True,
                )
                outsider, closed = sender, receiver
            if outsider.id in in_formed:
                continue
            self._notice(
                GovernmentNoticeKind.FEDERATION_TAKEN,
                target=self._founder_of(outsider),
                party_abbr=closed.abbr,
                partner_abbr=outsider.abbr,
                federation_name=proposal.name,
            )

    def _federation_dates(
        self, cycle: int, party_ids: tuple[int, int], today: date
    ) -> tuple[date, date]:
        """Vale no Congresso da formação (ou da posse em que a federação anterior dos dois acaba) até a posse depois da eleição seguinte."""
        ends = self.cycle(cycle + 1).inauguration - timedelta(days=1)
        starts = today
        for federation in self.state.federations.values():
            if (
                federation.status is FederationStatus.ACTIVE
                and federation.cycle < cycle
                and any(federation.includes(p) for p in party_ids)
            ):
                starts = max(starts, federation.ends_on + timedelta(days=1))
        return starts, ends

    def federation_preview(
        self,
        founder: PlayerDTO,
        today: date,
        partner_id: int,
        candidate_party_id: int,
    ) -> federations.Preview:
        """O que a federação com `partner_id` muda para o partido do fundador, antes de propor."""
        self._ensure_person(founder)
        party = self._founded_party(founder)
        partner = self._party(partner_id)
        if blocker := self.federation_blocker(party, partner, today):
            raise ConflictError(blocker)
        if candidate_party_id not in (party.id, partner.id):
            raise UnprocessableEntityError(
                "O candidato é de um dos dois partidos da federação."
            )
        cycle = required(self.federation_cycle(party, partner))
        shares = self.house_shares()
        seats = {
            b.party_id: b.seats
            for b in self.state.house_on(today).blocs
            if b.party_id is not None
        }
        follower = partner if candidate_party_id == party.id else party
        in_force, ends = self._federation_dates(cycle, (party.id, partner.id), today)
        return federations.Preview(
            cycle=cycle,
            own_share=shares.get(self.house_key(party), Decimal(0)),
            partner_share=shares.get(self.house_key(partner), Decimal(0)),
            barrier=house.BARRIER,
            orienting_party_id=federations.orientation_party(
                (party.id, partner.id), seats
            ),
            leaving_promises=len(follower.promises),
            own_budget=party.budget,
            partner_budget=partner.budget,
            in_force_from=in_force,
            ends_on=ends,
            answer_until=federations.expires_on(today),
            rejection=tuple(
                federations.RejectionRow(
                    group=g,
                    own=party.rejection[g],
                    partner=partner.rejection[g],
                    federated=federations.effective_rejection(
                        party.rejection[g], [partner.rejection[g]]
                    ),
                )
                for g in VoterGroup
            ),
        )

    def leave_federation(self, founder: PlayerDTO, today: date) -> None:
        """Sair antes do prazo desfaz a federação na hora para os dois; quem saiu fica impedido de se federar até a eleição seguinte."""
        self._ensure_person(founder)
        self._ensure_membership_open()
        party = self._founded_party(founder)
        federation = self.federation_in_effect(party.id, today)
        if federation is None:
            raise NotFoundError("Seu partido não está em nenhuma federação.")
        other = self._party(federation.other(party.id))
        self._emit(
            GovernmentEventType.FEDERATION_LEFT,
            today,
            federation_id=federation.id,
            party_id=party.id,
        )
        self._notice(
            GovernmentNoticeKind.FEDERATION_LEFT,
            founder,
            target=self._founder_of(other),
            party_abbr=party.abbr,
            partner_abbr=other.abbr,
            federation_name=federation.name,
        )
        self._on_news(
            today,
            headlines.federation_left(
                party.name, other.abbr, seed=self._headline_seed(today, federation.id)
            ),
        )

    def _founder_of(self, party: Party) -> PlayerDTO | None:
        return self._people.get(party.founder_id) if party.founder_id else None

    def leader_nickname(self, party_id: int) -> str | None:
        leader = self._founder_of(self.state.parties[party_id])
        return leader.nickname if leader else None

    def guidance_author(self, ref: str, party_id: int) -> str | None:
        """O apelido de quem orientou a votação pelo partido; nulo enquanto ninguém orientou."""
        author = self.state.orientation_authors.get(ref, {}).get(party_id)
        person = self._people.get(author) if author is not None else None
        return person.nickname if person else None

    def _resolve_federations(self, today: date) -> None:
        """O computador responde no pregão seguinte à proposta; a federação que passou do prazo acaba."""
        for proposal in sorted(self.state.proposals.values(), key=lambda p: p.id):
            target = self.state.parties.get(proposal.to_party_id)
            if (
                not proposal.is_open(today)
                or proposal.sent_on >= today
                or target is None
                or not target.is_computer
            ):
                continue
            self._answer_federation(
                proposal, today, self._computer_accepts(proposal, target, today), None
            )
        ended = [
            f.id
            for f in sorted(self.state.federations.values(), key=lambda f: f.id)
            if f.status is FederationStatus.ACTIVE and f.ends_on < today
        ]
        if ended:
            self._emit(
                GovernmentEventType.FEDERATION_ENDED, today, federation_ids=ended
            )

    def _computer_accepts(
        self, proposal: federations.FederationProposal, own: Party, today: date
    ) -> bool:
        """Aceita quem, sozinho, ficaria abaixo da barreira, com bandeira em comum e nenhuma oposta, desde que a federação ainda seja possível."""
        sender = self._party(proposal.from_party_id)
        try:
            self._ensure_federation_valid(proposal, today)
        except ConflictError:
            return False
        return federations.computer_accepts(
            self.below_barrier(own), own.flags, sender.flags
        )

    def house_key(self, party: Party) -> int:
        """A chave da bancada do partido na casa: a fixa do computador, o id do partido de jogador."""
        return house.COMPUTER_KEYS[party.abbr] if party.is_computer else party.id

    def house_shares(self) -> dict[int, Decimal]:
        """A fatia de cada partido nos votos válidos da casa, como estão hoje e sem federação."""
        _, strengths = self._house_field()
        total = house.vote(strengths).total
        everything = sum(total.values(), Decimal(0))
        return {
            key: (value / everything if everything > 0 else Decimal(0))
            for key, value in total.items()
        }

    def below_barrier(self, party: Party) -> bool:
        """Sozinho, o partido ficaria abaixo da barreira da casa hoje."""
        return (
            self.house_shares().get(self.house_key(party), Decimal(0)) < house.BARRIER
        )

    def _propose_computer_federations(self, today: date) -> None:
        """No fechamento do mês, o computador que sozinho ficaria abaixo da barreira propõe ao partido de mais bandeiras em comum e nenhuma oposta."""
        if self.state.runoff is not None:
            return
        shares = self.house_shares()
        for party in sorted(self.state.computer_parties(), key=lambda p: p.id):
            if (
                self.state.federation_of(party.id, self.state.cycle)
                or self.state.sent_proposal_of(party.id, today)
                or self.state.received_proposals_of(party.id, today)
                or shares.get(self.house_key(party), Decimal(0)) >= house.BARRIER
            ):
                continue
            options = [
                (other.id, other.flags, shares.get(self.house_key(other), Decimal(0)))
                for other in self.state.parties.values()
                if self.federation_blocker(party, other, today) is None
                and self._has_candidate(other)
            ]
            partner_id = federations.computer_partner(party.flags, options)
            if partner_id is None:
                continue
            partner = self._party(partner_id)
            expires = federations.expires_on(today)
            self._emit(
                GovernmentEventType.FEDERATION_PROPOSED,
                today,
                proposal_id=self.state.next_proposal_id,
                from_party_id=party.id,
                to_party_id=partner.id,
                name=federations.default_name(party.abbr, partner.abbr),
                candidate_party_id=partner.id,
                candidate_id=election.effective_ticket(self.state, partner)[0],
                cycle=required(self.federation_cycle(party, partner)),
                expires_on=expires.isoformat(),
            )
            self._notice(
                GovernmentNoticeKind.FEDERATION_PROPOSED,
                target=self._founder_of(partner),
                party_abbr=party.abbr,
                partner_abbr=partner.abbr,
                federation_name=federations.default_name(party.abbr, partner.abbr),
                effective=expires,
            )

    def _has_candidate(self, party: Party) -> bool:
        """O partido tem quem leve a chapa: o do computador sempre, o de jogadores precisa de um filiado elegível."""
        return (
            party.is_computer
            or election.effective_ticket(self.state, party)[0] is not None
        )

    def donate(
        self, player: PlayerDTO, today: date, party_id: int, amount: Decimal
    ) -> None:
        finalists = self.state.runoff
        if finalists is None:
            raise ConflictError("A doação só abre entre o 1º e o 2º turno.")
        if today > self.cycle().donation_deadline:
            raise ConflictError("O prazo para doar acabou.")
        mine = self._my_party(player)
        if mine.id in finalists:
            raise ConflictError("Só quem ficou de fora doa a um finalista.")
        if party_id not in finalists:
            raise ConflictError("A doação vai para um dos finalistas.")
        if self._engine.get_cash(player.client_id) < amount:
            raise ConflictError("Caixa insuficiente para essa doação.")
        party = self._party(party_id)
        self._engine.pay_campaign(
            player.client_id, amount, CashflowEventType.CAMPAIGN_DONATION
        )
        self._emit(
            GovernmentEventType.DONATION_MADE,
            today,
            player_id=player.id,
            party_id=party_id,
            amount=str(amount),
        )
        self._notice(
            GovernmentNoticeKind.DONATION,
            player,
            party_abbr=party.abbr,
            amount=amount,
        )
        self._on_news(
            today,
            headlines.donation(
                player.nickname,
                party.abbr,
                amount,
                seed=self._headline_seed(today, player.id, party_id),
            ),
        )

    # 2º turno: declaração de apoio e contribuição única

    def endorse(self, player: PlayerDTO, today: date, endorsed_id: int | None) -> None:
        """
        A fundadora do partido eliminado declara apoio a um finalista, ou neutralidade
        (`endorsed_id` nulo). A declaração é uma só e não se desfaz.
        """
        self._ensure_person(player)
        party = self._founded_party(player)
        race = self._open_race(today)
        if party.id in race.finalists:
            raise ConflictError("Só quem ficou de fora declara apoio.")
        if party.id not in self._eliminated():
            raise ConflictError("Seu partido não disputou o 1º turno.")
        if party.id in race.endorsements:
            raise ConflictError("A declaração de apoio é uma só.")
        if endorsed_id is not None and endorsed_id not in race.finalists:
            raise UnprocessableEntityError("O apoio vai a um dos finalistas.")
        self._emit(
            GovernmentEventType.RUNOFF_ENDORSED,
            today,
            party_id=party.id,
            player_id=player.id,
            endorsed_id=endorsed_id,
        )
        self._notice(
            GovernmentNoticeKind.ENDORSEMENT,
            player,
            party_abbr=party.abbr,
            rival_abbr=self._party_abbr(endorsed_id),
        )
        self._on_news(
            today,
            headlines.endorsement(
                party.abbr,
                self._party_abbr(endorsed_id),
                seed=self._headline_seed(today, party.id),
            ),
        )

    def contribute_runoff(
        self, player: PlayerDTO, today: date, amount: Decimal
    ) -> None:
        """A contribuição única do filiado de um finalista, que vai para a campanha do 2º turno."""
        self._ensure_person(player)
        party = self._my_party(player)
        race = self._open_race(today)
        if party.id not in race.finalists:
            raise ConflictError("Só filiado de finalista contribui; os demais doam.")
        if any(c.player_id == player.id for c in self.state.race_contributions):
            raise ConflictError("A contribuição do 2º turno é uma só.")
        if amount <= 0:
            raise UnprocessableEntityError("Informe um valor maior que zero.")
        if self._engine.get_cash(player.client_id) < amount:
            raise ConflictError("Caixa insuficiente para essa contribuição.")
        self._engine.pay_campaign(
            player.client_id, amount, CashflowEventType.CAMPAIGN_DONATION
        )
        self._emit(
            GovernmentEventType.RUNOFF_CONTRIBUTION,
            today,
            player_id=player.id,
            party_id=party.id,
            amount=str(amount),
        )
        self._notice(
            GovernmentNoticeKind.DONATION,
            player,
            party_abbr=party.abbr,
            amount=amount,
        )

    def _open_race(self, today: date) -> second_round.Race:
        """A disputa do 2º turno, enquanto o prazo de campanha dela vale."""
        race = self.state.race
        if race is None:
            raise ConflictError("Isso só vale entre o 1º e o 2º turno.")
        if today > self.cycle().donation_deadline:
            raise ConflictError("O prazo do 2º turno acabou: a votação é amanhã.")
        return race

    def _eliminated(self) -> set[int]:
        """Os partidos que disputaram o 1º turno e não chegaram ao 2º."""
        result = self.state.results[-1] if self.state.results else None
        if result is None:
            return set()
        return set(result.tickets) - set(self.state.runoff or [])

    # Ações avulsas de campanha

    def campaign_closed_reason(
        self, today: date, party: Party | None = None
    ) -> str | None:
        """Por que as ações não estão abertas hoje (para `party`, quando dada); nulo quando valem."""
        cycle = self.cycle()
        runoff = self.state.runoff
        if runoff is not None:
            if today > cycle.donation_deadline:
                return "As ações valem até a véspera do 2º turno."
            if party is not None and party.id not in runoff:
                return "Entre os turnos só os finalistas fazem ações."
            return None
        if today < cycle.campaign_start:
            return "A campanha ainda não abriu."
        if today >= cycle.first_round:
            return "As ações valem até a véspera do 1º turno."
        return None

    def action_price(self, kind: CampaignActionKind, today: date) -> Decimal:
        """O preço da ação no dia, corrigido pelo IPCA quando a partida corrige os valores."""
        return campaign.price(
            kind,
            self._settings.start_date,
            today,
            self._settings.inflation_adjusted,
        )

    def support_of(self, party: Party, group: VoterGroup) -> Decimal:
        """O apoio do partido no grupo: a pesquisa da campanha, ou o voto dele no 2º turno."""
        race = self.state.race
        if race is not None and party.id in race.finalists:
            return race.groups[group].votes[party.id]
        return party.standing(group).support

    def cash_of(self, player: PlayerDTO) -> Decimal:
        return self._engine.get_cash(player.client_id)

    def running_parties(self) -> list[Party]:
        """Os partidos que concorrem hoje, do mais antigo ao mais novo."""
        return sorted(self._running(), key=lambda p: p.id)

    def campaign_action(
        self,
        player: PlayerDTO,
        today: date,
        kind: CampaignActionKind,
        group: VoterGroup | None,
        rival_id: int | None,
    ) -> CampaignResult:
        """
        Dispara uma ação de campanha do partido de `player`: a validação vem antes da
        cobrança, então a ação que falha não cobra nada. A ação sai do caixa do partido, não
        do bolso de quem aperta. O dado sai da semente da partida.
        """
        self._ensure_person(player)
        party = self._my_party(player)
        reason = self.campaign_closed_reason(today, party)
        if reason is not None:
            raise ConflictError(reason)
        rival = self._check_action_target(party, kind, group, rival_id)
        price = self.action_price(kind, today)
        missing = price - party.cash
        if missing > 0:
            raise ConflictError(
                f"Caixa do partido insuficiente para essa ação: faltam R$ {missing:,.2f}."
            )
        target = rival or party
        support_before = self.support_of(target, group) if group else None
        rejection_before = party.rejection[group] if group else None
        record = self._emit_action(party, player.id, today, kind, group, rival, price)
        # Os outros filiados veem o dado e a rejeição; o partido atacado vê só o apoio perdido
        self._notice(
            GovernmentNoticeKind.CAMPAIGN_ACTION,
            player,
            party_abbr=party.abbr,
            campaign_action=kind,
            group=group,
            rival_abbr=rival.abbr if rival else None,
            support=record.support,
            rejection=record.rejection,
            band=record.band,
            roll=record.roll,
            to=[m for m in self._members_of(party) if m.id != player.id],
        )
        if rival is not None:
            self._notice(
                GovernmentNoticeKind.CAMPAIGN_ACTION,
                party_abbr=party.abbr,
                campaign_action=kind,
                group=group,
                rival_abbr=rival.abbr,
                support=record.support,
                received=True,
                to=self._members_of(rival),
            )
        return CampaignResult(record, support_before, rejection_before)

    def _check_action_target(
        self,
        party: Party,
        kind: CampaignActionKind,
        group: VoterGroup | None,
        rival_id: int | None,
    ) -> Party | None:
        """Confere o grupo e o rival que a ação pede; devolve o rival do ataque."""
        if kind is CampaignActionKind.TV:
            if group is not None:
                raise UnprocessableEntityError("A TV atinge todos os grupos.")
        elif group is None:
            raise UnprocessableEntityError("Escolha o grupo da ação.")
        if kind is not CampaignActionKind.ATTACK:
            if rival_id is not None:
                raise UnprocessableEntityError("Só o ataque tem rival.")
            return None
        rival = self.state.parties.get(rival_id) if rival_id is not None else None
        if rival is None or not election.runs(self.state, rival):
            raise NotFoundError("Escolha um partido rival que esteja na eleição.")
        if rival.id == party.id:
            raise ConflictError("O ataque vai a um partido rival, e não ao seu.")
        if rival in party.partners:
            raise ConflictError("O ataque não vai ao parceiro da federação.")
        if self.state.runoff is not None and rival.id not in self.state.runoff:
            raise ConflictError("No 2º turno o ataque vai ao outro finalista.")
        return rival

    def _emit_action(
        self,
        party: Party,
        player_id: int | None,
        today: date,
        kind: CampaignActionKind,
        group: VoterGroup | None,
        rival: Party | None,
        price: Decimal,
    ) -> CampaignRecord:
        rolls = campaign.roll_dice(self._seed, self.state.next_action_id, kind)
        self._emit(
            GovernmentEventType.CAMPAIGN_ACTION,
            today,
            player_id=player_id,
            party_id=party.id,
            action=kind.value,
            group=group.value if group else None,
            rival_id=rival.id if rival else None,
            price=str(price),
            rolls=list(rolls),
            from_cash=player_id is not None,
        )
        record = self.state.actions[-1]
        headline = headlines.campaign_action(
            kind,
            record.band,
            party.abbr,
            group,
            rival.abbr if rival else None,
            seed=self._headline_seed(today, record.id),
        )
        if headline is not None:
            self._on_news(today, headline)
        return record

    # Promessas de campanha

    def promise_value(self, promise: Promise, day: date) -> Decimal | None:
        """O que a medida prometida vale no país no dia; nulo na medida de setor."""
        return self.value_in_force(promise.kind, day)

    def promise_exempt(self, promise: Promise, day: date) -> bool:
        rule = self.policy(day).sector_rule(promise.sector, promise.segment)
        return rule is not None and rule.exempt

    def promise_progress(self, promise: Promise, day: date) -> Decimal:
        """Quanto do caminho do "era" ao alvo o país andou no dia."""
        return promises.progress(
            promise, self.promise_value(promise, day), self.promise_exempt(promise, day)
        )

    def promise_effects(
        self, items: tuple[Promise, ...], day: date
    ) -> promises.GroupEffects:
        """O balanço das promessas no dia, somado em cada grupo."""
        return promises.total(
            promises.settle(item, self.promise_progress(item, day)) for item in items
        )

    def promise_baseline(self, kind: MeasureKind, day: date) -> Decimal | None:
        """O "era" de uma promessa nova: o que a medida muda, como está hoje."""
        return self.value_in_force(kind, day)

    def promises_open_reason(
        self, today: date, party: Party | None = None
    ) -> str | None:
        """Por que a chapa (`party`, quando dada) não mexe nas promessas hoje; nulo quando pode."""
        if party is not None and self._follows_ticket(party):
            return "Na federação, as promessas da chapa são do partido do candidato."
        cycle = self.cycle()
        runoff = self.state.runoff
        if runoff is not None:
            if today > cycle.donation_deadline:
                return "As promessas fecham na véspera do 2º turno."
            if party is not None and party.id not in runoff:
                return "Entre os turnos só os finalistas prometem."
            return None
        if today < cycle.campaign_start:
            return "A campanha ainda não abriu."
        if today > cycle.ticket_deadline:
            return "As promessas travam quando as chapas fecham."
        return None

    def _follows_ticket(self, party: Party) -> bool:
        """O partido está numa federação da eleição em curso cuja chapa é do parceiro."""
        federation = self.state.federation_of(party.id, self.state.cycle)
        return federation is not None and federation.candidate_party_id != party.id

    def founded_party(self, player: PlayerDTO) -> Party:
        """O partido que `player` fundou (ou herdou)."""
        self._ensure_person(player)
        return self._founded_party(player)

    def draft_promises(
        self, player: PlayerDTO, today: date, items: list[PromiseRequest]
    ) -> list[Promise]:
        """Valida a lista de promessas da chapa como ficaria; a que já existia mantém o "era" e o anúncio."""
        party = self.founded_party(player)
        reason = self.promises_open_reason(today, party)
        if reason is not None:
            raise ConflictError(reason)
        runoff = self.state.runoff
        limit = (
            second_round.MAX_PROMISES if runoff is not None else promises.MAX_PROMISES
        )
        if len(items) > limit:
            raise UnprocessableEntityError(f"No máximo {limit} promessas por chapa.")
        existing = {p.key: p for p in party.promises}
        final: list[Promise] = []
        for item in items:
            promise = self._build_promise(item, existing.get(_key(item)), today)
            if any(p.key == promise.key for p in final):
                raise ConflictError("A mesma medida não é prometida duas vezes.")
            final.append(promise)
        if runoff is not None and any(old not in final for old in party.promises):
            raise ConflictError("No 2º turno as promessas só se acrescentam.")
        return final

    def set_promises(
        self, player: PlayerDTO, today: date, items: list[PromiseRequest]
    ) -> None:
        """
        A fundadora anuncia a lista de promessas da chapa (até 3; até 4 no 2º turno, só acrescentando). Uma promessa nova rende
        desde o anúncio; voltar atrás depois dele (retirar, trocar ou baixar o alvo) soma
        rejeição em quem queria a medida.
        """
        party = self.founded_party(player)
        final = self.draft_promises(player, today, items)
        if final == party.promises:
            raise ConflictError("As promessas não mudaram.")
        had_promises = bool(party.promises)
        kept = {p.key: p for p in final}
        retreated = [
            rules.promise_title(old)
            for old in party.promises
            if promises.backs_down(old, kept.get(old.key))
        ]
        self._emit(
            GovernmentEventType.PROMISES_SET,
            today,
            party_id=party.id,
            promises=[promises.to_payload(p) for p in final],
        )
        self._notice(GovernmentNoticeKind.PROMISES_SET, player, party_abbr=party.abbr)
        self._on_news(
            today,
            headlines.promises_set(
                party.abbr,
                len(final),
                had_promises,
                retreated,
                seed=self._headline_seed(today, party.id),
            ),
        )

    def _build_promise(
        self, item: PromiseRequest, old: Promise | None, today: date
    ) -> Promise:
        """Valida o pedido e monta a promessa; a que já existia mantém o "era" e o dia do anúncio."""
        kind = item.kind
        if not promises.promisable(kind):
            raise UnprocessableEntityError("Essa medida não se promete.")
        announced = old.announced if old else today
        if kind.is_sector:
            self._ensure_located(item.sector, item.segment)
            promise = Promise(kind, None, None, item.sector, item.segment, announced)
            if old is None and self.promise_exempt(promise, today):
                raise ConflictError(
                    "Esse setor já é isento: não se promete o que já vale."
                )
            return promise
        if item.sector is not None or item.segment is not None:
            raise UnprocessableEntityError("Essa medida não é de um setor.")
        limit = promises.limit_of(kind)
        target = item.target
        if (
            target is None
            or target < spending.floor_of(kind)
            or (limit is not None and target > limit)
        ):
            raise UnprocessableEntityError("Informe um alvo válido para a promessa.")
        baseline = old.baseline if old else self.promise_baseline(kind, today)
        if target == baseline:
            raise ConflictError(
                "Esse já é o valor em vigor: não se promete o que já vale."
            )
        return Promise(kind, target, baseline, None, None, announced)

    def _announce_computer_promises(self, today: date) -> None:
        """Cada partido do computador promete, por regra, medidas dos próprios valores."""
        if self.promises_open_reason(today) is not None:
            return
        baselines = {
            kind: value
            for kind in promises.GENERAL_KINDS
            if (value := self.promise_baseline(kind, today)) is not None
        }
        for party in sorted(self.state.computer_parties(), key=lambda p: p.id):
            if party.promises or self._follows_ticket(party):
                continue
            picks = promises.computer_picks(party.radar, baselines, today)
            if picks:
                self._emit(
                    GovernmentEventType.PROMISES_SET,
                    today,
                    party_id=party.id,
                    promises=[promises.to_payload(p) for p in picks],
                )

    def _weigh_promises(self, cycle: ElectionCycle, today: date) -> None:
        """
        Com as chapas fechadas, o partido que governa e concorre passa a ser votado com
        metade do balanço das promessas em vigor; o balanço do fim do mandato fecha o resto.
        """
        term = self.state.term
        if (
            term is None
            or term.weighed
            or term.settled
            or not term.promises
            or term.party_id is None
            or today <= cycle.ticket_deadline
        ):
            return
        party = self.state.parties.get(term.party_id)
        if party is None or party.is_computer or not election.runs(self.state, party):
            return
        half = promises.scaled(
            self.promise_effects(term.promises, today), promises.WEIGHED_SHARE
        )
        self._emit(
            GovernmentEventType.PROMISES_WEIGHED,
            today,
            party_id=party.id,
            effects=promises.effects_to_payload(half),
        )

    def _settle_term_end(self, today: date) -> None:
        """No fim do mandato vale o que estava em vigor em 31 de dezembro."""
        end = self.term_end()
        if end is not None and today >= end:
            self._settle_promises(today, end)

    def _settle_promises(
        self, today: date, day: date, *, impeached: bool = False
    ) -> None:
        """Fecha o balanço das promessas da chapa que governa, pelo que valia em `day`."""
        term = self.state.term
        if term is None or term.settled or not term.promises or term.party_id is None:
            return
        party = self.state.parties.get(term.party_id)
        if party is None or party.is_computer:
            return
        items = []
        kept = 0
        for promise in term.promises:
            done = self.promise_progress(promise, day)
            kept += done >= 1
            items.append(
                {
                    "promise": promises.to_payload(promise),
                    "done": str(done),
                    "effects": promises.effects_to_payload(
                        promises.settle(promise, done)
                    ),
                }
            )
        self._emit(
            GovernmentEventType.PROMISES_SETTLED,
            today,
            party_id=party.id,
            impeached=impeached,
            items=items,
        )
        self._notice(GovernmentNoticeKind.PROMISES_SETTLED, party_abbr=party.abbr)
        self._on_news(
            today,
            headlines.promises_settled(
                party.abbr,
                kept,
                len(term.promises),
                seed=self._headline_seed(today, party.id),
            ),
        )

    # Medidas do presidente

    def propose(
        self,
        player: PlayerDTO,
        today: date,
        kind: MeasureKind,
        value: Decimal | None,
        sector: str | None,
        segment: str | None,
        name: str | None = None,
        ticker: str | None = None,
        size: StateCompanySize | None = None,
        lever: StateLever | None = None,
    ) -> None:
        self._ensure_proposer(player, kind, today)
        draft = self._draft(
            player, today, kind, value, sector, segment, name, ticker, size, lever
        )
        self._ensure_not_queued(draft)
        self._emit(
            GovernmentEventType.MEASURE_PROPOSED,
            today,
            measure_id=self.state.next_measure_id,
            kind=draft.kind.value,
            value=None if draft.value is None else str(draft.value),
            before=None if draft.before is None else str(draft.before),
            sector=draft.sector,
            segment=draft.segment,
            stake=None if draft.stake is None else str(draft.stake),
            proposer_id=player.id,
            name=draft.name,
            renamed_from=draft.renamed_from,
            ticker=draft.ticker,
            size=None if draft.size is None else draft.size.value,
            lever=None if draft.lever is None else draft.lever.value,
        )
        self._notice(
            GovernmentNoticeKind.MEASURE_PROPOSED,
            player,
            measure_title=rules.title(draft),
        )
        stake, by_minister = self._favoritism_stake(player, draft, today)
        self._on_news(
            today,
            headlines.measure_proposed(
                player.nickname,
                rules.title(draft),
                stake,
                by_minister,
                seed=self._headline_seed(today, rules.title(draft)),
            ),
        )

    def repropose(self, player: PlayerDTO, today: date, measure_id: int) -> None:
        old = self._measure(measure_id)
        self._ensure_proposer(player, old.kind, today)
        if old.status is not MeasureStatus.REJECTED or not self.is_current(old):
            raise ConflictError("Só uma medida rejeitada deste governo volta à fila.")
        self.propose(
            player,
            today,
            old.kind,
            old.value,
            old.sector,
            old.segment,
            old.name,
            old.ticker,
            old.size,
            old.lever,
        )

    def withdraw(self, player: PlayerDTO, today: date, measure_id: int) -> None:
        measure = self._measure(measure_id)
        self._ensure_proposer(player, measure.kind, today)
        if measure.status is not MeasureStatus.QUEUED:
            raise ConflictError("A medida já foi votada ou retirada.")
        self._emit(GovernmentEventType.MEASURE_WITHDRAWN, today, measure_id=measure.id)
        self._notice(
            GovernmentNoticeKind.MEASURE_WITHDRAWN,
            player,
            measure_title=rules.title(measure),
        )
        self._on_news(
            today,
            headlines.measure_withdrawn(
                player.nickname,
                rules.title(measure),
                seed=self._headline_seed(today, measure.id),
            ),
        )

    def preview(
        self,
        player: PlayerDTO,
        today: date,
        kind: MeasureKind,
        value: Decimal | None,
        sector: str | None,
        segment: str | None,
        name: str | None = None,
        ticker: str | None = None,
        size: StateCompanySize | None = None,
        lever: StateLever | None = None,
    ) -> MeasurePreviewDTO:
        """O que a medida faria, sem propô-la: perfil do partido, pontos na aprovação, voto e vigência."""
        self._ensure_proposer(player, kind, today)
        draft = self._draft(
            player, today, kind, value, sector, segment, name, ticker, size, lever
        )
        vote = congress.next_vote_date(today)
        tickers = self.tickers(draft)
        located_works = (
            draft.kind is MeasureKind.PUBLIC_WORKS and draft.sector is not None
        )
        moves = voters.radar_moves(draft.kind, draft.value, draft.before)
        return MeasurePreviewDTO(
            title=rules.title(draft),
            profile_moves=[
                ValueMoveDTO(value=v, points=points) for v, points in moves.items()
            ],
            impact=approval_rules.measure_impact(draft),
            vote_date=vote,
            effective=vote + timedelta(days=VIGENCE_DAYS),
            assets=len(tickers) if draft.sector is not None else None,
            sector_boost=(
                sector_boost.as_fraction(
                    sector_boost.with_intensity(
                        sector_boost.works_peak(required(draft.value)),
                        self._economy.intensity,
                    )
                )
                if located_works
                else None
            ),
            favoritism=(
                sector_boost.favoritism_points(
                    self._favoritism_stake(player, draft, today)[0]
                )
                if located_works
                else None
            ),
            budget=budget_panel.measure_budget(
                self._budget,
                self._timeline.latest,
                self._spending,
                draft,
                today,
                vote + timedelta(days=VIGENCE_DAYS),
                self.term_end(),
                self.state.amendments_on,
                # A fundação e o aporte põem o dinheiro de uma vez, e a conta vai à dívida
                one_off=self._one_off(draft),
            ),
            inflation=spending_panel.inflation_effect(
                draft,
                today,
                reacts=not self.selic_by_government(),
                intensity=self._economy.intensity,
            ),
            reactions=spending_panel.reactions(draft),
        )

    def _one_off(self, draft: Measure) -> Decimal:
        """O que a medida gasta de uma vez, em reais: o capital da fundação ou o aporte."""
        if draft.kind is MeasureKind.FOUND_STATE_COMPANY and draft.size:
            return invested_by(draft.size)
        if draft.kind is MeasureKind.CONTRIBUTE_SOVEREIGN_FUND:
            return required(draft.value)
        return Decimal(0)

    def _draft(
        self,
        player: PlayerDTO,
        today: date,
        kind: MeasureKind,
        value: Decimal | None,
        sector: str | None,
        segment: str | None,
        name: str | None = None,
        ticker: str | None = None,
        size: StateCompanySize | None = None,
        lever: StateLever | None = None,
    ) -> Measure:
        """Valida o pedido e monta a medida como entraria na fila."""
        term = required(self.state.term)
        before: Decimal | None = None
        stake: Decimal | None = None
        name = name or None
        if kind is MeasureKind.CONTRIBUTE_SOVEREIGN_FUND:
            if any(
                field is not None
                for field in (sector, segment, name, ticker, size, lever)
            ):
                raise UnprocessableEntityError("O aporte só tem um valor.")
            if value is None or not 0 < value <= fund_rules.MAX_CONTRIBUTION:
                raise UnprocessableEntityError(
                    "O aporte vai de R$ 1 a R$ 500 bi por medida."
                )
            return Measure(
                id=self.state.next_measure_id,
                kind=kind,
                value=value,
                before=None,
                sector=None,
                segment=None,
                proposer_id=player.id,
                term_start=term.start,
                proposed=today,
            )
        if kind.is_state_company:
            self._validate_state_company(
                kind, value, sector, segment, name, ticker, size, lever
            )
            return Measure(
                id=self.state.next_measure_id,
                kind=kind,
                value=None,
                before=None,
                sector=None,
                segment=None,
                proposer_id=player.id,
                term_start=term.start,
                proposed=today,
                name=name,
                ticker=ticker,
                size=size,
                lever=lever,
            )
        if ticker is not None or size is not None or lever is not None:
            raise UnprocessableEntityError("Essa medida não é de uma estatal.")
        if name is not None and kind not in spending.NAMEABLE:
            raise UnprocessableEntityError("Só o auxílio e as obras têm nome.")
        # O programa em vigor depois de todas as medidas aprovadas valerem
        program = self._spending.latest_name(kind) if kind.is_spending else None
        if kind.is_sector:
            self._ensure_located(sector, segment)
            if kind is MeasureKind.SECTOR_EXEMPT:
                value = None
            else:
                # A medida guarda a alíquota geral do dia da proposta: a distância negativa vale por ela
                general = self.value_in_force(MeasureKind.STOCK_PROFIT_RATE, today)
                before = required(general)
                if value is None or not -before <= value <= SECTOR_EXTRA_LIMIT:
                    raise UnprocessableEntityError(
                        "A alíquota do setor vai de 0% a "
                        f"{rules.percent(before + SECTOR_EXTRA_LIMIT)}, a geral mais 20 pontos."
                    )
        else:
            if kind is not MeasureKind.PUBLIC_WORKS and (
                sector is not None or segment is not None
            ):
                raise UnprocessableEntityError("Essa medida não é de um setor.")
            limit = promises.limit_of(kind)
            if (
                value is None
                or value < spending.floor_of(kind)
                or (limit is not None and value > limit)
            ):
                raise UnprocessableEntityError("Informe um valor válido para a medida.")
            before = self.latest_value(kind)
            # Verba zero extingue o programa em vigor, e a medida guarda o nome dele
            if not value:
                name = program
            # A verba extinta não tem endereço
            if kind is MeasureKind.PUBLIC_WORKS:
                if not value:
                    sector = segment = None
                elif sector is not None or segment is not None:
                    self._ensure_located(sector, segment)
                    stake = self._stake(
                        required(self.president()), required(sector), segment
                    )
            # Mesmo valor com outro nome ou outro endereço é uma mudança
            readdressed = kind is MeasureKind.PUBLIC_WORKS and (
                sector,
                segment,
            ) != self._spending.latest_target(kind)
            if value == before and name in (None, program) and not readdressed:
                raise ConflictError(
                    "Esse já é o valor em vigor: a medida não muda nada."
                )
            # Uma medida de gasto anda no máximo um passo de referência por vez
            if (
                kind.is_spending
                and abs(value - required(before)) > spending.STEPS[kind]
            ):
                points = f"{spending.STEPS[kind] * 100:.1f}".replace(".", ",")
                raise UnprocessableEntityError(
                    f"A medida anda no máximo {points} ponto para cima ou para baixo."
                )
        return Measure(
            id=self.state.next_measure_id,
            kind=kind,
            value=value,
            before=before,
            sector=sector,
            segment=segment,
            stake=stake,
            proposer_id=player.id,
            term_start=term.start,
            proposed=today,
            name=name,
            renamed_from=(
                program if name is not None and program not in (None, name) else None
            ),
        )

    def _stake(self, player: PlayerDTO, sector: str, segment: str | None) -> Decimal:
        """A fatia da carteira do jogador no setor (ou segmento), de 0 a 1."""
        portfolio = self._engine.get_portfolio(player.client_id)
        share = sector_boost.portfolio_share(portfolio, sector, segment)
        return share.quantize(Decimal("0.0001"))

    def _minister_stakes(self, today: date) -> dict[int, Decimal]:
        """
        A fatia que o ministro tem hoje no alvo de cada obra que ele propôs neste governo,
        por medida. A carteira dele segue livre, e a fatia é relida a cada conta.
        """
        term = self.state.term
        minister = self.minister(Ministry.INFRASTRUCTURE, today)
        if term is None or minister is None:
            return {}
        return {
            m.id: self._stake(minister, m.sector, m.segment)
            for m in self.state.measures.values()
            if m.kind is MeasureKind.PUBLIC_WORKS
            and m.proposer_id == minister.id
            and m.term_start == term.start
            and m.sector is not None
        }

    def _favoritism_stake(
        self, player: PlayerDTO, draft: Measure, today: date
    ) -> tuple[Decimal, bool]:
        """A maior fatia no alvo da obra, entre a do presidente e a de quem propõe como ministro, e se é a do ministro."""
        president = draft.stake or Decimal(0)
        if draft.sector is None or draft.kind is not MeasureKind.PUBLIC_WORKS:
            return president, False
        if self.ministry_of(player, today) is not Ministry.INFRASTRUCTURE:
            return president, False
        own = self._stake(player, draft.sector, draft.segment)
        return max(president, own), own > president

    def _ensure_located(self, sector: str | None, segment: str | None) -> None:
        located = self._engine.classification.values()
        if sector is None or all(c.sector != sector for c in located):
            raise NotFoundError("Setor não encontrado.")
        if segment is not None and all(
            (c.sector, c.segment) != (sector, segment) for c in located
        ):
            raise NotFoundError("Segmento não encontrado nesse setor.")

    def _validate_state_company(
        self,
        kind: MeasureKind,
        value: Decimal | None,
        sector: str | None,
        segment: str | None,
        name: str | None,
        ticker: str | None,
        size: StateCompanySize | None,
        lever: StateLever | None,
    ) -> None:
        """Fundar pede nome, código livre e porte; privatizar pede só o código de uma estatal ativa do governo."""
        if value is not None or sector is not None or segment is not None:
            raise UnprocessableEntityError("Essa medida não leva valor nem setor.")
        if ticker is None or TICKER_PATTERN.fullmatch(ticker) is None:
            raise UnprocessableEntityError(STATE_TICKER_MESSAGE)
        if kind is MeasureKind.PRIVATIZE_STATE_COMPANY:
            if name is not None or size is not None or lever is not None:
                raise UnprocessableEntityError("A privatização pede só o código.")
            company = self._state_companies.company(ticker)
            if company is None or company.status is not StateCompanyStatus.ACTIVE:
                raise ConflictError("Só uma estatal ativa do governo é privatizada.")
            if self._privatization_pending(ticker):
                raise ConflictError("Já tem uma privatização dessa empresa na fila.")
            return
        if name is None:
            raise UnprocessableEntityError("Dê um nome à empresa.")
        if size is None:
            raise UnprocessableEntityError("Escolha o porte da empresa.")
        if not self._state_companies.ticker_free(ticker) or self.founding_reserves(
            ticker
        ):
            raise ConflictError("Esse código já é de outro ativo.")

    def _pending_state_measures(self, kind: MeasureKind) -> list[Measure]:
        """As medidas do tipo que ainda vão ter efeito: na fila ou aprovadas."""
        return [
            m
            for m in self.state.measures.values()
            if m.kind is kind
            and m.status in (MeasureStatus.QUEUED, MeasureStatus.APPROVED)
        ]

    def _privatization_pending(self, ticker: str) -> bool:
        """Se há privatização da empresa na fila ou aprovada."""
        return any(
            m.ticker == ticker
            for m in self._pending_state_measures(MeasureKind.PRIVATIZE_STATE_COMPANY)
        )

    def _ensure_not_queued(self, draft: Measure) -> None:
        for queued in self._queue():
            if (queued.kind, queued.sector, queued.segment, queued.ticker) == (
                draft.kind,
                draft.sector,
                draft.segment,
                draft.ticker,
            ):
                raise ConflictError("Já tem uma medida igual na fila.")

    def is_president(self, player: PlayerDTO) -> bool:
        president = self.president()
        return president is not None and president.id == player.id

    def _ensure_president(self, player: PlayerDTO) -> None:
        if not self.is_president(player):
            raise ForbiddenError("Só o presidente propõe medidas.")

    def can_propose(self, player: PlayerDTO, kind: MeasureKind, day: date) -> bool:
        """Cada medida tem um dono no dia: o ministro, na pasta entregue; o presidente, em todo o resto."""
        ministry = Ministry.of(kind)
        minister = self.minister(ministry, day) if ministry else None
        if minister is None:
            return self.is_president(player)
        return minister.id == player.id

    def _ensure_proposer(self, player: PlayerDTO, kind: MeasureKind, day: date) -> None:
        if self.can_propose(player, kind, day):
            return
        ministry = Ministry.of(kind)
        if ministry is not None and self.minister(ministry, day) is not None:
            raise ForbiddenError(
                f"Essa medida é do {deals.MINISTRY_NAMES[ministry]}: só o ministro propõe."
            )
        raise ForbiddenError("Só o presidente propõe medidas.")

    def _measure(self, measure_id: int) -> Measure:
        measure = self.state.measures.get(measure_id)
        if measure is None:
            raise NotFoundError("Medida não encontrada.")
        return measure

    def is_current(self, measure: Measure) -> bool:
        """Se a medida foi proposta pelo governo em curso."""
        term = self.state.term
        return term is not None and measure.term_start == term.start

    def _queue(self) -> list[Measure]:
        return sorted(
            (
                m
                for m in self.state.measures.values()
                if m.status is MeasureStatus.QUEUED
            ),
            key=lambda m: m.id,
        )

    # SELIC nas reuniões do Copom

    def selic_control(self) -> SelicControl:
        return self._settings.selic_control

    def selic_by_government(self) -> bool:
        """
        A SELIC é das reuniões do governo: numa partida com a SELIC nas mãos do governo,
        desde a posse do primeiro presidente jogador, e daí em diante em qualquer governo.
        """
        if self._settings.selic_control is not SelicControl.GOVERNMENT:
            return False
        term = self.state.term
        return self.state.last_meeting is not None or (
            term is not None and term.president_id is not None
        )

    def next_selic_meeting(self, today: date) -> date:
        """
        A próxima reunião a fazer: a seguinte à última feita, ou a primeira do mandato.
        Já passada, ela acontece no pregão de hoje.
        """
        last = self.state.last_meeting
        if last is not None:
            return next_meeting(last + timedelta(days=1))
        term = self.state.term
        return next_meeting(term.start if term is not None else today)

    def selic_now(self, today: date) -> Decimal:
        """A SELIC anual em vigor: a da última reunião do governo, ou a do Banco Central autônomo."""
        last = self.state.selic_board.last_before(today + timedelta(days=1))
        if last is not None:
            return last.selic
        return annual_index_rate(IndicatorSeries.SELIC, today)

    def selic_history(self, today: date) -> Decimal:
        """A SELIC da história no dia, que a janela da reunião sempre alcança."""
        return annual_index_rate(IndicatorSeries.SELIC, today, stored=True)

    def selic_floor(self, today: date) -> Decimal:
        """O piso da SELIC no dia: 0%, ou -0,5% com o IPCA de 12 meses negativo."""
        return monetary.selic_floor(annual_index_rate(IndicatorSeries.IPCA, today))

    def set_selic(self, player: PlayerDTO, today: date, selic: Decimal | None) -> None:
        """
        O presidente marca a SELIC da próxima reunião, no passo de 0,25 e dentro da janela
        da reunião (3 pontos de cada lado, e sempre até a SELIC da história). Nula desmarca.
        """
        if self._settings.selic_control is not SelicControl.GOVERNMENT:
            raise ConflictError("Nesta partida a Selic é do Banco Central autônomo.")
        president = self.president()
        if president is None or president.id != player.id:
            raise ForbiddenError("Só o presidente marca a Selic.")
        if selic is not None:
            if selic != to_step(selic):
                raise UnprocessableEntityError(SELIC_STEP_MESSAGE)
            current = self.selic_now(today)
            cap = monetary.PRESIDENT_CAP
            history = self.selic_history(today)
            floor = self.selic_floor(today)
            low, high = monetary.cap_window(current, cap, history, floor)
            if not low <= selic <= high:
                raise UnprocessableEntityError(
                    f"Nesta reunião a Selic anda até {rules.number(cap * 100)} pontos "
                    f"a partir de {rules.percent(current)}, ou até a da história "
                    f"({rules.percent(history)}), e não desce de {rules.percent(floor)}."
                )
        self._emit(
            GovernmentEventType.SELIC_SET,
            today,
            selic=None if selic is None else str(selic),
        )
        self._notice(GovernmentNoticeKind.UPDATED)

    def set_state_order(
        self,
        player: PlayerDTO,
        today: date,
        ticker: str,
        control: StateControl,
        dividend_policy: DividendPolicy,
    ) -> None:
        """
        O presidente dá a ordem de uma estatal ativa: o degrau do controle de preço e a
        política de dividendos. Ela vale do mês seguinte, e o controle de todas as
        estatais juntas segura no máximo o teto de pontos de IPCA.
        """
        president = self.president()
        if president is None or president.id != player.id:
            raise ForbiddenError("Só o presidente dá ordem às estatais.")
        company = self._state_companies.company(ticker)
        if company is None:
            raise NotFoundError("Estatal não encontrada.")
        if (
            company.status is not StateCompanyStatus.ACTIVE
            or self._privatization_pending(ticker)
        ):
            raise ForbiddenError("A estatal em privatização não recebe ordens.")
        if control is not StateControl.NONE:
            if company.lever is None:
                raise UnprocessableEntityError("Essa estatal não tem preço a segurar.")
            others = self._state_companies.other_points(ticker, self.state.state_orders)
            step = next(
                s
                for s in state_levers.step_availability(company.lever, others)
                if s.control is control
            )
            if step.blocked_reason is not None:
                raise UnprocessableEntityError(step.blocked_reason)
        self._emit(
            GovernmentEventType.STATE_ORDER_SET,
            today,
            ticker=ticker,
            control=control.value,
            dividend_policy=dividend_policy.value,
        )
        self._notice(GovernmentNoticeKind.UPDATED)

    def state_panel(
        self, player: PlayerDTO, today: date, player_id: int | None
    ) -> StateCompaniesPanelDTO:
        """O painel das estatais, que a sala inteira lê; a conta de quem vê traz o pedido dele na oferta."""
        accounts = EngineOfferAccounts(self._engine, self._offer_client)
        is_president = self.is_president(player)
        return state_panel.build_panel(
            self._state_companies,
            today=today,
            is_president=is_president,
            given=self.state.state_orders,
            privatizing={
                m.ticker: m.id
                for m in self._pending_state_measures(
                    MeasureKind.PRIVATIZE_STATE_COMPANY
                )
                if m.ticker is not None
            },
            name_of=self._stock_name,
            market_price=self._market_price,
            player_id=player_id,
            cash_of=accounts.cash,
            # Só o presidente funda: a consulta dos pares livres roda para ele e para mais ninguém
            free_names=(
                self._state_companies.free_names(self.founding_reserves)
                if is_president
                else {}
            ),
        )

    def state_detail(
        self, today: date, ticker: str, player_id: int | None
    ) -> StateCompanyDetailDTO | None:
        """A estatal na tela da ação; None quando o código não é de estatal da partida."""
        president = self.president()
        return state_detail.build_detail(
            self._state_companies,
            ticker,
            simulation_id=self._settings.id,
            today=today,
            market_price=self._market_price,
            # O provento por ação é o número que a carteira mostra
            per_share_12m=lambda stock_id: self._engine.dividends_per_share(today).get(
                stock_id, Decimal(0)
            ),
            maker_stock=self._state_market.maker_stock,
            player_id=player_id,
            is_president=president is not None and president.id == player_id,
            privatization_pending=self._privatization_pending(ticker),
            given=self.state.state_orders,
        )

    def state_year(self, ticker: str, year: int | None) -> StateCompanyYearDTO | None:
        """Um ano de resultado da estatal fundada."""
        return state_detail.build_year(self._state_companies, ticker, year)

    def state_history(self, today: date, ticker: str) -> list[StatePricePointDTO]:
        """A série de preço e valor justo da estatal fundada."""
        return state_detail.build_history(
            self._state_companies,
            ticker,
            simulation_id=self._settings.id,
            today=today,
        )

    def state_order_preview(
        self, player: PlayerDTO, today: date, ticker: str
    ) -> StateOrderPreviewDTO:
        """O efeito de cada degrau e de cada política na estatal, com o teto que sobra a ela."""
        company = self._state_companies.company(ticker)
        return state_panel.build_order_preview(
            self._state_companies,
            ticker,
            today=today,
            can_command=(
                company is not None
                and state_panel.can_command(
                    company,
                    is_president=self.is_president(player),
                    privatization_pending=self._privatization_pending(ticker),
                )
            ),
            given=self.state.state_orders,
            name=self._stock_name(ticker),
        )

    def state_founding_preview(
        self,
        player: PlayerDTO,
        today: date,
        name: str,
        ticker: str,
        size: StateCompanySize,
        lever: StateLever | None,
    ) -> StateFoundingPreviewDTO:
        """A medida de fundar com os efeitos da empresa: capital, gasto, crescimento e dividendo."""
        measure = self.preview(
            player,
            today,
            MeasureKind.FOUND_STATE_COMPANY,
            None,
            None,
            None,
            name,
            ticker,
            size,
            lever,
        )
        return state_panel.build_founding_preview(
            self._state_companies,
            measure,
            size=size,
            lever=lever,
            real_interest=self._history_real_interest(today),
        )

    def reserve_state_offer(
        self, ticker: str, player_id: int, quantity: Decimal, today: date
    ) -> None:
        """A carteira pede ações na oferta de privatização aberta; cada pedido substitui o anterior."""
        self._state_companies.reserve(ticker, player_id, quantity, today)

    def _stock_name(self, ticker: str) -> str:
        stock = repository.stock.get_by_ticker(ticker, self._settings.id)
        return ticker if stock is None else stock.name

    def _release_state_companies(self, today: date) -> None:
        """No governo do computador nenhuma estatal tem ordem: o controle solta e os dividendos voltam ao normal."""
        if self.caretaker() is None or not self.state.state_orders:
            return
        self._emit(
            GovernmentEventType.STATE_ORDER_SET,
            today,
            ticker=None,
            control=StateControl.NONE.value,
            dividend_policy=DividendPolicy.NORMAL.value,
        )

    def _hold_selic_meeting(self, today: date) -> None:
        """
        No dia da reunião do Copom, ou no primeiro pregão depois dele, a SELIC muda para a
        decisão: a que o presidente marcou, dentro da janela da reunião; no governo do
        computador, a reação do Banco Central autônomo dentro da janela. Sem decisão marcada
        a SELIC fica. A taxa nova vale do dia seguinte, e a credibilidade anda com ela.
        """
        if not self.selic_by_government():
            return
        meeting = self.next_selic_meeting(today)
        if meeting > today:
            return
        current = self.selic_now(today)
        plan = self.state.selic_plan
        president = self.president()
        if plan is not None:
            wanted = plan
        elif president is None or president.kind == PlayerKind.BOT:
            stored = self.selic_history(today)
            reaction = self._linked.layer.rule_points(today)
            wanted = stored + Decimal(str(round(reaction / 100, 6)))
        else:
            wanted = current
        selic = (
            current
            if wanted == current
            else monetary.within_cap(
                wanted,
                current,
                monetary.PRESIDENT_CAP,
                self.selic_history(today),
                self.selic_floor(today),
            )
        )
        ipca = annual_index_rate(IndicatorSeries.IPCA, today)
        tomorrow = today + timedelta(days=1)
        # O juro real da história é o da SELIC e do IPCA guardados, sem o desvio do governo
        history_real_rate = annual_index_rate(
            IndicatorSeries.SELIC, tomorrow, stored=True
        ) - annual_index_rate(IndicatorSeries.IPCA, today, stored=True)
        credibility = monetary.next_credibility(
            self.state.selic_board.credibility_on(tomorrow),
            selic - ipca,
            history_real_rate,
            ipca,
            inflation_target(today),
            inflation_tolerance(today),
            raised=selic > current,
        )
        self._emit(
            GovernmentEventType.SELIC_DECIDED,
            today,
            selic=str(selic),
            previous=str(current),
            credibility=str(credibility),
            meeting=meeting.isoformat(),
        )
        self._linked.layer.refresh_from(today + timedelta(days=1))
        self._notice(GovernmentNoticeKind.UPDATED)

    # Fechamento do mês do governo: aprovação, voto do Congresso e impeachment

    def _record_budget_month(self, today: date) -> None:
        """
        Grava no log o fechamento das contas públicas do mês que acabou: a dívida bruta e
        o resultado primário. O mês de dezembro entra antes da posse do dia, no mandato
        que acaba. O primeiro registro é o ponto de partida da partida, a dívida com que
        o primeiro mandato começa.
        """
        month = self._budget.latest(today)
        if self.state.last_budget_month == month.month_end:
            return
        self._emit(
            GovernmentEventType.BUDGET_MEASURED,
            today,
            month=month.month_end.isoformat(),
            debt=str(month.debt),
            primary=str(month.primary),
        )

    def _close_month(self, today: date) -> None:
        """
        No último dia útil do mês cada grupo anda um terço do caminho até o alvo e, depois
        de 6 fechamentos seguidos abaixo do piso (a contar do 13º mês do mandato), o pedido
        de impeachment abre para a casa votar no mês seguinte.
        """
        term = self.state.term
        month = today.replace(day=1)
        if (
            term is None
            or not self.governs()
            or not congress.is_vote_day(today)
            or self.state.last_measured == month
        ):
            return
        before = required(self.approval(today))
        satisfaction = {
            g: approval_rules.next_satisfaction(before.satisfaction[g], t.target)
            for g, t in before.targets.items()
        }
        value = approval_rules.rounded(approval_rules.overall(satisfaction))
        # O governo do computador fica até o fim do mandato: o piso não conta para ele
        below = (
            term.president_id is not None
            and not approval_rules.in_grace(term, month)
            and value < approval_rules.FLOOR
        )
        streak = self.state.low_streak + 1 if below else 0
        # O governo de jogador que fecha o mês fraco recebe a cobrança da base, uma por queda
        demanding = (
            term.president_id is not None
            and not approval_rules.in_grace(term, month)
            and self.state.demand_armed
            and deals.is_weak(value, approval_rules.RISK_LIMIT)
        )
        self._emit(
            GovernmentEventType.APPROVAL_MEASURED,
            today,
            value=value,
            demand=demanding,
            satisfaction={g.value: str(v) for g, v in satisfaction.items()},
            low_streak=streak,
            month=month.isoformat(),
            ministers=sorted(
                required(d.party_id)
                for d in self.state.deals_in_force(today)
                if d.ministry is not None and self.ally_leader(d) is not None
            ),
        )
        if streak >= approval_rules.IMPEACHMENT_MONTHS and self.state.request is None:
            self._request_impeachment(today)
        elif streak == approval_rules.IMPEACHMENT_MONTHS - 1:
            self._notice(
                GovernmentNoticeKind.IMPEACHMENT_WARNING,
                self.president(),
                months_below_floor=streak,
                approval=value,
            )
        self._notice_month_closed(before.value, satisfaction, value)
        self._close_state_companies_month(today)

    def _close_state_companies_month(self, today: date) -> None:
        """
        As estatais fecham o mês com as ordens que valeram nele; as ordens dadas durante
        o mês passam a valer no seguinte.
        """
        self._state_companies.on_month(today)
        history = self.state.state_order_history
        in_force = history[max(history)] if history else {}
        if self.state.state_orders != in_force:
            self._emit(GovernmentEventType.STATE_ORDERS_IN_FORCE, today)

    def _count_votes(self, vote_day: date) -> bool:
        """
        A casa vota o pedido de impeachment aberto e a fila de medidas no fim de `vote_day`,
        o último dia útil do mês já medido pelo governo. Devolve se o presidente caiu, o
        que pausa a partida.
        """
        if (
            self.state.term is None
            or not self.governs()
            or not congress.is_vote_day(vote_day)
            or self.state.last_measured != vote_day.replace(day=1)
        ):
            return False
        request = self.state.request
        if (
            request is not None
            and vote_day >= request.vote_day
            and self._vote_impeachment(vote_day)
        ):
            return True
        self._vote(vote_day)
        return False

    def _request_impeachment(self, today: date, requester: Party | None = None) -> None:
        """
        O pedido abre no 6º fechamento seguido abaixo do piso (sem `requester`) ou pelo
        líder de um partido; a casa vota no dia de votação do mês seguinte.
        """
        vote_day = congress.next_vote_date(today + timedelta(days=1))
        self._emit(
            GovernmentEventType.IMPEACHMENT_REQUESTED,
            today,
            vote_day=vote_day.isoformat(),
            party_id=requester.id if requester else None,
        )
        term = required(self.state.term)
        president = self.president()
        self._notice(
            GovernmentNoticeKind.IMPEACHMENT_REQUESTED,
            president,
            party_abbr=self._party_abbr(term.party_id),
            requested_by=requester.abbr if requester else None,
            effective=vote_day,
        )
        if president is not None:
            self._on_news(
                today,
                headlines.impeachment_requested(
                    president.nickname,
                    self._party_abbr(term.party_id),
                    vote_day,
                    requester.abbr if requester else None,
                    seed=self._headline_seed(today, vote_day),
                ),
            )

    def _vote_impeachment(self, today: date) -> bool:
        """A casa vota o pedido: com 68 votos Sim o presidente cai; sem eles a contagem recomeça do zero."""
        request = required(self.state.request)
        current = self.state.house_on(today)
        orientations, _, wanted = self.impeachment_orientations(today)
        tally = house.count(
            f"impeachment:{request.opened.isoformat()}",
            self._seed,
            current,
            orientations,
            wanted,
        )
        by_group = house.impeachment_reactions(self.state.satisfaction)
        approved = tally.yes >= house.IMPEACHMENT_VOTES
        self._emit(
            GovernmentEventType.IMPEACHMENT_VOTED,
            today,
            approved=approved,
            **self._tally_payload(tally, current, by_group),
        )
        term = required(self.state.term)
        president = self.president()
        requested_by = self._party_abbr(request.party_id)
        self._notice(
            GovernmentNoticeKind.IMPEACHMENT_VOTED,
            president,
            party_abbr=self._party_abbr(term.party_id),
            accepted=approved,
            yes=tally.yes,
            no=tally.no,
            defected=tally.defected,
            requested_by=requested_by,
        )
        if approved:
            self._impeach(today, tally)
        elif president is not None:
            self._on_news(
                today,
                headlines.impeachment_rejected(
                    president.nickname,
                    self._party_abbr(term.party_id),
                    tally.yes,
                    tally.no,
                    requested_by,
                    seed=self._headline_seed(today, "rejected"),
                ),
            )
        return approved

    def _tally_payload(
        self,
        tally: house.Tally,
        current: house.House,
        reactions: dict[VoterGroup, Decimal],
    ) -> dict[str, object]:
        """O placar como vai no evento, com a causa de quem desobedeceu em cada bancada."""
        blocs = {}
        for key, vote in tally.blocs.items():
            bloc = current.bloc(key)
            cause = (
                house.contrary_group(bloc.mix, reactions, vote.orientation)
                if bloc is not None and vote.defected
                else None
            )
            blocs[str(key)] = {
                "seats": vote.seats,
                "orientation": vote.orientation,
                "yes": vote.yes,
                "no": vote.no,
                "defected": vote.defected,
                "cause": cause.value if cause else None,
            }
        return {
            "yes": tally.yes,
            "no": tally.no,
            "defected": tally.defected,
            "blocs": blocs,
        }

    def _notice_month_closed(
        self,
        previous: int,
        satisfaction: dict[VoterGroup, Decimal],
        value: int,
    ) -> None:
        """Conta aos filiados do partido do governo como os grupos fecharam o mês."""
        term = required(self.state.term)
        verdicts = {g: voters.month_verdict(v) for g, v in satisfaction.items()}
        self._notice(
            GovernmentNoticeKind.MONTH_CLOSED,
            party_abbr=self._party_abbr(term.party_id),
            approval=value,
            previous_approval=previous,
            groups_approved=[
                g for g, v in verdicts.items() if v is GroupVerdict.APPROVES
            ],
            groups_reproved=[
                g for g, v in verdicts.items() if v is GroupVerdict.REPROVES
            ],
            to=self._members_of(self.state.parties.get(term.party_id or 0)),
        )

    def _vote(self, today: date) -> None:
        """A casa vota cada medida da fila: a bancada segue a orientação, e parte dela desobedece."""
        current = self.state.house_on(today)
        for measure in self._queue():
            orientations, _, wanted = self.measure_orientations(measure, today)
            tally = house.count(
                f"{measure_ref(measure.id)}:{today.isoformat()}",
                self._seed,
                current,
                orientations,
                wanted,
            )
            approved = tally.yes >= house.MAJORITY
            self._emit(
                GovernmentEventType.MEASURE_VOTED,
                today,
                measure_id=measure.id,
                approved=approved,
                **self._tally_payload(
                    tally, current, house.reactions(self.effects_of(measure))
                ),
            )
            if approved:
                self._read_measures()
            self._notice(
                GovernmentNoticeKind.MEASURE_VOTED,
                self._people.get(measure.proposer_id)
                if measure.proposer_id is not None
                else None,
                accepted=approved,
                measure_title=rules.title(measure),
                yes=tally.yes,
                no=tally.no,
                defected=tally.defected,
                effective=measure.effective,
                tickers=self.tickers(measure),
            )
            self._on_news(today, self._voted_headline(today, measure, approved, tally))

    def _voted_headline(
        self, today: date, measure: Measure, approved: bool, tally: house.Tally
    ) -> Headline:
        """A medida de gasto tem manchete própria, com o que ela faz à inflação; as de imposto citam os ativos."""
        seed = self._headline_seed(today, measure.id)
        if measure.kind.is_spending:
            return headlines.spending_voted(
                measure.kind,
                rules.title(measure),
                approved,
                measure.effective,
                spending_panel.peak_inflation(measure, self._economy.intensity),
                int(spending_effects.DELAY_MONTHS),
                tally.yes,
                tally.no,
                tally.defected,
                seed=seed,
            )
        return headlines.measure_voted(
            rules.title(measure),
            approved,
            measure.effective,
            self.tickers(measure),
            tally.yes,
            tally.no,
            tally.defected,
            seed=seed,
        )

    def _impeach(self, today: date, tally: house.Tally) -> None:
        """
        Assume o vice que segue na partida; sem ele, o partido do computador com mais
        cadeiras governa até o fim do mandato, propondo medidas pelos grupos dele.
        """
        term = required(self.state.term)
        out = self.president()
        successor = self._successor()
        heir = (
            caretaker.successor(
                self.state.house_on(today),
                {p.id for p in self.state.computer_parties()},
            )
            if successor is None
            else None
        )
        # Sem vice o mandato acaba aqui, e o que não foi cumprido vira rejeição
        if successor is None:
            self._settle_promises(today, today, impeached=True)
        self._emit(
            GovernmentEventType.IMPEACHED,
            today,
            successor_id=successor.id if successor else None,
            party_id=heir.party_id if heir else None,
        )
        if out is not None:
            self._on_leave_office(out, today)
        if successor is not None:
            self._on_office(successor, today)
        self._notice(
            GovernmentNoticeKind.IMPEACHMENT,
            out,
            target=successor,
            party_abbr=self._party_abbr(term.party_id),
        )
        headline = self.impeachment_headline(self.state.impeachments[-1], self._people)
        if headline is not None:
            self._on_news(today, headline)

    def impeachment_headline(
        self, fact: Impeachment, people: Mapping[int, PlayerDTO]
    ) -> Headline | None:
        """
        A manchete do impeachment, montada só do que o estado gravou: a publicação no
        jornal e o painel chegam à mesma frase em qualquer dia da partida. Fica nula
        quando quem ela cita não é mais um jogador da partida.
        """
        president, successor = (
            people.get(player_id) if player_id is not None else None
            for player_id in (fact.president_id, fact.successor_id)
        )
        if president is None or (fact.successor_id is not None and successor is None):
            return None
        tally = self.ousting_tally(fact)
        heir = self.heir_bloc(fact)
        return headlines.impeachment(
            president.nickname,
            fact.party_abbr,
            successor.nickname if successor else None,
            tally.yes,
            tally.no,
            heir.abbr if heir else None,
            seed=self._headline_seed(fact.day, president.id),
        )

    def ousting_tally(self, fact: Impeachment) -> house.Tally:
        """O placar da votação que derrubou o presidente."""
        return next(
            v.tally
            for v in reversed(self.state.impeachment_votes)
            if v.approved and v.day == fact.day
        )

    def heir_bloc(self, fact: Impeachment) -> house.Bloc | None:
        """A bancada do computador que assumiu sem vice, na casa do dia da queda."""
        if fact.heir_party_id is None:
            return None
        return self.state.house_on(fact.day).of_party(fact.heir_party_id)

    def mandate_after(self, day: date) -> tuple[date, date]:
        """O último dia do mandato em vigor em `day` e o 1º turno seguinte a ele."""
        inauguration = next(
            cycle.inauguration
            for cycle in map(self.cycle, count())
            if cycle.inauguration > day
        )
        first_round = next(
            cycle.first_round
            for cycle in map(self.cycle, count())
            if cycle.first_round > day
        )
        return inauguration - timedelta(days=1), first_round

    def _propose_as_caretaker(self, today: date) -> None:
        """
        O partido do computador que governa propõe, com a fila vazia, a medida que os
        eleitores da bancada dele mais querem; ela vai à votação do mês como qualquer outra.
        """
        party = self.caretaker()
        if party is None or self._queue():
            return
        bloc = self.state.house_on(today).of_party(party.id)
        if bloc is None:
            return
        baselines = {
            kind: value
            for kind in promises.GENERAL_KINDS
            if (value := self.latest_value(kind)) is not None
        }
        tried = {m.kind for m in self.state.measures.values() if self.is_current(m)}
        choice = caretaker.pick(bloc.mix, baselines, tried)
        if choice is None:
            return
        term = required(self.state.term)
        draft = Measure(
            id=self.state.next_measure_id,
            kind=choice.kind,
            value=choice.value,
            before=choice.before,
            sector=None,
            segment=None,
            proposer_id=None,
            term_start=term.start,
            proposed=today,
            party_id=party.id,
        )
        self._emit(
            GovernmentEventType.MEASURE_PROPOSED,
            today,
            measure_id=draft.id,
            kind=draft.kind.value,
            value=str(choice.value),
            before=str(choice.before),
            sector=None,
            segment=None,
            proposer_id=None,
        )
        self._notice(
            GovernmentNoticeKind.MEASURE_PROPOSED,
            party_abbr=party.abbr,
            measure_title=rules.title(draft),
        )
        self._on_news(
            today,
            headlines.measure_proposed(
                party.candidate_name or party.abbr,
                rules.title(draft),
                seed=self._headline_seed(today, rules.title(draft)),
            ),
        )

    def _successor(self) -> PlayerDTO | None:
        term = required(self.state.term)
        if term.vice_id is None:
            return None
        return self._people.get(term.vice_id)

    def _party_abbr(self, party_id: int | None) -> str | None:
        party = self.state.parties.get(party_id) if party_id is not None else None
        return party.abbr if party else None

    def _governing_party_abbr(self) -> str | None:
        """A sigla do partido que governa: o do presidente jogador ou o do computador."""
        term = self.state.term
        return self._party_abbr(term.party_id) if term is not None else None

    def _announce_state_orders(self, previous: date | None, today: date) -> None:
        """
        No mês em que as ordens dadas passam a valer, cada mudança sobre o que valia antes
        vira manchete: o controle novo, a soltura com a inflação represada que volta e a
        política de dividendos. Uma soltura que zera todo o controle leva a represa inteira.
        """
        if previous is None:
            return
        history = self.state.state_order_history
        party = self._governing_party_abbr()
        for start in sorted(m for m in history if previous < m <= today):
            before = next(
                (history[m] for m in sorted(history, reverse=True) if m < start), {}
            )
            released: list[str] = []
            for change in order_changes(before, history[start]):
                company = self._state_companies.company(change.ticker)
                if company is None:
                    continue
                if change.control_changed:
                    if change.after.control is StateControl.NONE:
                        released.append(change.ticker)
                    else:
                        self._on_news(
                            today,
                            state_headlines.control_in_force(
                                change.ticker, change.after.control.percent, party
                            ),
                        )
                if (
                    change.policy_changed
                    and company.status is not StateCompanyStatus.PRIVATIZED
                ):
                    self._on_news(
                        today,
                        state_headlines.dividend_policy_changed(
                            change.ticker, change.after.dividend_policy, party
                        ),
                    )
            if released:
                backlog = self._state_companies.released_points(start)
                self._on_news(
                    today,
                    state_headlines.control_released(
                        tuple(released), backlog if backlog > 0 else None, party
                    ),
                )

    def _announce_in_force(self, previous: date | None, today: date) -> None:
        """Avisa a sala no dia em que cada medida aprovada passa a valer."""
        if previous is None:
            return
        for measure in self.state.measures.values():
            if (
                measure.status is MeasureStatus.APPROVED
                and measure.effective is not None
                and previous < measure.effective <= today
            ):
                self._notice(
                    GovernmentNoticeKind.MEASURE_IN_FORCE,
                    measure_title=rules.title(measure),
                    effective=measure.effective,
                    tickers=self.tickers(measure),
                )
                # A fundação e a privatização têm manchete própria, no dia em que fazem efeito
                if measure.kind.is_state_measure:
                    continue
                seed = self._headline_seed(today, measure.id)
                if measure.kind.is_spending:
                    news = headlines.spending_in_force(
                        rules.title(measure),
                        spending_panel.peak_inflation(measure, self._economy.intensity),
                        int(spending_effects.DELAY_MONTHS),
                        headlines.program_event(
                            self._spending.name_on(
                                measure.kind, measure.effective - timedelta(days=1)
                            ),
                            self._spending.name_on(measure.kind, measure.effective),
                            seed=seed,
                        ),
                        seed=seed,
                    )
                else:
                    news = headlines.measure_in_force(
                        rules.title(measure), self.tickers(measure), seed=seed
                    )
                self._on_news(today, news)

    def _put_state_measures_in_force(self, today: date) -> None:
        """
        No dia da vigência a fundação aprovada cria a empresa e a privatização aprovada
        abre a oferta; a medida que já valeu não faz nada de novo.
        """
        for measure in sorted(self.state.measures.values(), key=lambda m: m.id):
            if measure.kind is MeasureKind.CONTRIBUTE_SOVEREIGN_FUND:
                self._contribute_to_fund(measure, today)
                continue
            if (
                not measure.kind.is_state_company
                or measure.status is not MeasureStatus.APPROVED
                or measure.effective is None
                or measure.effective > today
            ):
                continue
            ticker = required(measure.ticker)
            company = self._state_companies.company(ticker)
            if measure.kind is MeasureKind.FOUND_STATE_COMPANY:
                if company is None and measure.id not in self.state.failed_foundings:
                    self._found_state_company(measure, measure.effective)
            elif company is not None and company.status is StateCompanyStatus.ACTIVE:
                opened = self._state_companies.open_privatization(
                    ticker, measure.effective
                )
                self._on_news(
                    measure.effective,
                    state_headlines.privatization_opened(
                        ticker,
                        self._state_companies.government_shares(
                            opened, measure.effective
                        ),
                        required(self._state_companies.offer_ends_on(ticker)),
                        self._governing_party_abbr(),
                    ),
                )

    def _contribute_to_fund(self, measure: Measure, today: date) -> None:
        """No dia da vigência o aporte aprovado entra no caixa do fundo, uma vez só."""
        if (
            measure.status is not MeasureStatus.APPROVED
            or measure.effective is None
            or measure.effective > today
        ):
            return
        amount = required(measure.value)
        if not self._sovereign_fund.record(
            measure.effective,
            SovereignFlowKind.CONTRIBUTION,
            amount,
            measure.id,
        ):
            return
        self._engine.add_cash(
            self._sovereign_fund.client_id,
            amount,
            CashflowEventType.SOVEREIGN_FUND_CONTRIBUTION,
        )
        self._on_news(
            measure.effective,
            fund_headlines.funded(amount, self._governing_party_abbr()),
        )

    def _history_real_interest(self, day: date) -> Decimal:
        """O juro real da história no dia: a SELIC menos o IPCA guardados, sem o desvio do governo."""
        return annual_index_rate(
            IndicatorSeries.SELIC, day, stored=True
        ) - annual_index_rate(IndicatorSeries.IPCA, day, stored=True)

    def _found_state_company(self, measure: Measure, day: date) -> None:
        """Cada fundação aprovada tenta uma vez só: as letras que outra partida tomou no meio do caminho falham com manchete e registro, sem nova tentativa."""
        ticker = required(measure.ticker)
        name = required(measure.name)
        company = self.found_state_company(
            ticker=ticker,
            name=name,
            size=required(measure.size),
            lever=measure.lever,
            day=day,
        )
        if company is None:
            self._emit(
                GovernmentEventType.STATE_COMPANY_FOUNDING_FAILED,
                day,
                measure_id=measure.id,
            )
            logger.warning("Fundação de %s sem ticker livre", ticker)
            self._on_news(day, state_headlines.not_founded(name, ticker))

    def found_state_company(
        self,
        *,
        ticker: str,
        name: str,
        size: StateCompanySize,
        lever: StateLever | None,
        day: date,
    ) -> StateCompanyDTO | None:
        """
        Funda a estatal no dia: o juro real da SELIC e do IPCA da história dá o retorno
        médio do valor justo, a ação entra no mercado e a manchete sai. Devolve None quando
        as letras do código já são de outro ativo.
        """
        company = self._state_companies.found(
            ticker=ticker,
            name=name,
            size=size,
            lever=lever,
            real_interest=self._history_real_interest(day),
            today=day,
        )
        if company is None:
            return None
        self._state_market.register(company)
        self._on_news(
            day,
            state_headlines.founded(
                name,
                ticker,
                required(company.size),
                company.government_share,
                self._governing_party_abbr(),
            ),
        )
        return company

    def free_state_company_names(
        self,
    ) -> dict[StateLever, list[state_levers.LeverName]]:
        """Os pares de nome e código que cada alavanca ainda tem livres para fundar uma estatal."""
        return self._state_companies.free_names(self.founding_reserves)

    # Calendário: contribuição, apuração e posse

    def _headline_seed(self, today: date, *fact: object) -> headlines.Seed:
        """A semente do texto da manchete: a partida, o dia e o fato que ela conta."""
        return (self._settings.id, today, *fact)

    def _collect(self, people: dict[int, PlayerDTO], today: date) -> None:
        """
        No 1º dia útil do mês a sobra do caixa do mês anterior vira propaganda; cada
        filiado paga a contribuição que escolheu, se o caixa cobre, e quem não
        pôde pagar fica anotado. O fundo público e as contribuições entram no caixa do
        partido; o partido do computador gasta o fundo vezes a dificuldade.
        """
        month = today.replace(day=1)
        if self.state.last_collection == month:
            return
        self._convert_leftovers(today)
        self._ensure_computers(today)
        self._announce_computer_promises(today)
        self._propose_computer_federations(today)

        spent: dict[str, str] = {}
        to_house: dict[str, str] = {}
        unpaid: dict[str, str] = {}
        fund: dict[str, str] = {}
        for party in self.state.player_parties():
            total = Decimal(0)
            house_total = Decimal(0)
            fund[str(party.id)] = str(self.fund_of(party, today))
            # Sem candidato à presidência, toda a contribuição vai para o Congresso
            runs = election.runs(self.state, party)
            for player_id, member_contribution in party.members.items():
                player = people.get(player_id)
                contribution = member_contribution
                if player is None or contribution <= 0:
                    continue
                self._engine.cover_before_debit(
                    player.client_id,
                    contribution,
                    CashflowEventType.CAMPAIGN_CONTRIBUTION,
                )
                if self._engine.get_cash(player.client_id) < contribution:
                    unpaid[str(player_id)] = str(contribution)
                    continue
                self._engine.pay_campaign(
                    player.client_id,
                    contribution,
                    CashflowEventType.CAMPAIGN_CONTRIBUTION,
                )
                total += contribution
                house_total += (
                    min(party.congress.get(player_id, Decimal(0)), contribution)
                    if runs
                    else contribution
                )
            spent[str(party.id)] = str(total - house_total)
            to_house[str(party.id)] = str(house_total)
        for party in sorted(self.state.computer_parties(), key=lambda p: p.id):
            budget = self.computer_budget(party, today)
            fund[str(party.id)] = str(budget)
            # Das ações sobra a verba de base, que o computador divide entre a presidência e o Congresso
            left = self._computer_campaign(party, budget, today)
            computer_house = left * house.COMPUTER_HOUSE_SHARE
            spent[str(party.id)] = str(left - computer_house)
            to_house[str(party.id)] = str(computer_house)
        self._emit(
            GovernmentEventType.CAMPAIGN_SPENT,
            today,
            month=month.isoformat(),
            spent=spent,
            house=to_house,
            unpaid=unpaid,
            fund=fund,
        )
        self._notice(GovernmentNoticeKind.POLL_PUBLISHED)

    def _convert_leftovers(self, today: date) -> None:
        """A sobra do caixa de cada partido vira propaganda nos 6 grupos, com metade da força da verba."""
        converted = {
            str(p.id): str(p.cash) for p in self.state.player_parties() if p.cash > 0
        }
        if converted:
            self._emit(
                GovernmentEventType.CAMPAIGN_LEFTOVER, today, converted=converted
            )

    # O fundo e a verba do computador valem em reais de referência e sobem pelo
    # IPCA como os preços das ações, quando a partida corrige os valores

    def _adjusted(self, amount: Decimal, today: date) -> Decimal:
        return campaign.adjusted(
            amount,
            self._settings.start_date,
            today,
            self._settings.inflation_adjusted,
        )

    def fund_of(self, party: Party, today: date) -> Decimal:
        """O fundo público do mês do partido."""
        return self._adjusted(election.fund_of(self.state, party, today), today)

    def computer_budget(self, party: Party, today: date) -> Decimal:
        """A verba do mês do partido do computador: o fundo dele vezes a dificuldade."""
        return self._adjusted(
            election.computer_budget(self.state, party, today, self._factor), today
        )

    def _computer_campaign(self, party: Party, budget: Decimal, today: date) -> Decimal:
        """
        O computador gasta uma fatia da verba do mês em ações, por regra: TV quando a
        fatia cobre o preço; senão eventos nos grupos de maior afinidade; na dificuldade
        difícil, ataque ao líder da pesquisa. Devolve o que sobra para a verba de base.
        """
        pot = budget * campaign.COMPUTER_ACTION_SHARE
        plan: list[tuple[CampaignActionKind, VoterGroup | None, Party | None]] = []
        tv = self.action_price(CampaignActionKind.TV, today)
        event = self.action_price(CampaignActionKind.EVENT, today)
        attack = self.action_price(CampaignActionKind.ATTACK, today)
        if pot >= tv:
            plan.append((CampaignActionKind.TV, None, None))
            pot -= tv
        else:
            by_affinity = sorted(
                VoterGroup,
                key=lambda g: (-voters.affinity(g, party.radar), g.value),
            )
            for group in by_affinity:
                if pot < event:
                    break
                plan.append((CampaignActionKind.EVENT, group, None))
                pot -= event
        if (
            self._settings.computer_difficulty is ComputerDifficulty.HARD
            and pot >= attack
        ):
            target = self._attack_target(party)
            if target is not None:
                plan.append((CampaignActionKind.ATTACK, target[1], target[0]))
        left = budget
        for kind, group, rival in plan:
            price = self.action_price(kind, today)
            self._emit_action(party, None, today, kind, group, rival, price)
            left -= price
        return left

    def _attack_target(self, party: Party) -> tuple[Party, VoterGroup] | None:
        """O líder da pesquisa entre os rivais e o grupo em que ele está mais forte."""
        rivals = [
            p
            for p in self.running_parties()
            if p.id != party.id and p not in party.partners
        ]
        if not rivals:
            return None
        totals = election.intention(self.state).total
        leader = max(rivals, key=lambda p: (totals.get(p.id, Decimal(0)), -p.id))
        group = max(VoterGroup, key=lambda g: (leader.standing(g).balance, g.value))
        return leader, group

    def _hold_first_round(self, cycle: ElectionCycle, today: date) -> None:
        # Na véspera as ações fecham e o que sobrou no caixa entra na apuração
        self._convert_leftovers(today)
        self._ensure_computers(today)
        running = self._running()
        vote = election.intention(self.state)
        points = vote.total
        shares = election.valid_shares(points)
        winner = election.first_round_winner(shares)
        finalists = [winner] if winner is not None else election.top_two(points)
        self._elect_house(cycle, today)
        self._emit_round(
            cycle,
            today,
            round_number=1,
            running=running,
            points=points,
            shares=shares,
            finalists=finalists,
            winner=winner,
            transfers={},
            satisfaction=(
                election.start_satisfaction(vote, winner) if winner is not None else {}
            ),
            groups=vote.groups,
        )

    def _elect_house(self, cycle: ElectionCycle, today: date) -> None:
        """
        A casa sai do mesmo modelo de grupos, pesando o histórico do partido mais do que a
        campanha: os três do computador sempre entram, e o partido de jogador entra se
        tiver filiado.
        """
        candidates, strengths = self._house_field()
        elected = house.elect(candidates, strengths, self.house_alliances())
        self._emit(
            GovernmentEventType.HOUSE_ELECTED,
            today,
            cycle=self.state.cycle,
            takes_office=cycle.inauguration.isoformat(),
            slates=[
                {
                    "keys": list(s.keys),
                    "name": s.name,
                    "votes": str(s.votes),
                    "seats": s.seats,
                }
                for s in elected.slates
            ],
            blocs=[
                {
                    "key": b.key,
                    "party_id": b.party_id,
                    "abbr": b.abbr,
                    "name": b.name,
                    "color": b.color,
                    "is_computer": b.is_computer,
                    "votes": str(b.votes),
                    "seats": b.seats,
                    "mix": {g.value: str(v) for g, v in b.mix.items()},
                    "region_seats": {r.value: n for r, n in b.region_seats.items()},
                }
                for b in elected.blocs
            ],
            below=list(elected.below),
            last=str(elected.last),
            upcoming=str(elected.upcoming),
            regions=[
                {
                    "region": r.region.value,
                    "last": str(r.last),
                    "upcoming": str(r.upcoming),
                }
                for r in elected.regions
            ],
        )
        self._notice(GovernmentNoticeKind.HOUSE_ELECTED)

    def house_alliances(self) -> list[house.Alliance]:
        """As federações que disputam a casa na eleição em curso, cada uma com a lista encabeçada pelo partido do candidato."""
        alliances: list[house.Alliance] = []
        for federation in sorted(self.state.federations.values(), key=lambda f: f.id):
            if (
                federation.status is not FederationStatus.ACTIVE
                or federation.cycle != self.state.cycle
            ):
                continue
            parties = [self.state.parties.get(p) for p in federation.parties]
            if any(p is None for p in parties):
                continue
            head, tail = sorted(
                (p for p in parties if p is not None),
                key=lambda p: p.id != federation.candidate_party_id,
            )
            alliances.append(
                house.Alliance(
                    (self.house_key(head), self.house_key(tail)), federation.name
                )
            )
        return alliances

    def _house_field(
        self,
    ) -> tuple[list[house.Candidate], dict[int, dict[VoterGroup, Decimal]]]:
        candidates: list[house.Candidate] = []
        strengths: dict[int, dict[VoterGroup, Decimal]] = {}
        zero = dict.fromkeys(VoterGroup, Decimal(0))
        for spec in COMPUTER_PARTIES:
            key = house.COMPUTER_KEYS[spec.abbr]
            party = next(
                (p for p in self.state.computer_parties() if p.abbr == spec.abbr), None
            )
            candidates.append(
                house.Candidate(
                    key, spec.abbr, spec.name, None, True, party.id if party else None
                )
            )
            radar = party.radar if party else voters.initial_radar(spec.flags)
            strengths[key] = {
                g: house.strength(
                    g,
                    radar,
                    party.loyalty[g] if party else zero[g],
                    party.felt_rejection(g) if party else zero[g],
                    party.house_campaign[g] if party else zero[g],
                )
                for g in VoterGroup
            }
        for party in sorted(self.state.player_parties(), key=lambda p: p.id):
            candidates.append(
                house.Candidate(
                    party.id, party.abbr, party.name, party.color, False, party.id
                )
            )
            strengths[party.id] = {
                g: house.strength(
                    g,
                    party.radar,
                    party.loyalty[g],
                    party.felt_rejection(g),
                    party.house_campaign[g],
                )
                for g in VoterGroup
            }
        return candidates, strengths

    def _hold_runoff(self, cycle: ElectionCycle, today: date) -> None:
        """A votação do 2º turno: o voto de cada grupo entre os finalistas; quem seguia indeciso se abstém."""
        running = self._running()
        finalists = [f for f in (self.state.runoff or []) if f in self.state.parties]
        first_round = self.state.results[-1].points if self.state.results else {}
        race = self.state.race
        if race is None or len(finalists) != 2:
            # Um finalista só: ele leva o 2º turno sem disputa
            vote = voters.restrict(election.intention(self.state), finalists)
        else:
            vote = race.vote()
        votes = {pid: vote.total.get(pid, Decimal(0)) for pid in finalists}
        shares = election.valid_shares(votes)
        winner = second_round.winner(votes, first_round)
        points = {
            pid: votes.get(pid, first_round.get(pid, Decimal(0))) for pid in first_round
        }
        self._emit_round(
            cycle,
            today,
            round_number=2,
            running=running,
            points=points,
            shares=shares,
            finalists=finalists,
            winner=winner,
            transfers=self._transfers(race),
            satisfaction=election.start_satisfaction(vote, winner),
            groups=vote.groups,
            not_voted=vote.undecided,
        )

    def _transfers(self, race: second_round.Race | None) -> dict[int, int]:
        """Para qual finalista foi, no total do país, a maior parte dos eleitores de cada partido que saiu."""
        if race is None:
            return {}
        flow: dict[int, dict[int, Decimal]] = {}
        for group, disputed in race.groups.items():
            for eliminated, sent in disputed.sent.items():
                for finalist, amount in sent.items():
                    by_finalist = flow.setdefault(eliminated, {})
                    by_finalist[finalist] = by_finalist.get(finalist, Decimal(0)) + (
                        voters.WEIGHTS[group] * amount
                    )
        return {
            eliminated: max(by_finalist, key=lambda f: (by_finalist[f], -f))
            for eliminated, by_finalist in flow.items()
        }

    def _run_between_rounds(self, cycle: ElectionCycle, today: date) -> None:
        """
        O calendário entre os turnos: o computador eliminado declara apoio, o computador
        finalista contribui e faz o evento dele uma vez, e a pesquisa sai a cada semana.
        """
        race = self.state.race
        if race is None:
            return
        changed = False
        for party in self.state.computer_parties():
            if party.id in race.finalists or party.id in race.endorsements:
                continue
            if party.id not in self._eliminated():
                continue
            finalists = {f: self.state.parties[f].radar for f in race.finalists}
            endorsed = second_round.computer_endorsement(party.radar, finalists)
            self._emit(
                GovernmentEventType.RUNOFF_ENDORSED,
                today,
                party_id=party.id,
                player_id=None,
                endorsed_id=endorsed,
            )
            self._on_news(
                today,
                headlines.endorsement(
                    party.abbr,
                    self._party_abbr(endorsed),
                    seed=self._headline_seed(today, party.id),
                ),
            )
            changed = True
        for finalist in race.finalists:
            party = self.state.parties[finalist]
            if party.is_computer and not self.state.runoff_total(finalist):
                self._computer_runoff(party, today)
                changed = True
        eve = cycle.donation_deadline
        due = sum(
            1
            for d in second_round.poll_days(required(self.state.race_started), eve)
            if d <= today
        )
        polled = len(self.state.race_polls) < due
        while len(self.state.race_polls) < due:
            self._emit(GovernmentEventType.RUNOFF_POLL, today)
            changed = True
        if changed:
            self._notice(
                GovernmentNoticeKind.POLL_PUBLISHED
                if polled
                else GovernmentNoticeKind.UPDATED
            )

    def _computer_runoff(self, party: Party, today: date) -> None:
        """O finalista do computador contribui com metade da verba mensal e faz um evento no grupo com mais indecisos."""
        race = required(self.state.race)
        budget = self.computer_budget(party, today)
        amount = budget * second_round.COMPUTER_CONTRIBUTION_SHARE
        self._emit(
            GovernmentEventType.RUNOFF_CONTRIBUTION,
            today,
            player_id=None,
            party_id=party.id,
            amount=str(amount),
        )
        group = max(VoterGroup, key=lambda g: (race.groups[g].undecided, g.value))
        self._emit_action(
            party,
            None,
            today,
            CampaignActionKind.EVENT,
            group,
            None,
            self.action_price(CampaignActionKind.EVENT, today),
        )

    def _emit_round(
        self,
        cycle: ElectionCycle,
        today: date,
        *,
        round_number: int,
        running: list[Party],
        points: dict[int, Decimal],
        shares: dict[int, Decimal],
        finalists: list[int],
        winner: int | None,
        transfers: dict[int, int],
        satisfaction: dict[VoterGroup, Decimal],
        groups: dict[VoterGroup, voters.GroupVote] | None = None,
        not_voted: Decimal = Decimal(0),
    ) -> None:
        tickets: dict[str, dict[str, object]] = {}
        for party in running:
            candidate, vice = election.effective_ticket(self.state, party)
            tickets[str(party.id)] = {
                "candidate_id": candidate,
                "vice_id": vice,
                "abbr": party.abbr,
                "name": party.name,
                "color": party.color,
                "is_computer": party.is_computer,
                "candidate_name": party.candidate_name,
                "promises": [promises.to_payload(p) for p in party.promises],
            }
        donations: dict[int, Decimal] = {}
        for donation in self.state.donations:
            donations[donation.party_id] = (
                donations.get(donation.party_id, Decimal(0)) + donation.amount
            )
        self._emit(
            GovernmentEventType.ELECTION_ROUND,
            today,
            cycle=cycle.index,
            round=round_number,
            tickets=tickets,
            points={str(k): str(v) for k, v in points.items()},
            shares={str(k): str(v) for k, v in shares.items()},
            finalists=finalists,
            winner_id=winner,
            transfers={str(k): v for k, v in transfers.items()},
            donations={str(k): str(v) for k, v in donations.items()},
            winner_satisfaction={
                g.value: str(v.quantize(approval_rules.SATISFACTION_PRECISION))
                for g, v in satisfaction.items()
            },
            groups={
                g.value: {
                    "shares": {str(k): str(v) for k, v in gv.shares.items()},
                    "undecided": str(gv.undecided),
                }
                for g, gv in (groups or {}).items()
            },
            not_voted=str(not_voted),
        )
        self._notice(GovernmentNoticeKind.ELECTION_RESULT)
        headline = self.round_headline(self.state.results[-1], self._people)
        if headline is not None:
            self._on_news(today, headline)

    def round_headline(
        self, result: RoundResult, people: Mapping[int, PlayerDTO]
    ) -> Headline | None:
        """
        A manchete do turno, montada só do resultado gravado: a publicação no jornal e o
        painel chegam à mesma frase em qualquer dia da partida.
        """
        if result.winner_id is None:
            if len(result.finalists) != 2:
                return None
            runoff = self.cycle(result.cycle).runoff
            return headlines.runoff_called(
                [(result.tickets[f].abbr, result.shares[f]) for f in result.finalists],
                runoff,
                seed=self._headline_seed(result.day, runoff),
            )
        ticket = result.tickets[result.winner_id]
        person = (
            people.get(ticket.candidate_id) if ticket.candidate_id is not None else None
        )
        return headlines.round_won(
            result.round,
            person.nickname if person else ticket.candidate_name or ticket.abbr,
            ticket.abbr,
            result.shares[result.winner_id],
            self._turned_from(result),
            seed=self._headline_seed(result.day, result.round, result.winner_id),
        )

    def _turned_from(self, result: RoundResult) -> str | None:
        """Num 2º turno virado, a sigla de quem liderou o 1º turno e perdeu; nulo quando o líder venceu."""
        first = next(
            (r for r in self.state.results if r.cycle == result.cycle and r.round == 1),
            None,
        )
        if result.round != 2 or len(result.finalists) != 2 or first is None:
            return None
        leader = max(
            result.finalists, key=lambda f: (first.points.get(f, Decimal(0)), -f)
        )
        return result.tickets[leader].abbr if leader != result.winner_id else None

    def _start_term(
        self, today: date, people: dict[int, PlayerDTO], incoming: Term
    ) -> None:
        """A posse de `incoming`: o legado do mandato que sai, a troca do governo em vigor, o aviso e a manchete."""
        # O presidente do mandato que acaba, lido antes de a posse trocar o mandato em curso
        out = self.president()
        # O legado é pago com a aprovação e o presidente do mandato que acaba: a posse
        # seguinte zera as duas
        self._pay_legacy(today)
        self._emit(
            GovernmentEventType.TERM_STARTED,
            today,
            party_id=incoming.party_id,
            president_id=incoming.president_id,
            vice_id=incoming.vice_id,
            consecutive=incoming.consecutive,
        )
        president = people.get(incoming.president_id) if incoming.president_id else None
        # Sem reeleição o ex-presidente retoma o que a posse dele congelou, antes da posse do sucessor
        if out is not None and (president is None or president.id != out.id):
            self._on_leave_office(out, today)
        if president is not None:
            self._on_office(president, today)
        party = self.state.parties.get(incoming.party_id) if incoming.party_id else None
        # O aviso da posse leva o nome do presidente: o computador usa o nome da chapa, o jogador o apelido
        name = president.nickname if president else None
        if party is not None and party.is_computer:
            name = party.candidate_name
        self._notice(GovernmentNoticeKind.TERM_STARTED)
        if name is not None:
            self._on_news(
                today,
                headlines.term_started(
                    name,
                    party.abbr if party else None,
                    self.term_end(),
                    seed=self._headline_seed(today, name),
                ),
            )
        self._announce_house_seated(today, party)

    def _pay_legacy(self, today: date) -> None:
        """O mandato que acaba em fim normal paga ao presidente o legado dos meses fechados; o impeachment não paga."""
        out = self.president()
        approvals = self.state.approvals
        salaries = presidency.legacy_salaries(approvals)
        if out is None or salaries <= 0:
            return
        amount = self._on_legacy(out, salaries)
        if amount <= 0:
            return
        term = required(self.state.term)
        self._on_news(
            today,
            headlines.legacy_paid(
                out.nickname,
                self._party_abbr(term.party_id),
                amount,
                presidency.average_approval(approvals),
                seed=self._headline_seed(today, out.id),
            ),
        )

    def _announce_house_seated(self, today: date, government: Party | None) -> None:
        """O Congresso eleito toma posse com o governo: a manchete diz quem tem a maior bancada e quanto o governo tem."""
        if not any(e.takes_office <= today for e in self.state.houses):
            return
        seated = self.state.house_on(today).seated
        if not seated:
            return
        biggest = max(seated, key=lambda b: (b.seats, -b.key))
        own = self.governing_bloc(today)
        self._on_news(
            today,
            headlines.house_seated(
                (biggest.abbr, biggest.seats),
                sum(b.seats for b in seated),
                (government.abbr, own.seats)
                if government is not None and own is not None
                else None,
                house.MAJORITY,
                seed=self._headline_seed(today, biggest.key),
            ),
        )

    def candidate_name(self, party: Party, candidate_id: int | None) -> str:
        """O nome na urna: o do computador vem da chapa, o do jogador é o apelido."""
        person = self._people.get(candidate_id) if candidate_id is not None else None
        if person is not None:
            return person.nickname
        return party.candidate_name or party.abbr

    def _tickets(self) -> list[tuple[str, str, str | None]]:
        """A chapa de cada partido que concorre: sigla, candidato e vice."""
        tickets = []
        for party in self.running_parties():
            candidate, vice = election.effective_ticket(self.state, party)
            vice_person = self._people.get(vice) if vice is not None else None
            tickets.append(
                (
                    party.abbr,
                    self.candidate_name(party, candidate),
                    vice_person.nickname if vice_person else None,
                )
            )
        return tickets

    def _running(self) -> list[Party]:
        return [p for p in self.state.parties.values() if election.runs(self.state, p)]

    def _ensure_computers(self, today: date) -> None:
        """Os três partidos do computador estão sempre na disputa, cada um com as bandeiras dele."""
        while len(self.state.computer_parties()) < len(COMPUTER_PARTIES):
            spec = election.next_computer_party(self.state)
            if spec is None:
                return
            self._emit(
                GovernmentEventType.COMPUTER_PARTY_ADDED,
                today,
                party_id=self.state.next_party_id,
                name=spec.name,
                abbr=spec.abbr,
                candidate_name=spec.candidate,
                flags=[v.value for v in spec.flags],
            )

    # Regras de quem pode agir

    def _ensure_person(self, player: PlayerDTO) -> None:
        if player.kind == PlayerKind.BOT:
            raise ForbiddenError("Bot não participa de partido.")

    def _ensure_without_party(self, player: PlayerDTO) -> None:
        if self.state.party_of(player.id) is not None:
            raise ConflictError("Você já está em um partido. Saia dele antes.")

    def _ensure_membership_open(self) -> None:
        if self.state.runoff is not None:
            raise ConflictError("Entre os turnos só dá para doar.")

    def _party(self, party_id: int) -> Party:
        party = self.state.parties.get(party_id)
        if party is None:
            raise NotFoundError("Partido não encontrado.")
        return party

    def _my_party(self, player: PlayerDTO) -> Party:
        party = self.state.party_of(player.id)
        if party is None:
            raise ConflictError("Você não está em nenhum partido.")
        return party

    def _members_of(self, party: Party | None) -> list[PlayerDTO]:
        """Os jogadores filiados ao partido que estão na partida."""
        if party is None:
            return []
        return [self._people[uid] for uid in party.members if uid in self._people]

    def _founded_party(self, player: PlayerDTO) -> Party:
        party = self._my_party(player)
        if party.founder_id != player.id:
            raise ForbiddenError("Só a fundadora do partido faz isso.")
        return party

    # Eventos e avisos

    def _emit(
        self, event_type: GovernmentEventType, day: date, **payload: object
    ) -> None:
        event = GovernmentEventDTO(
            simulation_id=self._settings.id,
            event_type=event_type,
            payload=payload,
            event_date=day,
        )
        with unit_of_work():
            repository.government.insert(event)
            # O `apply` que falha deixa o estado pela metade: a memória volta com o banco
            on_rollback(partial(self._restore_state, self.state.today))
            apply(self.state, event)
        if self._on_change is not None and not self._ticking:
            self._on_change()

    def _restore_state(self, day: date | None) -> None:
        """
        Refaz o estado pelos eventos que o banco guarda, como ao abrir a partida. Cada
        evento desfeito chama uma vez, porque um savepoint e a unidade em volta dele
        voltam a pontos diferentes, e o dia que fica é o mais antigo entre as chamadas.
        """
        today = self.state.today
        self.state = replay(repository.government.get_events(self._settings.id))
        if day is not None and today is not None:
            self.state.advance(min(day, today))
        self._read_measures()

    def _read_measures(self) -> None:
        """Refaz o que o livro deriva das medidas do estado: a política, o gasto e os efeitos deles."""
        self._timeline = PolicyTimeline(self.state.measures.values())
        self._spending = SpendingTimeline(self.state.measures.values())
        self._economy.update(self.state.measures.values())

    def _notice(
        self,
        kind: GovernmentNoticeKind,
        actor: PlayerDTO | None = None,
        *,
        target: PlayerDTO | None = None,
        party_abbr: str | None = None,
        amount: Decimal | None = None,
        accepted: bool | None = None,
        measure_title: str | None = None,
        yes: int | None = None,
        no: int | None = None,
        defected: int | None = None,
        effective: date | None = None,
        tickers: list[str] | None = None,
        months_below_floor: int | None = None,
        approval: int | None = None,
        previous_approval: int | None = None,
        groups_approved: list[VoterGroup] | None = None,
        groups_reproved: list[VoterGroup] | None = None,
        ticket_deadline: date | None = None,
        first_round: date | None = None,
        campaign_action: CampaignActionKind | None = None,
        group: VoterGroup | None = None,
        rival_abbr: str | None = None,
        seats_before: int | None = None,
        seats_after: int | None = None,
        broken_by_ally: bool | None = None,
        federation_name: str | None = None,
        partner_abbr: str | None = None,
        requested_by: str | None = None,
        support: Decimal | None = None,
        rejection: Decimal | None = None,
        band: DiceBand | None = None,
        roll: int | None = None,
        received: bool | None = None,
        ministry: Ministry | None = None,
        to: Iterable[PlayerDTO] | None = None,
    ) -> None:
        """
        Conta o fato à sala, ou só a `to` quando o aviso é de quem o recebe; o dado que o
        toast e o diálogo mostram vai no próprio aviso. Os painéis saem pelo `_emit` do fato.
        """
        payload = GovernmentUpdateEventDTO(
            kind=kind,
            ministry=ministry,
            actor=actor.nickname if actor else None,
            target=target.nickname if target else None,
            party_abbr=party_abbr,
            amount=amount,
            accepted=accepted,
            measure_title=measure_title,
            yes=yes,
            no=no,
            defected=defected,
            effective=effective,
            tickers=tickers,
            months_below_floor=months_below_floor,
            approval=approval,
            previous_approval=previous_approval,
            groups_approved=groups_approved,
            groups_reproved=groups_reproved,
            ticket_deadline=ticket_deadline,
            first_round=first_round,
            campaign_action=campaign_action,
            group=group,
            rival_abbr=rival_abbr,
            seats_before=seats_before,
            seats_after=seats_after,
            broken_by_ally=broken_by_ally,
            federation_name=federation_name,
            partner_abbr=partner_abbr,
            requested_by=requested_by,
            support=support,
            rejection=rejection,
            band=band,
            roll=roll,
            received=received,
        ).to_json()
        if to is None:
            notify("government_update", payload)
        else:
            for person in to:
                notify("government_update", payload, to=person.client_id)


def _key(item: PromiseRequest) -> tuple[MeasureKind, str | None, str | None]:
    return (item.kind, item.sector, item.segment)
