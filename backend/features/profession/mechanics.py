"""
As mecânicas das profissões: o que cada ação do jogador faz com o estado da mecânica
da profissão dele. Uma profissão com mecânica tem entrada aqui e o tipo do estado em
`STATE_TYPES`; a profissão sem entrada não tem mecânica e não aceita ação.
"""

from collections.abc import Callable
from dataclasses import dataclass
from datetime import date
from typing import Any

from backend.core.dto.profession import (
    AdministratorAction,
    EntrepreneurAction,
    ExporterAction,
    FreelancerAction,
    GraduateAction,
    MechanicAction,
    MechanicState,
    RetireeAction,
    SetOvertime,
    WelfareAction,
)
from backend.core.enum import Profession
from backend.core.exceptions.http_exceptions import ConflictError
from backend.features.economy.growth import MacroMonth
from backend.features.profession.administrator import apply_administrator
from backend.features.profession.clt import set_overtime
from backend.features.profession.entrepreneur import apply_entrepreneur
from backend.features.profession.exporter import apply_exporter
from backend.features.profession.freelancer import apply_freelancer
from backend.features.profession.graduate import apply_graduate
from backend.features.profession.pension import apply_retiree
from backend.features.profession.welfare import apply_welfare


@dataclass(frozen=True)
class Mechanic[S: MechanicState, A: MechanicAction]:
    """A mecânica de uma profissão: o tipo da ação e a regra que valida a ação e devolve o estado novo."""

    action_type: type[A]
    # Recusa a ação que o estado ou o dia não permitem levantando um erro de requisição
    apply: Callable[[S, A, date, MacroMonth], S]


# O estado de cada profissão é o de `STATE_TYPES` e `apply_action` confere o tipo da ação:
# a regra de cada mecânica recebe os dois já no tipo dela
MECHANICS: dict[Profession, Mechanic[Any, Any]] = {
    Profession.ADMINISTRATOR: Mechanic(AdministratorAction, apply_administrator),
    Profession.CLT: Mechanic(SetOvertime, set_overtime),
    Profession.ENTREPRENEUR: Mechanic(EntrepreneurAction, apply_entrepreneur),
    Profession.EXPORTER: Mechanic(ExporterAction, apply_exporter),
    Profession.FREELANCER: Mechanic(FreelancerAction, apply_freelancer),
    Profession.NEW_GRADUATE: Mechanic(GraduateAction, apply_graduate),
    Profession.RETIREE: Mechanic(RetireeAction, apply_retiree),
    Profession.WELFARE: Mechanic(WelfareAction, apply_welfare),
}


def apply_action(
    profession: Profession,
    state: MechanicState,
    action: MechanicAction,
    day: date,
    macro: MacroMonth,
) -> MechanicState:
    """O estado depois da ação, ou o erro de quem a pediu: a profissão sem mecânica e a ação de outra mecânica não passam."""
    mechanic = MECHANICS.get(profession)
    if mechanic is None:
        raise ConflictError("Esta profissão não tem mecânica.")
    if not isinstance(action, mechanic.action_type):
        raise ConflictError("Esta ação não é da mecânica da profissão.")
    return mechanic.apply(state, action, day, macro)
