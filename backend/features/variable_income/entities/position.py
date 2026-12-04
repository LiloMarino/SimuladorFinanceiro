from dataclasses import dataclass, field
from decimal import Decimal

from backend.core.dto.position import PositionDTO
from backend.core.exceptions import InsufficentPositionError
from backend.core.utils import ratio


@dataclass
class Position:
    """Representa uma posição aberta em um ativo."""

    ticker: str
    size: Decimal = field(default_factory=Decimal)
    reserved: Decimal = field(default_factory=Decimal)
    total_cost: Decimal = field(default_factory=Decimal)
    avg_price: Decimal = field(default_factory=Decimal)

    def update_buy(self, price: Decimal, size: Decimal):
        """Atualiza posição após uma compra."""
        self.total_cost += price * size
        self.size += size
        self.avg_price = self.total_cost / self.size

    def update_sell(self, size: Decimal):
        """Atualiza posição após uma venda."""
        if self.size - size < 0:
            raise InsufficentPositionError()
        self.total_cost -= self.avg_price * size
        self.size -= size
        self.avg_price = (self.total_cost / self.size) if self.size > 0 else Decimal(0)

    def apply_buy(self, price: Decimal, size: Decimal) -> Decimal:
        """Compra que cobre primeiro a posição vendida e abre posição comprada com o que sobra.

        Devolve o ganho realizado ao cobrir: o preço médio da venda menos o preço pago.
        """
        covered = min(size, max(-self.size, Decimal(0)))
        gain = (self.avg_price - price) * covered
        self.total_cost += self.avg_price * covered
        self.size += covered
        opened = size - covered
        self.total_cost += price * opened
        self.size += opened
        self._reprice()
        return gain

    def apply_sell(self, price: Decimal, size: Decimal) -> Decimal:
        """Venda que sai primeiro da posição comprada e abre posição vendida com o que passa dela.

        Devolve o ganho realizado ao vender o que se tinha: o preço menos o custo médio.
        """
        owned = min(size, max(self.size, Decimal(0)))
        gain = (price - self.avg_price) * owned
        self.total_cost -= self.avg_price * owned
        self.size -= owned
        borrowed = size - owned
        self.total_cost -= price * borrowed
        self.size -= borrowed
        self._reprice()
        return gain

    def _reprice(self) -> None:
        """O preço médio é positivo nos dois lados: o custo total e o tamanho têm o mesmo sinal."""
        if self.size == 0:
            self.total_cost = Decimal(0)
            self.avg_price = Decimal(0)
        else:
            self.avg_price = self.total_cost / self.size

    @property
    def is_short(self) -> bool:
        return self.size < 0

    def update_split(self, delta: Decimal):
        """Aplica um desdobramento ou grupamento: o tamanho muda e o custo total fica."""
        self.size += delta
        self.avg_price = (self.total_cost / self.size) if self.size != 0 else Decimal(0)

    def reserve(self, size: Decimal):
        """Reserva parte da posição para ordens em aberto."""
        if self.size - self.reserved < size:
            raise InsufficentPositionError()
        self.reserved += size

    def release(self, size: Decimal):
        """Libera parte da posição reservada."""
        self.reserved = max(Decimal(0), self.reserved - size)

    def to_dto(self, current_price: Decimal) -> PositionDTO:
        current_value = current_price * self.size
        return_value = current_value - self.total_cost
        return PositionDTO(
            ticker=self.ticker,
            size=self.size,
            reserved=self.reserved,
            total_cost=self.total_cost,
            avg_price=self.avg_price,
            current_price=current_price,
            current_value=current_value,
            return_value=return_value,
            return_pct=ratio(return_value, abs(self.total_cost)),
        )
