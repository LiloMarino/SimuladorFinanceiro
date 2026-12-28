from __future__ import annotations

import logging
import traceback
from collections.abc import Callable, Iterable
from dataclasses import dataclass, replace
from datetime import date
from decimal import ROUND_HALF_EVEN, Decimal
from functools import partial
from typing import TYPE_CHECKING
from uuid import UUID

from fastapi import HTTPException

from backend.core import repository
from backend.core.dto.events.strategy import StrategyEventDTO
from backend.core.dto.fixed_income_asset import (
    FixedIncomeOfferDTO,
)
from backend.core.dto.pending import PendingDTO
from backend.core.dto.player import PlayerDTO
from backend.core.dto.strategy import (
    AllocationViewDTO,
    MyStrategyDTO,
    RankingViewDTO,
    SignalDTO,
    StrategyActiveDTO,
    StrategyErrorDTO,
    StrategyInfoDTO,
    StrategyLogPageDTO,
    StrategyLogRowDTO,
    StrategyOrderLineDTO,
    StrategyParamValue,
    StrategyViewDTO,
    ThermometerViewDTO,
)
from backend.core.enum import (
    AssetClass,
    FixedIncomeType,
    IndicatorSeries,
    OrderAction,
    OrderStatus,
    OrderType,
    PendingType,
    PrepaymentMode,
    StrategyAction,
    StrategyKey,
    StrategyLogKind,
    StrategyOrderStatus,
    StrategyView,
)
from backend.core.exceptions.http_exceptions import (
    ConflictError,
    UnprocessableEntityError,
)
from backend.core.fund_reference import FundReference, price_ceiling
from backend.core.indicators import annual_index_rate
from backend.core.maker_account import bot_room
from backend.core.money import round_cents, to_decimal
from backend.core.repository.strategy import (
    LOAN_NUMBER,
    TERM_MONTHS,
    LogFilter,
    contract_term,
    loan_number,
)
from backend.core.runtime.event_manager import EventManager
from backend.core.runtime.realtime import notify, subscribed_clients
from backend.core.utils import required
from backend.features.credit.overview import loan_dto, offer_dto
from backend.features.fixed_income.accrual import DEBENTURE_TYPES, offer
from backend.features.fixed_income.entities.fixed_income_position import (
    FixedIncomePosition,
)
from backend.features.fixed_income.liquidity import redeemable_today
from backend.features.fixed_income.quotes import NO_QUOTES, FixedIncomeQuotes
from backend.features.notifications import registry
from backend.features.realtime.schemas import (
    StrategyLogEventDTO,
    StrategyOrdersEventDTO,
    StrategyUpdateEventDTO,
)
from backend.features.strategy import catalog, leverage
from backend.features.strategy.asset_ranking import AssetRanking
from backend.features.strategy.base_strategy import (
    CHART_DAYS,
    LEVERAGE_KEY,
    BaseStrategy,
    param_bool,
)
from backend.features.strategy.bot_desk import BotDesk
from backend.features.strategy.context import (
    INSTALLMENT_RESERVE_DAYS,
    FixedHolding,
    Holding,
    Indicators,
    OpenOrder,
    Quote,
    StrategyContext,
)
from backend.features.strategy.fund_quotas import FundQuotas
from backend.features.strategy.intents import Intent
from backend.features.strategy.liquidity import redeem_liquid
from backend.features.strategy.panel import build_panel
from backend.features.strategy.price_history import PriceHistory
from backend.features.strategy.registry import (
    STRATEGIES,
    ensure_available,
    get_strategy,
)
from backend.features.strategy.state import ModeState, derive_state
from backend.features.variable_income.entities.order import (
    LimitOrder,
    MarketOrder,
    Order,
)
from backend.features.variable_income.price_impact import PriceImpact

if TYPE_CHECKING:
    from backend.features.simulation.simulation_engine import SimulationEngine

logger = logging.getLogger(__name__)

LOG_PAGE_LIMIT = 100
CREDIT_ACTIONS = frozenset(
    {
        StrategyAction.TAKE_LOAN,
        StrategyAction.PREPAY_LOAN,
        StrategyAction.PAYOFF_LOAN,
        StrategyAction.PAY_OVERDUE,
    }
)


@dataclass(frozen=True)
class CreditActions:
    """
    As operações de crédito da tela, que o runner chama em nome do jogador da conta.
    Cada uma recebe o jogador e a conta, e depois os argumentos da operação.
    """

    contract: Callable[[PlayerDTO, UUID, Decimal, int], None]
    prepay: Callable[[PlayerDTO, UUID, UUID, Decimal, PrepaymentMode], None]
    payoff: Callable[[PlayerDTO, UUID, UUID], None]
    pay_overdue: Callable[[PlayerDTO, UUID, UUID], None]


@dataclass(frozen=True)
class StrategyAccount:
    """A conta que a estratégia opera: a pessoal do jogador ou a carteira de uma gestora."""

    # O jogador dono da conta; na gestora, quem ligou a estratégia
    player_id: int
    client_id: UUID
    # A gestora dona da conta; ausente, a conta é a pessoal do jogador
    fund_id: int | None = None
    # O apelido de quem age, que o registro da gestora cita no lugar de "Você"
    nickname: str = ""

    @classmethod
    def of_player(cls, player: PlayerDTO) -> StrategyAccount:
        return cls(player.id, player.client_id, nickname=player.nickname)

    @property
    def subject(self) -> str:
        """Quem liga, troca e desliga, como o registro conta: "Você" na conta pessoal."""
        return "Você" if self.fund_id is None else self.nickname

    @property
    def seed(self) -> int:
        """A semente do sorteio da estratégia: o id do jogador da conta, que na gestora é o da gestora; cada conta sorteia por si."""
        return self.player_id if self.fund_id is None else self.fund_id


@dataclass
class _Change:
    """O que a próxima entrega leva de uma conta: o automático dela e as linhas novas do registro."""

    account: StrategyAccount
    rows: int = 0


@dataclass(frozen=True)
class ActiveStrategy:
    cls: type[BaseStrategy]
    params: dict[str, StrategyParamValue]
    since: date
    account: StrategyAccount


