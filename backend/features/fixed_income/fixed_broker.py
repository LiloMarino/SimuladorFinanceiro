from __future__ import annotations

import logging
import threading
from collections import defaultdict
from collections.abc import Callable
from dataclasses import dataclass
from datetime import date, timedelta
from decimal import ROUND_HALF_EVEN, Decimal
from typing import TYPE_CHECKING, Protocol
from uuid import UUID

from backend.core import repository
from backend.core.decorators.transactional_method import after_commit
from backend.core.dto.events.fixed_income import (
    FixedIncomeEventDTO,
)
from backend.core.dto.fixed_income_asset import FixedIncomeAssetDTO
from backend.core.enum import CashflowEventType, FixedIncomeEventType, FixedIncomeType
from backend.core.exceptions import InsufficentCashError
from backend.core.exceptions.http_exceptions import (
    ConflictError,
    NotFoundError,
    UnprocessableEntityError,
)
from backend.core.money import CENT
from backend.core.runtime.event_manager import EventManager
from backend.core.runtime.user_manager import UserManager
from backend.core.utils import format_money, next_business_day
from backend.core.utils.lazy_dict import LazyDict
from backend.features.fixed_income.accrual import (
    DEBENTURE_TYPES,
    RedemptionBreakdown,
)
from backend.features.fixed_income.entities.fixed_income_position import (
    FixedIncomePosition,
)
from backend.features.fixed_income.liquidity import cover_order, redeemable_today
from backend.features.fixed_income.quotes import FixedIncomeQuotes
from backend.features.tax_policy import DEFAULT_TAX_POLICY, TaxPolicy

if TYPE_CHECKING:
    from backend.features.simulation.simulation_engine import SimulationEngine

logger = logging.getLogger(__name__)

# O saldo em US$ vai ao evento com a precisão da coluna: o centavo de dólar vale mais de R$ 0,02
MICRO_DOLLAR = Decimal("0.000001")


def _event_amount(position: FixedIncomePosition, units: Decimal) -> Decimal:
    """O `amount` do resgate: reais em centavos, ou US$ com a precisão da coluna na conta em dólar."""
    return units.quantize(
        MICRO_DOLLAR if position.marked_by_dollar else CENT, ROUND_HALF_EVEN
    )


def issuer_payment(breakdown: RedemptionBreakdown) -> Decimal:
    """O que o emissor de dentro da partida paga no resgate: o líquido ao dono e o imposto."""
    return breakdown.net + _withheld(breakdown)


def _withheld(breakdown: RedemptionBreakdown) -> Decimal:
    """O que o resgate retém em IR e IOF: o bruto menos o líquido que vai ao caixa."""
    return (breakdown.gross - breakdown.net).quantize(CENT, ROUND_HALF_EVEN)


@dataclass(frozen=True)
class LostTitle:
    """Um título que saiu da carteira porque o emissor quebrou: o que valia e o aplicado."""

    asset: FixedIncomeAssetDTO
    asset_id: int
    value: Decimal
    applied: Decimal
    applied_since: date


@dataclass(frozen=True)
class CoverSale:
    """Um título vendido pela cobertura automática e o líquido que ele mandou ao caixa."""

    asset: FixedIncomeAssetDTO
    net: Decimal


