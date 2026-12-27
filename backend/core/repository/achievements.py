from dataclasses import dataclass
from datetime import UTC, date, datetime
from decimal import Decimal

from sqlalchemy import case, delete, func, select, update
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import Session

from backend.core.decorators.transactional_method import transactional
from backend.core.enum import (
    NON_TRADE_EQUITY_TYPES,
    AchievementCode,
    AssetClass,
    CashflowEventType,
    CreditEventType,
    DataOrigin,
    EquityEventType,
    FixedIncomeEventType,
    FundAssemblyAgenda,
    FundAssemblyStatus,
    LifeEventKey,
    OrderType,
    PlayerKind,
)
from backend.core.models.models import (
    AchievementProgress,
    Achievements,
    Banks,
    EventCashflow,
    EventCredit,
    EventEquity,
    EventFixedIncome,
    FixedIncomeAsset,
    Funds,
    Players,
    Segments,
    Stock,
    StockPriceHistory,
    VentureAssemblies,
    VentureAssemblyVotes,
    VentureDays,
    VentureIssuances,
    VentureOfferSales,
    Ventures,
)
from backend.core.repository.series_version import series_view


@dataclass(frozen=True)
class LifeLogRow:
    """Um lançamento do histórico da vida: a ação da profissão ou a troca de profissão."""

    event_type: CashflowEventType
    day: date
    # O nome da ação (`profession_action`) ou a nova profissão, conforme o tipo
    key: str
    # O que a ação deixou no caixa (negativo quando tirou)
    amount: Decimal = Decimal(0)
    # O dado que só a ação dele grava; o lançamento antigo da ação fica sem ele
    sold_share: Decimal | None = None
    price_deviation: Decimal | None = None
    locked_dollar: Decimal | None = None
    spot_dollar: Decimal | None = None


@dataclass(frozen=True)
class PayrollLoanRow:
    """Um consignado do Servidor: o dia da contratação e o da quitação de uma vez, se houve."""

    contracted_on: date
    paid_off_on: date | None


@dataclass(frozen=True)
class UnlockRow:
    code: AchievementCode
    simulation_id: int | None
    simulation_name: str | None
    unlocked_at: datetime
    game_date: date
    seen_at: datetime | None


