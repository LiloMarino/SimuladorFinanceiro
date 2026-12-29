"""
O eleitorado em grupos: o que cada grupo quer, o perfil de cada partido, o apoio e a
rejeição de cada partido em cada grupo e o voto que sai deles. É o contrato em que a
aprovação, as ações de campanha, as promessas e o 2º turno se apoiam. Tudo aqui é
função pura sobre números; o estado da partida guarda o resultado.
"""

import random
from collections.abc import Iterable, Mapping
from dataclasses import dataclass
from datetime import date
from decimal import ROUND_HALF_UP, Decimal

from backend.core.enum import (
    GroupReading,
    GroupVerdict,
    MeasureKind,
    VoterGroup,
    VoterValue,
)

G = VoterGroup
V = VoterValue

HUNDRED = Decimal(100)
ZERO = Decimal(0)

# Fatia de cada grupo no eleitorado
WEIGHTS: dict[VoterGroup, Decimal] = {
    G.INVESTORS: Decimal("0.08"),
    G.ENTREPRENEURS: Decimal("0.12"),
    G.FORMAL_WORKERS: Decimal("0.35"),
    G.PUBLIC_SERVANTS: Decimal("0.10"),
    G.RETIREES: Decimal("0.20"),
    G.WELFARE: Decimal("0.15"),
}

# Quanto cada grupo quer cada valor, de -1 (rejeita) a +1 (quer)
POSITIONS: dict[VoterGroup, dict[VoterValue, Decimal]] = {
    G.INVESTORS: {
        V.FREE_MARKET: Decimal(1),
        V.SOCIAL_JUSTICE: Decimal(-1),
        V.STABILITY: Decimal("0.5"),
        V.DEVELOPMENT: Decimal("0.3"),
        V.SAVER_PROTECTION: Decimal("0.5"),
        V.PUBLIC_SERVICE: Decimal("-0.5"),
    },
    G.ENTREPRENEURS: {
        V.FREE_MARKET: Decimal("0.8"),
        V.SOCIAL_JUSTICE: Decimal("-0.5"),
        V.STABILITY: Decimal("0.3"),
        V.DEVELOPMENT: Decimal(1),
        V.SAVER_PROTECTION: ZERO,
        V.PUBLIC_SERVICE: Decimal("-0.5"),
    },
    G.FORMAL_WORKERS: {
        V.FREE_MARKET: Decimal("-0.2"),
        V.SOCIAL_JUSTICE: Decimal("0.5"),
        V.STABILITY: Decimal("0.6"),
        V.DEVELOPMENT: Decimal("0.5"),
        V.SAVER_PROTECTION: Decimal("0.2"),
        V.PUBLIC_SERVICE: ZERO,
    },
    G.PUBLIC_SERVANTS: {
        V.FREE_MARKET: Decimal("-0.6"),
        V.SOCIAL_JUSTICE: Decimal("0.4"),
        V.STABILITY: Decimal("0.3"),
        V.DEVELOPMENT: ZERO,
        V.SAVER_PROTECTION: Decimal("0.2"),
        V.PUBLIC_SERVICE: Decimal(1),
    },
    G.RETIREES: {
        V.FREE_MARKET: ZERO,
        V.SOCIAL_JUSTICE: Decimal("0.2"),
        V.STABILITY: Decimal(1),
        V.DEVELOPMENT: Decimal("-0.2"),
        V.SAVER_PROTECTION: Decimal(1),
        V.PUBLIC_SERVICE: Decimal("0.3"),
    },
    G.WELFARE: {
        V.FREE_MARKET: Decimal("-0.8"),
        V.SOCIAL_JUSTICE: Decimal(1),
        V.STABILITY: Decimal("0.5"),
        V.DEVELOPMENT: Decimal("0.2"),
        V.SAVER_PROTECTION: Decimal("-0.3"),
        V.PUBLIC_SERVICE: Decimal("0.3"),
    },
}

