"""
Busca os melhores parâmetros de cada estratégia nos futuros de treino, sem tela e sem
salvar: o Optuna (sampler TPE, semente fixa) propõe candidatos, e cada lote joga de uma
vez na mesma partida de cada futuro, ao lado do 100% CDI.

Uso: `pnpm optimize-presets rsi bollinger --trials 44 --futures 30 --processes 6`.
Sem estratégias na linha de comando, busca todas as que a busca cobre.

A nota de um candidato é a mediana, nos futuros de treino, da razão entre o patrimônio
final dele e o do 100% CDI no mesmo futuro: 1,20 é terminar com 20% a mais que o 100%
CDI. Os futuros de treino são as sementes `--seed-start` em diante (padrão 1 a 30); as
sementes 1001 a 1100 são do teste e a busca recusa qualquer faixa que as toque.

Os futuros se repartem entre `--processes` processos: o motor é um só por processo, e
cada um joga o lote inteiro numa fatia das sementes. Como grava partidas de rascunho, o
padrão é o banco de teste (`POSTGRES_TEST_DATABASE_URL` do `.env`); `--database current`
usa o que o ambiente aponta.

O caixa mínimo do rebalanceamento só é sorteado até o caixa da rodada (`--cash`): acima
dele o rebalanceamento nunca dispara. Candidato com os mesmos parâmetros de um já avaliado
não roda de novo: recebe o resultado guardado, marcado como repetido no JSON, e a vaga do
lote vai para outro candidato novo. Quando o sorteio só devolve repetidos (o espaço de
candidatos esgotou), a estratégia termina antes do orçamento e a linha do lote diz isso.

A saída é um JSON por estratégia em `logs/optimize/<estratégia>.json`, com cada tentativa
(parâmetros, razão por semente, mediana e as ações que a regra de escolha entrega no
primeiro pregão), os parâmetros do melhor e o tempo total. O arquivo é regravado a cada
lote.
"""

import argparse
import json
import logging
import sys
import threading
import time
from collections.abc import Generator, Sequence
from concurrent.futures import ProcessPoolExecutor
from contextlib import contextmanager
from dataclasses import dataclass, field
from datetime import date
from decimal import Decimal
from pathlib import Path
from typing import cast
from unittest import mock

import optuna

from backend.core.dto.backtest import BacktestParticipantDTO
from backend.core.dto.monte_carlo import MAX_ROUND_PARTICIPANTS
from backend.core.dto.strategy import AssetTargetDTO, StrategyParamValue
from backend.core.enum import AssetRule, BacktestPriceImpact, TargetKind
from backend.core.runtime.realtime_broker_manager import RealtimeBrokerManager
from backend.features.backtest import monte_carlo
from backend.features.strategy import catalog
from backend.features.strategy.asset_ranking import AssetRanking
from backend.features.strategy.asset_rule import COUNT_KEY, RULE_KEY
from backend.features.strategy.base_strategy import MAX_COUNT, BaseStrategy
from backend.features.strategy.rebalance import CASH_THRESHOLD_KEY, TARGETS_KEY
from backend.features.strategy.registry import STRATEGIES
from backend.features.variable_income.dividends import month_start
from scripts.monte_carlo import (
    DATABASE_CHOICES,
    IMPACTS,
    MONTHLY_CONTRIBUTION,
    STARTING_CASH,
    select_database,
)
from scripts.preset_search import sample_params, searchable
from scripts.profile_match import SilentBroker

DEFAULT_TRIALS = 44
DEFAULT_FUTURES = 30
DEFAULT_SEED_START = 1
DEFAULT_YEARS = 5
DEFAULT_PROCESSES = 6
DEFAULT_SEARCH_SEED = 1
OUT_DIR = Path("logs/optimize")
# As sementes do teste: nunca entram na busca
TEST_SEEDS = range(1001, 1101)
# Candidatos recusados seguidos pela validação antes de a busca desistir do lote
MAX_REFUSED_IN_A_ROW = 500
# Candidatos repetidos seguidos antes de a busca dar o espaço por esgotado
MAX_REPEATED_IN_A_ROW = 100


@dataclass(frozen=True)
class SliceTask:
    """O que um processo joga: o lote inteiro de candidatos numa fatia das sementes."""

    strategy_key: str
    candidates: list[dict[str, StrategyParamValue]]
    seed_start: int
    future_count: int
    years: int
    impact: BacktestPriceImpact
    cash: Decimal
    contribution: Decimal


