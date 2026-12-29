"""
Mede o dia do motor numa partida longa, sem dormir e sem Socket.IO: o antes e o depois
reproduzível de uma mudança de desempenho.

Uso: `pnpm profile:match --days 1000 --bots 5`. O script grava uma partida de rascunho,
roda os dias e a apaga ao fim. Com `--source <nome ou id>`, o rascunho copia as regras, os
jogadores e as estratégias de uma partida salva, que não é tocada. Sem ele, o rascunho é
uma partida clássica com `--bots` bots de estratégias diferentes. Como grava no banco,
o padrão é o banco de teste (`POSTGRES_TEST_DATABASE_URL` do `.env`); `--database current`
usa o que o ambiente aponta.

A saída tem a mediana e o p95 (o tempo que 95% dos dias não passam) de cada etapa nos
primeiros e nos últimos dias, e a razão entre as duas: perto de 1,0 o dia não cresce com
a partida. `--profile` grava o perfil do yappi em `profiles/`; nele as proporções valem e
os milissegundos não, porque ele mesmo custa tempo.

Com `--seed`, a partida de rascunho nasce com essa semente e duas rodadas do mesmo código
saem iguais. Ao fim o script imprime o patrimônio de cada participante e uma impressão
digital (hash) das ordens de cada pregão, que se comparam entre o código antes e depois de
uma mudança: o resultado do motor é o mesmo quando as duas linhas batem. `--order-hashes`
lista o hash de cada pregão, para achar o primeiro em que duas rodadas divergem.

Sem `--layout-subscribers`, ninguém assina evento e o dia não monta tela nenhuma. Com
`--layout-subscribers N`, os N primeiros bots assinam o que o app assina em toda página
(uma partida clássica, sem tela aberta além do layout), e o dia monta o que o servidor
monta para eles. O script informa as chamadas a `get_portfolio` por pregão e o tempo delas.
"""

import argparse
import hashlib
import logging
import statistics
import sys
import threading
import time
from collections import defaultdict
from collections.abc import Callable, Generator, Sequence
from contextlib import contextmanager
from dataclasses import dataclass, field
from datetime import UTC, date, datetime, timedelta
from decimal import Decimal
from typing import Literal
from uuid import uuid4

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict

from backend import config
from backend.config.env_settings import ENV_PATH
from backend.core import repository
from backend.core.dto.backtest import BacktestConfigDTO, BacktestParticipantDTO
from backend.core.dto.events.equity import EquityEventDTO
from backend.core.dto.player import BotSeatDTO, PlayerDTO, RoomPlayerDTO
from backend.core.dto.portfolio import PortfolioDTO
from backend.core.dto.simulation import SimulationDTO, SimulationSettingsDTO
from backend.core.enum import BacktestPriceImpact, PlayerKind, Profession
from backend.core.metrics import ENGINE_DAY, metrics
from backend.core.player_colors import PLAYER_COLORS
from backend.core.profiling import engine_day, profiler
from backend.core.runtime.event_manager import EventManager
from backend.core.runtime.realtime_broker_manager import RealtimeBrokerManager
from backend.core.runtime.silent_broker import SilentBroker
from backend.core.runtime.simulation_manager import SimulationManager
from backend.core.runtime.user_manager import UserManager
from backend.features.backtest import config as backtest_config
from backend.features.backtest import service as backtest_service
from backend.features.simulation.simulation import Simulation
from backend.features.simulation.simulation_engine import SimulationEngine
from backend.features.simulation.simulation_loop import SimulationLoopController
from backend.features.strategy.registry import STRATEGIES
from backend.features.strategy.state import derive_state
from backend.features.variable_income.entities.order import (
    LimitOrder,
    MarketOrder,
    Order,
    StopOrder,
)
from backend.features.variable_income.matching_engine import MatchingEngine
from backend.types import ClientID, Event

