from collections import defaultdict
from collections.abc import Callable, Mapping
from dataclasses import dataclass
from datetime import date
from decimal import Decimal

from backend.core.dto.player_history import PlayerHistoryDTO
from backend.core.dto.scenario import MedalTierDTO
from backend.core.dto.statistics_report import (
    OverviewReportDTO,
    PartyRankingDTO,
    PlayerRankingDTO,
    ScoreAxis,
    ScoreAxisDTO,
    ScoreDTO,
    ScoreMetricDTO,
    SeriesPointDTO,
    TeamPullerDTO,
    TeamRankingDTO,
)
from backend.core.enum import GameType, PlayerGrouping, TeamNaming, VictoryCriterion
from backend.features.statistics import risk
from backend.features.statistics.medals import best_medal
from backend.features.statistics.score import MIN_SCORE_DAYS, score_dto
from backend.features.statistics.teams import mean


def build_overview(
    players: list[PlayerHistoryDTO],
    criterion: VictoryCriterion = VictoryCriterion.SCORE,
    *,
    game_type: GameType = GameType.CLASSIC,
    goal_net_worth: Decimal | None = None,
    goal_steps: list[SeriesPointDTO] | None = None,
    in_teams: bool = False,
    team_naming: TeamNaming = TeamNaming.COLOR,
    team_names: dict[int, str] | None = None,
    delinquent: frozenset[tuple[int, str]] = frozenset(),
    eliminated: Mapping[tuple[int, str], date] | None = None,
    unexpected: dict[tuple[int, str], int] | None = None,
    parties: list[PartyRankingDTO] | None = None,
    detailed: bool = True,
    scenario_name: str | None = None,
    medals: list[MedalTierDTO] | None = None,
) -> OverviewReportDTO:
    """
    Ranqueia os jogadores pelo critério de vitória; quem ainda não tem o valor
    (nota antes de 63 pregões, Sharpe sem oscilação) vem depois, e o retorno
    percentual sobre o capital aportado (saldo inicial + aportes) desempata.

    Fora da Clássica, o valor é a fração da meta (patrimônio ÷ meta; 1 = chegou).
    Ordenar por ela já põe na frente quem chegou e, entre quem chegou no mesmo
    dia, o maior patrimônio; sem ninguém na meta, vence quem ficou mais perto.

    `delinquent` traz quem tem parcela em atraso (simulação e apelido), `eliminated`
    o dia em que cada um perdeu a assembleia da própria gestora no modo aquisição
    hostil e `unexpected`, quantos imprevistos de vida cada um sofreu (sem eles, zero).

    Na aquisição hostil, quem segue de pé vem primeiro, pelo patrimônio, e os
    eliminados depois: de quem caiu por último para quem caiu primeiro, com o
    patrimônio desempatando quem caiu no mesmo dia. Com um único humano ativo, esse
    jogador é o sobrevivente e vence.

    Em equipes, o valor da equipe em cada critério é a média dos membros e a
    equipe com a melhor média vence; o patrimônio médio desempata. Na meta, a
    média das frações é o patrimônio médio ÷ meta. A equipe eliminada (todos os
    membros em `eliminated`) fica abaixo das que seguem de pé.

    Numa partida em cenário, `medals` traz os degraus do cenário, e cada jogador que não é
    bot ganha o maior degrau que cumpre no último dia do histórico.

    Sem `detailed`, a nota de cada jogador traz só o total que o estado do dia já guarda,
    sem os eixos: a classificação sai a mesma, e quem só precisa das posições não paga o
    cálculo do detalhe.
    """
    eliminated = eliminated or {}
    measure = _measure(criterion, game_type)
    performances = _standing_first(
        sorted(
            (_performance(player, detailed) for player in players),
            key=lambda p: _ranking_key(measure, p),
            reverse=True,
        ),
        measure,
        eliminated,
    )

    by_score = game_type is GameType.CLASSIC and criterion is VictoryCriterion.SCORE
    teams = (
        _rank_teams(performances, measure, by_score, eliminated, team_names or {})
        if in_teams
        else []
    )
    contributions = {
        (member.simulation_id, member.player_nickname): contribution
        for team in teams
        for member, contribution in team.contributions
    }

    leader_value = measure(performances[0]) if performances else None
    ranked = [
        PlayerRankingDTO(
            player_nickname=player.player_nickname,
            color=player.color,
            simulation_id=player.simulation_id,
            simulation_name=player.simulation_name,
            team=player.team,
            is_bot=player.is_bot,
            position=position,
            total_networth=networth,
            return_value=return_value,
            return_percent=return_percent,
            days=len(player.history),
            months=risk.month_count(player.stats),
            score=score,
            sharpe_ratio=sharpe,
            criterion_value=measure(performance),
            leader_gap=_gap(leader_value, measure(performance)),
            weakest_axis=_weakest_axis(score),
            team_contribution=contributions.get(
                (player.simulation_id, player.player_nickname)
            ),
            delinquent=(player.simulation_id, player.player_nickname) in delinquent,
            eliminated=(player.simulation_id, player.player_nickname) in eliminated,
            unexpected_count=(unexpected or {}).get(
                (player.simulation_id, player.player_nickname), 0
            ),
            medal=(
                best_medal(medals, networth, player.stats)
                if medals and not player.is_bot
                else None
            ),
        )
        for position, performance in enumerate(performances, start=1)
        for (
            player,
            return_percent,
            networth,
            return_value,
            score,
            sharpe,
        ) in [performance]
    ]

    average_return = (
        sum((p.return_percent for p in ranked), Decimal(0)) / len(ranked)
        if ranked
        else None
    )
    return OverviewReportDTO(
        player_grouping=PlayerGrouping.TEAMS if in_teams else PlayerGrouping.INDIVIDUAL,
        team_naming=team_naming,
        players=ranked,
        teams=[team.dto for team in teams],
        average_return=average_return,
        parties=parties or [],
        min_score_days=MIN_SCORE_DAYS,
        criterion=criterion,
        game_type=game_type,
        goal_net_worth=goal_net_worth,
        goal_steps=goal_steps or [],
        survivor_nickname=_survivor(ranked),
        scenario_name=scenario_name,
    )


