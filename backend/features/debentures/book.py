"""
As debêntures de uma partida.

No primeiro pregão de cada mês o livro refaz a nota de cada ação, encerra as ofertas do mês
anterior e lança as das empresas da bolsa. Entre uma virada e outra ele é o emissor desses
títulos: reserva o volume de cada compra e dá o preço do dia pela nota que vale.

Da empresa de um jogador ele guarda a emissão, o preço do dia e os créditos da quebra; o
dinheiro e a nota são do livro das empresas, que os entrega aqui.
"""

from __future__ import annotations

import logging
import math
from bisect import bisect_right
from collections import defaultdict
from collections.abc import Callable, Collection
from datetime import date, timedelta
from decimal import ROUND_DOWN, Decimal
from operator import attrgetter
from typing import TYPE_CHECKING
from uuid import NAMESPACE_URL, UUID, uuid5

from backend.core import repository
from backend.core.dates import add_months
from backend.core.decorators.transactional_method import unit_of_work
from backend.core.dto.debenture import (
    DebentureClaimDTO,
    DebentureClaimRecordDTO,
    DebentureIssuanceDTO,
    DebentureIssuerDTO,
    StockGradeRecordDTO,
)
from backend.core.dto.fixed_income_asset import FixedIncomeAssetDTO
from backend.core.dto.stock import StockDTO
from backend.core.enum import (
    CorporateEventKind,
    CreditGrade,
    DebentureKind,
    FixedIncomeType,
    RateIndexType,
)
from backend.core.exceptions.http_exceptions import UnprocessableEntityError
from backend.core.money import CENT, to_decimal
from backend.core.runtime.realtime import notify
from backend.core.utils import business_days_between, format_money, required
from backend.features.debentures import headlines, panel
from backend.features.debentures.claims import Claims
from backend.features.debentures.default import draw_default, recovery_share
from backend.features.debentures.grade import stock_risk
from backend.features.debentures.issuance import (
    IssuerCandidate,
    can_issue,
    company_of,
    monthly_issuances,
)
from backend.features.debentures.price import index_of, mark_factor, spread_of
from backend.features.debentures.rules import (
    AGREEMENT_MONTHS,
    DEFAULT_GRADE,
    GRADES,
    ISSUER_COOLDOWN_MONTHS,
    MIN_AMOUNT,
    STOCK_HISTORY_DAYS,
    STOCK_STALE_DAYS,
)
from backend.features.fixed_income.accrual import redemption_date
from backend.features.fixed_income.treasury import rate_on
from backend.features.notifications.news import Headline
from backend.features.realtime.schemas import (
    DebentureClaimPaidEventDTO,
    DebentureDefaultEventDTO,
)

if TYPE_CHECKING:
    from backend.features.economy.growth import MacroMonth
    from backend.features.simulation.simulation_engine import SimulationEngine

logger = logging.getLogger(__name__)

# A precisão das colunas: o que fica na memória é igual ao que a retomada relê
COLUMN_UNIT = Decimal("0.000001")

# O fator de cada dia de cada ativo: o que o preço da partida tem sobre o da história
PriceFactors = Callable[[dict[str, list[date]]], dict[str, dict[date, float]]]

# Por que a conta não compra a dívida desta empresa de jogador; nulo na que pode
Refusal = Callable[[UUID], str | None]


def _prorata(owed: Decimal, cash: Decimal, total: Decimal) -> Decimal:
    """A parte de cada credor no caixa da quebrada: o devido inteiro quando ele paga todos."""
    if cash >= total:
        return owed
    return (owed * max(cash, Decimal(0)) / total).quantize(CENT, ROUND_DOWN)


def _add_sale(
    sales: dict[date, Decimal], day: date, value: Decimal
) -> dict[date, Decimal]:
    """O vendido por dia com `value` somado a `day`."""
    return {**sales, day: sales.get(day, Decimal(0)) + value}


def _stock_of(issuance: DebentureIssuanceDTO) -> int:
    """A ação de uma emissão de empresa da bolsa."""
    return required(issuance.stock_id)