def load_fixed_assets(
    simulation_id: int, client_id: UUID, until: date
) -> dict[UUID, FixedIncomePosition]:
    """
    Reconstrói as posições em aberto a partir dos eventos, até o dia `until`.

    Repete a ordem do jogo ao vivo: em cada dia útil, primeiro o rendimento do
    dia (o tick) e depois as compras e os resgates daquele dia, na ordem em que
    aconteceram. O título que chega por transferência entra como uma compra do valor que veio. O `amount` do resgate é o que saiu do título; um resgate em ou
    depois do vencimento fecha a posição inteira, como o vencimento ao vivo. Na conta
    em dólar o `amount` da compra é em reais e o do resgate, em US$, cada um com o dólar
    do dia no `fx_rate`; o IOF do câmbio é o da política padrão, que nenhuma medida muda.
    """
    player_id = UserManager.get_player_id(client_id)

    assets: dict[UUID, FixedIncomeAssetDTO] = {}
    trades: dict[
        UUID, dict[date, list[tuple[FixedIncomeEventType, Decimal, Decimal | None]]]
    ] = defaultdict(lambda: defaultdict(list))
    for asset, event in repository.fixed_income.get_events(simulation_id, player_id):
        assets[asset.asset_uuid] = asset
        trades[asset.asset_uuid][event.event_date].append(
            (event.event_type, event.amount, event.fx_rate)
        )

    positions: dict[UUID, FixedIncomePosition] = {}
    for asset_uuid, trades_by_day in trades.items():
        position: FixedIncomePosition | None = None
        day = min(trades_by_day)
        while day <= until:
            if position is not None:
                position.accrue(day)
            for event_type, amount, fx_rate in trades_by_day.get(day, []):
                if event_type in (
                    FixedIncomeEventType.BUY,
                    FixedIncomeEventType.TRANSFER_IN,
                ):
                    # A compra na conta em dólar guarda o dólar do dia em que entrou
                    quotes = FixedIncomeQuotes(dollar=fx_rate or Decimal(1))
                    if position is None:
                        position = FixedIncomePosition.open(
                            assets[asset_uuid], amount, day, quotes
                        )
                    else:
                        position.invest(amount, quotes)
                elif event_type is FixedIncomeEventType.LIQUIDATION:
                    position = None
                # O pagamento do FGC é de um título que já saiu da carteira
                elif (
                    position is not None
                    and event_type is not FixedIncomeEventType.SETTLEMENT
                ):
                    if day >= position.redemption_date:
                        position = None
                    else:
                        position.withdraw(amount)
                        if position.current_value.quantize(CENT, ROUND_HALF_EVEN) <= 0:
                            position = None
            day = next_business_day(day)

        if position is not None:
            positions[asset_uuid] = position

    return positions


class SecurityIssuer(Protocol):
    """O emissor de dentro da partida, que tem o volume limitado e o caixa movido a cada compra
    e resgate. O título de fora passa por ele sem efeito."""

    def issues(self, asset: FixedIncomeAssetDTO) -> bool: ...

    def on_sale(
        self, client_id: UUID, asset: FixedIncomeAssetDTO, value: Decimal
    ) -> None:
        """Reserva o volume e recebe o dinheiro, ou recusa a compra com uma exceção."""

    def on_repayment(self, asset: FixedIncomeAssetDTO, gross: Decimal) -> bool:
        """Paga o bruto que sai da carteira: o líquido ao dono e o imposto. Falso quando o
        emissor quebrou e o título virou valor a receber: a carteira já não o tem."""
        ...

    def on_transfer(self, source: UUID, target: UUID) -> None:
        """Os títulos de uma conta passaram a outra, e o que ela tem a receber vai junto."""


