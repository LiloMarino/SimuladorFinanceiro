"""A assembleia que troca o dono do banco: quem pode ser indicado, o que passa ao novo dono e o que
fica como estava, na partida real."""

from __future__ import annotations

from decimal import Decimal

import pytest

from backend.core import repository
from backend.core.dto.fund import FundAssemblyConveneRequest, FundAssemblyVoteRequest
from backend.core.dto.player import PlayerDTO
from backend.core.enum import FundAssemblyAgenda, FundAssemblyStatus, PendingType
from backend.core.exceptions.http_exceptions import ConflictError, ForbiddenError
from backend.features.banks.book import Bank
from backend.features.simulation.simulation import Simulation
from tests.fakes import move_cash
from tests.test_bank_book import book, found, open_capture
from tests.test_bank_estate import buy, fail, reload, run_until
from tests.test_bank_shares import TICKER, Room, held, listed, room  # noqa: F401
from tests.test_simulation_loader import started  # noqa: F401
from tests.ventures.test_venture_contract import BankKit

SWAP = FundAssemblyAgenda.REPLACE_MANAGER


def bank_of(sim: Simulation) -> Bank:
    return book(sim).market.get(TICKER)


def convene(sim: Simulation, who: PlayerDTO, candidate: str | None = None) -> None:
    sim.convene_bank_assembly(
        who,
        bank_of(sim).terms.id,
        FundAssemblyConveneRequest(candidate_nickname=candidate),
    )


def pending(sim: Simulation, who: PlayerDTO) -> set[PendingType]:
    return {item.type for item in sim.get_pending(who)}


def close_vote(sim: Simulation) -> None:
    while bank_of(sim).assemblies:
        sim.next_tick()


def money(sim: Simulation, *players: PlayerDTO) -> Decimal:
    engine = sim._engine
    accounts = [who.client_id for who in players]
    accounts.append(bank_of(sim).account.client_id)
    cash = sum(
        (
            engine.get_cash(account) + engine.broker.reserved_cash_of(account)
            for account in accounts
        ),
        Decimal(0),
    )
    return cash + bank_of(sim).account.maker_cash


@pytest.fixture
def swapped(room: Room) -> Room:  # noqa: F811
    """O banco de Ana que a assembleia passou a Beto, dono de 200 das 300 ações."""
    sim, ana, beto, caio, _ = room
    listed(sim, (beto, 200))
    convene(sim, beto)
    close_vote(sim)
    return sim, ana, beto, caio, bank_of(sim)


def test_the_command_goes_to_the_candidate_and_the_shares_stay(room: Room):  # noqa: F811
    sim, ana, beto, _, _ = room
    listed(sim, (beto, 200))
    plan = bank_of(sim).terms.plan
    of_ana, of_beto = held(sim, ana), held(sim, beto)

    convene(sim, beto)
    close_vote(sim)

    bank = bank_of(sim)
    assert bank.terms.manager_player_id == beto.id
    assert bank.terms.founder_player_id == ana.id
    assert bank.terms.plan == plan
    assert (held(sim, ana), held(sim, beto)) == (of_ana, of_beto)
    # Só o novo dono opera
    with pytest.raises(ForbiddenError):
        sim.preview_bank_issuance(ana, bank.terms.id, 10)
    assert sim.preview_bank_issuance(beto, bank.terms.id, 10).quotas == 10


def test_the_former_owner_founds_another_bank_without_waiting(swapped: Room):
    sim, ana, _, _, _ = swapped
    assert book(sim).market.founding.blocked_until(ana.id, sim._current_date) is None
    move_cash(sim._engine, ana.client_id, Decimal(10000))

    other = found(sim, ana, Decimal(10000), ticker="BETA3")

    assert other.terms.manager_player_id == ana.id


def test_who_already_runs_a_bank_cannot_be_the_candidate(room: Room):  # noqa: F811
    sim, _, beto, caio, _ = room
    listed(sim, (beto, 200))
    found(sim, caio, Decimal(10000), ticker="BETA3")

    with pytest.raises(ConflictError, match="já tem um banco"):
        convene(sim, beto, "Caio")
    assert not bank_of(sim).assemblies


@pytest.mark.parametrize("voting", [False, True])
def test_a_candidate_who_founds_a_bank_ends_the_swap(room: Room, voting):  # noqa: F811
    sim, ana, beto, caio, _ = room
    listed(sim, (beto, 200))
    convene(sim, beto, None if voting else "Caio")
    found(sim, beto if voting else caio, Decimal(10000), ticker="BETA3")

    if not voting:
        with pytest.raises(ConflictError, match="já tem um banco"):
            sim.answer_bank_assembly_invite(caio, bank_of(sim).terms.id, True)
    sim.next_tick()

    bank = bank_of(sim)
    assert not bank.assemblies
    assert bank.terms.manager_player_id == ana.id
    # A que não chega ao voto não conta no intervalo
    assert not bank.assembly_history