class StrategyRunner:
    """
    Estratégias ligadas dos jogadores e das gestoras e a fase do dia em que elas operam.

    Responsável por:
    - Guardar a estratégia ativa de cada conta, pessoal ou de gestora (ausente é o modo manual)
    - Rodar cada estratégia a cada dia, as pessoais na ordem dos jogadores e depois as das gestoras, e executar as intenções
    - Registrar ordens e mudanças de modo no registro da estratégia
    - Devolver ao manual a conta cuja estratégia deu erro
    """

    def __init__(
        self,
        engine: SimulationEngine,
        price_impact: PriceImpact,
        end_date: date,
        funds_enabled: bool,
        government_enabled: bool,
    ) -> None:
        self._engine = engine
        # As expansões Gestoras e Governo da partida: só nelas valem as estratégias que as exigem
        self._funds_enabled = funds_enabled
        self._government_enabled = government_enabled
        self._history = PriceHistory(engine.simulation_id, end_date, price_impact)
        engine.on_candle_saved = self._history.add
        # As listas das regras de escolha de ações, calculadas uma vez por mês para todos os automáticos da partida
        self._ranking = AssetRanking(engine, self._history)
        self._active: dict[UUID, ActiveStrategy] = {}
        # Chamado com o apelido do jogador, o dia e a mensagem quando a estratégia pessoal dele dá erro
        self.on_failure: Callable[[str, date, str], None] | None = None
        # Chamado com o client_id da conta pessoal cuja estratégia mudou: o erro dela é uma pendência
        self.on_pending_changed: Callable[[UUID], None] | None = None
        # As operações de crédito que as estratégias pedem; cada uma passa pelas mesmas regras da tela de Crédito
        self.credit_actions: CreditActions | None = None
        # O caixa da conta pessoal que a estratégia não enxerga, por client_id
        self.held_cash: Callable[[UUID], Decimal] | None = None
        # Leva as aplicações dos bots aos títulos de banco e às debêntures, que as demais
        # contas não compram no automático
        self.bot_desk: BotDesk | None = None
        # Os jogadores da partida, por id: de quem a conta age
        self._players: dict[int, PlayerDTO] = {}
        # As contas que mudaram desde a última entrega, por client_id
        self._changed: dict[UUID, _Change] = {}
        engine.matching_engine.on_order_closed = self._on_order_closed

    # =========================
    # Estado
    # =========================

    def load(self, players: list[PlayerDTO], resumed_on: date | None) -> None:
        """Retoma a estratégia de cada jogador a partir do registro gravado."""
        rows = repository.strategy.mode_rows(self._engine.simulation_id)
        for player in players:
            self._resume(
                StrategyAccount.of_player(player),
                derive_state([r for r in rows if r.player_id == player.id]),
                resumed_on,
            )

    def load_funds(self, clients: dict[int, UUID], resumed_on: date | None) -> None:
        """Retoma a estratégia de cada gestora (conta no motor por id da gestora) a partir do registro gravado."""
        rows = repository.strategy.fund_mode_rows(self._engine.simulation_id)
        for fund_id, client_id in clients.items():
            fund_rows = [r for r in rows if r.fund_id == fund_id]
            if fund_rows:
                account = StrategyAccount(fund_rows[-1].player_id, client_id, fund_id)
                self._resume(account, derive_state(fund_rows), resumed_on)

    def _resume(
        self, account: StrategyAccount, state: ModeState, resumed_on: date | None
    ) -> None:
        if state.key not in STRATEGIES or state.since is None:
            return
        cls = STRATEGIES[state.key]
        # A estratégia gravada antes de um parâmetro existir retoma com o padrão dele
        params = self._account_params(
            account,
            self._with_defaults(cls, state.params or {}, resumed_on or state.since),
        )
        self._active[account.client_id] = ActiveStrategy(
            cls, params, state.since, account
        )
        if resumed_on is not None:
            self._push_mode(
                account,
                StrategyLogKind.RESUMED,
                state.key,
                params,
                resumed_on,
                reason=f"A partida foi retomada com {STRATEGIES[state.key].name} ligada",
            )

    def is_active(self, client_id: UUID) -> bool:
        """Se a conta tem uma estratégia ligada."""
        return client_id in self._active

    def ensure_manual(self, client_id: UUID) -> None:
        """A boleta do jogador só vale no modo manual."""
        if client_id in self._active:
            raise ConflictError(
                "O automático está ligado. Volte ao manual para operar à mão."
            )

    # =========================
    # Consulta
    # =========================

    def infos(self, today: date, *, for_fund: bool = False) -> list[StrategyInfoDTO]:
        return catalog.infos(
            today,
            self._engine.simulation_id,
            self._engine.stocks,
            funds_enabled=self._funds_enabled,
            government_enabled=self._government_enabled,
            for_fund=for_fund,
        )

    def _state(self, account: StrategyAccount) -> ModeState:
        return derive_state(
            repository.strategy.mode_rows(
                self._engine.simulation_id,
                None if account.fund_id is not None else account.player_id,
                account.fund_id,
            )
        )

    def pending(self, player: PlayerDTO) -> list[PendingDTO]:
        """O erro que devolveu o jogador ao manual, até ele ligar uma estratégia de novo."""
        state = self._state(StrategyAccount.of_player(player))
        if state.error is None:
            return []
        return [
            registry.pending(
                PendingType.STRATEGY_ERROR, state.error.reason or "Sem detalhes do erro"
            )
        ]

    def mine(self, account: StrategyAccount, today: date) -> MyStrategyDTO:
        state = self._state(account)
        # Os parâmetros gravados antes de existir um campo chegam à tela com o padrão dele
        active = (
            StrategyActiveDTO(
                key=state.key,
                params=self._account_params(
                    account,
                    self._with_defaults(
                        STRATEGIES[state.key], state.params or {}, today
                    ),
                )
                if state.key in STRATEGIES
                else state.params or {},
                since=state.since,
            )
            if state.key and state.since
            else None
        )
        error = (
            StrategyErrorDTO(
                strategy_key=state.error.strategy_key,
                error_date=state.error.event_date,
                message=state.error.reason or "",
                traceback=state.error.detail,
                seen=state.error_seen,
            )
            if state.error
            else None
        )
        return MyStrategyDTO(
            active=active,
            error=error,
            resumed=state.resumed,
            open_orders=len(
                self._engine.matching_engine.order_book.orders_of(account.client_id)
            ),
            panel=build_panel(
                self._engine.simulation_id,
                account.player_id,
                active.since,
                account.fund_id,
            )
            if active
            else None,
        )

    def log(
        self,
        account: StrategyAccount,
        kind: LogFilter,
        before: int | None,
        limit: int,
    ) -> StrategyLogPageDTO:
        """As `limit` linhas mais antigas que a linha `before` (as mais recentes, sem cursor) e o total do filtro."""
        rows, total = repository.strategy.log_before(
            self._engine.simulation_id,
            account.player_id,
            kind,
            before,
            min(limit, LOG_PAGE_LIMIT),
            account.fund_id,
        )
        return StrategyLogPageDTO(items=[_named(row) for row in rows], total=total)

    def signal(
        self,
        key: str,
        params: dict[str, StrategyParamValue],
        ticker: str,
        today: date,
    ) -> SignalDTO:
        """O que a estratégia olha em `ticker`, ou os erros dos parâmetros."""
        cls = get_strategy(key)
        merged = self._with_defaults(cls, params, today)
        errors = cls.validate(merged, set(self._universe()))
        needed = cls.needed_days(merged)
        if errors or ticker not in self._universe():
            return SignalDTO(
                errors=errors,
                lines=[],
                levels=[],
                markers=[],
                available_days=0,
                needed_days=needed,
            )

        frame = self._history.window(ticker, today, needed + CHART_DAYS)
        signal = cls().signal(frame, merged)
        return SignalDTO(
            errors={},
            lines=signal.lines if signal else [],
            levels=signal.levels if signal else [],
            markers=signal.markers if signal else [],
            available_days=len(frame),
            needed_days=needed,
        )

    def view(
        self,
        account: StrategyAccount,
        key: str,
        params: dict[str, StrategyParamValue],
        today: date,
    ) -> StrategyViewDTO:
        """O ranking ou a alocação da estratégia sobre a carteira da conta hoje, sem executar nada."""
        cls = get_strategy(key)
        merged = self._with_defaults(cls, params, today)
        errors = cls.validate(merged, set(self._universe()))
        if errors or cls.view_kind not in (
            StrategyView.RANKING,
            StrategyView.ALLOCATION,
            StrategyView.THERMOMETER,
        ):
            return StrategyViewDTO(errors=errors, ranking=None, allocation=None)

        ctx = self._context(account, self._market(today, account), today)
        result = cls().view(ctx, merged)
        return StrategyViewDTO(
            errors={},
            ranking=result if isinstance(result, RankingViewDTO) else None,
            allocation=result if isinstance(result, AllocationViewDTO) else None,
            thermometer=result if isinstance(result, ThermometerViewDTO) else None,
        )

    # =========================
    # Mudança de modo
    # =========================

    def set_mode(
        self,
        account: StrategyAccount,
        key: str | None,
        params: dict[str, StrategyParamValue],
        today: date,
        reason: str | None = None,
    ) -> None:
        """
        Liga, troca, ajusta ou desliga a estratégia da conta a partir do próximo dia.
        `reason` conta no registro por que a conta voltou ao manual.
        """
        previous = self._active.get(account.client_id)
        if key is None:
            if previous is None:
                return
            canceled = self._engine.matching_engine.cancel_all(account.client_id)
            del self._active[account.client_id]
            self._push_mode(
                account,
                StrategyLogKind.DISABLED,
                None,
                None,
                today,
                reason=reason
                or f"{account.subject} voltou ao manual{_canceled_phrase(canceled, previous.cls.name, account)}",
                quantity=Decimal(canceled),
            )
            self._finish_mode_change(account)
            return

        cls = get_strategy(key)
        if account.fund_id is not None and not cls.fund_account:
            raise UnprocessableEntityError(
                f"{cls.name} não opera a carteira de uma gestora."
            )
        ensure_available(
            cls,
            funds_enabled=self._funds_enabled,
            government_enabled=self._government_enabled,
        )
        resolved = self._with_defaults(cls, params, today)
        errors = cls.validate(resolved, set(self._universe()))
        if errors:
            raise UnprocessableEntityError(" ".join(errors.values()))
        resolved = self._account_params(account, resolved)
        if previous and previous.cls is cls and previous.params == resolved:
            return

        if previous and previous.cls is cls:
            self._active[account.client_id] = ActiveStrategy(
                cls, resolved, previous.since, account
            )
            self._push_mode(
                account,
                StrategyLogKind.PARAMS,
                cls.key,
                resolved,
                today,
                reason=f"{account.subject} mudou os parâmetros de {cls.name}",
            )
        else:
            canceled = self._engine.matching_engine.cancel_all(account.client_id)
            self._active[account.client_id] = ActiveStrategy(
                cls, resolved, today, account
            )
            if previous:
                kind = StrategyLogKind.SWITCHED
                reason = f"{account.subject} trocou {previous.cls.name} por {cls.name}"
                reason += _canceled_phrase(canceled, previous.cls.name, account)
            else:
                kind = StrategyLogKind.ENABLED
                reason = enabled_reason(account, cls)
                reason += _canceled_phrase(canceled, None, account)
            self._push_mode(
                account,
                kind,
                cls.key,
                resolved,
                today,
                reason=reason,
                quantity=Decimal(canceled),
            )
        self._finish_mode_change(account)

    def mark_error_seen(self, player: PlayerDTO, today: date) -> None:
        account = StrategyAccount.of_player(player)
        state = self._state(account)
        if state.error is None or state.error_seen:
            return
        self._push_mode(account, StrategyLogKind.ERROR_SEEN, None, None, today)
        EventManager.flush()
        self.publish()

    # =========================
    # Fase do dia
    # =========================

    def run(self, players: list[PlayerDTO], today: date) -> None:
        """Roda a estratégia de cada conta que a ligou: as pessoais na ordem dos jogadores, depois as das gestoras."""
        personal = [
            self._active[u.client_id]
            for u in sorted(players, key=lambda u: u.id)
            if u.client_id in self._active
        ]
        funds = sorted(
            (a for a in self._active.values() if a.account.fund_id is not None),
            key=lambda a: required(a.account.fund_id),
        )
        running = personal + funds
        if not running:
            return

        self._players = {player.id: player for player in players}
        market = self._market(today)
        # A alta do Ibovespa é a mesma para todas as contas do dia
        levels = (
            repository.economic.get_history(IndicatorSeries.IBOV).values_until(
                today, leverage.HISTORY_DAYS
            )
            if any(_leverages(a) for a in running)
            else []
        )
        uptrend = leverage.is_uptrend(levels)
        for active in running:
            self._run_one(active, market, today, uptrend)

    def _run_one(
        self, active: ActiveStrategy, market: _Market, today: date, uptrend: bool
    ) -> None:
        account = active.account
        account_market = self._account_market(market, account)
        lines: list[StrategyOrderLineDTO] = []
        desk = self._desk_of(account)
        # O banco fraco devolve o que tem liquidez diária, e a debênture rebaixada é vendida,
        # antes de o bot contar o caixa
        if desk is not None and (exits := desk.exits(account.client_id)):
            exit_ctx = self._context(account, account_market, today, active.since)
            for holding in exit_ctx.fixed_holdings:
                why = exits.get(str(holding.asset_uuid))
                if why is None:
                    continue
                if holding.redeemable:
                    redeem_liquid(exit_ctx, holding.redeemable, why, [holding])
                elif holding.investment_type in DEBENTURE_TYPES:
                    exit_ctx.redeem(
                        holding.asset_uuid,
                        holding.current_value,
                        f"{why}: vendeu {holding.name} pelo preço do dia",
                    )
            lines += [
                self._execute(account, active, intent, today)
                for intent in exit_ctx.intents
            ]
        # A política de crédito opera primeiro: a estratégia lê o caixa e a dívida já atualizados
        if _leverages(active):
            credit_ctx = self._context(account, account_market, today, active.since)
            if not self._call_strategy(
                active,
                today,
                lambda: leverage.plan(credit_ctx, active.params, uptrend),
            ):
                return
            lines += [
                self._execute(account, active, intent, today)
                for intent in credit_ctx.intents
            ]
        ctx = self._context(account, account_market, today, active.since)
        if not self._call_strategy(
            active, today, lambda: active.cls().next(ctx, active.params)
        ):
            return
        intents = ctx.intents
        if desk is not None:
            intents = [
                part
                for intent in intents
                for part in self._through_desk(desk, account, intent, ctx)
            ]
        lines += [self._execute(account, active, intent, today) for intent in intents]

        if lines:
            for client_id in self._engine.audience(account.client_id)[0]:
                notify(
                    "strategy_orders",
                    StrategyOrdersEventDTO(orders=lines).to_json(),
                    to=client_id,
                )

    def _desk_of(self, account: StrategyAccount) -> BotDesk | None:
        """A mesa de renda fixa da conta: só a pessoal de um bot tem."""
        desk = self.bot_desk
        if desk is None or account.fund_id is not None:
            return None
        return desk if desk.serves(account.client_id) else None

    def _through_desk(
        self,
        desk: BotDesk,
        account: StrategyAccount,
        intent: Intent,
        ctx: StrategyContext,
    ) -> list[Intent]:
        """A aplicação repartida entre os títulos que a mesa indica e o título que a estratégia
        escolheu, que fica com o resto."""
        if (
            intent.action is not StrategyAction.INVEST
            or intent.asset_uuid is None
            or intent.value is None
        ):
            return [intent]
        asset = self._engine.fixed_income_market.get_asset(
            account.client_id, str(intent.asset_uuid)
        )
        if asset is None:
            return [intent]
        parts = desk.split(account.client_id, asset, intent.value, ctx.fixed_offers)
        routed = [
            replace(
                intent,
                asset_uuid=title.asset_uuid,
                value=amount,
                reason=f"Aplicou em {title.name}, que paga mais depois do IR que as "
                "ofertas do mercado",
            )
            for title, amount in parts
        ]
        rest = intent.value - sum((amount for _, amount in parts), Decimal(0))
        if not parts:
            return [intent]
        return [*routed, replace(intent, value=rest)] if rest >= 1 else routed

    def _call_strategy(
        self, active: ActiveStrategy, today: date, call: Callable[[], object]
    ) -> bool:
        """
        Roda o código da estratégia; só o erro dele volta a conta ao manual, e o do motor sobe.
        Devolve False quando a estratégia falhou.
        """
        try:
            call()
        # A estratégia é código de terceiro: qualquer erro dela volta a conta ao manual
        except Exception as exc:  # noqa: BLE001
            self._fail(active, exc, today)
            return False
        return True

    def _fail(self, active: ActiveStrategy, exc: Exception, today: date) -> None:
        """A estratégia que dá erro volta a conta ao manual, com a causa no registro."""
        account = active.account
        logger.error("Erro na estratégia %s", active.cls.key, exc_info=exc)
        cause = (
            str(exc.detail)
            if isinstance(exc, HTTPException)
            else "erro inesperado do aplicativo"
        )
        message = f"Voltou ao manual: {active.cls.name} deu erro ({cause})"
        self._engine.matching_engine.cancel_all(account.client_id)
        del self._active[account.client_id]
        self._push_mode(
            account,
            StrategyLogKind.ERROR,
            active.cls.key,
            active.params,
            today,
            reason=message,
            detail="".join(traceback.format_exception(exc)),
        )
        # O backtest só tem contas pessoais
        if self.on_failure is not None and account.fund_id is None:
            self.on_failure(account.nickname, today, message)

    def _execute(
        self,
        account: StrategyAccount,
        active: ActiveStrategy,
        intent: Intent,
        today: date,
    ) -> StrategyOrderLineDTO:
        """Executa a intenção; a recusa do mercado ou do caixa vira uma linha "Recusada"."""
        row = StrategyEventDTO(
            simulation_id=self._engine.simulation_id,
            player_id=account.player_id,
            fund_id=account.fund_id,
            event_date=today,
            kind=StrategyLogKind.ORDER,
            strategy_key=active.cls.key,
            action=intent.action,
            ticker=intent.ticker,
            quantity=intent.quantity,
            reason=intent.reason,
            status=StrategyOrderStatus.REFUSED,
        )
        if intent.action in CREDIT_ACTIONS:
            row = row.model_copy(update=self._credit_fields(account, intent))
        # O juro mora no empréstimo; a quitação o tira do livro, então a leitura vem antes
        annual_rate = self._loan_rate(account, row.loan_id)
        try:
            row = self._submit(account, intent, row)
        except HTTPException as exc:
            row = row.model_copy(update={"detail": str(exc.detail)})
        if annual_rate is None:
            annual_rate = self._loan_rate(account, row.loan_id)

        EventManager.push_event(row)
        self._touch(account, rows=1)
        return StrategyOrderLineDTO(
            action=row.action or intent.action,
            ticker=row.ticker,
            asset_name=self._asset_name(account, row),
            quantity=row.quantity,
            price=row.price,
            status=required(row.status),
            reason=row.reason,
            asset_uuid=row.asset_uuid,
            annual_rate=annual_rate,
            term_months=contract_term(row.params),
            loan_number=loan_number(row.params),
        )

    def _credit_fields(self, account: StrategyAccount, intent: Intent) -> dict:
        """
        Como a linha de crédito se escreve, mesmo recusada: o valor em `price`; em `params`,
        o prazo da contratação ou o número do empréstimo. `quantity` fica nula. `loan_id` só
        cita o empréstimo que existe no livro da conta.
        """
        if intent.action is StrategyAction.TAKE_LOAN:
            return {
                "price": intent.value,
                "params": {TERM_MONTHS: required(intent.term_months)},
            }
        loan = self._engine.credit_book.client(account.client_id).loans.get(
            required(intent.loan_id)
        )
        return {
            "loan_id": None if loan is None else loan.loan_id,
            "price": intent.value,
            "params": None if loan is None else {LOAN_NUMBER: loan.number},
        }

    def _loan_rate(
        self, account: StrategyAccount, loan_id: UUID | None
    ) -> Decimal | None:
        """O juro anual do empréstimo aberto da conta; vazio sem empréstimo."""
        if loan_id is None:
            return None
        loan = self._engine.credit_book.client(account.client_id).loans.get(loan_id)
        return None if loan is None else loan.annual_rate

    def _submit_credit(
        self, account: StrategyAccount, intent: Intent, row: StrategyEventDTO
    ) -> StrategyEventDTO:
        """Chama a operação da tela de Crédito em nome do jogador da conta; a recusa é uma `HTTPException`."""
        actions = required(self.credit_actions)
        player = self._players.get(account.player_id)
        if player is None:
            raise ConflictError("O jogador da conta não está na partida")
        book = self._engine.credit_book
        client_id = account.client_id
        today = self._engine.current_date
        done: dict = {
            "order_type": OrderType.MARKET,
            "status": StrategyOrderStatus.EXECUTED,
        }

        if intent.action is StrategyAction.TAKE_LOAN:
            amount = required(intent.value)
            actions.contract(player, client_id, amount, required(intent.term_months))
            loan = book.loans(client_id)[-1]
            return row.model_copy(
                update={
                    **done,
                    "loan_id": loan.loan_id,
                    "price": amount,
                }
            )

        loan_id = required(intent.loan_id)
        loan = book.loan(client_id, loan_id)
        match intent.action:
            case StrategyAction.PREPAY_LOAN:
                actions.prepay(
                    player,
                    client_id,
                    loan_id,
                    required(intent.value),
                    required(intent.mode),
                )
            case StrategyAction.PAYOFF_LOAN:
                done["price"] = loan.payoff_on(today)
                actions.payoff(player, client_id, loan_id)
            case _:
                done["price"] = sum(
                    (o.charges(today).total for o in loan.overdue), Decimal(0)
                )
                actions.pay_overdue(player, client_id, loan_id)
        return row.model_copy(update=done)

    def _submit(
        self, account: StrategyAccount, intent: Intent, row: StrategyEventDTO
    ) -> StrategyEventDTO:
        engine = self._engine
        match intent.action:
            case StrategyAction.BUY | StrategyAction.SELL:
                if not intent.ticker or not intent.quantity:
                    raise UnprocessableEntityError(
                        "Compra e venda precisam de ativo e quantidade"
                    )
                quantity = self._quantity_allowed(account, intent)
                # Toda compra de cota de gestora respeita o teto de preço sobre o PL por cota
                reference = engine.fund_references.get(intent.ticker)
                ceiling = (
                    price_ceiling(reference.nav)
                    if reference is not None and intent.action == StrategyAction.BUY
                    else None
                )
                order: Order = (
                    LimitOrder(
                        placed_on=engine.current_date,
                        client_id=account.client_id,
                        ticker=intent.ticker,
                        size=quantity,
                        action=_order_action(intent.action),
                        price=intent.limit
                        if ceiling is None
                        else min(intent.limit, ceiling),
                        automatic=True,
                    )
                    if intent.limit is not None
                    else MarketOrder(
                        placed_on=engine.current_date,
                        client_id=account.client_id,
                        ticker=intent.ticker,
                        size=quantity,
                        action=_order_action(intent.action),
                        automatic=True,
                        price_cap=ceiling,
                    )
                )
                engine.matching_engine.submit(order)
                return row.model_copy(
                    update={
                        **_order_result(order),
                        "order_type": OrderType.LIMIT
                        if intent.limit is not None
                        else OrderType.MARKET,
                    }
                )
            case StrategyAction.CANCEL:
                if not intent.order_id:
                    raise UnprocessableEntityError("Cancelamento precisa da ordem")
                resting = engine.matching_engine.order_book.find(intent.order_id)
                if resting is None or not engine.matching_engine.cancel(
                    order_id=intent.order_id, client_id=account.client_id
                ):
                    raise ConflictError("A ordem não está mais aberta")
                return row.model_copy(
                    update={
                        "ticker": resting.ticker,
                        "quantity": resting.size,
                        "price": to_decimal(resting.reserved_price),
                        "order_type": resting.order_type,
                        "status": StrategyOrderStatus.CANCELED,
                    }
                )
            case StrategyAction.INVEST:
                if not intent.asset_uuid or not intent.value:
                    raise UnprocessableEntityError(
                        "Aplicação e resgate precisam de título e valor"
                    )
                asset = engine.fixed_income_market.get_asset(
                    account.client_id, str(intent.asset_uuid)
                )
                if asset is None:
                    raise ConflictError("O título não está mais disponível")
                if (
                    engine.fixed_broker.issuer_of(asset) is not None
                    and self._desk_of(account) is None
                ):
                    raise ConflictError(
                        "As estratégias automáticas não compram título de banco nem debênture."
                    )
                engine.fixed_broker.buy(account.client_id, asset, intent.value)
                return row.model_copy(
                    update={
                        "asset_uuid": asset.asset_uuid,
                        # Nas aplicações, o preço é o valor aplicado
                        "price": intent.value,
                        "order_type": OrderType.MARKET,
                        "status": StrategyOrderStatus.EXECUTED,
                    }
                )
            case (
                StrategyAction.TAKE_LOAN
                | StrategyAction.PREPAY_LOAN
                | StrategyAction.PAYOFF_LOAN
                | StrategyAction.PAY_OVERDUE
            ):
                return self._submit_credit(account, intent, row)
            case StrategyAction.REDEEM:
                if not intent.asset_uuid or not intent.value:
                    raise UnprocessableEntityError(
                        "Aplicação e resgate precisam de título e valor"
                    )
                asset = engine.fixed_income_market.get_asset(
                    account.client_id, str(intent.asset_uuid)
                )
                if asset is None:
                    raise ConflictError("O título não está mais disponível")
                # No Tesouro o valor da intenção é o bruto vendido a mercado e o preço do
                # registro é o líquido que chegou ao caixa; na liquidez diária o valor já é o líquido
                amount = round_cents(intent.value, ROUND_HALF_EVEN)
                if asset.investment_type is FixedIncomeType.TESOURO_DIRETO:
                    net = engine.fixed_broker.sell_treasury(
                        account.client_id, asset, amount
                    )
                elif asset.investment_type in DEBENTURE_TYPES:
                    net = engine.fixed_broker.sell_debenture(
                        account.client_id, asset, amount
                    )
                else:
                    net = amount
                    if not engine.fixed_broker.redeem(account.client_id, asset, net):
                        raise ConflictError("O banco quebrou sem caixa para pagar")
                return row.model_copy(
                    update={
                        "asset_uuid": asset.asset_uuid,
                        # Nos resgates, o preço é o líquido que chegou ao caixa
                        "price": net,
                        "order_type": OrderType.MARKET,
                        "status": StrategyOrderStatus.EXECUTED,
                    }
                )

    def _asset_name(
        self, account: StrategyAccount, row: StrategyEventDTO
    ) -> str | None:
        """O nome do título nas aplicações e resgates; a linha guarda só o `asset_uuid`."""
        if row.asset_uuid is None or row.action not in (
            StrategyAction.INVEST,
            StrategyAction.REDEEM,
        ):
            return None
        asset = self._engine.fixed_income_market.get_asset(
            account.client_id, str(row.asset_uuid)
        )
        return asset.name if asset else None

    def _quantity_allowed(self, account: StrategyAccount, intent: Intent) -> Decimal:
        """A quantidade da intenção; a compra de papel de preço sintético cabe em BOT_QUOTA_LIMIT dos papéis.

        O teto desconta a posição do bot e as compras dele ainda abertas.
        """
        quantity = required(intent.quantity)
        ticker = required(intent.ticker)
        engine = self._engine
        maker = engine.broker.maker_accounts.get(ticker)
        if maker is None or intent.action is not StrategyAction.BUY:
            return quantity
        position = engine.broker.get_positions(account.client_id).get(ticker)
        held = position.size if position is not None else Decimal(0)
        resting = sum(
            (
                order.remaining
                for order in engine.matching_engine.order_book.orders_of(
                    account.client_id
                )
                if order.ticker == ticker and order.action is OrderAction.BUY
            ),
            Decimal(0),
        )
        room = bot_room(maker.quotas, held, resting)
        if room <= 0:
            raise ConflictError("A posição do bot no ativo já está no teto")
        return min(quantity, room)

    def leftover_demand(
        self,
        bots: list[PlayerDTO],
        today: date,
        ticker: str,
        reference: FundReference,
        bias: float,
        quotas: Decimal,
    ) -> Decimal:
        """As cotas de `ticker` que os `bots` com a estratégia de cotas compram no último pregão da sobra.

        Cada bot roda a estratégia de verdade sobre o próprio contexto de hoje, com a cota na
        `reference` do dia da decisão e a opinião `bias`; o teto de BOT_QUOTA_LIMIT conta
        sobre as `quotas` em circulação.
        """
        demand = Decimal(0)
        for bot in bots:
            active = self._active.get(bot.client_id)
            if active is None or active.cls is not FundQuotas:
                continue
            market = self._market(today, active.account)
            quote = market.quotes.get(ticker)
            if quote is None:
                continue
            market = replace(
                market,
                quotes={**market.quotes, ticker: replace(quote, fund=reference)},
            )
            ctx = self._context(active.account, market, today)
            FundQuotas().run(ctx, active.params, lambda _: bias)
            wanted = sum(
                (
                    required(intent.quantity)
                    for intent in ctx.intents
                    if intent.action is StrategyAction.BUY and intent.ticker == ticker
                ),
                Decimal(0),
            )
            held = ctx.holdings.get(ticker)
            room = bot_room(quotas, held.size if held else Decimal(0), Decimal(0))
            demand += max(Decimal(0), min(wanted, room))
        return demand

    def _on_order_closed(self, order: Order) -> None:
        """A ordem limitada de estratégia que saiu do book fecha a linha dela no registro e leva a linha alterada a quem opera a conta."""
        status = (
            StrategyOrderStatus.CANCELED
            if order.status is OrderStatus.CANCELED
            else StrategyOrderStatus.EXECUTED
        )
        # A linha precisa estar na fila ou gravada para a situação mudar
        EventManager.flush()
        simulation_id = self._engine.simulation_id
        queued = EventManager.close_queued_order(simulation_id, order.id, status)
        if queued is not None:
            # O backtest guarda a linha na fila e não tem quem assine o registro dele
            row, player_id, fund_id = None, queued.player_id, queued.fund_id
        else:
            repository.strategy.set_order_status(simulation_id, order.id, status)
            found = repository.strategy.log_row_by_order(simulation_id, order.id)
            if found is None:
                return
            row, player_id, fund_id = found
        if status is StrategyOrderStatus.EXECUTED:
            # O painel do automático conta a ordem que acabou de executar
            self._touch(StrategyAccount(player_id, order.client_id, fund_id))
        # As linhas novas saem antes da alterada: a tela só troca pelo id uma linha que já conhece
        self.publish()
        if row is not None:
            self._send_log(
                self._engine.audience(order.client_id)[0], player_id, fund_id, [row]
            )

    # =========================
    # Contexto
    # =========================

    def _universe(self) -> list[str]:
        """Os papéis que as estratégias enxergam, na ordem do catálogo: a ação de banco e a de
        empresa de jogador ficam de fora delas e são compradas à mão."""
        return [
            ticker
            for ticker, stock in self._engine.stocks.items()
            if stock.asset_class not in (AssetClass.BANK, AssetClass.COMPANY)
        ]

    def _account_market(self, market: _Market, account: StrategyAccount) -> _Market:
        """O mercado que a conta enxerga: a gestora não negocia cota de gestora."""
        if account.fund_id is None:
            return market
        return _Market(
            quotes={
                ticker: quote
                for ticker, quote in market.quotes.items()
                if ticker not in self._engine.fund_references
            },
            offers=market.offers,
            indicators=market.indicators,
            fixed_quotes=market.fixed_quotes,
        )

    def _market(self, today: date, account: StrategyAccount | None = None) -> _Market:
        engine = self._engine
        quotes: dict[str, Quote] = {}
        for ticker in self._universe():
            candle = engine.matching_engine.market_data.get_last(ticker)
            if candle is None:
                continue
            segment = engine.classification.get(ticker)
            best_ask = engine.matching_engine.order_book.best_sell(ticker)
            best_bid = engine.matching_engine.order_book.best_buy(ticker)
            quotes[ticker] = Quote(
                ticker,
                engine.stocks[ticker].name,
                candle.close,
                candle.volume,
                segment.sector if segment else None,
                segment.segment if segment else None,
                engine.stocks[ticker].asset_class.fractional,
                best_ask.price if best_ask else None,
                best_bid.price if best_bid else None,
                engine.fund_references.get(ticker),
                engine.state_fair_values.get(ticker),
            )
        market = _Market(
            quotes=quotes,
            offers=[
                offer(asset, today, engine.tax_policy_on(today))
                for asset in engine.fixed_income_market.get_available_assets()
                if asset.maturity_date > today
            ],
            indicators=Indicators(
                cdi=annual_index_rate(IndicatorSeries.CDI, today),
                selic=annual_index_rate(IndicatorSeries.SELIC, today),
                ipca=annual_index_rate(IndicatorSeries.IPCA, today),
            ),
            fixed_quotes=engine.fixed_quotes_with_marks(),
        )
        return market if account is None else self._account_market(market, account)

    def _fixed_holding(
        self, position: FixedIncomePosition, today: date, quotes: FixedIncomeQuotes
    ) -> FixedHolding:
        """A posição de renda fixa como a estratégia a vê; `redeemable` é da liquidez diária e `sale_net` vale também para o Tesouro."""
        asset = position.asset
        sale_net = redeemable_today(
            position, today, self._engine.tax_policy_on(today), quotes
        )
        return FixedHolding(
            asset.asset_uuid,
            asset.name,
            position.market_value(today, quotes),
            asset.daily_liquidity,
            sale_net if asset.daily_liquidity else None,
            asset.investment_type,
            asset.rate_index,
            asset.maturity_date,
            sale_net,
        )

    def _context(
        self,
        account: StrategyAccount,
        market: _Market,
        today: date,
        started_on: date | None = None,
    ) -> StrategyContext:
        engine = self._engine
        client_id = account.client_id
        book = engine.credit_book
        debt = book.debt(client_id, today)
        # As parcelas dos próximos dias saem do caixa antes de qualquer estratégia contar com ele
        reserve = book.installments_due(client_id, today, INSTALLMENT_RESERVE_DAYS)
        gross_cash = engine.get_cash(client_id)
        if account.fund_id is None and self.held_cash is not None:
            gross_cash -= min(self.held_cash(client_id), max(gross_cash, Decimal(0)))
        fixed_positions = engine.fixed_broker.get_fixed_positions(client_id).values()
        # As cotações do dia valem para todas as posições da conta
        fixed_quotes = market.fixed_quotes if fixed_positions else NO_QUOTES
        return StrategyContext(
            date=today,
            cash=max(gross_cash - reserve, Decimal(0)),
            gross_cash=gross_cash,
            installments_due=reserve,
            holdings={
                ticker: Holding(
                    ticker, p.size, p.reserved, p.avg_price, p.lent + p.covering
                )
                for ticker, p in engine.broker.get_positions(client_id).items()
                if p.size > 0
            },
            fixed_holdings=[
                self._fixed_holding(p, today, fixed_quotes) for p in fixed_positions
            ],
            fixed_offers=market.offers,
            quotes=market.quotes,
            indicators=market.indicators,
            open_orders=[
                OpenOrder(
                    o.id,
                    o.ticker,
                    o.action,
                    getattr(o, "price", None),
                    o.remaining,
                )
                for o in engine.matching_engine.order_book.orders_of(client_id)
            ],
            seed=account.seed,
            history_source=lambda ticker, days: self._history.window(
                ticker, today, days
            ),
            stream_source=partial(self._history.track, today=today),
            debt=debt,
            grade=book.score(client_id, today).grade,
            loans=[
                loan_dto(loan, today, book.lender_of(loan.loan_id))
                for loan in book.loans(client_id)
            ],
            offer_source=lambda: offer_dto(book.offer(client_id, today)),
            networth_source=lambda: engine.networth(client_id, debt),
            ranking=self._ranking,
            started_on=started_on,
        )

    # =========================
    # Apoio
    # =========================

    def _with_defaults(
        self,
        cls: type[BaseStrategy],
        params: dict[str, StrategyParamValue],
        today: date,
    ) -> dict[str, StrategyParamValue]:
        return catalog.with_defaults(
            cls, params, today, self._engine.simulation_id, self._engine.stocks
        )

    def _account_params(
        self, account: StrategyAccount, params: dict[str, StrategyParamValue]
    ) -> dict[str, StrategyParamValue]:
        """Os parâmetros que a conta guarda e devolve: os do catálogo dela."""
        return catalog.for_account(
            params,
            fund=account.fund_id is not None,
            funds_enabled=self._funds_enabled,
        )

    def _push_mode(
        self,
        account: StrategyAccount,
        kind: StrategyLogKind,
        key: StrategyKey | None,
        params: dict | None,
        today: date,
        *,
        reason: str | None = None,
        detail: str | None = None,
        quantity: Decimal | None = None,
    ) -> None:
        # A linha de "erro visto" não aparece no registro
        self._touch(account, rows=0 if kind is StrategyLogKind.ERROR_SEEN else 1)
        EventManager.push_event(
            mode_row(
                self._engine.simulation_id,
                account,
                kind,
                key,
                params,
                today,
                reason=reason,
                detail=detail,
                quantity=quantity,
            )
        )

    def _finish_mode_change(self, account: StrategyAccount) -> None:
        EventManager.flush()
        self._touch(account)
        self.publish()

    def _touch(self, account: StrategyAccount, rows: int = 0) -> None:
        """A conta mudou: a próxima entrega leva o automático dela e as `rows` linhas novas do registro."""
        change = self._changed.setdefault(account.client_id, _Change(account))
        change.rows += rows

    # =========================
    # Entrega ao tempo real
    # =========================

    def publish(self) -> None:
        """
        Entrega a quem opera cada conta que mudou o automático como a tela o mostra e as linhas
        novas do registro. As linhas já estão gravadas (com id) quando esta entrega roda.
        """
        changed, self._changed = self._changed, {}
        for change in changed.values():
            # Uma falha ao publicar uma conta não derruba o dia nem as demais contas
            try:
                self._publish_account(change)
            except Exception:
                logger.exception("Erro ao publicar a estratégia")

    def _publish_account(self, change: _Change) -> None:
        account = change.account
        operators = self._engine.audience(account.client_id)[0]
        if change.rows:
            self._publish_log(account, operators, change.rows)
        listeners = _subscribed("strategy_update", operators)
        if listeners:
            event = StrategyUpdateEventDTO(
                account=account.fund_id,
                my_strategy=self.mine(account, self._engine.current_date),
            ).to_json()
            for client_id in listeners:
                notify("strategy_update", event, to=client_id)
        # A pendência do erro da estratégia é da conta pessoal
        if account.fund_id is None and self.on_pending_changed is not None:
            self.on_pending_changed(account.client_id)

    def _publish_log(
        self, account: StrategyAccount, operators: Iterable[UUID], rows: int
    ) -> None:
        """As `rows` linhas mais recentes da conta são as que acabaram de ser gravadas."""
        if not _subscribed("strategy_log_update", operators):
            return
        newest, _ = repository.strategy.log_before(
            self._engine.simulation_id,
            account.player_id,
            "all",
            None,
            rows,
            account.fund_id,
        )
        self._send_log(operators, account.player_id, account.fund_id, newest)

    def _send_log(
        self,
        operators: Iterable[UUID],
        player_id: int,
        fund_id: int | None,
        rows: list[StrategyLogRowDTO],
    ) -> None:
        listeners = _subscribed("strategy_log_update", operators)
        if not listeners:
            return
        totals = repository.strategy.log_totals(
            self._engine.simulation_id, player_id, fund_id
        )
        event = StrategyLogEventDTO(
            account=fund_id,
            rows=[_named(row) for row in rows],
            total_all=totals["all"],
            total_orders=totals["orders"],
            total_modes=totals["modes"],
        ).to_json()
        for client_id in listeners:
            notify("strategy_log_update", event, to=client_id)


