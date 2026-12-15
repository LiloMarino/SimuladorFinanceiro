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

A saída é um JSON por estratégia em `logs/optimize/<estratégia>.json`, com cada tentativa
(parâmetros, razão por semente e mediana), os parâmetros do melhor e o tempo total. O
arquivo é regravado a cada lote.
"""

import argparse
import json
import logging
import sys
import threading
import time
from collections.abc import Sequence
from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass
from decimal import Decimal
from pathlib import Path

import optuna

from backend.core.dto.backtest import BacktestParticipantDTO
from backend.core.dto.monte_carlo import MAX_ROUND_PARTICIPANTS
from backend.core.dto.strategy import StrategyParamValue
from backend.core.enum import BacktestPriceImpact
from backend.core.runtime.realtime_broker_manager import RealtimeBrokerManager
from backend.features.backtest import monte_carlo
from backend.features.strategy import catalog
from backend.features.strategy.base_strategy import BaseStrategy
from backend.features.strategy.registry import STRATEGIES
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
class Attempt:
    """Um candidato avaliado: os parâmetros, a razão em cada semente e a mediana."""

    number: int
    params: dict[str, StrategyParamValue]
    ratios: list[Decimal]
    median_ratio: float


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


def play_slice(task: SliceTask) -> list[FutureResult]:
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
    outcomes = monte_carlo.run(plan, threading.Event())
    return [
        FutureResult(
            outcome.seed,
            outcome.groups[0].net_worths[:-1],
            outcome.groups[0].net_worths[-1],
        )
        for outcome in outcomes
    ]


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
) -> list[list[Decimal]]:
    """A razão de cada candidato contra o 100% CDI em cada semente, na ordem das sementes."""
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
    results = [result for future in futures for result in future.result()]
    return [
        monte_carlo.ratios_of(
            [result.net_worths[index] for result in results],
            [result.reference for result in results],
        )
        for index in range(len(candidates))
    ]


def ask_batch(
    study: optuna.Study,
    strategy: type[BaseStrategy],
    size: int,
    known: set[str],
) -> tuple[list[tuple[optuna.Trial, dict[str, StrategyParamValue]]], int]:
    """
    Os candidatos do lote. O que a validação da estratégia recusa vira tentativa falha
    no Optuna e é trocado por outro, sem rodar; devolve também quantos foram recusados.
    """
    batch: list[tuple[optuna.Trial, dict[str, StrategyParamValue]]] = []
    refused = 0
    in_a_row = 0
    while len(batch) < size:
        trial = study.ask()
        params = sample_params(strategy, trial)
        if strategy.validate(params, known):
            study.tell(trial, state=optuna.trial.TrialState.FAIL)
            refused += 1
            in_a_row += 1
            if in_a_row > MAX_REFUSED_IN_A_ROW:
                sys.exit(f"{strategy.name}: a validação recusou todos os candidatos.")
            continue
        in_a_row = 0
        batch.append((trial, params))
    return batch, refused


def trial_json(trial: Attempt, seeds: list[int]) -> dict[str, object]:
    return {
        "number": trial.number,
        "median_ratio": round(trial.median_ratio, 6),
        "params": trial.params,
        "ratios": {
            str(seed): round(float(ratio), 6)
            for seed, ratio in zip(seeds, trial.ratios, strict=True)
        },
    }


def write_report(
    path: Path,
    strategy: type[BaseStrategy],
    args: argparse.Namespace,
    trials: list[Attempt],
    refused: int,
    elapsed: float,
) -> None:
    seeds = list(range(args.seed_start, args.seed_start + args.futures))
    best = max(trials, key=lambda trial: trial.median_ratio)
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
        "elapsed_seconds": round(elapsed, 1),
        "best": trial_json(best, seeds),
        "trials": [trial_json(trial, seeds) for trial in trials],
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
    trials: list[Attempt] = []
    refused = 0
    started = time.monotonic()
    for batch_index in range(batch_count):
        lot_started = time.monotonic()
        size = min(args.batch_size, args.trials - len(trials))
        batch, batch_refused = ask_batch(study, strategy, size, known)
        refused += batch_refused
        ratios = evaluate(pool, strategy, [params for _, params in batch], args)
        medians: list[float] = []
        for (trial, params), trial_ratios in zip(batch, ratios, strict=True):
            median = monte_carlo.median_ratio_of(trial_ratios)
            study.tell(trial, median)
            medians.append(median)
            trials.append(Attempt(len(trials), params, trial_ratios, median))
        elapsed = time.monotonic() - started
        write_report(path, strategy, args, trials, refused, elapsed)
        best = max(trial.median_ratio for trial in trials)
        print(
            f"{strategy.key.value} lote {batch_index + 1}/{batch_count}: "
            f"melhor do lote {max(medians):.4f}, melhor até aqui {best:.4f} "
            f"({refused} recusados, {time.monotonic() - lot_started:.0f} s)",
            flush=True,
        )
    return max(trials, key=lambda trial: trial.median_ratio), time.monotonic() - started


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
