"""Os eliminados da aquisição hostil."""

from datetime import date

from backend.core import repository


def propagate_to_teams(
    founders: list[tuple[int, int, str, date | None]],
    members: list[tuple[int, int, int, str]],
) -> list[tuple[int, int, str, date]]:
    """
    Eliminado é o fundador que perdeu a própria gestora, por assembleia ou porque ela
    quebrou, e, em equipes, a equipe dele inteira, no mesmo dia: o integrante que já foi eliminado antes mantém o
    dia mais cedo. Devolve simulação, id, apelido e o dia.
    """
    removed = [
        (sim, user, name, day) for sim, user, name, day in founders if day is not None
    ]
    team_of = {(sim, user): team for sim, user, team, _ in members}
    eliminated: dict[tuple[int, int], tuple[str, date]] = {
        (sim, user): (name, day) for sim, user, name, day in removed
    }
    for sim, user, _, day in removed:
        team = team_of.get((sim, user))
        if team is None:
            continue
        for member_sim, member, member_team, nickname in members:
            if member_sim != sim or member_team != team:
                continue
            previous = eliminated.get((sim, member))
            if previous is None or day < previous[1]:
                eliminated[(sim, member)] = (nickname, day)
    return [(sim, user, name, day) for (sim, user), (name, day) in eliminated.items()]


def eliminations(simulation_ids: list[int]) -> list[tuple[int, int, str, date]]:
    """Os eliminados da aquisição hostil nas partidas: simulação, id, apelido e o dia em que saiu."""
    founders = repository.fund.lost_founders(simulation_ids)
    if not any(day is not None for _, _, _, day in founders):
        return []
    return propagate_to_teams(founders, repository.fund.team_members(simulation_ids))
