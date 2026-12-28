"""A dívida das empresas dos jogadores nas debêntures.

A dívida é da emissão, e não de quem tem o título: cada venda soma, o conjunto rende por dia à
taxa do título e o vencimento e a quebra são o que a baixa. O título que sai de uma carteira
antes disso passa ao mercado de fora, e a empresa segue devendo o mesmo.

Os investidores de fora da sala compram depois dela, no fechamento de cada pregão do mês da
emissão, com o bolso que compra as ações das empresas; o vencimento e a quebra devolvem a
parte deles ao bolso."""

from __future__ import annotations

from collections import defaultdict
from collections.abc import Callable, Collection
from dataclasses import dataclass
from datetime import date, timedelta
from decimal import ROUND_DOWN, ROUND_UP, Decimal
from functools import partial
from typing import TYPE_CHECKING, Protocol
from uuid import NAMESPACE_URL, UUID, uuid5

from backend.core import repository
from backend.core.dates import add_months, months_between, next_month_start
from backend.core.decorators.transactional_method import unit_of_work
from backend.core.dto.company import (
    CompanyDebentureIssuanceDTO,
    CompanyDebtDTO,
    CompanyDebtMaturityDTO,
    CompanyDebtPreviewDTO,
)
from backend.core.dto.debenture import DebentureIssuanceDTO
from backend.core.dto.fixed_income_asset import FixedIncomeAssetDTO
from backend.core.enum import (
    CashflowEventType,
    CreditGrade,
    DebentureKind,
    FixedIncomeType,
    RateIndexType,
)
from backend.core.exceptions.http_exceptions import (
    ConflictError,
    UnprocessableEntityError,
)
from backend.core.money import CENT
from backend.core.periods import MONTHS_PER_YEAR
from backend.core.rates import compose, period_rate
from backend.core.utils import (
    business_days_between,
    format_money,
    next_business_day,
    required,
    subtract_business_days,
)
from backend.features.companies.rules import DEBT_LIMIT, INVESTOR_DEBT_SHARE
from backend.features.debentures.grade import company_grade
from backend.features.debentures.price import spread_of
from backend.features.debentures.rules import GRADES, MIN_AMOUNT
from backend.features.fixed_income.accrual import (
    index_rate_on,
    project,
    redemption_date,
)
from backend.features.fixed_income.entities.fixed_income_position import (
    FixedIncomePosition,
)
from backend.features.fixed_income.fixed_broker import issuer_payment
from backend.features.ventures.room_money import STORED
from backend.features.ventures.rules import QuotaGrant
from backend.features.ventures.shares import SHARE_INVESTOR_RISK

if TYPE_CHECKING:
    from backend.features.companies.book import Company, CompanyBook
    from backend.features.ventures.investor_pool import InvestorPool

# Os investidores de fora compram a dívida da empresa como compram a ação dela
INVESTOR_RISK = SHARE_INVESTOR_RISK

ON_SALE_BLOCK = (
    "A empresa já tem debênture à venda: a próxima sai quando essa encerrar."
)
CCC_BLOCK = "A empresa está com nota CCC, e com essa nota não se emite debênture."
LIMIT_BLOCK = "A empresa já deve o máximo que o mercado aceita hoje."

# A nota e o adicional ao ano que ela paga
type _Price = tuple[CreditGrade, Decimal]


def _investor_sold(issuance: DebentureIssuanceDTO) -> Decimal:
    """O que os investidores de fora já compraram da emissão."""
    return sum(issuance.investor_sales.values(), Decimal(0))


def _issuance_view(issuance: DebentureIssuanceDTO) -> CompanyDebentureIssuanceDTO:
    investors = _investor_sold(issuance)
    return CompanyDebentureIssuanceDTO(
        asset_uuid=issuance.asset.asset_uuid,
        issued_on=issuance.issued_on,
        maturity_date=issuance.asset.maturity_date,
        spread=issuance.asset.interest_rate,
        volume=issuance.volume.quantize(CENT),
        sold=issuance.sold.quantize(CENT),
        sold_to_room=(issuance.sold - investors).quantize(CENT),
        sold_to_investors=investors.quantize(CENT),
    )


def _sessions(issued_on: date, day: date) -> int:
    """Os pregões de `issued_on` a `day`, os dois contados."""
    return business_days_between(issued_on - timedelta(days=1), day)