@dataclass(frozen=True)
class _Market:
    """O que vale para todos os jogadores no dia, montado uma vez."""

    quotes: dict[str, Quote]
    offers: list[FixedIncomeOfferDTO]
    indicators: Indicators
    # As cotações da renda fixa do dia, com a memória dos fatores de marcação que as contas dividem
    fixed_quotes: FixedIncomeQuotes


def _named(row: StrategyLogRowDTO) -> StrategyLogRowDTO:
    """A linha do registro com o nome da estratégia, que o banco guarda só pela chave."""
    return row.model_copy(
        update={
            "strategy_name": STRATEGIES[row.strategy_key].name
            if row.strategy_key in STRATEGIES
            else None
        }
    )


def _leverages(active: ActiveStrategy) -> bool:
    """A política de crédito opera a conta pessoal cuja estratégia aceita alavancar e está com "Alavancar" ligado."""
    return (
        active.account.fund_id is None
        and active.cls.supports_leverage
        and param_bool(active.params, LEVERAGE_KEY)
    )


def _subscribed(event: str, operators: Iterable[UUID]) -> list[UUID]:
    """Os operadores da conta que assinam o evento: quem ninguém escuta não é montado."""
    listening = subscribed_clients(event)
    return [client_id for client_id in operators if client_id in listening]


