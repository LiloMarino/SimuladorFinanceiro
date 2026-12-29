"""O resumo que o menu mostra na partida real: os negócios que o jogador comanda, o que ele ainda
pode fundar e o aviso que leva o dado novo a quem o assina."""

from __future__ import annotations

from datetime import date

from backend.core.dates import add_months
from backend.core.dto.player import PlayerDTO
from backend.core.dto.venture import MyVenturesDTO
from backend.core.runtime.realtime_broker_manager import RealtimeBrokerManager
from backend.features.simulation.simulation import Simulation
from tests.test_bank_assembly import close_vote, convene
from tests.test_bank_book import book as bank_book
from tests.test_bank_estate import fail
from tests.test_bank_routes import _Radio
from tests.test_bank_shares import Room, listed, room  # noqa: F401
from tests.test_fund_comanagers import invite, match  # noqa: F401
from tests.test_simulation_loader import started  # noqa: F401
from tests.test_venture_offers import found_all, open_room

EVENT = "my_ventures_update"


def rows(sim: Simulation, who: PlayerDTO) -> list[tuple[str, int, str]]:
    return [(row.kind, row.id, row.role) for row in sim.get_my_ventures(who).ventures]


def founding(summary: MyVenturesDTO) -> dict[str, tuple[str, date | None]]:
    return {
        option.kind: (option.status, option.blocked_until)
        for option in summary.founding
    }


def test_the_founder_has_one_row_per_business_and_nothing_left_to_found(
    started,  # noqa: F811
):
    sim, ana, beto = open_room(bank_enabled=True, company_enabled=True)
    before = sim.get_my_ventures(ana)
    assert before.ventures == []
    assert founding(before) == {
        "fund": ("open", None),
        "bank": ("open", None),
        "company": ("open", None),
    }

    ids = found_all(sim, ana)

    assert rows(sim, ana) == [(kind, ids[kind], "manager") for kind in ids]
    assert {status for status, _ in founding(sim.get_my_ventures(ana)).values()} == {
        "owned"
    }
    assert rows(sim, beto) == []


def test_only_the_expansions_of_the_match_can_be_founded(started):  # noqa: F811
    sim, ana, _ = open_room()

    assert founding(sim.get_my_ventures(ana)) == {"fund": ("open", None)}


def test_the_accepted_invite_adds_the_row_and_reaches_the_guest(
    match,  # noqa: F811
    monkeypatch,
):
    sim, ana, bruno, fund_id = match
    radio = _Radio()
    radio.listen(EVENT, bruno)
    monkeypatch.setattr(RealtimeBrokerManager, "get_broker", lambda: radio)
    invite(sim, ana, fund_id, bruno.nickname)
    assert rows(sim, bruno) == []

    sim.answer_fund_comanager_invite(bruno, fund_id, True)

    assert rows(sim, bruno) == [("fund", fund_id, "comanager")]
    payload, to = radio.received(EVENT)[-1]
    assert to == bruno.client_id
    assert [(row["kind"], row["role"]) for row in payload["ventures"]] == [
        ("fund", "comanager")
    ]
    # Quem co-gere ainda pode fundar a própria gestora
    assert founding(sim.get_my_ventures(bruno))["fund"] == ("open", None)

    sim.remove_fund_comanager(ana, fund_id, bruno.id)

    assert rows(sim, bruno) == []
    assert radio.received(EVENT)[-1][0]["ventures"] == []


def test_the_assembly_moves_the_bank_row_to_the_new_owner(room: Room):  # noqa: F811
    sim, ana, beto, _, bank = room
    listed(sim, (beto, 200))
    assert rows(sim, ana) == [("bank", bank.terms.id, "manager")]
    assert founding(sim.get_my_ventures(beto))["bank"] == ("open", None)

    convene(sim, beto)
    close_vote(sim)

    assert rows(sim, ana) == []
    assert rows(sim, beto) == [("bank", bank.terms.id, "manager")]
    assert founding(sim.get_my_ventures(ana))["bank"] == ("open", None)
    assert founding(sim.get_my_ventures(beto))["bank"] == ("owned", None)


def test_the_broken_bank_leaves_the_menu_and_blocks_founding_until_a_date(
    room: Room,  # noqa: F811
):
    sim, ana, _, _, bank = room
    assert founding(sim.get_my_ventures(ana))["bank"] == ("owned", None)

    fail(sim, bank_book(sim).market.get(bank.ticker))

    until = add_months(sim._current_date, 6)
    assert rows(sim, ana) == []
    assert founding(sim.get_my_ventures(ana))["bank"] == ("blocked", until)

    sim.debug_unban_fund(ana)

    assert founding(sim.get_my_ventures(ana))["bank"] == ("open", None)


def test_the_minimum_capital_is_the_one_of_each_kind(started):  # noqa: F811
    sim, ana, _ = open_room(bank_enabled=True, company_enabled=True)

    capitals = {
        option.kind: option.minimum_capital
        for option in sim.get_my_ventures(ana).founding
    }

    assert capitals["fund"] == 0
    assert capitals["bank"] == bank_book(sim).minimum_capital > 0
    assert capitals["company"] > 0
