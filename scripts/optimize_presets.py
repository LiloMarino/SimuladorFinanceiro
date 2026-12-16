"""
Busca os melhores parâmetros de cada estratégia nos futuros de treino, sem tela e sem
salvar: o Optuna (sampler TPE, semente fixa) propõe candidatos, e cada lote joga de uma
vez na mesma partida de cada futuro, ao lado do 100% CDI. Os candidatos do lote já
pedidos e ainda sem nota contam como resultado ruim provisório para o sorteio dos
seguintes, e por isso o lote se espalha em vez de cair perto de um ponto só.

Uso: `pnpm optimize-presets rsi bollinger --trials 44 --futures 30 --processes 6`.
Sem estratégias na linha de comando, busca todas as que a busca cobre.

`--exclude-rules` tira regras de ação do espaço de busca, na escolha da estratégia e na do
alvo de ações por regra do rebalanceamento, para achar o melhor preset de cada estratégia
fora das ações mais negociadas e o catálogo ter bots diferentes entre si:
`pnpm -s optimize-presets --exclude-rules most_traded --out-dir logs/optimize-variedade`.
A estratégia sem regra de ação (renda fixa, dividendos) fica fora, com uma linha dizendo
por quê.

Cada estratégia tem um estudo salvo em `--out-dir` (`studies.db`, SQLite): `--trials` é o
total de candidatos avaliados no estudo, e uma nova execução joga só os que faltam. Com 44
avaliados, `--trials 132` joga os outros 88. A configuração que muda a nota (sementes,
futuros, anos, impacto, caixa, aporte, tamanho do lote, temperatura, regras excluídas e a
regra da nota) tem de ser a do estudo salvo, e `--fresh` apaga o estudo da estratégia e
recomeça. O Optuna grava cada resultado na hora: uma execução interrompida retoma dos
lotes fechados, e o lote que estava em jogo sai do orçamento e é sorteado de novo.

`--recalibrate` apaga o estudo salvo (como o `--fresh`) e abre um novo que mede de novo
partindo do salvo: as primeiras vagas do primeiro lote são dos presets do catálogo da
estratégia e do melhor candidato do relatório `<estratégia>.json` que existe, lido antes de
o relatório ser regravado; o resto do lote e os lotes seguintes o TPE sorteia no espaço
inteiro. Mudou o código das estratégias ou o do gerador de futuros: as notas guardadas
deixam de valer, e é a recalibração que as mede no código de hoje. Candidato que não cabe
no espaço de busca de hoje (parâmetro que não existe mais, valor fora da faixa ou das
opções) é pulado com a saída dizendo qual e por quê, e os repetidos entram uma vez.

A nota de um candidato é a média geométrica, nos futuros de treino, da razão entre o
patrimônio final dele e o do 100% CDI no mesmo futuro: 1,20 é terminar com 20% a mais que
o 100% CDI. A média geométrica é exp(média de ln(razão)), com a razão no mínimo 0,01.
Razões 4,0 e 0,25 dão média simples 2,1 e geométrica 1,0: o futuro em que ele quadruplica
o CDI e o em que cai a um quarto dele se anulam, e a geométrica é a que mostra isso. A
mediana da razão sai ao lado, só para informar. Os futuros de treino são as sementes
`--seed-start` em diante (padrão 1 a 30); as sementes 1001 a 1100 são do teste e a busca
recusa qualquer faixa que as toque. `--temperature` (0 a 3, padrão 1) é o humor do gerador
de futuros: abaixo de 1 escolhe mais trechos calmos do passado, acima de 1 mais agitados.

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
(parâmetros, razão por semente, média geométrica, mediana e as ações que a regra de escolha
entrega no primeiro pregão), o melhor pela média geométrica e o tempo total de todas as
execuções. O arquivo é regravado a cada lote e mostra o estudo inteiro.
"""

