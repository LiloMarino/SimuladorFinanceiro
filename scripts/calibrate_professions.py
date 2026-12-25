"""
Calibra as profissões contra a história do banco: cada mês a renda líquida menos a
despesa entra num caixa que rende o CDI, sem motor e sem backtest, e o patrimônio final de
cada profissão é comparado ao do poupador da sala (o salário da sala, com o mesmo
reajuste, sem demissão e sem mecânica, com a sobra no CDI). Cada razão sai com a mecânica
da profissão (a política do bot dela decide as ações do mês) e sem ela (estado sempre
inicial). A economia é a história, sem governo.

Uso: `pnpm calibrate:professions --json logs/calibration.json --html logs/calibration.html`.
A saída em texto vai ao terminal, ou ao arquivo de `--output`. Como só lê o banco, o padrão
é o banco de teste (`POSTGRES_TEST_DATABASE_URL` do `.env`); `--database current` usa o que
o ambiente aponta. `--rooms ipca|flat|both` escolhe as salas (com e sem correção do
salário pelo IPCA) e `--only CLT,BANKER` limita as linhas medidas. `--tuning ajuste.json`
troca campos da regra de profissão (`rules`), da curva (`curves`), dos degraus da escada acadêmica
(`academic_steps`), constantes de módulo
(`constants`, por módulo e nome, valendo em todos os módulos que a leem) e as taxas da herança
só durante a rodada, para testar números sem editar o código; `--compare anterior.json` desenha no HTML as curvas de uma
rodada anterior tracejadas.

A medida de cada profissão é a razão entre o patrimônio final dela e o do poupador da
sala, em cada cenário (ano de início e semente do sorteio). A mediana é o valor do meio
dos cenários: razão 1,2 é 20% a mais de patrimônio que o poupador, e 0,8 é 20% a menos.
Os cinco alarmes olham as medianas com a mecânica: a mecânica não vale (mediana com a
mecânica menor ou igual à sem), a profissão é a primeira em todo horizonte de toda sala em
que existe, é a última em todos, fica abaixo do piso de 0,8 do poupador em algum horizonte, ou
passa de 1,5 vez a mediana da segunda colocada no mesmo horizonte da mesma sala. O
Comissionado entra no piso pela média das duas fases em cada cenário.
"""

import argparse
import html
import importlib
import json
import logging
import statistics
import sys
import time
from calendar import monthrange
from collections import Counter
from collections.abc import Iterator
from dataclasses import dataclass, replace
from datetime import date
from decimal import ROUND_HALF_EVEN, Decimal
from functools import cache, lru_cache
from pathlib import Path
from typing import Any
from uuid import uuid4

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict

from backend import config
from backend.config.env_settings import ENV_PATH
from backend.core import graduate, professions, repository
from backend.core.administrator import exam_open, exam_passed
from backend.core.dates import add_months
from backend.core.dto.life import default_life_events
from backend.core.dto.profession import (
    ENROLL_PREFIX,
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
    LockExchange,
    MechanicAction,
    MechanicState,
    RedeemPension,
    RetireeState,
    SellCapital,
    SetExportMix,
    SetPrice,
    SetReinvestShare,
    SwitchSector,
    WelfareState,
    initial_state,
)
from backend.core.dto.real_estate import PropertyDraft, PropertyDTO
from backend.core.entrepreneur import BOT_SELL_SHARE
from backend.core.enum import (
    AcademicStep,
    IndicatorSeries,
    LifeEventKey,
    Profession,
    PropertyStatus,
)
from backend.core.exceptions.http_exceptions import ConflictError
from backend.core.exporter import (
    BOT_DOLLAR_AVERAGE_MONTHS,
    BOT_LOCK_MONTHS,
    BOT_LOCK_SHARE,
    forward_dollar,
)
from backend.core.graduate import concluded as step_concluded
from backend.core.indicators import (
    annual_index_rate,
    last_known_rate,
    last_known_value,
    month_turns,
    monthly_average_rate,
    recent_focus_rate,
)
from backend.core.life_budget import LifeBudget, no_mechanic_state
from backend.core.locked_assets import LOCKED_EXITS
from backend.core.money import round_cents
from backend.core.pension import months_in_plan, real_rate, redeem_net
from backend.core.professions import inheritance_rate
from backend.core.rates import STORED_RATE_STEP, from_percent
from backend.core.real_estate import (
    SALE_MONTHS,
    becomes_vacant,
    bought_draft,
    initial_drafts,
    is_rented_again,
    offers_of,
    rent_of,
    rent_on,
    sale_proceeds,
    vacancy_chance,
    value_of,
)
from backend.core.utils import is_business_day, next_business_day
from backend.core.welfare import course_concluded
from backend.features.credit.credit_book import PayrollLoan
from backend.features.credit.loan import LoanState
from backend.features.credit.rules import (
    PAYROLL_MARGIN,
    PAYROLL_SPREAD,
)
from backend.features.economy.growth import (
    NEUTRAL_UNEMPLOYMENT,
    MacroCourse,
    history_dollar,
    layoff_factor_of,
    stocks_drawdown,
)
from backend.features.fixed_income import treasury
from backend.features.fixed_income.house_cdb import house_rate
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
from backend.features.profession.clt import (
    after_layoff,
    after_month,
    clear_overtime_waiting,
    end_overtime,
    overtime_ends_with_recession,
    overtime_returns,
)
from backend.features.profession.entrepreneur import pay_month as capital_pay_month
from backend.features.profession.entrepreneur import (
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
    policy_purchase,
    policy_sales,
)
from backend.features.profession.mechanics import MECHANICS, apply_action
from backend.features.profession.pension import (
    open_balance,
    policy_convert_amount,
    policy_redeem_amount,
)
from backend.features.profession.pension import pay_month as pension_pay_month
from backend.features.profession.policy import policy_action
from backend.features.profession.public_servant import (
    PAYROLL_TERM_MONTHS,
    PayrollMove,
    payroll_amount,
    payroll_policy,
)
from backend.features.profession.reserve import Reserve
from backend.features.profession.welfare import (
    mark_negative_cash,
    month_turn,
    policy_enroll,
    release,
    release_due,
)
from backend.features.simulation.life_events import salary_skipped
from backend.features.simulation.simulation_engine import OFFER_COMMISSION_RATE

DATABASE_CHOICES = ("test", "current")

# A sala de referência: o salário, a despesa e o caixa de quem entra na partida
SALARY = Decimal(8000)
EXPENSE = Decimal(5000)
CASH = Decimal(10000)
WITHDRAWAL_RATE = Decimal("0.04")
# Demissões sorteadas por ano e o jogador único da sala (a semente dos sorteios usa os dois)
PER_YEAR = 3
USER_ID = 1
SEEDS = tuple(range(1, 9))
FIRST_START_YEAR = 2000
LAST_START_YEAR = 2021
END_LIMIT = date(2026, 1, 1)
HORIZONS = (5, 10, 20, 26)
# O piso do alarme 4: a razão mediana com a mecânica não desce abaixo disto em horizonte nenhum
FLOOR = 0.8
# O teto do alarme 5: a razão mediana com a mecânica não passa disto em horizonte nenhum
CEILING = 3.0
# O Comissionado entra no relatório como uma linha só, pela média das duas fases em cada cenário
COMMISSIONED_KEY = "COMMISSIONED"
COMMISSIONED_PHASES = ("COMMISSIONED_IN", "COMMISSIONED_OUT")
# O imóvel precisa do índice de preços de imóveis, que a história só tem a partir de 2001
LANDLORD_FIRST_YEAR = 2001
# O CDB da casa vence em 36 meses
HOUSE_CDB_MONTHS = BOT_HOUSE_CDB_YEARS * 12
# Mandatos alternados do Comissionado: cada um dura 4 anos
MANDATE_YEARS = 4
# Razão de 5 contra 26 anos que separa "começo forte" e "fim de jogo" de "constante"
FORMAT_TOLERANCE = 0.10
FORMAT_LATE_HORIZON = 26
FORMAT_FALLBACK_HORIZON = 20

