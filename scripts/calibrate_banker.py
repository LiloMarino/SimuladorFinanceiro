"""
Calibração do banqueiro bot (`backend/features/banks/banker.py`): roda variantes da política
no balanço do protótipo do banco, sobre a história, os futuros de ajuste e os de
conferência. A variante se escolhe nos futuros de ajuste e se confirma nos de conferência,
que têm outras sementes. O script só lê o banco.

    python -m scripts.calibrate_banker            # 200 + 200 futuros, cerca de 1 minuto
    python -m scripts.calibrate_banker --runs 30  # rodada rápida

Como ler:

- **ROE**: o lucro de um ano dividido pelo capital do dono dentro do banco. R$ 20 de lucro
  com R$ 100 de capital é ROE de 20%. A meta é de 15% a 25% ao ano em economia normal.
- **Mediana (p10; p90)**: o ano do meio, e entre parênteses o ano ruim (só 10% ficam
  abaixo) e o ótimo (só 10% ficam acima).
- **Recessões**: das recessões que o banco viu começar de pé, quantas ele atravessou sem
  quebrar até um ano depois do fim. A meta é 90% ou mais.
- **Sala**: o dinheiro aportado por todos os jogadores, que dá o tamanho do mercado.
"""

import argparse
import logging
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
from decimal import Decimal
from itertools import repeat

from backend.features.banks import rules
from scripts import bank_prototype as bank
from scripts.calibrate_professions import select_database

YEARS = 10
WORKERS = 6
DEFAULT_ROOM = 400_000
ROOMS = (100_000, 1_600_000)
# Quanto o dono poupa por mês na linha que mede o aporte
OWNER_SAVINGS = 1_000
GROUPS = ("historia", "ajuste", "conferencia")

CHOSEN = "equilibrado"
VARIANTS: dict[str, rules.BankerRules] = {
    CHOSEN: rules.BANKER,
    "cauteloso": rules.CAUTIOUS_BANKER,
    "ousado": rules.BOLD_BANKER,
    "reserva de 35%": replace(rules.BANKER, cash_reserve=Decimal("0.35")),
    "reserva de 50%": replace(rules.BANKER, cash_reserve=Decimal("0.5")),
    "Basileia 13%": replace(
        rules.BANKER,
        target_basel=Decimal("0.13"),
        contribute_below=Decimal("0.115"),
    ),
    "Basileia 17%": replace(rules.BANKER, target_basel=Decimal("0.17")),
    "só notas médias": replace(rules.BANKER, safe_grades=rules.BANKER.normal_grades),
    "só notas boas": replace(rules.BANKER, normal_grades=rules.BANKER.safe_grades),
    "taxa parada": replace(rules.BANKER, rate_step=Decimal(0)),
}


def start_worker(database: str) -> None:
    logging.disable(logging.WARNING)
    select_database(database)


def run(
    banker_rules: rules.BankerRules,
    room: int,
    owner_savings: int,
    scenarios: list[bank.Scenario],
) -> dict[str, dict[str, object]]:
    """Uma variante numa sala de `room`, resumida por conjunto de cenários."""
    tuning = replace(bank.Tuning(), room_contributed=room, owner_savings=owner_savings)
    book = bank.Book.of(tuning)
    policy = bank.banker_policy(banker_rules)
    outcomes = [bank.simulate(s, policy, tuning, book) for s in scenarios]
    summary: dict[str, dict[str, object]] = {}
    for group in (*GROUPS, "estresse"):
        chosen = [
            (s, o) for s, o in zip(scenarios, outcomes, strict=True) if s.group == group
        ]
        seen, survived = 0, 0
        for scenario, outcome in chosen:
            for first, last in recessions(tuning, scenario):
                broke = outcome.broke_month
                if broke is not None and broke < 12 * first:
                    continue
                seen += 1
                survived += broke is None or broke >= 12 * (last + 2)
        measured = bank.measure([s for s, _ in chosen], [o for _, o in chosen], YEARS)
        summary[group] = {
            "measure": measured,
            "recessions": (survived, seen),
            "contributed": sum(o.contributed > 0 for _, o in chosen),
        }
    return summary


