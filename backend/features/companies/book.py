"""As empresas dos jogadores: o que é delas sobre o `VentureMarket`, a fundação, as fábricas,
o plano e o fechamento do mês no mercado que elas disputam."""

from __future__ import annotations

import re
from collections import defaultdict
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass, replace
from datetime import date
from decimal import ROUND_DOWN, Decimal
from functools import cached_property, partial
from typing import TYPE_CHECKING
from uuid import UUID, uuid4

from backend.core import repository
from backend.core.dates import add_months, next_month_start
from backend.core.decorators.transactional_method import unit_of_work
from backend.core.dto.candle import CandleDTO
from backend.core.dto.company import (
    COMPANY_TICKER_PATTERN,
    CompanyDTO,
    CompanyFactoryRecordDTO,
    CompanyLiquidationDTO,
    CompanyMarketDTO,
    CompanyMonthRecordDTO,
    CompanyPlanDTO,
    CompanyPlanPreviewDTO,
    CompanyStateDTO,
    SupplyContractRecordDTO,
)
from backend.core.dto.player import PlayerDTO
from backend.core.dto.venture import FundAssemblyBlock, VentureAssemblyDTO
from backend.core.enum import (
    AssetClass,
    CashflowEventType,
    CompanySalesLimit,
    CompanySector,
    FundAssemblyAgenda,
    IndicatorSeries,
    NewsType,
    OrderAction,
    PlayerKind,
    SupplyContractStatus,
)
from backend.core.exceptions.http_exceptions import (
    ConflictError,
    NotFoundError,
    UnprocessableEntityError,
)
from backend.core.indicators import annual_index_rate, monthly_inflation_factor
from backend.core.money import CENT
from backend.core.periods import MONTHS_PER_YEAR
from backend.core.utils import format_money, subtract_business_days
from backend.core.venture_account import VentureCashEvents
from backend.features.companies import headlines
from backend.features.companies.contracts import SupplyLedger, other_side, supply_terms
from backend.features.companies.debt import CompanyDebt, DebtDesk
from backend.features.companies.market import (
    Economy,
    Offer,
    average_price,
    factory_capacity,
    factory_cost,
    factory_wages,
    market_share,
    market_units,
    material_price,
    material_ratio,
    quality_reference,
    quality_target,
    share_sales,
    weight,
)
from backend.features.companies.month import (
    CompanyState,
    Delivery,
    Factory,
    MonthCharges,
    MonthClose,
    MonthCosts,
    Production,
    Sale,
    capacity_of,
    close_factory,
    close_month,
    liquidate,
    produce,
    sales_limit,
    sell,
)
from backend.features.companies.rules import (
    CONTRACT_PRICE_BAND,
    FACTORY_BUILD_MONTHS,
    MIN_CAPITAL_SHARE,
)
from backend.features.companies.rules import tax_rate as sector_tax_rate
from backend.features.companies.supply import (
    Settlement,
    break_fine,
    can_supply,
    market_price,
    price_band,
    settle,
    valid_price,
)
from backend.features.fixed_income.accrual import redemption_date
from backend.features.ventures.assembly import block_message
from backend.features.ventures.founding import FIRST_NAV
from backend.features.ventures.investor_pool import InvestorPool
from backend.features.ventures.market import VentureMarket
from backend.features.ventures.payout import PER_QUOTA_STEP
from backend.features.ventures.room_money import STORED, count_contributions
from backend.features.ventures.rules import (
    AgendaRules,
    AssemblyStore,
    LeftoverClaim,
    Noun,
    QuotaGrant,
    VentureWords,
)
from backend.features.ventures.share_headlines import ShareHeadlines, ShareNews
from backend.features.ventures.shares import ShareListing
from backend.features.ventures.venture import Venture

if TYPE_CHECKING:
    from backend.features.economy.growth import MacroCourse
    from backend.features.notifications.news import Headline
    from backend.features.simulation.simulation_engine import SimulationEngine

WORDS = VentureWords(
    venture=Noun("empresa"),
    manager=Noun("dono", feminine=False),
    command=Noun("comando", feminine=False),
    quota="ação",
    quotas="ações",
    holder="acionista",
    holders="acionistas",
)

type Company = Venture[CompanyDTO, VentureAssemblyDTO]

# Acima disto a quantidade do contrato não cabe na coluna do banco
_MAX_CONTRACT_UNITS = 10**12


@dataclass(frozen=True)
class _Contender:
    """Uma empresa entrando no mês de um setor."""

    company_id: int
    sector: CompanySector
    plan: CompanyPlanDTO
    opening_cash: Decimal
    state: CompanyState
    # O dia em que se decide quais fábricas estão prontas
    on: date
    charges: MonthCharges
    # A alíquota sobre o lucro em vigor no dia do fechamento
    tax_rate: Decimal


@dataclass(frozen=True)
class _Outcome:
    """O mês de uma empresa e o que saiu do caixa para o material e a folha."""

    close: MonthClose
    material: Decimal
    wages: Decimal
    # As multas de entrega do mês, pagas e recebidas
    fines_paid: Decimal
    fines_received: Decimal
    # Quebra sem pagar as multas de entrega: o fornecedor que elas deixariam sem pagar as
    # contas, e o comprador sem caixa nem para a dele
    insolvent: bool


@dataclass(frozen=True)
class _Shipment:
    """O que saiu do estoque de uma empresa para os contratos dela no mês."""

    state: CompanyState
    sale: Sale
    settlements: tuple[tuple[SupplyContractRecordDTO, Settlement], ...]


def _ship(
    state: CompanyState,
    contracts: Sequence[SupplyContractRecordDTO],
    day: date,
    purses: dict[int, Decimal],
) -> _Shipment:
    """Entrega os contratos do estoque, na ordem dada, ao preço de cada um. `purses` é o caixa
    que cada comprador ainda tem para as entregas do mês, e cada uma gasta dele."""
    total = Sale()
    settlements = []
    for record in contracts:
        settlement = settle(
            supply_terms(record, day), state.stock_units, purses[record.buyer_id]
        )
        purses[record.buyer_id] -= settlement.paid
        state, sale = sell(state, settlement.delivered, record.price)
        total += sale
        settlements.append((record, settlement))
    return _Shipment(state, total, tuple(settlements))


