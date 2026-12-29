"""
Protótipo do balanço de um banco de jogador: capta CDB, LCI e LCA, empresta ao público
por nota de risco e linha, e fecha o caixa mês a mês, em muitos cenários econômicos e com
políticas diferentes.

Os cenários são a história do Brasil (um por ano de início, pela economia do jogo), os
futuros do gerador do jogo (um por semente) e um estresse inventado, com recessão forte um
ano depois da fundação. As sementes de ajuste e as de conferência são separadas: o ajuste
se escolhe olhando as primeiras e se confirma nas segundas. O script só lê o banco.

    python -m scripts.bank_prototype                      # rodada inteira
    python -m scripts.bank_prototype --runs 30            # rodada rápida
    python -m scripts.bank_prototype --out numeros.json
    python -m scripts.bank_prototype --tuning ajuste.json  # outro ajuste no lugar do proposto
    python -m scripts.bank_prototype --sweep              # varre o mercado e as suposições

A rodada mostra os números iniciais (`INITIAL`) e, ao lado, o ajuste proposto, que são as
regras do banco (`backend/features/banks/rules.py`). O padrão é
o banco de teste (`POSTGRES_TEST_DATABASE_URL`); `--database current` usa o que o ambiente
aponta. O `--tuning` troca, sobre os números iniciais, qualquer campo de `Tuning` (um
dicionário troca só as chaves escritas nele).

A política "Imóvel CCC" existe para testar o atalho: tudo no crédito imobiliário da pior
nota. Se ela render muito sem quebrar, o balanço tem dinheiro fácil.

A política "Adaptativa" é o banqueiro bot do jogo (`backend/features/banks/banker.py`), cuja
calibração fica em `scripts/calibrate_banker.py`.

O balanço anda de mês em mês, e a corrida aos saques vale pelos 21 dias úteis do mês. O
dono aporta capital depois da fundação só com o que poupa (`owner_savings`, zero no padrão),
e há um banco só disputando o mercado.

Como ler os números:

- **ROE**: o lucro de um ano dividido pelo capital do dono dentro do banco. R$ 20 de lucro
  com R$ 100 de capital é ROE de 20%. Acima do que a SELIC paga depois do imposto (uns 11%
  ao ano na história e nos futuros) o banco compensa; 15% a 25% é um banco bom.
- **Mediana, p10 e p90**: a mediana é o ano (ou cenário) do meio. O p10 é o ruim (só 10%
  ficam abaixo) e o p90 é o ótimo (só 10% ficam acima).
- **Patrimônio / Parada**: o que o dono tem no fim (o capital no banco mais os lucros
  retirados) dividido pelo que teria deixando o mesmo dinheiro na SELIC. 1,3 é 30% a mais;
  0,8 é 20% a menos. Acima de 4 o banco apaga o resto do jogo. "Máx." é o maior cenário.
- **Bonança, normal e recessão**: o ROE separado pelo clima do ano. Recessão é o ano em
  que a força da recessão (de 0 a 1, pelo desemprego e pelo PIB) passa de 0,3 na média;
  bonança, o ano sem recessão com PIB de 3% ou mais.
- **Basileia**: o capital do banco dividido pelos empréstimos, cada um pesado pelo risco da
  linha. 15% quer dizer R$ 15 de capital para cada R$ 100 de crédito ponderado. Quanto
  maior, mais folga para perder.
- **Quebrou**: em quantos cenários o banco quebrou, sobre o total.
- **Freio**: o que limitou o crédito novo na maior parte dos meses: a Basileia (falta
  capital), a demanda (falta quem pegue emprestado) ou o depósito (falta dinheiro captado).
"""

import argparse
import json
import logging
import sys
import time
from bisect import bisect_right
from collections.abc import Callable
from dataclasses import asdict, dataclass, field, fields, replace
from datetime import date, timedelta
from decimal import Decimal
from pathlib import Path
from typing import Any

import numpy as np

from backend.core import repository
from backend.core.enum import BankProduct, CreditGrade, IndicatorSeries
from backend.core.indicators import IPCA_WINDOW_MONTHS, annualize_daily
from backend.core.rates import Percent, compose, from_percent
from backend.core.utils import last_day_of_month
from backend.features.banks import banker, rules
from backend.features.credit.rules import LADDER
from backend.features.economy import growth
from backend.features.import_data import future
from backend.features.tax_policy import DEFAULT_TAX_POLICY
from backend.features.ventures.investor_pool import POOL_PER_CONTRIBUTED
from backend.features.ventures.profit_tax import LOSS_OFFSET_LIMIT
from backend.features.ventures.room_money import MAX_YEARLY_GROWTH
from scripts.calibrate_professions import World, months, select_database

# Notas em que o banco empresta, da melhor para a pior; a D não toma crédito
GRADES: tuple[CreditGrade, ...] = tuple(rules.GRADES)
GRADE_NAMES = tuple(grade.name for grade in GRADES)
# Os nomes das linhas e dos títulos no `--tuning` e nos relatórios
LINES = dict(
    zip(("pessoal", "imobiliario", "rural"), rules.LINES.values(), strict=True)
)
LINE_NAMES = tuple(LINES)
PERSONAL, MORTGAGE, RURAL = range(3)
PRODUCTS = dict(
    zip(("cdb_diario", "cdb_prazo", "lci", "lca"), rules.PRODUCTS.values(), strict=True)
)
PRODUCT_NAMES = tuple(PRODUCTS)
DAILY, TERM, LCI, LCA = range(4)
# Tolerância do balanço, em reais
CENT = 0.01

SAVER = "parada"
HORIZONS = (5, 10)
FIRST_HISTORY_YEAR = 2000
LAST_HISTORY_YEAR = 2021
HISTORY_END = date(2026, 1, 1)
CHECK_SEED_OFFSET = 1000


def _spreads() -> dict[str, float]:
    return {t.grade.name: float(t.spread) for t in LADDER if t.spread is not None}


def _by_grade(pick: Callable[[rules.GradeRule], Decimal]) -> dict[str, float]:
    return {grade.name: float(pick(rule)) for grade, rule in rules.GRADES.items()}


def _by_line(pick: Callable[[rules.LineRule], Decimal]) -> dict[str, float]:
    return {name: float(pick(rule)) for name, rule in LINES.items()}


def _by_product(pick: Callable[[rules.ProductRule], Decimal]) -> dict[str, float]:
    return {name: float(pick(rule)) for name, rule in PRODUCTS.items()}