def test_the_invite_and_the_vote_appear_as_pending(room: Room):  # noqa: F811
    sim, ana, beto, caio, bank = room
    listed(sim, (beto, 200), (caio, 100))

    convene(sim, beto, "Caio")
    assert PendingType.BANK_ASSEMBLY_INVITE in pending(sim, caio)
    sim.answer_bank_assembly_invite(caio, bank.terms.id, True)
    # O dono não vota; quem convocou já votou
    assert PendingType.BANK_ASSEMBLY_VOTE in pending(sim, caio)
    assert PendingType.BANK_ASSEMBLY_VOTE not in pending(sim, ana)
    assert PendingType.BANK_ASSEMBLY_VOTE not in pending(sim, beto)
    with pytest.raises(ForbiddenError, match="O dono não vota"):
        sim.vote_bank_assembly(
            ana, bank.terms.id, FundAssemblyVoteRequest(agenda=SWAP, in_favor=False)
        )

    sim.vote_bank_assembly(
        caio, bank.terms.id, FundAssemblyVoteRequest(agenda=SWAP, in_favor=True)
    )
    panel = sim.get_bank_shares(caio, bank.terms.id).assembly
    assert panel.current[0].my_vote is True
    assert panel.current[0].tally is not None
    assert panel.current[0].tally.in_favor == 300
    assert PendingType.BANK_ASSEMBLY_VOTE not in pending(sim, caio)


def test_the_history_and_the_interval_show_on_the_panel(swapped: Room):
    sim, ana, _, _, bank = swapped

    panel = sim.get_bank_shares(ana, bank.terms.id).assembly

    assert [result.status for result in panel.history] == [FundAssemblyStatus.REPLACED]
    assert panel.history[0].previous_manager_nickname == "Ana"
    assert panel.blocked_founding_until is None
    assert [option.agenda for option in panel.options] == [SWAP]


def test_the_cover_follows_who_owns_the_bank_on_the_day_of_the_break(swapped: Room):
    sim, ana, beto, _, _ = swapped
    book(sim).change_capture(bank_of(sim), open_capture("100000"))
    sim.next_tick()
    for who in (ana, beto):
        move_cash(sim._engine, who.client_id, Decimal(1000))
        buy(sim, bank_of(sim), who.client_id, 1000)

    fail(sim, bank_of(sim))

    claims = {
        claim.player_id: claim.covered
        for claim in repository.bank.pending_claims(sim.settings.id)
    }
    assert claims[ana.id] > 0
    assert claims[beto.id] == 0


def test_the_president_who_runs_a_bank_still_faces_the_assembly(
    room: Room,  # noqa: F811
    monkeypatch,
):
    sim, ana, beto, _, bank = room
    listed(sim, (beto, 200))
    monkeypatch.setattr(
        sim,
        "_manager_frozen_until",
        lambda player_id: sim._current_date if player_id == ana.id else None,
    )

    with pytest.raises(ConflictError, match="governa"):
        sim.preview_bank_issuance(ana, bank.terms.id, 10)
    convene(sim, beto)
    close_vote(sim)

    assert bank_of(sim).terms.manager_player_id == beto.id


def test_a_bank_that_breaks_ends_the_open_vote(room: Room):  # noqa: F811
    sim, _, beto, _, bank = room
    listed(sim, (beto, 200))
    convene(sim, beto)

    fail(sim, bank_of(sim))
    run_until(sim, sim._current_date)

    assert book(sim).market.find(TICKER) is None
    rows = repository.bank.assemblies(bank.terms.id)
    assert [row.status for row in rows] == [FundAssemblyStatus.CANCELLED]
    assert PendingType.BANK_ASSEMBLY_VOTE not in pending(sim, beto)


def test_resuming_in_the_middle_of_a_vote_gives_the_same_state(
    room: Room,  # noqa: F811
    monkeypatch,
):
    sim, ana, beto, caio, _ = room
    # Sem o negócio do dia, o dinheiro circula só entre a sala, o banco e o formador
    BankKit().stop_business(monkeypatch)
    listed(sim, (beto, 200), (caio, 100))
    convene(sim, beto)
    sim.vote_bank_assembly(
        caio,
        bank_of(sim).terms.id,
        FundAssemblyVoteRequest(agenda=SWAP, in_favor=True),
    )
    sim.next_tick()

    def state(sim: Simulation) -> object:
        panel = sim.get_bank_shares(beto, bank_of(sim).terms.id).assembly
        # A retomada roda um pregão: só o número do pregão da votação anda
        return panel.model_dump(exclude={"current": {"__all__": {"session"}}})

    before = state(sim)
    sim = reload(sim)

    assert state(sim) == before
    total = money(sim, ana, beto, caio)
    close_vote(sim)
    assert bank_of(sim).terms.manager_player_id == beto.id
    assert money(sim, ana, beto, caio) == total
