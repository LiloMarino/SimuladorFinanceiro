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
    CREDIT_PRICE_WIDTH,
    DEPOSIT_MULTIPLE,
    DEPOSIT_SPEED,
    GRADES,
    ISSUANCE_FILL,
    LINES,
    ORIGINATION_SESSIONS,
    PRODUCTS,
    RATE_WIDTH,
)
from backend.features.ventures.room_money import STORED


def price_appeal(adjustment: Decimal) -> Decimal:
    """Quantas vezes a procura de crédito ao juro de mercado existe quando o banco soma
    `adjustment` a ele: 1 no preço de mercado, até 2 bem abaixo e perto de zero bem acima."""
    return 2 / (1 + (adjustment / CREDIT_PRICE_WIDTH).exp())


def credit_cap(base: Decimal, cell: Cell, appeal: Decimal = Decimal(1)) -> Decimal:
    """O maior saldo de crédito que o público de uma linha e nota toma, somando os bancos, ao
    preço que dá a procura `appeal`."""
    line, grade = cell
    share = LINES[line].demand_share * GRADES[grade].demand_share
    return base * CREDIT_DEMAND_MULTIPLE * share * appeal


def credit_offer(
    base: Decimal, cell: Cell, outstanding: Decimal, appeal: Decimal = Decimal(1)
) -> Decimal:
    """Quanto crédito novo a célula pede num pregão, com `outstanding` já emprestado."""
    cap = credit_cap(base, cell, appeal)
    return max(Decimal(0), min(cap / ORIGINATION_SESSIONS, cap - outstanding))


def _split(
    total: Decimal, weights: Sequence[Decimal], limits: Sequence[Decimal]
) -> list[Decimal]:
    """Reparte `total` na proporção dos pesos, sem ninguém passar do próprio limite: o que
    sobra de quem chega a ele volta aos outros."""
    shares = [Decimal(0) for _ in weights]
    active = [index for index, weight in enumerate(weights) if weight > 0]
    remaining = total
    while active:
        total_weight = sum((weights[index] for index in active), Decimal(0))
        full = [
            index
            for index in active
            if remaining * weights[index] / total_weight >= limits[index]
        ]
        if not full:
            for index in active:
                shares[index] = remaining * weights[index] / total_weight
            break
        for index in full:
            shares[index] = limits[index]
            remaining -= limits[index]
        active = [index for index in active if index not in full]
    return shares


def share_credit(
    base: Decimal,
    outstanding: Mapping[Cell, Decimal],
    wishes: Sequence[Mapping[Cell, Decimal]],
    adjustments: Sequence[Decimal],
) -> list[dict[Cell, Decimal]]:
    """O que cada banco empresta, na ordem de `wishes` e de `adjustments`, o juro que cada um
    soma ao de mercado. `outstanding` é o crédito de todos os bancos.

    Cada banco leva no máximo o que quer e o que o público toma ao preço dele, e a célula
    entrega no máximo o que o público toma ao melhor preço entre os que querem emprestar ali.
    Quando isso não cobre a soma, a parte de cada um é proporcional ao que quer vezes a
    procura do preço dele.
    """
    appeals = [price_appeal(adjustment) for adjustment in adjustments]
    granted: list[dict[Cell, Decimal]] = [{} for _ in wishes]
    for cell in dict.fromkeys(cell for wish in wishes for cell in wish):
        lent = outstanding.get(cell, Decimal(0))
        asked = [wish.get(cell, Decimal(0)) for wish in wishes]
        offers = [credit_offer(base, cell, lent, appeal) for appeal in appeals]
        limits = [min(pair) for pair in zip(asked, offers, strict=True)]
        ceiling = max(
            (offer for offer, amount in zip(offers, asked, strict=True) if amount > 0),
            default=Decimal(0),
        )
        if sum(limits, Decimal(0)) <= ceiling:
            shares = limits
        else:
            weights = [a * f for a, f in zip(asked, appeals, strict=True)]
            shares = _split(ceiling, weights, limits)
        for index, wish in enumerate(wishes):
            if cell not in wish:
                continue
            share = shares[index]
            granted[index][cell] = (
                share if share == asked[index] else share.quantize(STORED, ROUND_DOWN)
            )
    return granted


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

    A cada pregão se fecha parte da distância até o que o público quer ter. Ele entra numa
    emissão aos poucos, numa fração do que resta dela, e o resto fica para quem joga. O saque
    sai só da liquidez diária.
    """
    speed = session_share(DEPOSIT_SPEED)
    fill = session_share(ISSUANCE_FILL)
    withdraws = PRODUCTS[product].term_months is None
    flows: list[Decimal] = []
    targets = deposit_targets(base, product, offers)
    for offer, target in zip(offers, targets, strict=True):
        gap = target - offer.balance
        if gap > 0:
            flow = min(gap * speed, offer.room * fill)
        else:
            flow = gap * speed if withdraws else Decimal(0)
        # Em centavos, como o volume da emissão que os jogadores disputam
        flows.append(flow.quantize(CENT, ROUND_DOWN))
    return flows