def _insolvent(state: CompanyState) -> bool:
    """O caixa não pagou as contas ou não sobrou patrimônio."""
    return state.cash < 0 or state.equity <= 0


class CompanyBook:
    """As empresas dos jogadores. A ação vale o patrimônio por ação, e o estoque, o material e
    as fábricas, que não passam pela carteira, entram no balanço da conta como o que a
    empresa tem a receber.

    Um mercado por setor, dividido entre as empresas do setor e os concorrentes do
    computador, fecha no primeiro pregão do mês seguinte."""

    kind = PlayerKind.COMPANY
    asset_class = AssetClass.COMPANY
    words = WORDS
    assembly_dto = VentureAssemblyDTO
    contributes_when_listed = True
    replacement_bans_founding = False
    capital_events: tuple[CashflowEventType, CashflowEventType] = (
        CashflowEventType.COMPANY_CAPITAL_OUT,
        CashflowEventType.COMPANY_CAPITAL_IN,
    )
    cash_events = VentureCashEvents(
        offer_proceeds=CashflowEventType.COMPANY_OFFER_PROCEEDS,
        maker_subscription=CashflowEventType.COMPANY_MAKER_SUBSCRIPTION,
        subscription=CashflowEventType.COMPANY_SUBSCRIPTION,
        buyback=CashflowEventType.COMPANY_BUYBACK,
    )

    def __init__(
        self,
        simulation_id: int,
        engine: SimulationEngine,
        *,
        starting_cash: Decimal,
        start_date: date,
        participants: Callable[[], list[PlayerDTO]],
        invested: Callable[[], Mapping[int, Decimal]],
        macro: MacroCourse,
        fund_accounts: Callable[[], list[UUID]],
        investor_pool: InvestorPool,
        grows_investor_pool: bool,
        fund_operators: Callable[[UUID], list[int]],
        desk: DebtDesk,
        publish: Callable[[date, Headline], None] | None = None,
        changed: Callable[[], None] | None = None,
        on_month_closed: Callable[[Sequence[Company], date], None] | None = None,
    ) -> None:
        self._simulation_id = simulation_id
        # Quem decide com o mês fechado, antes de o plano marcado passar a valer: recebe as
        # empresas que fecharam de pé e o último dia do mês
        self._on_month_closed = on_month_closed
        self._engine = engine
        self._starting_cash = starting_cash
        self._start_date = start_date
        # O aportado de cada pessoa e bot, que dá o tamanho do mercado dos setores
        self._invested = invested
        self._macro = macro
        self._fund_accounts = fund_accounts
        # O dinheiro dos investidores de fora da sala, que cresce na virada do mês por quem
        # roda primeiro: as gestoras, senão os bancos, senão as empresas
        self._investor_pool = investor_pool
        self._grows_investor_pool = grows_investor_pool
        self.shares = ShareListing[Company](
            investor_pool, lambda: engine.current_date, self.months
        )
        self._changed = changed
        # O PIB real acumulado, com quantos meses fechados entraram nele
        self._real_index = (0, Decimal(1))
        # As fábricas abertas de cada empresa e os meses fechados dela, pelo id
        self._factories: dict[int, dict[int, CompanyFactoryRecordDTO]] = {}
        self._months: dict[int, list[CompanyMonthRecordDTO]] = {}
        self.market: VentureMarket[Company] = VentureMarket(
            simulation_id, engine, self, participants, publish
        )
        repository.company.drop_months_from(simulation_id, self.market.resume_date())
        self.contracts = SupplyLedger(simulation_id)
        self.public = repository.company.market(simulation_id) or CompanyMarketDTO()
        self.debt = CompanyDebt(self, desk, fund_operators, investor_pool)
        for terms in repository.company.of_simulation(simulation_id):
            months = repository.company.months(terms.id)
            self._months[terms.id] = months
            self.debt.book_interest(
                terms.id, sum((m.interest for m in months), Decimal(0))
            )
            if terms.broken_on is not None:
                self.market.retire(terms)
                continue
            # A ação vale o patrimônio desde a retomada, antes do primeiro pregão dela
            company = self._load(terms)
            self.debt.publish_grade(company)
            self.market.publish_balances(company)
            self.market.revalue(company)

    # =========================
    # Consultas
    # =========================

    @property
    def client_ids(self) -> list[UUID]:
        return self.market.client_ids

    @property
    def engine(self) -> SimulationEngine:
        return self._engine

    @property
    def base_capital(self) -> Decimal:
        """O capital da data-base, de que saem o preço e a capacidade de uma fábrica."""
        return MIN_CAPITAL_SHARE * self._starting_cash

    @property
    def minimum_capital(self) -> Decimal:
        """O capital mínimo para fundar: uma parte do caixa inicial da sala, que pague pelo
        menos uma ação e a primeira fábrica."""
        economy = self.economy(self._engine.current_date)
        return max(
            self.base_capital, FIRST_NAV, factory_cost(self.base_capital, economy)
        )

    @cached_property
    def start_dollar(self) -> Decimal:
        """O dólar da data-base; a fonte dele é ligada depois de o motor nascer."""
        return self._engine.dollar_on(self._start_date)

    @cached_property
    def factory_capacities(self) -> dict[CompanySector, int]:
        """Quantas unidades por mês uma fábrica de cada setor produz."""
        return {
            sector: factory_capacity(sector, self.base_capital, self.start_dollar)
            for sector in CompanySector
        }

    def economy(self, day: date) -> Economy:
        """O que a economia de `day` diz aos setores."""
        macro = self._macro.latest(day)
        return Economy(
            unemployment=macro.unemployment,
            selic=annual_index_rate(IndicatorSeries.SELIC, day),
            ipca=annual_index_rate(IndicatorSeries.IPCA, day),
            gdp=macro.growth,
            dollar=self._engine.dollar_on(day),
            start_dollar=self.start_dollar,
            price_index=monthly_inflation_factor(self._start_date, day),
            real_index=self._real_growth(day),
        )

    def _real_growth(self, day: date) -> Decimal:
        """Quanto o PIB real acumulou nos meses fechados desde a data-base."""
        months = self._macro.months_until(day)
        counted, index = self._real_index
        if len(months) < counted:
            counted, index = 0, Decimal(1)
        for month in months[counted:]:
            index *= (1 + month.growth) ** (Decimal(1) / MONTHS_PER_YEAR)
        self._real_index = (len(months), index)
        return index.quantize(STORED)

    def market_base(self, economy: Economy) -> Decimal:
        """O tamanho do mercado agora, em reais da data-base: o contado no último fechamento e
        o que a sala aportou depois dele."""
        new, _ = count_contributions(self.public.counted, self._invested())
        return self.public.total + (new / economy.price_index).quantize(STORED)

    def audience_of(self, client_id: UUID) -> tuple[tuple[UUID, ...], int] | None:
        """A conta de uma empresa é do negócio dela: o dono a acompanha pelo painel, e o caixa
        dela não tem destinatário; nulo nas demais contas."""
        company = self.market.of_client(client_id)
        if company is not None:
            return (), company.terms.id
        return next(
            (
                ((), terms.id)
                for terms in self.market.closed.values()
                if terms.client_id == client_id
            ),
            None,
        )

    def of_client(self, client_id: UUID) -> Company | None:
        return self.market.of_client(client_id)

    def holder_accounts(self) -> list[UUID]:
        """As contas que podem ter debênture de empresa na carteira."""
        players = [player.client_id for player in self.market.participants()]
        return players + self._fund_accounts()

    def closed(self, ticker: str) -> CompanyDTO | None:
        """A empresa que quebrou e tinha este ticker."""
        return next(
            (terms for terms in self.broken if terms.ticker == ticker),
            None,
        )

    @property
    def broken(self) -> list[CompanyDTO]:
        return [
            terms
            for terms in self.market.closed.values()
            if isinstance(terms, CompanyDTO)
        ]

    @property
    def everyone(self) -> list[CompanyDTO]:
        """As empresas em atividade e, depois delas, as que quebraram."""
        return [
            *(company.terms for company in self.market.ventures.values()),
            *self.broken,
        ]

    def terms_of(self, company_id: int) -> CompanyDTO:
        """A empresa de `company_id`, em atividade ou quebrada."""
        terms = next((t for t in self.everyone if t.id == company_id), None)
        if terms is None:
            raise NotFoundError("Empresa não encontrada")
        return terms

    def last_month(self, company_id: int) -> CompanyMonthRecordDTO | None:
        months = self.months(company_id)
        return months[-1] if months else None

    def months(self, company_id: int) -> Sequence[CompanyMonthRecordDTO]:
        """Os meses fechados da empresa, do mais antigo ao mais novo."""
        return self._months.get(company_id, ())

    def sector_shares(self, sector: CompanySector) -> dict[date, dict[int, Decimal]]:
        """A fatia de cada empresa do setor em cada mês fechado, as quebradas incluídas."""
        shares: dict[date, dict[int, Decimal]] = {}
        for terms in self.everyone:
            if terms.sector is sector:
                for month in self.months(terms.id):
                    shares.setdefault(month.month, {})[terms.id] = month.market_share
        return shares

    def factories(self, company: Company) -> list[CompanyFactoryRecordDTO]:
        return list(self._factories[company.terms.id].values())

    def state(self, company: Company) -> CompanyState:
        """O que a empresa tem agora, com o caixa que as ordens dela seguram."""
        data = company.terms.state
        client_id = company.account.client_id
        return CompanyState(
            cash=self._engine.get_cash(client_id)
            + self._engine.broker.reserved_cash_of(client_id),
            stock_units=data.stock_units,
            stock_value=data.stock_value,
            material_units=data.material_units,
            material_value=data.material_value,
            quality=data.quality,
            tax_loss=data.tax_loss,
            factories=tuple(
                Factory(
                    record.factory_id,
                    record.opened_on,
                    record.ready_on,
                    record.cost,
                    data.book_values[record.factory_id],
                )
                for record in self.factories(company)
            ),
            debt=self.debt.debt(company.terms.id),
        )

    # =========================
    # Fundação, aporte e plano
    # =========================

    def found(
        self,
        *,
        ticker: str,
        name: str,
        sector: CompanySector,
        founder: PlayerDTO,
        capital: Decimal,
    ) -> Company:
        """Funda a empresa com o capital do dono e compra a primeira fábrica, já pronta: toda
        recusa vem antes de o primeiro registro nascer."""
        if not re.fullmatch(COMPANY_TICKER_PATTERN, ticker):
            raise UnprocessableEntityError(
                "O ticker de uma empresa é quatro letras e o 3"
            )
        if self.market.runs_a_venture(founder.id):
            raise ConflictError("Você já tem uma empresa")
        today = self._engine.current_date
        until = self.market.founding.blocked_until(founder.id, today)
        if until is not None:
            raise ConflictError(
                f"Você só pode fundar outra empresa em {until:%d/%m/%Y}"
            )
        if capital < self.minimum_capital:
            raise UnprocessableEntityError(
                "O capital mínimo de uma empresa é "
                f"{format_money(self.minimum_capital)}"
            )
        if self.factory_capacities[sector] <= 0:
            raise UnprocessableEntityError(
                "O saldo inicial desta partida é baixo demais para uma fábrica deste setor"
            )
        if self._engine.get_cash(founder.client_id) < capital:
            raise UnprocessableEntityError("Caixa insuficiente para integralizar")

        economy = self.economy(today)
        cost = factory_cost(self.base_capital, economy)
        with unit_of_work():
            stock = self.market.founding.claim_stock(ticker, name)
            terms = repository.company.create(
                simulation_id=self._simulation_id,
                stock=stock,
                client_id=uuid4(),
                founder_player_id=founder.id,
                manager_since=today,
                sector=sector,
                plan=self._initial_plan(sector, economy),
                state=CompanyStateDTO(founded_on=today),
            )
            company = self._load(terms)
            self.market.founding.contribute(company, founder.client_id, capital, {})
            self._buy_factory(company, today, today, cost)
            self._set_state(
                company,
                opening_cash=self._engine.get_cash(company.account.client_id),
            )
            self.record(company)
        return company

    def _initial_plan(self, sector: CompanySector, economy: Economy) -> CompanyPlanDTO:
        """O preço médio do setor, a produção na capacidade da fábrica, o gasto que sustenta a
        qualidade média e nenhuma retirada."""
        capacity = self.factory_capacities[sector]
        return CompanyPlanDTO(
            price=average_price(sector, economy).quantize(CENT),
            production=capacity,
            quality_budget=quality_reference(sector, capacity, economy).quantize(CENT),
            payout=Decimal(0),
        )

    def contribute(self, company: Company, owner: UUID, amount: Decimal) -> Decimal:
        """O aporte em caixa do dono, a qualquer momento; devolve as ações emitidas a ele."""
        return self.market.founding.contribute(company, owner, amount, {})

    def change_plan(self, company: Company, plan: CompanyPlanDTO) -> None:
        """Marca o plano do mês seguinte; o plano igual ao de agora desfaz a marcação."""
        company.terms = company.terms.model_copy(
            update={"next_plan": None if plan == company.terms.plan else plan}
        )
        self.market.save(company)

    # =========================
    # Fábricas
    # =========================

    def open_factory(self, company: Company) -> None:
        """Compra uma fábrica nova, que fica pronta depois da obra."""
        today = self._engine.current_date
        cost = factory_cost(self.base_capital, self.economy(today))
        if self._engine.get_cash(company.account.client_id) < cost:
            raise UnprocessableEntityError(
                f"O caixa da empresa não paga a fábrica, que custa {format_money(cost)}"
            )
        with unit_of_work():
            self._buy_factory(
                company, today, add_months(today, FACTORY_BUILD_MONTHS), cost
            )
            self.record(company)

    def _buy_factory(
        self, company: Company, today: date, ready_on: date, cost: Decimal
    ) -> None:
        company_id = company.terms.id
        record = repository.company.add_factory(
            company_id, opened_on=today, ready_on=ready_on, cost=cost
        )
        self._factories[company_id][record.factory_id] = record
        self._set_state(
            company,
            book_values={
                **company.terms.state.book_values,
                record.factory_id: record.cost,
            },
        )
        self._move(
            company.account.client_id,
            -cost,
            CashflowEventType.COMPANY_FACTORY_BUILT,
        )

    def close_factory(self, company: Company, factory_id: int) -> None:
        """Vende a fábrica por parte do valor contábil e paga a rescisão. A fábrica pronta
        ainda produz e tem folha até o fim do mês."""
        record = self._factories[company.terms.id].get(factory_id)
        if record is None:
            raise NotFoundError("Fábrica não encontrada")
        today = self._engine.current_date
        sector = company.terms.sector
        wages = factory_wages(
            sector, self.factory_capacities[sector], self.economy(today)
        )
        _, closing = close_factory(self.state(company), factory_id, wages, today)
        client_id = company.account.client_id
        if self._engine.get_cash(client_id) + closing.refund < closing.severance:
            raise UnprocessableEntityError(
                "O caixa da empresa não paga a rescisão, de "
                f"{format_money(closing.severance)}"
            )
        data = company.terms.state
        operating = record.ready_on <= self._month_day(company, today)
        with unit_of_work():
            repository.company.close_factories([factory_id], today)
            del self._factories[company.terms.id][factory_id]
            self._set_state(
                company,
                book_values={
                    key: value
                    for key, value in data.book_values.items()
                    if key != factory_id
                },
                closing=data.closing + operating,
                write_off=data.write_off + closing.write_off,
                severance=data.severance + closing.severance,
            )
            self._move(
                client_id, closing.refund, CashflowEventType.COMPANY_FACTORY_CLOSED
            )
            self._move(
                client_id, -closing.severance, CashflowEventType.COMPANY_SEVERANCE
            )
            self.record(company)

    # =========================
    # Contratos de fornecimento
    # =========================

    def propose_contract(
        self, company: Company, partner_id: int, price: Decimal, units: int
    ) -> Company:
        """Propõe um contrato à outra empresa, de um lado ou do outro, e devolve quem
        recebe a proposta."""
        partner = self.market.by_id(partner_id)
        supplier, buyer = (
            (company, partner)
            if company.terms.sector is CompanySector.INDUSTRY
            else (partner, company)
        )
        if not can_supply(supplier.terms.sector, buyer.terms.sector):
            raise UnprocessableEntityError(
                "Só a indústria fornece, e só ao varejo e à construtora"
            )
        today = self._engine.current_date
        self._ensure_contract_price(price, today)
        if units > _MAX_CONTRACT_UNITS:
            raise UnprocessableEntityError("A quantidade por mês é grande demais")
        self.contracts.propose(
            supplier_id=supplier.terms.id,
            buyer_id=buyer.terms.id,
            proposed_by_id=company.terms.id,
            price=price,
            units_per_month=units,
            today=today,
        )
        return partner

    def accept_contract(self, company: Company, contract_id: int) -> Company:
        """Aceita a proposta recebida, com o preço ainda na faixa, e devolve quem a fez."""
        record = self.contracts.proposal(company.terms.id, contract_id)
        if record.proposed_by_id == company.terms.id:
            raise ConflictError("Quem aceita a proposta é a outra ponta")
        today = self._engine.current_date
        self._ensure_contract_price(record.price, today)
        self.contracts.accept(record, today)
        return self.market.by_id(record.proposed_by_id)

    def refuse_contract(self, company: Company, contract_id: int) -> Company:
        """Recusa a proposta recebida ou retira a que a empresa fez; devolve a outra ponta."""
        record = self.contracts.proposal(company.terms.id, contract_id)
        self.contracts.close(
            [record], SupplyContractStatus.REFUSED, self._engine.current_date
        )
        return self.market.by_id(other_side(record, company.terms.id))

    def break_contract(self, company: Company, contract_id: int) -> None:
        """Rompe o contrato: a multa sai do caixa na hora, vai para a outra ponta e entra no
        lucro do mês das duas."""
        record = self.contracts.active(company.terms.id, contract_id)
        today = self._engine.current_date
        fine = break_fine(supply_terms(record, today))
        client_id = company.account.client_id
        if self._engine.get_cash(client_id) < fine:
            raise UnprocessableEntityError(
                f"O caixa da empresa não paga a multa, de {format_money(fine)}"
            )
        other = self.market.by_id(other_side(record, company.terms.id))
        with unit_of_work():
            self.contracts.close([record], SupplyContractStatus.BROKEN, today)
            self._move(client_id, -fine, CashflowEventType.COMPANY_FINE_PAID)
            self._move(
                other.account.client_id, fine, CashflowEventType.COMPANY_FINE_RECEIVED
            )
            for side, paid in ((company, fine), (other, -fine)):
                self._set_state(side, break_fines=side.terms.state.break_fines + paid)
                self.record(side)

    def _ensure_contract_price(self, price: Decimal, today: date) -> None:
        economy = self.economy(today)
        if valid_price(price, economy):
            return
        low, high = price_band(economy)
        raise UnprocessableEntityError(
            f"O preço do contrato fica entre {format_money(low)} e {format_money(high)}, "
            f"a até {CONTRACT_PRICE_BAND:.0%} do de mercado "
            f"({format_money(market_price(economy))})"
        )

    # =========================
    # Mercado do mês
    # =========================

    def preview(self, company: Company, plan: CompanyPlanDTO) -> CompanyPlanPreviewDTO:
        """O que `plan` faria no mês de hoje, com as outras empresas no plano delas."""
        today = self._engine.current_date
        economy = self.economy(today)
        contenders = []
        for other in self.market.ventures.values():
            # O mês inteiro custa o juro inteiro da dívida de hoje
            company_id = other.terms.id
            contender = self._contender(
                other,
                plan if other is company else other.terms.plan,
                today,
                max(
                    self.debt.monthly_interest(company_id),
                    self.debt.interest_due(company_id),
                ),
            )
            contenders.append(
                replace(contender, opening_cash=contender.state.cash)
                if other is company
                else contender
            )
        outcomes = self._compete(contenders, economy, self.market_base(economy), today)
        month = outcomes[company.terms.id].close.month
        return CompanyPlanPreviewDTO(
            sold=month.sold,
            stock_units=month.stock_units,
            revenue=month.revenue,
            profit=month.profit,
            cash_change=month.cash_change,
            limit=month.limit,
        )

    def _month_day(self, company: Company, day: date) -> date:
        """O dia que decide as fábricas prontas no mês de `day`: o primeiro dele, ou o da
        fundação no mês em que a empresa nasce."""
        return max(day.replace(day=1), company.terms.state.founded_on)

    def month_costs(self, sector: CompanySector, economy: Economy) -> MonthCosts:
        capacity = self.factory_capacities[sector]
        return MonthCosts(
            material_ratio=material_ratio(sector),
            material_price=material_price(sector, economy),
            factory_wages=factory_wages(sector, capacity, economy),
            factory_capacity=capacity,
        )

    def _contender(
        self, company: Company, plan: CompanyPlanDTO, day: date, interest: Decimal
    ) -> _Contender:
        """A empresa no mês de `day`, com `interest` de juro a lançar nele."""
        data = company.terms.state
        state = self.state(company)
        on = self._month_day(company, day)
        # As fábricas prontas fechadas no mês seguem produzindo nele, já fora do balanço
        closed = tuple(
            Factory(-number, date.min, date.min, Decimal(0), Decimal(0))
            for number in range(1, data.closing + 1)
        )
        return _Contender(
            company_id=company.terms.id,
            sector=company.terms.sector,
            plan=plan,
            opening_cash=data.opening_cash,
            # O fechamento soma o juro do mês à dívida, que entra sem ele
            state=replace(
                state,
                factories=(*state.factories, *closed),
                debt=state.debt - interest,
            ),
            on=on,
            charges=MonthCharges(
                interest=interest,
                break_fines=data.break_fines,
                write_off=data.write_off,
                severance=data.severance,
            ),
            tax_rate=self.tax_rate(company.terms.sector, day),
        )

    def tax_rate(self, sector: CompanySector, day: date) -> Decimal:
        """A alíquota sobre o lucro das empresas do setor no dia."""
        return sector_tax_rate(sector, self._engine.tax_policy_on(day))

    def _compete(
        self,
        contenders: Sequence[_Contender],
        economy: Economy,
        base: Decimal,
        day: date,
    ) -> dict[int, _Outcome]:
        """O mês de cada empresa, pelo id: cada setor produz, entrega os contratos em vigor em
        `day`, divide o mercado dele com o que sobra e fecha."""
        outcomes: dict[int, _Outcome] = {}
        present = {c.company_id for c in contenders}
        contracts = [
            record
            for record in self.contracts.in_force(day)
            if record.supplier_id in present and record.buyer_id in present
        ]
        # O que cada comprador recebe dos fornecedores no mês
        deliveries: defaultdict[int, list[Delivery]] = defaultdict(list)
        # As multas de entrega que cada empresa recebe da outra ponta
        compensation: defaultdict[int, Decimal] = defaultdict(Decimal)
        # A multa que o comprador já pagou na entrega, e quem não teve caixa para ela
        buyer_fines: defaultdict[int, Decimal] = defaultdict(Decimal)
        broke: set[int] = set()
        purses = {c.company_id: c.state.cash for c in contenders}
        # A indústria fecha antes: a entrega do mês já entra na produção de quem compra
        for sector in sorted(
            CompanySector, key=lambda s: s is not CompanySector.INDUSTRY
        ):
            rivals = [c for c in contenders if c.sector is sector]
            if not rivals:
                continue
            costs = self.month_costs(sector, economy)
            made = [
                produce(c.state, c.plan, costs, c.on, deliveries[c.company_id])
                for c in rivals
            ]
            shipments = [
                _ship(
                    state,
                    [r for r in contracts if r.supplier_id == rival.company_id],
                    day,
                    purses,
                )
                for rival, (state, _) in zip(rivals, made, strict=True)
            ]
            for rival, shipment in zip(rivals, shipments, strict=True):
                for record, settlement in shipment.settlements:
                    compensation[rival.company_id] += settlement.buyer_fine
                    buyer_fines[record.buyer_id] += settlement.buyer_fine
                    if settlement.buyer_broke:
                        broke.add(record.buyer_id)
            units = market_units(sector, base, economy)
            average = average_price(sector, economy)
            sold = share_sales(
                units,
                [
                    Offer(
                        weight(
                            sector, shipment.state.quality, rival.plan.price, average
                        ),
                        shipment.state.stock_units,
                    )
                    for rival, shipment in zip(rivals, shipments, strict=True)
                ],
            )
            for rival, (produced, production), shipment, share in zip(
                rivals, made, shipments, sold, strict=True
            ):
                state, market_sale = sell(shipment.state, share, rival.plan.price)
                state = replace(
                    state,
                    factories=tuple(f for f in state.factories if f.factory_id > 0),
                )
                close_with = partial(
                    self._close_contender,
                    rival,
                    state,
                    production,
                    shipment.sale + market_sale,
                    capacity_of(rival.state, costs, rival.on),
                    economy,
                    market_share(market_sale.units, units),
                    sales_limit(
                        production, shipment.state.stock_units, market_sale.units
                    ),
                )
                fines = sum((s.fine for _, s in shipment.settlements), Decimal(0))
                paid = buyer_fines[rival.company_id]
                received = compensation[rival.company_id]
                close = close_with(fines + paid - received)
                # O fornecedor que quebra não paga multa: o contrato acaba com ele
                insolvent = fines > 0 and _insolvent(close.state)
                if insolvent:
                    fines = Decimal(0)
                    close = close_with(paid - received)
                for record, settlement in shipment.settlements:
                    deliveries[record.buyer_id].append(
                        Delivery(settlement.delivered, record.price)
                    )
                    if not insolvent:
                        compensation[record.buyer_id] += settlement.fine
                outcomes[rival.company_id] = _Outcome(
                    close=close,
                    material=rival.state.cash - produced.cash - production.wages,
                    wages=production.wages,
                    fines_paid=fines + paid,
                    fines_received=received,
                    insolvent=insolvent or rival.company_id in broke,
                )
        return outcomes

    def _close_contender(
        self,
        rival: _Contender,
        state: CompanyState,
        production: Production,
        sale: Sale,
        capacity: int,
        economy: Economy,
        share: Decimal,
        limit: CompanySalesLimit,
        fines: Decimal,
    ) -> MonthClose:
        """Fecha o mês de quem já produziu e vendeu, com `fines` de multas de entrega, as
        pagas menos as recebidas."""
        charges = replace(rival.charges, fines=fines)
        opening = replace(rival.state, cash=rival.opening_cash)
        # A qualidade gasta só o que sobra do caixa depois das contas do mês
        spare = close_month(
            opening,
            state,
            rival.plan.model_copy(
                update={"quality_budget": Decimal(0), "payout": Decimal(0)}
            ),
            production,
            sale,
            rival.on,
            Decimal(0),
            charges,
            tax_rate=rival.tax_rate,
        ).state.cash
        budget = max(Decimal(0), min(rival.plan.quality_budget, spare)).quantize(
            CENT, ROUND_DOWN
        )
        reference = quality_reference(rival.sector, capacity, economy)
        return close_month(
            opening,
            state,
            rival.plan.model_copy(update={"quality_budget": budget}),
            production,
            sale,
            rival.on,
            quality_target(budget, reference),
            charges,
            share,
            limit,
            tax_rate=rival.tax_rate,
        )

    # =========================
    # Pregão
    # =========================

    def on_open(self, today: date) -> None:
        """A dívida rende e vence, a virada do mês fecha o anterior; todo pregão leva o
        patrimônio por ação ao dia."""
        self.debt.on_open(today)
        previous = subtract_business_days(today, 1)
        if previous.month != today.month:
            if self._grows_investor_pool:
                self._investor_pool.close_month(today)
            self._close_month(previous, today)
        for company in list(self.market.ventures.values()):
            self.market.publish_balances(company)
            self.market.open_day(company, today)

    def on_close(self, today: date) -> list[CandleDTO]:
        """Fecha o pregão das ações listadas, com a sobra das emissões, a assembleia e a
        recompra, e grava o bolso dos investidores; devolve as velas do dia."""
        # A empresa sem patrimônio sai antes: a quebrada não conclui votação hoje
        self.break_companies(
            [
                company
                for company in self.market.ventures.values()
                if self.market.bankruptcy.insolvent(company)
            ],
            today,
        )
        # Depois da sala, os investidores de fora compram das debêntures à venda
        self.debt.on_close(today)
        candles: list[CandleDTO] = []
        leftovers = self.market.issuance.leftover_purchases(today)
        for company in list(self.market.ventures.values()):
            if not company.listed:
                continue
            self.market.revalue(company)
            if company.nav is None:
                continue
            self.market.issuance.buy_leftover(
                company, leftovers.get(company.ticker, QuotaGrant(Decimal(0)))
            )
            candles.append(self.market.close_day(company, company.nav, today))
            self.market.end_day(company, today)
            self.market.save(company)
        # O que o formador negociou no livro muda o bolso em memória até aqui
        self._investor_pool.settle()
        return candles

    def _close_month(self, last_day: date, today: date) -> None:
        """Fecha o mês que terminou em `last_day`: todas disputam o mercado antes de qualquer
        uma mexer no caixa, o plano marcado passa a valer e quem não pagou as contas quebra."""
        economy = self.economy(last_day)
        self._count_contributions(economy)
        companies = list(self.market.ventures.values())
        # A empresa fundada no último pregão do mês começa a operar no seguinte
        operating = [c for c in companies if c.terms.state.founded_on < last_day]
        outcomes = self._compete(
            [
                self._contender(
                    c, c.terms.plan, last_day, self.debt.interest_due(c.terms.id)
                )
                for c in operating
            ],
            economy,
            self.public.total,
            last_day,
        )
        for company in operating:
            self._settle(company, outcomes[company.terms.id], last_day, today)
        self.contracts.finish(last_day, today)
        self.contracts.expire_proposals(today)
        for company in operating:
            self._release_buyback(company)
        broken = [
            company
            for company in operating
            if outcomes[company.terms.id].insolvent or _insolvent(self.state(company))
        ]
        if self._on_month_closed is not None:
            gone = {company.terms.id for company in broken}
            self._on_month_closed(
                [company for company in operating if company.terms.id not in gone],
                last_day,
            )
        for company in companies:
            if company.terms.next_plan is not None:
                company.terms = company.terms.model_copy(
                    update={"plan": company.terms.next_plan, "next_plan": None}
                )
            self.debt.rate(company)
            self.record(company)
        self.break_companies(broken, today)

    def _release_buyback(self, company: Company) -> None:
        """As contas do mês vêm antes da recompra: quando o caixa livre não as pagou, a
        recompra é cancelada e o que ela segurava cobre a falta."""
        if self._engine.get_cash(company.account.client_id) >= 0:
            return
        if self.market.buyback.current(company) is not None:
            self.market.buyback.cancel(company)

    def _count_contributions(self, economy: Economy) -> None:
        """Soma ao mercado o que a sala aportou no mês, em reais da data-base."""
        new, counted = count_contributions(self.public.counted, self._invested())
        self.public = CompanyMarketDTO(
            total=self.public.total + (new / economy.price_index).quantize(STORED),
            counted=counted,
        )
        repository.company.save_market(self._simulation_id, self.public)

    def _settle(
        self, company: Company, outcome: _Outcome, last_day: date, today: date
    ) -> None:
        """Move o caixa do mês, paga a retirada aos donos das ações e grava o fechamento."""
        close = outcome.close
        month = close.month
        client_id = company.account.client_id
        self._move(client_id, -outcome.material, CashflowEventType.COMPANY_MATERIAL)
        self._move(client_id, -outcome.wages, CashflowEventType.COMPANY_PAYROLL)
        self._move(client_id, month.revenue, CashflowEventType.COMPANY_REVENUE)
        self._move(client_id, -month.quality_cost, CashflowEventType.COMPANY_QUALITY)
        self._move(client_id, -month.tax, CashflowEventType.COMPANY_TAX)
        self._move(client_id, -outcome.fines_paid, CashflowEventType.COMPANY_FINE_PAID)
        self._move(
            client_id, outcome.fines_received, CashflowEventType.COMPANY_FINE_RECEIVED
        )
        paid = Decimal(0)
        if close.payout > 0 and company.account.quotas > 0:
            paid, maker_payment = self.market.pay_per_quota(
                company,
                (close.payout / company.account.quotas).quantize(
                    PER_QUOTA_STEP, ROUND_DOWN
                ),
                self._charge_dividend,
            )
            if maker_payment > 0:
                self._investor_pool.receive(maker_payment)
        # O centavo que o arredondamento por ação não distribuiu fica na empresa
        left = close.payout - paid
        state = close.state
        cash = state.cash + left
        self._set_state(
            company,
            stock_units=state.stock_units,
            stock_value=state.stock_value,
            material_units=state.material_units,
            material_value=state.material_value,
            quality=state.quality,
            tax_loss=state.tax_loss,
            book_values={f.factory_id: f.book_value for f in state.factories},
            opening_cash=cash,
            closing=0,
            write_off=Decimal(0),
            severance=Decimal(0),
            break_fines=Decimal(0),
            burn=max(
                Decimal(0),
                outcome.material
                + outcome.wages
                + month.quality_cost
                + month.fines
                + month.tax
                + month.severance
                - month.revenue,
            ),
        )
        record = CompanyMonthRecordDTO(
            **month.model_dump(exclude={"month", "cash_change", "equity", "payout"}),
            month=last_day.replace(day=1),
            cash_change=month.cash_change + left,
            equity=month.equity + left,
            closed_on=today,
            payout=paid,
            cash=cash,
            stock_value=state.stock_value + state.material_value,
            factories_value=state.factories_value,
            debt=state.debt,
        )
        repository.company.add_month(company.terms.id, record)
        self._months.setdefault(company.terms.id, []).append(record)
        self.shares.forget(company)
        self.debt.book_interest(company.terms.id, record.interest)

    def _charge_dividend(self, client_id: UUID, amount: Decimal) -> None:
        self._move(client_id, -amount, CashflowEventType.COMPANY_DIVIDEND)

    # =========================
    # Quebra
    # =========================

    def break_companies(self, broken: Sequence[Company], today: date) -> None:
        """Liquida as quebradas e as tira do mercado, numa transação só: o estoque e as
        fábricas se vendem, os credores recebem primeiro e o que sobra vai aos donos das
        ações."""
        bankruptcy = self.market.bankruptcy
        with unit_of_work():
            for company in broken:
                self._liquidate(company, today)
            # Cada empresa quebra pela própria liquidação: a ação de outra não é dela
            for company in broken:
                bankruptcy.write_off(company, today)
                bankruptcy.liquidate(company, today)
                self.after_break(company, today)
        if broken and self._changed:
            self._changed()

    def _liquidate(self, company: Company, today: date) -> None:
        client_id = company.account.client_id
        ticker = company.ticker
        self._engine.matching_engine.cancel_ticker(ticker)
        self._engine.matching_engine.cancel_all(client_id)
        opening = self.state(company)
        state, proceeds = liquidate(opening)
        self._move(
            client_id, proceeds.factories, CashflowEventType.COMPANY_FACTORY_CLOSED
        )
        self._move(client_id, proceeds.stock, CashflowEventType.COMPANY_REVENUE)
        repository.company.close_factories(
            list(self._factories[company.terms.id]), today
        )
        self._factories[company.terms.id] = {}
        self._set_state(
            company,
            stock_units=0,
            stock_value=Decimal(0),
            material_units=Decimal(0),
            material_value=Decimal(0),
            book_values={},
            closing=0,
        )
        owed, paid_debt = self.debt.default(company, state.cash)
        self._move(client_id, -paid_debt, CashflowEventType.COMPANY_DEBT_PAID)
        self._set_state(
            company,
            liquidation=CompanyLiquidationDTO(
                cash=opening.cash,
                proceeds=proceeds.factories + proceeds.stock,
                owed=owed,
                paid=paid_debt,
            ),
        )
        self.market.publish_balances(company)

        left = state.cash - owed
        quotas = company.account.quotas
        if left <= 0 or quotas <= 0:
            return
        per_quota = (left / quotas).quantize(PER_QUOTA_STEP, ROUND_DOWN)
        if per_quota <= 0:
            return
        paid = per_quota * company.account.maker_quotas
        company.account.receive_yield(paid)
        # As ações do formador são dos investidores de fora, e o que elas rendem volta a eles
        if paid > 0:
            self.shares.maker_traded(OrderAction.SELL, paid)
        for holder, size in self.market.holders(company):
            self._engine.broker.sell_to_fund(holder, ticker, size, per_quota)
            paid += per_quota * size
        self._move(client_id, -paid, CashflowEventType.COMPANY_DIVIDEND)

    # =========================
    # Estado
    # =========================

    def _move(
        self, client_id: UUID, delta: Decimal, event_type: CashflowEventType
    ) -> None:
        if delta:
            self._engine.add_cash(client_id, delta, event_type)

    def _set_state(self, company: Company, **changes: object) -> None:
        company.terms = company.terms.model_copy(
            update={"state": company.terms.state.model_copy(update=changes)}
        )

    def record(self, company: Company) -> None:
        """Leva o balanço e o patrimônio por ação de agora ao motor e grava a empresa."""
        self.market.publish_balances(company)
        self.market.revalue(company)
        self.market.save(company)
        if self._changed:
            self._changed()

    def _load(self, terms: CompanyDTO) -> Company:
        """Põe a empresa no motor, com o que é dela lido do banco de dados."""
        self._factories[terms.id] = {
            record.factory_id: record
            for record in repository.company.factories(terms.id)
        }
        days = self.market.rewind(terms, 0)
        assemblies, assembly_votes, assembly_history = self.market.assemblies.load(
            terms.id
        )
        company: Company = Venture(
            terms=terms,
            account=self.market.account_of(terms),
            assemblies=assemblies,
            assembly_votes=assembly_votes,
            assembly_history=assembly_history,
        )
        self.market.register(company, days)
        return company

    # =========================
    # O que a parte comum pede ao tipo
    # =========================

    def reference_price(self, venture: Company, nav: Decimal, today: date) -> Decimal:
        return self.shares.reference_price(venture, nav, today)

    def contribution_price(
        self, venture: Company, nav: Decimal, value: Decimal, today: date
    ) -> Decimal:
        return self.shares.contribution_price(venture, nav, value, today)

    def payable(self, venture: Company) -> Decimal:
        """O que a empresa deve nas debêntures."""
        return self.debt.debt(venture.terms.id)

    def receivables(self, venture: Company) -> Decimal:
        """O estoque, o material e as fábricas pelo valor contábil."""
        data = venture.terms.state
        return (
            data.stock_value
            + data.material_value
            + sum(data.book_values.values(), Decimal(0))
        )

    def opening_grant(
        self, venture: Company, wanted: Decimal, nav: Decimal
    ) -> QuotaGrant:
        return self.shares.opening_grant(wanted, nav)

    def leftover_grants(
        self, claims: Sequence[LeftoverClaim[Company]]
    ) -> list[QuotaGrant]:
        return self.shares.leftover_grants(claims)

    def grant_paid(self, grant: QuotaGrant) -> None:
        self.shares.grant_paid(grant)

    def on_maker_trade(
        self, venture: Company, action: OrderAction, value: Decimal
    ) -> None:
        self.shares.maker_traded(action, value)

    def maker_budget(self, venture: Company) -> Decimal | None:
        return self.shares.maker_budget()

    def on_listed(self, venture: Company, nav: Decimal, today: date) -> None:
        pass

    def issuance_block(self, venture: Company) -> str | None:
        return None

    def buyback_block(self, venture: Company) -> str | None:
        return None

    def buyback_room(self, company: Company) -> Decimal:
        """Até quanto uma recompra gasta: o caixa que sobra das contas do próximo fechamento,
        sem contar a receita, que são as entregas dos contratos, o material, a folha e a
        qualidade do plano. A rescisão e a multa de rompimento saem no dia em que nascem."""
        today = self._engine.current_date
        sector = company.terms.sector
        contender = self._contender(company, company.terms.plan, today, Decimal(0))
        deliveries = [
            Delivery(record.units_per_month, record.price)
            for record in self.contracts.in_force(today)
            if record.buyer_id == company.terms.id
        ]
        # Com caixa de sobra, o que a produção gasta é a conta inteira do plano
        ample = Decimal(10) ** 12
        after, _ = produce(
            replace(contender.state, cash=ample),
            contender.plan,
            self.month_costs(sector, self.economy(today)),
            contender.on,
            deliveries,
        )
        bills = ample - after.cash + contender.plan.quality_budget
        room = contender.state.cash - bills - self._maturing(company)
        return max(Decimal(0), room).quantize(CENT, ROUND_DOWN)

    def _maturing(self, company: Company) -> Decimal:
        """A debênture que vence até o próximo fechamento, com o juro até o vencimento: ela
        sai do caixa antes de o faturamento do mês entrar."""
        closing = redemption_date(next_month_start(self._engine.current_date))
        return self.debt.due_by(company.terms.id, closing)

    def buyback_cost_block(self, venture: Company, cost: Decimal) -> str | None:
        room = self.buyback_room(venture)
        if cost <= room:
            return None
        bills = "o material, a folha, a qualidade e as entregas do próximo fechamento"
        if self._maturing(venture) > 0:
            bills += ", e a debênture que vence até lá"
        return (
            f"A empresa pode gastar até {format_money(room)} numa recompra agora: o resto é "
            f"o caixa guardado para {bills}"
        )

    def agendas(
        self,
    ) -> Mapping[FundAssemblyAgenda, AgendaRules[Company, VentureAssemblyDTO]]:
        return {}

    def assembly_store(self) -> AssemblyStore[VentureAssemblyDTO]:
        return repository.company

    def block_message(self, block: FundAssemblyBlock, next_allowed: date | None) -> str:
        return block_message(WORDS, block, next_allowed)

    def candidate_block(self, player_id: int) -> str | None:
        if not self.market.runs_a_venture(player_id):
            return None
        return "O indicado já tem uma empresa, e cada jogador comanda uma só"

    def before_control_change(self, venture: Company, new_manager_id: int) -> None:
        """O plano da empresa segue em vigor até o novo dono mudar."""

    def after_assembly_replacement(
        self, venture: Company, previous_manager_id: int, today: date
    ) -> None:
        pass

    def outside_holders(self) -> Sequence[UUID]:
        """As gestoras podem ter ação de empresa."""
        return self._fund_accounts()

    def before_liquidation(self, venture: Company) -> None:
        pass

    def settle_debts(self, venture: Company) -> None:
        pass

    def close_account(self, venture: Company) -> None:
        self._engine.close_cash(venture.account.client_id)

    def broke_headline(self, venture: Company) -> Headline:
        return headlines.broke(venture.terms.name, venture.ticker)

    def after_break(self, venture: Company, today: date) -> None:
        self.contracts.end_company(venture.terms.id, today)

    def on_leave(self, venture: Company) -> None:
        self._factories.pop(venture.terms.id, None)

    def save(self, venture: Company) -> None:
        repository.company.save([venture.terms])

    def headlines(self) -> ShareHeadlines:
        return ShareHeadlines(ShareNews.single(NewsType.COMPANY_STOCK), WORDS)