def _order_action(action: StrategyAction) -> OrderAction:
    return OrderAction.BUY if action is StrategyAction.BUY else OrderAction.SELL


def _order_result(order: Order) -> dict:
    """Situação, quantidade e preço da ordem logo depois de enviada."""
    executed = order.size - order.remaining
    average = to_decimal(order.notional / float(executed)) if executed else None
    if isinstance(order, LimitOrder):
        done = order.remaining == 0
        if order.status is OrderStatus.CANCELED:
            status = StrategyOrderStatus.CANCELED
        else:
            status = StrategyOrderStatus.EXECUTED if done else StrategyOrderStatus.OPEN
        return {
            "order_id": order.id,
            "quantity": order.size,
            "price": average if done and average else to_decimal(order.price),
            "status": status,
        }
    return {
        "order_id": order.id,
        "quantity": executed,
        "price": average,
        "status": StrategyOrderStatus.EXECUTED
        if order.remaining == 0
        else StrategyOrderStatus.PARTIAL,
    }


def mode_row(
    simulation_id: int,
    account: StrategyAccount,
    kind: StrategyLogKind,
    key: StrategyKey | None,
    params: dict | None,
    today: date,
    *,
    reason: str | None = None,
    detail: str | None = None,
    quantity: Decimal | None = None,
) -> StrategyEventDTO:
    """A linha de mudança de modo do registro da estratégia; todo modo gravado nasce aqui."""
    return StrategyEventDTO(
        simulation_id=simulation_id,
        player_id=account.player_id,
        fund_id=account.fund_id,
        event_date=today,
        kind=kind,
        strategy_key=key,
        params=params,
        reason=reason,
        detail=detail,
        quantity=quantity,
    )