DATABASE_CHOICES = ("test", "current")
SCRATCH_PREFIX = "perfil-"
DEFAULT_DAYS = 1000
DEFAULT_BOTS = 5
DEFAULT_YEARS = 10
# Dias das pontas da comparação (primeiros e últimos) e intervalo da curva de crescimento
DEFAULT_WINDOW = 50
DEFAULT_CHECKPOINT = 100
STARTING_CASH = Decimal(100_000)
MONTHLY_CONTRIBUTION = Decimal(2_000)
# Dias corridos por pregão, com folga: 1.000 pregões cabem em 1.000 * 7/5 dias
CALENDAR_PER_TRADING_DAY = 1.45
# Os eventos que o app assina em toda página de uma partida clássica: o topo, o menu, os
# avisos globais e o noticiário. Espelha os `useRealtime` do layout do front
LAYOUT_EVENTS = frozenset(
    {
        "achievement_unlocked",
        "attached_exit_dropped",
        "auto_redeem",
        "backtest_ended",
        "backtest_started",
        "bank_claim_paid",
        "cash_update",
        "comanager_update",
        "corporate_actions",
        "credit_installment_paid",
        "credit_loan_paid_off",
        "credit_monthly_summary",
        "credit_rating_changed",
        "debenture_claim_paid",
        "debenture_default",
        "derivative_call",
        "derivative_closed",
        "goal_progress_update",
        "held_tickers_update",
        "life_status_update",
        "margin_call",
        "news_published",
        "order_canceled",
        "order_executed",
        "order_partial_executed",
        "pending_update",
        "player_activity",
        "player_bot",
        "player_color",
        "player_exit",
        "player_join",
        "player_profession",
        "player_removed",
        "player_role",
        "player_team",
        "preset_applied_update",
        "role_update",
        "simulation_ended",
        "simulation_settings_update",
        "simulation_started",
        "simulation_update",
        "speed_update",
        "strategy_log_update",
        "strategy_orders",
        "strategy_update",
        "summary_delivered",
        "tunnel_status_update",
    }
)


class ScratchDatabaseSettings(BaseSettings):
    url: str = Field(default="", alias="POSTGRES_TEST_DATABASE_URL")

    model_config = SettingsConfigDict(env_file=ENV_PATH, extra="ignore")