def _survivor(ranked: list[PlayerRankingDTO]) -> str | None:
    """O único humano que não foi eliminado, quando alguém foi eliminado."""
    if not any(p.eliminated for p in ranked):
        return None
    active = [p for p in ranked if not p.eliminated and not p.is_bot]
    return active[0].player_nickname if len(active) == 1 else None


def capital_provided(player: PlayerHistoryDTO) -> Decimal:
    return player.starting_cash + player.history[-1].total_contribution


type Performance = tuple[
    PlayerHistoryDTO, Decimal, Decimal, Decimal, ScoreDTO | None, Decimal | None
]
# O valor que ordena o ranking; `None` quando o jogador ainda não o tem
type Measure = Callable[[Performance], Decimal | None]


def _standing_first(
    performances: list[Performance],
    measure: Measure,
    eliminated: Mapping[tuple[int, str], date],
) -> list[Performance]:
    """Quem segue de pé mantém a ordem do critério (o único humano de pé, na frente); os eliminados vêm depois, do último a cair ao primeiro."""
    if not eliminated:
        return performances

    def key(performance: Performance) -> tuple[int, str]:
        return performance[0].simulation_id, performance[0].player_nickname

    standing = [p for p in performances if key(p) not in eliminated]
    humans = [p for p in standing if not p[0].is_bot]
    if len(humans) == 1:
        # O sobrevivente vence, mesmo com um bot de pé na frente dele no patrimônio
        standing.remove(humans[0])
        standing.insert(0, humans[0])
    fallen = sorted(
        (p for p in performances if key(p) in eliminated),
        key=lambda p: (eliminated[key(p)], _ranking_key(measure, p)),
        reverse=True,
    )
    return standing + fallen


@dataclass(frozen=True)
class _RankedTeam:
    """Equipe já ranqueada, com a contribuição de cada membro para a média dela."""

    dto: TeamRankingDTO
    contributions: list[tuple[PlayerHistoryDTO, Decimal | None]]


def _rank_teams(
    performances: list[Performance],
    measure: Measure,
    by_score: bool,
    eliminated: Mapping[tuple[int, str], date],
    names: dict[int, str],
) -> list[_RankedTeam]:
    groups: dict[int, list[Performance]] = defaultdict(list)
    for performance in performances:
        if performance[0].team is not None:
            groups[performance[0].team].append(performance)

    aggregates = [
        (team, members, _team_value(measure, members), _team_networth(members))
        for team, members in groups.items()
    ]
    standing = {
        team: not all(
            (m[0].simulation_id, m[0].player_nickname) in eliminated for m in members
        )
        for team, members, _, _ in aggregates
    }
    aggregates.sort(
        key=lambda a: (standing[a[0]], a[2] is not None, a[2] or Decimal(0), a[3]),
        reverse=True,
    )
    leader_value = aggregates[0][2] if aggregates else None

    ranked = []
    for position, (team, members, value, networth) in enumerate(aggregates, start=1):
        score = _team_score(members)
        contributions = [
            (member, _contribution(measure, member, value)) for member in members
        ]
        ranked.append(
            _RankedTeam(
                TeamRankingDTO(
                    team=team,
                    name=names.get(team),
                    simulation_id=members[0][0].simulation_id,
                    position=position,
                    members=len(members),
                    measured_members=sum(1 for m in members if measure(m) is not None),
                    total_networth=networth,
                    return_value=mean(m[3] for m in members) or Decimal(0),
                    return_percent=mean(m[1] for m in members) or Decimal(0),
                    score=score,
                    sharpe_ratio=mean(m[5] for m in members),
                    criterion_value=value,
                    leader_gap=_gap(leader_value, value),
                    weakest_axis=_weakest_axis(score),
                    top_puller=_top_puller(by_score, contributions, score),
                ),
                [(member[0], c) for member, c in contributions],
            )
        )
    return ranked


