"""O resultado do concurso do Administrador chega ao jogador por aviso, com o veredito."""

from __future__ import annotations

import pytest

from backend.features.simulation import simulation as simulation_module
from tests.test_administrator import enrolled_sim
from tests.test_bots import person, room, started  # noqa: F401
from tests.test_clt import turn_of_month

pytestmark = pytest.mark.usefixtures("room")


def sent_results(monkeypatch) -> list[tuple[str, dict, object]]:
    sent: list[tuple[str, dict, object]] = []

    def record(event, payload, *args, to=None, **kwargs):
        sent.append((event, payload, to))

    monkeypatch.setattr(simulation_module, "notify", record)
    return sent


@pytest.mark.parametrize("passed", [True, False])
def test_the_result_of_the_exam_notifies_only_the_player_with_the_verdict(
    monkeypatch, passed
):
    sim, ana = enrolled_sim(monkeypatch, passed=passed)
    sent = sent_results(monkeypatch)

    day = turn_of_month(sim)

    results = [(payload, to) for event, payload, to in sent if event == "exam_result"]
    assert len(results) == 1
    payload, to = results[0]
    assert to == ana.client_id
    assert payload["passed"] is passed
    assert payload["event_date"] == day.isoformat()
