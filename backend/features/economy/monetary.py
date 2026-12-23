"""
A política monetária da partida: a janela de cada decisão do Copom, o efeito defasado do juro real na inflação e a credibilidade do Banco Central.
As decisões tomadas ficam no quadro da SELIC; sem nenhuma, a SELIC é a do Banco Central
autônomo e a credibilidade fica cheia. Os números calibram no playtest.
"""

from bisect import bisect_left
from collections.abc import Sequence
from dataclasses import dataclass
from datetime import date, timedelta
from decimal import ROUND_CEILING, ROUND_FLOOR, Decimal
from typing import Protocol

from backend.core.copom import SELIC_STEP, to_step

# A janela da reunião vai 3 pontos para cima e para baixo, qualquer que seja o IPCA (a
# maior alta do Copom desde 1999), e sempre alcança a SELIC da história no dia, por mais
# que ela tenha andado desde a reunião anterior
PRESIDENT_CAP = Decimal("0.03")
# O Banco Central autônomo decide em pontos acima da história, no passo de 0,25, e anda até
# 1 ponto por reunião
AUTONOMOUS_STEP = float(SELIC_STEP) * 100
AUTONOMOUS_CAP = 1.0
# O piso da SELIC é 0%; com o IPCA de 12 meses negativo ele desce a -0,5%, o do Banco
# Central Europeu, e com o IPCA de volta a zero ou mais a reunião seguinte volta a 0%
DEFLATION_SELIC_FLOOR = Decimal("-0.005")

# Degrau mínimo para contar como mudança da SELIC (0.1 ponto); abaixo disso é ruído da série
MIN_COPOM_STEP = Decimal("0.001")

# Cada ponto de juro real abaixo da história soma 0,3 ponto ao IPCA em 12 meses, um ano
# depois. É calibragem do jogo, na ordem da estimativa do Banco Central (0,24 a 0,27 por
# ponto de SELIC). O efeito de cada mês se espalha pelos 12 meses seguintes, com o pico no
# 2º e no 3º trimestres
RATE_INFLATION = 0.3
LAG_MONTHS = 12
QUARTER_WEIGHTS = (0.15, 0.35, 0.35, 0.15)
# Sem credibilidade, o mercado reajusta preço antes: o peso vai para o 1º e o 2º trimestres
HURRIED_WEIGHTS = (0.35, 0.35, 0.2, 0.1)

FULL_CREDIBILITY = 100.0
# Cada reunião com o juro real abaixo do da história e o IPCA acima da meta mais a
# tolerância tira 4 pontos de credibilidade por ponto abaixo da história, até 20; cada
# alta da SELIC, ou juro real na história, devolve 3. A SELIC decide em passos de 0,25 e
# a da história é fracionária: meio passo de diferença ainda é a história
CREDIBILITY_LOSS = 4.0
MAX_CREDIBILITY_LOSS = 20.0
CREDIBILITY_GAIN = 3.0
HISTORY_MARGIN = SELIC_STEP / 2
# Sem credibilidade nenhuma, a dívida paga 2 pontos de prêmio a mais
CREDIBILITY_PREMIUM = Decimal("0.02")


def selic_floor(ipca: Decimal) -> Decimal:
    """O menor valor da SELIC na reunião: abaixo de zero só com o IPCA de 12 meses negativo."""
    return DEFLATION_SELIC_FLOOR if ipca < 0 else Decimal(0)


def cap_window(
    current: Decimal, cap: Decimal, history: Decimal, floor: Decimal
) -> tuple[Decimal, Decimal]:
    """
    Os passos de 0,25 que a reunião alcança: a SELIC guardada é a efetiva (13,65% com a meta
    em 13,75%), fora da grade, e a janela fica nos passos dentro de `cap` dela, sem passar
    de `floor`. A janela sempre inclui o passo mais próximo da SELIC da história no dia.
    """
    low = ((current - cap) / SELIC_STEP).quantize(
        Decimal(1), ROUND_CEILING
    ) * SELIC_STEP
    high = ((current + cap) / SELIC_STEP).quantize(Decimal(1), ROUND_FLOOR) * SELIC_STEP
    history_step = to_step(history)
    return max(floor, min(low, history_step)), max(high, history_step)


def within_cap(
    wanted: Decimal, current: Decimal, cap: Decimal, history: Decimal, floor: Decimal
) -> Decimal:
    """A taxa pedida no passo de 0,25 mais próximo dentro da janela da reunião."""
    low, high = cap_window(current, cap, history, floor)
    return max(low, min(high, to_step(wanted)))


def autonomous_decision(wanted: float, held: float) -> float:
    """
    Os pontos de SELIC acima da história que o Banco Central autônomo fixa na reunião: o
    pedido no passo de 0,25 mais próximo, a até `AUTONOMOUS_CAP` dos pontos que já vigoravam.
    """
    stepped = round(wanted / AUTONOMOUS_STEP) * AUTONOMOUS_STEP
    return max(held - AUTONOMOUS_CAP, min(held + AUTONOMOUS_CAP, stepped))