def recessions(tuning: bank.Tuning, scenario: bank.Scenario) -> list[tuple[int, int]]:
    """Os trechos de anos seguidos em recessão: o primeiro e o último ano de cada um."""
    found: list[tuple[int, int]] = []
    for year in range(len(scenario) // 12):
        if bank.climate_of(tuning, scenario, 12 * year) != "recessao":
            continue
        if found and found[-1][1] == year - 1:
            found[-1] = (found[-1][0], year)
        else:
            found.append((year, year))
    return found


def spread(values: list[float] | None) -> str:
    if not values:
        return "-"
    median, low, high = (bank.percent(value) for value in values)
    return f"{median} ({low}; {high})"


def line(label: str, cell: dict[str, object]) -> str:
    measured = cell["measure"]
    assert isinstance(measured, dict)
    survived, seen = cell["recessions"]  # pyright: ignore[reportGeneralTypeIssues]
    share = f" ({100 * survived / seen:.0f}%)" if seen else ""
    return (
        f"  {label:<24} {spread(measured['roe_by_climate']['normal']):<18} "
        f"{spread(measured['roe']):<18} {f'{survived} de {seen}{share}':<18} "
        f"{measured['broke']:>3} de {measured['scenarios']}"
    )


def header(title: str) -> None:
    print(f"\n{title}")
    print(
        f"  {'':<24} {'ROE em ano normal':<18} {'ROE em todo ano':<18} "
        f"{'recessões':<18} quebrou"
    )


def main(argv: list[str]) -> None:
    parser = argparse.ArgumentParser(description=(__doc__ or "").split("\n\n")[0])
    parser.add_argument(
        "--runs",
        type=int,
        default=200,
        help="futuros de ajuste e, à parte, de conferência",
    )
    parser.add_argument("--database", choices=("test", "current"), default="test")
    args = parser.parse_args(argv)
    sys.stdout.reconfigure(encoding="utf-8")  # pyright: ignore[reportAttributeAccessIssue]
    started = time.monotonic()
    start_worker(args.database)

    with ProcessPoolExecutor(
        max_workers=WORKERS, initializer=start_worker, initargs=(args.database,)
    ) as pool:
        futures = [
            pool.map(
                bank.future_scenario,
                range(first + 1, first + args.runs + 1),
                repeat(group),
                chunksize=10,
            )
            for first, group in ((0, "ajuste"), (bank.CHECK_SEED_OFFSET, "conferencia"))
        ]
        scenarios = [
            *bank.history_scenarios(),
            *(scenario for group in futures for scenario in group),
            bank.stress_scenario(),
        ]
        jobs = {
            (name, DEFAULT_ROOM, 0): banker_rules
            for name, banker_rules in VARIANTS.items()
        }
        jobs |= {(CHOSEN, room, 0): rules.BANKER for room in ROOMS}
        jobs[(CHOSEN, DEFAULT_ROOM, OWNER_SAVINGS)] = rules.BANKER
        pending = {
            key: pool.submit(run, banker_rules, key[1], key[2], scenarios)
            for key, banker_rules in jobs.items()
        }
        results = {key: future.result() for key, future in pending.items()}

    for group in GROUPS:
        sample = results[(CHOSEN, DEFAULT_ROOM, 0)][group]["measure"]
        assert isinstance(sample, dict)
        header(
            f"{bank.GROUP_LABELS[group]}: {sample['scenarios']} cenários de "
            f"{YEARS} anos, sala de R$ {DEFAULT_ROOM // 1000} mil"
        )
        for name in VARIANTS:
            print(line(name, results[(name, DEFAULT_ROOM, 0)][group]))

    print("\nO equilibrado em outras salas e com o dono poupando")
    for key, label in (
        *(((CHOSEN, room, 0), f"sala de R$ {room // 1000} mil") for room in ROOMS),
        (
            (CHOSEN, DEFAULT_ROOM, OWNER_SAVINGS),
            f"dono poupa R$ {OWNER_SAVINGS}/mês",
        ),
    ):
        header(label)
        for group in GROUPS:
            print(line(bank.GROUP_LABELS[group], results[key][group]))
        aided = results[key]["conferencia"]["contributed"]
        if key[2]:
            print(f"  o dono aportou em {aided} futuros de conferência")

    stress = results[(CHOSEN, DEFAULT_ROOM, 0)]["estresse"]["measure"]
    assert isinstance(stress, dict)
    print(f"\nEstresse (recessão forte no 2º ano): quebrou {stress['broke']} de 1")
    print(f"\n{len(scenarios)} cenários em {time.monotonic() - started:.0f} s")


if __name__ == "__main__":
    main(sys.argv[1:])