@dataclass(frozen=True)
class FutureResult:
    """O fim de um futuro: o patrimônio de cada candidato, na ordem do lote, e o do 100% CDI."""

    seed: int
    net_worths: list[Decimal]
    reference: Decimal


@dataclass(frozen=True)
class SliceResult:
    """O que uma fatia devolve: os futuros e, por regra, a lista do primeiro pregão."""

    futures: list[FutureResult]
    first_lists: dict[str, list[str]]


@dataclass(frozen=True)
class Attempt:
    """
    Um candidato avaliado: os parâmetros, a razão em cada semente e a mediana. Um repetido
    traz o resultado do candidato `repeated_of`, que já tinha esses mesmos parâmetros.
    """

    number: int
    params: dict[str, StrategyParamValue]
    ratios: list[Decimal]
    median_ratio: float
    repeated_of: int | None = None


@dataclass(frozen=True)
class Repeat:
    """Um candidato sorteado com os parâmetros de outro: a chave dele e a tentativa do Optuna que fica sem rodar."""

    trial: optuna.Trial
    params: dict[str, StrategyParamValue]
    key: str


@dataclass
class Asked:
    """O que o sorteio de um lote devolveu."""

    batch: list[tuple[optuna.Trial, dict[str, StrategyParamValue]]] = field(
        default_factory=list
    )
    repeats: list[Repeat] = field(default_factory=list)
    refused: int = 0
    # O sorteio só devolveu candidatos repetidos: não há mais candidato novo
    exhausted: bool = False