@dataclass(frozen=True)
class Tuning:
    """Os números do banco. Taxas e prazos anuais em fração (0.015 = 1,5% ao ano)."""

    # Spread sobre a SELIC por nota, o da escada do crédito comum
    spread: dict[str, float] = field(default_factory=_spreads)
    # Calote por ano em economia normal
    default_rate: dict[str, float] = field(
        default_factory=lambda: _by_grade(lambda rule: rule.default_rate)
    )
    # Quantas vezes o calote de cada nota na recessão forte: a nota pior piora mais
    recession_peak: dict[str, float] = field(
        default_factory=lambda: _by_grade(lambda rule: rule.recession_peak)
    )
    # Quanto o calote cai na bonança (desemprego baixo e PIB acima da tendência)
    boom_relief: float = float(rules.BOOM_RELIEF)
    # A recessão forte: desemprego e PIB em que o calote chega ao pico, e o peso do desemprego
    peak_unemployment: float = float(rules.PEAK_UNEMPLOYMENT)
    peak_gdp: float = float(rules.PEAK_GDP)
    unemployment_weight: float = float(rules.UNEMPLOYMENT_WEIGHT)
    # Linha de crédito, multiplicando a tabela da nota
    line_spread: dict[str, float] = field(
        default_factory=lambda: _by_line(lambda rule: rule.spread_factor)
    )
    line_default: dict[str, float] = field(
        default_factory=lambda: _by_line(lambda rule: rule.default_factor)
    )
    risk_weight: dict[str, float] = field(
        default_factory=lambda: _by_line(lambda rule: rule.risk_weight)
    )
    term_months: dict[str, float] = field(
        default_factory=lambda: {n: rule.term_months for n, rule in LINES.items()}
    )
    recovery: dict[str, float] = field(
        default_factory=lambda: _by_line(lambda rule: rule.recovery)
    )
    operating_cost: float = float(rules.OPERATING_COST)
    tax_rate: float = float(DEFAULT_TAX_POLICY.bank_rate)
    loss_offset_limit: float = float(LOSS_OFFSET_LIMIT)
    saver_tax_rate: float = 0.15
    # Sala: dinheiro aportado por todos, e o capital do banco fundado
    room_contributed: float = 400_000
    bank_capital: float = 50_000
    # O caixa livre que o dono junta por mês, de onde saem os aportes
    owner_savings: float = 0
    # Mercado: estoque máximo de crédito e de depósitos para cada real aportado
    credit_demand_multiple: float = float(rules.CREDIT_DEMAND_MULTIPLE)
    deposit_multiple: float = float(rules.DEPOSIT_MULTIPLE)
    # Fatia da demanda total que uma nota e uma linha absorvem
    demand_by_grade: dict[str, float] = field(
        default_factory=lambda: _by_grade(lambda rule: rule.demand_share)
    )
    demand_by_line: dict[str, float] = field(
        default_factory=lambda: _by_line(lambda rule: rule.demand_share)
    )
    # Meses para o banco originar do zero a demanda inteira de uma nota e linha
    origination_months: float = rules.ORIGINATION_MONTHS
    # Fatia do dinheiro do público que cada título disputa
    deposit_share: dict[str, float] = field(
        default_factory=lambda: _by_product(lambda rule: rule.pool_share)
    )
    # Taxa (fração do CDI) em que o público compra metade do que pode, e a suavidade da curva
    rate_midpoint: dict[str, float] = field(
        default_factory=lambda: _by_product(lambda rule: rule.rate_midpoint)
    )
    rate_width: float = float(rules.RATE_WIDTH)
    # Fração do que falta (ou sobra) que o público compra (ou saca) por mês
    deposit_speed: float = float(rules.DEPOSIT_SPEED)
    rate_cap: dict[str, float] = field(
        default_factory=lambda: _by_product(lambda rule: rule.rate_cap)
    )
    product_months: dict[str, int] = field(
        default_factory=lambda: {
            name: rule.term_months
            for name, rule in PRODUCTS.items()
            if rule.term_months is not None
        }
    )
    # Degraus da Basileia
    basel_minimum: float = float(rules.BASEL_MINIMUM)
    basel_critical: float = float(rules.BASEL_CRITICAL)
    run_per_day: float = float(rules.RUN_PER_DAY)
    critical_run_per_day: float = float(rules.CRITICAL_RUN_PER_DAY)
    critical_months: int = rules.CRITICAL_MONTHS
    # Abaixo do mínimo, o público para de comprar título do banco
    run_stops_deposits: bool = True


# Os números de partida da calibração: a demanda de cada nota e linha sem fatia, o mercado
# do tamanho do bolso das gestoras e o calote menor nas piores notas
INITIAL: dict[str, Any] = {
    "demand_by_grade": dict.fromkeys(GRADE_NAMES, 1.0),
    "demand_by_line": dict.fromkeys(LINE_NAMES, 1.0),
    "credit_demand_multiple": float(POOL_PER_CONTRIBUTED),
    "deposit_multiple": float(POOL_PER_CONTRIBUTED),
    "default_rate": {"B": 0.07, "CCC": 0.11},
}


def load_tuning(base: Tuning, changes: dict[str, Any]) -> Tuning:
    """`base` com os campos de `changes`; um dicionário troca só as chaves escritas."""
    known = {f.name for f in fields(Tuning)}
    unknown = set(changes) - known
    if unknown:
        sys.exit(f"Campos que não existem no ajuste: {', '.join(sorted(unknown))}")
    merged = {
        name: {**getattr(base, name), **value} if isinstance(value, dict) else value
        for name, value in changes.items()
    }
    return replace(base, **merged)


@dataclass(frozen=True)
class Book:
    """Os números do ajuste em matrizes linha x nota, prontas para a conta."""

    spread: np.ndarray
    default_rate: np.ndarray
    recession_peak: np.ndarray
    weight: np.ndarray
    amortization: np.ndarray
    recovery: np.ndarray
    demand: np.ndarray

    @classmethod
    def of(cls, t: Tuning) -> "Book":
        by_grade = lambda values: np.array([values[g] for g in GRADE_NAMES])  # noqa: E731
        by_line = lambda values: np.array([values[n] for n in LINE_NAMES])  # noqa: E731
        return cls(
            spread=np.outer(by_line(t.line_spread), by_grade(t.spread)),
            default_rate=np.outer(by_line(t.line_default), by_grade(t.default_rate)),
            recession_peak=by_grade(t.recession_peak),
            weight=by_line(t.risk_weight)[:, None] * np.ones(len(GRADES)),
            amortization=(1 / by_line(t.term_months))[:, None],
            recovery=by_line(t.recovery)[:, None],
            demand=np.outer(by_line(t.demand_by_line), by_grade(t.demand_by_grade))
            * t.credit_demand_multiple
            * t.room_contributed,
        )


# ----------------------------------------------------------------------
# Cenários


@dataclass(frozen=True)
class Scenario:
    """A economia mês a mês, em fração ao ano; `ipca` é o acumulado de 12 meses."""

    name: str
    group: str
    selic: np.ndarray
    cdi: np.ndarray
    ipca: np.ndarray
    gdp: np.ndarray
    unemployment: np.ndarray

    def __len__(self) -> int:
        return len(self.selic)


def scenario_of(name: str, group: str, rows: list[tuple[float, ...]]) -> Scenario:
    selic, cdi, ipca, gdp, unemployment = (
        np.array(column) for column in zip(*rows, strict=True)
    )
    return Scenario(name, group, selic, cdi, ipca, gdp, unemployment)


