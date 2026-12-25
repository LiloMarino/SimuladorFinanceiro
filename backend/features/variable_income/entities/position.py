from dataclasses import dataclass, field
from datetime import date
from decimal import Decimal

from backend.core.dto.position import PositionDTO
from backend.core.exceptions import InsufficentPositionError
from backend.core.utils import format_quantity, ratio


def lent_shares_refusal(lent: Decimal) -> str:
    """O motivo da recusa da venda que só caberia se as ações emprestadas voltassem."""
    return f"{format_quantity(lent)} ações estão emprestadas; peça a devolução."


def covering_shares_refusal(covering: Decimal) -> str:
    """O motivo da recusa da venda que só caberia vendendo as ações presas."""
    return (
        f"{format_quantity(covering)} ações estão presas na opção de compra (call) "
        "que você vendeu; recompre a opção para vendê-las."
    )


@dataclass
class Position:
    """Representa uma posição aberta em um ativo."""

    ticker: str
    size: Decimal = field(default_factory=Decimal)
    reserved: Decimal = field(default_factory=Decimal)
    total_cost: Decimal = field(default_factory=Decimal)
    avg_price: Decimal = field(default_factory=Decimal)
    # Empréstimo ligado: as ações que nenhuma ordem reserva ficam emprestadas, as compradas depois também
    lending: bool = False
    # Pregão em que a devolução pedida entra em vigor; até lá as ações seguem emprestadas
    return_on: date | None = None
    # Ações presas nas opções de compra (call) vendidas, mantidas pela mesa de derivativos
    covering: Decimal = field(default_factory=Decimal)

    @property
    def lent(self) -> Decimal:
        """As ações emprestadas: as que a posição tem fora das reservadas por ordens abertas e das presas."""
        if not self.lending or self.size <= 0:
            return Decimal(0)
        return max(self.size - self.reserved - self.covering, Decimal(0))

    @property
    def free(self) -> Decimal:
        """As ações que dá para vender ou reservar: nem reservadas por ordem aberta, nem emprestadas, nem presas."""
        return max(self.size - self.reserved - self.covering - self.lent, Decimal(0))

    def shortage(self, size: Decimal) -> InsufficentPositionError:
        """O erro de faltar ação livre para `size`; cita as emprestadas quando a devolução bastaria."""
        unreserved = max(self.size - self.reserved, Decimal(0))
        if self.lent > 0 and size <= unreserved - self.covering:
            return InsufficentPositionError(lent_shares_refusal(self.lent))
        if self.covering > 0 and size <= unreserved:
            return InsufficentPositionError(covering_shares_refusal(self.covering))
        return InsufficentPositionError()

    def start_lending(self) -> None:
        self.lending = True
        self.return_on = None

    def ask_return(self, on: date) -> None:
        """A devolução vale a partir do pregão `on`."""
        self.return_on = on

    def end_lending(self) -> None:
        self.lending = False
        self.return_on = None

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
        if self.size <= 0:
            self.end_lending()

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
        # O empréstimo vale enquanto há ações compradas; zerar ou virar vendido o encerra
        if self.size <= 0:
            self.end_lending()

    @property
    def is_short(self) -> bool:
        return self.size < 0

    def update_split(self, delta: Decimal):
        """Aplica um desdobramento ou grupamento: o tamanho muda e o custo total fica."""
        self.size += delta
        self.avg_price = (self.total_cost / self.size) if self.size != 0 else Decimal(0)

    def reserve(self, size: Decimal):
        """Reserva parte da posição para ordens em aberto: só as ações livres."""
        if self.free < size:
            raise self.shortage(size)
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
            covering=self.covering,
            total_cost=self.total_cost,
            avg_price=self.avg_price,
            current_price=current_price,
            current_value=current_value,
            return_value=return_value,
            return_pct=ratio(return_value, abs(self.total_cost)),
        )