class AchievementsRepository:
    @transactional
    def unlocked_codes(self, session: Session, user_id: int) -> set[AchievementCode]:
        return {
            AchievementCode(code)
            for code in session.scalars(
                select(Achievements.code).where(Achievements.user_id == user_id)
            )
        }

    @transactional
    def unlock(
        self,
        session: Session,
        user_id: int,
        codes: list[AchievementCode],
        simulation_id: int | None,
        game_date: date,
        simulation_name: str | None = None,
    ) -> list[AchievementCode]:
        """Grava as conquistas com a partida em que saíram (id e nome; nulos no lobby); devolve só as que não existiam, que são as que saíram agora."""
        if not codes:
            return []
        stmt = (
            insert(Achievements)
            .values(
                [
                    {
                        "user_id": user_id,
                        "code": code.value,
                        "simulation_id": simulation_id,
                        "simulation_name": simulation_name,
                        "unlocked_at": datetime.now(UTC),
                        "game_date": game_date,
                    }
                    for code in codes
                ]
            )
            .on_conflict_do_nothing(index_elements=["user_id", "code"])
            .returning(Achievements.code)
        )
        return [AchievementCode(code) for code in session.scalars(stmt)]

    @transactional
    def reset(
        self, session: Session, user_id: int, code: AchievementCode | None = None
    ) -> None:
        """Apaga as conquistas e o progresso do jogador; com `code`, só os daquela conquista."""
        for model in (Achievements, AchievementProgress):
            statement = delete(model).where(model.user_id == user_id)
            if code is not None:
                statement = statement.where(model.code == code.value)
            session.execute(statement)

    @transactional
    def unlocks(self, session: Session, user_id: int) -> list[UnlockRow]:
        rows = session.scalars(
            select(Achievements).where(Achievements.user_id == user_id)
        )
        return [
            UnlockRow(
                code=AchievementCode(a.code),
                simulation_id=a.simulation_id,
                simulation_name=a.simulation_name,
                unlocked_at=a.unlocked_at,
                game_date=a.game_date,
                seen_at=a.seen_at,
            )
            for a in rows
        ]

    @transactional
    def best_progress(
        self, session: Session, user_id: int
    ) -> dict[AchievementCode, Decimal]:
        rows = session.execute(
            select(AchievementProgress.code, AchievementProgress.best).where(
                AchievementProgress.user_id == user_id
            )
        ).all()
        return {AchievementCode(code): best for code, best in rows}

    @transactional
    def save_progress(
        self, session: Session, user_id: int, values: dict[AchievementCode, Decimal]
    ) -> None:
        """Guarda o valor de cada conquista; quem já tinha um melhor o mantém."""
        if not values:
            return
        stmt = insert(AchievementProgress).values(
            [
                {"user_id": user_id, "code": code.value, "best": best}
                for code, best in values.items()
            ]
        )
        session.execute(
            stmt.on_conflict_do_update(
                index_elements=["user_id", "code"],
                set_={
                    "best": func.greatest(AchievementProgress.best, stmt.excluded.best)
                },
            )
        )

    @transactional
    def mark_seen(self, session: Session, user_id: int) -> None:
        session.execute(
            update(Achievements)
            .where(Achievements.user_id == user_id, Achievements.seen_at.is_(None))
            .values(seen_at=datetime.now(UTC))
        )

    # --------------------------------------------------
    # Medidas sobre os eventos da partida, lidas pelas métricas
    # --------------------------------------------------

    @transactional
    def equity_orders(
        self,
        session: Session,
        simulation_id: int,
        player_id: int,
        event_type: EquityEventType | None,
    ) -> int:
        stmt = select(func.count()).where(
            EventEquity.simulation_id == simulation_id,
            EventEquity.player_id == player_id,
        )
        if event_type is not None:
            stmt = stmt.where(EventEquity.event_type == event_type.value)
        else:
            # Sem tipo, conta só negociação: empréstimo, transferência, fusão e desdobramento não são ordens
            stmt = stmt.where(
                EventEquity.event_type.not_in(
                    [kind.value for kind in NON_TRADE_EQUITY_TYPES]
                )
            )
        return session.scalar(stmt) or 0

    @transactional
    def fixed_income_buys(
        self, session: Session, simulation_id: int, player_id: int
    ) -> int:
        return (
            session.scalar(
                select(func.count()).where(
                    EventFixedIncome.simulation_id == simulation_id,
                    EventFixedIncome.player_id == player_id,
                    EventFixedIncome.event_type == FixedIncomeEventType.BUY.value,
                )
            )
            or 0
        )

    @transactional
    def equity_order_dates(
        self,
        session: Session,
        simulation_id: int,
        player_id: int,
        event_type: EquityEventType,
    ) -> list[date]:
        """Dias das ordens de ações, do mais antigo ao mais novo."""
        return list(
            session.scalars(
                select(EventEquity.event_date)
                .where(
                    EventEquity.simulation_id == simulation_id,
                    EventEquity.player_id == player_id,
                    EventEquity.event_type == event_type.value,
                )
                .order_by(EventEquity.event_date)
            )
        )

    @transactional
    def held_assets(self, session: Session, simulation_id: int, player_id: int) -> int:
        """Ações e títulos de renda fixa com saldo positivo, somados."""
        stocks = session.scalars(_held_stock_ids(simulation_id, player_id)).all()

        signed_amount = case(
            (
                EventFixedIncome.event_type.in_(
                    [
                        FixedIncomeEventType.BUY.value,
                        FixedIncomeEventType.TRANSFER_IN.value,
                    ]
                ),
                EventFixedIncome.amount,
            ),
            else_=-EventFixedIncome.amount,
        )
        titles = session.scalars(
            select(EventFixedIncome.asset_id)
            .where(
                EventFixedIncome.simulation_id == simulation_id,
                EventFixedIncome.player_id == player_id,
            )
            .group_by(EventFixedIncome.asset_id)
            .having(func.sum(signed_amount) > Decimal("0.01"))
        ).all()
        return len(stocks) + len(titles)

    @transactional
    def held_sectors(self, session: Session, simulation_id: int, player_id: int) -> int:
        """Setores distintos das ações com saldo positivo; ativo sem setor não conta."""
        return (
            session.scalar(
                select(func.count(func.distinct(Segments.sector_id)))
                .select_from(Stock)
                .join(Segments, Segments.id == Stock.segment_id)
                .where(Stock.id.in_(_held_stock_ids(simulation_id, player_id)))
            )
            or 0
        )

    @transactional
    def day_traded_assets(
        self, session: Session, simulation_id: int, player_id: int
    ) -> int:
        """Quantos pares (ativo, dia) tiveram compra e venda; a cripto não tem day trade."""
        bought = func.sum(
            case((EventEquity.event_type == EquityEventType.BUY.value, 1), else_=0)
        )
        sold = func.sum(
            case((EventEquity.event_type == EquityEventType.SELL.value, 1), else_=0)
        )
        pairs = (
            select(EventEquity.stock_id)
            .join(Stock, Stock.id == EventEquity.stock_id)
            .where(
                EventEquity.simulation_id == simulation_id,
                EventEquity.player_id == player_id,
                Stock.asset_class != AssetClass.CRYPTO.value,
            )
            .group_by(EventEquity.stock_id, EventEquity.event_date)
            .having(bought > 0, sold > 0)
            .subquery()
        )
        return session.scalar(select(func.count()).select_from(pairs)) or 0

    @transactional
    def equity_flows(
        self, session: Session, simulation_id: int, player_id: int, since: date
    ) -> list[tuple[str, date, Decimal]]:
        """Quantidade líquida (compras - vendas) da carteira por ativo e dia, a partir de `since`."""
        net = func.sum(_signed_quantity())
        rows = session.execute(
            select(Stock.ticker, EventEquity.event_date, net)
            .join(Stock, Stock.id == EventEquity.stock_id)
            .where(
                EventEquity.simulation_id == simulation_id,
                EventEquity.player_id == player_id,
                EventEquity.event_date >= since,
            )
            .group_by(Stock.ticker, EventEquity.event_date)
        ).all()
        return [(ticker, day, quantity) for ticker, day, quantity in rows if quantity]

    @transactional
    def real_market_end(self, session: Session, simulation_id: int) -> date | None:
        """O último pregão com dado real que a partida enxerga; None sem mercado real."""
        # As linhas do futuro gerado na memória não são reais: o real vem todo do banco
        seen, _ = series_view(StockPriceHistory, simulation_id)
        return session.scalar(
            select(func.max(StockPriceHistory.price_date)).where(
                StockPriceHistory.origin == DataOrigin.REAL.value, seen
            )
        )

    @transactional
    def equity_orders_executed_as(
        self,
        session: Session,
        simulation_id: int,
        player_id: int,
        order_types: tuple[OrderType, ...],
    ) -> int:
        """Execuções de ações cuja ordem de origem é de um dos tipos; a linha antiga, sem tipo, não conta."""
        return (
            session.scalar(
                select(func.count()).where(
                    EventEquity.simulation_id == simulation_id,
                    EventEquity.player_id == player_id,
                    EventEquity.order_type.in_([t.value for t in order_types]),
                )
            )
            or 0
        )

    @transactional
    def cashflow_total(
        self,
        session: Session,
        simulation_id: int,
        player_id: int,
        event_type: CashflowEventType,
    ) -> Decimal:
        """A soma dos lançamentos de um tipo no caixa do jogador."""
        return session.scalar(
            select(func.coalesce(func.sum(EventCashflow.amount), 0)).where(
                EventCashflow.simulation_id == simulation_id,
                EventCashflow.player_id == player_id,
                EventCashflow.event_type == event_type.value,
            )
        ) or Decimal(0)

    @transactional
    def cashflow_count(
        self,
        session: Session,
        simulation_id: int,
        player_id: int,
        event_types: tuple[CashflowEventType, ...],
    ) -> int:
        """Quantos lançamentos de valor não zero dos tipos o caixa do jogador tem."""
        return (
            session.scalar(
                select(func.count()).where(
                    EventCashflow.simulation_id == simulation_id,
                    EventCashflow.player_id == player_id,
                    EventCashflow.event_type.in_([t.value for t in event_types]),
                    EventCashflow.amount != 0,
                )
            )
            or 0
        )

    @transactional
    def cashflow_dates(
        self,
        session: Session,
        simulation_id: int,
        player_id: int,
        event_types: tuple[CashflowEventType, ...],
    ) -> list[date]:
        """Os dias dos lançamentos dos tipos no caixa do jogador, do mais antigo ao mais novo."""
        return list(
            session.scalars(
                select(EventCashflow.event_date)
                .where(
                    EventCashflow.simulation_id == simulation_id,
                    EventCashflow.player_id == player_id,
                    EventCashflow.event_type.in_([t.value for t in event_types]),
                )
                .order_by(EventCashflow.event_date)
            )
        )

    @transactional
    def payroll_loans(
        self, session: Session, simulation_id: int, player_id: int
    ) -> list[PayrollLoanRow]:
        """Os consignados do jogador, em ordem de contratação, cada um com o dia em que foi quitado de uma vez."""
        rows = session.execute(
            select(EventCredit.loan_id, EventCredit.event_type, EventCredit.event_date)
            .where(
                EventCredit.simulation_id == simulation_id,
                EventCredit.player_id == player_id,
                EventCredit.event_type.in_(
                    [
                        CreditEventType.PAYROLL_CONTRACT.value,
                        CreditEventType.PAYOFF.value,
                    ]
                ),
            )
            .order_by(EventCredit.event_date, EventCredit.id)
        ).all()
        contracted = {
            loan_id: day
            for loan_id, kind, day in rows
            if kind == CreditEventType.PAYROLL_CONTRACT.value
        }
        paid_off = {
            loan_id: day
            for loan_id, kind, day in rows
            if kind == CreditEventType.PAYOFF.value and loan_id in contracted
        }
        return [
            PayrollLoanRow(day, paid_off.get(loan_id))
            for loan_id, day in contracted.items()
        ]

    @transactional
    def fixed_income_balance_of_issuer(
        self, session: Session, simulation_id: int, player_id: int, issuer: str
    ) -> Decimal:
        """O quanto o jogador tem aplicado em títulos do emissor: compras e transferências que entram menos o que sai, título a título."""
        signed_amount = case(
            (
                EventFixedIncome.event_type.in_(
                    [
                        FixedIncomeEventType.BUY.value,
                        FixedIncomeEventType.TRANSFER_IN.value,
                    ]
                ),
                EventFixedIncome.amount,
            ),
            else_=-EventFixedIncome.amount,
        )
        balances = session.scalars(
            select(func.sum(signed_amount))
            .select_from(EventFixedIncome)
            .join(
                FixedIncomeAsset,
                (FixedIncomeAsset.simulation_id == EventFixedIncome.simulation_id)
                & (FixedIncomeAsset.id == EventFixedIncome.asset_id),
            )
            .where(
                EventFixedIncome.simulation_id == simulation_id,
                EventFixedIncome.player_id == player_id,
                FixedIncomeAsset.issuer == issuer,
            )
            .group_by(EventFixedIncome.asset_id)
        ).all()
        return sum((max(balance, Decimal(0)) for balance in balances), Decimal(0))

    @transactional
    def life_log(
        self, session: Session, simulation_id: int, player_id: int
    ) -> list[LifeLogRow]:
        """As ações de profissão (as que custaram e as que não) e as trocas de profissão do jogador, em ordem."""
        rows = session.execute(
            select(
                EventCashflow.event_type,
                EventCashflow.event_date,
                EventCashflow.profession,
                EventCashflow.profession_action,
                EventCashflow.amount,
                EventCashflow.sold_share,
                EventCashflow.price_deviation,
                EventCashflow.locked_dollar,
                EventCashflow.spot_dollar,
            )
            .where(
                EventCashflow.simulation_id == simulation_id,
                EventCashflow.player_id == player_id,
                EventCashflow.event_type.in_(
                    [
                        CashflowEventType.PROFESSION_ACTION.value,
                        CashflowEventType.PROFESSION_EXPENSE.value,
                        CashflowEventType.PROFESSION_SWITCHED.value,
                    ]
                ),
            )
            .order_by(EventCashflow.event_date, EventCashflow.id)
        ).all()
        return [
            LifeLogRow(
                CashflowEventType(kind),
                day,
                str(profession or action or ""),
                amount,
                sold_share,
                price_deviation,
                locked_dollar,
                spot_dollar,
            )
            for (
                kind,
                day,
                profession,
                action,
                amount,
                sold_share,
                price_deviation,
                locked_dollar,
                spot_dollar,
            ) in rows
        ]

    @transactional
    def layoff_dates(
        self, session: Session, simulation_id: int, player_id: int
    ) -> list[date]:
        """Os dias dos meses sem renda do jogador (a demissão e o mês sem clientes do Autônomo), do mais antigo ao mais novo."""
        return list(
            session.scalars(
                select(EventCashflow.event_date)
                .where(
                    EventCashflow.simulation_id == simulation_id,
                    EventCashflow.player_id == player_id,
                    EventCashflow.event_type
                    == CashflowEventType.UNEXPECTED_EXPENSE.value,
                    EventCashflow.life_event == LifeEventKey.LAYOFF.value,
                )
                .order_by(EventCashflow.event_date)
            )
        )

    @transactional
    def capped_commission_months(
        self, session: Session, simulation_id: int, player_id: int
    ) -> int:
        """Os meses em que a comissão do Corretor bateu o teto; o salário antigo, sem o dado, não conta."""
        return (
            session.scalar(
                select(func.count())
                .select_from(EventCashflow)
                .where(
                    EventCashflow.simulation_id == simulation_id,
                    EventCashflow.player_id == player_id,
                    EventCashflow.event_type == CashflowEventType.SALARY.value,
                    EventCashflow.commission_capped.is_(True),
                )
            )
            or 0
        )

    @transactional
    def credit_payoffs(
        self, session: Session, simulation_id: int, player_id: int
    ) -> int:
        """Empréstimos que o jogador quitou de uma vez, antes do prazo."""
        return (
            session.scalar(
                select(func.count()).where(
                    EventCredit.simulation_id == simulation_id,
                    EventCredit.player_id == player_id,
                    EventCredit.event_type == CreditEventType.PAYOFF.value,
                )
            )
            or 0
        )

    @transactional
    def founded_funds(
        self, session: Session, simulation_id: int, player_id: int
    ) -> int:
        return (
            session.scalar(
                select(func.count())
                .select_from(Ventures)
                .join(Funds, Funds.id == Ventures.id)
                .where(
                    Ventures.simulation_id == simulation_id,
                    Ventures.founder_player_id == player_id,
                )
            )
            or 0
        )

    @transactional
    def founded_banks(
        self, session: Session, simulation_id: int, player_id: int
    ) -> int:
        return (
            session.scalar(
                select(func.count())
                .select_from(Ventures)
                .join(Banks, Banks.id == Ventures.id)
                .where(
                    Ventures.simulation_id == simulation_id,
                    Ventures.founder_player_id == player_id,
                )
            )
            or 0
        )

    @transactional
    def held_shares(
        self,
        session: Session,
        simulation_id: int,
        player_id: int,
        ticker: str,
        day: date,
    ) -> Decimal:
        """Quantas ações de `ticker` a carteira tinha no fim do pregão `day`."""
        return session.scalar(
            select(func.sum(_signed_quantity()))
            .select_from(EventEquity)
            .join(Stock, Stock.id == EventEquity.stock_id)
            .where(
                EventEquity.simulation_id == simulation_id,
                EventEquity.player_id == player_id,
                EventEquity.event_date <= day,
                Stock.ticker == ticker,
            )
        ) or Decimal(0)

    @transactional
    def fund_holder_counts(
        self, session: Session, simulation_id: int, player_id: int
    ) -> list[int]:
        """Por gestora que o jogador fundou ou gere: quantos jogadores e bots, fora o gestor, têm cotas dela."""
        position = (
            select(
                Ventures.id.label("fund_id"),
                EventEquity.player_id.label("holder_id"),
            )
            .select_from(Ventures)
            .join(Funds, Funds.id == Ventures.id)
            .join(
                EventEquity,
                (EventEquity.simulation_id == Ventures.simulation_id)
                & (EventEquity.stock_id == Ventures.stock_id),
            )
            .join(
                Players,
                (Players.simulation_id == EventEquity.simulation_id)
                & (Players.id == EventEquity.player_id),
            )
            .where(
                Ventures.simulation_id == simulation_id,
                (Ventures.founder_player_id == player_id)
                | (Ventures.manager_player_id == player_id),
                EventEquity.player_id != Ventures.manager_player_id,
                Players.kind.in_([PlayerKind.HUMAN.value, PlayerKind.BOT.value]),
            )
            .group_by(Ventures.id, EventEquity.player_id)
            .having(func.sum(_signed_quantity()) > 0)
            .subquery()
        )
        rows = session.execute(
            select(position.c.fund_id, func.count()).group_by(position.c.fund_id)
        ).all()
        return [count for _, count in rows]

    @transactional
    def fund_net_assets(
        self, session: Session, simulation_id: int, player_id: int
    ) -> Decimal:
        """O maior patrimônio líquido (PL por cota vezes cotas) que uma gestora do jogador já fechou."""
        return session.scalar(
            select(func.coalesce(func.max(VentureDays.nav * VentureDays.quotas), 0))
            .join(Ventures, Ventures.id == VentureDays.venture_id)
            .join(Funds, Funds.id == Ventures.id)
            .where(
                Ventures.simulation_id == simulation_id,
                (Ventures.founder_player_id == player_id)
                | (Ventures.manager_player_id == player_id),
            )
        ) or Decimal(0)

    @transactional
    def sold_out_offers(
        self, session: Session, simulation_id: int, player_id: int
    ) -> int:
        """Ofertas de cotas de gestoras do jogador que jogadores e bots compraram por inteiro."""
        sold = (
            select(
                VentureIssuances.id,
                VentureIssuances.quotas,
                func.coalesce(func.sum(VentureOfferSales.quotas), 0).label("sold"),
            )
            .join(Ventures, Ventures.id == VentureIssuances.venture_id)
            .join(Funds, Funds.id == Ventures.id)
            .outerjoin(
                VentureOfferSales,
                (VentureOfferSales.simulation_id == VentureIssuances.simulation_id)
                & (VentureOfferSales.issuance_id == VentureIssuances.id)
                & VentureOfferSales.buyer_player_id.is_not(None),
            )
            .where(
                VentureIssuances.simulation_id == simulation_id,
                (Ventures.founder_player_id == player_id)
                | (Ventures.manager_player_id == player_id),
            )
            .group_by(VentureIssuances.id, VentureIssuances.quotas)
            .subquery()
        )
        return (
            session.scalar(
                select(func.count())
                .select_from(sold)
                .where(sold.c.sold >= sold.c.quotas)
            )
            or 0
        )

    @transactional
    def approved_merger_votes(
        self, session: Session, simulation_id: int, player_id: int
    ) -> int:
        """Votos a favor do jogador em fusões que a assembleia aprovou."""
        return (
            session.scalar(
                select(func.count())
                .select_from(VentureAssemblyVotes)
                .join(
                    VentureAssemblies,
                    (
                        VentureAssemblies.simulation_id
                        == VentureAssemblyVotes.simulation_id
                    )
                    & (VentureAssemblies.id == VentureAssemblyVotes.assembly_id),
                )
                .where(
                    VentureAssemblyVotes.simulation_id == simulation_id,
                    VentureAssemblyVotes.player_id == player_id,
                    VentureAssemblyVotes.in_favor.is_(True),
                    VentureAssemblies.agenda == FundAssemblyAgenda.MERGE.value,
                    VentureAssemblies.status == FundAssemblyStatus.APPROVED.value,
                )
            )
            or 0
        )

    @transactional
    def deposed_as_manager(
        self, session: Session, simulation_id: int, player_id: int
    ) -> int:
        """Assembleias que aprovaram a troca de gestor tirando o jogador do comando."""
        return (
            session.scalar(
                select(func.count())
                .select_from(VentureAssemblies)
                .join(Funds, Funds.id == VentureAssemblies.venture_id)
                .where(
                    VentureAssemblies.simulation_id == simulation_id,
                    VentureAssemblies.previous_manager_player_id == player_id,
                    VentureAssemblies.agenda
                    == FundAssemblyAgenda.REPLACE_MANAGER.value,
                    VentureAssemblies.status == FundAssemblyStatus.REPLACED.value,
                )
            )
            or 0
        )


def _signed_quantity():
    """Compra e desdobramento somam, venda e venda de fração subtraem, para o saldo de cada ativo."""
    return case(
        (
            EventEquity.event_type.in_(
                (EquityEventType.BUY.value, EquityEventType.SPLIT.value)
            ),
            EventEquity.quantity,
        ),
        (
            EventEquity.event_type.in_(
                (EquityEventType.SELL.value, EquityEventType.FRACTION_SELL.value)
            ),
            -EventEquity.quantity,
        ),
        else_=0,
    )


def _held_stock_ids(simulation_id: int, player_id: int):
    """Os ativos de renda variável com saldo positivo da carteira na partida."""
    return (
        select(EventEquity.stock_id)
        .where(
            EventEquity.simulation_id == simulation_id,
            EventEquity.player_id == player_id,
        )
        .group_by(EventEquity.stock_id)
        .having(func.sum(_signed_quantity()) > 0)
    )
