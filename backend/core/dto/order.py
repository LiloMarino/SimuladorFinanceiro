from __future__ import annotations

from datetime import date
from decimal import Decimal

from pydantic import model_validator

from backend.core.dto.base import BaseDTO
from backend.core.enum import (
    ExitLegMode,
    OrderAction,
    OrderOwner,
    OrderStatus,
    OrderType,
    TriggerDirection,
)


class ExitLegDTO(BaseDTO):
    """Uma perna da saída anexada: o preço em reais ou o resultado em porcentagem sobre o preço médio."""

    mode: ExitLegMode
    # Em reais é o preço; em porcentagem é o resultado com sinal de lucro: positivo no alvo, negativo na proteção
    value: float


class AttachedExitDTO(BaseDTO):
    """O alvo e a proteção que a ordem de entrada arma assim que executa, com a quantidade executada."""

    target: ExitLegDTO
    protection: ExitLegDTO

    @model_validator(mode="after")
    def legs_on_their_side(self):
        for leg in (self.target, self.protection):
            if leg.mode is ExitLegMode.PRICE and leg.value <= 0:
                raise ValueError("O preço do alvo e o da proteção ficam acima de zero")
        if self.target.mode is ExitLegMode.PERCENT and self.target.value <= 0:
            raise ValueError("O alvo em porcentagem é um ganho, acima de zero")
        if self.protection.mode is ExitLegMode.PERCENT and self.protection.value >= 0:
            raise ValueError("A proteção em porcentagem é uma perda, abaixo de zero")
        return self


class OrderDTO(BaseDTO):
    id: str
    # Quem pôs a ordem: o apelido do jogador, o nome da gestora ou o do dono sintético
    player_nickname: str
    # Chave da paleta do jogador; None para quem não tem cor (bot sem cor, gestora e donos sintéticos)
    player_color: str | None
    owner: OrderOwner
    action: OrderAction
    order_type: OrderType
    status: OrderStatus
    size: Decimal
    remaining: Decimal
    limit_price: float | None
    # Só nas ordens stop: o preço que arma a ordem e o lado em que ela dispara
    trigger_price: float | None
    trigger_direction: TriggerDirection | None
    # O dia da partida em que a ordem foi criada
    placed_on: date
    # Nas duas pernas de uma ordem OCO (alvo e proteção) é o mesmo valor; nulo na ordem avulsa
    group_id: str | None
    # Na ordem de entrada com alvo e proteção: a saída que ela arma ao executar; nulo nas demais
    attached_exit: AttachedExitDTO | None = None