# Os resultados do governo que mais pesam para cada grupo, na ordem em que pesam
READINGS: dict[VoterGroup, tuple[GroupReading, ...]] = {
    G.INVESTORS: (
        GroupReading.STOCKS,
        GroupReading.INFLATION,
        GroupReading.REAL_RATE,
        GroupReading.RISK_PREMIUM,
    ),
    G.ENTREPRENEURS: (GroupReading.REAL_RATE, GroupReading.STOCKS),
    G.FORMAL_WORKERS: (
        GroupReading.INFLATION,
        GroupReading.REAL_RATE,
        GroupReading.UNEMPLOYMENT,
    ),
    G.PUBLIC_SERVANTS: (GroupReading.INFLATION, GroupReading.CAPITAL_GAINS_TAX),
    G.RETIREES: (GroupReading.INFLATION, GroupReading.REAL_RATE),
    G.WELFARE: (GroupReading.INFLATION, GroupReading.UNEMPLOYMENT),
}

# Margem de erro da pesquisa em pontos: cresce nos grupos menores, de amostra menor
TOTAL_MARGIN = 3
MARGINS: dict[VoterGroup, int] = {
    G.INVESTORS: 11,
    G.ENTREPRENEURS: 9,
    G.FORMAL_WORKERS: 5,
    G.PUBLIC_SERVANTS: 10,
    G.RETIREES: 7,
    G.WELFARE: 8,
}

# Bandeiras: 3 por partido, e Mercado livre e Justiça social não andam juntas
FLAGS_PER_PARTY = 3
EXCLUSIVE = frozenset({V.FREE_MARKET, V.SOCIAL_JUSTICE})

# Perfil de 0 a 100: o valor que o partido não defende fica no neutro, a bandeira no
# alto; a afinidade conta quanto cada valor está acima do neutro, em bandeiras inteiras
RADAR_NEUTRAL = Decimal(30)
RADAR_FLAG = Decimal(80)
# Pontos de perfil por unidade de efeito da medida aprovada (cortar o day trade em
# 10 pontos move Mercado livre em +6)
RADAR_PER_EFFECT = Decimal(6)

# Afinidade = 20 + 12 x a soma das posições do grupo nas bandeiras, nunca abaixo de 0
AFFINITY_BASE = Decimal(20)
AFFINITY_PER_POSITION = Decimal(12)

# Pontos de apoio por gasto de campanha, em cada grupo: R$ 8 mil num mês dão
# √8000 ÷ 64 = 1,4 ponto. Rende pela raiz, então dobrar a verba não dobra o apoio
SQRT_DIVISOR = Decimal(64)

# A sobra do caixa do partido vira propaganda com metade da força da verba:
# R$ 16 mil parados rendem √16000 ÷ 128 = 0,99 ponto
LEFTOVER_DIVISOR = Decimal(128)

# Os indecisos entram na divisão de cada grupo como um partido de saldo fixo: com dois
# partidos de saldo 30 e 25, 15 ÷ 70 = 21% do grupo fica indeciso
UNDECIDED_BALANCE = Decimal(15)

# Faixa neutra da satisfação: acima de 55 o grupo aprova o mês, abaixo de 45 reprova e,
# entre as duas, o mês passa em branco
APPROVES_ABOVE = Decimal(55)
REPROVES_BELOW = Decimal(45)
# Mês aprovado: +1 de apoio ao partido do governo e -0,25 de rejeição; mês reprovado:
# -1 de apoio e +0,5 de rejeição
APPROVED_SUPPORT = Decimal(1)
APPROVED_REPAIR = Decimal("0.25")
REPROVED_SUPPORT = Decimal(-1)
REPROVED_REJECTION = Decimal("0.5")
# O apoio que o mandato dá cai pela metade em 3 meses: a cada mês sobra 0,5 ** (1/3)
SUPPORT_MONTHLY_KEEP = Decimal("0.5") ** (Decimal(1) / 3)
# Extinguir um programa com nome soma 5 pontos de rejeição ao partido do governo em cada
# grupo que o programa atendia; o que cai com a verba sem zerá-la não soma nada
PROGRAM_END_REJECTION = Decimal(5)
# O pedido de impeachment de jogador que a casa rejeita soma 5 pontos de rejeição ao partido
# que pediu, em cada grupo que ainda aprova o presidente
REJECTED_REQUEST_REJECTION = Decimal(5)