class FixedBroker:
    """
    Gerenciador de operações e posições de renda fixa.

    Responsável por:
    - Executar compras de ativos de renda fixa (buy) com validação de saldo, vencimento e teto
    - Resgatar títulos de liquidez diária em qualquer pregão (redeem)
    - Manter posições dos players com cache lazy carregado do banco
    - Aplicar juros diários em todas as posições ativas
    - Processar vencimento de ativos e creditar valores ao player
    - Registrar eventos de renda fixa (BUY, REDEEM)
    """

    def __init__(self, simulation_engine: SimulationEngine, lock: threading.RLock):
        self._simulation_engine = simulation_engine
        self._lock = lock
        self._assets: LazyDict[UUID, dict[UUID, FixedIncomePosition]] = LazyDict(
            lambda client_id: load_fixed_assets(
                simulation_engine.simulation_id,
                client_id,
                simulation_engine.current_date,
            )
        )
        # O id da linha do título vale enquanto a partida existe: o uuid leva o id da partida
        self._asset_ids: dict[UUID, int] = {}
        # Os emissores de dentro da partida; cada título é de no máximo um deles
        self._issuers: list[SecurityIssuer] = []

    # Quanto da renda fixa de liquidez diária a conta tem bloqueado como garantia de operação
    # alavancada: o bloqueio é um valor da conta, e o resgate só alcança o que passa dele
    blocked_source: Callable[[UUID], Decimal] | None = None

    def register_issuer(self, issuer: SecurityIssuer) -> None:
        self._issuers.append(issuer)

    def issuer_of(self, asset: FixedIncomeAssetDTO) -> SecurityIssuer | None:
        """O emissor de dentro da partida que emitiu o título; nulo no título de fora."""
        return next((i for i in self._issuers if i.issues(asset)), None)

    def _asset_id(self, asset: FixedIncomeAssetDTO) -> int:
        """O id da linha do título; o banco só é consultado na primeira vez que o título aparece."""
        asset_id = self._asset_ids.get(asset.asset_uuid)
        if asset_id is None:
            created_id = repository.fixed_income.get_or_create_asset(
                self._simulation_engine.simulation_id, asset
            )

            # A memória guarda o id com a linha já confirmada: o rollback desfaz a linha nova
            def remember() -> None:
                self._asset_ids.setdefault(asset.asset_uuid, created_id)

            after_commit(remember)
            asset_id = created_id
        return asset_id

    def forget(self, client_id: UUID) -> None:
        """A próxima leitura da conta vem do banco."""
        with self._lock:
            self._assets.pop(client_id, None)

    def get_fixed_positions(self, client_id: UUID) -> dict[UUID, FixedIncomePosition]:
        with self._lock:
            return self._assets[client_id]

    def daily_total(self, client_id: UUID) -> Decimal:
        """O líquido que os títulos de liquidez diária mandam ao caixa se vendidos hoje: o teto do que se bloqueia."""
        today = self._simulation_engine.current_date
        quotes = self._simulation_engine.fixed_quotes()
        policy = self._simulation_engine.tax_policy_on(today)
        with self._lock:
            positions = list(self._assets[client_id].values())
        return sum(
            (
                net
                for p in positions
                if p.asset.daily_liquidity
                and (net := redeemable_today(p, today, policy, quotes)) is not None
            ),
            Decimal(0),
        )

    def blocked(self, client_id: UUID) -> Decimal:
        """O bloqueio em vigor, limitado ao que a renda fixa de liquidez diária ainda vale."""
        if self.blocked_source is None:
            return Decimal(0)
        return min(self.blocked_source(client_id), self.daily_total(client_id))

    def unblocked_room(self, client_id: UUID) -> Decimal:
        """O quanto da renda fixa de liquidez diária o resgate alcança: o total menos o bloqueado."""
        return max(Decimal(0), self.daily_total(client_id) - self.blocked(client_id))

    def buy(self, client_id: UUID, asset: FixedIncomeAssetDTO, value: Decimal):
        self._invest(client_id, asset, value, paid=True)

    def grant(self, client_id: UUID, asset: FixedIncomeAssetDTO, value: Decimal):
        """O título de graça: a mesma posição e o mesmo registro da compra, sem o débito do caixa."""
        self._invest(client_id, asset, value, paid=False)

    def _invest(
        self, client_id: UUID, asset: FixedIncomeAssetDTO, value: Decimal, *, paid: bool
    ):
        if value <= 0:
            raise UnprocessableEntityError(
                "Valor do investimento deve ser maior que zero"
            )

        with self._lock:
            today = self._simulation_engine.current_date
            if today >= asset.maturity_date:
                raise ConflictError(
                    f"Ativo {asset.name} já venceu em {asset.maturity_date}"
                )
            if asset.offered_until is not None and today > asset.offered_until:
                left_on = asset.offered_until + timedelta(days=1)
                raise ConflictError(f"A oferta saiu do catálogo em {left_on:%d/%m/%Y}")

            positions = self._assets[client_id]
            if asset.player_cap is not None:
                applied = (
                    positions[asset.asset_uuid].total_applied
                    if asset.asset_uuid in positions
                    else Decimal(0)
                )
                room = max(asset.player_cap - applied, Decimal(0))
                if value > room:
                    raise UnprocessableEntityError(
                        f"Seu teto nesta oferta é {format_money(asset.player_cap)} "
                        f"e você já aplicou {format_money(applied)}: "
                        f"cabem mais {format_money(room)}."
                    )
            if paid:
                if self._simulation_engine.get_cash(client_id) < value:
                    raise InsufficentCashError(
                        f"Saldo insuficiente para investir em {asset.name}"
                    )
                # O volume se confere e se reserva sob o mesmo lock da compra
                if issuer := self.issuer_of(asset):
                    issuer.on_sale(client_id, asset, value)
                self._simulation_engine.add_cash(
                    client_id, -value, CashflowEventType.FIXED_INCOME_INVEST
                )

            quotes = self._simulation_engine.fixed_quotes()
            policy = self._simulation_engine.tax_policy_on(today)
            if asset.asset_uuid in positions:
                positions[asset.asset_uuid].invest(value, quotes, policy)
            else:
                positions[asset.asset_uuid] = FixedIncomePosition.open(
                    asset, value, today, quotes, policy
                )
            marked_by_dollar = positions[asset.asset_uuid].marked_by_dollar

        asset_id = self._asset_id(asset)
        EventManager.push_event(
            FixedIncomeEventDTO(
                simulation_id=self._simulation_engine.simulation_id,
                player_id=UserManager.get_player_id(client_id),
                event_type=FixedIncomeEventType.BUY,
                asset_id=asset_id,
                amount=value,
                fx_rate=quotes.dollar if marked_by_dollar else None,
                event_date=today,
            )
        )
        logger.debug(
            "Investido %.2f em %s (%s)", value, asset.name, asset.investment_type.value
        )

    def _record_interest(self, client_id: UUID, breakdown: RedemptionBreakdown) -> None:
        """O juro realizado no resgate é o rendimento do trecho resgatado, líquido de IOF e IR."""
        self._simulation_engine.record_realized(
            client_id,
            "interest",
            breakdown.yield_amount - breakdown.iof - breakdown.income_tax,
        )

    def _repay(
        self, asset: FixedIncomeAssetDTO, breakdown: RedemptionBreakdown
    ) -> bool:
        issuer = self.issuer_of(asset)
        if issuer is None:
            return True
        return issuer.on_repayment(asset, issuer_payment(breakdown))

    def maturity_breakdown(self, position: FixedIncomePosition) -> RedemptionBreakdown:
        """O resgate do título no vencimento, pela política de impostos do dia dele."""
        return position.breakdown(
            position.redemption_date,
            None,
            self._simulation_engine.tax_policy_on(position.redemption_date),
            self._simulation_engine.fixed_quotes(),
        )

    def redeem(
        self,
        client_id: UUID,
        asset: FixedIncomeAssetDTO,
        net_wanted: Decimal | None,
        *,
        cash_type: CashflowEventType = CashflowEventType.FIXED_INCOME_REDEEM,
        covered_type: CashflowEventType | None = None,
    ) -> bool:
        """
        Resgata de um título de liquidez diária o que o jogador quer receber no
        caixa (`net_wanted`, líquido de IOF e IR). O título entrega esse valor
        mais os impostos; pedir o líquido máximo resgata a posição inteira.
        Sem `net_wanted`, vai tudo o que dá para receber hoje: a posição inteira, ou
        o que passa do bloqueio de garantia.
        Falso quando o emissor quebrou no pedido e nada foi ao caixa.
        """
        if not asset.daily_liquidity:
            raise ConflictError(f"{asset.name} só é resgatado no vencimento")

        if net_wanted is not None:
            net_wanted = net_wanted.quantize(CENT, ROUND_HALF_EVEN)
            if net_wanted <= 0:
                raise UnprocessableEntityError(
                    "Valor do resgate deve ser maior que zero"
                )

        with self._lock:
            today = self._simulation_engine.current_date
            positions = self._assets[client_id]
            position = positions.get(asset.asset_uuid)
            if position is None:
                raise NotFoundError(f"Você não tem posição em {asset.name}")

            policy = self._simulation_engine.tax_policy_on(today)
            quotes = self._simulation_engine.fixed_quotes()
            maximum = position.breakdown(today, None, policy, quotes).net
            if net_wanted is not None and net_wanted > maximum:
                raise UnprocessableEntityError(
                    f"Você pode resgatar até {format_money(maximum)} hoje."
                )
            room = self.unblocked_room(client_id)
            if net_wanted is None:
                net_wanted = min(maximum, room)
            # Com tudo bloqueado, o pedido sem valor também é recusado
            if net_wanted > room or net_wanted <= 0:
                raise UnprocessableEntityError(
                    f"Você pode resgatar até {format_money(room)} hoje: o resto está "
                    "bloqueado como garantia de uma operação alavancada."
                )

            breakdown = position.breakdown(today, net_wanted, policy, quotes)
            # O título perde o bruto na unidade do montante: reais, ou US$ na conta em dólar
            units = position.units_for(breakdown.gross, quotes)
            fx_rate = quotes.dollar if position.marked_by_dollar else None
            # O emissor paga com a posição ainda na carteira: sem caixa, ela inteira vira
            # valor a receber
            if not self._repay(asset, breakdown):
                return False
            if breakdown.full:
                del positions[asset.asset_uuid]
            else:
                position.withdraw(units)
            self._simulation_engine.add_cash(
                client_id, breakdown.net, cash_type, covered_type=covered_type
            )
            self._record_interest(client_id, breakdown)

        asset_id = self._asset_id(asset)
        EventManager.push_event(
            FixedIncomeEventDTO(
                simulation_id=self._simulation_engine.simulation_id,
                player_id=UserManager.get_player_id(client_id),
                event_type=FixedIncomeEventType.REDEEM,
                asset_id=asset_id,
                amount=_event_amount(position, units),
                tax_withheld=_withheld(breakdown),
                fx_rate=fx_rate,
                event_date=today,
            )
        )
        logger.debug(
            "Resgatado %.2f de %s (liquidez diária)", breakdown.net, asset.name
        )
        return True

    def sell_treasury(
        self,
        client_id: UUID,
        asset: FixedIncomeAssetDTO,
        gross: Decimal | None,
        *,
        cash_type: CashflowEventType = CashflowEventType.FIXED_INCOME_REDEEM,
        covered_type: CashflowEventType | None = None,
    ) -> Decimal:
        """
        Vende um título do Tesouro a mercado, em qualquer pregão. `gross` é o valor
        bruto vendido (None vende tudo); o caixa recebe esse valor menos os impostos.
        O evento guarda o equivalente na curva, a fração vendida do montante, e é isso
        que a reconstrução tira do título. Devolve o líquido creditado.
        """
        if asset.investment_type is not FixedIncomeType.TESOURO_DIRETO:
            raise ConflictError(f"{asset.name} não é um título do Tesouro")
        return self._sell_marked(client_id, asset, gross, cash_type, covered_type)

    def sell_debenture(
        self, client_id: UUID, asset: FixedIncomeAssetDTO, gross: Decimal | None
    ) -> Decimal:
        """Vende uma debênture antes do vencimento, pelo preço do dia; `gross` é o valor
        bruto vendido, e sem ele vai o título inteiro. Devolve o líquido creditado."""
        if asset.investment_type not in DEBENTURE_TYPES:
            raise ConflictError(f"{asset.name} não é uma debênture")
        return self._sell_marked(
            client_id, asset, gross, CashflowEventType.FIXED_INCOME_REDEEM, None
        )

    def _sell_marked(
        self,
        client_id: UUID,
        asset: FixedIncomeAssetDTO,
        gross: Decimal | None,
        cash_type: CashflowEventType,
        covered_type: CashflowEventType | None,
    ) -> Decimal:
        """A venda de um título pelo preço do dia."""
        if gross is not None:
            gross = gross.quantize(CENT, ROUND_HALF_EVEN)
            if gross <= 0:
                raise UnprocessableEntityError("Valor da venda deve ser maior que zero")

        with self._lock:
            today = self._simulation_engine.current_date
            positions = self._assets[client_id]
            position = positions.get(asset.asset_uuid)
            if position is None:
                raise NotFoundError(f"Você não tem posição em {asset.name}")

            quotes = self._simulation_engine.fixed_quotes()
            policy = self._simulation_engine.tax_policy_on(today)
            market = position.market_value(today, quotes)
            if gross is not None and gross - market >= CENT:
                raise UnprocessableEntityError(
                    f"Você pode vender até {format_money(market)} hoje."
                )
            # Sobrar menos de um centavo é vender tudo
            if gross is not None and market - gross < CENT:
                gross = None

            breakdown = position.sell_breakdown(today, gross, quotes, policy)
            curve_amount = (breakdown.gross / market * position.current_value).quantize(
                CENT, ROUND_HALF_EVEN
            )
            if breakdown.full:
                del positions[asset.asset_uuid]
            else:
                position.withdraw(curve_amount)
            self._simulation_engine.add_cash(
                client_id, breakdown.net, cash_type, covered_type=covered_type
            )
            self._record_interest(client_id, breakdown)

        asset_id = self._asset_id(asset)
        EventManager.push_event(
            FixedIncomeEventDTO(
                simulation_id=self._simulation_engine.simulation_id,
                player_id=UserManager.get_player_id(client_id),
                event_type=FixedIncomeEventType.REDEEM,
                asset_id=asset_id,
                amount=curve_amount,
                tax_withheld=_withheld(breakdown),
                event_date=today,
            )
        )
        logger.debug("Vendido %.2f de %s (a mercado)", breakdown.net, asset.name)
        return breakdown.net

    def cover_capacity(self, client_id: UUID, include_marked: bool) -> Decimal:
        """O líquido que a cobertura automática alcança hoje: os títulos de `cover_order`, vendidos inteiros."""
        today = self._simulation_engine.current_date
        quotes = self._simulation_engine.fixed_quotes()
        policy = self._simulation_engine.tax_policy_on(today)
        with self._lock:
            order = cover_order(
                self._assets[client_id].values(), today, include_marked, quotes
            )
        reachable = sum(
            (
                net
                for position in order
                if (net := redeemable_today(position, today, policy, quotes))
                is not None
                and net > 0
            ),
            Decimal(0),
        )
        return max(Decimal(0), reachable - self.blocked(client_id))

    def sell_for_cash(
        self,
        client_id: UUID,
        shortfall: Decimal,
        include_marked: bool,
        covered_type: CashflowEventType,
    ) -> list[CoverSale]:
        """
        Vende títulos, na ordem de `cover_order`, até o caixa receber `shortfall`
        líquido; sem o bastante, vende o que dá. Ação do sistema: não passa pela
        trava de operação do jogador. Cada resgate guarda o tipo do débito que cobriu.
        """
        today = self._simulation_engine.current_date
        quotes = self._simulation_engine.fixed_quotes()
        policy = self._simulation_engine.tax_policy_on(today)
        with self._lock:
            order = cover_order(
                self._assets[client_id].values(), today, include_marked, quotes
            )

        sales: list[CoverSale] = []
        remaining = shortfall
        for position in order:
            if remaining <= 0:
                break
            asset = position.asset
            full_net = redeemable_today(position, today, policy, quotes)
            if full_net is None or full_net <= 0:
                continue
            try:
                if asset.investment_type is FixedIncomeType.TESOURO_DIRETO:
                    gross = (
                        None
                        if remaining >= full_net
                        else self._gross_for_net(
                            position, remaining, full_net, today, quotes, policy
                        )
                    )
                    net = self.sell_treasury(
                        client_id,
                        asset,
                        gross,
                        cash_type=CashflowEventType.FIXED_INCOME_AUTO_REDEEM,
                        covered_type=covered_type,
                    )
                else:
                    net = min(remaining, full_net, self.unblocked_room(client_id))
                    if net <= 0:
                        continue
                    if not self.redeem(
                        client_id,
                        asset,
                        net,
                        cash_type=CashflowEventType.FIXED_INCOME_AUTO_REDEEM,
                        covered_type=covered_type,
                    ):
                        continue
            except (NotFoundError, UnprocessableEntityError):
                # A posição mudou entre a ordem e a venda; segue para o próximo título
                continue
            sales.append(CoverSale(asset, net))
            remaining -= net
        return sales

    @staticmethod
    def _gross_for_net(
        position: FixedIncomePosition,
        net: Decimal,
        full_net: Decimal,
        today: date,
        quotes: FixedIncomeQuotes,
        policy: TaxPolicy,
    ) -> Decimal:
        """O bruto a vender para o caixa receber `net`: a fração do mercado, ajustada ao centavo dos impostos."""
        gross = (position.market_value(today, quotes) * net / full_net).quantize(
            CENT, ROUND_HALF_EVEN
        )
        for _ in range(3):
            received = position.sell_breakdown(today, gross, quotes, policy).net
            if received >= net:
                break
            gross += net - received
        return gross

    def transfer_all(self, source: UUID, target: UUID) -> None:
        """Todos os títulos de `source` mudam para a carteira de `target`, sem resgate nem imposto.

        O título chega como uma aplicação do valor que ele tem hoje: o capital aplicado na
        carteira que recebe é esse valor, e o título que ela já tinha do mesmo ativo soma a ele.
        """
        with self._lock:
            today = self._simulation_engine.current_date
            quotes = self._simulation_engine.fixed_quotes()
            source_positions = self._assets[source]
            target_positions = self._assets[target]
            for issuer in self._issuers:
                issuer.on_transfer(source, target)
            moved = list(source_positions.items())
            source_positions.clear()
            for asset_uuid, position in moved:
                units = position.current_value
                # Na conta em dólar o evento guarda reais; a aplicação desconta o IOF do câmbio, e o
                # valor sobe na mesma proporção para o saldo em US$ chegar inteiro
                reais = position.reais_value(quotes)
                if position.marked_by_dollar:
                    reais /= 1 - DEFAULT_TAX_POLICY.fx_iof_rate
                reais = reais.quantize(CENT, ROUND_HALF_EVEN)
                if asset_uuid in target_positions:
                    target_positions[asset_uuid].invest(
                        reais, quotes, DEFAULT_TAX_POLICY
                    )
                else:
                    target_positions[asset_uuid] = FixedIncomePosition.open(
                        position.asset, reais, today, quotes, DEFAULT_TAX_POLICY
                    )
                asset_id = self._asset_id(position.asset)
                for client_id, event_type, amount in (
                    (
                        source,
                        FixedIncomeEventType.TRANSFER_OUT,
                        _event_amount(position, units),
                    ),
                    (
                        target,
                        FixedIncomeEventType.TRANSFER_IN,
                        reais,
                    ),
                ):
                    EventManager.push_event(
                        FixedIncomeEventDTO(
                            simulation_id=self._simulation_engine.simulation_id,
                            player_id=UserManager.get_player_id(client_id),
                            event_type=event_type,
                            asset_id=asset_id,
                            amount=amount,
                            fx_rate=quotes.dollar
                            if position.marked_by_dollar
                            else None,
                            event_date=today,
                        )
                    )

    def seize_all(self, client_id: UUID) -> None:
        """A corretora recolhe todos os títulos da carteira: saem sem resgate, sem imposto e
        sem dinheiro no caixa."""
        with self._lock:
            today = self._simulation_engine.current_date
            quotes = self._simulation_engine.fixed_quotes()
            positions = self._assets[client_id]
            for asset_uuid, position in list(positions.items()):
                # A quebra de um emissor no meio da lista leva os outros títulos dele
                if positions.get(asset_uuid) is not position:
                    continue
                issuer = self.issuer_of(position.asset)
                if issuer and not issuer.on_repayment(
                    position.asset, position.current_value
                ):
                    continue
                EventManager.push_event(
                    FixedIncomeEventDTO(
                        simulation_id=self._simulation_engine.simulation_id,
                        player_id=UserManager.get_player_id(client_id),
                        event_type=FixedIncomeEventType.TRANSFER_OUT,
                        asset_id=self._asset_id(position.asset),
                        amount=_event_amount(position, position.current_value),
                        fx_rate=quotes.dollar if position.marked_by_dollar else None,
                        event_date=today,
                    )
                )
            positions.clear()

    def lose_titles(self, client_id: UUID, asset_uuids: set[str]) -> list[LostTitle]:
        """Tira da carteira os títulos de um emissor que quebrou, com o valor de hoje, e
        devolve o que cada um valia."""
        with self._lock:
            today = self._simulation_engine.current_date
            positions = self._assets[client_id]
            lost: list[LostTitle] = []
            for asset_uuid, position in list(positions.items()):
                if str(asset_uuid) not in asset_uuids:
                    continue
                position.accrue(today)
                del positions[asset_uuid]
                value = position.current_value.quantize(CENT, ROUND_HALF_EVEN)
                if value <= 0:
                    continue
                asset_id = self._asset_id(position.asset)
                EventManager.push_event(
                    FixedIncomeEventDTO(
                        simulation_id=self._simulation_engine.simulation_id,
                        player_id=UserManager.get_player_id(client_id),
                        event_type=FixedIncomeEventType.LIQUIDATION,
                        asset_id=asset_id,
                        amount=value,
                        event_date=today,
                    )
                )
                lost.append(
                    LostTitle(
                        asset=position.asset,
                        asset_id=asset_id,
                        value=value,
                        applied=position.total_applied.quantize(CENT, ROUND_HALF_EVEN),
                        applied_since=position.first_applied_date,
                    )
                )
        return lost

    def record_settlement(
        self,
        client_id: UUID,
        asset_id: int,
        received: Decimal,
        tax: Decimal,
        day: date,
    ) -> None:
        """Registra o que o FGC e o rateio pagaram por um título perdido, para o imposto e o
        relatório; o dinheiro entra pelo caixa."""
        EventManager.push_event(
            FixedIncomeEventDTO(
                simulation_id=self._simulation_engine.simulation_id,
                player_id=UserManager.get_player_id(client_id),
                event_type=FixedIncomeEventType.SETTLEMENT,
                asset_id=asset_id,
                amount=received,
                tax_withheld=tax,
                event_date=day,
            )
        )

    def apply_daily_interest(self, current_date: date):
        for client_id, assets_by_client in list(self._assets.items()):
            player_id = UserManager.get_player_id(client_id)
            for asset_uuid, position in list(assets_by_client.items()):
                with self._lock:
                    # O vencimento de outra conta pode ter quebrado o emissor deste título
                    if assets_by_client.get(asset_uuid) is not position:
                        continue
                    position.accrue(current_date)

                if current_date >= position.redemption_date:
                    self.redeem_position(current_date, client_id, player_id, position)

    def redeem_position(
        self,
        current_date: date,
        client_id: UUID,
        player_id: int,
        position: FixedIncomePosition,
    ) -> None:
        quotes = self._simulation_engine.fixed_quotes()
        breakdown = self.maturity_breakdown(position)

        with self._lock:
            if not self._repay(position.asset, breakdown):
                return
            self._assets[client_id].pop(position.asset.asset_uuid, None)
        self._simulation_engine.add_cash(
            client_id, breakdown.net, CashflowEventType.FIXED_INCOME_MATURITY
        )
        self._record_interest(client_id, breakdown)
        asset_id = self._asset_id(position.asset)
        simulation_id = self._simulation_engine.simulation_id
        EventManager.push_event(
            FixedIncomeEventDTO(
                simulation_id=simulation_id,
                player_id=player_id,
                event_type=FixedIncomeEventType.REDEEM,
                asset_id=asset_id,
                amount=_event_amount(
                    position, position.units_for(breakdown.gross, quotes)
                ),
                tax_withheld=_withheld(breakdown),
                fx_rate=quotes.dollar if position.marked_by_dollar else None,
                event_date=current_date,
            )
        )
        logger.debug(
            "Resgate de %.2f em %s (vencimento)", breakdown.net, position.asset.name
        )
