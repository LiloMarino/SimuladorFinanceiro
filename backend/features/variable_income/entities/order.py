import uuid
from abc import ABC
from dataclasses import dataclass, field
from datetime import UTC, date, datetime
from decimal import Decimal

from backend.core.dto.order import AttachedExitDTO, OrderDTO
from backend.core.enum import (
    OrderAction,
    OrderOwner,
    OrderStatus,
    OrderType,
    PlayerKind,
    TriggerDirection,
)
from backend.core.runtime.simulation_manager import SimulationManager
from backend.core.runtime.user_manager import UserManager

# Dono das ordens da liquidez do mercado simulado, que não é um jogador
MARKET_CLIENT_ID: uuid.UUID = uuid.uuid5(uuid.NAMESPACE_DNS, "__MARKET__")
# Dono da escada de compra e venda que o formador de mercado põe em volta do valor justo da cota
MARKET_MAKER_CLIENT_ID: uuid.UUID = uuid.uuid5(uuid.NAMESPACE_DNS, "__FUND_MAKER__")
# Dono da ordem de venda da oferta pública das cotas de uma gestora
FUND_ISSUER_CLIENT_ID: uuid.UUID = uuid.uuid5(uuid.NAMESPACE_DNS, "__FUND_ISSUER__")

# Os donos sintéticos, o apelido que cada um mostra no livro de ofertas e o tipo de dono
SYNTHETIC_OWNERS: dict[uuid.UUID, tuple[str, OrderOwner]] = {
    MARKET_CLIENT_ID: ("Mercado", OrderOwner.MARKET),
    MARKET_MAKER_CLIENT_ID: ("Formador de mercado", OrderOwner.FUND_MAKER),
    FUND_ISSUER_CLIENT_ID: ("Oferta pública", OrderOwner.FUND_ISSUER),
}

# A recusa da saída anexada (alvo e proteção) fora dos tipos de ordem que a aceitam
ATTACHED_EXIT_ORDER_TYPE_REFUSAL = (
    "Alvo e proteção só acompanham ordem a mercado ou limitada"
)


@dataclass(kw_only=True)
class Order(ABC):
    """Representa uma ordem de compra ou venda executada ou pendente."""

    client_id: uuid.UUID
    ticker: str
    size: Decimal
    action: OrderAction
    # O dia da partida em que a ordem nasceu; created_at é o relógio real e só ordena a fila
    placed_on: date
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    remaining: Decimal = field(init=False)
    created_at: datetime = field(default_factory=lambda: datetime.now(UTC))
    status: OrderStatus = OrderStatus.PENDING
    # Ordem enviada por uma estratégia: o aviso dela é o do registro da estratégia
    automatic: bool = False
    # O que já executou: a sobra cancelada zera `remaining` sem entrar aqui
    executed: Decimal = Decimal(0)
    # Soma de quantidade x preço das execuções, para o preço médio
    notional: float = 0.0
    # Ordem alavancada: a venda pode passar do que o jogador tem (venda a descoberto) e a compra
    # pode levar empréstimo (margem); só a boleta pessoal, com a confirmação do jogador, liga
    leveraged: bool = False
    # Das ações que a ordem alavancada vende, as que o jogador tem e ela segura reservadas
    held_shares: Decimal = Decimal(0)
    # O que a compra sem margem segura do caixa: o preço reservado x a quantidade, menos a garantia
    # da venda a descoberto que a recompra solta; cada execução devolve a fatia dela
    reserved_cash: Decimal = Decimal(0)
    # O par de saída (OCO) que a ordem forma com a irmã: as duas pernas têm o mesmo `group_id`
    group_id: str | None = None
    # A saída (alvo e proteção) que a ordem de entrada arma conforme executa; nula nas demais
    attached_exit: AttachedExitDTO | None = None
    # O tanto da execução que fecha posição que o jogador já tinha (ações em carteira, na venda;
    # venda a descoberto, na compra): só o que passa disso abre a posição que a saída protege
    exit_covered: Decimal = Decimal(0)
    # O tanto já executado e o tanto já armado na saída anexada: o par cresce com a diferença
    exit_filled: Decimal = Decimal(0)
    exit_armed: Decimal = Decimal(0)
    # O par de saída que a ordem armou, enquanto ele viver no livro
    exit_pair: "tuple[LimitOrder, StopOrder] | None" = None
    # O tipo da ordem que originou esta: o stop que dispara vira ordem a mercado ou limitada e
    # leva o tipo dele; nula nas ordens que nascem como são
    origin_type: OrderType | None = None

    def __post_init__(self):
        self.remaining = self.size

    def to_dto(self) -> OrderDTO:
        nickname, owner, color = self._owner()
        return OrderDTO(
            id=self.id,
            player_nickname=nickname,
            player_color=color,
            owner=owner,
            action=self.action,
            order_type=self.order_type,
            limit_price=self._listed_price(),
            trigger_price=None,
            trigger_direction=None,
            size=self.size,
            remaining=self.remaining,
            status=self.status,
            placed_on=self.placed_on,
            group_id=self.group_id,
            attached_exit=self.attached_exit,
        )

    @property
    def order_type(self) -> OrderType:
        return OrderType.MARKET

    @property
    def executed_as(self) -> OrderType:
        """O tipo que a execução grava: o da ordem de origem quando há, senão o da própria."""
        return self.origin_type or self.order_type

    def _listed_price(self) -> float | None:
        """O preço limite que a ordem mostra; a mercado não tem."""
        return None

    def _owner(self) -> tuple[str, OrderOwner, str | None]:
        """O apelido, o tipo de dono e a cor da paleta de quem pôs a ordem."""
        synthetic = SYNTHETIC_OWNERS.get(self.client_id)
        if synthetic is not None:
            return (*synthetic, None)
        fund_name = SimulationManager.find_fund_name(self.client_id)
        if fund_name is not None:
            return fund_name, OrderOwner.FUND, None
        player = UserManager.get_player(self.client_id)
        if player is None:
            return "Unknown", OrderOwner.PLAYER, None
        owner = OrderOwner.BOT if player.kind == PlayerKind.BOT else OrderOwner.PLAYER
        return player.nickname, owner, UserManager.get_player_color(player.id)