class DebtDesk(Protocol):
    """O que a dívida pede ao livro das debêntures, que guarda as emissões e os créditos."""

    def find(self, asset_uuid: UUID) -> DebentureIssuanceDTO | None: ...

    def company_issuances(self) -> list[DebentureIssuanceDTO]: ...

    def open_company_issuance(
        self,
        company_id: int,
        asset: FixedIncomeAssetDTO,
        *,
        grade: CreditGrade,
        volume: Decimal,
    ) -> None: ...

    def reserve(
        self, asset_uuid: UUID, value: Decimal, *, investors: bool = False
    ) -> None: ...

    def rate_company(
        self,
        company_id: int,
        grade: CreditGrade | None,
        refusal: Callable[[UUID], str | None],
    ) -> None: ...

    def default_company(
        self,
        asset_uuids: Collection[UUID],
        *,
        debt: Decimal,
        cash: Decimal,
        investors: Decimal = ...,
    ) -> tuple[Decimal, Decimal, Decimal]: ...


@dataclass
class _Line:
    """O que a empresa deve numa emissão."""

    asset_uuid: UUID
    company_id: int
    # Tudo o que se vendeu dela, rendendo como um título só; nulo antes da primeira venda
    position: FixedIncomePosition | None = None
    # A parte que os investidores de fora da sala compraram; nula antes da primeira compra
    investors: FixedIncomePosition | None = None
    # O vencimento foi pago
    settled: bool = False
    # A empresa quebrou e os credores receberam
    defaulted: bool = False

    @property
    def open(self) -> bool:
        return not self.settled and not self.defaulted

    @property
    def value(self) -> Decimal:
        return self.position.current_value if self.position else Decimal(0)

    @property
    def investor_value(self) -> Decimal:
        return self.investors.current_value if self.investors else Decimal(0)

    @property
    def investor_applied(self) -> Decimal:
        return self.investors.total_applied if self.investors else Decimal(0)

    def accrue(self, day: date) -> None:
        for position in (self.position, self.investors):
            if position is not None:
                position.accrue(day)

    def invest(self, asset: FixedIncomeAssetDTO, value: Decimal, day: date) -> None:
        """Soma uma venda de `value` à dívida."""
        self.position = _bought(self.position, asset, value, day)

    @property
    def interest(self) -> Decimal:
        """O juro que a emissão somou desde a primeira venda."""
        position = self.position
        return (
            position.current_value - position.total_applied if position else Decimal(0)
        )


def _bought(
    position: FixedIncomePosition | None,
    asset: FixedIncomeAssetDTO,
    value: Decimal,
    day: date,
) -> FixedIncomePosition:
    """A posição com uma compra de `value` em `day`: aberta por ela, se é a primeira."""
    if position is None:
        return FixedIncomePosition.open(asset, value, day)
    position.invest(value)
    return position


def _replayed(
    asset: FixedIncomeAssetDTO, sales: dict[date, Decimal], today: date
) -> FixedIncomePosition | None:
    """Refaz uma posição dia a dia, na ordem em que ela nasceu: o rendimento do dia e, depois,
    o que se comprou nele."""
    if not sales:
        return None
    day = min(sales)
    position = FixedIncomePosition.open(asset, sales[day], day)
    while (day := next_business_day(day)) <= today:
        position.accrue(day)
        if day in sales:
            position.invest(sales[day])
    return position


def investor_demand(
    grade: CreditGrade,
    *,
    volume: Decimal,
    room_sold: Decimal,
    bought: Decimal,
    sessions: int,
    elapsed: int,
) -> Decimal:
    """Quanto os investidores de fora compram de uma emissão no fechamento de hoje.

    Eles levam, até o último pregão em que ela fica à venda, a parte da nota no que a sala
    deixou (`volume` menos `room_sold`), em passos iguais a cada pregão: depois de `elapsed`
    dos `sessions` pregões, a fração deles daquela parte. `bought` é o que já levaram."""
    left_by_room = max(Decimal(0), volume - room_sold)
    share = INVESTOR_DEBT_SHARE[grade] * min(elapsed, sessions) / max(1, sessions)
    return max(Decimal(0), left_by_room * share - bought).quantize(CENT, ROUND_DOWN)


def _cdi(day: date) -> Decimal:
    return index_rate_on(RateIndexType.CDI, day)


