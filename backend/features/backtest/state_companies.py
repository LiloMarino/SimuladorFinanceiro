"""As estatais da rodada de medição com expansões: duas fundadas no primeiro pregão, uma em cada uma das duas primeiras alavancas."""

from backend.core.enum import StateCompanySize, StateLever
from backend.features.simulation.simulation import Simulation
from backend.features.state_companies.levers import LEVER_NAMES

# A ordem de `LEVER_NAMES` decide as alavancas; o par de cada uma é o primeiro livre
FOUNDED_LEVERS: tuple[StateLever, ...] = tuple(LEVER_NAMES)[:2]
FOUNDED_SIZE = StateCompanySize.MEDIUM


def found_state_companies(sim: Simulation) -> None:
    """
    No primeiro pregão a partida funda as estatais pelo caminho da medida aprovada, de
    porte médio, cada uma com o primeiro par de nome e código livre da alavanca. Mesma
    semente, mesmas estatais: a ordem das alavancas e a dos pares é fixa.
    """
    free = sim.free_state_company_names()
    for lever in FOUNDED_LEVERS:
        sim.found_state_company(free[lever][0], FOUNDED_SIZE, lever)