@dataclass(kw_only=True)
class MarketOrder(Order):
    # Compra por valor: o dinheiro que ainda pode ser gasto; cada execução desconta o que custou
    budget: Decimal | None = None
    # O maior preço por unidade que a compra paga: executa o que houver até ele e o resto some
    price_cap: float | None = None


@dataclass(kw_only=True)
class LimitOrder(Order):
    price: float
    # Como taker, executa ao preço da própria ordem, e não ao da ordem do livro que ela casa
    fills_at_own_price: bool = False
    # O preço por unidade que a reserva segura quando difere do da ordem: no par de saída, a
    # reserva mora no alvo e vale o maior preço entre as duas pernas
    reserve_price: float | None = None

    @property
    def reserved_price(self) -> float:
        """O preço por unidade que a reserva da ordem segura."""
        return self.price if self.reserve_price is None else self.reserve_price

    @property
    def order_type(self) -> OrderType:
        return OrderType.LIMIT

    def _listed_price(self) -> float | None:
        return self.price


@dataclass(kw_only=True)
class StopOrder(Order):
    """Ordem armada: espera o preço tocar o gatilho e então vira a mercado, ou limitada se tem `price`.

    A reserva (caixa na compra, ações na venda) é feita no envio e dura até executar
    ou ser cancelada.
    """

    trigger_price: float
    # O preço limite da ordem em que o stop limitado se transforma; nulo no stop a mercado
    price: float | None = None
    # O lado do gatilho, decidido no envio pelo preço de então
    direction: TriggerDirection | None = None

    @property
    def reserved_price(self) -> float:
        """Stop limitado reserva o preço limite; o stop a mercado, o gatilho."""
        return self.trigger_price if self.price is None else self.price

    @property
    def order_type(self) -> OrderType:
        return OrderType.STOP if self.price is None else OrderType.STOP_LIMIT

    def _listed_price(self) -> float | None:
        return self.price

    def to_dto(self) -> OrderDTO:
        return (
            super()
            .to_dto()
            .model_copy(
                update={
                    "trigger_price": self.trigger_price,
                    "trigger_direction": self.direction,
                }
            )
        )