def parse_args(argv: Sequence[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=(__doc__ or "").split("\n\n")[0])
    parser.add_argument(
        "strategies",
        nargs="*",
        help="chaves das estratégias; sem elas, todas as buscáveis",
    )
    parser.add_argument("--trials", type=int, default=DEFAULT_TRIALS)
    parser.add_argument(
        "--batch-size",
        type=int,
        default=MAX_ROUND_PARTICIPANTS,
        help="candidatos por lote (cabem até 11 ao lado do 100% CDI)",
    )
    parser.add_argument("--futures", type=int, default=DEFAULT_FUTURES)
    parser.add_argument("--seed-start", type=int, default=DEFAULT_SEED_START)
    parser.add_argument("--years", type=int, default=DEFAULT_YEARS)
    parser.add_argument("--impact", choices=sorted(IMPACTS), default="off")
    parser.add_argument("--cash", type=Decimal, default=STARTING_CASH)
    parser.add_argument("--contribution", type=Decimal, default=MONTHLY_CONTRIBUTION)
    parser.add_argument("--processes", type=int, default=DEFAULT_PROCESSES)
    parser.add_argument(
        "--search-seed",
        type=int,
        default=DEFAULT_SEARCH_SEED,
        help="semente do sorteio dos candidatos (os futuros têm a deles)",
    )
    parser.add_argument("--database", choices=DATABASE_CHOICES, default="test")
    parser.add_argument("--out-dir", type=Path, default=OUT_DIR)
    return parser.parse_args(argv)


def pick_strategies(keys: list[str]) -> list[type[BaseStrategy]]:
    """As estratégias pedidas (ou todas as buscáveis); as que exigem uma expansão são recusadas."""
    available = searchable()
    if not keys:
        return available
    chosen: list[type[BaseStrategy]] = []
    for key in keys:
        strategy = next((s for s in STRATEGIES.values() if s.key.value == key), None)
        if strategy is None:
            sys.exit(f"Estratégia desconhecida: {key}.")
        if strategy not in available:
            sys.exit(
                f"{strategy.name} exige uma expansão da partida e fica fora desta busca."
            )
        chosen.append(strategy)
    return chosen


def check_seeds(args: argparse.Namespace) -> None:
    """As sementes de treino nunca tocam as do teste."""
    seeds = range(args.seed_start, args.seed_start + args.futures)
    if seeds.start < TEST_SEEDS.stop and TEST_SEEDS.start < seeds.stop:
        sys.exit(
            f"As sementes {TEST_SEEDS.start} a {TEST_SEEDS.stop - 1} são do teste e "
            "não entram na busca."
        )


def init_worker(database: str) -> None:
    """Cada processo escolhe o banco e fica sem aviso de tela, como o script de rodada."""
    select_database(database)
    logging.disable(logging.CRITICAL)
    RealtimeBrokerManager.set_broker(SilentBroker())


@contextmanager
def recording_first_lists() -> Generator[dict[str, list[str]]]:
    """
    Anota, por regra de escolha, a lista que `AssetRanking.ranked` entrega no mês mais
    antigo em que ela existe: o primeiro pregão da rodada, igual em todos os futuros.
    A lista é a que as estratégias leem, sem uma segunda definição da regra.
    """
    first: dict[str, tuple[date, list[str]]] = {}
    original = AssetRanking.ranked

    def ranked(self: AssetRanking, rule: AssetRule, day: date) -> list[str]:
        picked = original(self, rule, day)
        month = month_start(day)
        known = first.get(rule.value)
        if picked and (known is None or month < known[0]):
            first[rule.value] = (month, picked[:MAX_COUNT])
        return picked

    lists: dict[str, list[str]] = {}
    with mock.patch.object(AssetRanking, "ranked", ranked):
        yield lists
    lists.update({rule: tickers for rule, (_, tickers) in first.items()})


def play_slice(task: SliceTask) -> SliceResult:
    """Joga os futuros da fatia: uma partida por semente com o lote inteiro e o 100% CDI na última cadeira."""
    participants = [
        BacktestParticipantDTO(
            nickname=f"C{index + 1}",
            color="",
            strategy_key=task.strategy_key,
            params=params,
        )
        for index, params in enumerate(task.candidates)
    ]
    plan = monte_carlo.build_plan(
        participants,
        years=task.years,
        seed_start=task.seed_start,
        future_count=task.future_count,
        price_impact=task.impact,
        starting_cash=task.cash,
        monthly_contribution=task.contribution,
    )
    with recording_first_lists() as first_lists:
        outcomes = monte_carlo.run(plan, threading.Event())
    futures = [
        FutureResult(
            outcome.seed,
            outcome.groups[0].net_worths[:-1],
            outcome.groups[0].net_worths[-1],
        )
        for outcome in outcomes
    ]
    return SliceResult(futures, first_lists)


def split_seeds(first: int, count: int, parts: int) -> list[tuple[int, int]]:
    """As fatias contíguas de sementes, `(primeira, quantas)`, as primeiras com uma a mais quando não divide."""
    parts = min(parts, count)
    size, extra = divmod(count, parts)
    slices: list[tuple[int, int]] = []
    start = first
    for index in range(parts):
        length = size + (1 if index < extra else 0)
        slices.append((start, length))
        start += length
    return slices


def evaluate(
    pool: ProcessPoolExecutor,
    strategy: type[BaseStrategy],
    candidates: list[dict[str, StrategyParamValue]],
    args: argparse.Namespace,
) -> tuple[list[list[Decimal]], dict[str, list[str]]]:
    """A razão de cada candidato contra o 100% CDI em cada semente, na ordem das sementes, e a lista de cada regra no primeiro pregão."""
    tasks = [
        SliceTask(
            strategy_key=strategy.key.value,
            candidates=candidates,
            seed_start=first,
            future_count=count,
            years=args.years,
            impact=IMPACTS[args.impact],
            cash=args.cash,
            contribution=args.contribution,
        )
        for first, count in split_seeds(args.seed_start, args.futures, args.processes)
    ]
    futures = [pool.submit(play_slice, task) for task in tasks]
    slices = [future.result() for future in futures]
    results = [result for part in slices for result in part.futures]
    first_lists: dict[str, list[str]] = {}
    for part in slices:
        for rule, tickers in part.first_lists.items():
            first_lists.setdefault(rule, tickers)
    ratios = [
        monte_carlo.ratios_of(
            [result.net_worths[index] for result in results],
            [result.reference for result in results],
        )
        for index in range(len(candidates))
    ]
    return ratios, first_lists


def params_key(params: dict[str, StrategyParamValue]) -> str:
    """A identidade de um candidato: os mesmos parâmetros dão a mesma chave."""
    return json.dumps(params, sort_keys=True, default=str)


def ask_batch(
    study: optuna.Study,
    strategy: type[BaseStrategy],
    size: int,
    known: set[str],
    evaluated: dict[str, Attempt],
    ceilings: dict[str, int],
) -> Asked:
    """
    Os candidatos novos do lote, até `size`. O que a validação da estratégia recusa vira
    tentativa falha no Optuna; o que repete os parâmetros de um candidato já avaliado (ou
    já no lote) fica de lado para receber o resultado dele. Os dois são trocados por outro
    sorteio, e ficam sem rodar. Com `MAX_REPEATED_IN_A_ROW` repetidos seguidos, o espaço
    de candidatos esgotou.
    """
    asked = Asked()
    in_batch: set[str] = set()
    refused_in_a_row = 0
    repeated_in_a_row = 0
    while len(asked.batch) < size:
        trial = study.ask()
        params = sample_params(strategy, trial, ceilings)
        if strategy.validate(params, known):
            study.tell(trial, state=optuna.trial.TrialState.FAIL)
            asked.refused += 1
            refused_in_a_row += 1
            if refused_in_a_row > MAX_REFUSED_IN_A_ROW:
                sys.exit(f"{strategy.name}: a validação recusou todos os candidatos.")
            continue
        key = params_key(params)
        if key in evaluated or key in in_batch:
            asked.repeats.append(Repeat(trial, params, key))
            repeated_in_a_row += 1
            if repeated_in_a_row >= MAX_REPEATED_IN_A_ROW:
                asked.exhausted = True
                break
            continue
        refused_in_a_row = repeated_in_a_row = 0
        in_batch.add(key)
        asked.batch.append((trial, params))
    return asked


def picks_of(
    params: dict[str, StrategyParamValue], first_lists: dict[str, list[str]]
) -> list[dict[str, object]]:
    """As ações que o candidato escolhe no primeiro pregão: uma entrada por regra que ele usa (a da estratégia e a do alvo de ações da regra)."""
    uses: list[tuple[str, int]] = []
    rule = params.get(RULE_KEY)
    count = params.get(COUNT_KEY)
    if isinstance(rule, str) and rule != AssetRule.CUSTOM.value:
        uses.append((rule, count if isinstance(count, int) else MAX_COUNT))
    targets = params.get(TARGETS_KEY)
    uses.extend(
        (str(target.get("rule")), int(target.get("count", MAX_COUNT)))
        for target in cast(
            list[AssetTargetDTO], targets if isinstance(targets, list) else []
        )
        if target.get("kind") == TargetKind.RULE_STOCKS
    )
    return [
        {"rule": rule, "count": count, "tickers": first_lists.get(rule, [])[:count]}
        for rule, count in uses
    ]


def trial_json(
    trial: Attempt, seeds: list[int], first_lists: dict[str, list[str]]
) -> dict[str, object]:
    entry: dict[str, object] = {
        "number": trial.number,
        "median_ratio": round(trial.median_ratio, 6),
        "params": trial.params,
        "ratios": {
            str(seed): round(float(ratio), 6)
            for seed, ratio in zip(seeds, trial.ratios, strict=True)
        },
    }
    if trial.repeated_of is not None:
        entry["repeated_of"] = trial.repeated_of
    if picks := picks_of(trial.params, first_lists):
        entry["picks"] = picks
    return entry


def best_of(trials: list[Attempt]) -> Attempt:
    """O melhor candidato avaliado: o repetido só copia a nota de outro."""
    return max(
        (trial for trial in trials if trial.repeated_of is None),
        key=lambda trial: trial.median_ratio,
    )


def write_report(
    path: Path,
    strategy: type[BaseStrategy],
    args: argparse.Namespace,
    trials: list[Attempt],
    refused: int,
    exhausted: bool,
    first_lists: dict[str, list[str]],
    elapsed: float,
) -> None:
    seeds = list(range(args.seed_start, args.seed_start + args.futures))
    report = {
        "strategy_key": strategy.key.value,
        "config": {
            "trials": args.trials,
            "batch_size": args.batch_size,
            "seeds": seeds,
            "years": args.years,
            "impact": args.impact,
            "cash": str(args.cash),
            "contribution": str(args.contribution),
            "processes": args.processes,
            "search_seed": args.search_seed,
        },
        "refused_candidates": refused,
        "repeated_candidates": sum(t.repeated_of is not None for t in trials),
        "space_exhausted": exhausted,
        "elapsed_seconds": round(elapsed, 1),
        "first_session_lists": first_lists,
        "best": trial_json(best_of(trials), seeds, first_lists),
        "trials": [trial_json(trial, seeds, first_lists) for trial in trials],
    }
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(report, ensure_ascii=False, indent=2, default=str),
        encoding="utf-8",
    )