def history_scenarios() -> list[Scenario]:
    """A história do Brasil por ano de início, com o PIB e o desemprego da economia do jogo."""
    scenarios = []
    for year in range(FIRST_HISTORY_YEAR, LAST_HISTORY_YEAR + 1):
        world = World(date(year, 1, 1))
        end = min(date(year + max(HORIZONS), 1, 1), HISTORY_END)
        rows = []
        for day in months(world.start, end):
            macro = world.macro.latest(day)
            rows.append(
                (
                    float(world.rate(IndicatorSeries.SELIC, day)),
                    float(world.rate(IndicatorSeries.CDI, day)),
                    float(world.rate(IndicatorSeries.IPCA, day)),
                    float(macro.growth),
                    float(macro.unemployment),
                )
            )
        scenarios.append(scenario_of(f"história {year}", "historia", rows))
    return scenarios


class RateHistory:
    """Uma série do real seguida do gerado, lida pelo último valor até o dia."""

    def __init__(self, series: IndicatorSeries, generated: Any):
        real = repository.economic.get_history(series, stored=True)
        last = real.dates[-1]
        later = [
            (day, Decimal(str(value)))
            for day, value in zip(
                generated.index.to_list(), generated.to_numpy().tolist(), strict=True
            )
            if day > last
        ]
        self.days = [*real.dates, *(day for day, _ in later)]
        self.values = [
            *(real.values[day] for day in real.dates),
            *(value for _, value in later),
        ]

    def count(self, day: date) -> int:
        return bisect_right(self.days, day)

    def on(self, day: date) -> Decimal:
        return self.values[self.count(day) - 1]


def future_scenario(seed: int, group: str) -> Scenario:
    """
    O futuro da semente: SELIC, CDI, IPCA e Ibovespa do gerador, e o PIB e o desemprego
    pelos passos da economia do jogo, a partir do país do último dado real.
    """
    generator = future.get_generator()
    start = future.round_start(generator)
    end = future.round_end(start, max(HORIZONS))
    generated = generator.generate(end, seed=seed, tickers=[]).indicators
    lines = {
        series: RateHistory(series, generated[series])
        for series in (
            IndicatorSeries.SELIC,
            IndicatorSeries.CDI,
            IndicatorSeries.IPCA,
            IndicatorSeries.IBOV,
        )
    }
    initial = growth.MacroCourse(date(start.year - 2, 1, 1)).latest(start)
    gdp, unemployment = initial.growth, initial.unemployment
    ipca_line = lines[IndicatorSeries.IPCA]
    ibov_line = lines[IndicatorSeries.IBOV]
    rows = []
    for day in months(start.replace(day=1), end.replace(day=1)):
        month_end = last_day_of_month(day)
        selic = annualize_daily(Percent(lines[IndicatorSeries.SELIC].on(day)))
        cdi = annualize_daily(Percent(lines[IndicatorSeries.CDI].on(day)))
        count = ipca_line.count(day.replace(day=1))
        ipca = compose(
            *(
                from_percent(Percent(value))
                for value in ipca_line.values[count - IPCA_WINDOW_MONTHS : count]
            )
        )
        rows.append(
            (float(selic), float(cdi), float(ipca), float(gdp), float(unemployment))
        )
        before = ibov_line.on(month_end - timedelta(days=growth.STOCKS_WINDOW_DAYS))
        aim = growth.aim_from(selic, ipca, ibov_line.on(month_end) / before - 1)
        gdp = growth.step_growth(gdp, aim.value)
        unemployment = growth.step_unemployment(unemployment, gdp)
    return scenario_of(f"futuro {seed}", group, rows)


def stress_scenario(recession_gdp: float = -0.04, years: int = 2) -> Scenario:
    """
    O estresse inventado: um ano normal, a recessão (PIB de `recession_gdp` por `years`
    anos, SELIC a 14%) e a volta a 3% de crescimento. O desemprego segue o PIB pela regra
    do jogo.
    """
    unemployment = Decimal("0.08")
    rows = []
    for month in range(12 * max(HORIZONS)):
        if month < 12:
            gdp, selic, ipca = 0.025, 0.11, 0.05
        elif month < 12 * (1 + years):
            gdp, selic, ipca = recession_gdp, 0.14, 0.09
        else:
            gdp, selic, ipca = 0.03, 0.11, 0.05
        rows.append((selic, selic - 0.001, ipca, gdp, float(unemployment)))
        unemployment = growth.step_unemployment(unemployment, Decimal(str(gdp)))
    return scenario_of("estresse", "estresse", rows)


def build_scenarios(runs: int) -> list[Scenario]:
    return [
        *history_scenarios(),
        *(future_scenario(seed, "ajuste") for seed in range(1, runs + 1)),
        *(
            future_scenario(seed, "conferencia")
            for seed in range(CHECK_SEED_OFFSET + 1, CHECK_SEED_OFFSET + runs + 1)
        ),
        stress_scenario(),
    ]


# ----------------------------------------------------------------------
# Políticas: cada uma é uma função pura do estado do banco para a decisão do mês


@dataclass(frozen=True)
class State:
    """O que o dono vê na virada do mês."""

    index: float
    cash: float
    daily_deposits: float
    unemployment: float
    unemployment_year_ago: float
    rates: np.ndarray
    # O que limitou o crédito novo no mês passado; vazio quando o banco não emprestou
    last_limit: str
    equity: float
    risk_assets: float
    # O que os títulos com prazo cobram do caixa na próxima virada
    bill: float
    # Quanto de LCI e de LCA ainda cabe no crédito que as lastreia
    backing_room: dict[int, float]
    # O crédito novo que o público pede no mês, por linha e nota
    demand: np.ndarray
    owner_cash: float
    minimum_capital: float
    # Quanto o público traz no mês em cada título, à taxa de hoje
    public_offer: np.ndarray


@dataclass(frozen=True)
class Decision:
    target_index: float
    # Quanto do crédito vai para cada nota e para cada linha; cada vetor soma 1
    grades: np.ndarray
    lines: np.ndarray
    # Parte do lucro do mês que o dono retira
    payout: float
    # Caixa guardado, como fração do CDB de liquidez diária
    reserve: float
    # Taxa de cada título, como fração do CDI, e a parte do CDB que é diária
    rates: np.ndarray
    daily_share: float
    lend: bool = True
    # Capta tudo o que o público compra, mesmo sem a quem emprestar
    hoard: bool = False
    # Quanto pedir de cada título no mês; nulo, o banco capta só o que o crédito pede
    volumes: np.ndarray | None = None
    contribution: float = 0.0


Policy = Callable[[State], Decision]


def mix(*shares: float) -> np.ndarray:
    values = np.array(shares, dtype=float)
    return values / values.sum()


BALANCED_LINES = mix(0.4, 0.4, 0.2)
#                    AAA  AA   A  BBB   BB  B  CCC
SAFE_GRADES = mix(15, 20, 30, 35, 0, 0, 0)
MIDDLE_GRADES = mix(10, 15, 25, 30, 20, 0, 0)
RISKY_GRADES = mix(0, 0, 0, 0, 0, 60, 40)
TOP_GRADE = mix(1, 0, 0, 0, 0, 0, 0)


def careful(_state: State) -> Decision:
    return Decision(
        target_index=0.15,
        grades=MIDDLE_GRADES,
        lines=BALANCED_LINES,
        payout=0.4,
        reserve=0.35,
        rates=np.array([1.01, 1.09, 0.91, 0.91]),
        daily_share=0.4,
    )


