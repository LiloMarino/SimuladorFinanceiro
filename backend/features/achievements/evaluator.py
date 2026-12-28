import logging
from collections.abc import Callable
from datetime import UTC, date, datetime, timedelta
from decimal import Decimal
from functools import cache, partial

from backend.core import repository
from backend.core.decorators.transactional_method import on_rollback, savepoint
from backend.core.dto.achievements import (
    AchievementUnlockedEventDTO,
    UnlockedAchievementDTO,
)
from backend.core.dto.player import PlayerDTO
from backend.core.dto.simulation import SimulationDTO
from backend.core.dto.snapshot import SnapshotDTO
from backend.core.enum import AchievementCode, GameType, GovernmentIntensity
from backend.core.money import to_decimal
from backend.core.runtime.event_manager import EventManager
from backend.features.achievements.catalog import CATALOG, Achievement
from backend.features.achievements.company_facts import CompanyFacts
from backend.features.achievements.derivative_facts import DerivativeFactsCache
from backend.features.achievements.government_facts import GovernmentFactsCache
from backend.features.achievements.metrics import (
    METRICS,
    Context,
    MatchResult,
    Sources,
    Trigger,
    never,
    no_company_facts,
    no_income_tax,
    no_starting_cash,
)
from backend.features.derivatives.book import DerivativeBook
from backend.features.statistics.report import build_overview_report
from backend.features.variable_income.income_tax import MonthlyTax

logger = logging.getLogger(__name__)

ALL_TRIGGERS = frozenset(Trigger)
# Dias corridos lidos para trás ao procurar o fechamento de um pregão
CLOSE_LOOK_BACK = timedelta(days=15)


def no_derivative_book(_player_id: int) -> DerivativeBook:
    return DerivativeBook()


def _close_on(simulation_id: int, ticker: str, day: date) -> Decimal | None:
    """O último fechamento do ativo até `day`, na série que a partida vê."""
    closes = repository.stock.get_closes_between(
        [ticker], day - CLOSE_LOOK_BACK, day, simulation_id
    )[ticker]
    return to_decimal(closes[max(closes)]) if closes else None


class AchievementEvaluator:
    """
    Avalia o catálogo para os jogadores de uma partida. Só as conquistas ainda
    bloqueadas são testadas, e cada métrica é calculada uma vez por jogador e pregão.
    A partida com a intensidade do governo fora do Real não pontua conquista nem
    progresso: o avaliador dela não avalia nada.
    """

    def __init__(
        self,
        settings: SimulationDTO,
        income_tax: Callable[[int], list[MonthlyTax]] | None = None,
        starting_cash: Callable[[int], Decimal] = no_starting_cash,
        *,
        tops_bank_ranking: Callable[[int], bool] = never,
        passed_stress_test: Callable[[int], bool] = never,
        derivative_book: Callable[[int], DerivativeBook] = no_derivative_book,
        company_facts: Callable[[int], CompanyFacts] = no_company_facts,
    ):
        self._settings = settings
        self._counts = settings.government_intensity is GovernmentIntensity.REAL
        # O mercado real da partida não muda durante ela: lido uma vez
        self._sources = Sources(
            income_tax=income_tax or no_income_tax,
            starting_cash=starting_cash,
            government_facts=GovernmentFactsCache(),
            market_real_end=cache(
                lambda: repository.achievements.real_market_end(settings.id)
            ),
            tops_bank_ranking=tops_bank_ranking,
            passed_stress_test=passed_stress_test,
            derivative_facts=DerivativeFactsCache(
                derivative_book,
                lambda ticker, day: _close_on(settings.id, ticker, day),
                lambda player_id, ticker, day: repository.achievements.held_shares(
                    settings.id, player_id, ticker, day
                ),
            ),
            company_facts=company_facts,
        )
        # Conquistas já desbloqueadas de cada jogador, lidas do banco uma vez por partida
        self._unlocked: dict[int, set[AchievementCode]] = {}

    def on_tick(
        self, snapshots: dict[int, SnapshotDTO], month_changed: bool
    ) -> dict[int, list[Achievement]]:
        """
        Roda as métricas do pregão: as do snapshot sempre, as de ordens para quem
        deu ordens e as do histórico na virada do mês, quando o progresso também é guardado.
        """
        touched = EventManager.pop_touched_players()
        if not self._counts:
            return {}
        unlocked = {}
        for user_id, snapshot in snapshots.items():
            triggers = {Trigger.TICK}
            if snapshot.player_id in touched:
                triggers.add(Trigger.ORDER)
            if month_changed:
                triggers.add(Trigger.MONTH)
            context = Context(user_id, self._settings, snapshot, sources=self._sources)
            if new := self._evaluate_alone(
                context, triggers, track_progress=month_changed
            ):
                unlocked[user_id] = new
        return unlocked

    def on_match_end(
        self, snapshots: dict[int, SnapshotDTO], result: MatchResult
    ) -> dict[int, list[Achievement]]:
        """Roda todas as métricas com o resultado da partida na mão."""
        if not self._counts:
            return {}
        unlocked = {}
        for user_id, snapshot in snapshots.items():
            context = Context(user_id, self._settings, snapshot, result, self._sources)
            if new := self._evaluate_alone(context, ALL_TRIGGERS, track_progress=True):
                unlocked[user_id] = new
        return unlocked

    def _evaluate_alone(
        self,
        context: Context,
        triggers: set[Trigger] | frozenset[Trigger],
        *,
        track_progress: bool,
    ) -> list[Achievement]:
        """
        Cada jogador é avaliado no próprio savepoint: a falha de um desfaz só o que a
        avaliação dele gravou, e os outros seguem.
        """
        try:
            with savepoint():
                return self._evaluate(context, triggers, track_progress=track_progress)
        except Exception:
            logger.exception(
                "Erro ao avaliar as conquistas do jogador %s (usuário %s)",
                context.snapshot.player_id,
                context.user_id,
            )
            return []

    def _evaluate(
        self,
        context: Context,
        triggers: set[Trigger] | frozenset[Trigger],
        *,
        track_progress: bool,
    ) -> list[Achievement]:
        unlocked = self._unlocked_by(context.user_id)
        locked = [a for a in CATALOG if a.code not in unlocked]

        if track_progress:
            repository.achievements.save_progress(
                context.user_id,
                {a.code: context.value(a.metric) for a in locked if a.unit is not None},
            )

        reached = [
            a
            for a in locked
            if METRICS[a.metric].when in triggers and context.value(a.metric) >= a.goal
        ]
        new_codes = repository.achievements.unlock(
            context.user_id,
            [a.code for a in reached],
            self._settings.id,
            context.today,
            self._settings.name,
        )
        unlocked.update(new_codes)
        return [a for a in reached if a.code in new_codes]

    def unlock(self, user_id: int, achievement: Achievement, game_date: date) -> bool:
        """
        Desbloqueia uma conquista específica para o jogador, fora do ritmo das métricas, e
        guarda no cache da partida para o avaliador não testá-la de novo. Devolve falso
        quando o jogador já a tinha. A falha da gravação sobe para quem chamou.
        """
        unlocked = self._unlocked_by(user_id)
        new_codes = repository.achievements.unlock(
            user_id,
            [achievement.code],
            self._settings.id,
            game_date,
            self._settings.name,
        )
        unlocked.update(new_codes)
        return bool(new_codes)

    def reset(self, user_id: int, achievement: Achievement | None = None) -> None:
        """
        Apaga as conquistas e o progresso do jogador (só os da conquista, quando ela vem)
        e esquece o que a partida guardava dele: a próxima avaliação relê o banco.
        """
        repository.achievements.reset(
            user_id, None if achievement is None else achievement.code
        )
        self._forget(user_id)

    def _forget(self, user_id: int) -> None:
        self._unlocked.pop(user_id, None)

    def _unlocked_by(self, user_id: int) -> set[AchievementCode]:
        """
        O conjunto em memória do jogador, que quem chama lê do banco ou completa dentro
        da transação em curso: se ela for desfeita, a partida o esquece e relê.
        """
        on_rollback(partial(self._forget, user_id))
        if user_id not in self._unlocked:
            self._unlocked[user_id] = repository.achievements.unlocked_codes(user_id)
        return self._unlocked[user_id]