class CompanyDebt:
    """As emissões das empresas de uma partida: o emissor do título e o que cada uma deve.

    Os métodos rodam com o lock da simulação."""

    def __init__(
        self,
        book: CompanyBook,
        desk: DebtDesk,
        fund_operators: Callable[[UUID], list[int]],
        investor_pool: InvestorPool,
    ) -> None:
        self._book = book
        self._desk = desk
        # O dinheiro dos investidores de fora da sala
        self._pool = investor_pool
        self._engine = book.engine
        # Quem opera a gestora dona de uma conta
        self._fund_operators = fund_operators
        # O juro de cada empresa que já entrou no lucro de um mês fechado
        self._booked: defaultdict[int, Decimal] = defaultdict(Decimal)
        today = self._engine.current_date
        self._lines: dict[UUID, _Line] = {}
        for issuance in desk.company_issuances():
            line = self._add_line(issuance)
            line.defaulted = issuance.defaulted_on is not None
            line.settled = (
                not line.defaulted
                and redemption_date(issuance.asset.maturity_date) <= today
            )
            self._replay(line, issuance, today)
        self._engine.fixed_broker.register_issuer(self)

    def _add_line(self, issuance: DebentureIssuanceDTO) -> _Line:
        asset_uuid = issuance.asset.asset_uuid
        line = _Line(asset_uuid, required(issuance.company_id))
        self._lines[asset_uuid] = line
        return line

    def _replay(self, line: _Line, issuance: DebentureIssuanceDTO, today: date) -> None:
        """Refaz a dívida, e a parte dela dos investidores de fora, até hoje."""
        line.position = _replayed(issuance.asset, issuance.sales, today)
        line.investors = _replayed(issuance.asset, issuance.investor_sales, today)

    # =========================
    # Quanto a empresa deve
    # =========================

    def _open_lines(self, company_id: int) -> list[_Line]:
        return [
            line
            for line in self._lines.values()
            if line.company_id == company_id and line.open
        ]

    def _issuance(self, line: _Line) -> DebentureIssuanceDTO:
        return required(self._desk.find(line.asset_uuid))

    def debt(self, company_id: int) -> Decimal:
        return sum(
            (line.value for line in self._open_lines(company_id)), Decimal(0)
        ).quantize(STORED)

    def _on_sale(self, company_id: int) -> Decimal:
        """O que a emissão à venda ainda pode vender; zero sem emissão à venda."""
        return sum(
            (
                left
                for line in self._open_lines(company_id)
                if (issuance := self._issuance(line)).closed_on is None
                and (left := issuance.volume - issuance.sold) >= MIN_AMOUNT
            ),
            Decimal(0),
        )

    def _in_debt(self, company_id: int) -> bool:
        """Deve ou tem debênture à venda."""
        return self.debt(company_id) > 0 or self._on_sale(company_id) > 0

    def interest_due(self, company_id: int) -> Decimal:
        """O juro que a dívida somou e nenhum mês fechado levou ao lucro."""
        accrued = sum(
            (
                line.interest
                for line in self._lines.values()
                if line.company_id == company_id and not line.defaulted
            ),
            Decimal(0),
        )
        return max(Decimal(0), (accrued - self._booked[company_id]).quantize(STORED))

    def book_interest(self, company_id: int, interest: Decimal) -> None:
        """Conta o juro que um mês fechado levou ao lucro."""
        self._booked[company_id] += interest

    def _yearly(self, company_id: int, day: date) -> list[tuple[Decimal, Decimal]]:
        """O que cada emissão deve e a taxa ao ano dela em `day`."""
        cdi = _cdi(day)
        return [
            (line.value, compose(cdi, self._issuance(line).asset.interest_rate))
            for line in self._open_lines(company_id)
        ]

    def monthly_interest(self, company_id: int) -> Decimal:
        """O juro de um mês inteiro da dívida de hoje."""
        return sum(
            (
                value * period_rate(rate, MONTHS_PER_YEAR)
                for value, rate in self._yearly(company_id, self._engine.current_date)
            ),
            Decimal(0),
        ).quantize(STORED)

    def _owed_at_redemption(self, line: _Line, today: date) -> Decimal:
        """O que a emissão vai dever no dia do resgate: o que deve hoje mais o juro até lá,
        com o CDI de hoje."""
        position = line.position
        if position is None or line.value <= 0:
            return Decimal(0)
        return project(position.asset, line.value, today).gross_amount

    def due_by(self, company_id: int, day: date) -> Decimal:
        """O que a empresa paga nos vencimentos até `day`, cada um com o juro até ele, em
        centavos para cima: é o caixa que ela precisa guardar."""
        today = self._engine.current_date
        return sum(
            (
                self._owed_at_redemption(line, today)
                for line in self._open_lines(company_id)
                if self._due(line, day)
            ),
            Decimal(0),
        ).quantize(CENT, ROUND_UP)

    def next_maturity(self, company: Company) -> CompanyDebtMaturityDTO | None:
        """O próximo vencimento com dinheiro a pagar, o valor e quanto falta no caixa de
        hoje; nulo sem debênture vendida em aberto."""
        company_id = company.terms.id
        days = [
            redemption_date(self._issuance(line).asset.maturity_date)
            for line in self._open_lines(company_id)
            if line.value > 0
        ]
        if not days:
            return None
        day = min(days)
        amount = self.due_by(company_id, day)
        cash = self._engine.get_cash(company.account.client_id).quantize(
            CENT, ROUND_DOWN
        )
        return CompanyDebtMaturityDTO(
            on=day,
            amount=amount,
            cash=cash,
            shortfall=max(Decimal(0), amount - cash),
            # Na virada do mês o vencimento sai antes do faturamento do mês que fechou
            before_revenue=subtract_business_days(day, 1).month != day.month,
        )

    def sold_issuances(
        self, company_id: int
    ) -> list[tuple[DebentureIssuanceDTO, date | None]]:
        """As emissões que a empresa vendeu, cada uma com o dia em que ela pagou tudo no
        vencimento; nulo na que ela ainda deve ou não pagou porque quebrou."""
        return [
            (
                issuance,
                redemption_date(issuance.asset.maturity_date) if line.settled else None,
            )
            for line in self._lines.values()
            if line.company_id == company_id
            and (issuance := self._issuance(line)).sold > 0
        ]

    # =========================
    # A nota
    # =========================

    def _grader(self, company: Company, today: date) -> Callable[..., CreditGrade]:
        """A conta da nota da empresa com os números de hoje; recebe a emissão nova
        (`new_debt` e `new_debt_rate`), quando há."""
        terms = company.terms
        founded_on = terms.state.founded_on
        recent = repository.company.months(terms.id)[-MONTHS_PER_YEAR:]
        annual_cost = sum(
            (value * rate for value, rate in self._yearly(terms.id, today)), Decimal(0)
        )
        return partial(
            company_grade,
            months_alive=months_between(founded_on, today)
            - (today.day < founded_on.day),
            operating_profit_12m=sum(
                (m.profit + m.tax + m.interest for m in recent), Decimal(0)
            ),
            interest_12m=max(
                sum((m.interest for m in recent), Decimal(0)), annual_cost
            ),
            debt=self.debt(terms.id),
            equity=self._book.state(company).equity,
        )

    def _current_grade(self, company: Company) -> CreditGrade:
        """A nota que a empresa tem hoje: a gravada de quem deve, a da conta de quem não."""
        stored = company.terms.state.grade
        if stored is not None and self._in_debt(company.terms.id):
            return stored
        return self._grader(company, self._engine.current_date)()

    def shown_grade(
        self, company_id: int, stored: CreditGrade | None
    ) -> CreditGrade | None:
        """A nota que a sala vê: só a de quem deve ou tem debênture à venda."""
        return stored if self._in_debt(company_id) else None

    def rate(self, company: Company) -> None:
        """Refaz a nota da empresa; quem chama grava a empresa."""
        grade = self._grader(company, self._engine.current_date)()
        self._set_grade(company, grade)

    def _set_grade(self, company: Company, grade: CreditGrade) -> None:
        state = company.terms.state.model_copy(update={"grade": grade})
        company.terms = company.terms.model_copy(update={"state": state})
        self.publish_grade(company)

    def publish_grade(self, company: Company) -> None:
        """Entrega ao livro das debêntures a nota que dá o preço dos títulos da empresa."""
        self._desk.rate_company(
            company.terms.id,
            company.terms.state.grade,
            partial(self._refusal, company.terms.id),
        )

    def _price(self, company: Company, volume: Decimal) -> _Price:
        """A nota e o adicional com que uma emissão de `volume` nasce: a nota de depois dela,
        contada como se vendesse inteira e pagando os juros da própria taxa."""
        today = self._engine.current_date
        grade_with = self._grader(company, today)
        cdi = _cdi(today)
        for grade in GRADES:
            spread = spread_of(DebentureKind.COMMON, grade)
            after = grade_with(new_debt=volume, new_debt_rate=compose(cdi, spread))
            if GRADES.index(after) <= GRADES.index(grade):
                return grade, spread
        return CreditGrade.CCC, spread_of(DebentureKind.COMMON, CreditGrade.CCC)

    # =========================
    # O que as telas mostram
    # =========================

    def _limit(self, company: Company) -> tuple[Decimal, Decimal]:
        """O teto da dívida e quanto cabe nele, contando o que está à venda."""
        equity = max(Decimal(0), self._book.state(company).equity)
        limit = (DEBT_LIMIT * equity).quantize(CENT, ROUND_DOWN)
        company_id = company.terms.id
        room = limit - self.debt(company_id) - self._on_sale(company_id)
        return limit, max(Decimal(0), room).quantize(CENT, ROUND_DOWN)

    def new_issue_terms(self, company: Company) -> tuple[Decimal, Decimal]:
        """Quanto ainda cabe de dívida nova (nada na nota CCC, que não emite) e o juro ao ano
        que ela pagaria hoje, pela nota de agora."""
        grade = self._current_grade(company)
        rate = compose(
            _cdi(self._engine.current_date), spread_of(DebentureKind.COMMON, grade)
        )
        if grade is CreditGrade.CCC:
            return Decimal(0), rate
        return self._limit(company)[1], rate

    def _issue_block(
        self, company: Company, grade: CreditGrade, available: Decimal
    ) -> str | None:
        """O que recusa hoje qualquer emissão da empresa, seja qual for o valor."""
        if self._on_sale(company.terms.id) > 0:
            return ON_SALE_BLOCK
        if grade is CreditGrade.CCC:
            return CCC_BLOCK
        return LIMIT_BLOCK if available < MIN_AMOUNT else None

    def view(self, company: Company) -> CompanyDebtDTO:
        company_id = company.terms.id
        grade = self._current_grade(company)
        limit, available = self._limit(company)
        issuances = [self._issuance(line) for line in self._open_lines(company_id)]
        return CompanyDebtDTO(
            grade=grade,
            debt=self.debt(company_id).quantize(CENT),
            limit=limit,
            available=available,
            issue_block=self._issue_block(company, grade, available),
            spread=spread_of(DebentureKind.COMMON, grade),
            next_maturity=self.next_maturity(company),
            issuances=[
                _issuance_view(issuance)
                for issuance in issuances
                # A que encerrou sem nenhuma venda não deve nada
                if issuance.sold > 0 or issuance.closed_on is None
            ],
        )

    def preview(self, company: Company, volume: Decimal) -> CompanyDebtPreviewDTO:
        grade, spread = self._price(company, volume)
        rate = compose(_cdi(self._engine.current_date), spread)
        return CompanyDebtPreviewDTO(
            grade_after=grade,
            spread=spread,
            monthly_interest=(volume * period_rate(rate, MONTHS_PER_YEAR)).quantize(
                CENT
            ),
        )

    # =========================
    # Emissão
    # =========================

    def issue(self, company: Company, volume: Decimal, term_months: int) -> None:
        """Põe à venda, até o fim do mês, uma debênture da empresa."""
        terms = company.terms
        if volume < MIN_AMOUNT:
            raise UnprocessableEntityError(
                f"A emissão mínima é de {format_money(MIN_AMOUNT)}."
            )
        if self._on_sale(terms.id) > 0:
            raise ConflictError(ON_SALE_BLOCK)
        _, available = self._limit(company)
        if volume > available:
            raise UnprocessableEntityError(
                f"A dívida vai até {DEBT_LIMIT} vezes o patrimônio: cabem mais "
                f"{format_money(available)}."
            )
        if self._current_grade(company) is CreditGrade.CCC:
            raise UnprocessableEntityError(CCC_BLOCK)
        grade, spread = self._price(company, volume)
        if grade is CreditGrade.CCC:
            raise UnprocessableEntityError(
                "Com essa emissão a nota da empresa cairia para CCC, e com essa nota não "
                "se emite debênture."
            )
        today = self._engine.current_date
        maturity = add_months(today, term_months)
        # O título de termos iguais é o mesmo: a emissão refeita reaproveita a linha dele
        number = sum(line.company_id == terms.id for line in self._lines.values())
        asset = FixedIncomeAssetDTO(
            asset_uuid=uuid5(
                NAMESPACE_URL,
                f"company-debenture:{terms.id}:{today}:{number}:{maturity}:{spread}",
            ),
            name=f"Debênture {terms.ticker} {maturity:%m/%Y}",
            issuer=terms.name,
            investment_type=FixedIncomeType.DEBENTURE,
            rate_index=RateIndexType.CDI,
            maturity_date=maturity,
            interest_rate=spread,
            offered_until=next_month_start(today) - timedelta(days=1),
        )
        with unit_of_work():
            self._desk.open_company_issuance(
                terms.id, asset, grade=grade, volume=volume
            )
            self._add_line(required(self._desk.find(asset.asset_uuid)))
            self._set_grade(company, grade)
            self._book.record(company)

    # =========================
    # O emissor do título
    # =========================

    def issues(self, asset: FixedIncomeAssetDTO) -> bool:
        return asset.asset_uuid in self._lines

    def _refusal(self, company_id: int, client_id: UUID) -> str | None:
        """Por que a conta não compra a dívida da empresa; nulo na que pode."""
        company = self._book.market.find_by_id(company_id)
        if company is None:
            return None
        owner = company.terms.manager_player_id
        if any(
            player.id == owner and player.client_id == client_id
            for player in self._book.market.participants()
        ):
            return "O dono não compra a dívida da própria empresa."
        if owner in self._fund_operators(client_id):
            return "A gestora não compra a dívida da empresa de quem a gere."
        return None

    def on_sale(
        self, client_id: UUID, asset: FixedIncomeAssetDTO, value: Decimal
    ) -> None:
        line = self._lines[asset.asset_uuid]
        if reason := self._refusal(line.company_id, client_id):
            raise ConflictError(reason)
        self._desk.reserve(asset.asset_uuid, value)
        line.invest(asset, value, self._engine.current_date)
        company = self._book.market.by_id(line.company_id)
        self._engine.add_cash(
            company.account.client_id, value, CashflowEventType.COMPANY_DEBT_RAISED
        )
        self._book.record(company)

    def on_repayment(self, asset: FixedIncomeAssetDTO, gross: Decimal) -> bool:
        line = self._lines[asset.asset_uuid]
        today = self._engine.current_date
        # O título recolhido antes do vencimento passa ao mercado, e a dívida segue a mesma
        if today < redemption_date(asset.maturity_date):
            return True
        if line.open:
            self._settle(line.company_id, today)
        if line.defaulted:
            return False
        company = self._book.market.by_id(line.company_id)
        self._engine.add_cash(
            company.account.client_id, -gross, CashflowEventType.COMPANY_DEBT_PAID
        )
        return True

    def on_transfer(self, source: UUID, target: UUID) -> None:
        """Os créditos da quebra são pagos no dia: nada da empresa espera a conta."""

    # =========================
    # Pregão, vencimento e quebra
    # =========================

    def on_open(self, today: date) -> None:
        """O rendimento do dia e o vencimento que nenhuma carteira cobrou: o do mercado de
        fora."""
        self._accrue(today)
        due = {
            line.company_id
            for line in self._lines.values()
            if line.open and self._due(line, today)
        }
        for company_id in sorted(due):
            self._settle(company_id, today)

    def _accrue(self, today: date) -> None:
        for line in self._lines.values():
            if line.open:
                line.accrue(today)

    def on_close(self, today: date) -> None:
        """Depois da sala, os investidores de fora compram a parte deles de cada emissão à
        venda; as emissões do dia dividem o dinheiro livre deles."""
        wanted: list[tuple[_Line, DebentureIssuanceDTO, Decimal]] = []
        for line in self._lines.values():
            issuance = self._issuance(line)
            offered_until = issuance.asset.offered_until
            if (
                not line.open
                or issuance.closed_on is not None
                or offered_until is None
                or today > offered_until
            ):
                continue
            bought = _investor_sold(issuance)
            demand = investor_demand(
                issuance.grade,
                volume=issuance.volume,
                room_sold=issuance.sold - bought,
                bought=bought,
                sessions=_sessions(issuance.issued_on, offered_until),
                elapsed=_sessions(issuance.issued_on, today),
            )
            demand = min(demand, issuance.volume - issuance.sold)
            if demand >= MIN_AMOUNT:
                wanted.append((line, issuance, demand))
        if not wanted:
            return
        grants = self._pool.lend(INVESTOR_RISK, [demand for _, _, demand in wanted])
        for (line, issuance, _), grant in zip(wanted, grants, strict=True):
            value = grant.quotas * CENT
            if value >= MIN_AMOUNT:
                self._sell_to_investors(line, issuance.asset, value, grant, today)

    def _sell_to_investors(
        self,
        line: _Line,
        asset: FixedIncomeAssetDTO,
        value: Decimal,
        grant: QuotaGrant,
        today: date,
    ) -> None:
        company = self._book.market.by_id(line.company_id)
        with unit_of_work():
            self._desk.reserve(asset.asset_uuid, value, investors=True)
            self._pool.spend(grant.paid)
            line.invest(asset, value, today)
            line.investors = _bought(line.investors, asset, value, today)
            self._engine.add_cash(
                company.account.client_id,
                value,
                CashflowEventType.COMPANY_DEBT_RAISED,
            )
            self._book.record(company)

    def _due(self, line: _Line, today: date) -> bool:
        return redemption_date(self._issuance(line).asset.maturity_date) <= today

    def _settle(self, company_id: int, today: date) -> None:
        """Paga o que vence hoje da empresa, todos os credores juntos: o caixa paga a soma
        inteira, ou a empresa quebra antes de pagar o primeiro."""
        company = self._book.market.by_id(company_id)
        self._accrue(today)
        due = {
            line.asset_uuid: line
            for line in self._open_lines(company_id)
            if self._due(line, today)
        }
        broker = self._engine.fixed_broker
        in_wallets: defaultdict[UUID, Decimal] = defaultdict(Decimal)
        payments = Decimal(0)
        for holder in self._book.holder_accounts():
            for asset_uuid, position in broker.get_fixed_positions(holder).items():
                if asset_uuid not in due:
                    continue
                position.accrue(today)
                in_wallets[asset_uuid] += position.current_value
                payments += issuer_payment(broker.maturity_breakdown(position))
        outside = {
            asset_uuid: max(Decimal(0), line.value - in_wallets[asset_uuid]).quantize(
                CENT
            )
            for asset_uuid, line in due.items()
        }
        market = sum(outside.values(), Decimal(0))
        client_id = company.account.client_id
        need = payments + market
        if self._engine.get_cash(client_id) < need:
            # O caixa preso numa ordem da empresa volta para pagar a dívida
            self._engine.matching_engine.cancel_all(client_id)
            self._book.market.buyback.sync(company)
        if self._engine.get_cash(client_id) < need:
            self._book.break_companies([company], today)
            return
        if market:
            self._engine.add_cash(
                client_id, -market, CashflowEventType.COMPANY_DEBT_PAID
            )
        # A parte do mercado de fora que é dos investidores volta ao bolso deles
        applied = sum((line.investor_applied for line in due.values()), Decimal(0))
        if applied > 0:
            self._pool.repaid(
                INVESTOR_RISK,
                applied,
                sum(
                    (
                        min(line.investor_value.quantize(CENT), outside[asset_uuid])
                        for asset_uuid, line in due.items()
                    ),
                    Decimal(0),
                ),
            )
        for line in due.values():
            line.settled = True

    def default(self, company: Company, cash: Decimal) -> tuple[Decimal, Decimal]:
        """A empresa quebrou: os credores repartem o `cash`. Devolve o devido e o pago."""
        company_id = company.terms.id
        self._accrue(self._engine.current_date)
        lines = self._open_lines(company_id)
        if not lines:
            return Decimal(0), Decimal(0)
        owed, paid, to_investors = self._desk.default_company(
            [line.asset_uuid for line in lines],
            debt=self.debt(company_id),
            cash=cash,
            investors=sum((line.investor_value for line in lines), Decimal(0)),
        )
        applied = sum((line.investor_applied for line in lines), Decimal(0))
        if applied > 0:
            self._pool.repaid(INVESTOR_RISK, applied, to_investors)
        for line in lines:
            line.defaulted = True
        return owed, paid