def enabled_reason(account: StrategyAccount, cls: type[BaseStrategy]) -> str:
    """O texto da linha que liga a estratégia da conta."""
    return f"{account.subject} ligou {cls.name}"


def enabled_row(
    simulation_id: int,
    account: StrategyAccount,
    cls: type[BaseStrategy],
    params: dict[str, StrategyParamValue],
    today: date,
) -> StrategyEventDTO:
    """A linha "ligou" de uma conta sem ordens abertas, a mesma que `set_mode` grava ao ligar a primeira estratégia."""
    return mode_row(
        simulation_id,
        account,
        StrategyLogKind.ENABLED,
        cls.key,
        params,
        today,
        reason=enabled_reason(account, cls),
        quantity=Decimal(0),
    )


def _canceled_phrase(
    count: int, strategy_name: str | None, account: StrategyAccount
) -> str:
    """Quantas ordens abertas foram canceladas na mudança, ou nada quando nenhuma."""
    if count == 0:
        return ""
    noun = "1 ordem" if count == 1 else f"{count} ordens"
    if strategy_name is None:
        verb = "foi cancelada" if count == 1 else "foram canceladas"
        if account.fund_id is not None:
            return (
                f" · {noun} da gestora, {'aberta' if count == 1 else 'abertas'}, {verb}"
            )
        return (
            f" · {noun} sua, aberta, {verb}"
            if count == 1
            else (f" · {noun} suas, abertas, {verb}")
        )
    verb = "foi cancelada" if count == 1 else "foram canceladas"
    return f" · {noun} de {strategy_name} {verb}"
