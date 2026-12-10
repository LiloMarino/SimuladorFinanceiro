"""
A preparação que cada jogador deixa no lobby: fundar um partido, filiar-se ao de outro jogador,
a chapa, o vice e a federação com o partido de outro fundador. Ela vira um evento da partida: os partidos nascem no 1º dia, e a chapa entra
quando a campanha abre.
"""

from dataclasses import dataclass
from datetime import date
from decimal import Decimal
from typing import TypedDict

from backend.core import repository
from backend.core.dto.events.government import GovernmentEventDTO
from backend.core.enum import GovernmentEventType, VoterValue


class PartyIdentityPayload(TypedDict):
    name: str
    abbr: str
    color: str
    flags: list[str]


class PreparedPayload(TypedDict):
    """A preparação de um jogador como vai gravada no evento."""

    user_id: int
    found: PartyIdentityPayload | None
    join_id: int | None
    candidate_id: int | None
    vice_id: int | None
    vice_accepted: bool
    vice_declined_id: int | None
    contribution: str
    federation_partner_id: int | None
    federation_name: str | None
    federation_candidate_id: int | None
    federation_accepted: bool


@dataclass(frozen=True)
class PartyIdentity:
    name: str
    abbr: str
    color: str
    flags: tuple[VoterValue, ...]


@dataclass(frozen=True)
class Prepared:
    """O que um jogador preparou; `found` e `join_id` não vêm juntos."""

    user_id: int
    # A identidade do partido que o jogador funda
    found: PartyIdentity | None = None
    # O fundador em cujo partido o jogador entra
    join_id: int | None = None
    # O candidato da chapa de quem funda: ele mesmo ou um filiado
    candidate_id: int | None = None
    vice_id: int | None = None
    vice_accepted: bool = False
    # O jogador que recusou o convite, ou que aceitou outra chapa; fica até convidar de novo ou retirar
    vice_declined_id: int | None = None
    # A contribuição mensal salva no perfil, com que o jogador nasce no partido
    contribution: Decimal = Decimal(0)
    # A federação que o fundador propôs a outro fundador: o parceiro, o nome e o candidato (de qualquer um dos dois partidos); vale quando o parceiro aceita
    federation_partner_id: int | None = None
    federation_name: str | None = None
    federation_candidate_id: int | None = None
    federation_accepted: bool = False

    def to_payload(self) -> PreparedPayload:
        return {
            "user_id": self.user_id,
            "found": None
            if self.found is None
            else {
                "name": self.found.name,
                "abbr": self.found.abbr,
                "color": self.found.color,
                "flags": [v.value for v in self.found.flags],
            },
            "join_id": self.join_id,
            "candidate_id": self.candidate_id,
            "vice_id": self.vice_id,
            "vice_accepted": self.vice_accepted,
            "vice_declined_id": self.vice_declined_id,
            "contribution": str(self.contribution),
            "federation_partner_id": self.federation_partner_id,
            "federation_name": self.federation_name,
            "federation_candidate_id": self.federation_candidate_id,
            "federation_accepted": self.federation_accepted,
        }

    @classmethod
    def from_payload(cls, data: PreparedPayload) -> "Prepared":
        found = data["found"]
        return cls(
            user_id=data["user_id"],
            found=None
            if found is None
            else PartyIdentity(
                name=found["name"],
                abbr=found["abbr"],
                color=found["color"],
                flags=tuple(VoterValue(v) for v in found["flags"]),
            ),
            join_id=data["join_id"],
            candidate_id=data["candidate_id"],
            vice_id=data["vice_id"],
            vice_accepted=data["vice_accepted"],
            vice_declined_id=data["vice_declined_id"],
            contribution=Decimal(data["contribution"]),
            federation_partner_id=data["federation_partner_id"],
            federation_name=data["federation_name"],
            federation_candidate_id=data["federation_candidate_id"],
            federation_accepted=data["federation_accepted"],
        )


def record(simulation_id: int, day: date, players: list[Prepared]) -> None:
    """Grava a preparação da sala na partida que nasce; sem ninguém preparado, não grava nada."""
    if not players:
        return
    repository.government.insert(
        GovernmentEventDTO(
            simulation_id=simulation_id,
            event_type=GovernmentEventType.PARTIES_PREPARED,
            payload={"players": [p.to_payload() for p in players]},
            event_date=day,
        )
    )
