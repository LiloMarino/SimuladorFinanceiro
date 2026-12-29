"""A pesquisa como sai para o jogador: o voto exato com o erro sorteado, e os estados somando no número do país."""

from datetime import date
from decimal import Decimal

from backend.core.dto.government import GroupPollDTO, PollDTO, PollEntryDTO
from backend.core.enum import BrazilState, Region
from backend.features.government import places, voters

# Folga, em pontos, e limite de voltas da repartição que faz os estados somarem no país
FIT_TOLERANCE = 0.001
FIT_ROUNDS = 200


def publish(exact: voters.Vote, day: date, seed: int, with_margin: bool) -> voters.Vote:
    """
    A pesquisa como sai: o voto de cada grupo com o erro sorteado dentro da margem do
    grupo, e o total somado deles. Assim o total e as barras dos grupos batem, e o total
    erra até os 3 pontos que a pesquisa anuncia em cerca de 95% das vezes.
    """
    if not with_margin:
        return exact
    groups = {}
    for group, result in exact.groups.items():
        shares = {
            pid: voters.published(
                value, voters.MARGINS[group], seed, day, group.value, pid
            )
            for pid, value in result.shares.items()
        }
        rest = voters.HUNDRED - sum(shares.values(), Decimal(0))
        groups[group] = voters.GroupVote(shares, max(Decimal(0), rest))
    return voters.combine(groups)


def places_vote(
    exact: voters.Vote, day: date, seed: int, with_margin: bool
) -> dict[places.Place, voters.Vote]:
    """
    A pesquisa nos 27 estados e nas 5 regiões, a partir do voto exato por grupo do país.
    O exato do estado soma os grupos pela mistura dele; o publicado sorteia o erro pela
    semente da partida, dentro da margem do estado, e ajusta o conjunto ao número do país
    publicado. A região é a média dos estados dela, pesada pelo eleitorado.
    """
    states = {
        s: voters.combine(exact.groups, weights=places.MIXTURES[s]) for s in BrazilState
    }
    if with_margin:
        drawn = {s: _draw(vote, s, day, seed) for s, vote in states.items()}
        states = _fit_to_country(drawn, publish(exact, day, seed, with_margin))
    return {**states, **{r: _region_vote(states, r) for r in Region}}


def _draw(local: voters.Vote, state: BrazilState, day: date, seed: int) -> voters.Vote:
    margin = places.margin(state)
    total = {
        pid: voters.published(value, margin, seed, day, state.value, pid)
        for pid, value in local.total.items()
    }
    undecided = max(Decimal(0), voters.HUNDRED - sum(total.values(), Decimal(0)))
    return voters.Vote(groups=local.groups, total=total, undecided=undecided)


def _fit_to_country(
    states: dict[BrazilState, voters.Vote], country: voters.Vote
) -> dict[BrazilState, voters.Vote]:
    """
    Os estados ajustados ao número do país: em cada partido e nos indecisos, a média
    pesada pelo eleitorado dá o do país (folga de FIT_TOLERANCE), nenhum número fica
    abaixo de zero e cada estado soma o que o país soma. A diferença é repartida na
    proporção da margem, o que conserva a soma de cada estado; quando um número bate no
    zero, a falta vai para os outros estados e a volta seguinte refaz as somas.
    """
    parties = sorted(country.total)
    # A última coluna de cada linha são os indecisos
    target = [*(country.total[pid] for pid in parties), country.undecided]
    whole = sum(target, Decimal(0))
    weight = {s: float(places.share(s)) for s in states}
    margin = {s: places.margin(s) for s in states}
    table = {
        s: [*(float(vote.total[pid]) for pid in parties), float(vote.undecided)]
        for s, vote in states.items()
    }
    for _ in range(FIT_ROUNDS):
        for s, row in table.items():
            factor = float(whole) / sum(row)
            table[s] = [value * factor for value in row]
        gaps = [
            float(wanted) - sum(weight[s] * row[i] for s, row in table.items())
            for i, wanted in enumerate(target)
        ]
        if max(map(abs, gaps)) < FIT_TOLERANCE:
            break
        for i, gap in enumerate(gaps):
            # Quem está em zero só entra na repartição que soma
            free = [s for s, row in table.items() if gap > 0 or row[i] > 0]
            if not free:
                continue
            step = gap / sum(weight[s] * margin[s] for s in free)
            for s in free:
                table[s][i] = max(0.0, table[s][i] + step * margin[s])
    fitted = {}
    for s, row in table.items():
        total = {
            pid: Decimal(f"{value:.6f}")
            for pid, value in zip(parties, row[:-1], strict=True)
        }
        undecided = max(Decimal(0), whole - sum(total.values(), Decimal(0)))
        fitted[s] = voters.Vote(
            groups=states[s].groups, total=total, undecided=undecided
        )
    return fitted


def _region_vote(
    votes_by_state: dict[BrazilState, voters.Vote], region: Region
) -> voters.Vote:
    states = places.states_of(region)
    votes = [votes_by_state[s] for s in states]
    weights = [Decimal(places.ELECTORATE[s]) for s in states]
    whole = sum(weights, Decimal(0))
    parties = {pid for v in votes for pid in v.total}
    total = {
        pid: sum(
            (
                w * v.total.get(pid, Decimal(0))
                for w, v in zip(weights, votes, strict=True)
            ),
            Decimal(0),
        )
        / whole
        for pid in parties
    }
    undecided = (
        sum((w * v.undecided for w, v in zip(weights, votes, strict=True)), Decimal(0))
        / whole
    )
    return voters.Vote(groups={}, total=total, undecided=undecided)


def entries(points: dict[int, Decimal]) -> list[PollEntryDTO]:
    return [
        PollEntryDTO(party_id=pid, points=value)
        for pid, value in sorted(points.items())
    ]


def poll_dto(day: date, vote: voters.Vote, with_margin: bool) -> PollDTO:
    return PollDTO(
        date=day,
        entries=entries(vote.total),
        undecided=vote.undecided,
        margin=voters.TOTAL_MARGIN if with_margin else 0,
        groups=group_polls(vote, with_margin),
    )


def group_polls(vote: voters.Vote, with_margin: bool) -> list[GroupPollDTO]:
    return [
        GroupPollDTO(
            group=group,
            entries=entries(result.shares),
            undecided=result.undecided,
            margin=voters.MARGINS[group] if with_margin else 0,
        )
        for group, result in vote.groups.items()
    ]
