"""A memória de uma estatal mês a mês: a política de cada mês, o porte efetivo e o que acumula sobre ele."""

from collections.abc import Callable, Sequence
from datetime import date
from decimal import Decimal

from backend.core.enum import DividendPolicy
from backend.features.state_companies import gdp

# Os pontos em que a política de dividendos da estatal muda no histórico de ordens, em ordem
type PolicyStamp = tuple[tuple[date, DividendPolicy], ...]


class PolicyPath[T]:
    """
    O caminho da estatal desde o primeiro mês: `series[k]` é o acumulado depois de k meses
    (`series[0]` é o ponto de partida) e `sizes[k]` o porte efetivo depois deles. Cada mês
    nasce da política em vigor nele; o caminho vale enquanto o histórico de ordens dá a
    mesma política a cada mês guardado, e `sync` descarta a partir do primeiro mês que a
    ordem nova mudou.
    """

    def __init__(self, start: T):
        self.stamp: PolicyStamp = ()
        self.policies: list[DividendPolicy] = []
        self.sizes: list[Decimal] = [Decimal(1)]
        self.series: list[T] = [start]

    @property
    def months(self) -> int:
        return len(self.policies)

    def sync(
        self,
        stamp: PolicyStamp,
        policies_of: Callable[[int], Sequence[DividendPolicy]],
    ) -> None:
        """Com o histórico mudado, mantém os meses que a política de agora ainda reproduz; `policies_of(n)` dá a dos n primeiros meses."""
        if stamp == self.stamp:
            return
        self.stamp = stamp
        fresh = policies_of(self.months)
        keep = next(
            (
                index
                for index, (old, new) in enumerate(
                    zip(self.policies, fresh, strict=True)
                )
                if old != new
            ),
            self.months,
        )
        del self.policies[keep:]
        del self.sizes[keep + 1 :]
        del self.series[keep + 1 :]

    def extend(
        self,
        policies: Sequence[DividendPolicy],
        step: Callable[[T, int, Decimal], T],
    ) -> None:
        """Soma os meses seguintes; `step(anterior, mês, porte)` dá o acumulado de cada um, e o primeiro mês tem ordem 0."""
        for policy in policies:
            month = self.months
            size = gdp.next_size(self.sizes[-1], policy)
            self.series.append(step(self.series[-1], month, size))
            self.sizes.append(size)
            self.policies.append(policy)