def greedy(_state: State) -> Decision:
    return Decision(
        target_index=0.11,
        grades=RISKY_GRADES,
        lines=BALANCED_LINES,
        payout=0.5,
        reserve=0.05,
        rates=np.array([1.08, 1.15, 0.97, 0.97]),
        daily_share=0.7,
    )


def top_only(_state: State) -> Decision:
    return Decision(
        target_index=0.15,
        grades=TOP_GRADE,
        lines=BALANCED_LINES,
        payout=0.4,
        reserve=0.35,
        rates=np.array([0.98, 1.05, 0.89, 0.89]),
        daily_share=0.4,
    )


def treasurer(_state: State) -> Decision:
    """Capta abaixo do CDI e deixa o dinheiro na SELIC, sem emprestar."""
    return Decision(
        target_index=0.15,
        grades=TOP_GRADE,
        lines=BALANCED_LINES,
        payout=0.5,
        reserve=1.0,
        rates=np.array([0.96, 0.98, 0.87, 0.87]),
        daily_share=1.0,
        lend=False,
        hoard=True,
    )


def money(value: float) -> Decimal:
    return Decimal(f"{value:.4f}")


def banker_policy(banker_rules: rules.BankerRules = rules.BANKER) -> Policy:
    """O banqueiro bot do jogo (`banks/banker.py`) lido pelo balanço do protótipo."""
    limits: dict[str, Any] = {
        "basileia": "basel",
        "demanda": "demand",
        "deposito": "cash",
    }
    products: tuple[BankProduct, ...] = tuple(rules.PRODUCTS)
    cells = [
        ((line, grade), row, column)
        for row, line in enumerate(rules.LINES)
        for column, grade in enumerate(GRADES)
    ]

    def policy(state: State) -> Decision:
        reserve = float(banker_rules.cash_reserve) * state.daily_deposits
        decision = banker.decide(
            banker.BankerState(
                basel=None if state.index == float("inf") else money(state.index),
                equity=money(state.equity),
                risk_assets=money(state.risk_assets),
                spare_cash=money(state.cash - reserve - state.bill),
                daily_deposits=money(state.daily_deposits),
                backing_room={
                    products[product]: money(room)
                    for product, room in state.backing_room.items()
                },
                demand={
                    cell: money(state.demand[row, column])
                    for cell, row, column in cells
                },
                public_offer={
                    product: money(offer)
                    for product, offer in zip(products, state.public_offer, strict=True)
                },
                unemployment=money(state.unemployment),
                unemployment_year_ago=money(state.unemployment_year_ago),
                rates={
                    product: money(rate)
                    for product, rate in zip(products, state.rates, strict=True)
                },
                limit=limits.get(state.last_limit),
                owner_cash=money(state.owner_cash),
                minimum_capital=money(state.minimum_capital),
                share_price=Decimal(1),
                # O protótipo mede o banco fora da bolsa
                closed_months=0,
                yearly_profit=Decimal(0),
                shares=Decimal(0),
                listed=False,
                months_since_sale=0,
                can_issue=False,
            ),
            banker_rules,
        )
        return Decision(
            target_index=float(decision.target_basel),
            grades=np.array([float(decision.grades.get(g, 0)) for g in GRADES]),
            lines=np.array([float(decision.lines.get(n, 0)) for n in rules.LINES]),
            payout=float(decision.payout),
            reserve=float(decision.cash_reserve),
            rates=np.array([float(decision.capture[p].rate) for p in products]),
            daily_share=float(banker_rules.daily_share),
            volumes=np.array(
                [float(decision.capture[p].monthly_volume) for p in products]
            ),
            contribution=float(decision.contribution),
        )

    return policy


adaptive = banker_policy()


def mortgage_ccc(state: State) -> Decision:
    """O canto do balanço: a cuidadosa emprestando só imobiliário CCC."""
    return replace(careful(state), lines=mix(0, 1, 0), grades=mix(0, 0, 0, 0, 0, 0, 1))


POLICIES: dict[str, Policy] = {
    "cuidadosa": careful,
    "gananciosa": greedy,
    "so_aaa": top_only,
    "adaptativa": adaptive,
    "tesoureira": treasurer,
    "imovel_ccc": mortgage_ccc,
}
POLICY_LABELS = {
    "cuidadosa": "Cuidadosa",
    "gananciosa": "Gananciosa",
    "so_aaa": "Só AAA",
    "adaptativa": "Adaptativa",
    "tesoureira": "Tesoureira",
    "imovel_ccc": "Imóvel CCC",
    SAVER: "Parada",
}
START_RATES = np.array([1.01, 1.08, 0.91, 0.91])


# ----------------------------------------------------------------------
# O balanço


def monthly(annual: float) -> float:
    return (1 + annual) ** (1 / 12) - 1


def stress_of(t: Tuning, unemployment: float, gdp: float) -> tuple[float, float]:
    """A força da recessão e a da bonança, cada uma de 0 a 1."""
    neutral = float(growth.NEUTRAL_UNEMPLOYMENT)
    trend = float(growth.TREND)
    jobless = min(max((unemployment - neutral) / (t.peak_unemployment - neutral), 0), 1)
    slump = min(max((trend - gdp) / (trend - t.peak_gdp), 0), 1)
    recession = t.unemployment_weight * jobless + (1 - t.unemployment_weight) * slump
    low = min(max((neutral - unemployment) / 0.03, 0), 1)
    fast = min(max((gdp - trend) / 0.02, 0), 1)
    return recession, low * fast * (1 - recession)


def default_multiplier(t: Tuning, book: Book, unemployment: float, gdp: float) -> Any:
    """Quantas vezes o calote normal de cada nota neste mês."""
    recession, boom = stress_of(t, unemployment, gdp)
    return 1 + (book.recession_peak - 1) * recession - t.boom_relief * boom