# O que cada tipo de medida avança ou recua nos valores, por passo de referência; o
# passo no sentido contrário (subir o que a tabela corta) tem o efeito inverso
EFFECT_STEPS: dict[MeasureKind, Decimal] = {
    MeasureKind.STOCK_PROFIT_RATE: Decimal("0.05"),
    MeasureKind.DAY_TRADE_RATE: Decimal("0.10"),
    MeasureKind.STOCK_EXEMPTION: Decimal(20000),
    MeasureKind.FIXED_INCOME_TABLE: Decimal("0.05"),
    MeasureKind.LCI_LCA_RATE: Decimal("0.15"),
    MeasureKind.SECTOR_TAX: Decimal("0.05"),
    # 2 pontos nos impostos sobre consumo, folha e renda das pessoas; 5 no das empresas e
    # na CSLL dos bancos
    MeasureKind.CONSUMPTION_TAX_RATE: Decimal("0.02"),
    MeasureKind.CORPORATE_INCOME_TAX_RATE: Decimal("0.05"),
    MeasureKind.BANK_CSLL_RATE: Decimal("0.05"),
    MeasureKind.PERSONAL_INCOME_TAX_RATE: Decimal("0.02"),
    MeasureKind.PAYROLL_TAX_RATE: Decimal("0.02"),
    # Meio ponto do PIB no auxílio, nas obras e no custeio; 3 pontos nos reajustes
    MeasureKind.WELFARE_SPENDING: Decimal("0.005"),
    MeasureKind.PUBLIC_WORKS: Decimal("0.005"),
    MeasureKind.OPERATING_COST: Decimal("0.005"),
    MeasureKind.SERVANT_RAISE: Decimal("0.03"),
    MeasureKind.RETIREE_RAISE: Decimal("0.03"),
}
EFFECTS: dict[MeasureKind, dict[VoterValue, Decimal]] = {
    # Por corte de 5 pontos no IR do ganho comum
    MeasureKind.STOCK_PROFIT_RATE: {
        V.FREE_MARKET: Decimal(1),
        V.SOCIAL_JUSTICE: Decimal(-1),
        V.DEVELOPMENT: Decimal("0.3"),
    },
    # Por corte de 10 pontos no day trade
    MeasureKind.DAY_TRADE_RATE: {
        V.FREE_MARKET: Decimal(1),
        V.SOCIAL_JUSTICE: Decimal("-0.5"),
    },
    # Por R$ 20 mil a mais na isenção das vendas
    MeasureKind.STOCK_EXEMPTION: {
        V.FREE_MARKET: Decimal("0.5"),
        V.SOCIAL_JUSTICE: Decimal("-0.5"),
        V.SAVER_PROTECTION: Decimal("0.5"),
    },
    # Por corte de 5 pontos no IR da renda fixa
    MeasureKind.FIXED_INCOME_TABLE: {
        V.FREE_MARKET: Decimal("0.5"),
        V.SOCIAL_JUSTICE: Decimal("-0.5"),
        V.SAVER_PROTECTION: Decimal(1),
    },
    # Por 15 pontos de IR em LCI e LCA
    MeasureKind.LCI_LCA_RATE: {
        V.SOCIAL_JUSTICE: Decimal("0.5"),
        V.DEVELOPMENT: Decimal("-0.3"),
        V.SAVER_PROTECTION: Decimal(-1),
    },
    # Por corte de 2 pontos no imposto sobre o consumo
    MeasureKind.CONSUMPTION_TAX_RATE: {
        V.FREE_MARKET: Decimal("0.3"),
        V.SOCIAL_JUSTICE: Decimal("0.5"),
        V.STABILITY: Decimal("-0.3"),
    },
    # Por corte de 5 pontos no IR das empresas
    MeasureKind.CORPORATE_INCOME_TAX_RATE: {
        V.FREE_MARKET: Decimal("0.5"),
        V.SOCIAL_JUSTICE: Decimal("-0.5"),
        V.DEVELOPMENT: Decimal("0.8"),
        V.STABILITY: Decimal("-0.3"),
    },
    # Por corte de 5 pontos na CSLL dos bancos
    MeasureKind.BANK_CSLL_RATE: {
        V.FREE_MARKET: Decimal("0.3"),
        V.SOCIAL_JUSTICE: Decimal("-0.4"),
        V.STABILITY: Decimal("-0.2"),
    },
    # Por corte de 2 pontos no IR médio das pessoas
    MeasureKind.PERSONAL_INCOME_TAX_RATE: {
        V.FREE_MARKET: Decimal("0.5"),
        V.SOCIAL_JUSTICE: Decimal("-0.8"),
        V.STABILITY: Decimal("-0.3"),
    },
    # Por corte de 2 pontos na contribuição sobre a folha
    MeasureKind.PAYROLL_TAX_RATE: {
        V.FREE_MARKET: Decimal("0.3"),
        V.DEVELOPMENT: Decimal("0.5"),
        V.STABILITY: Decimal("-0.3"),
    },
    MeasureKind.SECTOR_EXEMPT: {
        V.FREE_MARKET: Decimal("0.3"),
        V.SOCIAL_JUSTICE: Decimal("-0.5"),
        V.DEVELOPMENT: Decimal(1),
    },
    # Por meio ponto do PIB a mais no auxílio
    MeasureKind.WELFARE_SPENDING: {
        V.SOCIAL_JUSTICE: Decimal(1),
        V.STABILITY: Decimal("-0.5"),
    },
    # Por meio ponto do PIB a mais em custeio
    MeasureKind.OPERATING_COST: {
        V.PUBLIC_SERVICE: Decimal("0.5"),
        V.FREE_MARKET: Decimal("-0.5"),
    },
    # Por 3 pontos de reajuste real dos servidores
    MeasureKind.SERVANT_RAISE: {V.PUBLIC_SERVICE: Decimal(1)},
    # Por 3 pontos de reajuste real das aposentadorias
    MeasureKind.RETIREE_RAISE: {V.SOCIAL_JUSTICE: Decimal("0.5")},
    # Por meio ponto do PIB a mais em obras
    MeasureKind.PUBLIC_WORKS: {V.DEVELOPMENT: Decimal(1)},
}
# O agrado direto de uma medida de gasto a quem recebe o dinheiro, por passo de referência;
# vai além dos valores que ela move
DIRECT: dict[MeasureKind, dict[VoterGroup, Decimal]] = {
    # O corte de imposto agrada a quem o paga: o consumo pesa no bolso de quem tem renda
    # baixa, o IR das pessoas em quem tem renda alta
    MeasureKind.CONSUMPTION_TAX_RATE: {
        G.WELFARE: Decimal("1.0"),
        G.FORMAL_WORKERS: Decimal("0.8"),
        G.RETIREES: Decimal("0.5"),
    },
    MeasureKind.CORPORATE_INCOME_TAX_RATE: {G.ENTREPRENEURS: Decimal("1.0")},
    MeasureKind.BANK_CSLL_RATE: {
        G.INVESTORS: Decimal("0.5"),
        G.ENTREPRENEURS: Decimal("0.3"),
    },
    MeasureKind.PERSONAL_INCOME_TAX_RATE: {
        G.INVESTORS: Decimal("0.8"),
        G.ENTREPRENEURS: Decimal("0.5"),
        G.FORMAL_WORKERS: Decimal("0.5"),
        G.PUBLIC_SERVANTS: Decimal("0.5"),
    },
    MeasureKind.PAYROLL_TAX_RATE: {
        G.FORMAL_WORKERS: Decimal("0.8"),
        G.ENTREPRENEURS: Decimal("0.5"),
    },
    MeasureKind.OPERATING_COST: {G.PUBLIC_SERVANTS: Decimal("0.5")},
    MeasureKind.WELFARE_SPENDING: {G.WELFARE: Decimal("1.5")},
    MeasureKind.SERVANT_RAISE: {G.PUBLIC_SERVANTS: Decimal("0.5")},
    MeasureKind.RETIREE_RAISE: {G.RETIREES: Decimal(1)},
    MeasureKind.PUBLIC_WORKS: {
        G.ENTREPRENEURS: Decimal("0.5"),
        G.FORMAL_WORKERS: Decimal("0.5"),
    },
}
# Na tabela, o passo positivo de cada tipo: corte de alíquota, teto maior, imposto novo
_CUT_IS_POSITIVE = frozenset(
    {
        MeasureKind.STOCK_PROFIT_RATE,
        MeasureKind.DAY_TRADE_RATE,
        MeasureKind.FIXED_INCOME_TABLE,
        MeasureKind.CONSUMPTION_TAX_RATE,
        MeasureKind.CORPORATE_INCOME_TAX_RATE,
        MeasureKind.BANK_CSLL_RATE,
        MeasureKind.PERSONAL_INCOME_TAX_RATE,
        MeasureKind.PAYROLL_TAX_RATE,
    }
)


