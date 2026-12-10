"""
A apuração: intenção de voto pelos grupos de eleitores, 1º turno e a escolha dos
partidos do computador. Tudo aqui é função pura sobre
`GovernmentState`.
"""

from datetime import date
from decimal import Decimal

from backend.core.enum import VoterGroup
from backend.features.government import campaign, house, voters
from backend.features.government.computer_parties import (
    COMPUTER_PARTIES,
    ComputerParty,
)
from backend.features.government.state import (
    NEUTRAL_SATISFACTION,
    GovernmentState,
    Party,
)

MAJORITY = Decimal("0.5")


def is_eligible(state: GovernmentState, player_id: int) -> bool:
    """Quem cumpriu dois mandatos seguidos não concorre de novo."""
    term = state.term
    return not (
        term is not None and term.president_id == player_id and term.consecutive >= 2
    )


def vice_of_other(state: GovernmentState, party: Party, player_id: int) -> Party | None:
    """A outra chapa de jogadores em que `player_id` já aceitou ser vice; convite sem resposta não conta."""
    return next(
        (
            p
            for p in state.player_parties()
            if p.id != party.id and p.vice_id == player_id and p.vice_accepted
        ),
        None,
    )


def effective_ticket(
    state: GovernmentState, party: Party
) -> tuple[int | None, int | None]:
    """
    A chapa que vai à urna: o candidato escolhido, ou a fundadora (ou o primeiro filiado
    que pode concorrer) quando ninguém foi indicado; o vice só vale depois de aceitar.
    Quem é vice de outra chapa não concorre por esta.
    """
    if party.is_computer:
        return None, None
    federation = state.federation_of(party.id, state.cycle)
    # Na federação a chapa é a do líder: o parceiro não lança candidato
    if federation is not None and federation.candidate_party_id != party.id:
        return None, None

    def can_run(player_id: int) -> bool:
        return (
            is_eligible(state, player_id)
            and vice_of_other(state, party, player_id) is None
        )

    candidate = federation.candidate_id if federation else party.candidate_id
    if candidate is None or not can_run(candidate):
        candidate = next((u for u in _founder_first(party) if can_run(u)), None)
    vice = party.vice_id if party.vice_accepted and party.vice_id != candidate else None
    return candidate, vice


def vice_blocker(state: GovernmentState, party: Party, player_id: int) -> str | None:
    """
    Por que `player_id` não pode ser vice da chapa de `party`; nulo quando pode. O vice é
    qualquer jogador da sala, de outro partido ou sem partido, desde que não tenha aceitado
    ser vice de outra chapa nem seja candidato de outra; convites de outras chapas
    ainda sem resposta não bloqueiam.
    """
    other = vice_of_other(state, party, player_id)
    if other is not None:
        return f"já é vice do {other.abbr}"
    for rival in state.player_parties():
        if rival.id != party.id and effective_ticket(state, rival)[0] == player_id:
            return f"candidato pelo {rival.abbr}"
    return None


def runs(state: GovernmentState, party: Party) -> bool:
    """
    O partido do computador sempre concorre; o de jogadores precisa de quem possa ser
    candidato. O parceiro de uma federação vai na chapa do líder e não concorre sozinho.
    """
    federation = state.federation_of(party.id, state.cycle)
    if federation is not None and federation.candidate_party_id != party.id:
        return False
    return party.is_computer or effective_ticket(state, party)[0] is not None


def leaders(state: GovernmentState) -> dict[int, int]:
    """O líder da chapa de cada partido que segue, entre as federações cujo líder concorre."""
    return state.leaders_among({p.id for p in state.parties.values() if runs(state, p)})


def intention(state: GovernmentState) -> voters.Vote:
    """O voto de hoje, exato, entre as chapas; a fatia do partido que segue soma à do líder."""
    follow = leaders(state)
    return voters.merge(
        voters.vote(
            {
                p.id: p.standings()
                for p in state.parties.values()
                if runs(state, p) or p.id in follow
            }
        ),
        follow,
    )


def start_satisfaction(
    result: voters.Vote, winner_id: int
) -> dict[VoterGroup, Decimal]:
    """
    A satisfação de posse de cada grupo: a fatia dele nos votos válidos do turno que
    decidiu a eleição. Quem ganhou com 54% num grupo começa com 54 nele.
    """
    satisfaction = {}
    for group, gv in result.groups.items():
        valid = sum(gv.shares.values(), Decimal(0))
        satisfaction[group] = (
            gv.shares.get(winner_id, Decimal(0)) * voters.HUNDRED / valid
            if valid > 0
            else NEUTRAL_SATISFACTION
        )
    return satisfaction


def valid_shares(points: dict[int, Decimal]) -> dict[int, Decimal]:
    """Fatia de cada um nos votos válidos; sem nenhum voto, todos empatam."""
    total = sum(points.values(), Decimal(0))
    if not points:
        return {}
    if total <= 0:
        return {pid: Decimal(1) / len(points) for pid in points}
    return {pid: value / total for pid, value in points.items()}


def top_two(points: dict[int, Decimal]) -> list[int]:
    """Os dois mais votados; empate fica com o partido mais antigo."""
    ranked = sorted(points, key=lambda pid: (-points[pid], pid))
    return ranked[:2]


def first_round_winner(shares: dict[int, Decimal]) -> int | None:
    """Mais de 50% dos válidos leva no 1º turno."""
    return next((pid for pid, share in shares.items() if share > MAJORITY), None)


def next_computer_party(state: GovernmentState) -> ComputerParty | None:
    """O próximo partido da lista que ainda não está na disputa."""
    used = {p.abbr for p in state.parties.values()}
    return next((c for c in COMPUTER_PARTIES if c.abbr not in used), None)


def _seats(state: GovernmentState, party: Party, day: date) -> int:
    """As cadeiras do partido, e as dos parceiros da federação, na casa em exercício."""
    in_office = state.house_on(day)
    total = 0
    for member in (party, *party.partners):
        key = house.COMPUTER_KEYS[member.abbr] if member.is_computer else member.id
        bloc = in_office.bloc(key)
        total += bloc.seats if bloc is not None else 0
    return total


def fund_of(state: GovernmentState, party: Party, day: date) -> Decimal:
    """
    O fundo público do mês do partido, em valores de referência: o concorrente recebe o
    dele (a federação é um concorrente só, com as cadeiras dos dois partidos); o parceiro
    de uma federação não recebe nada. Sem casa eleita o fundo é dividido por igual.
    """
    if not runs(state, party):
        return Decimal(0)
    competitors = sum(1 for p in state.parties.values() if runs(state, p))
    seated = any(e.takes_office <= day for e in state.houses)
    share = Decimal(_seats(state, party, day)) / house.SEATS if seated else None
    return campaign.fund(competitors, share)


def computer_budget(
    state: GovernmentState, party: Party, day: date, factor: Decimal
) -> Decimal:
    """A verba mensal do partido do computador: o fundo dele vezes `factor`, da dificuldade."""
    return fund_of(state, party, day) * factor


def _founder_first(party: Party) -> list[int]:
    ordered = list(party.members)
    if party.founder_id in party.members:
        ordered.remove(party.founder_id)
        ordered.insert(0, party.founder_id)
    return ordered
