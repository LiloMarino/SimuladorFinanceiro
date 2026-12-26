"""O dinheiro dos investidores de fora da sala: o bolso, comum a todas as gestoras da partida, que
paga o que o formador de mercado compra delas e recebe de volta o que ele vende.

O dinheiro se divide em grupos (`INVESTOR_GROUPS`), cada um com o próprio aplicado em cotas, e o
tipo da gestora decide quais deles a alcançam."""

from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass, field
from datetime import date
from decimal import ROUND_FLOOR, Decimal

from backend.core import repository
from backend.core.dto.fund import FundInvestorPoolDTO
from backend.core.enum import FundInvestorGroup, FundRiskType
from backend.core.fund_reference import group_weights, reached_groups
from backend.core.periods import MONTHS_PER_YEAR

# O bolso recebe este tanto para cada real que as pessoas e os bots da partida aportam
POOL_PER_CONTRIBUTED = Decimal(2)
# O teto do crescimento ao ano; o piso é zero
MAX_YEARLY_GROWTH = Decimal("0.15")
# As casas em que o banco guarda o bolso: a conta em memória é a mesma que volta na retomada
_STORED = Decimal("0.000001")

# O preço da cota e o dinheiro que um pedido quer de cada grupo
type Claim = tuple[Decimal, Mapping[FundInvestorGroup, Decimal]]


@dataclass(frozen=True)
class QuotaGrant:
    """As cotas que o formador de mercado compra e quanto cada grupo põe nelas."""

    quotas: Decimal
    paid: Mapping[FundInvestorGroup, Decimal] = field(default_factory=dict)


@dataclass(frozen=True)
class GroupMoney:
    """A fatia de um grupo: tudo o que é dele e o que está livre para compra nova."""

    total: Decimal
    free: Decimal


def _split(
    amount: Decimal, weights: Mapping[FundInvestorGroup, Decimal]
) -> dict[FundInvestorGroup, Decimal]:
    """`amount` repartido na proporção de `weights`, nas casas do banco e com a soma exata."""
    total = sum(weights.values(), Decimal(0))
    if amount <= 0 or total <= 0:
        return {}
    shares = {
        group: (amount * weight / total).quantize(_STORED, rounding=ROUND_FLOOR)
        for group, weight in weights.items()
    }
    largest = max(weights, key=lambda group: weights[group])
    shares[largest] += amount - sum(shares.values(), Decimal(0))
    return shares


def split_pool(
    free: Mapping[FundInvestorGroup, Decimal], claims: Sequence[Claim]
) -> list[QuotaGrant]:
    """O que o dinheiro `free` de cada grupo paga de cada pedido.

    O grupo que cobre a soma dos pedidos dá a cada um o que ele quer; faltando, todos levam a
    mesma fração do que pediram àquele grupo. As cotas são inteiras, para baixo, pagas por cada
    grupo na proporção do que ele concedeu.
    """
    wanted: dict[FundInvestorGroup, Decimal] = {}
    for _, claim in claims:
        for group, money in claim.items():
            wanted[group] = wanted.get(group, Decimal(0)) + money
    grants: list[QuotaGrant] = []
    for price, claim in claims:
        granted = {
            group: money
            if wanted[group] <= free[group]
            else free[group] * money / wanted[group]
            for group, money in claim.items()
        }
        total = sum(granted.values(), Decimal(0)).quantize(_STORED)
        quotas = (total / price).to_integral_value(rounding=ROUND_FLOOR)
        cost = (quotas * price).quantize(_STORED, rounding=ROUND_FLOOR)
        grants.append(QuotaGrant(quotas, _split(cost, granted)))
    return grants


