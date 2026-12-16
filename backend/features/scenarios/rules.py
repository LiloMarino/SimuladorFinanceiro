"""
As regras de um cenário: tudo fica fixo, menos o nome da partida e as ajudas de tela
(modo Especialista). O número de jogadores e de bots não é regra e fica livre.
"""

from backend.core import repository
from backend.core.dto.preset import RULE_GROUP_FIELDS
from backend.core.dto.scenario import ScenarioDTO
from backend.core.dto.simulation import SimulationSettingsDTO
from backend.core.enum import PresetRuleGroup
from backend.core.exceptions.http_exceptions import BadRequestError
from backend.core.runtime.settings_manager import SettingsManager

FREE_GROUPS = frozenset({PresetRuleGroup.ASSISTANCES})
LOCKED_GROUPS = tuple(group for group in RULE_GROUP_FIELDS if group not in FREE_GROUPS)


def scenario_settings(
    scenario: ScenarioDTO, current: SimulationSettingsDTO
) -> SimulationSettingsDTO:
    """
    As regras do cenário sobre os padrões, com o nome e as ajudas de agora. Levanta
    ValidationError quando as regras do cenário não valem mais.
    """
    rules = SettingsManager.rules_of(scenario.config, current.name)
    free = {
        field: getattr(current, field)
        for group in FREE_GROUPS
        for field in RULE_GROUP_FIELDS[group]
    }
    return rules.model_copy(update={**free, "scenario_id": scenario.id})


def changed_groups(
    scenario: ScenarioDTO, settings: SimulationSettingsDTO
) -> list[PresetRuleGroup]:
    """Os grupos de regra fixos em que `settings` difere do cenário."""
    expected = SettingsManager.rules_of(scenario.config, settings.name)
    return [
        group
        for group in LOCKED_GROUPS
        if any(
            getattr(expected, field) != getattr(settings, field)
            for field in RULE_GROUP_FIELDS[group]
        )
    ]


def ensure_scenario_rules(settings: SimulationSettingsDTO) -> None:
    """Recusa as regras de partida em cenário que mudaram algo fixo; sem cenário, passa."""
    if settings.scenario_id is None:
        return
    scenario = repository.scenario.get(settings.scenario_id)
    if scenario is None:
        raise BadRequestError("Cenário não encontrado. Escolha o cenário de novo.")
    if changed_groups(scenario, settings):
        raise BadRequestError(
            f"As regras do cenário {scenario.name} são fixas: só o nome da partida e as ajudas de tela mudam."
        )