def optimize(
    pool: ProcessPoolExecutor,
    strategy: type[BaseStrategy],
    args: argparse.Namespace,
    known: set[str],
) -> tuple[Attempt, float]:
    """Busca a estratégia lote a lote, regravando o JSON a cada um; devolve o melhor candidato e o tempo."""
    study = optuna.create_study(
        direction="maximize",
        sampler=optuna.samplers.TPESampler(seed=args.search_seed),
    )
    path = args.out_dir / f"{strategy.key.value}.json"
    batch_count = -(-args.trials // args.batch_size)
    ceilings = {CASH_THRESHOLD_KEY: int(args.cash)}
    trials: list[Attempt] = []
    evaluated: dict[str, Attempt] = {}
    first_lists: dict[str, list[str]] = {}
    refused = 0
    exhausted = False
    started = time.monotonic()
    for batch_index in range(batch_count):
        lot_started = time.monotonic()
        # As vagas do orçamento são de candidatos novos: o repetido não gasta nenhuma
        size = min(args.batch_size, args.trials - len(evaluated))
        asked = ask_batch(study, strategy, size, known, evaluated, ceilings)
        refused += asked.refused
        exhausted = asked.exhausted
        medians: list[float] = []
        if asked.batch:
            ratios, lists = evaluate(
                pool, strategy, [params for _, params in asked.batch], args
            )
            first_lists.update(lists)
            for (trial, params), trial_ratios in zip(asked.batch, ratios, strict=True):
                median = monte_carlo.median_ratio_of(trial_ratios)
                study.tell(trial, median)
                medians.append(median)
                attempt = Attempt(len(trials), params, trial_ratios, median)
                trials.append(attempt)
                evaluated[params_key(params)] = attempt
        for repeat in asked.repeats:
            original = evaluated[repeat.key]
            study.tell(repeat.trial, original.median_ratio)
            trials.append(
                Attempt(
                    len(trials),
                    repeat.params,
                    original.ratios,
                    original.median_ratio,
                    repeated_of=original.number,
                )
            )
        elapsed = time.monotonic() - started
        write_report(
            path, strategy, args, trials, refused, exhausted, first_lists, elapsed
        )
        best = best_of(trials).median_ratio
        in_batch = f"melhor do lote {max(medians):.4f}, " if medians else ""
        print(
            f"{strategy.key.value} lote {batch_index + 1}/{batch_count}: "
            f"{in_batch}melhor até aqui {best:.4f} "
            f"({refused} recusados, {len(asked.repeats)} repetidos no lote, "
            f"{time.monotonic() - lot_started:.0f} s)",
            flush=True,
        )
        if exhausted:
            print(
                f"{strategy.key.value} encerrada antes do orçamento: o espaço de "
                f"candidatos esgotou, {len(evaluated)} de {args.trials} avaliados.",
                flush=True,
            )
            break
    return best_of(trials), time.monotonic() - started


def main(argv: list[str]) -> None:
    args = parse_args(argv)
    sys.stdout.reconfigure(encoding="utf-8")  # pyright: ignore[reportAttributeAccessIssue]
    if not 1 <= args.batch_size <= MAX_ROUND_PARTICIPANTS:
        sys.exit(f"O lote tem de 1 a {MAX_ROUND_PARTICIPANTS} candidatos.")
    if min(args.trials, args.futures, args.processes) < 1:
        sys.exit("Tentativas, futuros e processos precisam ser ao menos 1.")
    check_seeds(args)
    strategies = pick_strategies(args.strategies)
    select_database(args.database)
    logging.disable(logging.CRITICAL)
    optuna.logging.set_verbosity(optuna.logging.WARNING)
    known = catalog.known_tickers()

    started = time.monotonic()
    summary: list[tuple[str, Attempt, float]] = []
    with ProcessPoolExecutor(
        max_workers=min(args.processes, args.futures),
        initializer=init_worker,
        initargs=(args.database,),
    ) as pool:
        for strategy in strategies:
            best, elapsed = optimize(pool, strategy, args, known)
            summary.append((strategy.key.value, best, elapsed))

    print("\nResumo (mediana da razão contra o 100% CDI nos futuros de treino):")
    for key, best, elapsed in summary:
        print(f"  {key}: {best.median_ratio:.4f} em {elapsed:.0f} s")
    print(f"Tempo total: {time.monotonic() - started:.0f} s.")


if __name__ == "__main__":
    main(sys.argv[1:])
