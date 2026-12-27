"""A partida salva antes da expansão Empresas abre com ela desligada."""

from __future__ import annotations

from backend.core.dto.simulation import SimulationSettingsDTO
from tests.fakes import simulation_settings


def test_saved_match_without_the_expansion_opens_with_it_off():
    saved = simulation_settings().model_dump(mode="json")
    saved.pop("company_enabled")
    saved.pop("bot_companies")

    settings = SimulationSettingsDTO.model_validate(saved)

    assert settings.company_enabled is False
    assert settings.bot_companies == 0
