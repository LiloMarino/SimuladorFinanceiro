"""A seção Assembleia como quem consulta a vê: o placar, os cotistas, as pautas e o histórico,
do mesmo jeito para toda entidade."""

from __future__ import annotations

from collections.abc import Collection, Mapping
from datetime import date
from decimal import Decimal

from backend.core.dto.fund import (
    FundAssemblyOptionDTO,
    FundAssemblyStance,
    FundAssemblyTallyDTO,
    FundAssemblyVoterDTO,
    VentureAssemblyPanelDTO,
    VentureAssemblyResultDTO,
    VentureAssemblyStatusDTO,
)
from backend.core.dto.player import PlayerDTO
from backend.core.dto.venture import VentureAssemblyDTO
from backend.core.enum import FundAssemblyStatus
from backend.core.utils import ratio
from backend.features.market_maker.sessions import window_session
from backend.features.ventures.assembly import (
    ASSEMBLY_SESSIONS,
    CONVENE_SHARE,
    INVITE_SESSIONS,
    Assemblies,
)
from backend.features.ventures.rules import Tally
from backend.features.ventures.venture import Venture


def stance_of(
    player_id: int, manager_player_id: int | None, votes: Mapping[int, bool]
) -> FundAssemblyStance:
    """Para onde vão as cotas de um jogador: o gestor sempre contra, quem não votou abstém.

    Sem `manager_player_id` (a pauta em que o gestor vota como qualquer cotista) vale só o voto.
    """
    if player_id == manager_player_id:
        return "against"
    vote = votes.get(player_id)
    if vote is None:
        return "abstain"
    return "favor" if vote else "against"


def tally_dto(result: Tally) -> FundAssemblyTallyDTO:
    return FundAssemblyTallyDTO(
        in_favor=result.in_favor,
        against=result.against,
        abstention=result.abstention,
        total=result.total,
        missing_to_win=result.missing_to_win,
    )


def candidate_nickname(
    assembly: VentureAssemblyDTO, nicknames: Mapping[int, str]
) -> str | None:
    player_id = assembly.candidate_player_id
    return None if player_id is None else nicknames.get(player_id, "?")


def status_dto[V: Venture, A: VentureAssemblyDTO](
    assemblies: Assemblies[V, A],
    venture: V,
    assembly: A,
    viewer: PlayerDTO,
    today: date,
    holdings: Mapping[int, Decimal],
    nicknames: Mapping[int, str],
    colors: Mapping[int, str],
    *,
    excluded: Collection[int] = (),
    counts_against: int | None,
) -> VentureAssemblyStatusDTO:
    """A assembleia em andamento. `excluded` não aparece entre os votantes e as cotas de
    `counts_against` contam contra."""
    agenda = assembly.agenda
    voting = assembly.status is FundAssemblyStatus.VOTING
    votes = venture.assembly_votes.get(agenda, {})
    total = venture.account.quotas
    current = assemblies.score(venture, agenda, holdings) if voting else None
    voters = (
        sorted(
            (
                FundAssemblyVoterDTO(
                    player_id=player_id,
                    nickname=nicknames.get(player_id, "?"),
                    color=colors.get(player_id),
                    quotas=quotas,
                    share=ratio(quotas, total),
                    stance=stance_of(player_id, counts_against, votes),
                    is_manager=player_id == venture.terms.manager_player_id,
                )
                for player_id, quotas in holdings.items()
                if player_id not in excluded
            ),
            key=lambda voter: voter.quotas,
            reverse=True,
        )
        if voting
        else []
    )
    sessions = ASSEMBLY_SESSIONS if voting else INVITE_SESSIONS
    start = (
        assembly.started_on if voting and assembly.started_on else assembly.called_on
    )
    return VentureAssemblyStatusDTO(
        id=assembly.id,
        agenda=agenda,
        status=assembly.status,
        convener_player_id=assembly.convener_player_id,
        convener_nickname=nicknames.get(assembly.convener_player_id, "?"),
        candidate_player_id=assembly.candidate_player_id,
        candidate_nickname=candidate_nickname(assembly, nicknames),
        called_on=assembly.called_on,
        started_on=assembly.started_on,
        ends_on=assembly.ends_on,
        session=window_session(start, today, sessions),
        sessions=sessions,
        tally=tally_dto(current) if current else None,
        voters=voters,
        non_voting=current.non_voting if current else Decimal(0),
        my_vote=votes.get(viewer.id),
        can_vote=voting and assemblies.can_vote(venture, agenda, viewer, holdings),
    )


def result_dto(
    assembly: VentureAssemblyDTO, nicknames: Mapping[int, str]
) -> VentureAssemblyResultDTO | None:
    """O resultado gravado de uma votação concluída."""
    if (
        assembly.started_on is None
        or assembly.closed_on is None
        or assembly.in_favor_quotas is None
        or assembly.against_quotas is None
        or assembly.abstention_quotas is None
    ):
        return None
    return VentureAssemblyResultDTO(
        id=assembly.id,
        agenda=assembly.agenda,
        status=assembly.status,
        convener_nickname=nicknames.get(assembly.convener_player_id, "?"),
        candidate_nickname=candidate_nickname(assembly, nicknames),
        previous_manager_nickname=nicknames.get(
            assembly.previous_manager_player_id, "?"
        ),
        started_on=assembly.started_on,
        closed_on=assembly.closed_on,
        tally=tally_dto(
            Tally(
                in_favor=assembly.in_favor_quotas,
                against=assembly.against_quotas,
                abstention=assembly.abstention_quotas,
                non_voting=Decimal(0),
            )
        ),
    )


def option_dtos[V: Venture, A: VentureAssemblyDTO](
    assemblies: Assemblies[V, A],
    venture: V,
    viewer: PlayerDTO,
    today: date,
    holdings: Mapping[int, Decimal],
) -> list[FundAssemblyOptionDTO]:
    """As pautas da entidade e se `viewer` pode pô-las em votação agora."""
    options = []
    for agenda in assemblies.agendas:
        block, next_allowed = assemblies.block_for(
            venture, viewer, today, agenda, holdings
        )
        options.append(
            FundAssemblyOptionDTO(
                agenda=agenda,
                can_convene=block is None,
                block=block,
                next_allowed_on=next_allowed,
            )
        )
    return options


def panel[V: Venture, A: VentureAssemblyDTO](
    assemblies: Assemblies[V, A],
    venture: V,
    viewer: PlayerDTO,
    today: date,
    nicknames: Mapping[int, str],
    colors: Mapping[int, str],
) -> VentureAssemblyPanelDTO:
    """A seção Assembleia de uma entidade que só tem a troca de comando."""
    market = assemblies.market
    holdings = assemblies.holdings(venture)
    return VentureAssemblyPanelDTO(
        current=[
            status_dto(
                assemblies,
                venture,
                assembly,
                viewer,
                today,
                holdings,
                nicknames,
                colors,
                counts_against=venture.terms.manager_player_id,
            )
            for assembly in venture.assemblies.values()
        ],
        history=[
            result
            for assembly in reversed(venture.assembly_history)
            if (result := result_dto(assembly, nicknames)) is not None
        ],
        options=option_dtos(assemblies, venture, viewer, today, holdings),
        convene_quotas=venture.account.quotas * CONVENE_SHARE,
        my_quotas=holdings.get(viewer.id, Decimal(0)),
        blocked_founding_until=market.founding.blocked_until(viewer.id, today),
    )