@dataclass(frozen=True)
class Standing:
    """O que um grupo acha de um partido, de 0 a 100."""

    support: Decimal
    rejection: Decimal

    @property
    def balance(self) -> Decimal:
        """O saldo é o que decide o voto: apoio menos rejeição."""
        return self.support - self.rejection


@dataclass(frozen=True)
class GroupVote:
    """Em cada 100 eleitores do grupo, quantos votariam em cada partido."""

    shares: dict[int, Decimal]
    undecided: Decimal


@dataclass(frozen=True)
class Vote:
    groups: dict[VoterGroup, GroupVote]
    # Em cada 100 eleitores do país: a soma dos grupos pelo peso de cada um
    total: dict[int, Decimal]
    undecided: Decimal


def is_valid_flags(values: Iterable[VoterValue]) -> bool:
    flags = list(values)
    chosen = set(flags)
    return (
        len(flags) == FLAGS_PER_PARTY
        and len(chosen) == FLAGS_PER_PARTY
        and not EXCLUSIVE.issubset(chosen)
    )


def shared_flags(a: Iterable[VoterValue] | None, b: Iterable[VoterValue] | None) -> int:
    """Quantas bandeiras os dois lados têm em comum."""
    return len(set(a or ()) & set(b or ()))


def initial_radar(flags: Iterable[VoterValue] | None) -> dict[VoterValue, Decimal]:
    """O perfil na fundação; sem bandeiras, neutro em tudo."""
    chosen = set(flags or ())
    return {v: RADAR_FLAG if v in chosen else RADAR_NEUTRAL for v in V}


