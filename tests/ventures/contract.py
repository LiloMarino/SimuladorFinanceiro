"""O que um tipo de entidade-jogador entrega para passar pelo contrato da parte comum."""

from __future__ import annotations

from abc import ABC, abstractmethod
from collections.abc import Mapping
from decimal import Decimal
from typing import Any, ClassVar
from uuid import UUID

import pytest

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
    # O ticker da entidade que o teste funda
    ticker: ClassVar[str]
    # Quem perde o comando em assembleia fica um tempo sem fundar outra do tipo
    deposed_waits_to_found: ClassVar[bool]

    @abstractmethod
    def market(self, sim: Simulation) -> VentureMarket[Any]:
        """A parte comum do livro do tipo na partida carregada."""

    @abstractmethod
    def found(
        self, sim: Simulation, founder: PlayerDTO, capital: Decimal
    ) -> Venture[Any, Any]:
        """Funda uma entidade com `founder` no comando e `capital` integralizado por ele."""

    def stop_business(self, monkeypatch: pytest.MonkeyPatch) -> None:
        """Para o negócio do dia do tipo, que troca dinheiro com quem está fora da sala: o
        contrato confere a conta entre a sala, a entidade e o formador."""
        del monkeypatch

    def assets_bought_at_founding(self, venture: Venture[Any, Any]) -> Decimal:
        """O que a fundação já gastou do capital no que a entidade precisa para operar."""
        del venture
        return Decimal(0)

    def give_cash(self, sim: Simulation, client_id: UUID, amount: Decimal) -> None:
        move_cash(sim._engine, client_id, amount)