def _team_value(measure: Measure, members: list[Performance]) -> Decimal | None:
    return mean(measure(m) for m in members)


def _team_networth(members: list[Performance]) -> Decimal:
    return mean(m[2] for m in members) or Decimal(0)


def _team_score(members: list[Performance]) -> ScoreDTO | None:
    """Nota da equipe: cada eixo (e cada métrica) é a média dos membros que o medem."""
    scores = [m[4] for m in members if m[4] is not None]
    if not scores:
        return None
    axes = []
    for index, template in enumerate(scores[0].axes):
        metrics = [
            ScoreMetricDTO(
                metric=metric.metric,
                value=mean(s.axes[index].metrics[i].value for s in scores),
                points=mean(s.axes[index].metrics[i].points for s in scores),
            )
            for i, metric in enumerate(template.metrics)
        ]
        axes.append(
            ScoreAxisDTO(
                axis=template.axis,
                points=mean(s.axes[index].points for s in scores),
                metrics=metrics,
            )
        )
    return ScoreDTO(total=mean(s.total for s in scores) or Decimal(0), axes=axes)


def _contribution(
    measure: Measure, member: Performance, team_value: Decimal | None
) -> Decimal | None:
    """Quanto o membro passa (ou fica abaixo) da média da equipe no critério."""
    value = measure(member)
    return value - team_value if value is not None and team_value is not None else None


def _top_puller(
    by_score: bool,
    contributions: list[tuple[Performance, Decimal | None]],
    team_score: ScoreDTO | None,
) -> TeamPullerDTO | None:
    """Quem mais puxou a média para cima; equipe de uma pessoa não tem puxador."""
    if len(contributions) < 2:
        return None
    pulling = [(m, c) for m, c in contributions if c is not None and c > 0]
    if not pulling:
        return None
    member, contribution = max(pulling, key=lambda item: item[1] or Decimal(0))
    player = member[0]
    axis, axis_gap = (
        _strongest_axis(member[4], team_score) if by_score else (None, None)
    )
    return TeamPullerDTO(
        player_nickname=player.player_nickname,
        color=player.color,
        contribution=contribution or Decimal(0),
        axis=axis,
        axis_gap=axis_gap,
    )


def _strongest_axis(
    member: ScoreDTO | None, team: ScoreDTO | None
) -> tuple[ScoreAxis | None, Decimal | None]:
    """O eixo em que o membro mais passa da média da equipe."""
    if member is None or team is None:
        return None, None
    gaps: list[tuple[ScoreAxis, Decimal]] = [
        (m.axis, m.points - t.points)
        for m, t in zip(member.axes, team.axes, strict=True)
        if m.points is not None and t.points is not None
    ]
    if not gaps:
        return None, None
    return max(gaps, key=lambda item: item[1])


def _measure(criterion: VictoryCriterion, game_type: GameType) -> Measure:
    if game_type is GameType.CLASSIC:
        return lambda performance: _criterion_value(criterion, performance)
    if game_type is GameType.POLITICAL:
        # O ranking individual é informação: o que decide é o patrimônio dos partidos
        return lambda performance: performance[2]
    if game_type is GameType.FUND_TAKEOVER:
        # Sem meta: na data final vence o maior patrimônio
        return lambda performance: performance[2]
    return lambda performance: performance[2] / performance[0].goal_net_worth


def _criterion_value(
    criterion: VictoryCriterion, performance: Performance
) -> Decimal | None:
    _, return_percent, networth, _, score, sharpe = performance
    return {
        VictoryCriterion.SCORE: score.total if score else None,
        VictoryCriterion.RETURN: return_percent,
        VictoryCriterion.NETWORTH: networth,
        VictoryCriterion.SHARPE: sharpe,
    }[criterion]


def _gap(leader: Decimal | None, value: Decimal | None) -> Decimal | None:
    """A distância ao 1º no critério; quem está à frente dele no valor (eliminado com patrimônio maior) não tem distância."""
    if leader is None or value is None or value > leader:
        return None
    return leader - value


def _weakest_axis(score: ScoreDTO | None) -> ScoreAxis | None:
    measured = [a for a in score.axes if a.points is not None] if score else []
    return (
        min(measured, key=lambda a: a.points or Decimal(0)).axis if measured else None
    )


def _ranking_key(measure: Measure, performance: Performance):
    value = measure(performance)
    return (value is not None, value or Decimal(0), performance[1])


def _performance(player: PlayerHistoryDTO, detailed: bool) -> Performance:
    last = player.history[-1]
    capital = capital_provided(player)
    return_value = last.total_networth - capital
    return_percent = return_value / capital if capital > 0 else Decimal(0)
    stats = player.stats
    sharpe = risk.sharpe_ratio(stats)
    score = (
        score_dto(stats)
        if detailed or stats.score is None
        else ScoreDTO(total=stats.score, axes=[])
    )
    return player, return_percent, last.total_networth, return_value, score, sharpe