def clamp(value: Decimal, low: Decimal = ZERO, high: Decimal = HUNDRED) -> Decimal:
    return max(low, min(high, value))


def affinity_weight(score: Decimal) -> Decimal:
    """Quanto do valor o partido defende, em bandeiras: neutro é 0, bandeira é 1."""
    return (score - RADAR_NEUTRAL) / (RADAR_FLAG - RADAR_NEUTRAL)


def affinity(group: VoterGroup, radar: Mapping[VoterValue, Decimal]) -> Decimal:
    """A proximidade entre o que o grupo quer e o perfil do partido."""
    positions = POSITIONS[group]
    total = sum(
        (positions[v] * affinity_weight(score) for v, score in radar.items()),
        ZERO,
    )
    return max(ZERO, AFFINITY_BASE + AFFINITY_PER_POSITION * total)


def campaign_points(amount: Decimal) -> Decimal:
    """Pontos de apoio que um gasto de `amount` rende em cada grupo."""
    return amount.sqrt() / SQRT_DIVISOR if amount > 0 else ZERO


def leftover_points(amount: Decimal) -> Decimal:
    """Pontos de apoio que a sobra do caixa do partido rende em cada grupo."""
    return amount.sqrt() / LEFTOVER_DIVISOR if amount > 0 else ZERO


def campaign_amount(points: Decimal) -> Decimal:
    """A verba de um mês que rende `points` de apoio: o caminho de volta de `campaign_points`."""
    return (points * SQRT_DIVISOR) ** 2 if points > 0 else ZERO


def standing(
    group: VoterGroup,
    radar: Mapping[VoterValue, Decimal],
    campaign: Decimal,
    rejection: Decimal,
) -> Standing:
    """O apoio parte da afinidade e soma a campanha; a rejeição vem guardada."""
    return Standing(
        support=clamp(affinity(group, radar) + campaign),
        rejection=rejection,
    )


def program_groups(kind: MeasureKind) -> tuple[VoterGroup, ...]:
    """Os grupos que recebem o dinheiro do programa: os do agrado direto da medida de gasto."""
    return tuple(DIRECT.get(kind, {}))


