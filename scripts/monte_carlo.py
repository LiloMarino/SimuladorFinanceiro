"""
Roda uma rodada de muitos futuros sem tela e sem salvar: as mesmas estratégias, uma
partida por futuro sorteado, cada uma ao lado do 100% CDI.

Uso: `pnpm monte-carlo participantes.json --seed-start 1 --count 20 --years 5`.

O arquivo de entrada é uma lista JSON de participantes, cada um com `strategy_key`,
`params` (opcional) e `nickname` (opcional). Sem limite de participantes: acima de 11 eles
se dividem em grupos de 11, e cada grupo joga o mesmo futuro numa partida própria, com o
seu 100% CDI. Os futuros se repartem entre processos, como na rodada da tela. `--impact`
escolhe o impacto dos preços (`off` ou `realistic`), e `--temperature` (0 a 3, padrão 1) o
humor do gerador de futuros: abaixo de 1 escolhe mais trechos calmos do passado, acima de 1
mais agitados.

`--expansions` liga Governo & Política e Gestoras em cada futuro (o futuro tem 5 anos ou
mais), o que libera as estratégias Cotas de fundos e Empresas estatais. Cada grupo ganha
três gestores bots, que fundam gestoras com um preset do catálogo e ficam fora do
resultado; por isso o grupo tem até 8 participantes, e acima disso eles se dividem em grupos de 8.

Como grava partidas de rascunho, o padrão é o banco de teste
(`POSTGRES_TEST_DATABASE_URL` do `.env`); `--database current` usa o que o ambiente aponta.

A saída é um JSON com a temperatura usada, o patrimônio final e a razão contra o 100% CDI de cada participante
em cada futuro, e, por participante, a razão mediana e em quantos dos futuros ele passou
o CDI. A mesma semente com a mesma configuração dá o mesmo resultado.
"""

import argparse
import json
import logging
import sys
import threading
import time
from decimal import Decimal
from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict

from backend import config
from backend.config.env_settings import ENV_PATH
from backend.core.dto.backtest import BacktestParticipantDTO
from backend.core.enum import BacktestPriceImpact
from backend.core.runtime.realtime_broker_manager import RealtimeBrokerManager
from backend.core.runtime.silent_broker import SilentBroker
from backend.features.backtest import monte_carlo
from backend.features.import_data import future

DATABASE_CHOICES = ("test", "current")
IMPACTS = {
    "off": BacktestPriceImpact.OFF,
    "realistic": BacktestPriceImpact.REALISTIC,
}
STARTING_CASH = Decimal(100_000)
MONTHLY_CONTRIBUTION = Decimal(2_000)


class ScratchDatabaseSettings(BaseSettings):
    url: str = Field(default="", alias="POSTGRES_TEST_DATABASE_URL")

    model_config = SettingsConfigDict(env_file=ENV_PATH, extra="ignore")


def parse_args(argv: list[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=(__doc__ or "").split("\n\n")[0])
    parser.add_argument("participants", type=Path, help="JSON com os participantes")
    parser.add_argument("--seed-start", type=int, default=1)
    parser.add_argument("--count", type=int, default=20)
    parser.add_argument("--years", type=int, default=5)
    parser.add_argument("--impact", choices=sorted(IMPACTS), default="off")
    parser.add_argument(
        "--temperature",
        type=float,
        default=future.ROUND_TEMPERATURE,
        help="o humor do gerador de futuros, de 0 a 3 (padrão 1)",
    )
    parser.add_argument(
        "--expansions",
        action="store_true",
        help="liga Governo & Política e Gestoras nos futuros (5 anos ou mais; grupos de até 8)",
    )
    parser.add_argument("--cash", type=Decimal, default=STARTING_CASH)
    parser.add_argument("--contribution", type=Decimal, default=MONTHLY_CONTRIBUTION)
    parser.add_argument("--database", choices=DATABASE_CHOICES, default="test")
    parser.add_argument(
        "--out", type=Path, help="arquivo da saída; sem ele, vai ao stdout"
    )
    return parser.parse_args(argv)


def select_database(choice: str) -> None:
    """Define o banco antes do primeiro uso: a engine nasce na primeira consulta."""
    if choice == "current":
        return
    url = ScratchDatabaseSettings().url
    if not url:
        sys.exit(
            "POSTGRES_TEST_DATABASE_URL não está no .env (ou use --database current)."
        )
    config.env.postgres_url = url


def read_participants(path: Path) -> list[BacktestParticipantDTO]:
    """Cada item vira um participante; o apelido que faltar sai da posição e a cor, da primeira livre."""
    items = json.loads(path.read_text(encoding="utf-8"))
    return [
        BacktestParticipantDTO(
            nickname=item.get("nickname") or f"P{index + 1}",
            color=item.get("color", ""),
            strategy_key=item["strategy_key"],
            params=item.get("params", {}),
        )
        for index, item in enumerate(items)
    ]


def main(argv: list[str]) -> None:
    args = parse_args(argv)
    sys.stdout.reconfigure(encoding="utf-8")  # pyright: ignore[reportAttributeAccessIssue]
    select_database(args.database)
    logging.disable(logging.WARNING - 1)
    RealtimeBrokerManager.set_broker(SilentBroker())

    participants = read_participants(args.participants)
    plan = monte_carlo.build_plan(
        participants,
        years=args.years,
        seed_start=args.seed_start,
        future_count=args.count,
        price_impact=IMPACTS[args.impact],
        starting_cash=args.cash,
        monthly_contribution=args.contribution,
        temperature=args.temperature,
        expansions=args.expansions,
    )
    started = time.monotonic()
    outcomes = monte_carlo.run(
        plan,
        threading.Event(),
        processes=monte_carlo.round_processes(plan.future_count),
    )
    elapsed = time.monotonic() - started

    report = []
    for group_index, group in enumerate(plan.groups):
        reference = [o.groups[group_index].net_worths[-1] for o in outcomes]
        for seat_index, (participant, _) in enumerate(group[:-1]):
            net_worths = [
                o.groups[group_index].net_worths[seat_index] for o in outcomes
            ]
            ratios = monte_carlo.ratios_of(net_worths, reference)
            report.append(
                {
                    "nickname": participant.nickname,
                    "strategy_key": participant.strategy_key,
                    "wins": sum(1 for ratio in ratios if ratio > 1),
                    "futures": len(ratios),
                    "median_ratio": round(monte_carlo.median_ratio_of(ratios), 6),
                    "per_future": [
                        {
                            "seed": o.seed,
                            "net_worth": str(net_worth),
                            "reference_net_worth": str(cdi),
                            "ratio": round(float(ratio), 6),
                        }
                        for o, net_worth, cdi, ratio in zip(
                            outcomes, net_worths, reference, ratios, strict=True
                        )
                    ],
                }
            )
    text = json.dumps(
        {"temperature": args.temperature, "participants": report},
        ensure_ascii=False,
        indent=2,
    )
    if args.out:
        args.out.write_text(text, encoding="utf-8")
    else:
        print(text)
    print(f"Tempo: {elapsed:.1f} s para {args.count} futuros.", file=sys.stderr)


if __name__ == "__main__":
    main(sys.argv[1:])