class InvestorPool:
    """O bolso de uma partida: o que entrou (`total`), o que cada grupo tem aplicado em cotas
    (`used`) e o que voltou além do aplicado (`returned`): os rendimentos das cotas do formador e
    o lucro das vendas dele.

    O aportado entra pela diferença entre o de agora e o já contado de cada jogador: quem sai da
    partida deixa a parte dele, e a retomada conta só o que é novo. A leitura enxerga o aporte
    ainda não contado sem gravar, e por isso abrir uma tela não muda a partida.

    Os negócios do formador no livro mudam o bolso em memória, e `settle` os grava no fechamento.
    """

    def __init__(
        self,
        simulation_id: int,
        invested: Callable[[], Mapping[int, Decimal]],
        economy: Callable[[date], Decimal],
        income_share: Callable[[], float],
    ) -> None:
        self._simulation_id = simulation_id
        # O aportado de cada pessoa e bot (capital inicial mais o que recebeu), por id de jogador
        self._invested = invested
        # A soma do PIB em 4 trimestres com o IPCA em 12 meses de um dia, em fração ao ano
        self._economy = economy
        # A parte do público de renda no dinheiro de hoje
        self._income_share = income_share
        self._state = repository.fund.investor_pool(
            simulation_id
        ) or FundInvestorPoolDTO(
            total=Decimal(0),
            used=dict.fromkeys(FundInvestorGroup, Decimal(0)),
            returned=Decimal(0),
            counted={},
        )
        # O que o banco tem
        self._saved = self._state

    @property
    def total(self) -> Decimal:
        """O que há no bolso, o aplicado incluído."""
        state = self._current()
        return max(Decimal(0), state.total + state.returned)

    def groups(self) -> dict[FundInvestorGroup, GroupMoney]:
        """A fatia de cada grupo hoje."""
        state = self._current()
        total = max(Decimal(0), state.total + state.returned)
        groups: dict[FundInvestorGroup, GroupMoney] = {}
        for group, weight in group_weights(self._income_share()).items():
            share = (total * weight).quantize(_STORED, rounding=ROUND_FLOOR)
            groups[group] = GroupMoney(
                share, max(Decimal(0), share - state.used[group])
            )
        return groups

    def free(self, risk_type: FundRiskType) -> Decimal:
        """O que o formador de mercado ainda pode gastar numa gestora do tipo."""
        return sum(self._free_of(risk_type).values(), Decimal(0))

    def allot(self, claims: Sequence[Claim]) -> list[QuotaGrant]:
        """O que o dinheiro livre paga de cada pedido, dividido entre eles grupo a grupo."""
        free = {group: money.free for group, money in self.groups().items()}
        return split_pool(free, claims)

    def draw(
        self, risk_type: FundRiskType, quotas: Decimal, price: Decimal
    ) -> QuotaGrant:
        """Até `quotas` cotas a `price` pagas pelos grupos que o tipo alcança, tirando de cada um na proporção do livre."""
        free = self._free_of(risk_type)
        if price > 0:
            affordable = sum(free.values(), Decimal(0)) / price
            quotas = min(quotas, affordable.to_integral_value(rounding=ROUND_FLOOR))
        cost = (quotas * price).quantize(_STORED, rounding=ROUND_FLOOR)
        return QuotaGrant(quotas, _split(cost, free))

    def settle(self) -> None:
        """Grava o que mudou desde a última gravação, com o aportado de agora."""
        current = self._current()
        if current != self._saved:
            self._save(current)

    def close_month(self, today: date) -> None:
        """Na virada do mês o que já tinha entrado cresce 1/12 do PIB mais o IPCA; o aporte do mês entra depois."""
        rate = max(Decimal(0), min(MAX_YEARLY_GROWTH, self._economy(today)))
        gain = max(Decimal(0), self._state.total) * rate / MONTHS_PER_YEAR
        total = (self._state.total + gain).quantize(_STORED)
        self._save(self._state.model_copy(update={"total": total}))
        self.settle()

    def spend(self, paid: Mapping[FundInvestorGroup, Decimal]) -> None:
        """Aplica em cotas novas o que cada grupo pagou."""
        self.settle()
        self._use(paid)
        self._save(self._state)

    def receive(self, amount: Decimal) -> None:
        """O rendimento das cotas do formador de mercado volta para o bolso."""
        returned = (self._state.returned + amount).quantize(_STORED)
        self._save(self._state.model_copy(update={"returned": returned}))

    def maker_bought(self, risk_type: FundRiskType, amount: Decimal) -> None:
        """O formador comprou cotas no mercado: o valor sai dos grupos que o tipo alcança, na proporção do livre.

        A compra do dia a dia é sempre inteira: o que passa do livre se divide pelo peso dos
        grupos, e o aplicado deles fica acima da fatia até o dinheiro voltar.
        """
        amount = amount.quantize(_STORED)
        free = self._free_of(risk_type)
        covered = min(amount, sum(free.values(), Decimal(0)))
        weights = group_weights(self._income_share())
        drawn = _split(covered, free)
        beyond = _split(amount - covered, {group: weights[group] for group in free})
        self._use(
            {
                group: drawn.get(group, Decimal(0)) + beyond.get(group, Decimal(0))
                for group in free
            }
        )

    def maker_sold(self, risk_type: FundRiskType, amount: Decimal) -> None:
        """O formador vendeu cotas: o valor volta aos grupos que o tipo alcança, na proporção do aplicado, e o que passa dele entra em `returned`."""
        amount = amount.quantize(_STORED)
        used = {group: self._state.used[group] for group in reached_groups(risk_type)}
        back = min(amount, sum(used.values(), Decimal(0)))
        self._use({group: -share for group, share in _split(back, used).items()})
        returned = self._state.returned + amount - back
        self._state = self._state.model_copy(update={"returned": returned})

    def _free_of(self, risk_type: FundRiskType) -> dict[FundInvestorGroup, Decimal]:
        groups = self.groups()
        return {group: groups[group].free for group in reached_groups(risk_type)}

    def _use(self, amounts: Mapping[FundInvestorGroup, Decimal]) -> None:
        """Soma `amounts` ao aplicado de cada grupo, em memória."""
        used = dict(self._state.used)
        for group, amount in amounts.items():
            used[group] = max(Decimal(0), used[group] + amount)
        self._state = self._state.model_copy(update={"used": used})

    def _current(self) -> FundInvestorPoolDTO:
        """O bolso com o aportado de agora."""
        counted = dict(self._state.counted)
        new = Decimal(0)
        for player_id, invested in self._invested().items():
            amount = invested.quantize(_STORED)
            new += amount - counted.get(player_id, Decimal(0))
            counted[player_id] = amount
        return self._state.model_copy(
            update={
                "total": self._state.total + new * POOL_PER_CONTRIBUTED,
                "counted": counted,
            }
        )

    def _save(self, state: FundInvestorPoolDTO) -> None:
        self._state = self._saved = state
        repository.fund.save_investor_pool(self._simulation_id, state)
