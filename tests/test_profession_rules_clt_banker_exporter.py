"""As regras do CLT, do Bancário e do Exportador que o jogador lê na tela: o texto de saída do FGTS, a hora extra que fica desligada, o teto cheio dos CDBs da casa e a trava sem volta."""

from __future__ import annotations

from decimal import Decimal

import pytest

from backend.core.dto.profession import (
    OVERTIME_ENDED,
    OVERTIME_ON,
    ExporterAction,
    LockExchange,
    SetExportMix,
    SetOvertime,
)
from backend.core.enum import LockedAssetKind, MechanicStatus
from backend.core.locked_assets import LOCKED_EXITS
from tests.test_bots import in_match, person, room, started  # noqa: F401
from tests.test_clt import (
    GROWING,
    RECESSION,
    state_of,
    turn_of_month,
    with_growth,
)
from tests.test_house_cdb import banker_match, house_of, net_salary_of
from tests.test_profession_mechanics import match
from tests.test_profession_page import clt_mechanic, keys_of_actions

pytestmark = pytest.mark.usefixtures("room")


def test_the_fgts_exit_rule_names_both_exits_with_the_fine_only_on_the_layoff():
    rule = LOCKED_EXITS[LockedAssetKind.FGTS].rule

    assert "demissão sem justa causa" in rule
    assert "multa de 40%" in rule
    assert "troca de profissão" in rule
    assert "saldo inteiro, sem multa" in rule
    # A multa vem antes da troca de profissão: ela pertence só à demissão
    assert rule.index("multa de 40%") < rule.index("troca de profissão")


def test_the_overtime_the_recession_cut_stays_off_until_the_player_turns_it_on(
    monkeypatch,
):
    ana = person("Ana")
    sim = match(monkeypatch)
    with_growth(sim, monkeypatch, GROWING)
    sim.apply_profession_action(in_match(ana), SetOvertime(kind=OVERTIME_ON))
    with_growth(sim, monkeypatch, RECESSION)

    turn_of_month(sim)

    assert not state_of(sim, ana).overtime
    assert clt_mechanic(sim, ana.client_id).status is MechanicStatus.LOCKED
    assert clt_mechanic(sim, ana.client_id).overtime_waiting

    # A economia volta a crescer: a hora extra pode ser ligada, mas segue desligada
    with_growth(sim, monkeypatch, GROWING)
    turn_of_month(sim)
    turn_of_month(sim)

    assert not state_of(sim, ana).overtime
    assert clt_mechanic(sim, ana.client_id).status is MechanicStatus.AVAILABLE
    assert keys_of_actions(sim, ana.client_id).count(OVERTIME_ENDED) == 1

    sim.apply_profession_action(in_match(ana), SetOvertime(kind=OVERTIME_ON))
    assert state_of(sim, ana).overtime


def test_with_the_three_caps_full_the_banker_block_is_locked_and_shows_the_cap(
    monkeypatch,
):
    sim, ana, _ = banker_match(monkeypatch, starting_cash=Decimal(1_000_000))
    salary = net_salary_of(sim, ana)

    sim.buy_fixed_income(ana.client_id, house_of(sim, ana, 1), salary)
    partial = sim.get_profession_page(ana.client_id).mechanic
    assert partial.kind == "banker"
    assert partial.status is MechanicStatus.ACTIVE

    sim.buy_fixed_income(ana.client_id, house_of(sim, ana, 2), salary)
    sim.buy_fixed_income(ana.client_id, house_of(sim, ana, 3), salary)

    full = sim.get_profession_page(ana.client_id).mechanic
    assert full.kind == "banker"
    assert full.status is MechanicStatus.LOCKED
    assert [c.years for c in full.cdbs] == [1, 2, 3]
    assert all(c.cap == salary and c.applied == salary for c in full.cdbs)
    # O vencimento de cada CDB é o que o bloco usa para dizer quando um teto abre
    maturities = [c.maturity_date for c in full.cdbs]
    assert maturities == sorted(maturities)
    assert len(set(maturities)) == 3


def test_the_exporter_has_no_action_that_undoes_the_lock():
    actions = {cls for cls in ExporterAction.__subclasses__()}

    assert actions == {LockExchange, SetExportMix}