# Rendas que dependem do que a sala negocia: constantes medidas uma única vez.
# BROKER_ROOM_VOLUME: média do volume mensal negociado (`event.get_traded_volume`) nos 12
# primeiros meses de 4 partidas salvas do banco de teste (médias de R$ 85.918, 76.039,
# 126.228 e 102.282), arredondada para R$ 100.000. A comissão de 0,05% do volume dá
# cerca de R$ 50 por mês para quem divide o volume com ninguém.
BROKER_ROOM_VOLUME = Decimal(100_000)
# OFFERS_ROOM_RAISED: captação mensal média das ofertas de fundo (eventos
# `FUND_OFFER_PROCEEDS`) em 3 partidas salvas do banco de teste (médias de R$ 23 mil, 3 mil
# e 2,9 mil), arredondada para R$ 10.000; a comissão de 1% dá cerca de R$ 100 por mês.
# É a constante mais frágil: a captação varia uma ordem de grandeza entre partidas.
OFFERS_ROOM_RAISED = Decimal(10_000)

# As profissões em que o sorteio de uma semente muda o caminho além da demissão
DRAWN_PROFESSIONS = frozenset({Profession.LANDLORD, Profession.ADMINISTRATOR})
# As que têm política de bot: as mecânicas registradas, mais o Locador, o Bancário e o Servidor
POLICY_PROFESSIONS = frozenset(MECHANICS) | {
    Profession.LANDLORD,
    Profession.BANKER,
    Profession.PUBLIC_SERVANT,
}


@dataclass(frozen=True)
class Room:
    key: str
    label: str
    inflation_adjusted: bool


ROOMS = {
    "ipca": Room("ipca", "com correção pelo IPCA", True),
    "flat": Room("flat", "sem correção", False),
}


@dataclass(frozen=True)
class Line:
    """Uma linha da tabela: uma profissão, ou uma das duas fases do Comissionado."""

    key: str
    label: str
    profession: Profession
    # Só o Comissionado: se o primeiro mandato dele começa no governo
    starts_in_government: bool | None = None

    @property
    def has_policy(self) -> bool:
        return self.profession in POLICY_PROFESSIONS

    def exists_in(self, room: Room, year: int) -> bool:
        if self.profession is Profession.FREELANCER:
            return room.inflation_adjusted
        if self.profession is Profession.LANDLORD:
            return year >= LANDLORD_FIRST_YEAR
        return True


LINES = (
    Line("CLT", "CLT", Profession.CLT),
    Line("PUBLIC_SERVANT", "Servidor", Profession.PUBLIC_SERVANT),
    Line("ENTREPRENEUR", "Empreendedor", Profession.ENTREPRENEUR),
    Line("RETIREE", "Aposentado", Profession.RETIREE),
    Line("WELFARE", "Auxílio", Profession.WELFARE),
    Line("LANDLORD", "Locador", Profession.LANDLORD),
    Line("EXPORTER", "Exportador", Profession.EXPORTER),
    Line("BANKER", "Bancário", Profession.BANKER),
    Line("FREELANCER", "Autônomo", Profession.FREELANCER),
    Line("BROKER", "Corretor", Profession.BROKER),
    Line("HEIR", "Herdeiro", Profession.HEIR),
    Line("NEW_GRADUATE", "Recém-formado", Profession.NEW_GRADUATE),
    Line("ADMINISTRATOR", "Administrador", Profession.ADMINISTRATOR),
    Line(
        "COMMISSIONED_IN",
        "Comissionado (começa no governo)",
        Profession.COMMISSIONED,
        True,
    ),
    Line(
        "COMMISSIONED_OUT",
        "Comissionado (começa fora)",
        Profession.COMMISSIONED,
        False,
    ),
    Line("OFFERS_BANKER", "Banqueiro de ofertas", Profession.OFFERS_BANKER),
)

EVENTS = default_life_events()
HEALTH = next(event for event in EVENTS if event.key is LifeEventKey.HEALTH)


class ScratchDatabaseSettings(BaseSettings):
    url: str = Field(default="", alias="POSTGRES_TEST_DATABASE_URL")

    model_config = SettingsConfigDict(env_file=ENV_PATH, extra="ignore")