class Bank:
    """
    O balanço de um banco: caixa e crédito de um lado, depósitos e capital do outro. O
    capital só muda pelo lucro, o imposto e a retirada, e `check` exige que os dois lados
    fechem.
    """

    def __init__(self, t: Tuning, book: Book):
        self.t = t
        self.book = book
        shape = (len(LINE_NAMES), len(GRADES))
        self.equity = t.bank_capital
        self.cash = t.bank_capital
        self.loans = np.zeros(shape)
        # Calote esperando virar perda, do mais velho ao mais novo
        self.pending = [np.zeros(shape) for _ in range(rules.WRITE_OFF_MONTHS)]
        self.daily = 0.0
        self.daily_rate = 1.0
        # Cada título com prazo: o saldo e o saldo vezes a taxa contratada
        self.fixed = {product: (0.0, 0.0) for product in (TERM, LCI, LCA)}
        self.loss_carry = 0.0
        self.market_scale = 1.0
        self.paid_out = 0.0

    def stock(self, product: int) -> float:
        if product == DAILY:
            return self.daily
        return self.fixed[product][0]

    def deposits(self) -> float:
        return sum(self.stock(product) for product in range(len(PRODUCT_NAMES)))

    def exposure(self) -> np.ndarray:
        return self.loans + sum(self.pending)

    def risk_assets(self) -> float:
        return float((self.exposure() * self.book.weight).sum())

    def index(self) -> float:
        risk = self.risk_assets()
        return self.equity / risk if risk > 0 else float("inf")

    def check(self) -> None:
        gap = self.cash + float(self.exposure().sum()) - self.deposits() - self.equity
        if abs(gap) > CENT:
            raise AssertionError(f"O balanço não fecha: sobram {gap:.4f} no ativo.")

    def accrue(
        self, selic: float, cdi: float, unemployment: float, gdp: float
    ) -> float:
        """Os juros, o custo, o calote, a amortização e a perda do mês; devolve o lucro antes do imposto."""
        t, book = self.t, self.book
        interest = float(
            (self.loans * ((1 + selic + book.spread) ** (1 / 12) - 1)).sum()
        )
        cost = float(self.loans.sum()) * t.operating_cost / 12
        earned = max(self.cash, 0) * monthly(selic)
        cdi_month = monthly(cdi)

        paid = self.daily * self.daily_rate * cdi_month
        self.daily += paid
        for product, (balance, weighted) in self.fixed.items():
            if balance:
                gain = weighted * cdi_month
                self.fixed[product] = (balance + gain, weighted * (1 + gain / balance))
                paid += gain

        multiplier = default_multiplier(t, book, unemployment, gdp)
        yearly = np.minimum(book.default_rate * multiplier, 0.95)
        defaulted = self.loans * (1 - (1 - yearly) ** (1 / 12))
        repaid = (self.loans - defaulted) * book.amortization
        self.loans = self.loans - defaulted - repaid

        written = self.pending.pop(0)
        self.pending.append(defaulted)
        recovered = float((written * book.recovery).sum())
        loss = float(written.sum()) - recovered

        self.cash += interest + earned - cost + float(repaid.sum()) + recovered
        profit = interest + earned - cost - paid - loss
        self.equity += profit
        return profit

    def pay_tax(self, profit: float) -> float:
        """O imposto sobre o lucro, com o prejuízo acumulado abatendo até a trava do mês."""
        if profit <= 0:
            self.loss_carry -= profit
            return 0.0
        offset = min(self.loss_carry, profit * self.t.loss_offset_limit)
        self.loss_carry -= offset
        tax = (profit - offset) * self.t.tax_rate
        self.cash -= tax
        self.equity -= tax
        return tax

    def mature(self) -> dict[int, float]:
        """
        Paga o título que vence neste mês e devolve o pago. As emissões se escalonam: a
        cada mês vence a mesma fração do saldo, um sobre o prazo em meses.
        """
        matured = {}
        for product, (balance, weighted) in self.fixed.items():
            share = 1 / self.t.product_months[PRODUCT_NAMES[product]]
            matured[product] = balance * share
            self.fixed[product] = (balance * (1 - share), weighted * (1 - share))
            self.cash -= balance * share
        return matured

    def withdraw(self, amount: float) -> None:
        amount = min(amount, self.daily)
        self.daily -= amount
        self.cash -= amount

    def issue(self, product: int, amount: float, rate: float) -> None:
        if amount <= 0:
            return
        self.cash += amount
        if product == DAILY:
            self.daily += amount
            return
        balance, weighted = self.fixed[product]
        self.fixed[product] = (balance + amount, weighted + amount * rate)

    def public_wants(self, product: int, rate: float) -> float:
        """Quanto o público quer ter deste título a esta taxa: cresce suave e tem teto."""
        t = self.t
        name = PRODUCT_NAMES[product]
        pool = (
            t.deposit_multiple
            * t.room_contributed
            * self.market_scale
            * t.deposit_share[name]
        )
        return pool / (1 + np.exp(-(rate - t.rate_midpoint[name]) / t.rate_width))

    def on_offer(self, product: int, rate: float, matured: float) -> float:
        """
        Quanto o público compra neste mês: quem teve o título vencido decide na hora se
        renova, e o dinheiro novo chega aos poucos.
        """
        gap = max(0.0, self.public_wants(product, rate) - self.stock(product))
        renewal = min(matured, gap)
        return renewal + (gap - renewal) * self.t.deposit_speed

    def raise_funds(
        self,
        need: float,
        decision: Decision,
        rates: np.ndarray,
        matured: dict[int, float],
    ) -> None:
        """Emite até `need`: primeiro LCI e LCA até o crédito que as lastreia, depois os CDBs."""
        offers = []
        for product, backing in ((LCI, MORTGAGE), (LCA, RURAL)):
            room = float(self.loans[backing].sum()) - self.stock(product)
            offer = self.on_offer(product, rates[product], matured[product])
            amount = max(0.0, min(need, room, offer))
            offers.append((product, amount))
            need -= amount
        available = {
            product: self.on_offer(product, rates[product], matured.get(product, 0))
            for product in (DAILY, TERM)
        }
        daily = min(need * decision.daily_share, available[DAILY])
        term = min(need - daily, available[TERM])
        daily = min(need - term, available[DAILY])
        for product, amount in (*offers, (DAILY, daily), (TERM, term)):
            self.issue(product, amount, rates[product])

    def demand_room(self) -> np.ndarray:
        """Quanto crédito novo o público pede neste mês, por linha e nota."""
        cap = self.book.demand * self.market_scale
        return np.clip(cap - self.exposure(), 0, cap / self.t.origination_months)

    def raise_volumes(
        self,
        volumes: np.ndarray,
        rates: np.ndarray,
        matured: dict[int, float],
    ) -> None:
        """Emite até o volume pedido de cada título, a LCI e a LCA até o lastro."""
        backing = {LCI: MORTGAGE, LCA: RURAL}
        for product in range(len(PRODUCT_NAMES)):
            amount = min(
                float(volumes[product]),
                self.on_offer(product, rates[product], matured.get(product, 0)),
            )
            if product in backing:
                room = float(self.loans[backing[product]].sum()) - self.stock(product)
                amount = min(amount, room)
            self.issue(product, amount, rates[product])

    def maturing(self, product: int) -> float:
        """O que um título devolve na próxima virada; a liquidez diária não vence."""
        if product not in self.fixed:
            return 0.0
        return self.fixed[product][0] / self.t.product_months[PRODUCT_NAMES[product]]

    def bill(self) -> float:
        """O que os títulos com prazo cobram do caixa na próxima virada."""
        return sum(self.maturing(product) for product in self.fixed)

    def plan(self, decision: Decision, amount: float) -> np.ndarray:
        """`amount` repartido como a política manda, até o que o público pede."""
        share = np.outer(decision.lines, decision.grades)
        new = np.minimum(share * amount, self.demand_room())
        total = self.t.credit_demand_multiple * self.t.room_contributed
        left = max(0.0, total * self.market_scale - float(self.exposure().sum()))
        wanted = float(new.sum())
        return new * (left / wanted) if wanted > left else new

    def capital_room(self, decision: Decision) -> float:
        """Quanto crédito novo, na mistura da política, cabe até o índice que ela mira."""
        share = np.outer(decision.lines, decision.grades)
        average_weight = float((share * self.book.weight).sum())
        room = self.equity / decision.target_index - self.risk_assets()
        return max(0.0, room) / average_weight

    def lend(self, decision: Decision) -> str:
        """Empresta o que cabe na Basileia, no caixa e na demanda; devolve o que limitou."""
        by_capital = self.capital_room(decision)
        by_cash = max(0.0, self.cash - decision.reserve * self.daily)
        if decision.volumes is not None:
            # O motor guarda a conta da virada antes de emprestar
            by_cash = max(0.0, by_cash - self.bill())
        wanted = min(by_capital, by_cash)
        new = self.plan(decision, wanted)
        self.loans += new
        self.cash -= float(new.sum())
        if float(new.sum()) < wanted * 0.9:
            return "demanda"
        return "basileia" if by_capital <= by_cash else "deposito"


