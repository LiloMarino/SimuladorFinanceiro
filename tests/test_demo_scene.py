from pathlib import Path
from unittest.mock import MagicMock

import pytest

from backend.core.enum import IndicatorSeries
from scripts.demo.__main__ import missing_indicators
from scripts.demo.director import Director, SceneRecorded


def director(only: str | None) -> Director:
    return Director(MagicMock(), MagicMock(), Path("frames"), Path("shots"), only)


def test_script_stops_after_requested_scene():
    recording = director("stocks")

    with recording.scene("lobby"):
        pass
    with pytest.raises(SceneRecorded), recording.scene("stocks"):
        pass

    assert [scene.name for scene in recording.scenes] == ["lobby", "stocks"]
    assert not recording.keeps("lobby")
    assert recording.keeps("stocks")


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
