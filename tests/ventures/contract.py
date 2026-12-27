"""O que um tipo de entidade-jogador entrega para passar pelo contrato da parte comum."""

from __future__ import annotations

from abc import ABC, abstractmethod
from collections.abc import Mapping
from decimal import Decimal
from typing import Any, ClassVar
from uuid import UUID

from backend.core.dto.player import PlayerDTO
from backend.features.simulation.simulation import Simulation
from backend.features.ventures.market import VentureMarket
from backend.features.ventures.venture import Venture
from tests.fakes import move_cash


class VentureKit(ABC):
    """Como o teste cria o livro de um tipo, funda, aporta e põe dinheiro na sala.

    O resto do contrato passa pelo `VentureMarket` do livro, igual para todos os tipos.
    """

    # O nome do tipo no relatório do pytest
    name: ClassVar[str]
    # As regras de partida que ligam a expansão do tipo
    match_rules: ClassVar[Mapping[str, object]]

    @abstractmethod
    def market(self, sim: Simulation) -> VentureMarket[Any]:
        """A parte comum do livro do tipo na partida carregada."""

    @abstractmethod
    def found(
        self, sim: Simulation, founder: PlayerDTO, ticker: str
    ) -> Venture[Any, Any]:
        """Funda uma entidade sem capital, com `founder` no comando."""

    def contribute(
        self,
        sim: Simulation,
        venture: Venture[Any, Any],
        player: PlayerDTO,
        cash: Decimal,
    ) -> Decimal:
        return self.market(sim).founding.contribute(venture, player.client_id, cash, {})

    def give_cash(self, sim: Simulation, client_id: UUID, amount: Decimal) -> None:
        move_cash(sim._engine, client_id, amount)
