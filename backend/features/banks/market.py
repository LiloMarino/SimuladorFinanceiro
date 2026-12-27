"""O mercado do público, um por partida e dividido entre os bancos: a procura de crédito e o
bolso que aplica nos títulos. O tamanho dos dois acompanha o que a sala aportou."""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from decimal import ROUND_DOWN, Decimal

from backend.core.enum import BankProduct
from backend.core.money import CENT
from backend.features.banks.balance import Cell
from backend.features.banks.day import session_share
from backend.features.banks.rules import (
    CREDIT_DEMAND_MULTIPLE,
    DEPOSIT_MULTIPLE,
    DEPOSIT_SPEED,
    GRADES,
    LINES,
    ORIGINATION_SESSIONS,
    PRODUCTS,
    RATE_WIDTH,
)
from backend.features.ventures.room_money import STORED


def credit_cap(base: Decimal, cell: Cell) -> Decimal:
    """O maior saldo de crédito que o público de uma linha e nota toma, somando os bancos."""
    line, grade = cell
    share = LINES[line].demand_share * GRADES[grade].demand_share
    return base * CREDIT_DEMAND_MULTIPLE * share


def credit_offer(base: Decimal, cell: Cell, outstanding: Decimal) -> Decimal:
    """Quanto crédito novo a célula pede num pregão, com `outstanding` já emprestado."""
    cap = credit_cap(base, cell)
    return max(Decimal(0), min(cap / ORIGINATION_SESSIONS, cap - outstanding))


def share_credit(
    base: Decimal,
    outstanding: Mapping[Cell, Decimal],
    wishes: Sequence[Mapping[Cell, Decimal]],
) -> list[dict[Cell, Decimal]]:
    """O que cada banco empresta: o que quer, ou, quando a procura da célula não cobre a soma,
    a parte proporcional ao que quer. `outstanding` é o crédito de todos os bancos."""
    wanted: dict[Cell, Decimal] = {}
    for wish in wishes:
        for cell, amount in wish.items():
            wanted[cell] = wanted.get(cell, Decimal(0)) + amount
    offered = {
        cell: credit_offer(base, cell, outstanding.get(cell, Decimal(0)))
        for cell in wanted
    }
    return [
        {
            cell: amount
            if wanted[cell] <= offered[cell]
            else (offered[cell] * amount / wanted[cell]).quantize(STORED, ROUND_DOWN)
            for cell, amount in wish.items()
        }
        for wish in wishes
    ]


def appetite(product: BankProduct, rate: Decimal) -> Decimal:
    """A fração do bolso de um título que o público quer ter à taxa `rate` (fração do CDI):
    metade na taxa do meio, crescendo com a taxa."""
    distance = (PRODUCTS[product].rate_midpoint - rate) / RATE_WIDTH
    return 1 / (1 + distance.exp())


@dataclass(frozen=True)
class DepositOffer:
    """Um banco disputando o dinheiro do público num título."""

    rate: Decimal
    # O que o público já tem aplicado nele
    balance: Decimal
    # O quanto ainda pode entrar; zero no banco que não está captando
    room: Decimal


def deposit_targets(
    base: Decimal, product: BankProduct, offers: Sequence[DepositOffer]
) -> list[Decimal]:
    """Quanto o público quer ter em cada banco: o total é o da melhor taxa, repartido pelo que
    cada taxa atrai entre os bancos que disputam."""
    competing = [offer.room > 0 or offer.balance > 0 for offer in offers]
    weights = [
        appetite(product, offer.rate) if competes else Decimal(0)
        for offer, competes in zip(offers, competing, strict=True)
    ]
    total_weight = sum(weights, Decimal(0))
    if total_weight <= 0:
        return [Decimal(0) for _ in offers]
    pocket = base * DEPOSIT_MULTIPLE * PRODUCTS[product].pool_share
    total = pocket * max(weights)
    return [total * weight / total_weight for weight in weights]


def deposit_flows(
    base: Decimal, product: BankProduct, offers: Sequence[DepositOffer]
) -> list[Decimal]:
    """O que o público aplica (positivo) ou saca (negativo) de cada banco num pregão.

    A cada pregão se fecha parte da distância até o que o público quer ter. O saque sai só da
    liquidez diária.
    """
    speed = session_share(DEPOSIT_SPEED)
    withdraws = PRODUCTS[product].term_months is None
    flows: list[Decimal] = []
    targets = deposit_targets(base, product, offers)
    for offer, target in zip(offers, targets, strict=True):
        gap = target - offer.balance
        if gap > 0:
            flow = min(gap * speed, offer.room)
        else:
            flow = gap * speed if withdraws else Decimal(0)
        # Em centavos, como o volume da emissão que os jogadores disputam
        flows.append(flow.quantize(CENT, ROUND_DOWN))
    return flows
