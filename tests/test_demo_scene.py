from pathlib import Path
from unittest.mock import MagicMock

from backend.core.enum import IndicatorSeries
from scripts.demo.__main__ import missing_indicators
from scripts.demo.director import Director


def director(*only: str) -> Director:
    return Director(MagicMock(), MagicMock(), Path("frames"), Path("shots"), only)


def play(recording: Director, *scenes: str) -> list[str]:
    """Joga um bloco com as cenas dadas e devolve os passos por que ele passou."""
    steps = []

    def block() -> None:
        for name in scenes:
            with recording.scene(name):
                steps.append(name)
        steps.append("depois das cenas")

    recording.play(scenes, block)
    return steps


def test_block_stops_after_last_requested_scene():
    recording = director("stocks", "time", "guided")

    assert play(recording, "stocks", "fixed-income", "time", "closing") == [
        "stocks",
        "fixed-income",
        "time",
    ]
    assert play(recording, "guided") == ["guided"]
    assert recording.keeps("stocks")
    assert not recording.keeps("fixed-income")


def test_block_runs_to_the_end_when_no_scene_is_requested():
    recording = director()

    assert play(recording, "stocks", "closing") == [
        "stocks",
        "closing",
        "depois das cenas",
    ]
    assert recording.keeps("closing")


def test_missing_indicators_counts_series_of_every_kind():
    present = IndicatorSeries.FOCUS_SELIC.value
    empty = IndicatorSeries.FED_FUNDS.value
    api = MagicMock()
    api.get.return_value.json.return_value = [
        {"key": present, "kind": "EXPECTATION", "start": "2004-11-18"},
        {"key": empty, "kind": "MACRO", "start": None},
    ]

    missing = missing_indicators(api)

    assert present not in missing
    assert empty in missing


def test_album_stops_the_block_and_exports_no_gif():
    recording = director("funds-screens")
    steps = []

    def block() -> None:
        with recording.album("funds-screens"):
            steps.append("funds-screens")
        steps.append("depois do álbum")

    recording.play(("funds-screens",), block)

    assert steps == ["funds-screens"]
    assert recording.scenes == []
    assert recording.keeps("funds-screens")