def parse_args(argv: list[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=(__doc__ or "").split("\n\n")[0])
    parser.add_argument("--source", help="nome ou id de uma partida salva para copiar")
    parser.add_argument("--days", type=int, default=DEFAULT_DAYS)
    parser.add_argument("--bots", type=int, default=DEFAULT_BOTS)
    parser.add_argument("--window", type=int, default=DEFAULT_WINDOW)
    parser.add_argument("--checkpoint", type=int, default=DEFAULT_CHECKPOINT)
    parser.add_argument("--database", choices=DATABASE_CHOICES, default="test")
    parser.add_argument("--profile", action="store_true")
    parser.add_argument(
        "--seed",
        type=int,
        help="semente do rascunho; sem ela, sai uma nova a cada rodada",
    )
    parser.add_argument(
        "--backtest",
        action="store_true",
        help="roda um backtest pelo serviço, de `--years` anos, com os `--bots` bots",
    )
    parser.add_argument("--years", type=int, default=DEFAULT_YEARS)
    parser.add_argument(
        "--layout-subscribers",
        type=int,
        default=0,
        help="quantos bots assinam o que o app assina em toda página",
    )
    parser.add_argument(
        "--order-hashes",
        action="store_true",
        help="lista o hash das ordens de cada pregão",
    )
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


def median_ms(values: list[float]) -> float:
    return statistics.median(values) if values else 0.0


def p95_ms(values: list[float]) -> float:
    ordered = sorted(values)
    return ordered[max(0, -(-95 * len(ordered) // 100) - 1)] if ordered else 0.0


@dataclass
class Player:
    """Quem joga o rascunho e a estratégia dele (vazia é o modo manual)."""

    nickname: str
    color: str
    team: int | None = None
    strategy_key: str | None = None
    params: dict = field(default_factory=dict)


@dataclass
class Draft:
    settings: SimulationSettingsDTO
    players: list[Player]


class OrderFingerprint:
    """
    A impressão digital das ordens de cada pregão: as ordens enviadas ao livro e os negócios
    executados, descritos pelo conteúdo (dia, jogador pelo apelido, ticker, lado, quantidade,
    preço). Os ids de ordem e de banco mudam a cada rodada e ficam de fora. O negócio guarda
    o id do jogador e o apelido entra ao montar o hash, com os participantes já conhecidos.
    """

    def __init__(self, nicknames: dict[int, str]) -> None:
        self._nicknames = nicknames
        # Cada linha leva o id do jogador do negócio, ou vazio quando a linha já é completa
        self._lines: dict[date, list[tuple[int | None, str]]] = defaultdict(list)

    def use_nicknames(self, nicknames: dict[int, str]) -> None:
        self._nicknames = nicknames

    def install(self) -> None:
        submit = MatchingEngine.submit
        push_event = EventManager.push_event.__func__
        fingerprint = self

        def watched_submit(engine: MatchingEngine, order: Order) -> None:
            fingerprint.add_order(order)
            submit(engine, order)

        def watched_push(cls: type[EventManager], event: object) -> None:
            if isinstance(event, EquityEventDTO):
                fingerprint.add_trade(event)
            push_event(cls, event)

        MatchingEngine.submit = watched_submit  # pyright: ignore[reportAttributeAccessIssue]
        EventManager.push_event = classmethod(watched_push)  # pyright: ignore[reportAttributeAccessIssue]

    def add_order(self, order: Order) -> None:
        limit = order.price if isinstance(order, LimitOrder | StopOrder) else None
        trigger = order.trigger_price if isinstance(order, StopOrder) else None
        extra = None
        if isinstance(order, MarketOrder):
            extra = (order.budget, order.price_cap)
        self._lines[order.placed_on].append(
            (
                None,
                f"order|{order.to_dto().player_nickname}|{order.ticker}|{order.action.value}"
                f"|{type(order).__name__}|{order.size}|{limit!r}|{trigger!r}|{extra!r}",
            )
        )

    def add_trade(self, event: EquityEventDTO) -> None:
        self._lines[event.event_date].append(
            (
                event.player_id,
                f"{event.ticker}|{event.event_type.value}"
                f"|{event.quantity}|{event.price}|{event.impact_factor}",
            )
        )

    def _line(self, player_id: int | None, text: str) -> str:
        if player_id is None:
            return text
        return f"trade|{self._nicknames.get(player_id, 'outro')}|{text}"

    def by_day(self) -> dict[date, str]:
        return {
            day: hashlib.sha256(
                "\n".join(self._line(*line) for line in lines).encode()
            ).hexdigest()[:12]
            for day, lines in sorted(self._lines.items())
        }

    def count(self) -> int:
        return sum(len(lines) for lines in self._lines.values())


class LayoutBroker(SilentBroker):
    """Os clientes dados assinam os eventos do layout; o que é entregue a eles é descartado."""

    def __init__(self, clients: set[ClientID]) -> None:
        self._clients = clients

    def subscribed_clients(self, event: Event) -> set[ClientID]:
        return set(self._clients) if event in LAYOUT_EVENTS else set()


@contextmanager
def portfolio_calls() -> Generator[list[float]]:
    """A duração, em ms, de cada montagem de carteira feita dentro do bloco."""
    durations: list[float] = []
    original = SimulationEngine.get_portfolio

    def timed(engine: SimulationEngine, client_id: ClientID) -> PortfolioDTO:
        started = time.perf_counter()
        try:
            return original(engine, client_id)
        finally:
            durations.append((time.perf_counter() - started) * 1000)

    SimulationEngine.get_portfolio = timed  # pyright: ignore[reportAttributeAccessIssue]
    try:
        yield durations
    finally:
        SimulationEngine.get_portfolio = original


def print_portfolio_calls(calls: list[float], day_durations: list[float]) -> None:
    days = len(day_durations)
    print(
        f"Pregão: mediana {median_ms(day_durations):.1f} ms, "
        f"média {sum(day_durations) / days:.1f} ms"
    )
    print(
        f"get_portfolio: {len(calls)} chamadas, {len(calls) / days:.2f} por pregão, "
        f"{sum(calls) / days:.1f} ms por pregão, "
        f"mediana {median_ms(calls):.1f} ms por chamada"
    )


def networth_of(
    sim: Simulation, participants: Sequence[PlayerDTO | RoomPlayerDTO]
) -> dict[str, Decimal]:
    return {
        p.nickname: sim.get_portfolio(p.client_id).total_networth for p in participants
    }


def print_fingerprint(
    networths: dict[str, Decimal], fingerprint: OrderFingerprint, show_days: bool
) -> None:
    """O patrimônio de cada participante no fim e o hash das ordens: o que se compara entre duas rodadas."""
    print("\nPatrimônio no fim")
    for nickname, networth in sorted(networths.items()):
        print(f"  {nickname:<18}{networth:>30}")
    hashes = fingerprint.by_day()
    if show_days:
        for day, digest in hashes.items():
            print(f"  {day:%Y-%m-%d}  {digest}")
    overall = hashlib.sha256("".join(hashes.values()).encode()).hexdigest()[:16]
    print(
        f"Ordens: {fingerprint.count()} registros em {len(hashes)} pregões, "
        f"hash {overall}"
    )


def main(argv: list[str]) -> None:
    args = parse_args(argv)
    # A saída redirecionada para arquivo vai em UTF-8, também no Windows
    sys.stdout.reconfigure(encoding="utf-8")  # pyright: ignore[reportAttributeAccessIssue]
    select_database(args.database)
    logging.disable(logging.WARNING - 1)

    RealtimeBrokerManager.set_broker(SilentBroker())
    if args.backtest:
        run_backtest(args)
        return
    draft = copy_of(args.source) if args.source else recipe(args.days, args.bots)
    settings = draft.settings
    scratch_id = repository.simulation.create_simulation(settings)
    durations: dict[str, list[float]] = defaultdict(list)
    try:
        players = draft.players
        # Todo jogador do rascunho entra como bot: o rascunho é apagado com a partida
        seats = [
            BotSeatDTO(
                client_id=uuid4(),
                nickname=p.nickname,
                color=p.color,
                team=p.team,
                starting_cash=settings.starting_cash,
            )
            for p in players
        ]
        repository.player.open(
            scratch_id, {}, settings.start_date, settings.starting_cash, bots=seats
        )
        participants = [
            p
            for p in repository.player.participants(scratch_id)
            if p.kind is PlayerKind.BOT
        ]
        repository.profession.open(
            scratch_id,
            {p.id: Profession.CLT for p in participants},
            settings.start_date,
        )
        # Cada participante faz o papel de jogador conectado
        room = [
            RoomPlayerDTO(
                client_id=p.client_id, nickname=p.nickname, kind=p.kind, user_id=None
            )
            for p in participants
        ]
        UserManager.list_active_players = classmethod(lambda cls: room)  # pyright: ignore[reportAttributeAccessIssue]

        metrics.enabled = True
        metrics.record = lambda kind, name, ms: record(durations, kind, name, ms)  # pyright: ignore[reportAttributeAccessIssue]
        # O motor lê a partida ativa do gerenciador, como no jogo
        SimulationManager.set_simulation_id(
            scratch_id, bots={p.client_id: p for p in participants}
        )
        seed = (
            args.seed
            if args.seed is not None
            else repository.simulation.get_random_seed(scratch_id)
        )
        print(f"Semente: {seed}")
        fingerprint = OrderFingerprint({p.id: p.nickname for p in participants})
        fingerprint.install()
        sim = Simulation(
            SimulationDTO(id=scratch_id, **settings.model_dump()),
            random_seed=seed,
        )
        SimulationManager.register_simulation(sim)
        for bot, player in zip(participants, players, strict=True):
            if player.strategy_key is not None:
                sim.set_my_strategy(bot, player.strategy_key, player.params)
        RealtimeBrokerManager.set_broker(
            LayoutBroker({p.client_id for p in participants[: args.layout_subscribers]})
        )
        durations.clear()

        with profile_for(args.profile), portfolio_calls() as calls:
            run_days(sim, args.days, durations, ENGINE_DAY, args.checkpoint)
        print_portfolio_calls(calls, durations[ENGINE_DAY])
        print_fingerprint(networth_of(sim, room), fingerprint, args.order_hashes)
    finally:
        SimulationManager.clear_simulation()
        repository.simulation.delete(scratch_id)

    report(durations, ENGINE_DAY, args.window)


@dataclass
class BacktestRun:
    """O que um backtest mede: o patrimônio de cada bot no fechamento e os tempos em segundos."""

    networths: dict[str, Decimal]
    fingerprint: OrderFingerprint
    durations: dict[str, list[float]]
    # Do início até o último pregão, e até o ranking gravado
    loop_s: float = 0.0
    total_s: float = 0.0


def run_backtest(args: argparse.Namespace) -> BacktestRun:
    """
    Roda um backtest de `--years` anos pelo serviço, do jeito que o app o inicia, e
    imprime o tempo, o patrimônio de cada bot e o hash das ordens. A semente de `--seed`
    vale no lugar da gravada com a partida. O tempo vai do início até o ranking gravado,
    que é o último passo do fechamento da partida.
    """
    config = recipe_config(
        args.bots, lambda start: start + timedelta(days=round(365.25 * args.years))
    )
    print(f"Backtest: {args.bots} bots, {config.start_date} a {config.end_date}")
    if args.seed is not None:
        repository.simulation.get_random_seed = lambda _simulation_id: args.seed  # pyright: ignore[reportAttributeAccessIssue]
        print(f"Semente: {args.seed}")

    durations: dict[str, list[float]] = defaultdict(list)
    metrics.enabled = True
    metrics.record = lambda kind, name, ms: record(durations, kind, name, ms)  # pyright: ignore[reportAttributeAccessIssue]
    fingerprint = OrderFingerprint({})
    fingerprint.install()
    run = BacktestRun({}, fingerprint, durations)
    flush_backtest = Simulation.flush_backtest
    release = SimulationLoopController._release
    closing = threading.Event()
    closed = threading.Event()
    started = time.perf_counter()

    def flush_reading_networths(sim: Simulation) -> None:
        # O patrimônio se lê uma vez, no fechamento: com a partida ainda ativa e as
        # ordens abertas já canceladas. Os lotes do meio do backtest só gravam.
        if closing.is_set():
            run.loop_s = time.perf_counter() - started
            participants = [
                p
                for p in repository.player.participants(sim.settings.id)
                if p.kind is PlayerKind.BOT
            ]
            fingerprint.use_nicknames({p.id: p.nickname for p in participants})
            run.networths.update(networth_of(sim, participants))
        flush_backtest(sim)

    def release_timed(
        controller: SimulationLoopController,
        simulation: Simulation,
        reason: Literal["completed", "error"] | None,
        backtest: bool = False,
    ) -> None:
        # O fechamento termina com o ranking gravado: é aí que o backtest está pronto
        closing.set()
        try:
            release(controller, simulation, reason, backtest)
        finally:
            run.total_s = time.perf_counter() - started
            closed.set()

    Simulation.flush_backtest = flush_reading_networths  # pyright: ignore[reportAttributeAccessIssue]
    SimulationLoopController._release = release_timed  # pyright: ignore[reportAttributeAccessIssue]
    simulation_id: int | None = None
    try:
        # O loop do backtest corre numa thread própria e libera a partida ao acabar
        with profile_for(args.profile):
            backtest_service.start(config)
            simulation_id = SimulationManager.get_active_simulation_id()
            closed.wait()
        print(
            f"{len(durations[ENGINE_DAY])} dias em {run.total_s:.1f} s "
            f"(pregões até {run.loop_s:.1f} s)"
        )
        print_fingerprint(run.networths, fingerprint, args.order_hashes)
    finally:
        Simulation.flush_backtest = flush_backtest
        SimulationLoopController._release = release
        if simulation_id is not None:
            repository.simulation.delete(simulation_id)
    report(durations, ENGINE_DAY, args.window)
    return run


def copy_of(reference: str) -> Draft:
    """As regras, os jogadores e as estratégias de uma partida salva."""

    if reference.isdigit():
        source = repository.simulation.get_simulation(int(reference))
    else:
        source = next(
            (
                s
                for s in repository.simulation.list_simulations(reference)
                if s.name == reference
            ),
            None,
        )
    if source is None:
        sys.exit("Partida de origem não encontrada.")
    settings = SimulationSettingsDTO.model_validate(
        {
            **source.model_dump(include=set(SimulationSettingsDTO.model_fields)),
            "name": scratch_name(),
        }
    )
    colors = repository.player.colors(source.id)
    teams = repository.player.teams(source.id)
    players = []
    for member in repository.player.participants(source.id):
        color = colors.get(member.client_id)
        if color is None:
            continue
        state = derive_state(repository.strategy.mode_rows(source.id, member.id))
        players.append(
            Player(
                member.nickname,
                color,
                teams.get(member.client_id),
                state.key.value if state.key else None,
                state.params or {},
            )
        )
    print(f"Origem: {source.name} (id {source.id}), {len(players)} jogadores")
    return Draft(settings, players)


def recipe(days: int, bots: int) -> Draft:
    """Uma partida clássica de `days` pregões, com `bots` bots de estratégias diferentes."""

    config = recipe_config(
        bots,
        lambda start: start + timedelta(days=int(days * CALENDAR_PER_TRADING_DAY) + 30),
    )
    resolved = backtest_config.resolve(config)
    players = [
        Player(
            participant.nickname,
            participant.color,
            None,
            bot.strategy_key,
            bot.params,
        )
        for participant, bot in resolved
    ]
    print(f"Partida de rascunho: {bots} bots a partir de {config.start_date:%d/%m/%Y}")
    return Draft(backtest_config.settings_of(config), players)


def recipe_config(bots: int, end_of: Callable[[date], date]) -> BacktestConfigDTO:
    """A configuração clássica: `bots` bots de estratégias diferentes, do primeiro dia com mercado até `end_of(início)`."""

    start = backtest_config.coverage().first_date
    if start is None:
        sys.exit("Não há dados de mercado para montar a partida.")
    keys = [key.value for key in STRATEGIES]
    return BacktestConfigDTO(
        name=scratch_name(),
        start_date=start,
        end_date=end_of(start),
        starting_cash=STARTING_CASH,
        monthly_contribution=MONTHLY_CONTRIBUTION,
        price_impact=BacktestPriceImpact.REALISTIC,
        participants=[
            BacktestParticipantDTO(
                nickname=f"Bot {n}",
                color=PLAYER_COLORS[n],
                strategy_key=keys[n % len(keys)],
            )
            for n in range(bots)
        ],
    )


def scratch_name() -> str:
    return f"{SCRATCH_PREFIX}{datetime.now(UTC):%y%m%d-%H%M%S}"


def record(
    durations: dict[str, list[float]], kind: str, name: str, duration_ms: float
) -> None:
    if kind == "engine":
        durations[name].append(duration_ms)


@contextmanager
def profile_for(enabled: bool) -> Generator[None]:
    if not enabled:
        yield
        return
    with profiler.capture_engine("profile-match"):
        yield


def run_days(
    sim: Simulation,
    days: int,
    durations: dict[str, list[float]],
    day_name: str,
    checkpoint: int,
) -> None:
    started = time.perf_counter()
    for day in range(1, days + 1):
        day_started = time.perf_counter()
        try:
            engine_day(sim.next_tick)
        except StopIteration:
            print(f"A partida acabou no dia {day - 1}.")
            break
        # O loop do jogo mede o dia; aqui o script faz o mesmo
        durations[day_name].append((time.perf_counter() - day_started) * 1000)
        if checkpoint and day % checkpoint == 0:
            recent = durations[day_name][-checkpoint:]
            print(
                f"dia {day:>5}: mediana do dia {median_ms(recent):8.1f} ms "
                f"(últimos {len(recent)})"
            )
    print(f"{len(durations[day_name])} dias em {time.perf_counter() - started:.1f} s")


def report(durations: dict[str, list[float]], day_name: str, window: int) -> None:
    """Mediana e p95 de cada etapa nos primeiros e nos últimos `window` dias."""
    days = len(durations[day_name])
    window = min(window, max(1, days // 2))
    print(f"\nPrimeiros {window} dias contra últimos {window} (ms)")
    print(
        f"{'etapa':<28}{'med ini':>9}{'p95 ini':>9}{'med fim':>9}{'p95 fim':>9}{'razão':>7}"
    )
    for name in sorted(durations, key=lambda n: n != day_name):
        values = durations[name]
        # Etapas mensais têm menos medidas que dias: a ponta escala pela contagem
        share = max(1, round(len(values) * window / days))
        first, last = values[:share], values[-share:]
        ratio = median_ms(last) / median_ms(first) if median_ms(first) > 0 else 0.0
        print(
            f"{name:<28}{median_ms(first):9.1f}{p95_ms(first):9.1f}"
            f"{median_ms(last):9.1f}{p95_ms(last):9.1f}{ratio:7.2f}"
        )


if __name__ == "__main__":
    main(sys.argv[1:])