def lag_weights(credibility: float) -> tuple[float, ...]:
    """O peso de cada um dos 12 meses de defasagem, do 1º ao 12º; somam 1."""
    hurry = (FULL_CREDIBILITY - credibility) / FULL_CREDIBILITY
    quarters = [
        (1 - hurry) * calm + hurry * hurried
        for calm, hurried in zip(QUARTER_WEIGHTS, HURRIED_WEIGHTS, strict=True)
    ]
    return tuple(quarter / 3 for quarter in quarters for _ in range(3))


def rate_inflation_points(gaps: Sequence[Decimal], credibility: float) -> float:
    """
    Os pontos de IPCA em 12 meses que o juro real soma no mês seguinte. `gaps` é o juro
    real da partida menos o da história em cada mês fechado, do mais antigo ao mais
    novo, em fração; o mais novo pesa como defasagem de 1 mês. Credibilidade baixa
    multiplica o efeito, até o dobro em zero.
    """
    weights = lag_weights(credibility)
    recent = list(reversed(gaps[-LAG_MONTHS:]))
    points = sum(
        -float(gap) * 100 * weight for gap, weight in zip(recent, weights, strict=False)
    )
    multiplier = 1 + (FULL_CREDIBILITY - credibility) / FULL_CREDIBILITY
    return RATE_INFLATION * points * multiplier


def next_credibility(
    credibility: float,
    real_rate: Decimal,
    history_real_rate: Decimal,
    ipca: Decimal,
    target: Decimal,
    tolerance: Decimal,
    *,
    raised: bool,
) -> float:
    """
    A credibilidade depois de uma reunião, de 0 a 100. O juro real da partida abaixo do
    da história com o IPCA em 12 meses acima da meta mais a tolerância custa caro; subir
    a SELIC ou manter o juro real da história devolve um pouco por vez.
    """
    below = history_real_rate - real_rate
    if below > HISTORY_MARGIN and not raised:
        if ipca > target + tolerance:
            credibility -= min(
                MAX_CREDIBILITY_LOSS, CREDIBILITY_LOSS * float(below) * 100
            )
    else:
        credibility += CREDIBILITY_GAIN
    return round(max(0.0, min(FULL_CREDIBILITY, credibility)), 2)


def credibility_premium(credibility: float) -> Decimal:
    """O prêmio de risco que a dívida paga a mais pela credibilidade perdida, em fração."""
    lost = Decimal(str((FULL_CREDIBILITY - credibility) / FULL_CREDIBILITY))
    return CREDIBILITY_PREMIUM * lost


@dataclass(frozen=True)
class SelicDecision:
    """A SELIC anual que uma reunião fixou (fração) e a credibilidade depois dela; valem do dia seguinte."""

    day: date
    selic: Decimal
    credibility: float


class Monetary(Protocol):
    """
    A SELIC que o governo fixou e a credibilidade em cada dia, desde o primeiro dia em
    que alguma decisão vale; SELIC nula é a do Banco Central autônomo.
    """

    def first_day(self) -> date | None: ...

    def selic_on(self, day: date) -> Decimal | None: ...

    def credibility_on(self, day: date) -> float: ...

    def last_before(self, day: date) -> SelicDecision | None: ...


class SelicBoard:
    """
    As decisões das reuniões em ordem. Cada uma vale a partir do dia seguinte ao da
    reunião, porque os preços do dia saem antes de o governo agir nele. Lê sem trava:
    a lista das decisões cresce antes da dos dias.
    """

    def __init__(self) -> None:
        self._decisions: list[SelicDecision] = []
        self._days: list[date] = []

    def record(self, decision: SelicDecision) -> None:
        self._decisions.append(decision)
        self._days.append(decision.day)

    def clear(self) -> None:
        self._days = []
        self._decisions = []

    def first_day(self) -> date | None:
        return self._days[0] + timedelta(days=1) if self._days else None

    def decisions(self) -> list[SelicDecision]:
        return list(self._decisions)

    def last_before(self, day: date) -> SelicDecision | None:
        index = bisect_left(self._days, day)
        return self._decisions[index - 1] if index else None

    def selic_on(self, day: date) -> Decimal | None:
        last = self.last_before(day)
        return None if last is None else last.selic

    def credibility_on(self, day: date) -> float:
        last = self.last_before(day)
        return FULL_CREDIBILITY if last is None else last.credibility


class AutonomousBank:
    """O Banco Central autônomo: nenhuma SELIC fixada e credibilidade cheia."""

    def first_day(self) -> date | None:
        return None

    def selic_on(self, day: date) -> Decimal | None:
        return None

    def credibility_on(self, day: date) -> float:
        return FULL_CREDIBILITY

    def last_before(self, day: date) -> SelicDecision | None:
        return None