def add_rejection(current: Decimal, amount: Decimal) -> Decimal:
    """A rejeição sobe com promessa descumprida e mês reprovado, até 100."""
    return clamp(current + amount)


def repair_rejection(current: Decimal, amount: Decimal) -> Decimal:
    """A rejeição só cai por reparação, até zero; o tempo sozinho não a mexe."""
    return clamp(current - amount)


def group_vote(balances: Mapping[int, Decimal]) -> GroupVote:
    """A fatia de cada partido no grupo é proporcional ao saldo positivo dele."""
    positive = {pid: max(ZERO, b) for pid, b in balances.items()}
    total = sum(positive.values(), ZERO) + UNDECIDED_BALANCE
    return GroupVote(
        shares={pid: b * HUNDRED / total for pid, b in positive.items()},
        undecided=UNDECIDED_BALANCE * HUNDRED / total,
    )


def vote(standings: Mapping[int, Mapping[VoterGroup, Standing]]) -> Vote:
    """O voto de cada grupo e o total, somado pelo peso de cada grupo."""
    groups = {
        g: group_vote({pid: s[g].balance for pid, s in standings.items()}) for g in G
    }
    return combine(groups)


def restrict(result: Vote, finalists: Iterable[int]) -> Vote:
    """
    O voto só entre os finalistas: em cada grupo, os eleitores de quem saiu se dividem
    entre os finalistas e os indecisos na mesma proporção em que estes já estão.
    """
    kept = list(finalists)
    groups = {}
    for g, gv in result.groups.items():
        shares = {pid: gv.shares.get(pid, ZERO) for pid in kept}
        total = sum(shares.values(), ZERO) + gv.undecided
        scale = HUNDRED / total if total > 0 else ZERO
        groups[g] = GroupVote(
            shares={pid: s * scale for pid, s in shares.items()},
            undecided=gv.undecided * scale if total > 0 else HUNDRED,
        )
    return combine(groups)


def merge(
    result: Vote,
    leaders: Mapping[int, int],
    weights: Mapping[VoterGroup, Decimal] = WEIGHTS,
) -> Vote:
    """
    O voto com cada partido de `leaders` somado ao líder dele: a chapa federada recebe a
    fatia dos dois partidos em cada grupo, e o partido que segue deixa de aparecer sozinho.
    """
    groups = {}
    for g, gv in result.groups.items():
        shares: dict[int, Decimal] = {}
        for pid, share in gv.shares.items():
            target = leaders.get(pid, pid)
            shares[target] = shares.get(target, ZERO) + share
        groups[g] = GroupVote(shares=shares, undecided=gv.undecided)
    return combine(groups, weights)


def combine(
    groups: dict[VoterGroup, GroupVote],
    weights: Mapping[VoterGroup, Decimal] = WEIGHTS,
) -> Vote:
    """
    O total a partir do voto de cada grupo, somado pelo peso do grupo: o do país por
    padrão, ou o de um estado ou região quando `weights` é a mistura do lugar.
    """
    parties = {pid for gv in groups.values() for pid in gv.shares}
    total = {
        pid: sum(
            (weights[g] * gv.shares.get(pid, ZERO) for g, gv in groups.items()), ZERO
        )
        for pid in parties
    }
    undecided = sum((weights[g] * gv.undecided for g, gv in groups.items()), ZERO)
    return Vote(groups=groups, total=total, undecided=undecided)


def month_verdict(satisfaction: Decimal) -> GroupVerdict:
    """Se o grupo aprova, reprova ou fica neutro no fechamento do mês."""
    if satisfaction > APPROVES_ABOVE:
        return GroupVerdict.APPROVES
    if satisfaction < REPROVES_BELOW:
        return GroupVerdict.REPROVES
    return GroupVerdict.NEUTRAL