@dataclass
class Outcome:
    """O que aconteceu com um banco num cenário."""

    roe: list[float] = field(default_factory=list)
    # O clima de cada ano do ROE: "bonanca", "normal" ou "recessao"
    climate: list[str] = field(default_factory=list)
    wealth_ratio: dict[int, float] = field(default_factory=dict)
    broke_month: int | None = None
    below_minimum: int | None = None
    below_critical: int | None = None
    # O mês em que começou a sequência abaixo do mínimo que ainda está em curso
    run_since: int | None = None
    contributed: float = 0.0
    lent_capital_month: int | None = None
    limits: dict[str, int] = field(
        default_factory=lambda: {"basileia": 0, "demanda": 0, "deposito": 0}
    )


def climate_of(t: Tuning, scenario: Scenario, first: int) -> str:
    """O clima do ano que começa no mês `first`."""
    year = range(first, min(first + 12, len(scenario)))
    forces = [stress_of(t, scenario.unemployment[m], scenario.gdp[m])[0] for m in year]
    if np.mean(forces) >= 0.3:
        return "recessao"
    if np.mean(forces) < 0.05 and np.mean(scenario.gdp[first : first + 12]) >= 0.03:
        return "bonanca"
    return "normal"


def simulate(scenario: Scenario, policy: Policy, t: Tuning, book: Book) -> Outcome:
    """
    Um banco do começo ao fim do cenário. A ordem do mês: juros, calote e perda; imposto;
    vencimentos e saques; captação; retirada do dono; crédito novo; degraus da Basileia.
    """
    bank = Bank(t, book)
    outcome = Outcome()
    rates = START_RATES.copy()
    saver = t.bank_capital
    critical_months = 0
    last_limit = ""
    owner_cash = 0.0
    previous_payout: float | None = None
    year_profit = 0.0
    year_equity: list[float] = []
    for month in range(len(scenario)):
        selic = float(scenario.selic[month])
        cdi = float(scenario.cdi[month])
        unemployment = float(scenario.unemployment[month])
        gdp = float(scenario.gdp[month])
        nominal = min(
            max(gdp + float(scenario.ipca[month]), 0), float(MAX_YEARLY_GROWTH)
        )
        bank.market_scale *= 1 + nominal / 12
        saver_rate = monthly(selic) * (1 - t.saver_tax_rate)
        saver *= 1 + saver_rate
        bank.paid_out *= 1 + saver_rate
        owner_cash += t.owner_savings

        if outcome.broke_month is None:
            # O degrau vale pelo índice com que o mês começa
            index = bank.index()
            run = 0.0
            if index < t.basel_critical:
                run = t.critical_run_per_day
            elif index < t.basel_minimum:
                run = t.run_per_day
            healthy = run == 0

            decision = policy(
                State(
                    index=index,
                    cash=bank.cash,
                    daily_deposits=bank.daily,
                    unemployment=unemployment,
                    unemployment_year_ago=float(
                        scenario.unemployment[max(0, month - 12)]
                    ),
                    rates=rates,
                    last_limit=last_limit,
                    equity=bank.equity,
                    risk_assets=bank.risk_assets(),
                    bill=bank.bill(),
                    backing_room={
                        product: float(bank.loans[backing].sum()) - bank.stock(product)
                        for product, backing in ((LCI, MORTGAGE), (LCA, RURAL))
                    },
                    demand=bank.demand_room(),
                    owner_cash=owner_cash,
                    minimum_capital=t.bank_capital,
                    public_offer=np.array(
                        [
                            bank.on_offer(
                                product,
                                rates[product],
                                bank.maturing(product),
                            )
                            for product in range(len(PRODUCT_NAMES))
                        ]
                    ),
                )
            )
            if decision.contribution > 0:
                bank.cash += decision.contribution
                bank.equity += decision.contribution
                owner_cash -= decision.contribution
                saver += decision.contribution
                outcome.contributed += decision.contribution
            rates = np.minimum(
                decision.rates, [t.rate_cap[name] for name in PRODUCT_NAMES]
            )
            bank.daily_rate = float(rates[DAILY])

            before = bank.equity
            year_equity.append(before)
            profit = bank.accrue(selic, cdi, unemployment, gdp)
            profit -= bank.pay_tax(profit)
            year_profit += profit

            matured = bank.mature()
            # O saque pela taxa e o saque por medo se somam, até o saldo
            excess = bank.daily - bank.public_wants(DAILY, rates[DAILY])
            fear = bank.daily * (1 - (1 - run) ** rules.SESSIONS_PER_MONTH)
            bank.withdraw(max(0.0, excess) * t.deposit_speed + fear)

            may_raise = healthy or not t.run_stops_deposits
            if may_raise:
                if decision.hoard:
                    need = float("inf")
                else:
                    wanted = 0.0
                    if decision.lend and healthy:
                        amount = bank.capital_room(decision)
                        wanted = float(bank.plan(decision, amount).sum())
                    need = wanted + decision.reserve * bank.daily - bank.cash
                if decision.volumes is None:
                    bank.raise_funds(max(0.0, need), decision, rates, matured)
                else:
                    bank.raise_volumes(decision.volumes, rates, matured)

            if bank.cash < -CENT or bank.equity <= 0:
                outcome.broke_month = month
            else:
                if decision.volumes is None:
                    share, spare = decision.payout, bank.cash
                    pays = bank.index() >= decision.target_index
                else:
                    # O motor paga a retirada do plano do mês anterior, até onde o caixa e a
                    # Basileia mínima deixam
                    share = (
                        float(rules.DEFAULT_PAYOUT)
                        if previous_payout is None
                        else previous_payout
                    )
                    spare = min(
                        bank.cash - bank.bill(),
                        bank.equity
                        - t.basel_minimum * bank.risk_assets()
                        + decision.reserve * bank.daily,
                    )
                    pays = bank.index() >= t.basel_minimum
                previous_payout = decision.payout
                if healthy and profit > 0 and pays:
                    paid = max(
                        0.0,
                        min(profit * share, spare - decision.reserve * bank.daily),
                    )
                    bank.cash -= paid
                    bank.equity -= paid
                    bank.paid_out += paid

                if decision.lend and bank.index() >= t.basel_minimum:
                    limit = bank.lend(decision)
                    outcome.limits[limit] += 1
                    last_limit = limit
                else:
                    last_limit = ""
                if (
                    outcome.lent_capital_month is None
                    and bank.loans.sum() >= t.bank_capital
                ):
                    outcome.lent_capital_month = month + 1

                index = bank.index()
                if index >= t.basel_minimum:
                    outcome.run_since = None
                elif outcome.run_since is None:
                    outcome.run_since = month
                if index < t.basel_minimum and outcome.below_minimum is None:
                    outcome.below_minimum = month
                if index < t.basel_critical:
                    if outcome.below_critical is None:
                        outcome.below_critical = month
                    critical_months += 1
                    # Os meses dados para recompor terminam sem o índice voltar
                    if critical_months > t.critical_months:
                        outcome.broke_month = month
                else:
                    critical_months = 0
            bank.check()

        if month % 12 == 11:
            if year_equity:
                roe = (
                    -1.0
                    if outcome.broke_month is not None
                    else year_profit / float(np.mean(year_equity))
                )
                outcome.roe.append(roe)
                outcome.climate.append(climate_of(t, scenario, month - 11))
            year_profit, year_equity = 0.0, []
            years = (month + 1) // 12
            if years in HORIZONS:
                alive = 0.0 if outcome.broke_month is not None else bank.equity
                outcome.wealth_ratio[years] = (alive + bank.paid_out) / saver
    return outcome


