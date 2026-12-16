from fastapi import APIRouter
from pydantic import ValidationError

from backend.core import repository
from backend.core.dto.scenario import (
    ScenarioDTO,
    ScenarioLoadResponse,
    ScenarioSummaryDTO,
)
from backend.core.exceptions.http_exceptions import (
    BadRequestError,
    ConflictError,
    NotFoundError,
)
from backend.core.runtime.settings_manager import SettingsManager
from backend.core.runtime.user_manager import UserManager
from backend.features.scenarios.rules import scenario_settings
from backend.routes.dependencies import CurrentUser, HostVerified
from backend.routes.simulation import notify_settings_changed

scenarios_router = APIRouter(prefix="/api/scenarios", tags=["Scenarios"])


def _scenario(scenario_id: int) -> ScenarioDTO:
    scenario = repository.scenario.get(scenario_id)
    if scenario is None:
        raise NotFoundError("Cenário não encontrado.")
    return scenario


@scenarios_router.get(
    "",
    response_model=list[ScenarioSummaryDTO],
    summary="Listar os cenários",
    description="Os cenários históricos que vêm com o app, do mais fácil ao mais difícil, cada um com a melhor medalha que quem pede já conquistou nele.",
)
def list_scenarios(user: CurrentUser):
    """Lista os cenários com a melhor medalha do jogador."""
    best = repository.scenario.best_medals(user.id)
    return [
        ScenarioSummaryDTO(**scenario.model_dump(), best_medal=best.get(scenario.id))
        for scenario in repository.scenario.list()
    ]


@scenarios_router.get(
    "/{scenario_id}",
    response_model=ScenarioDTO,
    summary="Obter um cenário",
    description="O texto de abertura, as regras e as medalhas de um cenário.",
)
def get_scenario(scenario_id: int, _: CurrentUser):
    """Devolve um cenário."""
    return _scenario(scenario_id)


@scenarios_router.post(
    "/{scenario_id}/load",
    response_model=ScenarioLoadResponse,
    summary="Escolher um cenário",
    description="Troca as regras da nova partida pelas do cenário, que ficam fixas; o nome da partida e as ajudas de tela continuam como estão. O preset aplicado é esquecido. Quem muda de modo perde as equipes. Recusa com 409 enquanto uma partida salva está selecionada. Apenas o host pode executar.",
)
def load_scenario(scenario_id: int, _: HostVerified):
    """Aplica um cenário às regras da nova partida."""
    if SettingsManager.get_selected_simulation_id() is not None:
        raise ConflictError(
            "As regras de uma partida salva não mudam. Remova a seleção para escolher um cenário."
        )
    scenario = _scenario(scenario_id)
    current = SettingsManager.get()
    try:
        settings = scenario_settings(scenario, current)
    except ValidationError as error:
        raise BadRequestError("As regras deste cenário não valem mais.") from error
    SettingsManager.apply_scenario(settings)
    if current.player_grouping != settings.player_grouping:
        UserManager.reset_teams()

    notify_settings_changed(settings)
    return ScenarioLoadResponse(settings=settings, scenario=scenario)
