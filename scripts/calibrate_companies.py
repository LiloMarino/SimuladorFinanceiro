"""
Calibração da conta da empresa (`backend/features/companies/`): uma empresa de jogador por
setor, com o capital mínimo e uma fábrica, toca 10 anos em futuros da economia. A regra se
ajusta nos futuros de ajuste e se confere nos de conferência, que têm outras sementes.

    python -m scripts.calibrate_companies                 # 200 + 200 futuros do gerador
    python -m scripts.calibrate_companies --runs 30       # rodada rápida
    python -m scripts.calibrate_companies --economia sintetica   # sem banco de dados

Os futuros do gerador são os do banco (`scripts/bank_prototype.py`), com o dólar do jogo, e
leem a história do banco de dados. A economia sintética é um ciclo simples
sorteado, sem banco: serve para mexer nos números rápido, e a conferência vale no gerador.

Como ler:

- **Retorno**: o lucro de um ano sobre o patrimônio da empresa no começo dele. R$ 10 mil de
  lucro com R$ 50 mil de patrimônio é 20%. A meta da empresa cuidadosa é de 15% a 25% ao
  ano em economia normal, e prejuízo no ano de recessão do setor.
- **Mediana (p10; p90)**: o ano do meio, o ruim (só 10% abaixo) e o ótimo (só 10% acima).
- **Recessão do setor**: o ano em que a procura média fica em 85% da normal ou menos; na
  exportadora, o ano em que o dólar real (descontado o IPCA) fica 15% abaixo da data-base.
- **Planos fixos**: em quantos futuros cada plano fixo termina com mais dinheiro do dono
  (patrimônio e retiradas) que o cuidadoso. A meta é menos da metade.
- **Contrato**: o que a indústria e o varejo ganham juntos com um contrato entre eles, sobre
  a margem do fornecedor nas mesmas unidades (o preço do fornecedor do computador menos o
  custo da indústria com a fábrica cheia). A meta é até 1.
"""

from __future__ import annotations

import argparse
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from decimal import Decimal
from itertools import repeat

from backend.core import repository
from backend.core.enum import IndicatorSeries
from backend.features.economy import growth
from scripts import bank_prototype as bank
from scripts.calibrate_banker import start_worker
from scripts.company_prototype import (
    CHECK_SEED_OFFSET,
    GROUPS,
    MONTHS,
    Future,
    report,
    run_future,
    synthetic_future,
)

WORKERS = 6


def start(economy: str, database: str) -> None:
    """Prepara o processo: o gerador lê a história do banco de dados escolhido."""
    if economy == "gerador":
        start_worker(database)


def generated_future(seed: int, group: str) -> Future:
    """O futuro do gerador do jogo, o mesmo dos bancos, com o dólar do jogo: a última PTAX
    guardada andando pela diferença entre o IPCA e a inflação dos EUA."""
    scenario = bank.future_scenario(seed, group)
    history = repository.economic.get_history(IndicatorSeries.PTAX, stored=True)
    dollar = Decimal(str(history.values[history.dates[-1]]))
    dollars: list[float] = []
    for ipca in scenario.ipca.tolist()[:MONTHS]:
        dollars.append(float(dollar))
        dollar = growth.step_dollar(dollar, Decimal(str(ipca)))
    return Future(
        scenario.name,
        group,
        scenario.selic.tolist()[:MONTHS],
        scenario.ipca.tolist()[:MONTHS],
        scenario.gdp.tolist()[:MONTHS],
        scenario.unemployment.tolist()[:MONTHS],
        dollars,
    )


def main(argv: list[str]) -> None:
    parser = argparse.ArgumentParser(description=(__doc__ or "").split("\n\n")[0])
    parser.add_argument("--runs", type=int, default=200, help="futuros de cada grupo")
    parser.add_argument(
        "--economia", choices=("gerador", "sintetica"), default="gerador"
    )
    parser.add_argument("--database", choices=("test", "current"), default="test")
    args = parser.parse_args(argv)
    sys.stdout.reconfigure(encoding="utf-8")  # pyright: ignore[reportAttributeAccessIssue]
    started = time.monotonic()
    make = synthetic_future if args.economia == "sintetica" else generated_future
    start(args.economia, args.database)
    with ProcessPoolExecutor(
        max_workers=WORKERS, initializer=start, initargs=(args.economia, args.database)
    ) as pool:
        futures = [
            future
            for first, group in ((0, "ajuste"), (CHECK_SEED_OFFSET, "conferencia"))
            for future in pool.map(
                make, range(first + 1, first + args.runs + 1), repeat(group)
            )
        ]
        results = list(pool.map(run_future, futures, chunksize=4))
    for group in GROUPS:
        report(results, group)
    print(f"\n{len(futures)} futuros em {time.monotonic() - started:.0f} s")


if __name__ == "__main__":
    main(sys.argv[1:])