# ----------------------------------------------------------------------
# Medidas


def percentiles(values: list[float]) -> list[float] | None:
    if not values:
        return None
    return [round(float(np.percentile(values, p)), 4) for p in (50, 10, 90)]


def measure(
    scenarios: list[Scenario], outcomes: list[Outcome], years: int
) -> dict[str, Any]:
    """As medidas de uma política num horizonte, sobre os cenários que o alcançam."""
    reached = [
        outcome
        for scenario, outcome in zip(scenarios, outcomes, strict=True)
        if len(scenario) >= 12 * years
    ]
    months_limit = 12 * years
    roe = [value for o in reached for value in o.roe[:years]]
    by_climate = {
        climate: percentiles(
            [
                value
                for o in reached
                for value, c in zip(o.roe[:years], o.climate[:years], strict=True)
                if c == climate
            ]
        )
        for climate in ("bonanca", "normal", "recessao")
    }
    happened = lambda month: month is not None and month < months_limit  # noqa: E731
    limits = {
        key: sum(o.limits[key] for o in reached)
        for key in ("basileia", "demanda", "deposito")
    }
    total = sum(limits.values())
    lent = [o.lent_capital_month for o in reached if o.lent_capital_month is not None]
    return {
        "scenarios": len(reached),
        "roe": percentiles(roe),
        "roe_by_climate": by_climate,
        "wealth_ratio": percentiles([o.wealth_ratio[years] for o in reached]),
        "wealth_max": round(max(o.wealth_ratio[years] for o in reached), 2),
        "above_four": sum(bool(o.wealth_ratio[years] > 4) for o in reached),
        "beat_saver": sum(bool(o.wealth_ratio[years] > 1) for o in reached),
        "broke": sum(happened(o.broke_month) for o in reached),
        "below_minimum": sum(happened(o.below_minimum) for o in reached),
        "below_critical": sum(happened(o.below_critical) for o in reached),
        "months_to_lend_capital": float(np.median(lent)) if lent else None,
        "never_lent_capital": len(reached) - len(lent),
        "limits": {k: round(v / total, 3) for k, v in limits.items()}
        if total
        else None,
    }


def evaluate(
    scenarios: list[Scenario], t: Tuning, names: tuple[str, ...] = tuple(POLICIES)
) -> dict[str, dict[str, Any]]:
    """Todas as políticas em todos os cenários, resumidas por conjunto de cenários e horizonte."""
    book = Book.of(t)
    report: dict[str, dict[str, Any]] = {}
    groups = sorted({s.group for s in scenarios})
    for name in names:
        outcomes = [simulate(s, POLICIES[name], t, book) for s in scenarios]
        report[name] = {}
        for group in (*groups, "todos"):
            chosen = [
                (s, o)
                for s, o in zip(scenarios, outcomes, strict=True)
                if s.group == group or (group == "todos" and s.group != "estresse")
            ]
            picked = [s for s, _ in chosen]
            results = [o for _, o in chosen]
            report[name][group] = {
                str(years): measure(picked, results, years)
                for years in HORIZONS
                if any(len(s) >= 12 * years for s in picked)
            }
            if group == "estresse":
                broke = results[0].broke_month
                report[name]["stress_broke_month"] = broke
    return report


def saver_roe(scenarios: list[Scenario], t: Tuning) -> list[float] | None:
    values = [
        float(
            np.prod(
                1 + ((1 + s.selic[m : m + 12]) ** (1 / 12) - 1) * (1 - t.saver_tax_rate)
            )
            - 1
        )
        for s in scenarios
        if s.group != "estresse"
        for m in range(0, len(s) - 11, 12)
    ]
    return percentiles(values)


def percent(value: float | None) -> str:
    return "-" if value is None else f"{value * 100:.0f}%"


def decimal_text(value: float) -> str:
    return f"{value:.2f}".replace(".", ",")


def table(report: dict[str, dict[str, Any]], years: int, group: str) -> str:
    header = (
        f"{'política':<11} {'ROE mediano (p10; p90)':<24} {'bonança':>7} {'normal':>6} "
        f"{'recessão':>8}  {'patrim./Parada (p10; p90)':<25} {'máx.':>5} {'quebrou':>10} "
        f"{'<10,5%':>6} {'<8%':>4} {'meses':>5}  freio (basileia/demanda/depósito)"
    )
    lines = [header]
    for name, data in report.items():
        cell = data[group].get(str(years))
        if cell is None:
            continue
        roe = cell["roe"]
        climate = cell["roe_by_climate"]
        ratio = cell["wealth_ratio"]
        limits = cell["limits"]
        brake = (
            "-"
            if limits is None
            else "/".join(
                percent(limits[k]) for k in ("basileia", "demanda", "deposito")
            )
        )
        lent = cell["months_to_lend_capital"]
        roe_text = f"{percent(roe[0])} ({percent(roe[1])}; {percent(roe[2])})"
        ratio_text = (
            f"{decimal_text(ratio[0])} "
            f"({decimal_text(ratio[1])}; {decimal_text(ratio[2])})"
        )
        lines.append(
            f"{POLICY_LABELS[name]:<11} {roe_text:<24} "
            + " ".join(
                f"{percent(climate[c][0] if climate[c] else None):>{width}}"
                for c, width in (("bonanca", 7), ("normal", 6), ("recessao", 8))
            )
            + f"  {ratio_text:<25} {decimal_text(cell['wealth_max']):>5} "
            f"{cell['broke']:>3} de {cell['scenarios']:<3}"
            f"{cell['below_minimum']:>6} {cell['below_critical']:>4} "
            f"{'-' if lent is None else f'{lent:.0f}':>5}  {brake}"
        )
    return "\n".join(lines)