def parse_args(argv: list[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=(__doc__ or "").split("\n\n")[0])
    parser.add_argument(
        "--json", type=Path, help="grava as razões e os alarmes em JSON"
    )
    parser.add_argument(
        "--html", type=Path, help="grava o relatório HTML com as curvas"
    )
    parser.add_argument("--output", type=Path, help="grava a tabela em texto")
    parser.add_argument("--compare", type=Path, help="JSON de uma rodada anterior")
    parser.add_argument("--tuning", type=Path, help="JSON com números para trocar")
    parser.add_argument("--rooms", choices=("ipca", "flat", "both"), default="both")
    parser.add_argument("--only", help="chaves das linhas, separadas por vírgula")
    parser.add_argument("--database", choices=DATABASE_CHOICES, default="test")
    return parser.parse_args(argv)


def select_database(choice: str) -> None:
    """
    Define o banco antes do primeiro uso. A engine nasce na primeira consulta com a URL
    de `config.env`, que o import do backend já carregou do .env: é nela que vai o banco.
    """
    if choice == "current":
        return
    url = ScratchDatabaseSettings().url
    if not url:
        sys.exit(
            "POSTGRES_TEST_DATABASE_URL não está no .env (ou use --database current)."
        )
    config.env.postgres_url = url


def set_constant(module_name: str, name: str, raw: Any) -> list[str]:
    """
    Troca a constante `name` do módulo `module_name` e, em cada módulo do backend (e deste
    script) que a importou por `from ... import`, a cópia que ainda é o mesmo objeto: toda
    leitura da rodada enxerga o valor novo. Devolve os módulos trocados.
    """
    # Rodado como `python -m`, este script é o `__main__`: a constante dele mora lá, não numa segunda cópia importada
    running = sys.modules["__main__"]
    spec = getattr(running, "__spec__", None)
    if spec is not None and spec.name == module_name:
        origin = running
    else:
        origin = importlib.import_module(module_name)
    old = getattr(origin, name)
    if isinstance(old, bool):
        new: Any = bool(raw)
    elif isinstance(old, Decimal):
        new = Decimal(str(raw))
    elif isinstance(old, int):
        new = int(raw)
    else:
        new = raw
    changed = []
    for holder_name, holder in list(sys.modules.items()):
        if not holder_name.startswith(("backend", "scripts", "__main__")):
            continue
        if getattr(holder, name, None) is old:
            setattr(holder, name, new)
            changed.append(holder_name)
    return changed


def apply_tuning(path: Path) -> None:
    """Troca campos da regra (`rules`), da curva (`curves`), dos degraus da escada (`academic_steps`), constantes de módulo (`constants`) e a herança pelo JSON, só nesta rodada."""
    data = json.loads(path.read_text(encoding="utf-8"))
    for name, fields in data.get("rules", {}).items():
        rule = professions.PROFESSIONS[Profession[name]]
        changes: dict[str, Any] = {}
        for key, value in fields.items():
            if key == "career":
                changes[key] = professions.CareerCurve(
                    Decimal(str(value["final_multiple"])),
                    value["years"],
                    Decimal(str(value["layoff_weight"])),
                )
            elif isinstance(value, bool):
                changes[key] = value
            else:
                changes[key] = Decimal(str(value))
        professions.PROFESSIONS[Profession[name]] = replace(rule, **changes)
    for name, fields in data.get("curves", {}).items():
        driver = professions.IncomeDriver[name]
        professions.DRIVER_CURVES[driver] = replace(
            professions.DRIVER_CURVES[driver],
            **{key: Decimal(str(value)) for key, value in fields.items()},
        )
    for step_name, fields in data.get("academic_steps", {}).items():
        step = AcademicStep[step_name]
        graduate.STEP_RULES[step] = replace(
            graduate.STEP_RULES[step],
            **{key: Decimal(str(value)) for key, value in fields.items()},
        )
    for module_name, constants in data.get("constants", {}).items():
        for name, raw in constants.items():
            set_constant(module_name, name, raw)
    if "real_inheritance_rate" in data:
        professions.REAL_INHERITANCE_RATE = Decimal(str(data["real_inheritance_rate"]))
    if "nominal_inheritance_rate" in data:
        professions.NOMINAL_INHERITANCE_RATE = Decimal(
            str(data["nominal_inheritance_rate"])
        )


def months(start: date, end: date) -> Iterator[date]:
    """O primeiro pregão de cada mês de `start` até `end`: o dia da virada do mês no motor."""
    month = start
    while month < end:
        yield month if is_business_day(month) else next_business_day(month)
        month = date(month.year + (month.month == 12), month.month % 12 + 1, 1)


def month_end(day: date) -> date:
    return day.replace(day=monthrange(day.year, day.month)[1])


@cache
def dollar_history_start() -> date | None:
    """O primeiro dia da série do dólar; antes dele a média do bot do Exportador não conta."""
    return repository.economic.get_history(IndicatorSeries.PTAX, stored=True).start


class World:
    """As séries da história de um cenário, cada uma calculada uma vez por dia."""

    def __init__(self, start: date):
        self.start = start
        self.macro = MacroCourse(start)
        self.growth = lru_cache(None)(lambda d: self.macro.latest(d).growth)
        self.unemployment = lru_cache(None)(lambda d: self.macro.latest(d).unemployment)
        self.dollar = lru_cache(None)(lambda d: history_dollar(d, self.macro))
        self.dollar_change = lru_cache(None)(
            lambda d: (
                self.dollar(d) / self.dollar(date(d.year - 1, d.month, min(d.day, 28)))
                - 1
            )
        )
        self.rate = lru_cache(None)(annual_index_rate)
        self.layoff = lru_cache(None)(lambda d: layoff_factor_of(self.unemployment(d)))
        self.tr = lru_cache(None)(self._tr)
        self.monthly_cdi = lru_cache(None)(
            lambda d: (1 + self.rate(IndicatorSeries.CDI, d)) ** (Decimal(1) / 12) - 1
        )
        self.stocks = lru_cache(None)(
            lambda d: last_known_value(IndicatorSeries.IBOV, d)
        )
        self.drawdown = lru_cache(None)(stocks_drawdown)
        self.quarters = lru_cache(None)(
            lambda d: [
                month.growth
                for month in self.macro.months_until(d)
                if month.month_end.month % 3 == 0
            ]
        )

    @staticmethod
    def _tr(day: date) -> Decimal:
        tr = last_known_rate(IndicatorSeries.TR, day)
        return Decimal(0) if tr is None else from_percent(tr)

    def selic(self, day: date) -> Decimal:
        return self.rate(IndicatorSeries.SELIC, day)

    def budget(self, profession: Profession, inflation_adjusted: bool) -> LifeBudget:
        return LifeBudget(
            monthly_salary=SALARY,
            monthly_expense=EXPENSE,
            withdrawal_rate=WITHDRAWAL_RATE,
            inflation_adjusted=inflation_adjusted,
            start_date=self.start,
            growth_on=self.growth,
            dollar_change_on=self.dollar_change,
            dollar_on=self.dollar,
            selic_on=self.selic,
            unemployment_ratio_on=lambda d: self.unemployment(d) / NEUTRAL_UNEMPLOYMENT,
            profession=profession,
        )


@dataclass
class Position:
    """Um CDB da casa do Bancário: o saldo corrido, o rendimento do mês e o vencimento."""

    value: Decimal
    monthly: Decimal
    due: date


class Life:
    """
    Uma vida de `line` no cenário (`world`, `end`, `seed`). Com `mechanic`, a política da
    profissão age na virada de cada mês e o estado da mecânica entra na renda e no
    patrimônio; sem, o estado fica sempre inicial. A ordem do mês é a do motor: conclusões
    (curso, degrau, setor, venda de imóvel), recessão, política, volume do Corretor,
    vacância e, por fim, a renda, a despesa e os saldos da profissão.
    """

    def __init__(
        self,
        world: World,
        line: Line,
        room: Room,
        end: date,
        seed: int,
        mechanic: bool,
        refused: Counter[str],
    ):
        self.world = world
        self.line = line
        self.room = room
        self.end = end
        self.seed = seed
        self.mechanic = mechanic
        self.refused = refused
        self.profession = line.profession
        self.since = world.start
        self.state: MechanicState = self._initial_state(line.profession)
        self.items: list[PropertyDTO] = []
        self.positions: list[Position] = []
        # O consignado do Servidor: os contratos abertos e as cotas do Ibovespa que ele comprou
        self.payroll: list[PayrollLoan] = []
        self.stocks_units = Decimal(0)
        self.next_property_id = 1
        self.budget = self._budget()
        self.cash = self.budget.starting_capital(CASH, world.start, end)
        if mechanic and self.profession is Profession.LANDLORD:
            self._seed_properties()

    # Estado e orçamento

    @staticmethod
    def _initial_state(profession: Profession) -> MechanicState:
        if profession is Profession.BROKER:
            return BrokerState(volume=BROKER_ROOM_VOLUME, brokers=1)
        return initial_state(profession)

    def _budget(self) -> LifeBudget:
        budget = (
            self.world.budget(self.profession, self.room.inflation_adjusted)
            .with_mechanic_state(lambda: self.state)
            .with_profession_start(self.since)
        )
        if self.line.starts_in_government is not None:
            budget = budget.with_party(self._in_government)
        if self.mechanic and self.profession is Profession.LANDLORD:
            budget = budget.with_rented_income(self._rented_income)
        return budget

    def _in_government(self, day: date) -> bool:
        mandate = (day.year - self.world.start.year) // MANDATE_YEARS
        return (mandate % 2 == 0) == self.line.starts_in_government

    def _rented_income(self, day: date) -> Decimal:
        return sum((rent_on(item, day) for item in self.items), Decimal(0))

    def _layoff_factor(self, day: date) -> float:
        return self.world.layoff(day) * float(self.budget.layoff_weight_on(day))

    def switch_to(self, profession: Profession, day: date) -> None:
        """A troca de profissão: os patrimônios travados viram caixa pela regra de saída e a mecânica nova nasce no estado inicial."""
        for asset in self.state.locked_assets:
            self.cash += LOCKED_EXITS[asset.kind].payout(asset.value, asset.since, day)
        self.profession = profession
        self.state = initial_state(profession)
        self.since = day
        self.items = []
        self.budget = self._budget()

    def act(self, action: MechanicAction, day: date) -> bool:
        """Aplica a ação pela regra da mecânica; a recusada fica contada."""
        macro = self.world.macro.latest(day)
        try:
            self.state = apply_action(self.profession, self.state, action, day, macro)
        except ConflictError:
            self.refused[f"{self.line.key}:{action.kind}"] += 1
            return False
        return True

    # Imóveis do Locador

    def _seed_properties(self) -> None:
        rule = professions.PROFESSIONS[Profession.LANDLORD]
        start = self.world.start
        rented_multiple = rule.income_multiple * rule.rent_share
        for draft in initial_drafts(SALARY, rented_multiple, start, start):
            self._add_property(draft)

    def _add_property(self, draft: PropertyDraft) -> None:
        self.items.append(
            PropertyDTO(
                id=self.next_property_id,
                size=draft.size,
                name=draft.name,
                base_price=draft.base_price,
                offer_month=draft.offer_month,
                contract_rent=draft.contract_rent,
                contract_start=draft.contract_start,
                status=PropertyStatus.RENTED,
                vacant_since=None,
                sale_due=None,
            )
        )
        self.next_property_id += 1

    def _conclude_sales(self, day: date) -> None:
        start = self.world.start
        due = [i for i in self.items if i.sale_due is not None and i.sale_due <= day]
        for item in due:
            self.cash += sale_proceeds(value_of(item, start, day))
        self.items = [item for item in self.items if item not in due]

    def _landlord_vacancies(self, day: date) -> None:
        """Cada imóvel alugado sorteia a vacância e cada vago sorteia a volta, num contrato novo a 0,5% do valor de hoje."""
        month = day.replace(day=1)
        macro = self.world.macro.latest(day)
        chance = vacancy_chance(
            self.world.unemployment(day) / NEUTRAL_UNEMPLOYMENT, macro.growth
        )
        start = self.world.start
        updated: list[PropertyDTO] = []
        for item in self.items:
            signed_now = item.contract_start.replace(day=1) == month
            current = item
            if (
                item.status is PropertyStatus.RENTED
                and not signed_now
                and becomes_vacant(self.seed, USER_ID, month, item.id, chance)
            ):
                current = item.model_copy(
                    update={"status": PropertyStatus.VACANT, "vacant_since": day}
                )
            elif item.status is PropertyStatus.VACANT and is_rented_again(
                self.seed, USER_ID, month, item.id
            ):
                current = item.model_copy(
                    update={
                        "status": PropertyStatus.RENTED,
                        "contract_rent": rent_of(value_of(item, start, day)),
                        "contract_start": day,
                        "vacant_since": None,
                    }
                )
            updated.append(current)
        self.items = updated

    # Políticas dos bots, na ordem do motor

    def _policies(self, day: date, reserve: Reserve) -> None:
        action = policy_action(
            self.profession,
            self.state,
            day,
            self.world.macro.latest(day),
            reserve,
        )
        if action is not None:
            self.act(action, day)
        match self.profession:
            case Profession.BANKER:
                self._banker_policy(day, reserve)
            case Profession.EXPORTER:
                self._exporter_policy(day)
            case Profession.FREELANCER:
                self._freelancer_policy(day)
            case Profession.ENTREPRENEUR:
                self._entrepreneur_policy(day)
            case Profession.RETIREE:
                self._retiree_policy(day)
            case Profession.WELFARE:
                self._welfare_policy(day)
            case Profession.NEW_GRADUATE:
                self._graduate_policy(day)
            case Profession.LANDLORD:
                self._landlord_policy(day, reserve)
            case Profession.ADMINISTRATOR:
                self._administrator_policy(day)
            case Profession.PUBLIC_SERVANT:
                self._servant_policy(day)
            case _:
                pass

    def _stocks_value(self, day: date) -> Decimal:
        return self.stocks_units * (self.world.stocks(day) or Decimal(0))

    def _servant_policy(self, day: date) -> None:
        """Com o Ibovespa fundo o Servidor contrata o consignado e aplica o valor no índice; na volta ao topo vende as cotas e quita."""
        move = payroll_policy(self.world.drawdown(day), bool(self.payroll))
        price = self.world.stocks(day)
        if price is None:
            return
        if move is PayrollMove.TAKE:
            used = sum((loan.state.installment for loan in self.payroll), Decimal(0))
            margin = max(self.budget.net_salary_on(day) * PAYROLL_MARGIN - used, 0)
            rate = (
                self.world.rate(IndicatorSeries.SELIC, day) + PAYROLL_SPREAD
            ).quantize(STORED_RATE_STEP)
            amount = round_cents(payroll_amount(Decimal(margin), rate), ROUND_HALF_EVEN)
            if amount <= 0:
                return
            # Limite de dívida da nota AAA: a dívida total cabe no patrimônio líquido
            assets = self.cash + self._stocks_value(day)
            if amount > assets - 2 * self._debt(day):
                self.refused[f"{self.line.key}:payroll_room"] += 1
                return
            state = LoanState.sign(day, amount, rate, PAYROLL_TERM_MONTHS)
            self.payroll.append(
                PayrollLoan(
                    loan_id=uuid4(),
                    principal=amount,
                    term_months=PAYROLL_TERM_MONTHS,
                    state=state,
                )
            )
            self.stocks_units += amount / price
        elif move is PayrollMove.PAY_OFF:
            self.cash += self._stocks_value(day)
            self.stocks_units = Decimal(0)
            self.cash -= sum((loan.payoff_on(day) for loan in self.payroll), Decimal(0))
            self.payroll = []

    def _debt(self, day: date) -> Decimal:
        return sum((loan.payoff_on(day) for loan in self.payroll), Decimal(0))

    def _collect_payroll(self, day: date) -> None:
        """A parcela do consignado sai do salário na virada do mês, depois da renda; com o último contrato quitado, as cotas do Ibovespa viram caixa."""
        for loan in self.payroll:
            if loan.due_for_collection(day):
                self.cash -= loan.state.due_amount()
                loan.state = loan.state.advance()
        self.payroll = [loan for loan in self.payroll if not loan.is_settled]
        if not self.payroll and self.stocks_units > 0:
            self.cash += self._stocks_value(day)
            self.stocks_units = Decimal(0)

    def _banker_policy(self, day: date, reserve: Reserve) -> None:
        amount = house_cdb_amount(
            self.world.selic(day),
            monthly_average_rate(IndicatorSeries.SELIC, day, SELIC_AVERAGE_MONTHS),
            self.budget.net_salary_on(day),
            reserve,
        )
        amount = min(amount, self.cash)
        if amount <= 0:
            return
        first = day.replace(day=1)
        rates = treasury.MarketRates.on(first)
        # A calibração roda na economia da história, sem governo: o prêmio de risco é zero
        rate = house_rate(BOT_HOUSE_CDB_YEARS, rates.selic, rates.ipca, Decimal(0))
        self.cash -= amount
        self.positions.append(
            Position(
                value=amount,
                monthly=(1 + rate) ** (Decimal(1) / 12),
                due=add_months(first, HOUSE_CDB_MONTHS),
            )
        )

    def _exporter_policy(self, day: date) -> None:
        world = self.world
        state = self.state
        if not isinstance(state, ExporterState):
            return
        target = mix_target(world.dollar_change(day), world.growth(day))
        if target != state.export_share and mix_change_allowed(state, day):
            self.act(SetExportMix(share=target), day)
        state = self.state
        dollar_start = dollar_history_start()
        turn_dollars = [
            world.dollar(turn)
            for turn in month_turns(day, BOT_DOLLAR_AVERAGE_MONTHS)
            if dollar_start is not None and turn >= dollar_start
        ]
        if isinstance(state, ExporterState) and lock_wanted(
            state, world.dollar(day), turn_dollars
        ):
            locked = forward_dollar(
                world.dollar(day),
                world.rate(IndicatorSeries.CDI, day),
                world.rate(IndicatorSeries.FED_FUNDS, day),
                BOT_LOCK_MONTHS,
            )
            self.act(
                LockExchange(
                    share=BOT_LOCK_SHARE, months=BOT_LOCK_MONTHS, locked_dollar=locked
                ),
                day,
            )

    def _freelancer_policy(self, day: date) -> None:
        state = self.state
        if not isinstance(state, FreelancerState) or not price_due(
            state, self.world.start, day
        ):
            return
        budget = self.budget
        target = policy_price(
            budget.price_on(day),
            self.world.rate(IndicatorSeries.IPCA, day),
            self.world.unemployment(day),
            NEUTRAL_UNEMPLOYMENT,
        )
        low, high = budget.price_range_on(day)
        self.act(
            SetPrice(
                price=min(max(target, low), high),
                reference=budget.reference_price_on(day),
            ),
            day,
        )

    def _entrepreneur_policy(self, day: date) -> None:
        state = self.state
        if not isinstance(state, EntrepreneurState):
            return
        share = policy_reinvest_share(
            self.budget.growth_on(day),
            professions.DRIVER_CURVES[professions.IncomeDriver.GDP].neutral,
        )
        if share != state.reinvest_share:
            self.act(SetReinvestShare(share=share), day)
        state = self.state
        if not isinstance(state, EntrepreneurState):
            return
        quarters = self.world.quarters(day)
        sold = policy_sale_due(state, quarters)
        if sold:
            payout = sale_payout(state, BOT_SELL_SHARE)
            sold = self.act(SellCapital(share=BOT_SELL_SHARE), day)
            if sold:
                self.cash += payout
        state = self.state
        if isinstance(state, EntrepreneurState):
            self.state = policy_recession_flag(state, quarters, sold)

    def _open_pension(self, day: date) -> None:
        """Abre o saldo da previdência em 24 rendas do mês, pela renda da profissão sem o estado da mecânica."""
        state = self.state
        if isinstance(state, RetireeState) and state.balance is None:
            income = self.budget.with_mechanic_state(no_mechanic_state).net_salary_on(
                day
            )
            self.state = open_balance(state, income, day)

    def _retiree_policy(self, day: date) -> None:
        state = self.state
        if not isinstance(state, RetireeState):
            return
        redeem = policy_redeem_amount(state, day)
        if redeem is not None:
            payout = (
                redeem_net(redeem, months_in_plan(state.since, day))
                if state.since is not None
                else Decimal(0)
            )
            if self.act(RedeemPension(amount=redeem), day):
                self.cash += payout
            return
        expected = recent_focus_rate(IndicatorSeries.FOCUS_IPCA, day)
        if expected is None:
            expected = self.world.rate(IndicatorSeries.IPCA, day)
        rate = real_rate(self.world.selic(day), expected)
        convert = policy_convert_amount(state, rate)
        if convert is not None:
            self.act(ConvertPension(amount=convert, real_rate=rate), day)

    def _welfare_policy(self, day: date) -> None:
        state = self.state
        if isinstance(state, WelfareState) and policy_enroll(
            state, self.world.start, self.end
        ):
            self.act(EnrollCourse(), day)

    def _graduate_policy(self, day: date) -> None:
        state = self.state
        if not isinstance(state, GraduateState):
            return
        budget = self.budget
        macro = self.world.macro.latest(day)
        step = policy_step(
            state,
            day,
            self.end,
            budget.multiple_on,
            budget.base_income_on(day),
            inheritance_rate(self.room.inflation_adjusted),
            macro.unemployment > NEUTRAL_UNEMPLOYMENT,
            budget.career_end,
        )
        if step is not None:
            self.act(EnrollStep(kind=f"{ENROLL_PREFIX}{step.value.lower()}"), day)

    def _landlord_policy(self, day: date, reserve: Reserve) -> None:
        start = self.world.start
        cdi = self.world.rate(IndicatorSeries.CDI, day)
        sold = set(policy_sales(self.items, start, day, cdi))
        self.items = [
            item.model_copy(
                update={
                    "status": PropertyStatus.SELLING,
                    "sale_due": add_months(day, SALE_MONTHS),
                }
            )
            if item.id in sold
            else item
            for item in self.items
        ]
        month = day.replace(day=1)
        offer = policy_purchase(
            offers_of(self.seed, month, SALARY, start, day),
            bought_sizes(self.items, month),
            cdi,
            self.cash,
            reserve,
        )
        if offer is not None:
            self.cash -= offer.price + offer.cost
            self._add_property(bought_draft(offer, month, start, day))

    def _administrator_policy(self, day: date) -> None:
        state = self.state
        if not isinstance(state, AdministratorState):
            return
        budget = self.budget
        sector = policy_sector(
            state, lambda option: budget.sector_income_on(option, day)
        )
        if sector is not None:
            self.act(SwitchSector(kind=f"{SECTOR_PREFIX}{sector.value.lower()}"), day)
            return
        servant = (
            budget.for_profession(Profession.PUBLIC_SERVANT)
            .with_mechanic_state(no_mechanic_state)
            .net_salary_on(day)
        )
        if policy_exam(
            state,
            exam_open(day, False),
            servant,
            budget.sector_income_on(state.sector, day),
        ):
            self.act(EnrollExam(), day)

    # Conclusões da virada do mês

    def _conclusions(self, day: date) -> None:
        state = self.state
        if (
            isinstance(state, WelfareState)
            and state.course_enrolled_on is not None
            and course_concluded(state.course_enrolled_on, day)
        ):
            self.switch_to(Profession.CLT, day)
            return
        if (
            isinstance(state, GraduateState)
            and state.current is not None
            and step_concluded(state.current.enrolled_on, state.current.step, day)
        ):
            budget = self.budget
            self.state = conclude_step(
                state, day, budget.multiple_on(day), budget.career_end
            )
            return
        if isinstance(state, AdministratorState):
            self._administrator_conclusions(state, day)

    def _administrator_conclusions(self, state: AdministratorState, day: date) -> None:
        if switch_due(state, day):
            self.state = conclude_switch(state)
            return
        if not exam_due(state, day) or state.exam_enrolled_on is None:
            return
        passed = state.exam_approved or exam_passed(
            self.seed, USER_ID, state.exam_enrolled_on
        )
        if not passed:
            self.state = clear_exam(state)
            return
        self.switch_to(Profession.PUBLIC_SERVANT, day)

    def _recession(self, day: date) -> None:
        state = self.state
        if not isinstance(state, CltState):
            return
        macro = self.world.macro.latest(day)
        if overtime_ends_with_recession(state, macro):
            self.state = end_overtime(state)
        elif overtime_returns(state, macro):
            self.state = clear_overtime_waiting(state)

    def _broker_volume(self) -> None:
        state = self.state
        if isinstance(state, AdministratorState) and state.sector is Profession.BROKER:
            self.state = with_broker_volume(state, BROKER_ROOM_VOLUME, 1)

    # O mês

    def _skipped(self, day: date) -> bool:
        if self.budget.income_loss() is None:
            return False
        return salary_skipped(
            self.seed,
            day,
            PER_YEAR,
            self.world.start,
            EVENTS,
            layoff_factor_on=self._layoff_factor,
        )

    def _pay(self, day: date) -> None:
        """A renda do mês, a despesa e o que a mecânica faz com um e com outro."""
        budget = self.budget
        state = self.state
        if self.mechanic and isinstance(state, WelfareState):
            self.state = month_turn(
                state,
                self.cash,
                budget.net_salary_on(day),
                budget.levers_on(day).welfare_spending,
            ).state
        skipped = self._skipped(day)
        if self.mechanic and skipped and isinstance(self.state, CltState):
            self.state, payout = after_layoff(self.state)
            self.cash += payout
        net = budget.net_salary_on(day, income_lost=skipped)
        self.cash += net
        if day.month == 12:
            self.cash += budget.thirteenth_salary_on(day)
        if self.mechanic:
            self._collect_payroll(day)
            self._mechanic_payments(day, net)
        self.cash -= budget.paid_expense_on(day)
        if self.mechanic:
            self._mechanic_after_expense(day, net)
        if self.profession is Profession.OFFERS_BANKER:
            self.cash += OFFERS_ROOM_RAISED * OFFER_COMMISSION_RATE

    def _mechanic_payments(self, day: date, net: Decimal) -> None:
        state = self.state
        if isinstance(state, EntrepreneurState):
            paid, reinvested, income = capital_pay_month(
                state, self.budget.growth_on(day), net
            )
            self.state = paid
            self.cash += income - reinvested
        elif isinstance(state, RetireeState):
            self.state = pension_pay_month(
                state, self.world.rate(IndicatorSeries.CDI, day)
            )

    def _mechanic_after_expense(self, day: date, net: Decimal) -> None:
        budget = self.budget
        state = self.state
        if isinstance(state, CltState):
            self.state = after_month(
                state, budget.salary_on(day), self.world.tr(day), net > 0
            )
        elif isinstance(state, ExporterState) and state.lock is not None and net > 0:
            self.state, _ = after_payment(state, budget.lock_gain_on(day))
        elif isinstance(state, AdministratorState):
            self.state = grow_experience(state)

    def _close_month(self, day: date) -> None:
        """Os juros do mês: o caixa rende o CDI, os CDBs correm e os vencidos voltam ao caixa; no Auxílio a liberação do Pé-de-Meia fecha o mês."""
        self.cash += self.cash * self.world.monthly_cdi(day)
        kept: list[Position] = []
        for position in self.positions:
            position.value *= position.monthly
            if position.due <= day:
                self.cash += position.value
            else:
                kept.append(position)
        self.positions = kept
        state = self.state
        if self.mechanic and isinstance(state, WelfareState):
            last_day = month_end(day)
            marked = mark_negative_cash(state, self.cash)
            if release_due(marked, self.world.start, last_day):
                result = release(marked, self.world.start, last_day)
                self.state = result.state
                self.cash += result.released
            else:
                self.state = marked

    def month(self, day: date) -> None:
        if self.mechanic:
            self._open_pension(day)
            self._conclusions(day)
            self._conclude_sales(day)
            self._recession(day)
            reserve = Reserve(
                cash=self.cash,
                health_cost=HEALTH.expense_multiple * self.budget.paid_expense_on(day),
            )
            self._policies(day, reserve)
            self._broker_volume()
            if self.profession is Profession.LANDLORD:
                self._landlord_vacancies(day)
        self._pay(day)
        self._close_month(day)

    def wealth(self) -> Decimal:
        wealth = self.cash + sum((p.value for p in self.positions), Decimal(0))
        if self.mechanic:
            wealth += self.state.locked_value
            wealth += self._stocks_value(self.end) - self._debt(self.end)
            start = self.world.start
            wealth += sum(
                (value_of(item, start, self.end) for item in self.items), Decimal(0)
            )
        return wealth

    def run(self) -> Decimal:
        for day in months(self.world.start, self.end):
            self.month(day)
        return self.wealth()


def room_saver_wealth(world: World, room: Room, end: date) -> Decimal:
    """O poupador da sala: o salário da sala (carteira, múltiplo 1) com o mesmo reajuste, sem demissão nem mecânica, e a sobra no CDI."""
    budget = world.budget(Profession.CLT, room.inflation_adjusted)
    cash = CASH
    for day in months(world.start, end):
        cash += budget.net_salary_on(day) - budget.paid_expense_on(day)
        cash += cash * world.monthly_cdi(day)
    return cash


# razões[linha][sala][horizonte][variante] = razões por cenário
Ratios = dict[str, dict[str, dict[int, dict[str, list[float]]]]]


def uses_seeds(world: World, line: Line, room: Room) -> bool:
    """Se o caminho da linha muda com a semente: a demissão sorteada, a vacância e o concurso."""
    exposed = world.budget(line.profession, room.inflation_adjusted).income_loss()
    return exposed is not None or line.profession in DRAWN_PROFESSIONS


def measure(lines: list[Line], rooms: list[Room], refused: Counter[str]) -> Ratios:
    """Roda todos os cenários: para cada ano de início, sala e horizonte, a razão de cada linha contra o poupador da sala, com e sem a mecânica."""
    ratios: Ratios = {
        line.key: {
            room.key: {h: {"with": [], "without": []} for h in HORIZONS}
            for room in rooms
        }
        for line in lines
    }
    for year in range(FIRST_START_YEAR, LAST_START_YEAR + 1):
        world = World(date(year, 1, 1))
        for room in rooms:
            for horizon in HORIZONS:
                end = date(year + horizon, 1, 1)
                if end > END_LIMIT:
                    continue
                saver = room_saver_wealth(world, room, end)
                for line in lines:
                    if not line.exists_in(room, year):
                        continue
                    seeds = SEEDS if uses_seeds(world, line, room) else SEEDS[:1]
                    cell = ratios[line.key][room.key][horizon]
                    for seed in seeds:
                        without = Life(
                            world, line, room, end, seed, False, refused
                        ).run()
                        with_ = (
                            Life(world, line, room, end, seed, True, refused).run()
                            if line.has_policy
                            else without
                        )
                        cell["without"].append(float(without / saver))
                        cell["with"].append(float(with_ / saver))
    return ratios


def stat(values: list[float]) -> dict[str, float | int] | None:
    if not values:
        return None
    return {
        "median": round(statistics.median(values), 4),
        "min": round(min(values), 4),
        "max": round(max(values), 4),
        "n": len(values),
    }


def format_label(line: dict[str, Any]) -> str:
    """O formato da curva da profissão na sala com IPCA: a mediana com a mecânica em 5 anos contra a em 26 (ou em 20, quando o de 26 tem um cenário só)."""
    cells = line["rooms"].get("ipca")
    if cells is None:
        return "sem dado"
    early = cells.get("5")
    late = cells.get(str(FORMAT_LATE_HORIZON))
    if late is None or late["with"]["n"] <= 1:
        late = cells.get(str(FORMAT_FALLBACK_HORIZON))
    if early is None or late is None:
        return "sem dado"
    change = late["with"]["median"] / early["with"]["median"] - 1
    if change < -FORMAT_TOLERANCE:
        return "começo forte"
    if change > FORMAT_TOLERANCE:
        return "fim de jogo"
    return "constante"


def cells_of(ratios: dict[str, dict[str, Any]]) -> dict[str, Any]:
    """As medianas com e sem a mecânica por sala e horizonte, a partir das razões de cada cenário."""
    rooms_report: dict[str, Any] = {}
    for room, by_horizon in ratios.items():
        horizons: dict[str, Any] = {}
        for horizon, raw in by_horizon.items():
            with_, without = stat(raw["with"]), stat(raw["without"])
            if with_ is not None and without is not None:
                horizons[str(horizon)] = {"with": with_, "without": without}
        rooms_report[room] = horizons
    return rooms_report


def merge_commissioned(lines: dict[str, Any]) -> dict[str, Any]:
    """As duas fases do Comissionado viram a linha `COMMISSIONED`, pela média das duas em cada cenário; as fases seguem dentro dela só como apoio do gráfico."""
    if not all(key in lines for key in COMMISSIONED_PHASES):
        return lines
    inside, outside = (lines[key] for key in COMMISSIONED_PHASES)
    ratios: dict[str, dict[str, Any]] = {}
    for room, by_horizon in inside["ratios"].items():
        ratios[room] = {
            horizon: {
                variant: [
                    (a + b) / 2
                    for a, b in zip(
                        raw[variant],
                        outside["ratios"][room][horizon][variant],
                        strict=True,
                    )
                ]
                for variant in ("with", "without")
            }
            for horizon, raw in by_horizon.items()
        }
    merged = {
        "label": "Comissionado",
        "profession": inside["profession"],
        "has_policy": False,
        "rooms": cells_of(ratios),
        "ratios": ratios,
        "phases": [
            {"label": lines[key]["label"], "rooms": lines[key]["rooms"]}
            for key in COMMISSIONED_PHASES
        ],
    }
    result: dict[str, Any] = {}
    for key, data in lines.items():
        if key == COMMISSIONED_PHASES[0]:
            result[COMMISSIONED_KEY] = merged
        elif key != COMMISSIONED_PHASES[1]:
            result[key] = data
    return result


def summarize(lines: list[Line], rooms: list[Room], ratios: Ratios) -> dict[str, Any]:
    """Medianas, n e posições por sala e horizonte, o rótulo de formato e os cinco alarmes."""
    measured: dict[str, Any] = {}
    for line in lines:
        by_room = {
            room.key: {str(h): ratios[line.key][room.key][h] for h in HORIZONS}
            for room in rooms
        }
        measured[line.key] = {
            "label": line.label,
            "profession": line.profession.name,
            "has_policy": line.has_policy,
            "rooms": cells_of(by_room),
            "ratios": by_room,
        }
    report: dict[str, Any] = {"lines": merge_commissioned(measured)}
    for room in rooms:
        for horizon in HORIZONS:
            ranked = [
                (key, data["rooms"][room.key][str(horizon)]["with"]["median"])
                for key, data in report["lines"].items()
                if str(horizon) in data["rooms"][room.key]
            ]
            for key, median in ranked:
                better = sum(1 for _, other in ranked if other > median)
                cell = report["lines"][key]["rooms"][room.key][str(horizon)]
                cell["rank"] = better + 1
                cell["of"] = len(ranked)
    for data in report["lines"].values():
        data["format"] = format_label(data)
    report["alarms"] = alarms_of(report)
    return report


def cells_of_line(data: dict[str, Any]) -> list[tuple[str, str, dict[str, Any]]]:
    return [
        (room, horizon, cell)
        for room, horizons in data["rooms"].items()
        for horizon, cell in horizons.items()
    ]


def alarms_of(report: dict[str, Any]) -> dict[str, Any]:
    not_worth: dict[str, list[str]] = {}
    first: list[str] = []
    last: list[str] = []
    excluded: list[str] = []
    for key, data in report["lines"].items():
        cells = cells_of_line(data)
        if not cells:
            continue
        if data["has_policy"]:
            worse = [
                f"{room} {horizon} anos"
                for room, horizon, cell in cells
                if cell["with"]["median"] <= cell["without"]["median"]
            ]
            if worse:
                not_worth[key] = worse
        else:
            excluded.append(key)
        if all(cell["rank"] == 1 for _, _, cell in cells):
            first.append(key)
        if all(cell["rank"] == cell["of"] and cell["of"] > 1 for _, _, cell in cells):
            last.append(key)
    below: dict[str, list[str]] = {}
    above: dict[str, list[str]] = {}
    for key, data in report["lines"].items():
        under = [
            f"{room} {horizon} anos ({number(cell['with']['median'])})"
            for room, horizon, cell in cells_of_line(data)
            if cell["with"]["median"] < FLOOR
        ]
        if under:
            below[key] = under
        over = [
            f"{room} {horizon} anos ({number(cell['with']['median'])})"
            for room, horizon, cell in cells_of_line(data)
            if cell["with"]["median"] > CEILING
        ]
        if over:
            above[key] = over
    return {
        "above_ceiling": above,
        "mechanic_not_worth": not_worth,
        "first_everywhere": first,
        "last_everywhere": last,
        "without_mechanic": excluded,
        "below_floor": below,
    }


def number(value: float) -> str:
    return f"{value:.2f}".replace(".", ",")


def render_text(report: dict[str, Any], rooms: list[Room], elapsed: float) -> str:
    out = [
        "Razão do patrimônio final de cada profissão contra o do poupador da sala "
        "(1,00 = igual; 1,20 = 20% a mais).",
        "Cada célula: mediana com a mecânica / mediana sem, posição no ranking pela "
        "mediana com a mecânica, e n (cenários = anos de início e sementes).",
    ]
    for room in rooms:
        out.append(f"\n## Sala {room.label}")
        width = max(len(d["label"]) for d in report["lines"].values())
        header = " | ".join(f"{h:>2} anos".ljust(26) for h in HORIZONS)
        out.append(f"{'profissão'.ljust(width)} | {header} | formato")
        for data in report["lines"].values():
            cells = []
            for horizon in HORIZONS:
                cell = data["rooms"][room.key].get(str(horizon))
                if cell is None:
                    cells.append("-".ljust(26))
                    continue
                text = (
                    f"{number(cell['with']['median'])}/{number(cell['without']['median'])}"
                    f" #{cell['rank']}/{cell['of']} n={cell['with']['n']}"
                )
                cells.append(text.ljust(26))
            out.append(
                f"{data['label'].ljust(width)} | {' | '.join(cells)} | {data['format']}"
            )
    labels = {key: data["label"] for key, data in report["lines"].items()}
    alarms = report["alarms"]
    out.append("\n## Alarmes")
    out.append("Alarme 1, a mecânica não vale (com <= sem):")
    for key, where in alarms["mechanic_not_worth"].items():
        out.append(f"  - {labels[key]}: {', '.join(where)}")
    if not alarms["mechanic_not_worth"]:
        out.append("  - nenhuma")
    first = ", ".join(labels[key] for key in alarms["first_everywhere"]) or "nenhuma"
    last = ", ".join(labels[key] for key in alarms["last_everywhere"]) or "nenhuma"
    out.append(f"Alarme 2, primeira em todos os horizontes de toda sala: {first}")
    out.append(f"Alarme 3, última em todos: {last}")
    out.append(f"Alarme 4, mediana com a mecânica abaixo do piso de {number(FLOOR)}:")
    for key, where in alarms["below_floor"].items():
        out.append(f"  - {labels[key]}: {', '.join(where)}")
    if not alarms["below_floor"]:
        out.append("  - nenhuma")
    out.append(
        f"Alarme 5, mediana com a mecânica acima de {number(CEILING)} vezes o poupador:"
    )
    for key, where in alarms["above_ceiling"].items():
        out.append(f"  - {labels[key]}: {', '.join(where)}")
    if not alarms["above_ceiling"]:
        out.append("  - nenhuma")
    skipped = ", ".join(labels[key] for key in alarms["without_mechanic"])
    out.append(f"Fora do alarme 1 (sem mecânica nem política): {skipped}")
    out.append("\n## Formato (mediana com mecânica na sala com IPCA, 5 anos contra 26)")
    for key, data in report["lines"].items():
        out.append(f"  - {labels[key]}: {data['format']}")
    out.append(f"\nTempo da rodada: {elapsed:.0f} s")
    return "\n".join(out)


# O HTML: um gráfico por profissão, com as quatro séries (sala e mecânica)
SERIES = (
    ("ipca", "with", "IPCA, com mecânica", "--s1"),
    ("flat", "with", "Sem correção, com mecânica", "--s2"),
)
ROOM_LABELS = {"ipca": "IPCA", "flat": "sem correção"}
CHART_WIDTH = 340
CHART_HEIGHT = 220
PAD_LEFT, PAD_RIGHT, PAD_TOP, PAD_BOTTOM = 42, 12, 14, 44

STYLE = """
:root{--bg:#fafafa;--fg:#1c1c1e;--muted:#6b6b70;--card:#fff;--line:#d9d9de;
--s1:#2a6fdb;--s2:#1f9d6b;--ok:#b3261e}
@media (prefers-color-scheme:dark){:root:not([data-theme=light]){--bg:#141416;
--fg:#ececf0;--muted:#9a9aa3;--card:#1e1e22;--line:#3a3a42;--s1:#6ea2f5;
--s2:#4cc794;--ok:#ff8a80}}
body{margin:0;padding:16px;background:var(--bg);color:var(--fg);
font:14px/1.45 system-ui,sans-serif}
h1{font-size:20px;margin:0 0 4px}h2{font-size:15px;margin:0}
p.note{color:var(--muted);margin:4px 0 12px;max-width:80ch}
table{border-collapse:collapse;width:100%;max-width:960px;background:var(--card)}
th,td{border:1px solid var(--line);padding:4px 8px;text-align:left}
td.yes{color:var(--ok);font-weight:600}
.legend{display:flex;flex-wrap:wrap;gap:4px 16px;margin:12px 0}
.legend span{display:inline-flex;align-items:center;gap:6px}
.legend i{display:inline-block;width:18px;height:0;border-top:3px solid}
.legend i.dash{border-top-style:dashed}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(340px,1fr));gap:12px}
.card{background:var(--card);border:1px solid var(--line);border-radius:6px;padding:8px}
.card .fmt{color:var(--muted);font-size:12px}
svg{width:100%;height:auto;display:block}
svg text{fill:var(--muted);font-size:10px}
svg .grid{stroke:var(--line);stroke-width:1}
svg .ref{stroke:var(--muted);stroke-width:1}
svg line.floor{stroke:var(--ok);stroke-width:1;stroke-dasharray:3 3}
svg text.floor{fill:var(--ok)}
.card .gain{color:var(--muted);font-size:12px;margin-top:4px}
.card .gain b.yes{color:var(--ok)}
"""


def chart_points(
    data: dict[str, Any], room: str, variant: str
) -> list[tuple[int, float | None]]:
    cells = data["rooms"].get(room, {})
    return [
        (i, cells[str(h)][variant]["median"] if str(h) in cells else None)
        for i, h in enumerate(HORIZONS)
    ]


def render_gain(key: str, data: dict[str, Any], alarms: dict[str, Any]) -> str:
    """O ganho da mecânica por sala e horizonte (mediana com menos a sem); ganho de zero ou menos é o alarme 1."""
    if key in alarms["without_mechanic"]:
        return '<div class="gain">sem mecânica</div>'
    lines = []
    for room, label in ROOM_LABELS.items():
        cells = data["rooms"].get(room)
        if not cells:
            continue
        items = []
        for horizon in HORIZONS:
            cell = cells.get(str(horizon))
            if not cell:
                continue
            gain = cell["with"]["median"] - cell["without"]["median"]
            text = f"{horizon} anos {gain:+.2f}".replace(".", ",")
            items.append(f'<b class="yes">{text}</b>' if gain <= 0 else text)
        lines.append(f"{label}: {' · '.join(items)}")
    return f'<div class="gain">ganho da mecânica<br>{"<br>".join(lines)}</div>'


def render_chart(
    key: str, data: dict[str, Any], previous: dict[str, Any] | None
) -> str:
    # Cada série: cor, pontos, tracejada (rodada anterior) e fina (fase de apoio do Comissionado)
    sets: list[tuple[str, list[tuple[int, float | None]], bool, bool]] = []
    for room, variant, _, color in SERIES:
        sets.append((color, chart_points(data, room, variant), False, False))
        if previous is not None and key in previous["lines"]:
            sets.append(
                (
                    color,
                    chart_points(previous["lines"][key], room, variant),
                    True,
                    False,
                )
            )
        sets.extend(
            (color, chart_points(phase, room, variant), False, True)
            for phase in data.get("phases", [])
        )
    values = [v for _, points, _, _ in sets for _, v in points if v is not None] + [
        1.0,
        FLOOR,
    ]
    low, high = min(values), max(values)
    pad = (high - low) * 0.08 or 0.1
    low, high = low - pad, high + pad
    inner_w = CHART_WIDTH - PAD_LEFT - PAD_RIGHT
    inner_h = CHART_HEIGHT - PAD_TOP - PAD_BOTTOM

    def x_of(index: int) -> float:
        return PAD_LEFT + inner_w * (index + 0.5) / len(HORIZONS)

    def y_of(value: float) -> float:
        return PAD_TOP + inner_h * (1 - (value - low) / (high - low))

    parts = [f'<svg viewBox="0 0 {CHART_WIDTH} {CHART_HEIGHT}" role="img">']
    for step in range(5):
        value = low + (high - low) * step / 4
        parts.append(
            f'<line class="grid" x1="{PAD_LEFT}" x2="{CHART_WIDTH - PAD_RIGHT}" '
            f'y1="{y_of(value):.1f}" y2="{y_of(value):.1f}"/>'
            f'<text x="{PAD_LEFT - 4}" y="{y_of(value) + 3:.1f}" text-anchor="end">'
            f"{number(value)}</text>"
        )
    parts.append(
        f'<line class="ref" x1="{PAD_LEFT}" x2="{CHART_WIDTH - PAD_RIGHT}" '
        f'y1="{y_of(1.0):.1f}" y2="{y_of(1.0):.1f}"/>'
    )
    parts.append(
        f'<line class="floor" x1="{PAD_LEFT}" x2="{CHART_WIDTH - PAD_RIGHT}" '
        f'y1="{y_of(FLOOR):.1f}" y2="{y_of(FLOOR):.1f}"/>'
        f'<text class="floor" x="{CHART_WIDTH - PAD_RIGHT}" y="{y_of(FLOOR) - 3:.1f}" '
        f'text-anchor="end">piso {number(FLOOR)}</text>'
    )
    for index, horizon in enumerate(HORIZONS):
        counts = sorted(
            {
                str(cells[str(horizon)]["with"]["n"])
                for room in ("ipca", "flat")
                if (cells := data["rooms"].get(room, {})) and str(horizon) in cells
            }
        )
        label = "/".join(counts) if counts else "-"
        parts.append(
            f'<text x="{x_of(index):.1f}" y="{CHART_HEIGHT - 26}" text-anchor="middle">'
            f"{horizon} anos</text>"
            f'<text x="{x_of(index):.1f}" y="{CHART_HEIGHT - 14}" text-anchor="middle">'
            f"n={label}</text>"
        )
    for color, points, dashed, thin in sets:
        drawn = [(x_of(i), y_of(v)) for i, v in points if v is not None]
        if not drawn:
            continue
        style = f"stroke:var({color});fill:none;stroke-width:{1 if thin else 2}"
        if thin:
            style += ";opacity:.55"
        if dashed:
            style += ";stroke-dasharray:5 4;opacity:.7"
        path = " ".join(f"{x:.1f},{y:.1f}" for x, y in drawn)
        parts.append(f'<polyline points="{path}" style="{style}"/>')
        if not dashed and not thin:
            parts.extend(
                f'<circle cx="{x:.1f}" cy="{y:.1f}" r="3" style="fill:var({color})"/>'
                for x, y in drawn
            )
    parts.append("</svg>")
    return "".join(parts)


def render_html(report: dict[str, Any], previous: dict[str, Any] | None) -> str:
    alarms = report["alarms"]
    rows = []
    for key, data in report["lines"].items():
        first = key in alarms["first_everywhere"]
        last = key in alarms["last_everywhere"]
        if key in alarms["without_mechanic"]:
            worth = ("fora (sem mecânica)", "")
        elif key in alarms["mechanic_not_worth"]:
            worth = (", ".join(alarms["mechanic_not_worth"][key]), "yes")
        else:
            worth = ("não", "")
        below = alarms["below_floor"].get(key)
        floor = (", ".join(below), "yes") if below else ("não", "")
        over = alarms["above_ceiling"].get(key)
        ceiling = (", ".join(over), "yes") if over else ("não", "")
        rows.append(
            f"<tr><td>{html.escape(data['label'])}</td><td>{data['format']}</td>"
            f'<td class="{worth[1]}">{html.escape(worth[0])}</td>'
            f'<td class="{"yes" if first else ""}">{"sim" if first else "não"}</td>'
            f'<td class="{"yes" if last else ""}">{"sim" if last else "não"}</td>'
            f'<td class="{floor[1]}">{html.escape(floor[0])}</td>'
            f'<td class="{ceiling[1]}">{html.escape(ceiling[0])}</td></tr>'
        )
    legend = "".join(
        f'<span><i style="border-color:var({color})"></i>{label}</span>'
        for _, _, label, color in SERIES
    )
    if previous is not None:
        legend += '<span><i class="dash" style="border-color:var(--muted)"></i>rodada anterior (tracejado)</span>'
    cards = "".join(
        f'<div class="card"><h2>{html.escape(data["label"])}</h2>'
        f'<div class="fmt">formato: {data["format"]}'
        f"{' · linhas finas: as duas fases' if data.get('phases') else ''}</div>"
        f"{render_chart(key, data, previous)}"
        f"{render_gain(key, data, alarms)}</div>"
        for key, data in report["lines"].items()
    )
    return (
        '<!doctype html><html lang="pt-BR"><head><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width,initial-scale=1">'
        f"<title>Calibragem das profissões</title><style>{STYLE}</style></head><body>"
        "<h1>Calibragem das profissões</h1>"
        '<p class="note">Cada gráfico mostra a mediana da razão entre o patrimônio final '
        "da profissão e o do poupador da sala, nos horizontes de 5, 10, 20 e 26 anos. "
        "A linha em 1,00 é o poupador: acima dela a profissão acumula mais, abaixo "
        "menos. A linha tracejada em 0,80 é o piso. O desenho traz só a mecânica ligada; "
        "o ganho dela (a mediana com menos a sem) vai em texto embaixo de cada gráfico, "
        "em vermelho quando é zero ou negativo. Embaixo de cada horizonte vai o n, o número de cenários (anos de início "
        " por  sementes) em que a mediana se apoia.</p>"
        "<table><tr><th>Profissão</th><th>Formato</th><th>Alarme 1: mecânica não vale</th>"
        "<th>Alarme 2: primeira em todas</th><th>Alarme 3: última em todas</th>"
        f"<th>Alarme 4: abaixo do piso de {number(FLOOR)}</th>"
        f"<th>Alarme 5: acima de {number(CEILING)} vezes o poupador</th></tr>"
        f"{''.join(rows)}</table>"
        f'<div class="legend">{legend}</div><div class="grid">{cards}</div>'
        "</body></html>"
    )


def selected_lines(only: str | None) -> list[Line]:
    if not only:
        return list(LINES)
    wanted = {name.strip().upper() for name in only.split(",")}
    return [
        line for line in LINES if line.key in wanted or line.profession.name in wanted
    ]


def main(argv: list[str]) -> None:
    args = parse_args(argv)
    # A saída redirecionada para arquivo vai em UTF-8, também no Windows
    sys.stdout.reconfigure(encoding="utf-8")  # pyright: ignore[reportAttributeAccessIssue]
    select_database(args.database)
    logging.disable(logging.WARNING - 1)
    if args.tuning:
        apply_tuning(args.tuning)
    lines = selected_lines(args.only)
    rooms = [ROOMS[key] for key in (ROOMS if args.rooms == "both" else [args.rooms])]
    previous = (
        json.loads(args.compare.read_text(encoding="utf-8")) if args.compare else None
    )
    if previous is not None:
        previous["lines"] = merge_commissioned(previous["lines"])

    started = time.perf_counter()
    refused: Counter[str] = Counter()
    report = summarize(lines, rooms, measure(lines, rooms, refused))
    elapsed = time.perf_counter() - started
    report["meta"] = {
        "rooms": [room.key for room in rooms],
        "horizons": list(HORIZONS),
        "seeds": len(SEEDS),
        "broker_room_volume": float(BROKER_ROOM_VOLUME),
        "offers_room_raised": float(OFFERS_ROOM_RAISED),
        "refused_actions": dict(refused),
        "elapsed_seconds": round(elapsed, 1),
    }

    text = render_text(report, rooms, elapsed)
    if refused:
        text += "\n\nAções recusadas pela regra da mecânica (linha:ação = vezes):\n"
        text += "\n".join(
            f"  {name} = {times}" for name, times in sorted(refused.items())
        )
    print(text)
    if args.output:
        args.output.write_text(text, encoding="utf-8")
    if args.json:
        args.json.write_text(json.dumps(report, ensure_ascii=False), encoding="utf-8")
    if args.html:
        args.html.write_text(render_html(report, previous), encoding="utf-8")


if __name__ == "__main__":
    main(sys.argv[1:])
