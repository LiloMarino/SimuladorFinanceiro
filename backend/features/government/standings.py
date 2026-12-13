"""O ranking de partidos pelo capital político, sem os partidos do computador."""

from backend.core import repository
from backend.core.dto.statistics_report import PartyRankingDTO
from backend.features.government.capital import party_capital
from backend.features.government.state import GovernmentState, replay

FALLBACK_COLOR = "#7d879b"


def party_ranking(simulation_id: int) -> list[PartyRankingDTO]:
    """O ranking dos partidos pelo histórico gravado de eventos do governo."""
    return party_standings(
        replay(repository.government.get_events(simulation_id)),
        {
            player.id: player.nickname
            for player in repository.player.participants(simulation_id)
        },
    )


def party_standings(
    state: GovernmentState, nicknames: dict[int, str]
) -> list[PartyRankingDTO]:
    """O ranking dos partidos no estado do governo, com os membros pelo apelido (`nicknames`, por id de jogador)."""
    ranked = party_capital(state)

    leader = ranked[0][1].total if ranked else 0
    return [
        PartyRankingDTO(
            party_id=party.id,
            abbr=party.abbr,
            name=party.name,
            color=party.color or FALLBACK_COLOR,
            position=position,
            members=[nicknames[u] for u in party.members if u in nicknames],
            capital=capital,
            leader_gap=leader - capital.total,
        )
        for position, (party, capital) in enumerate(ranked, start=1)
    ]