GROUP_LABELS = {
    "todos": "história e futuros",
    "ajuste": "futuros de ajuste",
    "historia": "história",
    "conferencia": "futuros de conferência",
}


def print_report(title: str, report: dict[str, Any]) -> None:
    print(f"\n=== {title} ===")
    for group in ("historia", "ajuste", "conferencia"):
        for years in HORIZONS:
            print(f"\n{GROUP_LABELS[group]}, {years} anos")
            print(table(report, years, group))
    print("\nEstresse (recessão forte no 2º ano, 10 anos)")
    for name, data in report.items():
        month = data["stress_broke_month"]
        cell = data["estresse"]["10"]
        fate = "atravessou" if month is None else f"quebrou no mês {month + 1}"
        ratio = decimal_text(cell["wealth_ratio"][0])
        print(
            f"  {POLICY_LABELS[name]:<11} {fate:<20} patrimônio/Parada {ratio}; "
            f"ROE na recessão {percent((cell['roe_by_climate']['recessao'] or [None])[0])}"
        )
    above = [
        f"{POLICY_LABELS[name]} em {data['todos']['10']['above_four']}"
        for name, data in report.items()
        if data["todos"]["10"]["above_four"]
    ]
    print(
        "\nSinal vermelho (mais de 4x a Parada em 10 anos): "
        + (", ".join(above) if above else "em nenhum cenário")
    )


# O que muda ao trocar uma suposição do modelo por outra, sobre o ajuste
ASSUMPTIONS: dict[str, dict[str, Any]] = {
    "como está": {},
    "o banco escolhe nota e linha": {
        "demand_by_grade": dict.fromkeys(GRADE_NAMES, 1.0),
        "demand_by_line": dict.fromkeys(LINE_NAMES, 1.0),
    },
    "público compra abaixo de 10,5%": {"run_stops_deposits": False},
    "saque de 0,5% e 2% ao dia": {
        "run_per_day": 0.005,
        "critical_run_per_day": 0.02,
    },
    "dono funda com R$ 100 mil": {"bank_capital": 100_000},
    "Parada sem imposto": {"saver_tax_rate": 0.0},
}
# Outros estresses: o PIB da recessão e quantos anos ela dura
STRESSES = {
    "estresse com PIB de -3%, 2 anos": (-0.03, 2),
    "estresse com PIB de -4%, 1 ano": (-0.04, 1),
    "estresse com PIB de -6%, 2 anos": (-0.06, 2),
}
SWEEP_POLICIES = ("cuidadosa", "gananciosa", "so_aaa", "adaptativa", "imovel_ccc")


def sweep_row(label: str, scenarios: list[Scenario], t: Tuning) -> dict[str, Any]:
    """Uma linha da varredura: as políticas em 10 anos com o ajuste `t`."""
    report = evaluate(scenarios, t, SWEEP_POLICIES)
    cells = {name: report[name]["todos"]["10"] for name in SWEEP_POLICIES}
    stress = {name: report[name]["stress_broke_month"] for name in SWEEP_POLICIES}
    text = " | ".join(
        f"{percent(cell['roe'][0]):>4} {decimal_text(cell['wealth_ratio'][0])} "
        f"{cell['broke']:>2} {'Q' if stress[name] is not None else ' '}"
        for name, cell in cells.items()
    )
    print(f"{label:<36} {text} | de {cells['cuidadosa']['scenarios']}")
    return {"label": label, "policies": cells, "stress_broke_month": stress}


def sweep(scenarios: list[Scenario], t: Tuning) -> list[dict[str, Any]]:
    """Outros tamanhos de sala, múltiplos de mercado e suposições, numa amostra dos cenários."""
    long_enough = [s for s in scenarios if len(s) >= 120]
    ordinary = [s for s in long_enough if s.group in ("historia", "ajuste")][::4]
    chosen = [*ordinary, stress_scenario()]
    print("\n=== Varredura (10 anos) ===")
    print(
        "Por política: ROE mediano, patrimônio/Parada mediano, quantos quebraram e "
        "Q se quebrou no estresse."
    )
    print(
        f"{'':<36} "
        + " | ".join(f"{POLICY_LABELS[name]:<15}" for name in SWEEP_POLICIES)
    )
    rows = []
    for room in (100_000, 400_000, 1_600_000):
        for demand in (6.0, 10.0, 14.0):
            for deposit in (3.0, 5.0, 7.0):
                varied = replace(
                    t,
                    room_contributed=room,
                    credit_demand_multiple=demand,
                    deposit_multiple=deposit,
                )
                label = (
                    f"sala {room // 1000}k, demanda {demand:.0f}x, "
                    f"depósito {deposit:.0f}x"
                )
                rows.append(sweep_row(label, chosen, varied))
    print("\nSuposições do modelo")
    for label, changes in ASSUMPTIONS.items():
        rows.append(sweep_row(label, chosen, load_tuning(t, changes)))
    for label, (gdp, years) in STRESSES.items():
        rows.append(sweep_row(label, [*ordinary, stress_scenario(gdp, years)], t))
    return rows


def parse_args(argv: list[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=(__doc__ or "").split("\n\n")[0])
    parser.add_argument(
        "--runs",
        type=int,
        default=200,
        help="futuros de ajuste e, à parte, de conferência",
    )
    parser.add_argument("--tuning", type=Path, help="JSON que troca o ajuste proposto")
    parser.add_argument("--out", type=Path, help="grava os números em JSON")
    parser.add_argument(
        "--sweep", action="store_true", help="varre demanda, depósito e sala"
    )
    parser.add_argument("--database", choices=("test", "current"), default="test")
    return parser.parse_args(argv)


def main(argv: list[str]) -> None:
    args = parse_args(argv)
    sys.stdout.reconfigure(encoding="utf-8")  # pyright: ignore[reportAttributeAccessIssue]
    logging.disable(logging.WARNING)
    select_database(args.database)
    started = time.monotonic()
    scenarios = build_scenarios(args.runs)

    initial = load_tuning(Tuning(), INITIAL)
    tunings = {"Números iniciais": initial}
    if args.tuning is None:
        tunings["Ajuste proposto"] = Tuning()
    elif changes := json.loads(args.tuning.read_text(encoding="utf-8")):
        tunings["Ajuste do arquivo"] = load_tuning(initial, changes)

    saver = saver_roe(scenarios, initial)
    if saver:
        print(
            f"Parada (SELIC com 15% de imposto), rendimento ao ano: {percent(saver[0])} "
            f"({percent(saver[1])}; {percent(saver[2])})"
        )
    output: dict[str, Any] = {"saver_yearly": saver, "tunings": {}}
    for title, tuning in tunings.items():
        report = evaluate(scenarios, tuning)
        print_report(title, report)
        output["tunings"][title] = {"tuning": asdict(tuning), "report": report}
    if args.sweep:
        output["sweep"] = sweep(scenarios, list(tunings.values())[-1])
    if args.out:
        args.out.write_text(
            json.dumps(output, ensure_ascii=False, indent=2), encoding="utf-8"
        )
    print(f"\n{len(scenarios)} cenários em {time.monotonic() - started:.0f} s")


if __name__ == "__main__":
    main(sys.argv[1:])