def remember_month(
    support: Decimal, rejection: Decimal, verdict: GroupVerdict
) -> tuple[Decimal, Decimal]:
    """
    O que o mês do governo deixa para o partido do presidente num grupo: o apoio que já
    havia perde parte pelo tempo e soma ou tira 1 conforme o veredito; a rejeição
    repara no mês aprovado e sobe no reprovado.
    """
    kept = support * SUPPORT_MONTHLY_KEEP
    match verdict:
        case GroupVerdict.APPROVES:
            return kept + APPROVED_SUPPORT, repair_rejection(rejection, APPROVED_REPAIR)
        case GroupVerdict.REPROVES:
            return kept + REPROVED_SUPPORT, add_rejection(rejection, REPROVED_REJECTION)
        case GroupVerdict.NEUTRAL:
            return kept, rejection


def published(
    exact: Decimal, margin: int, seed: int, day: date, key: str, party_id: int
) -> Decimal:
    """
    O número sorteado para a pesquisa: o exato com um erro sorteado pela semente da
    partida, dentro da margem. A mesma pesquisa sai igual para todos e em toda
    retomada.
    """
    rng = random.Random(f"{seed}:{day.isoformat()}:{key}:{party_id}")
    error = max(-margin, min(margin, rng.gauss(0, margin / 2)))
    return clamp(exact + Decimal(str(round(error, 2))))


def sector_tax_steps(distance: Decimal, general: Decimal | None) -> Decimal:
    """
    Os passos de uma medida de alíquota de setor, na direção da isenção (1 passo): acima
    da geral anda `distância ÷ 0,05` passos ao contrário; abaixo, anda a fração do IR
    geral que o desconto tira (geral de 15% e setor a 7,5% são 0,5 passo). `general` é a
    alíquota geral do dia da proposta.
    """
    if distance > 0:
        return -distance / EFFECT_STEPS[MeasureKind.SECTOR_TAX]
    if distance == 0 or not general:
        return ZERO
    return min(-distance, general) / general


def measure_steps(
    kind: MeasureKind, value: Decimal | None, before: Decimal | None
) -> Decimal:
    """Quantos passos de referência a medida anda, no sentido positivo da tabela."""
    # A medida de estatal não anda nenhum valor do eleitor
    if kind.is_state_measure:
        return ZERO
    if kind is MeasureKind.SECTOR_EXEMPT:
        return Decimal(1)
    if kind is MeasureKind.SECTOR_TAX:
        return sector_tax_steps(value or ZERO, before)
    change = (value or ZERO) - (before or ZERO)
    return (-change if kind in _CUT_IS_POSITIVE else change) / EFFECT_STEPS[kind]


def measure_effects(
    kind: MeasureKind, value: Decimal | None, before: Decimal | None
) -> dict[VoterValue, Decimal]:
    """O quanto a medida avança (positivo) ou recua cada valor."""
    if kind.is_state_measure:
        return {}
    steps = measure_steps(kind, value, before)
    # A alíquota do setor anda pela tabela da isenção: para a frente abaixo da geral, ao contrário acima dela
    table = EFFECTS[
        MeasureKind.SECTOR_EXEMPT if kind is MeasureKind.SECTOR_TAX else kind
    ]
    return {v: effect * steps for v, effect in table.items()}


def reaction(group: VoterGroup, effects: Mapping[VoterValue, Decimal]) -> Decimal:
    """Quanto o grupo quer o que a medida faz: a posição dele em cada valor vezes o que a medida move."""
    positions = POSITIONS[group]
    return sum((positions[v] * effect for v, effect in effects.items()), ZERO)


def measure_reaction(
    group: VoterGroup, kind: MeasureKind, value: Decimal | None, before: Decimal | None
) -> Decimal:
    """Quanto o grupo quer a medida: o que ela faz nos valores mais o agrado direto de quem recebe o gasto."""
    direct = DIRECT.get(kind, {}).get(group, ZERO)
    return reaction(
        group, measure_effects(kind, value, before)
    ) + direct * measure_steps(kind, value, before)


def radar_moves(
    kind: MeasureKind, value: Decimal | None, before: Decimal | None
) -> dict[VoterValue, Decimal]:
    """Quanto a medida aprovada move o perfil do partido do governo, em pontos inteiros."""
    moves = {}
    for v, effect in measure_effects(kind, value, before).items():
        points = (effect * RADAR_PER_EFFECT).quantize(Decimal(1), ROUND_HALF_UP)
        if points != 0:
            moves[v] = points
    return moves