import argparse
import json
import logging
import sys
import threading
import time
import warnings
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
from backend.core.runtime.silent_broker import SilentBroker
from backend.features.backtest import monte_carlo
from backend.features.import_data import future
from backend.features.import_data.synthetic import MAX_TEMPERATURE, MIN_TEMPERATURE
from backend.features.strategy import catalog
from backend.features.strategy.asset_ranking import AssetRanking
from backend.features.strategy.asset_rule import COUNT_KEY, RULE_KEY
from backend.features.strategy.base_strategy import MAX_COUNT, BaseStrategy
from backend.features.strategy.presets import presets_of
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
from scripts.preset_search import (
    OutsideSpaceError,
    draws_asset_rule,
    fit_to_space,
    sample_params,
    searchable,
)

DEFAULT_TRIALS = 44
DEFAULT_FUTURES = 30
DEFAULT_SEED_START = 1
DEFAULT_YEARS = 5
DEFAULT_PROCESSES = 6
DEFAULT_SEARCH_SEED = 1
OUT_DIR = Path("logs/optimize")
# As sementes do teste: nunca entram na busca
TEST_SEEDS = range(1001, 1101)
# As regras de ação que a busca sorteia: todas, menos a Lista própria
SEARCHED_RULES = [rule.value for rule in AssetRule if rule is not AssetRule.CUSTOM]
# Candidatos recusados seguidos pela validação antes de a busca desistir do lote
MAX_REFUSED_IN_A_ROW = 500
# Candidatos repetidos seguidos antes de a busca dar o espaço por esgotado
MAX_REPEATED_IN_A_ROW = 100
# O arquivo SQLite dos estudos salvos, dentro de `--out-dir`; cada estratégia tem o seu estudo
STUDY_FILE = "studies.db"
# Onde o estudo guarda o que a retomada reconstrói: a configuração, o tempo, a lista do
# primeiro pregão; e em cada tentativa, o candidato avaliado ou a recusa da validação
CONFIG_KEY = "config"
ELAPSED_KEY = "elapsed_seconds"
FIRST_LISTS_KEY = "first_lists"
ATTEMPT_KEY = "attempt"
REFUSED_KEY = "refused"
# Onde o Optuna guarda os valores de um candidato enfileirado na tentativa dele
QUEUED_PARAMS_ATTR = "fixed_params"
# A regra da nota do estudo: nota de outra regra não se compara com a deste
OBJECTIVE = "geometric_mean"
# A configuração que muda a nota de um candidato, com o nome que a mensagem de divergência usa
CONFIG_LABELS = {
    "seed_start": "primeira semente",
    "futures": "futuros",
    "years": "anos",
    "impact": "impacto",
    "cash": "caixa inicial",
    "contribution": "aporte mensal",
    "batch_size": "tamanho do lote",
    "temperature": "temperatura",
    "exclude_rules": "regras excluídas",
    "objective": "nota",
}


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
    temperature: float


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
    Um candidato avaliado: os parâmetros, a razão em cada semente, a média geométrica (a
    nota da busca) e a mediana (informativa). Um repetido traz o resultado do candidato
    `repeated_of`, que já tinha esses mesmos parâmetros.
    """

    number: int
    params: dict[str, StrategyParamValue]
    ratios: list[Decimal]
    geometric_mean_ratio: float
    median_ratio: float
    repeated_of: int | None = None


@dataclass(frozen=True)
class Repeat:
    """Um candidato sorteado com os parâmetros de outro: a chave dele e a tentativa do Optuna que fica sem rodar."""

    trial: optuna.Trial
    params: dict[str, StrategyParamValue]
    key: str


@dataclass
class Saved:
    """O que o estudo salvo devolve à execução: as tentativas, os avaliados por chave, as listas do primeiro pregão e os recusados."""

    trials: list[Attempt] = field(default_factory=list)
    evaluated: dict[str, Attempt] = field(default_factory=dict)
    first_lists: dict[str, list[str]] = field(default_factory=dict)
    refused: int = 0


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
    parser.add_argument(
        "--trials",
        type=int,
        default=DEFAULT_TRIALS,
        help="total de candidatos avaliados no estudo salvo; a execução joga os que faltam",
    )
    parser.add_argument(
        "--batch-size",
        type=int,
        default=MAX_ROUND_PARTICIPANTS,
        help="candidatos por lote (cabem até 11 ao lado do 100%% CDI)",
    )
    parser.add_argument("--futures", type=int, default=DEFAULT_FUTURES)
    parser.add_argument("--seed-start", type=int, default=DEFAULT_SEED_START)
    parser.add_argument("--years", type=int, default=DEFAULT_YEARS)
    parser.add_argument("--impact", choices=sorted(IMPACTS), default="off")
    parser.add_argument(
        "--temperature",
        type=float,
        default=future.ROUND_TEMPERATURE,
        help="o humor do gerador de futuros, de 0 a 3 (padrão 1)",
    )
    parser.add_argument("--cash", type=Decimal, default=STARTING_CASH)
    parser.add_argument("--contribution", type=Decimal, default=MONTHLY_CONTRIBUTION)
    parser.add_argument("--processes", type=int, default=DEFAULT_PROCESSES)
    parser.add_argument(
        "--search-seed",
        type=int,
        default=DEFAULT_SEARCH_SEED,
        help="semente do sorteio dos candidatos (os futuros têm a deles)",
    )
    parser.add_argument(
        "--exclude-rules",
        nargs="+",
        choices=SEARCHED_RULES,
        default=[],
        metavar="REGRA",
        help=f"regras de ação fora da busca ({', '.join(SEARCHED_RULES)})",
    )
    parser.add_argument("--database", choices=DATABASE_CHOICES, default="test")
    parser.add_argument("--out-dir", type=Path, default=OUT_DIR)
    parser.add_argument(
        "--fresh",
        action="store_true",
        help="apaga o estudo salvo da estratégia e recomeça a busca",
    )
    parser.add_argument(
        "--recalibrate",
        action="store_true",
        help="como --fresh, mas o novo estudo começa pelos presets do catálogo e pelo melhor do relatório salvo",
    )
    args = parser.parse_args(argv)
    if set(args.exclude_rules) >= set(SEARCHED_RULES):
        parser.error(
            "excluir todas as regras de ação deixa a busca sem regra para sortear"
        )
    return args


def excluded_rules(args: argparse.Namespace) -> frozenset[AssetRule]:
    """As regras de ação que a busca não sorteia."""
    return frozenset(AssetRule(value) for value in args.exclude_rules)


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


def skip_without_rule(
    strategies: list[type[BaseStrategy]],
) -> list[type[BaseStrategy]]:
    """Com regras excluídas, só as estratégias que sorteiam uma regra de ação entram; as outras saem dizendo por quê."""
    kept: list[type[BaseStrategy]] = []
    for strategy in strategies:
        if draws_asset_rule(strategy):
            kept.append(strategy)
        else:
            print(
                f"{strategy.key.value}: fora da busca, não escolhe ações por regra "
                "e não tem regra para excluir.",
                flush=True,
            )
    if not kept:
        sys.exit("Nenhuma estratégia pedida escolhe ações por regra.")
    return kept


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
        temperature=task.temperature,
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
            temperature=args.temperature,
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
    excluded: frozenset[AssetRule] = frozenset(),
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
        params = sample_params(strategy, trial, ceilings, excluded)
        if strategy.validate(params, known):
            trial.set_user_attr(REFUSED_KEY, True)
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
        "geometric_mean_ratio": round(trial.geometric_mean_ratio, 6),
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
    """O melhor candidato avaliado pela média geométrica: o repetido só copia a nota de outro."""
    return max(
        (trial for trial in trials if trial.repeated_of is None),
        key=lambda trial: trial.geometric_mean_ratio,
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
            "temperature": args.temperature,
            "exclude_rules": sorted(args.exclude_rules),
            "objective": OBJECTIVE,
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


def new_sampler(search_seed: int) -> optuna.samplers.TPESampler:
    """O sorteio TPE de semente fixa; o candidato já pedido e sem nota conta como resultado ruim provisório para os seguintes do lote."""
    return optuna.samplers.TPESampler(seed=search_seed, constant_liar=True)


def search_config(args: argparse.Namespace) -> dict[str, str | int | float]:
    """A configuração que muda a nota de um candidato: as notas de um estudo só se comparam dentro dela."""
    return {
        "seed_start": args.seed_start,
        "futures": args.futures,
        "years": args.years,
        "impact": args.impact,
        "cash": str(args.cash),
        "contribution": str(args.contribution),
        "batch_size": args.batch_size,
        "temperature": args.temperature,
        "exclude_rules": ",".join(sorted(args.exclude_rules)),
        "objective": OBJECTIVE,
    }


def search_ceilings(args: argparse.Namespace) -> dict[str, int]:
    """Os tetos próprios da busca: o caixa mínimo do rebalanceamento só vai até o caixa da rodada."""
    return {CASH_THRESHOLD_KEY: int(args.cash)}


def saved_best_params(path: Path) -> dict[str, StrategyParamValue] | None:
    """Os parâmetros do melhor do relatório salvo; sem relatório legível, nada."""
    if not path.exists():
        return None
    try:
        report = json.loads(path.read_text(encoding="utf-8"))
        return cast(dict[str, StrategyParamValue], report["best"]["params"])
    except (ValueError, KeyError, TypeError):
        return None


def enqueue_starting_points(
    study: optuna.Study, strategy: type[BaseStrategy], args: argparse.Namespace
) -> None:
    """
    Enfileira no estudo novo os candidatos de partida: os presets do catálogo da
    estratégia e o melhor do relatório salvo. O Optuna os entrega antes de qualquer
    sorteio, na ordem em que entram. Fora do espaço de busca de hoje, o candidato é
    pulado dizendo por quê; o que repete um já enfileirado entra uma vez.
    """
    key = strategy.key.value
    sources = [
        (f"preset {preset.key}", preset.params) for preset in presets_of(strategy.key)
    ]
    best = saved_best_params(args.out_dir / f"{key}.json")
    if best is not None:
        sources.append(("melhor do relatório salvo", best))
    ceilings = search_ceilings(args)
    queued: dict[str, str] = {}
    for label, params in sources:
        try:
            values, sampled = fit_to_space(
                strategy, params, ceilings, excluded_rules(args)
            )
        except OutsideSpaceError as error:
            print(
                f"{key} recalibração: {label} pulado, fora do espaço de busca: {error}.",
                flush=True,
            )
            continue
        sampled_key = params_key(sampled)
        if sampled_key in queued:
            print(
                f"{key} recalibração: {label} repete {queued[sampled_key]} e entra uma vez.",
                flush=True,
            )
            continue
        queued[sampled_key] = label
        study.enqueue_trial(values)
    print(
        f"{key} recalibração: {len(queued)} candidatos enfileirados "
        f"({', '.join(queued.values()) or 'nenhum'}).",
        flush=True,
    )


def open_study(
    strategy: type[BaseStrategy],
    args: argparse.Namespace,
    storage: optuna.storages.RDBStorage,
) -> optuna.Study:
    """O estudo salvo da estratégia (ou um novo); recusa a execução cuja configuração diverge da do estudo."""
    name = strategy.key.value
    if (args.fresh or args.recalibrate) and any(
        saved.study_name == name for saved in optuna.get_all_study_summaries(storage)
    ):
        optuna.delete_study(study_name=name, storage=storage)
    study = optuna.create_study(
        study_name=name,
        storage=storage,
        direction="maximize",
        sampler=new_sampler(args.search_seed),
        load_if_exists=True,
    )
    config = search_config(args)
    saved = study.user_attrs.get(CONFIG_KEY)
    if saved is None:
        study.set_user_attr(CONFIG_KEY, config)
        if args.recalibrate:
            enqueue_starting_points(study, strategy, args)
        return study
    diverged = [
        f"{label}: salvo {saved.get(key, '')}, pedido {config[key]}"
        for key, label in CONFIG_LABELS.items()
        if saved.get(key, "") != config[key]
    ]
    if diverged:
        sys.exit(
            f"{strategy.name}: o estudo salvo em {args.out_dir / STUDY_FILE} foi feito com "
            f"outra configuração ({'; '.join(diverged)}). Use a mesma configuração, "
            "`--fresh` para recomeçar ou `--recalibrate` para medir de novo partindo do salvo."
        )
    return study


def attempt_attr(attempt: Attempt) -> dict[str, object]:
    """A tentativa como o estudo a guarda: JSON puro, com a razão em texto para não perder casas."""
    return {
        "number": attempt.number,
        "params": json.loads(json.dumps(attempt.params, default=str)),
        "ratios": [str(ratio) for ratio in attempt.ratios],
        "geometric_mean_ratio": attempt.geometric_mean_ratio,
        "median_ratio": attempt.median_ratio,
        "repeated_of": attempt.repeated_of,
    }


def attempt_of(attr: dict[str, object]) -> Attempt:
    return Attempt(
        number=cast(int, attr["number"]),
        params=cast(dict[str, StrategyParamValue], attr["params"]),
        ratios=[Decimal(ratio) for ratio in cast(list[str], attr["ratios"])],
        geometric_mean_ratio=cast(float, attr["geometric_mean_ratio"]),
        median_ratio=cast(float, attr["median_ratio"]),
        repeated_of=cast(int | None, attr["repeated_of"]),
    )


def tell_attempt(study: optuna.Study, trial: optuna.Trial, attempt: Attempt) -> None:
    """Grava a tentativa no estudo junto com a nota: o resultado fechado fica salvo na hora."""
    trial.set_user_attr(ATTEMPT_KEY, attempt_attr(attempt))
    study.tell(trial, attempt.geometric_mean_ratio)


def restore(study: optuna.Study) -> Saved:
    """
    Reconstrói do estudo salvo o que a execução precisa: as tentativas na ordem em que
    foram gravadas, os candidatos avaliados por chave (a deduplicação), as listas do
    primeiro pregão e a contagem de recusados. O lote que estava em jogo quando a execução
    parou (pedido e sem resposta) vira tentativa falha: não conta no orçamento nem entra na
    nota dos sorteios seguintes. O candidato de partida da recalibração que estava nele
    volta para a fila, e é o primeiro a sair no sorteio seguinte.
    """
    saved = Saved(first_lists=dict(study.user_attrs.get(FIRST_LISTS_KEY, {})))
    for trial in study.get_trials(deepcopy=False):
        if trial.state == optuna.trial.TrialState.RUNNING:
            study.tell(trial.number, state=optuna.trial.TrialState.FAIL)
            if starting_point := trial.system_attrs.get(QUEUED_PARAMS_ATTR):
                study.enqueue_trial(starting_point)
        elif trial.state == optuna.trial.TrialState.COMPLETE:
            saved.trials.append(attempt_of(trial.user_attrs[ATTEMPT_KEY]))
        elif trial.user_attrs.get(REFUSED_KEY):
            saved.refused += 1
    saved.trials.sort(key=lambda attempt: attempt.number)
    saved.evaluated = {
        params_key(attempt.params): attempt
        for attempt in saved.trials
        if attempt.repeated_of is None
    }
    return saved


def optimize(
    pool: ProcessPoolExecutor,
    strategy: type[BaseStrategy],
    args: argparse.Namespace,
    known: set[str],
) -> tuple[Attempt, float]:
    """Busca a estratégia lote a lote até o total pedido, regravando o JSON a cada um; devolve o melhor candidato do estudo e o tempo desta execução."""
    args.out_dir.mkdir(parents=True, exist_ok=True)
    storage = optuna.storages.RDBStorage(
        f"sqlite:///{(args.out_dir / STUDY_FILE).as_posix()}"
    )
    try:
        return search(pool, strategy, args, known, storage)
    finally:
        storage.engine.dispose()


def by_geometric_mean(attempt: Attempt) -> float:
    return attempt.geometric_mean_ratio


def describe(attempt: Attempt) -> str:
    """As duas notas de um candidato: a média geométrica (a da busca) e a mediana."""
    return f"{attempt.geometric_mean_ratio:.4f} (mediana {attempt.median_ratio:.4f})"


def search(
    pool: ProcessPoolExecutor,
    strategy: type[BaseStrategy],
    args: argparse.Namespace,
    known: set[str],
    storage: optuna.storages.RDBStorage,
) -> tuple[Attempt, float]:
    study = open_study(strategy, args, storage)
    saved = restore(study)
    trials, evaluated, first_lists = saved.trials, saved.evaluated, saved.first_lists
    refused = saved.refused
    path = args.out_dir / f"{strategy.key.value}.json"
    remaining = max(args.trials - len(evaluated), 0)
    batch_count = -(-remaining // args.batch_size)
    ceilings = search_ceilings(args)
    previous_elapsed = float(study.user_attrs.get(ELAPSED_KEY, 0.0))
    exhausted = False
    if trials:
        print(
            f"{strategy.key.value} retomada: {len(evaluated)} candidatos já avaliados "
            f"no estudo salvo, faltam {remaining} dos {args.trials} pedidos.",
            flush=True,
        )
    started = time.monotonic()
    for batch_index in range(batch_count):
        lot_started = time.monotonic()
        # As vagas do orçamento são de candidatos novos: o repetido não gasta nenhuma
        size = min(args.batch_size, args.trials - len(evaluated))
        asked = ask_batch(
            study, strategy, size, known, evaluated, ceilings, excluded_rules(args)
        )
        refused += asked.refused
        exhausted = asked.exhausted
        played: list[Attempt] = []
        if asked.batch:
            ratios, lists = evaluate(
                pool, strategy, [params for _, params in asked.batch], args
            )
            first_lists.update(lists)
            study.set_user_attr(FIRST_LISTS_KEY, first_lists)
            for (trial, params), trial_ratios in zip(asked.batch, ratios, strict=True):
                attempt = Attempt(
                    len(trials),
                    params,
                    trial_ratios,
                    monte_carlo.geometric_mean_ratio_of(trial_ratios),
                    monte_carlo.median_ratio_of(trial_ratios),
                )
                tell_attempt(study, trial, attempt)
                played.append(attempt)
                trials.append(attempt)
                evaluated[params_key(params)] = attempt
        for repeat in asked.repeats:
            original = evaluated[repeat.key]
            copy = Attempt(
                len(trials),
                repeat.params,
                original.ratios,
                original.geometric_mean_ratio,
                original.median_ratio,
                repeated_of=original.number,
            )
            tell_attempt(study, repeat.trial, copy)
            trials.append(copy)
        total_elapsed = previous_elapsed + time.monotonic() - started
        study.set_user_attr(ELAPSED_KEY, total_elapsed)
        write_report(
            path, strategy, args, trials, refused, exhausted, first_lists, total_elapsed
        )
        in_batch = (
            f"melhor do lote {describe(max(played, key=by_geometric_mean))}, "
            if played
            else ""
        )
        print(
            f"{strategy.key.value} lote {batch_index + 1}/{batch_count}: "
            f"{in_batch}melhor até aqui {describe(best_of(trials))} "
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
    if not MIN_TEMPERATURE <= args.temperature <= MAX_TEMPERATURE:
        sys.exit(f"A temperatura vai de {MIN_TEMPERATURE:g} a {MAX_TEMPERATURE:g}.")
    check_seeds(args)
    strategies = pick_strategies(args.strategies)
    if args.exclude_rules:
        strategies = skip_without_rule(strategies)
    select_database(args.database)
    logging.disable(logging.CRITICAL)
    optuna.logging.set_verbosity(optuna.logging.WARNING)
    warnings.filterwarnings("ignore", category=optuna.exceptions.ExperimentalWarning)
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

    print(
        "\nResumo (média geométrica da razão contra o 100% CDI nos futuros de treino, "
        "com a mediana ao lado):"
    )
    for key, best, elapsed in summary:
        print(f"  {key}: {describe(best)} em {elapsed:.0f} s")
    print(f"Tempo total: {time.monotonic() - started:.0f} s.")


if __name__ == "__main__":
    main(sys.argv[1:])
