"""
A classificação da partida: a mesma regra de ranking alimenta o relatório Geral e a
linha que o pregão grava para a lista de salvas.
"""

from collections.abc import Callable, Mapping
from datetime import date
from decimal import Decimal

from backend.core import repository
from backend.core.daily_stats import Balance, DailyStats
from backend.core.dto.patrimonial_history import PatrimonialHistoryDTO
from backend.core.dto.player import PlayerDTO
from backend.core.dto.player_history import PlayerHistoryDTO
from backend.core.dto.simulation import SimulationDTO, SimulationResultDTO
from backend.core.dto.snapshot import SnapshotDTO
from backend.core.dto.statistics_report import OverviewReportDTO, PartyRankingDTO
from backend.core.enum import GameType, PlayerGrouping, PlayerKind
from backend.core.teams import team_name
from backend.features.statistics.goal import goal_on
from backend.features.statistics.ranking import build_overview


def leader_reached_goal(overview: OverviewReportDTO) -> bool:
    """Fora da Clássica, o valor do líder é a fração da meta: 1 é ter chegado."""
    if not overview.game_type.has_goal:
        return False
    leaders = overview.teams or overview.players
    value = leaders[0].criterion_value if leaders else None
    return value is not None and value >= 1


def result_of(overview: OverviewReportDTO) -> SimulationResultDTO:
    """O que a lista de salvas guarda do ranking: o líder, a colocação de cada um e o fim da partida."""
    players = overview.players
    if overview.game_type is GameType.POLITICAL:
        return _political_result(overview)
    if overview.teams:
        first = overview.teams[0]
        leader = first.name or team_name(first.team, overview.team_naming)
        team_position = {t.team: t.position for t in overview.teams}
        positions = {
            p.player_nickname: team_position[p.team]
            for p in players
            if p.team in team_position
        }
    else:
        leader = players[0].player_nickname if players else None
        positions = {p.player_nickname: p.position for p in players}
    survivor = overview.survivor_nickname
    return SimulationResultDTO(
        leader_reached_goal=leader_reached_goal(overview),
        players_count=len(players),
        leader_name=survivor or leader,
        positions=positions,
        last_standing=survivor is not None,
    )


def _political_result(overview: OverviewReportDTO) -> SimulationResultDTO:
    """Vence o partido com mais capital político; quem está fora de partido fica sem colocação."""
    parties = overview.parties
    return SimulationResultDTO(
        leader_reached_goal=False,
        players_count=len(overview.players),
        leader_name=parties[0].name if parties else None,
        positions={
            member: party.position for party in parties for member in party.members
        },
    )


class MatchStanding:
    """
    A última linha de cada jogador (patrimônio, aporte e estado diário) e a
    classificação que sai delas. O pregão atualiza só os jogadores que gravou; os
    demais seguem na linha que já tinham, e o eliminado fica na linha do dia da
    eliminação, como o relatório Geral o mostra.
    """

    def __init__(
        self,
        settings: SimulationDTO,
        *,
        resumed: bool,
        parties: Callable[[], list[PartyRankingDTO]],
    ) -> None:
        self._settings = settings
        self._parties = parties
        self._last: dict[int, PlayerHistoryDTO] = {}
        # Uma partida nova começa vazia; a retomada lê as últimas linhas uma vez
        self._loaded = not resumed

    def record(
        self,
        participants: list[PlayerDTO],
        today: list[tuple[PlayerDTO, SnapshotDTO, DailyStats, Balance]],
        eliminated: Mapping[int, date],
        starting_cash: Callable[[int], Decimal],
    ) -> SimulationResultDTO:
        """A classificação depois das linhas de `today`, com os eliminados do dia."""
        settings = self._settings
        if not self._loaded:
            by_nickname = {p.nickname: p.id for p in participants}
            self._last = {
                by_nickname[line.player_nickname]: line
                for line in repository.statistics.get_players_last(
                    settings.id, dict(eliminated)
                )
                if line.player_nickname in by_nickname
            }
            self._loaded = True

        known = {player.id: player for player in participants}
        colors = repository.player.player_colors(settings.id)
        teams = (
            repository.player.player_teams(settings.id)
            if settings.player_grouping is PlayerGrouping.TEAMS
            else {}
        )
        for player, snapshot, stats, balance in today:
            frozen_on = eliminated.get(player.id)
            if frozen_on is not None and frozen_on < snapshot.snapshot_date:
                continue
            point = PatrimonialHistoryDTO.model_validate(
                snapshot.model_dump(include=set(PatrimonialHistoryDTO.model_fields))
            ).model_copy(
                update={
                    "total_networth": balance.networth,
                    "total_contribution": balance.contribution,
                }
            )
            previous = self._last.get(player.id)
            self._last[player.id] = PlayerHistoryDTO(
                player_nickname=player.nickname,
                color=colors[player.id],
                simulation_id=settings.id,
                simulation_name=settings.name,
                team=teams.get(player.id),
                is_bot=player.kind is PlayerKind.BOT,
                starting_cash=(
                    previous.starting_cash
                    if previous is not None
                    else starting_cash(player.id)
                ),
                goal_net_worth=settings.goal_net_worth,
                history=[point],
                stats=stats,
            )

        # Quem saiu da partida (conta excluída) sai da classificação; apelido, cor e equipe seguem os atuais
        self._last = {
            player_id: line.model_copy(
                update={
                    "player_nickname": known[player_id].nickname,
                    "color": colors[player_id],
                    "team": teams.get(player_id),
                    "is_bot": known[player_id].kind is PlayerKind.BOT,
                }
            )
            for player_id, line in sorted(self._last.items())
            if player_id in known
        }

        # No viver de renda a meta sobe com a despesa: vale a do último dia de cada jogador
        players = [
            line.model_copy(
                update={
                    "goal_net_worth": goal_on(settings, line.history[-1].snapshot_date)
                }
            )
            for line in self._last.values()
        ]
        nicknames = {
            player_id: (settings.id, line.player_nickname)
            for player_id, line in self._last.items()
        }
        overview = build_overview(
            players,
            settings.victory_criterion,
            game_type=settings.game_type,
            in_teams=settings.player_grouping is PlayerGrouping.TEAMS,
            team_naming=settings.team_naming,
            team_names=(
                repository.fund.team_names(settings.id)
                if settings.is_takeover_teams
                else {}
            ),
            eliminated={
                nicknames[player_id]: day
                for player_id, day in eliminated.items()
                if player_id in nicknames
            },
            parties=self._parties() if settings.game_type is GameType.POLITICAL else [],
            detailed=False,
        )
        return result_of(overview)