class DebentureBook:
    """As emissões, as notas e os calotes de uma partida; todos os métodos rodam com o lock da
    simulação."""

    def __init__(
        self,
        simulation_id: int,
        engine: SimulationEngine,
        *,
        seed: int,
        price_factors: PriceFactors,
        room_capital: Callable[[], Decimal],
        accounts: Callable[[], list[UUID]],
        macro: Callable[[date], MacroMonth],
        publish: Callable[[date, Headline], None],
        changed: Callable[[], None],
    ) -> None:
        self._simulation_id = simulation_id
        self._engine = engine
        self._seed = seed
        self._price_factors = price_factors
        # O que a sala aportou, de onde sai o volume das emissões do mês
        self._room_capital = room_capital
        # As contas da sala que podem ter uma debênture na carteira
        self._accounts = accounts
        # A economia do dia, que pesa na chance de calote
        self._macro = macro
        self._publish = publish
        self._changed = changed
        repository.debenture.drop_from(
            simulation_id, engine.current_date + timedelta(days=1)
        )
        self._issuances = {
            issuance.asset.asset_uuid: issuance
            for issuance in repository.debenture.issuances(simulation_id)
        }
        # As notas de cada ação, da mais antiga à mais nova
        self._grades: dict[int, list[StockGradeRecordDTO]] = defaultdict(list)
        # O mês que já teve as notas e as emissões
        self._month: date | None = None
        # As empresas com calote marcado no modo debug para o próximo pregão
        self._forced_defaults: set[str] = set()
        # O preço do dia já calculado neste pregão, por (título, dia, prêmio de risco do mês)
        self._marks: dict[tuple[UUID, date, Decimal], Decimal] = {}
        for record in repository.debenture.grades(simulation_id):
            self._grades[record.stock_id].append(record)
            self._month = max(record.month, self._month or record.month)
        # A nota e quem não compra de cada empresa de jogador, pelo id
        self._companies: dict[int, tuple[CreditGrade | None, Refusal]] = {}
        self._claims = Claims(simulation_id, engine, accounts)
        engine.use_debenture_claims(self._claims.value_of)
        engine.fixed_broker.register_issuer(self)
        engine.issuer_mark = self.mark_factor

    # =========================
    # Consultas
    # =========================

    def find(self, asset_uuid: UUID) -> DebentureIssuanceDTO | None:
        """A emissão do título, à venda ou encerrada."""
        return self._issuances.get(asset_uuid)

    def assets(self) -> list[FixedIncomeAssetDTO]:
        """Os títulos de todas as emissões, à venda ou encerradas."""
        return [issuance.asset for issuance in self._issuances.values()]

    def offers(self) -> list[DebentureIssuanceDTO]:
        """As emissões à venda, da mais antiga à mais nova."""
        return [
            issuance for issuance in self._issuances.values() if self.on_offer(issuance)
        ]

    def on_offer(self, issuance: DebentureIssuanceDTO) -> bool:
        """A emissão segue à venda e ainda cabe um aporte mínimo nela."""
        return issuance.closed_on is None and self.available(issuance) >= MIN_AMOUNT

    def available(self, issuance: DebentureIssuanceDTO) -> Decimal:
        return issuance.volume - issuance.sold

    def issuer_of_title(self, issuance: DebentureIssuanceDTO) -> DebentureIssuerDTO:
        company_id = issuance.company_id
        return DebentureIssuerDTO(
            name=issuance.asset.issuer,
            ticker=self._tickers().get(_stock_of(issuance))
            if company_id is None
            else None,
            company_id=company_id,
        )

    def refusal(self, client_id: UUID, issuance: DebentureIssuanceDTO) -> str | None:
        """Por que a conta não compra o título; nulo na que pode."""
        if issuance.company_id is None:
            return None
        company = self._companies.get(issuance.company_id)
        return None if company is None else company[1](client_id)

    def grade_on(self, stock_id: int, day: date) -> CreditGrade | None:
        """A última nota da ação até o mês de `day`; nula na ação que nunca teve."""
        records = self._grades.get(stock_id, [])
        end = bisect_right(records, day, key=attrgetter("month"))
        return records[end - 1].grade if end else None

    def current_grade(self, issuance: DebentureIssuanceDTO) -> CreditGrade:
        """A nota que vale hoje para o título; sem nenhuma, a da emissão."""
        return self._title_grade(issuance, self._engine.current_date)

    def _title_grade(self, issuance: DebentureIssuanceDTO, day: date) -> CreditGrade:
        if issuance.company_id is None:
            return self.grade_on(_stock_of(issuance), day) or issuance.grade
        company = self._companies.get(issuance.company_id)
        return (company and company[0]) or issuance.grade

    def claims_of(self, client_id: UUID) -> list[DebentureClaimDTO]:
        """Os créditos de calote da conta que a tela mostra."""
        today = self._engine.current_date
        return [
            panel.build_claim(
                claim,
                self.issuer_of_title(self._issuances[claim.asset_uuid]),
                today,
            )
            for claim in self._claims.listed(client_id)
        ]

    def sell_claim(self, client_id: UUID, claim_id: int) -> None:
        """Vende o crédito pela oferta à vista."""
        self._claims.sell(client_id, claim_id)
        self._changed()

    def grade_history(self, stock_id: int) -> list[StockGradeRecordDTO]:
        return list(self._grades.get(stock_id, []))

    def current_record(self, stock_id: int) -> StockGradeRecordDTO | None:
        """A nota do mês corrente; nula na ação que ficou sem nota nele."""
        records = self._grades.get(stock_id)
        if not records or records[-1].month != self._month:
            return None
        return records[-1]

    def mark_factor(self, asset: FixedIncomeAssetDTO, today: date) -> Decimal | None:
        """Quanto o preço do dia vale da curva; nulo no título que não é daqui."""
        issuance = self._issuances.get(asset.asset_uuid)
        if issuance is None:
            return None
        premium = self._engine.risk_premium_on(today.replace(day=1))
        key = (asset.asset_uuid, today, premium)
        factor = self._marks.get(key)
        if factor is None:
            factor = self._marks[key] = self._day_factor(issuance, asset, today)
        return factor

    def _day_factor(
        self, issuance: DebentureIssuanceDTO, asset: FixedIncomeAssetDTO, today: date
    ) -> Decimal:
        left = business_days_between(today, redemption_date(asset.maturity_date))
        if left <= 0:
            return Decimal(1)
        grade = self._title_grade(issuance, today)
        today_spread = self._spread(issuance.kind, grade, asset.maturity_date, today)
        return mark_factor(asset.interest_rate, today_spread, left)

    def _spread(
        self, kind: DebentureKind, grade: CreditGrade, maturity: date, day: date
    ) -> Decimal:
        treasury_rate = Decimal(0)
        if kind is DebentureKind.INCENTIVIZED:
            premium = self._engine.risk_premium_on(day.replace(day=1))
            treasury_rate = rate_on(RateIndexType.IPCA, maturity, day, premium)
        return spread_of(kind, grade, treasury_rate).quantize(COLUMN_UNIT)

    def _tickers(self) -> dict[int, str]:
        return {stock.id: ticker for ticker, stock in self._engine.stocks.items()}

    # =========================
    # O emissor do título
    # =========================

    def issues(self, asset: FixedIncomeAssetDTO) -> bool:
        # O dinheiro do título da empresa de um jogador é do livro das empresas
        issuance = self._issuances.get(asset.asset_uuid)
        return issuance is not None and issuance.company_id is None

    def on_sale(
        self, client_id: UUID, asset: FixedIncomeAssetDTO, value: Decimal
    ) -> None:
        self.reserve(asset.asset_uuid, value)

    def reserve(
        self, asset_uuid: UUID, value: Decimal, *, investors: bool = False
    ) -> None:
        """Tira `value` do volume à venda, ou recusa a compra com uma exceção. Com
        `investors`, quem compra são os investidores de fora da sala, que só compram da
        empresa de um jogador."""
        issuance = self._issuances[asset_uuid]
        left = self.available(issuance)
        if left < MIN_AMOUNT:
            raise UnprocessableEntityError("Essa emissão esgotou.")
        if value < MIN_AMOUNT:
            raise UnprocessableEntityError(
                f"A compra mínima é de {format_money(MIN_AMOUNT)}."
            )
        if value > left:
            raise UnprocessableEntityError(
                f"Restam {format_money(left)} nesta emissão."
            )
        today = self._engine.current_date
        sales = investor_sales = None
        if issuance.company_id is not None:
            sales = _add_sale(issuance.sales, today, value)
            if investors:
                investor_sales = _add_sale(issuance.investor_sales, today, value)
        with unit_of_work():
            if not repository.debenture.sell(
                issuance.id,
                value,
                day=today,
                min_amount=MIN_AMOUNT,
                sales=sales,
                investor_sales=investor_sales,
            ):
                raise UnprocessableEntityError("Essa emissão esgotou.")
            self._issuances[asset_uuid] = issuance.model_copy(
                update={
                    "sold": issuance.sold + value,
                    "closed_on": today if left - value < MIN_AMOUNT else None,
                    "sales": sales or {},
                    "investor_sales": investor_sales or issuance.investor_sales,
                }
            )
        self._changed()

    def on_repayment(self, asset: FixedIncomeAssetDTO, gross: Decimal) -> bool:
        # A empresa da bolsa é de fora da sala: ela paga sempre
        return True

    def on_transfer(self, source: UUID, target: UUID) -> None:
        self._claims.move(source, target)
        self._changed()

    # =========================
    # A empresa de um jogador
    # =========================

    def company_issuances(self) -> list[DebentureIssuanceDTO]:
        """As emissões das empresas dos jogadores, da mais antiga à mais nova."""
        return [i for i in self._issuances.values() if i.company_id is not None]

    def open_company_issuance(
        self,
        company_id: int,
        asset: FixedIncomeAssetDTO,
        *,
        grade: CreditGrade,
        volume: Decimal,
    ) -> None:
        self._issuances[asset.asset_uuid] = repository.debenture.create(
            self._simulation_id,
            asset,
            company_id=company_id,
            kind=DebentureKind.COMMON,
            grade=grade,
            volume=volume,
            issued_on=self._engine.current_date,
        )
        self._changed()

    def rate_company(
        self, company_id: int, grade: CreditGrade | None, refusal: Refusal
    ) -> None:
        """A nota que dá o preço dos títulos da empresa e quem não os compra."""
        self._companies[company_id] = (grade, refusal)
        self._marks.clear()

    def default_company(
        self,
        asset_uuids: Collection[UUID],
        *,
        debt: Decimal,
        cash: Decimal,
        investors: Decimal = Decimal(0),
    ) -> tuple[Decimal, Decimal, Decimal]:
        """A quebra da empresa de um jogador, no dia: os títulos em carteira viram crédito e
        cada credor recebe do `cash` a parte dele. O que a `debt` passa dos títulos é do
        mercado de fora, credor como os outros, e dele `investors` é o que os investidores
        de fora da sala compraram na emissão. Devolve o devido, o pago, que a empresa tira
        do caixa, e o que coube a esses investidores."""
        today = self._engine.current_date
        issuances = [self._issuances[asset_uuid] for asset_uuid in asset_uuids]
        repository.debenture.mark_defaulted([i.id for i in issuances], today)
        for issuance in issuances:
            self._issuances[issuance.asset.asset_uuid] = issuance.model_copy(
                update={
                    "defaulted_on": today,
                    "closed_on": issuance.closed_on or today,
                }
            )
        claims = self._claims.claim_titles(issuances, offered=False)
        held = sum((claim.owed for claim in claims), Decimal(0))
        market = max(Decimal(0), debt - held).quantize(CENT)
        owed = held + market
        investors = min(investors.quantize(CENT), market)
        to_investors = _prorata(investors, cash, owed) if investors else Decimal(0)
        rest = market - investors
        paid = to_investors + (_prorata(rest, cash, owed) if rest else Decimal(0))
        # O devido e o recebido líquido por conta, para o aviso
        notices: dict[UUID, tuple[Decimal, Decimal]] = {}
        for claim in claims:
            received = _prorata(claim.owed, cash, owed)
            paid += received
            tax = self._claims.pay(claim, received)
            if tax is None:
                continue
            due, net = notices.get(claim.client_id, (Decimal(0), Decimal(0)))
            notices[claim.client_id] = (due + claim.owed, net + received - tax)
        for client_id, (due, net) in notices.items():
            audience, account = self._engine.audience(client_id)
            payload = DebentureDefaultEventDTO(
                issuer=issuances[0].asset.issuer,
                owed=due,
                cash_offer=None,
                cash_offer_until=None,
                settles_on=today,
                received=net,
                account=account,
            ).to_json()
            for recipient in audience:
                notify("debenture_default", payload, to=recipient)
        self._changed()
        return owed, paid, to_investors

    def _listed(self) -> list[DebentureIssuanceDTO]:
        """As emissões das empresas da bolsa."""
        return [i for i in self._issuances.values() if i.company_id is None]

    # =========================
    # Virada do mês
    # =========================

    def on_open(self, today: date) -> None:
        """A abertura de cada pregão: os acordos que venceram, os calotes marcados no modo
        debug e, no primeiro do mês, as notas, o fim das ofertas do mês anterior, os calotes
        sorteados e as emissões novas."""
        self._settle_claims(today)
        # Antes da virada: as emissões do mês já deixam de fora quem está em calote
        self._default_forced(today)
        month = today.replace(day=1)
        if month != self._month:
            self._turn_month(today, month)
        # O preço do dia vale do fim desta abertura em diante: o que o pregão leu antes dela (o
        # encargo da alavancagem) pode ter a nota do mês anterior
        self._marks.clear()

    def _turn_month(self, today: date, month: date) -> None:
        stocks = {
            ticker: stock
            for ticker, stock in self._engine.stocks.items()
            if can_issue(stock)
        }
        records = self._grade_stocks(stocks, today, month)
        with unit_of_work():
            repository.debenture.save_grades(self._simulation_id, records)
            repository.debenture.close_offers(self._simulation_id, today)
            self._announce_downgrades(records, today)
            for record in records:
                self._grades[record.stock_id].append(record)
            self._month = month
            for asset_uuid, issuance in self._issuances.items():
                if issuance.closed_on is None and issuance.issued_on < month:
                    self._issuances[asset_uuid] = issuance.model_copy(
                        update={"closed_on": today}
                    )
            # O calote sai das notas novas, e o emissor que o deu fica fora das emissões
            self._draw_defaults(today, month)
            self._issue(stocks, today, month)
        self._changed()

    def _grade_stocks(
        self, stocks: dict[str, StockDTO], today: date, month: date
    ) -> list[StockGradeRecordDTO]:
        """A nota de cada ação pelo preço que a partida mostrou, corrigido por desdobramento
        e grupamento, até o pregão de hoje."""
        since = today - timedelta(days=STOCK_HISTORY_DAYS)
        closes = repository.stock.get_closes_between(
            list(stocks), since, today, self._simulation_id
        )
        stale = today - timedelta(days=STOCK_STALE_DAYS)
        days_by_ticker = {
            ticker: sorted(by_day)
            for ticker, by_day in closes.items()
            if by_day and max(by_day) >= stale
        }
        factors = self._price_factors(days_by_ticker)

        splits: dict[int, list[tuple[date, float]]] = defaultdict(list)
        for event in self._engine.event_log.between(since, today):
            if event.kind is CorporateEventKind.SPLIT:
                splits[event.stock_id].append((event.ex_date, event.value))

        records: list[StockGradeRecordDTO] = []
        for ticker, days in sorted(days_by_ticker.items()):
            stock = stocks[ticker]
            events = splits.get(stock.id, [])
            risk = stock_risk(
                [
                    # O preço anterior à data ex volta à unidade de hoje
                    to_decimal(
                        closes[ticker][day]
                        * factors[ticker][day]
                        / math.prod(ratio for ex_date, ratio in events if ex_date > day)
                    )
                    for day in days
                ]
            )
            if risk is None:
                continue
            records.append(
                StockGradeRecordDTO(
                    stock_id=stock.id,
                    month=month,
                    grade=risk.grade,
                    volatility=risk.volatility.quantize(COLUMN_UNIT),
                    drawdown=risk.drawdown.quantize(COLUMN_UNIT),
                )
            )
        return records

    def _announce_downgrades(
        self, records: list[StockGradeRecordDTO], today: date
    ) -> None:
        """A manchete da nota que piorou, das empresas com debênture na carteira da sala."""
        held = {
            asset_uuid
            for client_id in self._accounts()
            for asset_uuid in self._engine.fixed_broker.get_fixed_positions(client_id)
        }
        grades = {record.stock_id: record.grade for record in records}
        tickers = self._tickers()
        announced: set[int] = set()
        for issuance in self._listed():
            asset_uuid = issuance.asset.asset_uuid
            stock_id = _stock_of(issuance)
            after = grades.get(stock_id)
            if asset_uuid not in held or after is None or stock_id in announced:
                continue
            before = self.grade_on(stock_id, today) or issuance.grade
            if GRADES.index(after) > GRADES.index(before):
                announced.add(stock_id)
                self._publish(
                    today, headlines.grade_lowered(tickers[stock_id], before, after)
                )

    # =========================
    # Calote
    # =========================

    def _grade_in(self, stock_id: int, month: date) -> CreditGrade | None:
        """A nota da ação naquele mês; nula na que ficou sem nota nele."""
        return next(
            (
                record.grade
                for record in reversed(self._grades.get(stock_id, []))
                if record.month == month
            ),
            None,
        )

    def _outstanding(self, day: date) -> dict[str, list[DebentureIssuanceDTO]]:
        """Os títulos das empresas da bolsa sem calote e a vencer depois de `day`, por
        empresa."""
        tickers = self._tickers()
        outstanding: dict[str, list[DebentureIssuanceDTO]] = defaultdict(list)
        for issuance in self._listed():
            if (
                issuance.defaulted_on is None
                and redemption_date(issuance.asset.maturity_date) > day
            ):
                outstanding[company_of(tickers[_stock_of(issuance)])].append(issuance)
        return outstanding

    def _draw_defaults(self, today: date, month: date) -> None:
        """
        Um sorteio por empresa com título a vencer. Ela entra quando todas as ações dela com
        título em aberto estiveram em CCC no mês que terminou e no que começa, e o calote
        pega todos esses títulos.
        """
        months = (add_months(month, -1), month)
        macro = self._macro(today)
        for company, issuances in sorted(self._outstanding(today).items()):
            if not all(
                self._grade_in(_stock_of(issuance), graded) is DEFAULT_GRADE
                for issuance in issuances
                for graded in months
            ):
                continue
            draw = draw_default(
                seed=self._seed,
                issuer=company,
                month=month,
                grade=DEFAULT_GRADE,
                unemployment=macro.unemployment,
                gdp=macro.growth,
            )
            if draw.defaulted:
                self._default(issuances, today)

    def _default(self, issuances: list[DebentureIssuanceDTO], today: date) -> None:
        repository.debenture.mark_defaulted(
            [issuance.id for issuance in issuances], today
        )
        for issuance in issuances:
            self._issuances[issuance.asset.asset_uuid] = issuance.model_copy(
                update={
                    "defaulted_on": today,
                    "closed_on": issuance.closed_on or today,
                }
            )
        claims = self._claims.claim_titles(issuances)
        # Só o calote de um título que alguém da sala tinha vira notícia
        if not claims:
            return
        tickers = self._tickers()
        held = sorted(
            {tickers[_stock_of(self._issuances[claim.asset_uuid])] for claim in claims}
        )
        issuer = issuances[0].asset.issuer
        self._publish(today, headlines.defaulted(issuer, held))
        by_account: dict[UUID, list[DebentureClaimRecordDTO]] = defaultdict(list)
        for claim in claims:
            by_account[claim.client_id].append(claim)
        for client_id, lost in by_account.items():
            audience, account = self._engine.audience(client_id)
            payload = DebentureDefaultEventDTO(
                issuer=issuer,
                owed=sum((claim.owed for claim in lost), Decimal(0)),
                cash_offer=sum(
                    (required(claim.cash_offer) for claim in lost), Decimal(0)
                ),
                cash_offer_until=required(lost[0].cash_offer_until),
                settles_on=redemption_date(lost[0].settles_on),
                account=account,
            ).to_json()
            for recipient in audience:
                notify("debenture_default", payload, to=recipient)

    def _settle_claims(self, today: date) -> None:
        """Paga o acordo dos créditos cujo dia chegou, com a fração sorteada para o calote."""
        due = self._claims.due(today)
        if not due:
            return
        tickers = self._tickers()
        # O recebido líquido e o IR por conta e emissor, para o aviso
        paid: dict[tuple[UUID, str], tuple[Decimal, Decimal]] = {}
        with unit_of_work():
            for claim in due:
                issuance = self._issuances[claim.asset_uuid]
                share = recovery_share(
                    self._seed,
                    company_of(tickers[_stock_of(issuance)]),
                    claim.defaulted_on,
                )
                received = (claim.owed * share).quantize(CENT, ROUND_DOWN)
                tax = self._claims.pay(claim, received)
                if tax is None:
                    continue
                key = (claim.client_id, issuance.asset.issuer)
                net, withheld = paid.get(key, (Decimal(0), Decimal(0)))
                paid[key] = (net + received - tax, withheld + tax)
        for (client_id, issuer), (net, withheld) in paid.items():
            audience, account = self._engine.audience(client_id)
            payload = DebentureClaimPaidEventDTO(
                issuer=issuer, received=net, tax=withheld, account=account
            ).to_json()
            for recipient in audience:
                notify("debenture_claim_paid", payload, to=recipient)
        self._changed()

    # =========================
    # Modo debug
    # =========================

    def force_grade(self, ticker: str, grade: CreditGrade) -> list[str]:
        """
        Troca por `grade` a nota do mês das ações da empresa de `ticker`, até a virada
        calcular a seguinte. Devolve as ações que mudaram; nenhuma quando `ticker` está sem
        nota no mês.
        """
        stocks = self._engine.stocks
        if self.current_record(stocks[ticker].id) is None:
            return []
        company = company_of(ticker)
        changed = {
            name: record.model_copy(update={"grade": grade})
            for name, stock in sorted(stocks.items())
            if company_of(name) == company
            and (record := self.current_record(stock.id)) is not None
        }
        records = list(changed.values())
        with unit_of_work():
            repository.debenture.change_grades(self._simulation_id, records)
            # A manchete compara com a nota de antes, que ainda está na memória
            self._announce_downgrades(records, self._engine.current_date)
            for record in records:
                self._grades[record.stock_id][-1] = record
        self._marks.clear()
        self._changed()
        return list(changed)

    def force_default(self, ticker: str, day: date) -> int:
        """
        Marca o calote da empresa de `ticker` para o pregão de `day`, o próximo, qualquer que
        seja a nota. Devolve quantos títulos entram; sem nenhum em aberto, nada é marcado.
        """
        company = company_of(ticker)
        titles = len(self._outstanding(day).get(company, []))
        if titles:
            self._forced_defaults.add(company)
        return titles

    def _default_forced(self, today: date) -> None:
        if not self._forced_defaults:
            return
        outstanding = self._outstanding(today)
        with unit_of_work():
            for company in sorted(self._forced_defaults):
                if issuances := outstanding.get(company):
                    self._default(issuances, today)
        self._forced_defaults.clear()
        self._changed()

    # =========================
    # Emissões
    # =========================

    def _issue(self, stocks: dict[str, StockDTO], today: date, month: date) -> None:
        """Lança as debêntures do mês, à venda até o último dia dele."""
        recent_from = add_months(month, -ISSUER_COOLDOWN_MONTHS)
        tickers = self._tickers()
        classification = self._engine.classification
        candidates = []
        for ticker, stock in stocks.items():
            record = self.current_record(stock.id)
            located = classification.get(ticker)
            candidates.append(
                IssuerCandidate(
                    ticker=ticker,
                    grade=record.grade if record else None,
                    sector=located.sector if located else None,
                    segment=located.segment if located else None,
                )
            )
        # A empresa em calote volta a emitir quando o acordo paga
        in_default = {
            tickers[_stock_of(issuance)]
            for issuance in self._listed()
            if issuance.defaulted_on is not None
            and today < add_months(issuance.defaulted_on, AGREEMENT_MONTHS)
        }
        plans = monthly_issuances(
            seed=self._seed,
            month=month,
            candidates=candidates,
            recent_issuers=in_default
            | {
                tickers[_stock_of(issuance)]
                for issuance in self._listed()
                if issuance.issued_on.replace(day=1) > recent_from
            },
            room_capital=self._room_capital(),
        )
        offered_until = add_months(month, 1) - timedelta(days=1)
        for plan in plans:
            stock = stocks[plan.ticker]
            maturity = add_months(today, 12 * plan.term_years)
            incentivized = plan.kind is DebentureKind.INCENTIVIZED
            title = "Debênture incentivada" if incentivized else "Debênture"
            asset = FixedIncomeAssetDTO(
                asset_uuid=uuid5(
                    NAMESPACE_URL,
                    f"debenture:{self._simulation_id}:{plan.ticker}:{month:%Y-%m}",
                ),
                name=f"{title} {plan.ticker} {maturity:%m/%Y}",
                issuer=stock.name,
                investment_type=FixedIncomeType.INCENTIVIZED_DEBENTURE
                if incentivized
                else FixedIncomeType.DEBENTURE,
                rate_index=index_of(plan.kind),
                maturity_date=maturity,
                interest_rate=self._spread(plan.kind, plan.grade, maturity, today),
                offered_until=offered_until,
            )
            self._issuances[asset.asset_uuid] = repository.debenture.create(
                self._simulation_id,
                asset,
                stock_id=stock.id,
                kind=plan.kind,
                grade=plan.grade,
                volume=plan.volume,
                issued_on=today,
            )
            logger.debug("Emitida %s (%s)", asset.name, plan.volume)
