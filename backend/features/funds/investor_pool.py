"""O dinheiro dos investidores de fora da sala: o bolso, comum a todas as gestoras da partida, que
paga o que o formador de mercado compra na oferta de abertura e na sobra das emissões."""

from collections.abc import Callable, Mapping, Sequence
from datetime import date
from decimal import ROUND_FLOOR, Decimal

from backend.core import repository
from backend.core.dto.fund import FundInvestorPoolDTO
from backend.core.periods import MONTHS_PER_YEAR

# O bolso recebe este tanto para cada real que as pessoas e os bots da partida aportam
POOL_PER_CONTRIBUTED = Decimal(2)
# O teto do crescimento ao ano; o piso é zero
MAX_YEARLY_GROWTH = Decimal("0.15")
# As casas em que o banco guarda o bolso: a conta em memória é a mesma que volta na retomada
_STORED = Decimal("0.000001")


def split_pool(
    available: Decimal, claims: Sequence[tuple[Decimal, Decimal]]
) -> list[Decimal]:
    """As cotas de cada pedido `(cotas, preço)` que `available` paga.

    Cobrindo a soma, cada um leva o que pediu; faltando, todos levam a mesma fração do
    valor pedido, em cotas inteiras para baixo.
    """
    wanted = sum((quotas * price for quotas, price in claims), Decimal(0))
    if wanted <= available:
        return [quotas for quotas, _ in claims]
    return [
        (available * quotas / wanted).to_integral_value(rounding=ROUND_FLOOR)
        for quotas, _ in claims
    ]


class InvestorPool:
    """O bolso de uma partida: o que entrou (`total`), o que o formador já gastou (`used`) e os
    rendimentos que as gestoras pagaram a ele (`returned`).

    O aportado entra pela diferença entre o de agora e o já contado de cada jogador: quem sai da
    partida deixa a parte dele, e a retomada conta só o que é novo. A leitura enxerga o aporte
    ainda não contado sem gravar, e por isso abrir uma tela não muda a partida.
    """

    def __init__(
        self,
        simulation_id: int,
        invested: Callable[[], Mapping[int, Decimal]],
        economy: Callable[[date], Decimal],
    ) -> None:
        self._simulation_id = simulation_id
        # O aportado de cada pessoa e bot (capital inicial mais o que recebeu), por id de jogador
        self._invested = invested
        # A soma do PIB em 4 trimestres com o IPCA em 12 meses de um dia, em fração ao ano
        self._economy = economy
        self._state = repository.fund.investor_pool(
            simulation_id
        ) or FundInvestorPoolDTO(
            total=Decimal(0), used=Decimal(0), returned=Decimal(0), counted={}
        )

    @property
    def total(self) -> Decimal:
        """O que há no bolso, o gasto incluído."""
        state = self._current()
        return max(Decimal(0), state.total + state.returned)

    @property
    def free(self) -> Decimal:
        """O que o formador de mercado ainda pode gastar."""
        state = self._current()
        return max(Decimal(0), state.total - state.used + state.returned)

    def allot(self, claims: Sequence[tuple[Decimal, Decimal]]) -> list[Decimal]:
        """As cotas de cada pedido `(cotas, preço)` que o dinheiro livre paga, divididas entre eles."""
        return split_pool(self.free, claims)

    def settle(self) -> None:
        """Conta o que foi aportado desde a última vez."""
        current = self._current()
        if current != self._state:
            self._save(current)

    def close_month(self, today: date) -> None:
        """Na virada do mês o que já tinha entrado cresce 1/12 do PIB mais o IPCA; o aporte do mês entra depois."""
        rate = max(Decimal(0), min(MAX_YEARLY_GROWTH, self._economy(today)))
        gain = max(Decimal(0), self._state.total) * rate / MONTHS_PER_YEAR
        self._change(total=self._state.total + gain)
        self.settle()

    def spend(self, amount: Decimal) -> None:
        self.settle()
        self._change(used=self._state.used + amount)

    def receive(self, amount: Decimal) -> None:
        """O rendimento das cotas do formador de mercado volta para o bolso."""
        self._change(returned=self._state.returned + amount)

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

    def _change(self, **values: Decimal) -> None:
        self._save(
            self._state.model_copy(
                update={name: value.quantize(_STORED) for name, value in values.items()}
            )
        )

    def _save(self, state: FundInvestorPoolDTO) -> None:
        self._state = state
        repository.fund.save_investor_pool(self._simulation_id, state)