def unlock_from_lobby(user_id: int) -> list[Achievement]:
    """
    Avalia as conquistas do desafio da vela (acertos e melhor sequência), que se ganham no
    lobby, fora de uma partida: o progresso é guardado e só as que ainda estavam
    bloqueadas e chegaram à meta saem.
    """
    values = {
        "candle_challenge_hits": Decimal(
            repository.candle_challenge.total_hits(user_id)
        ),
        "candle_challenge_best_streak": Decimal(
            repository.candle_challenge.record(user_id)[0]
        ),
    }
    unlocked = repository.achievements.unlocked_codes(user_id)
    locked = [a for a in CATALOG if a.metric in values and a.code not in unlocked]
    repository.achievements.save_progress(
        user_id, {a.code: values[a.metric] for a in locked if a.unit is not None}
    )
    new_codes = repository.achievements.unlock(
        user_id,
        [a.code for a in locked if values[a.metric] >= a.goal],
        None,
        datetime.now(UTC).date(),
    )
    return [a for a in locked if a.code in new_codes]


def match_result(
    simulation_id: int, participants: list[PlayerDTO], ended_by_goal: bool
) -> MatchResult:
    """
    Quem venceu a partida, pelo mesmo ranking do fechamento; em equipes, a equipe toda, na
    vitória política os filiados do partido com mais capital político e, quando só um humano
    segue de pé após as eliminações, esse sobrevivente.
    Bot disputa, mas não vence: com um bot em 1º ninguém leva a vitória.
    """
    overview = build_overview_report([simulation_id])
    if overview.survivor_nickname is not None:
        names = {overview.survivor_nickname}
    elif overview.game_type is GameType.POLITICAL:
        names = set(overview.parties[0].members) if overview.parties else set()
    elif overview.teams:
        winning_team = overview.teams[0].team
        names = {p.player_nickname for p in overview.players if p.team == winning_team}
    else:
        names = {p.player_nickname for p in overview.players[:1]}
    return MatchResult(
        winners=frozenset(
            u.user_id
            for u in participants
            if u.user_id is not None and u.nickname in names
        ),
        players_count=len(participants),
        ended_by_goal=ended_by_goal,
    )


def unlocked_event(achievements: list[Achievement]) -> AchievementUnlockedEventDTO:
    return AchievementUnlockedEventDTO(
        achievements=[
            UnlockedAchievementDTO(
                code=a.code,
                name=a.name,
                description=a.description,
                icon=a.icon,
                category=a.category,
                secret=a.secret,
                goal=a.goal if a.unit is not None else None,
                unit=a.unit,
            )
            for a in achievements
        ]
    )
