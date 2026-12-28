import datetime
import decimal
import uuid
from collections.abc import Iterable
from enum import Enum as PyEnum

from sqlalchemy import (
    BigInteger,
    Boolean,
    CheckConstraint,
    Computed,
    Date,
    DateTime,
    Double,
    Enum,
    ForeignKeyConstraint,
    Identity,
    Index,
    Integer,
    Numeric,
    PrimaryKeyConstraint,
    SmallInteger,
    Text,
    UniqueConstraint,
    Uuid,
    cast,
    func,
    text,
)
from sqlalchemy.dialects.postgresql import ARRAY, JSONB
from sqlalchemy.ext.hybrid import hybrid_property
from sqlalchemy.orm import (
    DeclarativeBase,
    Mapped,
    MappedColumn,
    mapped_column,
    relationship,
)

from backend.core.enum import (
    CASHFLOW_TYPES_WITH_ASSET_ONLY,
    CASHFLOW_TYPES_WITH_COVERED_TYPE,
    CASHFLOW_TYPES_WITH_LIFE_EVENT,
    CASHFLOW_TYPES_WITH_PROFESSION,
    CASHFLOW_TYPES_WITH_PROFESSION_ACTION,
    CASHFLOW_TYPES_WITH_QUANTITY,
    CREDIT_TYPES_WITH_INSTALLMENT,
    CREDIT_TYPES_WITH_PREPAYMENT_MODE,
    DERIVATIVE_CASH_TYPES,
    PLAYER_KINDS_WITH_COLOR,
    PLAYER_KINDS_WITH_OWN_NICKNAME,
    PLAYER_KINDS_WITH_USER,
    PROPERTY_ACTIONS,
    PROPERTY_ACTIONS_WITH_RENT,
    STATE_COMPANY_STATUSES_WITH_OFFER,
    STRATEGY_ACTIONS_ON_FIXED_INCOME,
    STRATEGY_ACTIONS_ON_LOAN,
    STRATEGY_ACTIONS_ON_STOCK,
    STRATEGY_ACTIONS_WITH_QUANTITY,
    STRATEGY_KINDS_WITH_PARAMS,
    STRATEGY_KINDS_WITH_QUANTITY,
    STRATEGY_KINDS_WITHOUT_KEY,
    AchievementCode,
    AssetClass,
    AssetOrigin,
    BankProduct,
    CashflowEventType,
    CompanySalesLimit,
    CompanySector,
    CorporateEventKind,
    CreditEventType,
    CreditGrade,
    Currency,
    DataOrigin,
    DebentureKind,
    DerivativeEventType,
    DrawingKind,
    EquityEventType,
    FixedIncomeEventType,
    FixedIncomeType,
    FundAssemblyAgenda,
    FundAssemblyStatus,
    FundBuybackState,
    FundComanagerEventKind,
    FundComanagerStatus,
    FundDirectedIssuanceStatus,
    FundRiskType,
    FutureContract,
    GovernmentEventType,
    HouseResult,
    IndicatorSeries,
    LifeEventKey,
    LoanKind,
    NewsType,
    OptionKind,
    OrderAction,
    OrderType,
    PlayerKind,
    PrepaymentMode,
    Profession,
    ProfessionAction,
    PropertySize,
    PropertyStatus,
    RateIndexType,
    SovereignFlowKind,
    StateCompanyOrigin,
    StateCompanySize,
    StateCompanyStatus,
    StateLever,
    StrategyAction,
    StrategyKey,
    StrategyLogKind,
    StrategyOrderStatus,
    SummaryKind,
    SupplyContractStatus,
    VentureIssuanceKind,
)
from backend.core.player_colors import PLAYER_COLORS


class Base(DeclarativeBase):
    pass


def _native_enum(members: Iterable[PyEnum], name: str) -> Enum:
    """O tipo nativo do Postgres com os valores do enum do Python: o código lê e grava o `.value`."""
    return Enum(*(member.value for member in members), name=name)


def _identity_key(type_: type[Integer]) -> MappedColumn[int]:
    """A chave substituta que o banco numera sozinho (`GENERATED ALWAYS AS IDENTITY`)."""
    return mapped_column(type_, Identity(always=True), primary_key=True)


def _in(column: str, members: Iterable[PyEnum]) -> str:
    """O trecho SQL `coluna IN (...)` dos membros dados, em ordem de valor."""
    values = ", ".join(
        f"'{member.value}'" for member in sorted(members, key=lambda m: m.value)
    )
    return f"{column} IN ({values})"


def _filled_in(column: str, members: Iterable[PyEnum]) -> str:
    """Verdadeiro só com a coluna preenchida e entre os membros: coluna vazia dá falso, nunca nulo."""
    return f"({column} IS NOT NULL AND {_in(column, members)})"


class FixedIncomeAsset(Base):
    """O título que um jogador comprou, da vitrine da partida."""

    __tablename__ = "fixed_income_assets"
    __table_args__ = (
        ForeignKeyConstraint(
            ["simulation_id"],
            ["simulations.id"],
            ondelete="CASCADE",
            onupdate="CASCADE",
            name="fixed_income_assets_simulation_id_fkey",
        ),
        PrimaryKeyConstraint("id", name="fixed_income_assets_pkey"),
        UniqueConstraint(
            "simulation_id",
            "asset_uuid",
            name="fixed_income_assets_simulation_uuid_key",
        ),
        # Alvo da chave composta dos eventos de renda fixa
        UniqueConstraint(
            "simulation_id", "id", name="fixed_income_assets_simulation_id_id_key"
        ),
    )

    id: Mapped[int] = _identity_key(BigInteger)
    simulation_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    asset_uuid: Mapped[uuid.UUID] = mapped_column(Uuid, nullable=False)
    name: Mapped[str] = mapped_column(Text, nullable=False)
    issuer: Mapped[str] = mapped_column(Text, nullable=False)
    investment_type: Mapped[str] = mapped_column(
        Enum(*(member.name for member in FixedIncomeType), name="investment_type"),
        nullable=False,
    )
    rate_type: Mapped[str] = mapped_column(
        Enum(*(member.name for member in RateIndexType), name="rate_type"),
        nullable=False,
    )
    maturity_date: Mapped[datetime.date] = mapped_column(Date, nullable=False)
    interest_rate: Mapped[decimal.Decimal] = mapped_column(
        Numeric(20, 6), nullable=False
    )
    daily_liquidity: Mapped[bool] = mapped_column(
        Boolean, nullable=False, server_default=text("false")
    )
    player_cap: Mapped[decimal.Decimal | None] = mapped_column(Numeric(20, 2))
    offered_until: Mapped[datetime.date | None] = mapped_column(Date)
    risk_premium: Mapped[decimal.Decimal | None] = mapped_column(Numeric(20, 6))

    event_fixed_income: Mapped[list["EventFixedIncome"]] = relationship(
        "EventFixedIncome", back_populates="asset", overlaps="event_fixed_income"
    )


class EconomicIndicatorHistory(Base):
    __tablename__ = "economic_indicator_history"
    __table_args__ = (
        ForeignKeyConstraint(
            ["simulation_id"],
            ["simulations.id"],
            ondelete="CASCADE",
            onupdate="CASCADE",
            name="economic_indicator_history_simulation_id_fkey",
        ),
        # Uma linha por (série, dia) na série comum (partida vazia) e uma por partida
        UniqueConstraint(
            "series",
            "ref_date",
            "simulation_id",
            name="economic_indicator_history_key",
            postgresql_nulls_not_distinct=True,
        ),
        # As cópias são poucas: o índice parcial deixa a cascata do apagar da partida direto nelas
        Index(
            "economic_indicator_history_simulation_id_idx",
            "simulation_id",
            postgresql_where=text("simulation_id IS NOT NULL"),
        ),
    )
    # A chave é a UQ do banco; o ORM identifica a linha pelas mesmas colunas
    __mapper_args__ = {  # noqa: RUF012
        "primary_key": ["series", "ref_date", "simulation_id"]
    }

    series: Mapped[str] = mapped_column(
        _native_enum(IndicatorSeries, "indicator_series"),
    )
    ref_date: Mapped[datetime.date] = mapped_column(Date)
    value: Mapped[decimal.Decimal] = mapped_column(Numeric(20, 8), nullable=False)
    origin: Mapped[str] = mapped_column(
        _native_enum(DataOrigin, "data_origin"), nullable=False
    )
    # Vazio é a série comum; preenchido é a cópia congelada daquela partida
    simulation_id: Mapped[int | None] = mapped_column(BigInteger)


class FetchLog(Base):
    __tablename__ = "fetch_logs"
    __table_args__ = (PrimaryKeyConstraint("series", name="fetch_logs_pkey"),)

    series: Mapped[str] = mapped_column(
        _native_enum(IndicatorSeries, "indicator_series"),
        primary_key=True,
    )
    attempted_at: Mapped[datetime.datetime] = mapped_column(
        DateTime(True), nullable=False
    )
    succeeded_at: Mapped[datetime.datetime | None] = mapped_column(DateTime(True))


class GeneratedFuture(Base):
    """Os controles do futuro gravado: há no máximo um, e gerar de novo o troca."""

    __tablename__ = "generated_futures"
    __table_args__ = (
        CheckConstraint("id = 1", name="generated_futures_single_row"),
        PrimaryKeyConstraint("id", name="generated_futures_pkey"),
    )

    id: Mapped[int] = mapped_column(SmallInteger, primary_key=True)
    seed: Mapped[int] = mapped_column(BigInteger, nullable=False)
    temperature: Mapped[decimal.Decimal] = mapped_column(Numeric(4, 2), nullable=False)
    inflation_level: Mapped[decimal.Decimal] = mapped_column(
        Numeric(5, 2), nullable=False
    )
    surge_frequency: Mapped[decimal.Decimal] = mapped_column(
        Numeric(4, 2), nullable=False
    )
    surge_intensity: Mapped[decimal.Decimal] = mapped_column(
        Numeric(5, 2), nullable=False
    )
    until: Mapped[datetime.date] = mapped_column(Date, nullable=False)
    generated_at: Mapped[datetime.datetime] = mapped_column(
        DateTime(True), nullable=False
    )
    # Até onde o real ocupou o lugar do gerado depois da gravação; nulo enquanto
    # o futuro parte do último dia real de cada série
    real_advanced_until: Mapped[datetime.date | None] = mapped_column(Date)


class LastSimulationSettings(Base):
    """As regras da próxima partida, compartilhadas pelo servidor do host."""

    __tablename__ = "last_simulation_settings"
    __table_args__ = (
        CheckConstraint("id = 1", name="last_simulation_settings_single_row"),
        ForeignKeyConstraint(
            ["applied_preset_id"],
            ["presets.id"],
            ondelete="SET NULL",
            name="last_simulation_settings_applied_preset_id_fkey",
        ),
        PrimaryKeyConstraint("id", name="last_simulation_settings_pkey"),
    )

    id: Mapped[int] = mapped_column(SmallInteger, primary_key=True)
    settings: Mapped[dict] = mapped_column(JSONB, nullable=False)
    # O preset de onde vêm as regras; nulo quando foram montadas à mão
    applied_preset_id: Mapped[int | None] = mapped_column(Integer)


class ImportSettings(Base):
    """As escolhas do host sobre como a base é importada; sem linha valem os padrões."""

    __tablename__ = "import_settings"
    __table_args__ = (
        CheckConstraint("id = 1", name="import_settings_single_row"),
        PrimaryKeyConstraint("id", name="import_settings_pkey"),
    )

    id: Mapped[int] = mapped_column(SmallInteger, primary_key=True)
    correct_price_errors: Mapped[bool] = mapped_column(
        Boolean, nullable=False, server_default=text("true")
    )


class Preset(Base):
    """Regras de partida com nome: os prontos do app e os salvos neste servidor."""

    __tablename__ = "presets"
    __table_args__ = (
        PrimaryKeyConstraint("id", name="presets_pkey"),
        Index("presets_name_lower_key", text("lower(name)"), unique=True),
    )

    id: Mapped[int] = _identity_key(Integer)
    name: Mapped[str] = mapped_column(Text, nullable=False)
    built_in: Mapped[bool] = mapped_column(
        Boolean, nullable=False, server_default=text("false")
    )
    # Regras sem o nome da partida; o que faltar vem do padrão ao carregar
    config: Mapped[dict] = mapped_column(JSONB, nullable=False)
    created_at: Mapped[datetime.datetime] = mapped_column(
        DateTime(True), nullable=False, server_default=text("now()")
    )


class Sectors(Base):
    __tablename__ = "sectors"
    __table_args__ = (
        PrimaryKeyConstraint("id", name="sectors_pkey"),
        UniqueConstraint("name", name="sectors_name_key"),
    )

    id: Mapped[int] = _identity_key(Integer)
    name: Mapped[str] = mapped_column(Text, nullable=False)

    segments: Mapped[list["Segments"]] = relationship(
        "Segments", back_populates="sector"
    )


class Segments(Base):
    __tablename__ = "segments"
    __table_args__ = (
        ForeignKeyConstraint(
            ["sector_id"],
            ["sectors.id"],
            ondelete="CASCADE",
            onupdate="CASCADE",
            name="segments_sector_id_fkey",
        ),
        PrimaryKeyConstraint("id", name="segments_pkey"),
        UniqueConstraint("sector_id", "name", name="segments_sector_id_name_key"),
    )

    id: Mapped[int] = _identity_key(Integer)
    sector_id: Mapped[int] = mapped_column(Integer, nullable=False)
    name: Mapped[str] = mapped_column(Text, nullable=False)

    sector: Mapped["Sectors"] = relationship("Sectors", back_populates="segments")
    stock: Mapped[list["Stock"]] = relationship("Stock", back_populates="segment")


class Stock(Base):
    __tablename__ = "stocks"
    __table_args__ = (
        ForeignKeyConstraint(
            ["segment_id"],
            ["segments.id"],
            ondelete="SET NULL",
            onupdate="CASCADE",
            name="stocks_segment_id_fkey",
        ),
        ForeignKeyConstraint(
            ["simulation_id"],
            ["simulations.id"],
            ondelete="CASCADE",
            onupdate="CASCADE",
            name="stocks_simulation_id_fkey",
        ),
        PrimaryKeyConstraint("id", name="stocks_pkey"),
        # Um ticker por escopo: um só no catálogo (partida vazia) e um só em cada partida
        UniqueConstraint(
            "simulation_id",
            "ticker",
            name="stocks_ticker_key",
            postgresql_nulls_not_distinct=True,
        ),
        # Alvo da chave composta da cota da entidade
        UniqueConstraint("simulation_id", "id", name="stocks_simulation_id_id_key"),
    )

    id: Mapped[int] = _identity_key(Integer)
    ticker: Mapped[str] = mapped_column(Text, nullable=False)
    name: Mapped[str] = mapped_column(Text, nullable=False)
    asset_class: Mapped[str] = mapped_column(
        _native_enum(AssetClass, "asset_class"),
        nullable=False,
    )
    # Moeda em que a fonte cota o ativo; o preço guardado é sempre em real
    currency: Mapped[str] = mapped_column(
        _native_enum(Currency, "currency"),
        nullable=False,
    )
    # Nacional ou internacional: nasce pela moeda e pela classe, e a Central de dados troca
    origin: Mapped[str] = mapped_column(
        _native_enum(AssetOrigin, "asset_origin"),
        nullable=False,
    )
    segment_id: Mapped[int | None] = mapped_column(Integer)
    # Vazio é o ativo do catálogo real; preenchido é o ativo criado naquela partida
    # (cota de gestora, estatal fundada), que sai junto com ela
    simulation_id: Mapped[int | None] = mapped_column(BigInteger)

    segment: Mapped["Segments | None"] = relationship(
        "Segments", back_populates="stock"
    )
    event_equity: Mapped[list["EventEquity"]] = relationship(
        "EventEquity", back_populates="stock"
    )
    stock_price_history: Mapped[list["StockPriceHistory"]] = relationship(
        "StockPriceHistory", back_populates="stock"
    )
    stock_corporate_event: Mapped[list["StockCorporateEvent"]] = relationship(
        "StockCorporateEvent", back_populates="stock"
    )


class Simulations(Base):
    __tablename__ = "simulations"
    __table_args__ = (
        PrimaryKeyConstraint("id", name="simulations_pkey"),
        UniqueConstraint("name", name="simulations_name_key"),
    )

    id: Mapped[int] = _identity_key(BigInteger)
    name: Mapped[str] = mapped_column(Text, nullable=False)
    # Os imprevistos saem dela: fica no servidor, fora das regras
    random_seed: Mapped[int] = mapped_column(BigInteger, nullable=False)
    # Partida só de estratégias, rodada pelo host sem espera entre os pregões
    is_backtest: Mapped[bool] = mapped_column(
        Boolean, nullable=False, server_default=text("false")
    )
    # Rascunho da rodada de muitos futuros: lê só a série real da comum e a própria
    # série gerada, e nunca aparece entre as partidas salvas
    is_draft: Mapped[bool] = mapped_column(
        Boolean, nullable=False, server_default=text("false")
    )
    # As regras da partida: `SimulationSettingsDTO.model_dump(mode="json")` sem o
    # nome, o mesmo formato de `Preset.config`. A leitura valida o JSON inteiro
    # contra o DTO e recusa chave desconhecida: regra nova é um campo do DTO com
    # valor padrão; regra removida pede uma migration `rules - 'chave'`.
    rules: Mapped[dict] = mapped_column(JSONB, nullable=False)
    created_at: Mapped[datetime.datetime] = mapped_column(
        DateTime(True), nullable=False
    )
    last_simulated_at: Mapped[datetime.datetime] = mapped_column(
        DateTime(True), nullable=False
    )

    event_cashflow: Mapped[list["EventCashflow"]] = relationship(
        "EventCashflow", back_populates="simulation"
    )
    event_equity: Mapped[list["EventEquity"]] = relationship(
        "EventEquity", back_populates="simulation"
    )
    event_fixed_income: Mapped[list["EventFixedIncome"]] = relationship(
        "EventFixedIncome", back_populates="simulation", overlaps="event_fixed_income"
    )
    snapshots: Mapped[list["Snapshots"]] = relationship(
        "Snapshots", back_populates="simulation"
    )


class Users(Base):
    __tablename__ = "users"
    __table_args__ = (
        PrimaryKeyConstraint("id", name="users_pkey"),
        UniqueConstraint("client_id", name="users_client_id_key"),
        UniqueConstraint("nickname", name="users_nickname_key"),
    )

    id: Mapped[int] = _identity_key(Integer)
    client_id: Mapped[uuid.UUID] = mapped_column(Uuid, nullable=False)
    nickname: Mapped[str] = mapped_column(Text, nullable=False)
    created_at: Mapped[datetime.datetime] = mapped_column(
        DateTime(True), nullable=False
    )
    settings: Mapped[dict] = mapped_column(
        JSONB, nullable=False, server_default=text("'{}'::jsonb")
    )


def _kind_in(kinds: frozenset[PlayerKind]) -> str:
    """O trecho SQL `kind IN (...)` dos tipos de jogador dados."""
    return _in("kind", kinds)


class Players(Base):
    """Quem joga uma partida: a pessoa, o bot, a gestora, o banco ou o Fundo Soberano; dono da carteira, dos eventos e dos snapshots."""

    __tablename__ = "players"
    __table_args__ = (
        ForeignKeyConstraint(
            ["simulation_id"],
            ["simulations.id"],
            ondelete="CASCADE",
            onupdate="CASCADE",
            name="players_simulation_id_fkey",
        ),
        ForeignKeyConstraint(
            ["user_id"],
            ["users.id"],
            ondelete="CASCADE",
            onupdate="CASCADE",
            name="players_user_id_fkey",
        ),
        PrimaryKeyConstraint("id", name="players_pkey"),
        UniqueConstraint(
            "simulation_id", "client_id", name="players_simulation_id_client_id_key"
        ),
        UniqueConstraint(
            "simulation_id", "color", name="players_simulation_id_color_key"
        ),
        UniqueConstraint(
            "simulation_id", "user_id", name="players_simulation_id_user_id_key"
        ),
        # Alvo das chaves compostas dos eventos, dos snapshots e da profissão
        UniqueConstraint("simulation_id", "id", name="players_simulation_id_id_key"),
        # Alvo da chave composta da entidade, que prende o tipo
        UniqueConstraint("id", "kind", name="players_id_kind_key"),
        CheckConstraint("team BETWEEN 1 AND 10", name="players_team_check"),
        CheckConstraint(
            f"(user_id IS NOT NULL) = ({_kind_in(PLAYER_KINDS_WITH_USER)})",
            name="players_user_by_kind_check",
        ),
        CheckConstraint(
            f"(nickname IS NOT NULL) = ({_kind_in(PLAYER_KINDS_WITH_OWN_NICKNAME)})",
            name="players_nickname_by_kind_check",
        ),
        CheckConstraint(
            f"(color IS NOT NULL) = ({_kind_in(PLAYER_KINDS_WITH_COLOR)})",
            name="players_color_by_kind_check",
        ),
        CheckConstraint(
            f"({_kind_in(PLAYER_KINDS_WITH_COLOR)}) OR (team IS NULL AND party IS NULL)",
            name="players_team_party_by_kind_check",
        ),
        # Cada partida tem um fundo soberano só
        Index(
            "players_sovereign_fund_key",
            "simulation_id",
            unique=True,
            postgresql_where=text(f"kind = '{PlayerKind.SOVEREIGN_FUND.value}'"),
        ),
    )

    id: Mapped[int] = _identity_key(BigInteger)
    simulation_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    kind: Mapped[str] = mapped_column(
        _native_enum(PlayerKind, "player_kind"),
        nullable=False,
    )
    # A conta da pessoa; nulo no bot, na gestora, no banco e no Fundo Soberano
    user_id: Mapped[int | None] = mapped_column(Integer)
    # O apelido do bot; o da pessoa mora no usuário
    nickname: Mapped[str | None] = mapped_column(Text)
    # A conta do jogador no motor
    client_id: Mapped[uuid.UUID] = mapped_column(Uuid, nullable=False)
    # Só em pessoa e bot
    color: Mapped[str | None] = mapped_column(Enum(*PLAYER_COLORS, name="player_color"))
    # Índice da equipe (1 a 10); nulo fora do modo em equipes
    team: Mapped[int | None] = mapped_column(SmallInteger)
    # Sigla do partido que o Comissionado escolheu; nulo nas demais profissões
    party: Mapped[str | None] = mapped_column(Text)
    # O capital com que o jogador entrou na partida: a base do capital colocado dele
    starting_cash: Mapped[decimal.Decimal] = mapped_column(
        Numeric(20, 6), nullable=False
    )
    # Dia em que a quarentena de fundar gestora foi encerrada à mão: afastamentos até ele deixam de bloquear
    founding_ban_lifted_on: Mapped[datetime.date | None] = mapped_column(Date)
    # Dias em que o console do modo debug forçou uma demissão do jogador; contam como as sorteadas
    forced_layoff_days: Mapped[list[datetime.date]] = mapped_column(
        ARRAY(Date), nullable=False, server_default=text("'{}'::date[]")
    )


class EventCashflow(Base):
    __tablename__ = "event_cashflow"
    __table_args__ = (
        ForeignKeyConstraint(
            ["simulation_id"],
            ["simulations.id"],
            ondelete="CASCADE",
            onupdate="CASCADE",
            name="event_cashflow_simulation_id_fkey",
        ),
        ForeignKeyConstraint(
            ["stock_id"],
            ["stocks.id"],
            onupdate="CASCADE",
            name="event_cashflow_stock_id_fkey",
        ),
        ForeignKeyConstraint(
            ["simulation_id", "player_id"],
            ["players.simulation_id", "players.id"],
            ondelete="CASCADE",
            onupdate="CASCADE",
            name="event_cashflow_player_fkey",
        ),
        ForeignKeyConstraint(
            ["simulation_id", "property_id"],
            ["real_estate_properties.simulation_id", "real_estate_properties.id"],
            ondelete="CASCADE",
            onupdate="CASCADE",
            name="event_cashflow_property_fkey",
        ),
        PrimaryKeyConstraint("id", name="event_cashflow_pkey"),
        CheckConstraint("quantity > 0", name="event_cashflow_quantity_check"),
        CheckConstraint(
            f"(stock_id IS NOT NULL) = ({_in('event_type', CASHFLOW_TYPES_WITH_QUANTITY | CASHFLOW_TYPES_WITH_ASSET_ONLY)})",
            name="event_cashflow_stock_by_type_check",
        ),
        CheckConstraint(
            f"(quantity IS NOT NULL) = ({_in('event_type', CASHFLOW_TYPES_WITH_QUANTITY)})",
            name="event_cashflow_quantity_by_type_check",
        ),
        CheckConstraint(
            f"(covered_type IS NOT NULL) = ({_in('event_type', CASHFLOW_TYPES_WITH_COVERED_TYPE)})",
            name="event_cashflow_covered_type_by_type_check",
        ),
        CheckConstraint(
            f"(life_event IS NOT NULL) = ({_in('event_type', CASHFLOW_TYPES_WITH_LIFE_EVENT)})",
            name="event_cashflow_life_event_by_type_check",
        ),
        CheckConstraint(
            f"(profession IS NOT NULL) = ({_in('event_type', CASHFLOW_TYPES_WITH_PROFESSION)})",
            name="event_cashflow_profession_by_type_check",
        ),
        CheckConstraint(
            f"(profession_action IS NOT NULL) = ({_in('event_type', CASHFLOW_TYPES_WITH_PROFESSION_ACTION)})",
            name="event_cashflow_profession_action_by_type_check",
        ),
        # O código do contrato vem só nos lançamentos de opções e futuros
        CheckConstraint(
            f"derivative_code IS NULL OR {_in('event_type', DERIVATIVE_CASH_TYPES)}",
            name="event_cashflow_derivative_code_by_type_check",
        ),
        # O imóvel, o aluguel e a taxa do IGP-M vêm só nas ações do Locador que os têm
        CheckConstraint(
            f"((property_id IS NOT NULL) = {_filled_in('profession_action', PROPERTY_ACTIONS)})"
            f" AND ((property_rent IS NOT NULL) = {_filled_in('profession_action', PROPERTY_ACTIONS_WITH_RENT)})"
            f" AND ((igpm_rate IS NOT NULL) = {_filled_in('profession_action', [ProfessionAction.PROPERTY_READJUSTED])})",
            name="event_cashflow_property_by_action_check",
        ),
        # O dado de cada ação só vem nela, e o do teto da comissão só no salário; o lançamento antigo fica sem ele
        CheckConstraint(
            f"(sold_share IS NULL OR {_filled_in('profession_action', [ProfessionAction.SELL_CAPITAL])})"
            f" AND (price_deviation IS NULL OR {_filled_in('profession_action', [ProfessionAction.SET_PRICE])})"
            f" AND ((locked_dollar IS NULL AND spot_dollar IS NULL)"
            f" OR {_filled_in('profession_action', [ProfessionAction.EXCHANGE_LOCK_ENDED])})"
            f" AND (commission_capped IS NULL OR {_in('event_type', [CashflowEventType.SALARY])})",
            name="event_cashflow_profession_detail_by_action_check",
        ),
        Index(
            "event_cashflow_simulation_player_idx",
            "simulation_id",
            "player_id",
            "event_date",
        ),
    )

    id: Mapped[int] = _identity_key(BigInteger)
    simulation_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    player_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    event_type: Mapped[str] = mapped_column(
        _native_enum(CashflowEventType, "cashflow_event_type"), nullable=False
    )
    amount: Mapped[decimal.Decimal] = mapped_column(Numeric(20, 6), nullable=False)
    # Qual imprevisto foi, para o histórico; só nos imprevistos
    life_event: Mapped[str | None] = mapped_column(
        _native_enum(LifeEventKey, "life_event")
    )
    # A profissão nova; só na troca de profissão
    profession: Mapped[str | None] = mapped_column(
        _native_enum(Profession, "profession")
    )
    # O nome da ação da mecânica da profissão; só nas ações e despesas dela
    profession_action: Mapped[str | None] = mapped_column(
        _native_enum(ProfessionAction, "profession_action")
    )
    # O ativo de que veio o dividendo; nulo nos eventos que não vêm de um ativo
    stock_id: Mapped[int | None] = mapped_column(Integer)
    # O código da opção ou do contrato futuro que moveu o caixa; nulo nos outros lançamentos
    derivative_code: Mapped[str | None] = mapped_column(Text)
    event_date: Mapped[datetime.date] = mapped_column(Date, nullable=False)
    # Quantos papéis a compra, a venda ou a subscrição moveu; nulo nos outros lançamentos
    quantity: Mapped[decimal.Decimal | None] = mapped_column(Numeric(20, 8))
    # No resgate automático, o débito que ele cobriu; nulo nos outros lançamentos
    covered_type: Mapped[str | None] = mapped_column(
        _native_enum(CashflowEventType, "cashflow_event_type")
    )
    # O imóvel do lançamento do Locador; nulo nos outros lançamentos
    property_id: Mapped[int | None] = mapped_column(BigInteger)
    # O aluguel do contrato depois do lançamento; nulo na venda e nos lançamentos sem imóvel
    property_rent: Mapped[decimal.Decimal | None] = mapped_column(Numeric(20, 6))
    # A taxa de 12 meses do IGP-M que reajustou o aluguel; só no reajuste
    igpm_rate: Mapped[decimal.Decimal | None] = mapped_column(Numeric(10, 6))
    # A fração do capital que a venda do Empreendedor tirou; só na venda
    sold_share: Mapped[decimal.Decimal | None] = mapped_column(Numeric(6, 4))
    # O preço salvo contra a referência do dia da troca; só na troca de preço do Autônomo
    price_deviation: Mapped[decimal.Decimal | None] = mapped_column(Numeric(10, 6))
    # O dólar combinado e o dólar do dia em que a trava do Exportador acabou; só no fim da trava
    locked_dollar: Mapped[decimal.Decimal | None] = mapped_column(Numeric(20, 6))
    spot_dollar: Mapped[decimal.Decimal | None] = mapped_column(Numeric(20, 6))
    # Se a comissão do Corretor bateu o teto no mês; só no salário do Corretor
    commission_capped: Mapped[bool | None] = mapped_column(Boolean)

    simulation: Mapped["Simulations"] = relationship(
        "Simulations", back_populates="event_cashflow"
    )

    @hybrid_property
    def life_event_key(self) -> str | None:
        """O que o lançamento do histórico da vida cita: o imprevisto, a profissão nova ou a ação da mecânica."""
        return self.life_event or self.profession or self.profession_action

    @life_event_key.inplace.expression
    @classmethod
    def _life_event_key_expression(cls):
        return func.coalesce(
            cast(cls.life_event, Text),
            cast(cls.profession, Text),
            cast(cls.profession_action, Text),
        )


class EventEquity(Base):
    __tablename__ = "event_equity"
    __table_args__ = (
        ForeignKeyConstraint(
            ["simulation_id"],
            ["simulations.id"],
            ondelete="CASCADE",
            onupdate="CASCADE",
            name="event_equity_simulation_id_fkey",
        ),
        ForeignKeyConstraint(
            ["stock_id"],
            ["stocks.id"],
            onupdate="CASCADE",
            name="event_equity_stock_id_fkey",
        ),
        ForeignKeyConstraint(
            ["simulation_id", "player_id"],
            ["players.simulation_id", "players.id"],
            ondelete="CASCADE",
            onupdate="CASCADE",
            name="event_equity_player_fkey",
        ),
        PrimaryKeyConstraint("id", name="event_equity_pkey"),
        # O desdobramento muda a quantidade nos dois sentidos (o grupamento a reduz) e
        # não tem preço; os demais eventos movem quantidade positiva
        CheckConstraint(
            f"quantity > 0 OR (event_type = '{EquityEventType.SPLIT.value}'"
            " AND quantity <> 0 AND price = 0)",
            name="event_equity_quantity_by_type_check",
        ),
        CheckConstraint("impact_factor > 0", name="event_equity_impact_factor_check"),
        Index(
            "event_equity_simulation_player_idx",
            "simulation_id",
            "player_id",
            "event_date",
        ),
    )

    id: Mapped[int] = _identity_key(BigInteger)
    simulation_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    player_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    stock_id: Mapped[int] = mapped_column(Integer, nullable=False)
    event_type: Mapped[str] = mapped_column(
        _native_enum(EquityEventType, "equity_event_type"), nullable=False
    )
    quantity: Mapped[decimal.Decimal] = mapped_column(Numeric(20, 8), nullable=False)
    price: Mapped[decimal.Decimal] = mapped_column(Numeric(20, 6), nullable=False)
    event_date: Mapped[datetime.date] = mapped_column(Date, nullable=False)
    impact_factor: Mapped[decimal.Decimal] = mapped_column(Numeric, nullable=False)
    # O tipo da ordem de origem da execução; nulo fora das ordens e nas linhas antigas
    order_type: Mapped[str | None] = mapped_column(
        _native_enum(OrderType, "order_type"), nullable=True
    )

    stock: Mapped["Stock"] = relationship("Stock", back_populates="event_equity")
    simulation: Mapped["Simulations"] = relationship(
        "Simulations", back_populates="event_equity"
    )


class EventDerivative(Base):
    """Os eventos de opções e de contratos futuros; a posição é a soma deles."""

    __tablename__ = "event_derivative"
    __table_args__ = (
        ForeignKeyConstraint(
            ["simulation_id"],
            ["simulations.id"],
            ondelete="CASCADE",
            onupdate="CASCADE",
            name="event_derivative_simulation_id_fkey",
        ),
        ForeignKeyConstraint(
            ["stock_id"],
            ["stocks.id"],
            onupdate="CASCADE",
            name="event_derivative_stock_id_fkey",
        ),
        ForeignKeyConstraint(
            ["simulation_id", "player_id"],
            ["players.simulation_id", "players.id"],
            ondelete="CASCADE",
            onupdate="CASCADE",
            name="event_derivative_player_fkey",
        ),
        PrimaryKeyConstraint("id", name="event_derivative_pkey"),
        # A linha é de uma opção (ação, tipo e preço combinado) ou de um contrato futuro
        CheckConstraint(
            "(stock_id IS NULL) = (contract IS NOT NULL)"
            " AND (stock_id IS NULL) = (option_kind IS NULL)"
            " AND (stock_id IS NULL) = (strike IS NULL)",
            name="event_derivative_asset_check",
        ),
        Index(
            "event_derivative_simulation_player_idx",
            "simulation_id",
            "player_id",
            "event_date",
        ),
    )

    id: Mapped[int] = _identity_key(BigInteger)
    simulation_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    player_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    stock_id: Mapped[int | None] = mapped_column(Integer)
    event_type: Mapped[str] = mapped_column(
        _native_enum(DerivativeEventType, "derivative_event_type"), nullable=False
    )
    option_kind: Mapped[str | None] = mapped_column(
        _native_enum(OptionKind, "option_kind")
    )
    contract: Mapped[str | None] = mapped_column(
        _native_enum(FutureContract, "future_contract")
    )
    expiry: Mapped[datetime.date] = mapped_column(Date, nullable=False)
    strike: Mapped[decimal.Decimal | None] = mapped_column(Numeric(20, 6))
    code: Mapped[str] = mapped_column(Text, nullable=False)
    quantity: Mapped[decimal.Decimal] = mapped_column(Numeric(20, 8), nullable=False)
    covered: Mapped[decimal.Decimal] = mapped_column(Numeric(20, 8), nullable=False)
    cost: Mapped[decimal.Decimal] = mapped_column(Numeric(20, 6), nullable=False)
    mark: Mapped[decimal.Decimal] = mapped_column(Numeric(20, 6), nullable=False)
    guarantee: Mapped[decimal.Decimal] = mapped_column(Numeric(20, 6), nullable=False)
    shortfall: Mapped[decimal.Decimal] = mapped_column(Numeric(20, 6), nullable=False)
    price: Mapped[decimal.Decimal] = mapped_column(Numeric(20, 6), nullable=False)
    result: Mapped[decimal.Decimal] = mapped_column(Numeric(20, 6), nullable=False)
    event_date: Mapped[datetime.date] = mapped_column(Date, nullable=False)


class EventFixedIncome(Base):
    __tablename__ = "event_fixed_income"
    __table_args__ = (
        ForeignKeyConstraint(
            ["simulation_id"],
            ["simulations.id"],
            ondelete="CASCADE",
            onupdate="CASCADE",
            name="event_fixed_income_simulation_id_fkey",
        ),
        ForeignKeyConstraint(
            ["simulation_id", "asset_id"],
            ["fixed_income_assets.simulation_id", "fixed_income_assets.id"],
            ondelete="CASCADE",
            onupdate="CASCADE",
            name="event_fixed_income_asset_fkey",
        ),
        ForeignKeyConstraint(
            ["simulation_id", "player_id"],
            ["players.simulation_id", "players.id"],
            ondelete="CASCADE",
            onupdate="CASCADE",
            name="event_fixed_income_player_fkey",
        ),
        PrimaryKeyConstraint("id", name="event_fixed_income_pkey"),
        CheckConstraint("amount > 0", name="event_fixed_income_amount_check"),
        Index(
            "event_fixed_income_simulation_player_idx",
            "simulation_id",
            "player_id",
            "event_date",
        ),
    )

    id: Mapped[int] = _identity_key(BigInteger)
    simulation_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    player_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    asset_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    event_type: Mapped[str] = mapped_column(
        _native_enum(FixedIncomeEventType, "fixed_income_event_type"), nullable=False
    )
    amount: Mapped[decimal.Decimal] = mapped_column(Numeric(20, 6), nullable=False)
    # IR e IOF retidos no resgate (bruto - líquido); zero na aplicação
    tax_withheld: Mapped[decimal.Decimal] = mapped_column(
        Numeric(20, 6), nullable=False
    )
    # Dólar do dia em reais; só a conta em dólar guarda
    fx_rate: Mapped[decimal.Decimal | None] = mapped_column(Numeric(20, 8))
    event_date: Mapped[datetime.date] = mapped_column(Date, nullable=False)

    asset: Mapped["FixedIncomeAsset"] = relationship(
        "FixedIncomeAsset",
        back_populates="event_fixed_income",
        overlaps="event_fixed_income",
    )
    simulation: Mapped["Simulations"] = relationship(
        "Simulations",
        back_populates="event_fixed_income",
        overlaps="asset,event_fixed_income",
    )


class Loans(Base):
    """Um empréstimo do jogador: os termos travados na contratação; as parcelas, a amortização e a quitação saem dos eventos de crédito."""

    __tablename__ = "loans"
    __table_args__ = (
        ForeignKeyConstraint(
            ["simulation_id"],
            ["simulations.id"],
            ondelete="CASCADE",
            onupdate="CASCADE",
            name="loans_simulation_id_fkey",
        ),
        ForeignKeyConstraint(
            ["simulation_id", "player_id"],
            ["players.simulation_id", "players.id"],
            ondelete="CASCADE",
            onupdate="CASCADE",
            name="loans_player_fkey",
        ),
        PrimaryKeyConstraint("id", name="loans_pkey"),
        CheckConstraint(
            "principal > 0 AND term_months > 0 AND annual_rate >= 0",
            name="loans_terms_check",
        ),
        # Alvo da chave composta dos eventos de crédito
        UniqueConstraint("simulation_id", "id", name="loans_simulation_id_id_key"),
        CheckConstraint(
            f"(grade IS NOT NULL) = (kind = '{LoanKind.CREDIT.value}')",
            name="loans_grade_by_kind_check",
        ),
        Index("loans_simulation_player_idx", "simulation_id", "player_id"),
    )

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True)
    simulation_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    # Quem deve hoje: a dívida muda de dono com o histórico
    player_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    kind: Mapped[str] = mapped_column(
        _native_enum(LoanKind, "loan_kind"), nullable=False
    )
    # Juro anual travado na assinatura
    annual_rate: Mapped[decimal.Decimal] = mapped_column(Numeric(10, 6), nullable=False)
    term_months: Mapped[int] = mapped_column(Integer, nullable=False)
    # A nota da assinatura; só o crédito comum tem
    grade: Mapped[str | None] = mapped_column(_native_enum(CreditGrade, "credit_grade"))
    contracted_on: Mapped[datetime.date] = mapped_column(Date, nullable=False)
    principal: Mapped[decimal.Decimal] = mapped_column(Numeric(20, 6), nullable=False)


class EventCredit(Base):
    __tablename__ = "event_credit"
    __table_args__ = (
        ForeignKeyConstraint(
            ["simulation_id"],
            ["simulations.id"],
            ondelete="CASCADE",
            onupdate="CASCADE",
            name="event_credit_simulation_id_fkey",
        ),
        ForeignKeyConstraint(
            ["simulation_id", "player_id"],
            ["players.simulation_id", "players.id"],
            ondelete="CASCADE",
            onupdate="CASCADE",
            name="event_credit_player_fkey",
        ),
        ForeignKeyConstraint(
            ["simulation_id", "loan_id"],
            ["loans.simulation_id", "loans.id"],
            ondelete="CASCADE",
            onupdate="CASCADE",
            name="event_credit_loan_fkey",
        ),
        PrimaryKeyConstraint("id", name="event_credit_pkey"),
        CheckConstraint(
            f"(installment_number IS NOT NULL) = ({_in('event_type', CREDIT_TYPES_WITH_INSTALLMENT)})",
            name="event_credit_installment_by_type_check",
        ),
        CheckConstraint(
            f"(prepayment_mode IS NOT NULL) = ({_in('event_type', CREDIT_TYPES_WITH_PREPAYMENT_MODE)})",
            name="event_credit_prepayment_mode_by_type_check",
        ),
        Index(
            "event_credit_simulation_player_idx",
            "simulation_id",
            "player_id",
            "event_date",
        ),
    )

    id: Mapped[int] = _identity_key(BigInteger)
    simulation_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    player_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    loan_id: Mapped[uuid.UUID] = mapped_column(Uuid, nullable=False)
    event_type: Mapped[str] = mapped_column(
        _native_enum(CreditEventType, "credit_event_type"), nullable=False
    )
    amount: Mapped[decimal.Decimal] = mapped_column(Numeric(20, 6), nullable=False)
    # Número da parcela, nos eventos de parcela
    installment_number: Mapped[int | None] = mapped_column(Integer)
    # Só na amortização
    prepayment_mode: Mapped[str | None] = mapped_column(
        _native_enum(PrepaymentMode, "credit_prepayment_mode")
    )
    event_date: Mapped[datetime.date] = mapped_column(Date, nullable=False)


class GovernmentEvent(Base):
    """Fonte da verdade da expansão Governo & Política: o estado político é o replay desta tabela."""

    __tablename__ = "event_government"
    __table_args__ = (
        ForeignKeyConstraint(
            ["simulation_id"],
            ["simulations.id"],
            ondelete="CASCADE",
            onupdate="CASCADE",
            name="event_government_simulation_id_fkey",
        ),
        PrimaryKeyConstraint("id", name="event_government_pkey"),
        Index("event_government_simulation_id_idx", "simulation_id", "id"),
    )

    id: Mapped[int] = _identity_key(BigInteger)
    simulation_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    event_type: Mapped[str] = mapped_column(
        _native_enum(GovernmentEventType, "government_event_type"), nullable=False
    )
    # Os dados do evento; o formato de cada tipo mora no DTO de `GovernmentEventDTO`
    payload: Mapped[dict] = mapped_column(JSONB, nullable=False)
    event_date: Mapped[datetime.date] = mapped_column(Date, nullable=False)


class StrategyLog(Base):
    __tablename__ = "strategy_logs"
    __table_args__ = (
        ForeignKeyConstraint(
            ["simulation_id"],
            ["simulations.id"],
            ondelete="CASCADE",
            onupdate="CASCADE",
            name="strategy_logs_simulation_id_fkey",
        ),
        ForeignKeyConstraint(
            ["simulation_id", "player_id"],
            ["players.simulation_id", "players.id"],
            ondelete="CASCADE",
            onupdate="CASCADE",
            name="strategy_logs_player_fkey",
        ),
        ForeignKeyConstraint(
            ["simulation_id", "fund_id"],
            ["funds.simulation_id", "funds.id"],
            ondelete="CASCADE",
            onupdate="CASCADE",
            name="strategy_logs_fund_fkey",
        ),
        ForeignKeyConstraint(
            ["simulation_id", "asset_uuid"],
            ["fixed_income_assets.simulation_id", "fixed_income_assets.asset_uuid"],
            ondelete="CASCADE",
            onupdate="CASCADE",
            name="strategy_logs_asset_fkey",
        ),
        ForeignKeyConstraint(
            ["simulation_id", "loan_id"],
            ["loans.simulation_id", "loans.id"],
            ondelete="CASCADE",
            onupdate="CASCADE",
            name="strategy_logs_loan_fkey",
        ),
        ForeignKeyConstraint(
            ["stock_id"],
            ["stocks.id"],
            onupdate="CASCADE",
            name="strategy_logs_stock_id_fkey",
        ),
        PrimaryKeyConstraint("id", name="strategy_logs_pkey"),
        CheckConstraint("quantity >= 0", name="strategy_logs_quantity_check"),
        # Ação e estado são da linha de ordem; os alvos da ordem seguem a ação
        CheckConstraint(
            f"(action IS NOT NULL) = (kind = '{StrategyLogKind.ORDER.value}')",
            name="strategy_logs_action_by_kind_check",
        ),
        CheckConstraint(
            f"(status IS NOT NULL) = (kind = '{StrategyLogKind.ORDER.value}')",
            name="strategy_logs_status_by_kind_check",
        ),
        CheckConstraint(
            f"kind = '{StrategyLogKind.ORDER.value}' OR (stock_id IS NULL AND asset_uuid IS NULL AND loan_id IS NULL AND price IS NULL AND order_type IS NULL AND order_id IS NULL)",
            name="strategy_logs_order_columns_by_kind_check",
        ),
        CheckConstraint(
            f"(stock_id IS NULL OR {_filled_in('action', STRATEGY_ACTIONS_ON_STOCK)})"
            f" AND (asset_uuid IS NULL OR {_filled_in('action', STRATEGY_ACTIONS_ON_FIXED_INCOME)})"
            f" AND (loan_id IS NULL OR {_filled_in('action', STRATEGY_ACTIONS_ON_LOAN)})",
            name="strategy_logs_target_by_action_check",
        ),
        # Os parâmetros acompanham os tipos que mexem na estratégia; a ordem de crédito pode levá-los
        CheckConstraint(
            f"(kind = '{StrategyLogKind.ORDER.value}' AND (params IS NULL OR {_filled_in('action', STRATEGY_ACTIONS_ON_LOAN)}))"
            f" OR (kind <> '{StrategyLogKind.ORDER.value}' AND (params IS NOT NULL) = ({_in('kind', STRATEGY_KINDS_WITH_PARAMS)}))",
            name="strategy_logs_params_by_kind_check",
        ),
        CheckConstraint(
            f"(strategy_key IS NOT NULL) = (NOT {_in('kind', STRATEGY_KINDS_WITHOUT_KEY)})",
            name="strategy_logs_key_by_kind_check",
        ),
        CheckConstraint(
            f"kind <> '{StrategyLogKind.ERROR.value}' OR (reason IS NOT NULL AND detail IS NOT NULL)",
            name="strategy_logs_error_by_kind_check",
        ),
        # A quantidade sai dos tipos que a levam; o cancelamento a leva quando achou a ordem
        CheckConstraint(
            f"(quantity IS NULL OR {_in('kind', STRATEGY_KINDS_WITH_QUANTITY)}"
            f" OR (kind = '{StrategyLogKind.ORDER.value}' AND {_in('action', STRATEGY_ACTIONS_WITH_QUANTITY | {StrategyAction.CANCEL})}))"
            f" AND (quantity IS NOT NULL OR NOT ({_in('kind', STRATEGY_KINDS_WITH_QUANTITY)}"
            f" OR (kind = '{StrategyLogKind.ORDER.value}' AND {_in('action', STRATEGY_ACTIONS_WITH_QUANTITY)})))",
            name="strategy_logs_quantity_by_kind_check",
        ),
        # Sem parâmetros o vazio é o NULL do banco
        CheckConstraint(
            "jsonb_typeof(params) <> 'null'",
            name="strategy_logs_params_not_json_null_check",
        ),
        Index("strategy_logs_player_idx", "simulation_id", "player_id", "event_date"),
        # A ordem vive no book em memória e tem uma linha só no registro, que ela
        # acha pelo próprio id quando sai do book
        Index("strategy_logs_order_key", "simulation_id", "order_id", unique=True),
    )

    id: Mapped[int] = _identity_key(BigInteger)
    simulation_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    # Quem agiu: o jogador, ou o gestor da gestora nas linhas dela
    player_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    # A gestora dona da linha; ausente, a linha é da conta pessoal do jogador
    fund_id: Mapped[int | None] = mapped_column(BigInteger)
    event_date: Mapped[datetime.date] = mapped_column(Date, nullable=False)
    kind: Mapped[str] = mapped_column(
        _native_enum(StrategyLogKind, "strategy_log_kind"), nullable=False
    )
    strategy_key: Mapped[str | None] = mapped_column(
        _native_enum(StrategyKey, "strategy_key")
    )
    # Sem parâmetros a coluna guarda NULL do banco, que é o que o CHECK por tipo lê
    params: Mapped[dict | None] = mapped_column(JSONB(none_as_null=True))
    action: Mapped[str | None] = mapped_column(
        _native_enum(StrategyAction, "strategy_action")
    )
    # O ativo da ordem; vazio na linha recusada por citar um código que não é ativo
    stock_id: Mapped[int | None] = mapped_column(Integer)
    # O título de renda fixa das aplicações e resgates
    asset_uuid: Mapped[uuid.UUID | None] = mapped_column(Uuid)
    # O empréstimo das operações de crédito
    loan_id: Mapped[uuid.UUID | None] = mapped_column(Uuid)
    quantity: Mapped[decimal.Decimal | None] = mapped_column(Numeric(20, 8))
    price: Mapped[decimal.Decimal | None] = mapped_column(Numeric(20, 6))
    order_type: Mapped[str | None] = mapped_column(
        _native_enum(OrderType, "order_type")
    )
    order_id: Mapped[str | None] = mapped_column(Uuid(as_uuid=False))
    reason: Mapped[str | None] = mapped_column(Text)
    # Só a linha de ordem muda depois de gravada
    status: Mapped[str | None] = mapped_column(
        _native_enum(StrategyOrderStatus, "strategy_order_status")
    )
    detail: Mapped[str | None] = mapped_column(Text)


class CandleChallengeStats(Base):
    """Os acertos do jogador no desafio da vela do lobby e a maior sequência dele."""

    __tablename__ = "candle_challenge_stats"
    __table_args__ = (
        ForeignKeyConstraint(
            ["user_id"],
            ["users.id"],
            ondelete="CASCADE",
            onupdate="CASCADE",
            name="candle_challenge_stats_user_id_fkey",
        ),
        PrimaryKeyConstraint("user_id", name="candle_challenge_stats_pkey"),
    )

    user_id: Mapped[int] = mapped_column(Integer, primary_key=True)
    # Total de acertos, somando todas as rodadas
    hits: Mapped[int] = mapped_column(Integer, nullable=False, server_default=text("0"))
    # A maior sequência de acertos seguidos numa rodada e o dia em que ela saiu
    best_streak: Mapped[int] = mapped_column(
        Integer, nullable=False, server_default=text("0")
    )
    best_streak_on: Mapped[datetime.date | None] = mapped_column(Date)


# Cada tipo de ativo tem a coluna do snapshot com o valor que o jogador possui nele
SNAPSHOT_EQUITY_COLUMNS = {
    asset_class: f"equity_{asset_class.value.lower()}" for asset_class in AssetClass
}
_SNAPSHOT_EQUITY_PARTS = " + ".join(SNAPSHOT_EQUITY_COLUMNS.values())
# O termo de ações do patrimônio: o que possui, a venda a descoberto (negativa), a
# garantia, as opções e futuros e a garantia deles, menos o empréstimo da margem
_SNAPSHOT_EQUITY_TOTAL = (
    f"{_SNAPSHOT_EQUITY_PARTS} + short_value + collateral_cash - margin_loan"
    " + derivative_value + derivative_guarantee"
)
# O patrimônio é a soma inteira das parcelas: o Postgres não deixa uma coluna gerada citar outra
_SNAPSHOT_NETWORTH_TOTAL = (
    f"total_cash + {_SNAPSHOT_EQUITY_TOTAL} + total_fixed + total_locked - total_debt"
)


class MonteCarloRuns(Base):
    """
    Uma rodada concluída de muitos futuros: a configuração e o resultado consolidado
    por participante (`summary`). O resultado de cada futuro não é guardado.
    """

    __tablename__ = "monte_carlo_runs"
    __table_args__ = (PrimaryKeyConstraint("id", name="monte_carlo_runs_pkey"),)

    id: Mapped[int] = _identity_key(BigInteger)
    name: Mapped[str] = mapped_column(Text, nullable=False)
    created_at: Mapped[datetime.datetime] = mapped_column(
        DateTime(True), nullable=False
    )
    years: Mapped[int] = mapped_column(Integer, nullable=False)
    # `PriceImpactMode` da partida de cada futuro
    price_impact: Mapped[str] = mapped_column(Text, nullable=False)
    starting_cash: Mapped[decimal.Decimal] = mapped_column(
        Numeric(18, 2), nullable=False
    )
    monthly_contribution: Mapped[decimal.Decimal] = mapped_column(
        Numeric(18, 2), nullable=False
    )
    # Primeira semente e quantos futuros: as sementes são `seed_start` até `seed_start + future_count - 1`
    seed_start: Mapped[int] = mapped_column(BigInteger, nullable=False)
    future_count: Mapped[int] = mapped_column(Integer, nullable=False)
    # `MonteCarloParticipantDTO` de cada participante, sem o 100% CDI
    participants: Mapped[list] = mapped_column(JSONB, nullable=False)
    # `MonteCarloParticipantSummaryDTO` de cada participante e do 100% CDI
    summary: Mapped[list] = mapped_column(JSONB, nullable=False)


class SimulationResults(Base):
    """
    A classificação da partida no último dia gravado (`as_of`): uma linha por partida,
    escrita no pregão junto dos snapshots do dia. A lista de salvas e a rota de uma
    partida leem daqui o líder, a colocação de cada jogador e se a partida terminou.
    """

    __tablename__ = "simulation_results"
    __table_args__ = (
        ForeignKeyConstraint(
            ["simulation_id"],
            ["simulations.id"],
            ondelete="CASCADE",
            onupdate="CASCADE",
            name="simulation_results_simulation_id_fkey",
        ),
        PrimaryKeyConstraint("simulation_id", name="simulation_results_pkey"),
    )

    simulation_id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    # O último dia gravado que a classificação cobre; nulo numa partida sem dia gravado
    as_of: Mapped[datetime.date | None] = mapped_column(Date)
    leader_reached_goal: Mapped[bool] = mapped_column(Boolean, nullable=False)
    players_count: Mapped[int] = mapped_column(Integer, nullable=False)
    # Apelido do líder; em equipes, o nome da equipe líder
    leader_name: Mapped[str | None] = mapped_column(Text)
    # Colocação de cada jogador por apelido (a da equipe dele, em equipes)
    positions: Mapped[dict[str, int]] = mapped_column(JSONB, nullable=False)
    last_standing: Mapped[bool] = mapped_column(Boolean, nullable=False)


class Snapshots(Base):
    __tablename__ = "snapshots"
    __table_args__ = (
        ForeignKeyConstraint(
            ["simulation_id"],
            ["simulations.id"],
            ondelete="CASCADE",
            onupdate="CASCADE",
            name="snapshots_simulation_id_fkey",
        ),
        ForeignKeyConstraint(
            ["simulation_id", "player_id"],
            ["players.simulation_id", "players.id"],
            ondelete="CASCADE",
            onupdate="CASCADE",
            name="snapshots_player_fkey",
        ),
        PrimaryKeyConstraint(
            "simulation_id", "player_id", "snapshot_date", name="snapshots_pkey"
        ),
    )

    simulation_id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    player_id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    snapshot_date: Mapped[datetime.date] = mapped_column(Date, primary_key=True)
    total_fixed: Mapped[decimal.Decimal] = mapped_column(Numeric(20, 6), nullable=False)
    total_cash: Mapped[decimal.Decimal] = mapped_column(Numeric(20, 6), nullable=False)
    total_contribution: Mapped[decimal.Decimal] = mapped_column(
        Numeric(20, 6), nullable=False
    )
    # O patrimônio já desconta a dívida; ela fica à parte para o histórico e a nota de risco
    total_debt: Mapped[decimal.Decimal] = mapped_column(Numeric(20, 6), nullable=False)
    # O saldo das contas travadas (o FGTS); já está somado no patrimônio
    total_locked: Mapped[decimal.Decimal] = mapped_column(
        Numeric(20, 6), nullable=False, server_default=text("0")
    )
    # O que o jogador possui de renda variável, por tipo de ativo
    equity_stock: Mapped[decimal.Decimal] = mapped_column(
        Numeric(20, 6), nullable=False, server_default=text("0")
    )
    equity_fii: Mapped[decimal.Decimal] = mapped_column(
        Numeric(20, 6), nullable=False, server_default=text("0")
    )
    equity_etf: Mapped[decimal.Decimal] = mapped_column(
        Numeric(20, 6), nullable=False, server_default=text("0")
    )
    equity_bdr: Mapped[decimal.Decimal] = mapped_column(
        Numeric(20, 6), nullable=False, server_default=text("0")
    )
    equity_crypto: Mapped[decimal.Decimal] = mapped_column(
        Numeric(20, 6), nullable=False, server_default=text("0")
    )
    equity_fund: Mapped[decimal.Decimal] = mapped_column(
        Numeric(20, 6), nullable=False, server_default=text("0")
    )
    equity_bank: Mapped[decimal.Decimal] = mapped_column(
        Numeric(20, 6), nullable=False, server_default=text("0")
    )
    equity_company: Mapped[decimal.Decimal] = mapped_column(
        Numeric(20, 6), nullable=False, server_default=text("0")
    )
    # O valor das posições vendidas a descoberto, negativo
    short_value: Mapped[decimal.Decimal] = mapped_column(
        Numeric(20, 6), nullable=False, server_default=text("0")
    )
    # A garantia em caixa da margem, que soma no patrimônio
    collateral_cash: Mapped[decimal.Decimal] = mapped_column(
        Numeric(20, 6), nullable=False, server_default=text("0")
    )
    # O empréstimo da margem, que subtrai do patrimônio
    margin_loan: Mapped[decimal.Decimal] = mapped_column(
        Numeric(20, 6), nullable=False, server_default=text("0")
    )
    # As opções compradas menos as vendidas, ao preço do dia, e o futuro sem acerto
    derivative_value: Mapped[decimal.Decimal] = mapped_column(
        Numeric(20, 6), nullable=False, server_default=text("0")
    )
    # A garantia em caixa das opções vendidas e dos contratos futuros
    derivative_guarantee: Mapped[decimal.Decimal] = mapped_column(
        Numeric(20, 6), nullable=False, server_default=text("0")
    )
    # Os totais são do banco: a soma das parcelas acima
    total_equity: Mapped[decimal.Decimal] = mapped_column(
        Numeric(20, 6), Computed(_SNAPSHOT_EQUITY_TOTAL, persisted=True), nullable=False
    )
    total_networth: Mapped[decimal.Decimal] = mapped_column(
        Numeric(20, 6),
        Computed(_SNAPSHOT_NETWORTH_TOTAL, persisted=True),
        nullable=False,
    )

    @property
    def equity_by_class(self) -> dict[AssetClass, decimal.Decimal]:
        """A renda variável por tipo de ativo, só dos tipos com valor positivo."""
        by_class = {
            asset_class: getattr(self, column)
            for asset_class, column in SNAPSHOT_EQUITY_COLUMNS.items()
        }
        return {
            asset_class: value for asset_class, value in by_class.items() if value > 0
        }

    simulation: Mapped["Simulations"] = relationship(
        "Simulations", back_populates="snapshots"
    )


class PlayerDailyStats(Base):
    """
    O estado da nota do jogador no fim de cada dia, gravado junto do snapshot: o
    acumulado dos retornos, da cota, das somas da volatilidade e dos meses até o dia.
    As telas de Estatísticas leem daqui o que o desempenho do jogador vale naquele dia.
    """

    __tablename__ = "player_daily_stats"
    __table_args__ = (
        ForeignKeyConstraint(
            ["simulation_id", "player_id", "day"],
            [
                "snapshots.simulation_id",
                "snapshots.player_id",
                "snapshots.snapshot_date",
            ],
            ondelete="CASCADE",
            onupdate="CASCADE",
            name="player_daily_stats_snapshot_fkey",
        ),
        PrimaryKeyConstraint(
            "simulation_id", "player_id", "day", name="player_daily_stats_pkey"
        ),
    )

    simulation_id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    player_id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    day: Mapped[datetime.date] = mapped_column(Date, primary_key=True)
    # Snapshots vistos depois do primeiro e quantos deles renderam (a véspera tinha patrimônio)
    periods: Mapped[int] = mapped_column(Integer, nullable=False)
    returns: Mapped[int] = mapped_column(Integer, nullable=False)
    # A cota que só os rendimentos movem, o pico dela e a maior queda desde o pico
    quota: Mapped[decimal.Decimal] = mapped_column(Numeric, nullable=False)
    peak: Mapped[decimal.Decimal] = mapped_column(Numeric, nullable=False)
    max_drawdown: Mapped[decimal.Decimal] = mapped_column(Numeric, nullable=False)
    # A sequência de pregões abaixo do pico em curso e a maior já vista
    underwater: Mapped[int] = mapped_column(Integer, nullable=False)
    longest_underwater: Mapped[int] = mapped_column(Integer, nullable=False)
    # As somas dos retornos logarítmicos, dos quadrados, do excesso sobre o CDI e da queda abaixo dele
    log_sum: Mapped[decimal.Decimal] = mapped_column(Numeric, nullable=False)
    log_squares: Mapped[decimal.Decimal] = mapped_column(Numeric, nullable=False)
    excess_sum: Mapped[decimal.Decimal] = mapped_column(Numeric, nullable=False)
    downside_sum: Mapped[decimal.Decimal] = mapped_column(Numeric, nullable=False)
    # O mês civil em curso (o primeiro dia dele) e o composto do jogador e do CDI nele
    month: Mapped[datetime.date | None] = mapped_column(Date)
    month_value: Mapped[decimal.Decimal] = mapped_column(Numeric, nullable=False)
    month_cdi: Mapped[decimal.Decimal] = mapped_column(Numeric, nullable=False)
    # Os meses já fechados: o pior, quantos, quantos acima do CDI e quantos positivos
    worst_month: Mapped[decimal.Decimal | None] = mapped_column(Numeric)
    months: Mapped[int] = mapped_column(Integer, nullable=False)
    months_above_cdi: Mapped[int] = mapped_column(Integer, nullable=False)
    positive_months: Mapped[int] = mapped_column(Integer, nullable=False)
    # O CDI composto desde o primeiro dia e o Ibovespa na base e no dia (nulos sem dado do índice)
    cdi_growth: Mapped[decimal.Decimal] = mapped_column(Numeric, nullable=False)
    ibov_base: Mapped[decimal.Decimal | None] = mapped_column(Numeric)
    ibov_level: Mapped[decimal.Decimal | None] = mapped_column(Numeric)
    # Os valores do próprio dia; nulos no primeiro dia e no dia sem rendimento
    log_return: Mapped[decimal.Decimal | None] = mapped_column(Numeric)
    drawdown: Mapped[decimal.Decimal | None] = mapped_column(Numeric)
    # A nota total do dia; nula antes da amostra mínima de retornos
    score: Mapped[decimal.Decimal | None] = mapped_column(Numeric)


class Achievements(Base):
    __tablename__ = "achievements"
    __table_args__ = (
        ForeignKeyConstraint(
            ["simulation_id"],
            ["simulations.id"],
            ondelete="SET NULL",
            onupdate="CASCADE",
            name="achievements_simulation_id_fkey",
        ),
        ForeignKeyConstraint(
            ["user_id"],
            ["users.id"],
            ondelete="CASCADE",
            onupdate="CASCADE",
            name="achievements_user_id_fkey",
        ),
        PrimaryKeyConstraint("user_id", "code", name="achievements_pkey"),
    )

    user_id: Mapped[int] = mapped_column(Integer, primary_key=True)
    # Código estável do catálogo; o texto e o ícone vivem no código
    code: Mapped[str] = mapped_column(
        _native_enum(AchievementCode, "achievement_code"), primary_key=True
    )
    # Nulo quando a conquista saiu no lobby ou quando a partida em que saiu foi excluída: a conquista é do jogador
    simulation_id: Mapped[int | None] = mapped_column(BigInteger)
    # O nome da partida no dia em que a conquista saiu; nulo no lobby. Com a partida excluída, é o que resta dela
    simulation_name: Mapped[str | None] = mapped_column(Text)
    unlocked_at: Mapped[datetime.datetime] = mapped_column(
        DateTime(True), nullable=False
    )
    # Dia da partida em que saiu
    game_date: Mapped[datetime.date] = mapped_column(Date, nullable=False)
    # Nulo até o jogador abrir a tela de conquistas
    seen_at: Mapped[datetime.datetime | None] = mapped_column(DateTime(True))


class AchievementProgress(Base):
    """O melhor valor já alcançado numa conquista com meta, em qualquer partida."""

    __tablename__ = "achievement_progress"
    __table_args__ = (
        ForeignKeyConstraint(
            ["user_id"],
            ["users.id"],
            ondelete="CASCADE",
            onupdate="CASCADE",
            name="achievement_progress_user_id_fkey",
        ),
        PrimaryKeyConstraint("user_id", "code", name="achievement_progress_pkey"),
    )

    user_id: Mapped[int] = mapped_column(Integer, primary_key=True)
    code: Mapped[str] = mapped_column(
        _native_enum(AchievementCode, "achievement_code"), primary_key=True
    )
    best: Mapped[decimal.Decimal] = mapped_column(Numeric(30, 6), nullable=False)


class Summaries(Base):
    """A retrospectiva do ano de cada jogador, criada pelo motor na virada do ano."""

    __tablename__ = "summaries"
    __table_args__ = (
        ForeignKeyConstraint(
            ["simulation_id"],
            ["simulations.id"],
            ondelete="CASCADE",
            onupdate="CASCADE",
            name="summaries_simulation_id_fkey",
        ),
        ForeignKeyConstraint(
            ["simulation_id", "player_id"],
            ["players.simulation_id", "players.id"],
            ondelete="CASCADE",
            onupdate="CASCADE",
            name="summaries_player_fkey",
        ),
        PrimaryKeyConstraint("id", name="summaries_pkey"),
        Index("summaries_simulation_player_idx", "simulation_id", "player_id"),
    )

    id: Mapped[int] = _identity_key(BigInteger)
    simulation_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    player_id: Mapped[int | None] = mapped_column(BigInteger)
    game_date: Mapped[datetime.date] = mapped_column(Date, nullable=False)
    kind: Mapped[str] = mapped_column(
        _native_enum(SummaryKind, "summary_kind"),
        nullable=False,
    )
    # O formato do conteúdo mora em `YearReviewDTO`
    content: Mapped[dict] = mapped_column(JSONB, nullable=False)


class ChartDrawings(Base):
    """Os desenhos do jogador num gráfico de ativo, por partida; apagar a partida apaga os desenhos."""

    __tablename__ = "chart_drawings"
    __table_args__ = (
        ForeignKeyConstraint(
            ["simulation_id"],
            ["simulations.id"],
            ondelete="CASCADE",
            onupdate="CASCADE",
            name="chart_drawings_simulation_id_fkey",
        ),
        ForeignKeyConstraint(
            ["simulation_id", "player_id"],
            ["players.simulation_id", "players.id"],
            ondelete="CASCADE",
            onupdate="CASCADE",
            name="chart_drawings_player_fkey",
        ),
        ForeignKeyConstraint(
            ["stock_id"],
            ["stocks.id"],
            onupdate="CASCADE",
            name="chart_drawings_stock_id_fkey",
        ),
        PrimaryKeyConstraint("id", name="chart_drawings_pkey"),
        Index(
            "chart_drawings_player_stock_idx", "simulation_id", "player_id", "stock_id"
        ),
    )

    id: Mapped[int] = _identity_key(BigInteger)
    simulation_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    player_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    stock_id: Mapped[int] = mapped_column(Integer, nullable=False)
    kind: Mapped[str] = mapped_column(
        _native_enum(DrawingKind, "drawing_kind"), nullable=False
    )
    # Cada ponto guarda a data do pregão e o preço; o formato mora em `DrawingPointDTO`
    points: Mapped[list] = mapped_column(JSONB, nullable=False)
    # Só o desenho de texto tem o que escrever
    text: Mapped[str | None] = mapped_column(Text)


class News(Base):
    """As manchetes do jornal da partida, da sala inteira; o histórico é salvo com a partida."""

    __tablename__ = "news"
    __table_args__ = (
        ForeignKeyConstraint(
            ["simulation_id"],
            ["simulations.id"],
            ondelete="CASCADE",
            onupdate="CASCADE",
            name="news_simulation_id_fkey",
        ),
        PrimaryKeyConstraint("id", name="news_pkey"),
        Index("news_simulation_date_idx", "simulation_id", "news_date"),
    )

    id: Mapped[int] = _identity_key(BigInteger)
    simulation_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    news_date: Mapped[datetime.date] = mapped_column(Date, nullable=False)
    news_type: Mapped[str] = mapped_column(
        _native_enum(NewsType, "news_type"), nullable=False
    )
    headline: Mapped[str] = mapped_column(Text, nullable=False)
    dek: Mapped[str | None] = mapped_column(Text)
    # As siglas dos partidos que a manchete cita, na ordem do texto
    party_abbrs: Mapped[list[str]] = mapped_column(ARRAY(Text), nullable=False)
    # Variação do dia do ativo da manchete, em pontos percentuais com sinal; vazia nas demais
    change_pct: Mapped[decimal.Decimal | None] = mapped_column(Numeric(8, 2))


class NewsStocks(Base):
    """Os ativos de que a manchete fala, para o filtro "só minha carteira" e as marcas do gráfico; sai com a manchete."""

    __tablename__ = "news_stocks"
    __table_args__ = (
        ForeignKeyConstraint(
            ["news_id"],
            ["news.id"],
            ondelete="CASCADE",
            onupdate="CASCADE",
            name="news_stocks_news_id_fkey",
        ),
        ForeignKeyConstraint(
            ["stock_id"],
            ["stocks.id"],
            ondelete="CASCADE",
            onupdate="CASCADE",
            name="news_stocks_stock_id_fkey",
        ),
        PrimaryKeyConstraint("news_id", "stock_id", name="news_stocks_pkey"),
        Index("news_stocks_stock_idx", "stock_id"),
    )

    news_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    stock_id: Mapped[int] = mapped_column(Integer, nullable=False)


class HouseRecommendations(Base):
    """As recomendações do relatório mensal da casa do Corretor, da sala inteira; o relatório fica como saiu e o desfecho é salvo com a partida."""

    __tablename__ = "house_recommendations"
    __table_args__ = (
        ForeignKeyConstraint(
            ["simulation_id"],
            ["simulations.id"],
            ondelete="CASCADE",
            onupdate="CASCADE",
            name="house_recommendations_simulation_id_fkey",
        ),
        ForeignKeyConstraint(
            ["stock_id"],
            ["stocks.id"],
            onupdate="CASCADE",
            name="house_recommendations_stock_id_fkey",
        ),
        PrimaryKeyConstraint("id", name="house_recommendations_pkey"),
        CheckConstraint(
            "price > 0 AND target > 0", name="house_recommendations_prices_check"
        ),
        # O desfecho vem inteiro ou não vem
        CheckConstraint(
            "num_nonnulls(result, result_price, resolved_on) IN (0, 3)",
            name="house_recommendations_resolution_check",
        ),
        Index(
            "house_recommendations_simulation_month_idx",
            "simulation_id",
            "report_month",
        ),
    )

    id: Mapped[int] = _identity_key(BigInteger)
    simulation_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    # O dia 1 do mês do relatório
    report_month: Mapped[datetime.date] = mapped_column(Date, nullable=False)
    issued_on: Mapped[datetime.date] = mapped_column(Date, nullable=False)
    stock_id: Mapped[int] = mapped_column(Integer, nullable=False)
    side: Mapped[str] = mapped_column(
        _native_enum(OrderAction, "order_action"), nullable=False
    )
    # O preço do dia do relatório e o alvo
    price: Mapped[decimal.Decimal] = mapped_column(Numeric(20, 6), nullable=False)
    target: Mapped[decimal.Decimal] = mapped_column(Numeric(20, 6), nullable=False)
    deadline: Mapped[datetime.date] = mapped_column(Date, nullable=False)
    # Nulo enquanto a recomendação está em aberto
    result: Mapped[str | None] = mapped_column(
        _native_enum(HouseResult, "house_result")
    )
    # O preço que o placar mostra (o que o alvo alcançou ou o fechamento do prazo) e o dia do desfecho
    result_price: Mapped[decimal.Decimal | None] = mapped_column(Numeric(20, 6))
    resolved_on: Mapped[datetime.date | None] = mapped_column(Date)


class StockPriceHistory(Base):
    __tablename__ = "stock_price_history"
    __table_args__ = (
        ForeignKeyConstraint(
            ["stock_id"],
            ["stocks.id"],
            ondelete="CASCADE",
            onupdate="CASCADE",
            name="stock_price_history_stock_id_fkey",
        ),
        ForeignKeyConstraint(
            ["simulation_id"],
            ["simulations.id"],
            ondelete="CASCADE",
            onupdate="CASCADE",
            name="stock_price_history_simulation_id_fkey",
        ),
        # Uma linha por (ativo, dia) na série comum (partida vazia) e uma por partida
        UniqueConstraint(
            "stock_id",
            "price_date",
            "simulation_id",
            name="stock_price_history_key",
            postgresql_nulls_not_distinct=True,
        ),
        # As cópias são poucas: o índice parcial deixa a cascata do apagar da partida direto nelas
        Index(
            "stock_price_history_simulation_id_idx",
            "simulation_id",
            postgresql_where=text("simulation_id IS NOT NULL"),
        ),
    )
    # A chave é a UQ do banco; o ORM identifica a linha pelas mesmas colunas
    __mapper_args__ = {  # noqa: RUF012
        "primary_key": ["stock_id", "price_date", "simulation_id"]
    }

    stock_id: Mapped[int] = mapped_column(Integer)
    price_date: Mapped[datetime.date] = mapped_column(Date)
    open: Mapped[float] = mapped_column(Double(53), nullable=False)
    high: Mapped[float] = mapped_column(Double(53), nullable=False)
    low: Mapped[float] = mapped_column(Double(53), nullable=False)
    close: Mapped[float] = mapped_column(Double(53), nullable=False)
    volume: Mapped[int] = mapped_column(BigInteger, nullable=False)
    origin: Mapped[str] = mapped_column(
        _native_enum(DataOrigin, "data_origin"),
        nullable=False,
        server_default=text("'REAL'"),
    )
    # Dia em que a fonte errou o preço e o fechamento é a interpolação dos vizinhos
    price_corrected: Mapped[bool] = mapped_column(
        Boolean, nullable=False, server_default=text("false")
    )
    # Vazio é a série comum; preenchido é a cópia congelada daquela partida
    simulation_id: Mapped[int | None] = mapped_column(BigInteger)

    stock: Mapped["Stock"] = relationship("Stock", back_populates="stock_price_history")


class StockCorporateEvent(Base):
    """Desdobramento ou dividendo de um ativo, no formato de `StockPriceHistory`."""

    __tablename__ = "stock_corporate_events"
    __table_args__ = (
        ForeignKeyConstraint(
            ["stock_id"],
            ["stocks.id"],
            ondelete="CASCADE",
            onupdate="CASCADE",
            name="stock_corporate_events_stock_id_fkey",
        ),
        ForeignKeyConstraint(
            ["simulation_id"],
            ["simulations.id"],
            ondelete="CASCADE",
            onupdate="CASCADE",
            name="stock_corporate_events_simulation_id_fkey",
        ),
        # Uma linha por (ativo, dia, tipo) na série comum (partida vazia) e uma por partida
        UniqueConstraint(
            "stock_id",
            "ex_date",
            "kind",
            "simulation_id",
            name="stock_corporate_events_key",
            postgresql_nulls_not_distinct=True,
        ),
        # As cópias são poucas: o índice parcial deixa a cascata do apagar da partida direto nelas
        Index(
            "stock_corporate_events_simulation_id_idx",
            "simulation_id",
            postgresql_where=text("simulation_id IS NOT NULL"),
        ),
    )
    # A chave é a UQ do banco; o ORM identifica a linha pelas mesmas colunas
    __mapper_args__ = {  # noqa: RUF012
        "primary_key": ["stock_id", "ex_date", "kind", "simulation_id"]
    }

    stock_id: Mapped[int] = mapped_column(Integer)
    ex_date: Mapped[datetime.date] = mapped_column(Date)
    kind: Mapped[str] = mapped_column(
        _native_enum(CorporateEventKind, "corporate_event_kind")
    )
    # Razão do desdobramento (2 é 2:1; 0,1 é grupamento 10:1) ou dividendo por cota, bruto
    value: Mapped[decimal.Decimal] = mapped_column(Numeric(20, 8), nullable=False)
    origin: Mapped[str] = mapped_column(
        _native_enum(DataOrigin, "data_origin"),
        nullable=False,
        server_default=text("'REAL'"),
    )
    # Vazio é a série comum; preenchido é a cópia congelada daquela partida
    simulation_id: Mapped[int | None] = mapped_column(BigInteger)

    stock: Mapped["Stock"] = relationship(
        "Stock", back_populates="stock_corporate_event"
    )


class TickerProfile(Base):
    __tablename__ = "ticker_profiles"
    __table_args__ = (PrimaryKeyConstraint("ticker", name="ticker_profiles_pkey"),)

    ticker: Mapped[str] = mapped_column(Text, nullable=False)
    name: Mapped[str | None] = mapped_column(Text)
    quote_type: Mapped[str | None] = mapped_column(Text)
    sector: Mapped[str | None] = mapped_column(Text)
    industry: Mapped[str | None] = mapped_column(Text)
    # Ações em circulação que o yfinance informa; base do número de ações de uma estatal
    shares_outstanding: Mapped[int | None] = mapped_column(BigInteger)
    fetched_at: Mapped[datetime.datetime] = mapped_column(
        DateTime(True), nullable=False, server_default=text("now()")
    )


class Ventures(Base):
    """Uma entidade-jogador numa partida (a gestora ou o banco): subtipo do jogador (o `id` é o do jogador), com o capital dividido em cotas negociadas na bolsa e quem a comanda; o caixa e as posições moram na carteira dela."""

    __tablename__ = "ventures"
    __table_args__ = (
        ForeignKeyConstraint(
            ["simulation_id"],
            ["simulations.id"],
            ondelete="CASCADE",
            onupdate="CASCADE",
            name="ventures_simulation_id_fkey",
        ),
        # A cota é sempre da partida da entidade; apagar a partida leva a cota e a entidade
        ForeignKeyConstraint(
            ["simulation_id", "stock_id"],
            ["stocks.simulation_id", "stocks.id"],
            onupdate="CASCADE",
            name="ventures_stock_fkey",
        ),
        ForeignKeyConstraint(
            ["simulation_id", "id"],
            ["players.simulation_id", "players.id"],
            ondelete="CASCADE",
            onupdate="CASCADE",
            name="ventures_player_fkey",
        ),
        ForeignKeyConstraint(
            ["id", "kind"],
            ["players.id", "players.kind"],
            ondelete="CASCADE",
            onupdate="CASCADE",
            name="ventures_player_kind_fkey",
        ),
        ForeignKeyConstraint(
            ["simulation_id", "founder_player_id"],
            ["players.simulation_id", "players.id"],
            ondelete="CASCADE",
            onupdate="CASCADE",
            name="ventures_founder_player_fkey",
        ),
        ForeignKeyConstraint(
            ["simulation_id", "manager_player_id"],
            ["players.simulation_id", "players.id"],
            ondelete="CASCADE",
            onupdate="CASCADE",
            name="ventures_manager_player_fkey",
        ),
        PrimaryKeyConstraint("id", name="ventures_pkey"),
        CheckConstraint(
            "quotas >= 0 AND maker_quotas >= 0", name="ventures_balances_check"
        ),
        # Os tipos de jogador que são entidade, cada um com a sua tabela de subtipo
        CheckConstraint(
            _in("kind", (PlayerKind.FUND, PlayerKind.BANK, PlayerKind.COMPANY)),
            name="ventures_kind_check",
        ),
        UniqueConstraint(
            "simulation_id", "stock_id", name="ventures_simulation_stock_key"
        ),
        # Alvo das chaves compostas do subtipo e das tabelas da entidade
        UniqueConstraint("simulation_id", "id", name="ventures_simulation_id_id_key"),
    )

    # O id do jogador da entidade
    id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    simulation_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    kind: Mapped[str] = mapped_column(
        Enum(*(kind.value for kind in PlayerKind), name="player_kind"), nullable=False
    )
    # A cota da entidade: o nome dela é o `name` dessa ação
    stock_id: Mapped[int] = mapped_column(Integer, nullable=False)
    founder_player_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    manager_player_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    # Dia em que o gestor de hoje assumiu a entidade
    manager_since: Mapped[datetime.date | None] = mapped_column(Date)
    # Cotas em circulação, com as do formador de mercado
    quotas: Mapped[decimal.Decimal] = mapped_column(
        Numeric(20, 8), nullable=False, server_default=text("0")
    )
    maker_quotas: Mapped[decimal.Decimal] = mapped_column(
        Numeric(20, 8), nullable=False, server_default=text("0")
    )
    # Caixa sintético do formador: fica só nesta linha, para auditoria
    maker_cash: Mapped[decimal.Decimal] = mapped_column(
        Numeric(20, 6), nullable=False, server_default=text("0")
    )
    # O pregão em que o patrimônio zerou e a entidade fechou; nulo enquanto ela opera
    broken_on: Mapped[datetime.date | None] = mapped_column(Date)


class Funds(Base):
    """O que é só da gestora, subtipo da entidade em `ventures`: taxas, marca d'água, rendimento, fusão e co-gestão."""

    __tablename__ = "funds"
    __table_args__ = (
        ForeignKeyConstraint(
            ["simulation_id", "id"],
            ["ventures.simulation_id", "ventures.id"],
            ondelete="CASCADE",
            onupdate="CASCADE",
            name="funds_venture_fkey",
        ),
        ForeignKeyConstraint(
            ["id", "kind"],
            ["players.id", "players.kind"],
            ondelete="CASCADE",
            onupdate="CASCADE",
            name="funds_player_kind_fkey",
        ),
        ForeignKeyConstraint(
            ["simulation_id", "leave_manager_player_id"],
            ["players.simulation_id", "players.id"],
            ondelete="CASCADE",
            onupdate="CASCADE",
            name="funds_leave_manager_player_fkey",
        ),
        ForeignKeyConstraint(
            ["simulation_id", "merged_into_fund_id"],
            ["funds.simulation_id", "funds.id"],
            onupdate="CASCADE",
            name="funds_merged_into_fund_fkey",
        ),
        PrimaryKeyConstraint("id", name="funds_pkey"),
        # Taxas e frações entre 0 e 1; o que anda em par é preenchido junto
        CheckConstraint(
            "management_fee BETWEEN 0 AND 1 AND performance_fee BETWEEN 0 AND 1"
            " AND distribution_rate BETWEEN 0 AND 1"
            " AND pending_management_fee BETWEEN 0 AND 1"
            " AND pending_performance_fee BETWEEN 0 AND 1"
            " AND pending_distribution_rate BETWEEN 0 AND 1"
            " AND leave_heir_share BETWEEN 0 AND 1",
            name="funds_rates_check",
        ),
        CheckConstraint(
            "management_fee_payable >= 0 AND performance_fee_payable >= 0",
            name="funds_balances_check",
        ),
        CheckConstraint(
            "(pending_from IS NULL) = (num_nonnulls(pending_management_fee,"
            " pending_performance_fee, pending_distribution_rate) = 0)",
            name="funds_pending_check",
        ),
        CheckConstraint(
            "(high_water_mark IS NULL) = (high_water_mark_on IS NULL)",
            name="funds_high_water_mark_check",
        ),
        CheckConstraint(
            "(leave_manager_player_id IS NULL) = (leave_heir_share IS NULL)",
            name="funds_leave_check",
        ),
        CheckConstraint(
            "(merged_into_fund_id IS NULL) = (merged_on IS NULL)"
            " AND merged_into_fund_id <> id",
            name="funds_merge_check",
        ),
        CheckConstraint(f"kind = '{PlayerKind.FUND.value}'", name="funds_kind_check"),
        # Alvo das chaves compostas das tabelas da gestora
        UniqueConstraint("simulation_id", "id", name="funds_simulation_id_id_key"),
    )

    # O id do jogador da gestora
    id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    simulation_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    # Sempre FUND: a chave composta com o jogador só aceita o id de um jogador desse tipo
    kind: Mapped[str] = mapped_column(
        Enum(*(kind.value for kind in PlayerKind), name="player_kind"),
        nullable=False,
        default=PlayerKind.FUND.value,
    )
    # Dia em que a oferta automática do modo aquisição hostil abriu; nulo sem ela
    takeover_offer_on: Mapped[datetime.date | None] = mapped_column(Date)
    management_fee: Mapped[decimal.Decimal] = mapped_column(
        Numeric(8, 6), nullable=False
    )
    performance_fee: Mapped[decimal.Decimal] = mapped_column(
        Numeric(8, 6), nullable=False
    )
    # Troca de taxa pedida: vale a partir de `pending_from`
    pending_management_fee: Mapped[decimal.Decimal | None] = mapped_column(
        Numeric(8, 6)
    )
    pending_performance_fee: Mapped[decimal.Decimal | None] = mapped_column(
        Numeric(8, 6)
    )
    pending_from: Mapped[datetime.date | None] = mapped_column(Date)
    # PL por cota que a performance precisa superar, corrigido pelo CDI desde `high_water_mark_on`
    high_water_mark: Mapped[decimal.Decimal | None] = mapped_column(Numeric(20, 6))
    high_water_mark_on: Mapped[datetime.date | None] = mapped_column(Date)
    last_performance_on: Mapped[datetime.date | None] = mapped_column(Date)
    # Parte do lucro realizado do mês que vira rendimento aos cotistas (0,95 é 95%); a troca
    # pedida vale a partir de `pending_from`, junto das taxas
    distribution_rate: Mapped[decimal.Decimal] = mapped_column(
        Numeric(8, 6), nullable=False, server_default=text("0.95")
    )
    pending_distribution_rate: Mapped[decimal.Decimal | None] = mapped_column(
        Numeric(8, 6)
    )
    # O gestor que passou a gestão ao herdeiro na posse da presidência e a parte que o herdeiro
    # tinha nas taxas antes de virar principal; nulos sem gestor em licença
    leave_manager_player_id: Mapped[int | None] = mapped_column(BigInteger)
    leave_heir_share: Mapped[decimal.Decimal | None] = mapped_column(Numeric(8, 6))
    # O tipo, que limita quanto do patrimônio pode ficar preso em operações alavancadas
    risk_type: Mapped[str] = mapped_column(
        _native_enum(FundRiskType, "fund_risk_type"),
        nullable=False,
        server_default=text("'CONSERVATIVE'"),
    )
    # O lucro realizado desde a última data-com, por origem: dividendos, juros e cupons da
    # renda fixa, ganho nas vendas, custo das operações alavancadas e taxas pagas
    month_dividends: Mapped[decimal.Decimal] = mapped_column(
        Numeric(20, 6), nullable=False, server_default=text("0")
    )
    month_interest: Mapped[decimal.Decimal] = mapped_column(
        Numeric(20, 6), nullable=False, server_default=text("0")
    )
    month_sales_gain: Mapped[decimal.Decimal] = mapped_column(
        Numeric(20, 6), nullable=False, server_default=text("0")
    )
    month_leverage_costs: Mapped[decimal.Decimal] = mapped_column(
        Numeric(20, 6), nullable=False, server_default=text("0")
    )
    month_fees: Mapped[decimal.Decimal] = mapped_column(
        Numeric(20, 6), nullable=False, server_default=text("0")
    )
    # A taxa que o caixa não cobriu, por tipo: dívida da gestora com o gestor, quitada pelo
    # próximo dinheiro que entra
    management_fee_payable: Mapped[decimal.Decimal] = mapped_column(
        Numeric(20, 6), nullable=False, server_default=text("0")
    )
    performance_fee_payable: Mapped[decimal.Decimal] = mapped_column(
        Numeric(20, 6), nullable=False, server_default=text("0")
    )
    # A gestora que incorporou esta e o dia da fusão; nulos enquanto ela existe por si
    merged_into_fund_id: Mapped[int | None] = mapped_column(BigInteger)
    merged_on: Mapped[datetime.date | None] = mapped_column(Date)


class FundDistributions(Base):
    """O rendimento de um mês da gestora: o que a data-com apurou e, depois, o que foi pago."""

    __tablename__ = "fund_distributions"
    __table_args__ = (
        ForeignKeyConstraint(
            ["fund_id"],
            ["funds.id"],
            ondelete="CASCADE",
            onupdate="CASCADE",
            name="fund_distributions_fund_id_fkey",
        ),
        PrimaryKeyConstraint("fund_id", "cum_date", name="fund_distributions_pkey"),
        CheckConstraint("rate BETWEEN 0 AND 1", name="fund_distributions_rate_check"),
    )

    fund_id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    # O último pregão do mês, em que o lucro realizado fecha
    cum_date: Mapped[datetime.date] = mapped_column(Date, primary_key=True)
    realized_profit: Mapped[decimal.Decimal] = mapped_column(
        Numeric(20, 6), nullable=False
    )
    # A parte distribuída em vigor na data-com
    rate: Mapped[decimal.Decimal] = mapped_column(Numeric(8, 6), nullable=False)
    # Todas as cotas em circulação, as do formador inclusive, que dividem o rendimento e o valor por cota apurado
    quotas: Mapped[decimal.Decimal] = mapped_column(Numeric(20, 8), nullable=False)
    per_quota: Mapped[decimal.Decimal] = mapped_column(Numeric(20, 6), nullable=False)
    # O que foi pago de fato e quando; nulos até o primeiro pregão do mês seguinte
    paid_per_quota: Mapped[decimal.Decimal | None] = mapped_column(Numeric(20, 6))
    paid: Mapped[decimal.Decimal | None] = mapped_column(Numeric(20, 6))
    paid_on: Mapped[datetime.date | None] = mapped_column(Date)


class VentureDays(Base):
    """O fechamento de uma entidade num pregão: o PL por cota, o giro e o preço de ranking."""

    __tablename__ = "venture_days"
    __table_args__ = (
        ForeignKeyConstraint(
            ["venture_id"],
            ["ventures.id"],
            ondelete="CASCADE",
            onupdate="CASCADE",
            name="venture_days_venture_id_fkey",
        ),
        PrimaryKeyConstraint("venture_id", "day", name="venture_days_pkey"),
    )

    venture_id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    day: Mapped[datetime.date] = mapped_column(Date, primary_key=True)
    # PL por cota
    nav: Mapped[decimal.Decimal] = mapped_column(Numeric(20, 6), nullable=False)
    quotas: Mapped[decimal.Decimal] = mapped_column(Numeric(20, 8), nullable=False)
    traded_quantity: Mapped[decimal.Decimal] = mapped_column(
        Numeric(20, 8), nullable=False
    )
    # Soma de preço vezes quantidade dos negócios do dia
    traded_value: Mapped[decimal.Decimal] = mapped_column(
        Numeric(20, 6), nullable=False
    )
    ranking_price: Mapped[decimal.Decimal] = mapped_column(
        Numeric(20, 6), nullable=False
    )
    # O que a entidade devia e o caixa não cobriu no fim do pregão
    payable: Mapped[decimal.Decimal] = mapped_column(
        Numeric(20, 6), nullable=False, server_default=text("0")
    )
    # O saldo devedor dos empréstimos da entidade no fim do pregão
    loan_debt: Mapped[decimal.Decimal] = mapped_column(
        Numeric(20, 6), nullable=False, server_default=text("0")
    )


class VentureOfferSales(Base):
    """Uma venda da oferta pública: as cotas que o comprador levou da entidade, ao preço da oferta."""

    __tablename__ = "venture_offer_sales"
    __table_args__ = (
        ForeignKeyConstraint(
            ["simulation_id", "venture_id"],
            ["ventures.simulation_id", "ventures.id"],
            ondelete="CASCADE",
            onupdate="CASCADE",
            name="venture_offer_sales_venture_fkey",
        ),
        ForeignKeyConstraint(
            ["simulation_id", "buyer_player_id"],
            ["players.simulation_id", "players.id"],
            ondelete="CASCADE",
            onupdate="CASCADE",
            name="venture_offer_sales_buyer_player_fkey",
        ),
        ForeignKeyConstraint(
            ["simulation_id", "issuance_id"],
            ["venture_issuances.simulation_id", "venture_issuances.id"],
            ondelete="CASCADE",
            onupdate="CASCADE",
            name="venture_offer_sales_issuance_fkey",
        ),
        PrimaryKeyConstraint("id", name="venture_offer_sales_pkey"),
        CheckConstraint(
            "quotas > 0 AND price > 0", name="venture_offer_sales_values_check"
        ),
    )

    id: Mapped[int] = _identity_key(BigInteger)
    simulation_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    venture_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    day: Mapped[datetime.date] = mapped_column(Date, nullable=False)
    # Nulo quando o comprador é o formador de mercado da própria entidade
    buyer_player_id: Mapped[int | None] = mapped_column(BigInteger)
    quotas: Mapped[decimal.Decimal] = mapped_column(Numeric(20, 8), nullable=False)
    price: Mapped[decimal.Decimal] = mapped_column(Numeric(20, 6), nullable=False)
    # A oferta a que a venda pertence: a de abertura ou uma emissão
    issuance_id: Mapped[int] = mapped_column(BigInteger, nullable=False)


class VentureIssuances(Base):
    """Uma oferta de cotas novas a preço fixo: a de abertura, que lista a entidade, ou uma emissão
    depois dela, com a preferência dos cotistas antes da sobra aberta."""

    __tablename__ = "venture_issuances"
    __table_args__ = (
        ForeignKeyConstraint(
            ["simulation_id", "venture_id"],
            ["ventures.simulation_id", "ventures.id"],
            ondelete="CASCADE",
            onupdate="CASCADE",
            name="venture_issuances_venture_fkey",
        ),
        PrimaryKeyConstraint("id", name="venture_issuances_pkey"),
        CheckConstraint(
            "quotas > 0 AND price > 0", name="venture_issuances_values_check"
        ),
        # A oferta de abertura vende a todos desde o primeiro pregão, ao PL do dia:
        # sem preferência dos cotistas e sem book
        CheckConstraint(
            f"((kind = '{VentureIssuanceKind.OPENING.value}') = (preference_ends_on IS NULL))"
            f" AND (kind <> '{VentureIssuanceKind.OPENING.value}' OR book_price IS NULL)",
            name="venture_issuances_preference_by_kind_check",
        ),
        # A entidade lista uma vez só
        Index(
            "venture_issuances_opening_key",
            "venture_id",
            unique=True,
            postgresql_where=text(f"kind = '{VentureIssuanceKind.OPENING.value}'"),
        ),
        # Alvo das chaves compostas dos direitos e das vendas da emissão
        UniqueConstraint(
            "simulation_id", "id", name="venture_issuances_simulation_id_id_key"
        ),
    )

    id: Mapped[int] = _identity_key(BigInteger)
    simulation_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    venture_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    kind: Mapped[str] = mapped_column(
        _native_enum(VentureIssuanceKind, "venture_issuance_kind"), nullable=False
    )
    # O dia do anúncio; na abertura, o dia em que a entidade listou
    announced_on: Mapped[datetime.date] = mapped_column(Date, nullable=False)
    # As cotas postas à venda e o preço (o PL por cota do dia do anúncio), fixos até o fim
    quotas: Mapped[decimal.Decimal] = mapped_column(Numeric(20, 8), nullable=False)
    price: Mapped[decimal.Decimal] = mapped_column(Numeric(20, 6), nullable=False)
    # Último dia da preferência (nulo na abertura, que não tem) e último dia da oferta
    preference_ends_on: Mapped[datetime.date | None] = mapped_column(Date)
    ends_on: Mapped[datetime.date] = mapped_column(Date, nullable=False)
    # O dia em que a emissão fechou; nulo com ela aberta
    closed_on: Mapped[datetime.date | None] = mapped_column(Date)
    # A média dos fechamentos da cota nos 20 pregões antes do anúncio, fixa até o fim da emissão; nulo = sem ágio
    book_price: Mapped[decimal.Decimal | None] = mapped_column(Numeric(20, 6))


class VentureIssuanceRights(Base):
    """O direito de preferência de um jogador numa emissão, pela proporção que ele tinha no anúncio."""

    __tablename__ = "venture_issuance_rights"
    __table_args__ = (
        ForeignKeyConstraint(
            ["simulation_id", "issuance_id"],
            ["venture_issuances.simulation_id", "venture_issuances.id"],
            ondelete="CASCADE",
            onupdate="CASCADE",
            name="venture_issuance_rights_issuance_fkey",
        ),
        ForeignKeyConstraint(
            ["simulation_id", "player_id"],
            ["players.simulation_id", "players.id"],
            ondelete="CASCADE",
            onupdate="CASCADE",
            name="venture_issuance_rights_player_fkey",
        ),
        PrimaryKeyConstraint(
            "issuance_id", "player_id", name="venture_issuance_rights_pkey"
        ),
    )

    issuance_id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    player_id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    simulation_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    # Cotas que o jogador pode comprar na preferência e quantas já comprou
    rights: Mapped[decimal.Decimal] = mapped_column(Numeric(20, 8), nullable=False)
    bought: Mapped[decimal.Decimal] = mapped_column(Numeric(20, 8), nullable=False)


class VentureBuybacks(Base):
    """Uma recompra: a ordem de compra da entidade no livro, cujas cotas compradas deixam de existir."""

    __tablename__ = "venture_buybacks"
    __table_args__ = (
        ForeignKeyConstraint(
            ["venture_id"],
            ["ventures.id"],
            ondelete="CASCADE",
            onupdate="CASCADE",
            name="venture_buybacks_venture_id_fkey",
        ),
        PrimaryKeyConstraint("id", name="venture_buybacks_pkey"),
        CheckConstraint(
            "quantity > 0 AND max_price > 0", name="venture_buybacks_values_check"
        ),
    )

    id: Mapped[int] = _identity_key(BigInteger)
    venture_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    announced_on: Mapped[datetime.date] = mapped_column(Date, nullable=False)
    quantity: Mapped[decimal.Decimal] = mapped_column(Numeric(20, 8), nullable=False)
    max_price: Mapped[decimal.Decimal] = mapped_column(Numeric(20, 6), nullable=False)
    # Cotas já recompradas e o total pago por elas
    bought: Mapped[decimal.Decimal] = mapped_column(Numeric(20, 8), nullable=False)
    paid: Mapped[decimal.Decimal] = mapped_column(Numeric(20, 6), nullable=False)
    state: Mapped[str] = mapped_column(
        _native_enum(FundBuybackState, "venture_buyback_state"), nullable=False
    )


class VentureAssemblies(Base):
    """Uma assembleia de cotistas: a pauta, o convite ao aliado (troca de gestor), a votação e o resultado. O que é de uma pauta só da gestora mora em `fund_assembly_terms`."""

    __tablename__ = "venture_assemblies"
    __table_args__ = (
        ForeignKeyConstraint(
            ["simulation_id", "venture_id"],
            ["ventures.simulation_id", "ventures.id"],
            ondelete="CASCADE",
            onupdate="CASCADE",
            name="venture_assemblies_venture_fkey",
        ),
        ForeignKeyConstraint(
            ["simulation_id", "convener_player_id"],
            ["players.simulation_id", "players.id"],
            ondelete="CASCADE",
            onupdate="CASCADE",
            name="venture_assemblies_convener_player_fkey",
        ),
        ForeignKeyConstraint(
            ["simulation_id", "candidate_player_id"],
            ["players.simulation_id", "players.id"],
            ondelete="CASCADE",
            onupdate="CASCADE",
            name="venture_assemblies_candidate_player_fkey",
        ),
        ForeignKeyConstraint(
            ["simulation_id", "previous_manager_player_id"],
            ["players.simulation_id", "players.id"],
            ondelete="CASCADE",
            onupdate="CASCADE",
            name="venture_assemblies_previous_manager_player_fkey",
        ),
        PrimaryKeyConstraint("id", name="venture_assemblies_pkey"),
        # A assembleia aberta é a que espera o convite ou a votação; o placar sai inteiro no fechamento
        CheckConstraint(
            f"(closed_on IS NULL) = ({_in('status', (FundAssemblyStatus.INVITED, FundAssemblyStatus.VOTING))})",
            name="venture_assemblies_closed_by_status_check",
        ),
        CheckConstraint(
            "num_nonnulls(in_favor_quotas, against_quotas, abstention_quotas) IN (0, 3)",
            name="venture_assemblies_score_check",
        ),
        # Cada pauta traz os campos dela e só eles
        CheckConstraint(
            f"(candidate_player_id IS NOT NULL) = (agenda = '{FundAssemblyAgenda.REPLACE_MANAGER.value}')",
            name="venture_assemblies_candidate_by_agenda_check",
        ),
        # Alvo das chaves compostas dos votos
        UniqueConstraint(
            "simulation_id", "id", name="venture_assemblies_simulation_id_id_key"
        ),
        # Alvo da chave dos campos da pauta, que os amarra à pauta da própria assembleia
        UniqueConstraint(
            "simulation_id",
            "id",
            "agenda",
            name="venture_assemblies_simulation_id_id_agenda_key",
        ),
    )

    id: Mapped[int] = _identity_key(BigInteger)
    simulation_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    venture_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    convener_player_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    # O indicado a gestor; nulo nas pautas que não trocam o gestor
    candidate_player_id: Mapped[int | None] = mapped_column(BigInteger)
    # O gestor de quando a assembleia foi convocada
    previous_manager_player_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    agenda: Mapped[str] = mapped_column(
        _native_enum(FundAssemblyAgenda, "venture_assembly_agenda"), nullable=False
    )
    status: Mapped[str] = mapped_column(
        _native_enum(FundAssemblyStatus, "venture_assembly_status"), nullable=False
    )
    called_on: Mapped[datetime.date] = mapped_column(Date, nullable=False)
    # O dia em que a votação abriu; nulo enquanto o convite espera o aliado
    started_on: Mapped[datetime.date | None] = mapped_column(Date)
    # O último pregão da fase de agora: o do convite ou o da votação
    ends_on: Mapped[datetime.date] = mapped_column(Date, nullable=False)
    closed_on: Mapped[datetime.date | None] = mapped_column(Date)
    # O placar do fechamento, em cotas; nulo até a votação fechar
    in_favor_quotas: Mapped[decimal.Decimal | None] = mapped_column(Numeric(20, 8))
    against_quotas: Mapped[decimal.Decimal | None] = mapped_column(Numeric(20, 8))
    abstention_quotas: Mapped[decimal.Decimal | None] = mapped_column(Numeric(20, 8))


class VentureAssemblyVotes(Base):
    """O voto de um cotista numa assembleia; ele muda até o fim da votação."""

    __tablename__ = "venture_assembly_votes"
    __table_args__ = (
        ForeignKeyConstraint(
            ["simulation_id", "assembly_id"],
            ["venture_assemblies.simulation_id", "venture_assemblies.id"],
            ondelete="CASCADE",
            onupdate="CASCADE",
            name="venture_assembly_votes_assembly_fkey",
        ),
        ForeignKeyConstraint(
            ["simulation_id", "player_id"],
            ["players.simulation_id", "players.id"],
            ondelete="CASCADE",
            onupdate="CASCADE",
            name="venture_assembly_votes_player_fkey",
        ),
        PrimaryKeyConstraint(
            "assembly_id", "player_id", name="venture_assembly_votes_pkey"
        ),
    )

    assembly_id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    player_id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    simulation_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    in_favor: Mapped[bool] = mapped_column(Boolean, nullable=False)
    voted_on: Mapped[datetime.date] = mapped_column(Date, nullable=False)


class FundAssemblyTerms(Base):
    """O que uma assembleia de pauta da gestora leva a votação: as taxas, o tipo de risco ou a gestora da fusão."""

    __tablename__ = "fund_assembly_terms"
    __table_args__ = (
        ForeignKeyConstraint(
            ["simulation_id", "assembly_id", "agenda"],
            [
                "venture_assemblies.simulation_id",
                "venture_assemblies.id",
                "venture_assemblies.agenda",
            ],
            ondelete="CASCADE",
            onupdate="CASCADE",
            name="fund_assembly_terms_assembly_fkey",
        ),
        ForeignKeyConstraint(
            ["simulation_id", "partner_fund_id"],
            ["funds.simulation_id", "funds.id"],
            ondelete="CASCADE",
            onupdate="CASCADE",
            name="fund_assembly_terms_partner_fund_fkey",
        ),
        PrimaryKeyConstraint("assembly_id", name="fund_assembly_terms_pkey"),
        CheckConstraint(
            _in(
                "agenda",
                (
                    FundAssemblyAgenda.FEE_INCREASE,
                    FundAssemblyAgenda.MERGE,
                    FundAssemblyAgenda.RISK_TYPE_CHANGE,
                ),
            ),
            name="fund_assembly_terms_agenda_check",
        ),
        # Cada pauta traz os campos dela e só eles
        CheckConstraint(
            "num_nonnulls(previous_management_fee, previous_performance_fee, proposed_management_fee, proposed_performance_fee)"
            f" = (CASE WHEN agenda = '{FundAssemblyAgenda.FEE_INCREASE.value}' THEN 4 ELSE 0 END)",
            name="fund_assembly_terms_fees_by_agenda_check",
        ),
        CheckConstraint(
            "num_nonnulls(previous_risk_type, proposed_risk_type)"
            f" = (CASE WHEN agenda = '{FundAssemblyAgenda.RISK_TYPE_CHANGE.value}' THEN 2 ELSE 0 END)",
            name="fund_assembly_terms_risk_types_by_agenda_check",
        ),
        CheckConstraint(
            f"(partner_fund_id IS NOT NULL) = (agenda = '{FundAssemblyAgenda.MERGE.value}')",
            name="fund_assembly_terms_partner_by_agenda_check",
        ),
        CheckConstraint(
            f"merge_shortfall IS NULL OR agenda = '{FundAssemblyAgenda.MERGE.value}'",
            name="fund_assembly_terms_shortfall_by_agenda_check",
        ),
    )

    assembly_id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    simulation_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    agenda: Mapped[str] = mapped_column(
        _native_enum(FundAssemblyAgenda, "venture_assembly_agenda"), nullable=False
    )
    # As taxas da pauta de aumento: as de quando foi proposto e as propostas; nulas nas outras pautas
    previous_management_fee: Mapped[decimal.Decimal | None] = mapped_column(
        Numeric(8, 6)
    )
    previous_performance_fee: Mapped[decimal.Decimal | None] = mapped_column(
        Numeric(8, 6)
    )
    proposed_management_fee: Mapped[decimal.Decimal | None] = mapped_column(
        Numeric(8, 6)
    )
    proposed_performance_fee: Mapped[decimal.Decimal | None] = mapped_column(
        Numeric(8, 6)
    )
    # Os tipos da pauta de troca: o de quando foi proposta e o proposto; nulos nas outras pautas
    previous_risk_type: Mapped[str | None] = mapped_column(
        _native_enum(FundRiskType, "fund_risk_type")
    )
    proposed_risk_type: Mapped[str | None] = mapped_column(
        _native_enum(FundRiskType, "fund_risk_type")
    )
    # Na pauta de fusão: a outra gestora e se esta é a incorporada; nulos nas outras pautas
    partner_fund_id: Mapped[int | None] = mapped_column(BigInteger)
    absorbed: Mapped[bool] = mapped_column(
        Boolean, nullable=False, server_default=text("false")
    )
    # O que faltou nos caixas para pagar a saída de quem votou contra, quando isso rejeitou a fusão no fechamento
    merge_shortfall: Mapped[decimal.Decimal | None] = mapped_column(Numeric(20, 6))


class FundComanagers(Base):
    """Um co-gestor da gestora: o convite pendente ou o gestor ativo, com a parte das taxas dele."""

    __tablename__ = "fund_comanagers"
    __table_args__ = (
        ForeignKeyConstraint(
            ["simulation_id", "fund_id"],
            ["funds.simulation_id", "funds.id"],
            ondelete="CASCADE",
            onupdate="CASCADE",
            name="fund_comanagers_fund_fkey",
        ),
        ForeignKeyConstraint(
            ["simulation_id", "player_id"],
            ["players.simulation_id", "players.id"],
            ondelete="CASCADE",
            onupdate="CASCADE",
            name="fund_comanagers_player_fkey",
        ),
        PrimaryKeyConstraint("fund_id", "player_id", name="fund_comanagers_pkey"),
        # No convite a parte oferecida espera em `pending_share`, sem data; a data marcada pede a parte
        CheckConstraint(
            "share BETWEEN 0 AND 1 AND pending_share BETWEEN 0 AND 1"
            " AND (pending_from IS NULL OR pending_share IS NOT NULL)",
            name="fund_comanagers_share_check",
        ),
        CheckConstraint(
            f"(since IS NULL) = (status = '{FundComanagerStatus.INVITED.value}')",
            name="fund_comanagers_since_by_status_check",
        ),
    )

    fund_id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    player_id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    simulation_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    status: Mapped[str] = mapped_column(
        _native_enum(FundComanagerStatus, "fund_comanager_status"), nullable=False
    )
    # A parte das taxas em vigor, como fração: 0,30 é 30%; zero enquanto o convite espera
    share: Mapped[decimal.Decimal] = mapped_column(Numeric(7, 6), nullable=False)
    # A parte agendada e o dia em que passa a valer
    pending_share: Mapped[decimal.Decimal | None] = mapped_column(Numeric(7, 6))
    pending_from: Mapped[datetime.date | None] = mapped_column(Date)
    invited_on: Mapped[datetime.date] = mapped_column(Date, nullable=False)
    # O dia em que aceitou; nulo enquanto o convite espera
    since: Mapped[datetime.date | None] = mapped_column(Date)


class FundComanagerEvents(Base):
    """A entrada ou a saída de um co-gestor, para os movimentos da página da gestora."""

    __tablename__ = "fund_comanager_events"
    __table_args__ = (
        ForeignKeyConstraint(
            ["simulation_id", "fund_id"],
            ["funds.simulation_id", "funds.id"],
            ondelete="CASCADE",
            onupdate="CASCADE",
            name="fund_comanager_events_fund_fkey",
        ),
        ForeignKeyConstraint(
            ["simulation_id", "player_id"],
            ["players.simulation_id", "players.id"],
            ondelete="CASCADE",
            onupdate="CASCADE",
            name="fund_comanager_events_player_fkey",
        ),
        PrimaryKeyConstraint("id", name="fund_comanager_events_pkey"),
        CheckConstraint(
            f"(share IS NOT NULL) = (kind = '{FundComanagerEventKind.JOINED.value}')",
            name="fund_comanager_events_share_by_kind_check",
        ),
    )

    id: Mapped[int] = _identity_key(BigInteger)
    simulation_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    fund_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    player_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    # `joined` é o convite aceito; `left` é a saída, a remoção ou o fim da gestão
    kind: Mapped[str] = mapped_column(
        _native_enum(FundComanagerEventKind, "fund_comanager_event_kind"),
        nullable=False,
    )
    day: Mapped[datetime.date] = mapped_column(Date, nullable=False)
    # A parte das taxas de quem entrou; nula na saída
    share: Mapped[decimal.Decimal | None] = mapped_column(Numeric(7, 6))


class FundDirectedIssuances(Base):
    """A emissão dirigida: cotas novas que o gestor principal vende a si ou a um co-gestor."""

    __tablename__ = "fund_directed_issuances"
    __table_args__ = (
        ForeignKeyConstraint(
            ["simulation_id", "fund_id"],
            ["funds.simulation_id", "funds.id"],
            ondelete="CASCADE",
            onupdate="CASCADE",
            name="fund_directed_issuances_fund_fkey",
        ),
        ForeignKeyConstraint(
            ["simulation_id", "buyer_player_id"],
            ["players.simulation_id", "players.id"],
            ondelete="CASCADE",
            onupdate="CASCADE",
            name="fund_directed_issuances_buyer_player_fkey",
        ),
        PrimaryKeyConstraint("id", name="fund_directed_issuances_pkey"),
    )

    id: Mapped[int] = _identity_key(BigInteger)
    simulation_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    fund_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    buyer_player_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    quotas: Mapped[decimal.Decimal] = mapped_column(Numeric(20, 8), nullable=False)
    offered_on: Mapped[datetime.date] = mapped_column(Date, nullable=False)
    status: Mapped[str] = mapped_column(
        _native_enum(FundDirectedIssuanceStatus, "fund_directed_issuance_status"),
        nullable=False,
    )
    # O preço e o dia da liquidação; nulos enquanto a oferta espera ou se ela não liquidou
    price: Mapped[decimal.Decimal | None] = mapped_column(Numeric(20, 6))
    settled_on: Mapped[datetime.date | None] = mapped_column(Date)


def _money_column() -> MappedColumn[decimal.Decimal]:
    return mapped_column(Numeric(20, 6), nullable=False, server_default=text("0"))


class Banks(Base):
    """O que é só do banco, subtipo da entidade em `ventures`: o plano do dono e o balanço."""

    __tablename__ = "banks"
    __table_args__ = (
        ForeignKeyConstraint(
            ["simulation_id", "id"],
            ["ventures.simulation_id", "ventures.id"],
            ondelete="CASCADE",
            onupdate="CASCADE",
            name="banks_venture_fkey",
        ),
        ForeignKeyConstraint(
            ["id", "kind"],
            ["players.id", "players.kind"],
            ondelete="CASCADE",
            onupdate="CASCADE",
            name="banks_player_kind_fkey",
        ),
        PrimaryKeyConstraint("id", name="banks_pkey"),
        CheckConstraint(f"kind = '{PlayerKind.BANK.value}'", name="banks_kind_check"),
        # Alvo das chaves compostas das tabelas do banco
        UniqueConstraint("simulation_id", "id", name="banks_simulation_id_id_key"),
    )

    # O id do jogador do banco
    id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    simulation_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    kind: Mapped[str] = mapped_column(
        Enum(*(kind.value for kind in PlayerKind), name="player_kind"),
        nullable=False,
        default=PlayerKind.BANK.value,
    )
    # `BankPlanDTO`: a captação de cada título, o crédito e a retirada que o dono pediu
    plan: Mapped[dict] = mapped_column(JSONB, nullable=False)
    # A captação mudou desde a última emissão: o próximo pregão abre outra
    capture_changed: Mapped[bool] = mapped_column(
        Boolean, nullable=False, server_default=text("false")
    )
    # `BankStateDTO`: o crédito por célula, o saldo com o público e o mês corrente
    state: Mapped[dict] = mapped_column(JSONB, nullable=False)


class BankMonths(Base):
    """O fechamento de um mês de um banco: o que entrou, o que saiu e como o balanço ficou."""

    __tablename__ = "bank_months"
    __table_args__ = (
        ForeignKeyConstraint(
            ["simulation_id", "bank_id"],
            ["banks.simulation_id", "banks.id"],
            ondelete="CASCADE",
            onupdate="CASCADE",
            name="bank_months_bank_fkey",
        ),
        PrimaryKeyConstraint("bank_id", "month", name="bank_months_pkey"),
    )

    bank_id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    # O primeiro dia do mês fechado
    month: Mapped[datetime.date] = mapped_column(Date, primary_key=True)
    simulation_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    # O pregão do fechamento, o primeiro do mês seguinte
    closed_on: Mapped[datetime.date] = mapped_column(Date, nullable=False)
    # O resultado do mês, parcela por parcela
    interest_income: Mapped[decimal.Decimal] = _money_column()
    cash_interest: Mapped[decimal.Decimal] = _money_column()
    operating_cost: Mapped[decimal.Decimal] = _money_column()
    deposit_interest: Mapped[decimal.Decimal] = _money_column()
    securities_interest: Mapped[decimal.Decimal] = _money_column()
    losses: Mapped[decimal.Decimal] = _money_column()
    tax: Mapped[decimal.Decimal] = _money_column()
    profit: Mapped[decimal.Decimal] = _money_column()
    payout: Mapped[decimal.Decimal] = _money_column()
    # O movimento do mês
    raised: Mapped[decimal.Decimal] = _money_column()
    withdrawn: Mapped[decimal.Decimal] = _money_column()
    lent: Mapped[decimal.Decimal] = _money_column()
    # O balanço depois do fechamento
    credit: Mapped[decimal.Decimal] = _money_column()
    deposits: Mapped[decimal.Decimal] = _money_column()
    securities: Mapped[decimal.Decimal] = _money_column()
    equity: Mapped[decimal.Decimal] = _money_column()
    cash: Mapped[decimal.Decimal] = _money_column()
    # Índice de Basileia; nulo sem ativo de risco
    basel: Mapped[decimal.Decimal | None] = mapped_column(Numeric(20, 6))
    # O crédito atrasado; nulo no mês que não o guardou
    overdue: Mapped[decimal.Decimal | None] = mapped_column(Numeric(20, 6))


class BankIssuances(Base):
    """A emissão de um título de banco: o volume à venda e o quanto já saiu."""

    __tablename__ = "bank_issuances"
    __table_args__ = (
        ForeignKeyConstraint(
            ["simulation_id", "bank_id"],
            ["banks.simulation_id", "banks.id"],
            ondelete="CASCADE",
            onupdate="CASCADE",
            name="bank_issuances_bank_fkey",
        ),
        ForeignKeyConstraint(
            ["simulation_id", "asset_id"],
            ["fixed_income_assets.simulation_id", "fixed_income_assets.id"],
            ondelete="CASCADE",
            onupdate="CASCADE",
            name="bank_issuances_asset_fkey",
        ),
        PrimaryKeyConstraint("id", name="bank_issuances_pkey"),
        CheckConstraint("sold >= 0 AND sold <= volume", name="bank_issuances_check"),
        Index("bank_issuances_bank_idx", "simulation_id", "bank_id"),
    )

    id: Mapped[int] = _identity_key(BigInteger)
    simulation_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    bank_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    product: Mapped[str] = mapped_column(
        _native_enum(BankProduct, "bank_product"), nullable=False
    )
    asset_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    issued_on: Mapped[datetime.date] = mapped_column(Date, nullable=False)
    # Fração do CDI
    rate: Mapped[decimal.Decimal] = mapped_column(Numeric(20, 6), nullable=False)
    volume: Mapped[decimal.Decimal] = mapped_column(Numeric(20, 6), nullable=False)
    sold: Mapped[decimal.Decimal] = _money_column()
    # O pregão em que a emissão saiu da venda; nulo na que está à venda
    closed_on: Mapped[datetime.date | None] = mapped_column(Date)


class BankClaims(Base):
    """O título de um banco quebrado, virado valor a receber de quem o tinha."""

    __tablename__ = "bank_claims"
    __table_args__ = (
        ForeignKeyConstraint(
            ["simulation_id", "bank_id"],
            ["banks.simulation_id", "banks.id"],
            ondelete="CASCADE",
            onupdate="CASCADE",
            name="bank_claims_bank_fkey",
        ),
        ForeignKeyConstraint(
            ["player_id"],
            ["players.id"],
            ondelete="CASCADE",
            onupdate="CASCADE",
            name="bank_claims_player_id_fkey",
        ),
        ForeignKeyConstraint(
            ["simulation_id", "asset_id"],
            ["fixed_income_assets.simulation_id", "fixed_income_assets.id"],
            ondelete="CASCADE",
            onupdate="CASCADE",
            name="bank_claims_asset_fkey",
        ),
        PrimaryKeyConstraint("id", name="bank_claims_pkey"),
        CheckConstraint(
            "covered >= 0 AND covered <= value", name="bank_claims_covered_check"
        ),
        Index("bank_claims_simulation_idx", "simulation_id", "paid_on"),
    )

    id: Mapped[int] = _identity_key(BigInteger)
    simulation_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    bank_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    player_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    asset_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    # O valor do título no dia da quebra, o aplicado e o dia da primeira aplicação
    value: Mapped[decimal.Decimal] = _money_column()
    applied: Mapped[decimal.Decimal] = _money_column()
    applied_since: Mapped[datetime.date] = mapped_column(Date, nullable=False)
    # A parte que o FGC cobre
    covered: Mapped[decimal.Decimal] = _money_column()
    broken_on: Mapped[datetime.date] = mapped_column(Date, nullable=False)
    # O pregão previsto para o pagamento é o primeiro a partir deste dia
    payday: Mapped[datetime.date] = mapped_column(Date, nullable=False)
    # O que foi pago de fato e quando; nulos até o pagamento
    received: Mapped[decimal.Decimal | None] = mapped_column(Numeric(20, 6))
    tax: Mapped[decimal.Decimal | None] = mapped_column(Numeric(20, 6))
    paid_on: Mapped[datetime.date | None] = mapped_column(Date)


class BankMarkets(Base):
    """O tamanho do mercado do público que os bancos da partida disputam."""

    __tablename__ = "bank_markets"
    __table_args__ = (
        ForeignKeyConstraint(
            ["simulation_id"],
            ["simulations.id"],
            ondelete="CASCADE",
            onupdate="CASCADE",
            name="bank_markets_simulation_id_fkey",
        ),
        PrimaryKeyConstraint("simulation_id", name="bank_markets_pkey"),
    )

    simulation_id: Mapped[int] = mapped_column(
        BigInteger, primary_key=True, autoincrement=False
    )
    total: Mapped[decimal.Decimal] = mapped_column(Numeric(20, 6), nullable=False)
    # O aportado já contado no total, `{id do jogador: valor}`, com o valor em texto
    counted: Mapped[dict[str, str]] = mapped_column(JSONB, nullable=False)


class Companies(Base):
    """O que é só da empresa, subtipo da entidade em `ventures`: o setor, o plano do dono e o balanço."""

    __tablename__ = "companies"
    __table_args__ = (
        ForeignKeyConstraint(
            ["simulation_id", "id"],
            ["ventures.simulation_id", "ventures.id"],
            ondelete="CASCADE",
            onupdate="CASCADE",
            name="companies_venture_fkey",
        ),
        ForeignKeyConstraint(
            ["id", "kind"],
            ["players.id", "players.kind"],
            ondelete="CASCADE",
            onupdate="CASCADE",
            name="companies_player_kind_fkey",
        ),
        PrimaryKeyConstraint("id", name="companies_pkey"),
        CheckConstraint(
            f"kind = '{PlayerKind.COMPANY.value}'", name="companies_kind_check"
        ),
        # Alvo das chaves compostas das tabelas da empresa
        UniqueConstraint("simulation_id", "id", name="companies_simulation_id_id_key"),
    )

    # O id do jogador da empresa
    id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    simulation_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    kind: Mapped[str] = mapped_column(
        Enum(*(kind.value for kind in PlayerKind), name="player_kind"),
        nullable=False,
        default=PlayerKind.COMPANY.value,
    )
    sector: Mapped[str] = mapped_column(
        _native_enum(CompanySector, "company_sector"), nullable=False
    )
    # O plano em vigor e o que o dono pediu para o mês seguinte
    plan: Mapped[dict] = mapped_column(JSONB, nullable=False)
    next_plan: Mapped[dict | None] = mapped_column(JSONB)
    # O estoque, a qualidade, o prejuízo a compensar e o mês corrente
    state: Mapped[dict] = mapped_column(JSONB, nullable=False)


class CompanyFactories(Base):
    """Uma fábrica de uma empresa, da obra ao fechamento."""

    __tablename__ = "company_factories"
    __table_args__ = (
        ForeignKeyConstraint(
            ["simulation_id", "company_id"],
            ["companies.simulation_id", "companies.id"],
            ondelete="CASCADE",
            onupdate="CASCADE",
            name="company_factories_company_fkey",
        ),
        PrimaryKeyConstraint("id", name="company_factories_pkey"),
        Index("company_factories_company_idx", "simulation_id", "company_id"),
    )

    id: Mapped[int] = _identity_key(BigInteger)
    simulation_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    company_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    opened_on: Mapped[datetime.date] = mapped_column(Date, nullable=False)
    # O dia em que a obra termina e a fábrica começa a produzir
    ready_on: Mapped[datetime.date] = mapped_column(Date, nullable=False)
    # O que ela custou; o valor contábil é o custo menos o desgaste até o dia
    cost: Mapped[decimal.Decimal] = mapped_column(Numeric(20, 6), nullable=False)
    closed_on: Mapped[datetime.date | None] = mapped_column(Date)


class CompanyMonths(Base):
    """O fechamento de um mês de uma empresa: a conta do lucro e como o balanço ficou."""

    __tablename__ = "company_months"
    __table_args__ = (
        ForeignKeyConstraint(
            ["simulation_id", "company_id"],
            ["companies.simulation_id", "companies.id"],
            ondelete="CASCADE",
            onupdate="CASCADE",
            name="company_months_company_fkey",
        ),
        PrimaryKeyConstraint("company_id", "month", name="company_months_pkey"),
    )

    company_id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    # O primeiro dia do mês fechado
    month: Mapped[datetime.date] = mapped_column(Date, primary_key=True)
    simulation_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    # O pregão do fechamento, o primeiro do mês seguinte
    closed_on: Mapped[datetime.date] = mapped_column(Date, nullable=False)
    # Em unidades
    produced: Mapped[decimal.Decimal] = _money_column()
    sold: Mapped[decimal.Decimal] = _money_column()
    stock_units: Mapped[decimal.Decimal] = _money_column()
    # Por unidade
    price: Mapped[decimal.Decimal] = _money_column()
    material_cost_per_unit: Mapped[decimal.Decimal] = _money_column()
    # O resultado do mês, parcela por parcela
    revenue: Mapped[decimal.Decimal] = _money_column()
    cost_of_goods: Mapped[decimal.Decimal] = _money_column()
    quality_cost: Mapped[decimal.Decimal] = _money_column()
    depreciation: Mapped[decimal.Decimal] = _money_column()
    interest: Mapped[decimal.Decimal] = _money_column()
    fines: Mapped[decimal.Decimal] = _money_column()
    severance: Mapped[decimal.Decimal] = _money_column()
    tax: Mapped[decimal.Decimal] = _money_column()
    profit: Mapped[decimal.Decimal] = _money_column()
    payout: Mapped[decimal.Decimal] = _money_column()
    # O balanço depois do fechamento
    cash_change: Mapped[decimal.Decimal] = _money_column()
    cash: Mapped[decimal.Decimal] = _money_column()
    stock_value: Mapped[decimal.Decimal] = _money_column()
    factories_value: Mapped[decimal.Decimal] = _money_column()
    debt: Mapped[decimal.Decimal] = _money_column()
    equity: Mapped[decimal.Decimal] = _money_column()
    # Fração do mercado do setor: 0,30 é 30%
    market_share: Mapped[decimal.Decimal] = mapped_column(Numeric(7, 6), nullable=False)
    sales_limit: Mapped[str] = mapped_column(
        _native_enum(CompanySalesLimit, "company_sales_limit"), nullable=False
    )


class CompanyMarkets(Base):
    """O tamanho do mercado que as empresas da partida disputam."""

    __tablename__ = "company_markets"
    __table_args__ = (
        ForeignKeyConstraint(
            ["simulation_id"],
            ["simulations.id"],
            ondelete="CASCADE",
            onupdate="CASCADE",
            name="company_markets_simulation_id_fkey",
        ),
        PrimaryKeyConstraint("simulation_id", name="company_markets_pkey"),
    )

    simulation_id: Mapped[int] = mapped_column(
        BigInteger, primary_key=True, autoincrement=False
    )
    total: Mapped[decimal.Decimal] = mapped_column(Numeric(20, 6), nullable=False)
    # O aportado já contado no total, `{id do jogador: valor}`, com o valor em texto
    counted: Mapped[dict[str, str]] = mapped_column(JSONB, nullable=False)


class SupplyContracts(Base):
    """O contrato em que uma indústria entrega material a outra empresa da sala."""

    __tablename__ = "supply_contracts"
    __table_args__ = (
        ForeignKeyConstraint(
            ["simulation_id", "supplier_id"],
            ["companies.simulation_id", "companies.id"],
            ondelete="CASCADE",
            onupdate="CASCADE",
            name="supply_contracts_supplier_fkey",
        ),
        ForeignKeyConstraint(
            ["simulation_id", "buyer_id"],
            ["companies.simulation_id", "companies.id"],
            ondelete="CASCADE",
            onupdate="CASCADE",
            name="supply_contracts_buyer_fkey",
        ),
        PrimaryKeyConstraint("id", name="supply_contracts_pkey"),
        CheckConstraint("supplier_id <> buyer_id", name="supply_contracts_sides_check"),
        CheckConstraint(
            "proposed_by_id IN (supplier_id, buyer_id)",
            name="supply_contracts_proposer_check",
        ),
        CheckConstraint(
            "price > 0 AND units_per_month > 0", name="supply_contracts_terms_check"
        ),
        # O prazo nasce no aceite
        CheckConstraint(
            "(starts_on IS NULL) = (ends_on IS NULL) AND (starts_on IS NULL) ="
            f" ({_in('status', (SupplyContractStatus.PROPOSED, SupplyContractStatus.REFUSED))})",
            name="supply_contracts_term_by_status_check",
        ),
        Index("supply_contracts_simulation_idx", "simulation_id", "status"),
    )

    id: Mapped[int] = _identity_key(BigInteger)
    simulation_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    supplier_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    buyer_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    # A empresa que fez a proposta
    proposed_by_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    price: Mapped[decimal.Decimal] = mapped_column(Numeric(20, 6), nullable=False)
    units_per_month: Mapped[decimal.Decimal] = mapped_column(
        Numeric(20, 6), nullable=False
    )
    status: Mapped[str] = mapped_column(
        _native_enum(SupplyContractStatus, "supply_contract_status"), nullable=False
    )
    proposed_on: Mapped[datetime.date] = mapped_column(Date, nullable=False)
    starts_on: Mapped[datetime.date | None] = mapped_column(Date)
    ends_on: Mapped[datetime.date | None] = mapped_column(Date)
    # O dia da recusa, do rompimento ou do fim
    closed_on: Mapped[datetime.date | None] = mapped_column(Date)


class Debentures(Base):
    """A emissão de uma debênture, de uma empresa da bolsa ou da empresa de um jogador."""

    __tablename__ = "debentures"
    __table_args__ = (
        ForeignKeyConstraint(
            ["simulation_id", "asset_id"],
            ["fixed_income_assets.simulation_id", "fixed_income_assets.id"],
            ondelete="CASCADE",
            onupdate="CASCADE",
            name="debentures_asset_fkey",
        ),
        ForeignKeyConstraint(
            ["stock_id"],
            ["stocks.id"],
            ondelete="CASCADE",
            onupdate="CASCADE",
            name="debentures_stock_id_fkey",
        ),
        ForeignKeyConstraint(
            ["simulation_id", "company_id"],
            ["companies.simulation_id", "companies.id"],
            ondelete="CASCADE",
            onupdate="CASCADE",
            name="debentures_company_fkey",
        ),
        PrimaryKeyConstraint("id", name="debentures_pkey"),
        UniqueConstraint("simulation_id", "asset_id", name="debentures_asset_key"),
        # Alvo da chave composta dos valores a receber
        UniqueConstraint("simulation_id", "id", name="debentures_simulation_id_id_key"),
        CheckConstraint(
            "num_nonnulls(stock_id, company_id) = 1", name="debentures_issuer_check"
        ),
        CheckConstraint("sold >= 0 AND sold <= volume", name="debentures_sold_check"),
    )

    id: Mapped[int] = _identity_key(BigInteger)
    simulation_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    asset_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    # O emissor: a ação da empresa da bolsa ou a empresa do jogador
    stock_id: Mapped[int | None] = mapped_column(Integer)
    company_id: Mapped[int | None] = mapped_column(BigInteger)
    # Só na empresa de jogador: o vendido em cada dia, por data, de onde se refaz a dívida
    sales: Mapped[dict | None] = mapped_column(JSONB(none_as_null=True))
    # A parte de `sales` que os investidores de fora da sala compraram, por data
    investor_sales: Mapped[dict | None] = mapped_column(JSONB(none_as_null=True))
    kind: Mapped[str] = mapped_column(
        _native_enum(DebentureKind, "debenture_kind"), nullable=False
    )
    # A nota do emissor na emissão
    grade: Mapped[str] = mapped_column(
        _native_enum(CreditGrade, "credit_grade"), nullable=False
    )
    volume: Mapped[decimal.Decimal] = mapped_column(Numeric(20, 6), nullable=False)
    sold: Mapped[decimal.Decimal] = _money_column()
    issued_on: Mapped[datetime.date] = mapped_column(Date, nullable=False)
    # O pregão em que a emissão saiu da venda; nulo na que está à venda
    closed_on: Mapped[datetime.date | None] = mapped_column(Date)
    defaulted_on: Mapped[datetime.date | None] = mapped_column(Date)


class DebentureClaims(Base):
    """A debênture em calote, virada valor a receber de quem a tinha."""

    __tablename__ = "debenture_claims"
    __table_args__ = (
        ForeignKeyConstraint(
            ["simulation_id", "debenture_id"],
            ["debentures.simulation_id", "debentures.id"],
            ondelete="CASCADE",
            onupdate="CASCADE",
            name="debenture_claims_debenture_fkey",
        ),
        ForeignKeyConstraint(
            ["simulation_id", "player_id"],
            ["players.simulation_id", "players.id"],
            ondelete="CASCADE",
            onupdate="CASCADE",
            name="debenture_claims_player_fkey",
        ),
        PrimaryKeyConstraint("id", name="debenture_claims_pkey"),
        CheckConstraint(
            "(cash_offer IS NULL) = (cash_offer_until IS NULL)",
            name="debenture_claims_offer_check",
        ),
        Index("debenture_claims_simulation_idx", "simulation_id", "paid_on"),
    )

    id: Mapped[int] = _identity_key(BigInteger)
    simulation_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    debenture_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    player_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    # O valor do título no dia do calote, o aplicado e o dia da primeira aplicação
    owed: Mapped[decimal.Decimal] = mapped_column(Numeric(20, 6), nullable=False)
    applied: Mapped[decimal.Decimal] = mapped_column(Numeric(20, 6), nullable=False)
    applied_since: Mapped[datetime.date] = mapped_column(Date, nullable=False)
    defaulted_on: Mapped[datetime.date] = mapped_column(Date, nullable=False)
    # A oferta à vista; nula no calote da empresa de um jogador, que paga o que a liquidação render
    cash_offer: Mapped[decimal.Decimal | None] = mapped_column(Numeric(20, 6))
    cash_offer_until: Mapped[datetime.date | None] = mapped_column(Date)
    # O pregão previsto para o acordo é o primeiro a partir deste dia
    settles_on: Mapped[datetime.date] = mapped_column(Date, nullable=False)
    # O que foi pago de fato e quando; nulos até o pagamento
    received: Mapped[decimal.Decimal | None] = mapped_column(Numeric(20, 6))
    tax: Mapped[decimal.Decimal | None] = mapped_column(Numeric(20, 6))
    paid_on: Mapped[datetime.date | None] = mapped_column(Date)


class StockGrades(Base):
    """A nota de risco de uma empresa da bolsa num mês da partida, lida do preço da ação."""

    __tablename__ = "stock_grades"
    __table_args__ = (
        ForeignKeyConstraint(
            ["simulation_id"],
            ["simulations.id"],
            ondelete="CASCADE",
            onupdate="CASCADE",
            name="stock_grades_simulation_id_fkey",
        ),
        ForeignKeyConstraint(
            ["stock_id"],
            ["stocks.id"],
            ondelete="CASCADE",
            onupdate="CASCADE",
            name="stock_grades_stock_id_fkey",
        ),
        PrimaryKeyConstraint(
            "simulation_id", "stock_id", "month", name="stock_grades_pkey"
        ),
    )

    simulation_id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    stock_id: Mapped[int] = mapped_column(Integer, primary_key=True)
    # O primeiro dia do mês em que a nota vale
    month: Mapped[datetime.date] = mapped_column(Date, primary_key=True)
    grade: Mapped[str] = mapped_column(
        _native_enum(CreditGrade, "credit_grade"), nullable=False
    )
    # Frações: 0,30 é uma oscilação de 30% ao ano, e 0,15 é 15% abaixo do pico de 12 meses
    volatility: Mapped[decimal.Decimal] = mapped_column(Numeric(20, 6), nullable=False)
    drawdown: Mapped[decimal.Decimal] = mapped_column(Numeric(20, 6), nullable=False)


class FundInvestorPools(Base):
    """O dinheiro dos investidores de fora da sala: um bolso por partida, comum às gestoras."""

    __tablename__ = "fund_investor_pools"
    __table_args__ = (
        ForeignKeyConstraint(
            ["simulation_id"],
            ["simulations.id"],
            ondelete="CASCADE",
            onupdate="CASCADE",
            name="fund_investor_pools_simulation_id_fkey",
        ),
        PrimaryKeyConstraint("simulation_id", name="fund_investor_pools_pkey"),
    )

    simulation_id: Mapped[int] = mapped_column(
        BigInteger, primary_key=True, autoincrement=False
    )
    # O que entrou, o que cada grupo de investidores tem aplicado em cotas e o que voltou além disso
    total: Mapped[decimal.Decimal] = mapped_column(Numeric(20, 6), nullable=False)
    used_growth: Mapped[decimal.Decimal] = mapped_column(Numeric(20, 6), nullable=False)
    used_income_any: Mapped[decimal.Decimal] = mapped_column(
        Numeric(20, 6), nullable=False
    )
    used_income_stock: Mapped[decimal.Decimal] = mapped_column(
        Numeric(20, 6), nullable=False
    )
    used_income_conservative: Mapped[decimal.Decimal] = mapped_column(
        Numeric(20, 6), nullable=False
    )
    returned: Mapped[decimal.Decimal] = mapped_column(Numeric(20, 6), nullable=False)
    # O aportado já contado no total, `{id do jogador: valor}`, com o valor em texto
    counted: Mapped[dict] = mapped_column(JSONB, nullable=False)


class StateOwnedStocks(Base):
    """A marcação da base: o ativo importado que o governo controla em toda partida nova."""

    __tablename__ = "state_owned_stocks"
    __table_args__ = (
        ForeignKeyConstraint(
            ["stock_id"],
            ["stocks.id"],
            ondelete="CASCADE",
            onupdate="CASCADE",
            name="state_owned_stocks_stock_id_fkey",
        ),
        PrimaryKeyConstraint("stock_id", name="state_owned_stocks_pkey"),
        CheckConstraint(
            "government_share > 0 AND government_share <= 1",
            name="state_owned_stocks_share_check",
        ),
        CheckConstraint("shares > 0", name="state_owned_stocks_shares_check"),
    )

    stock_id: Mapped[int] = mapped_column(Integer, primary_key=True)
    # Fatia do governo em fração: 0,5 é metade das ações
    government_share: Mapped[decimal.Decimal] = mapped_column(
        Numeric(6, 5), nullable=False
    )
    # Ações em circulação da empresa
    shares: Mapped[int] = mapped_column(BigInteger, nullable=False)
    # Nulo quando a empresa não tem preço a segurar
    lever: Mapped[str | None] = mapped_column(_native_enum(StateLever, "state_lever"))


class StateCompanies(Base):
    """Uma estatal numa partida: importada da marcação da base ou fundada pelo governo."""

    __tablename__ = "state_companies"
    __table_args__ = (
        ForeignKeyConstraint(
            ["simulation_id"],
            ["simulations.id"],
            ondelete="CASCADE",
            onupdate="CASCADE",
            name="state_companies_simulation_id_fkey",
        ),
        ForeignKeyConstraint(
            ["stock_id"],
            ["stocks.id"],
            ondelete="CASCADE",
            onupdate="CASCADE",
            name="state_companies_stock_id_fkey",
        ),
        PrimaryKeyConstraint("id", name="state_companies_pkey"),
        CheckConstraint(
            "government_share BETWEEN 0 AND 1",
            name="state_companies_government_share_check",
        ),
        # O que só a fundada tem
        CheckConstraint(
            f"(size IS NOT NULL) = (origin = '{StateCompanyOrigin.FOUNDED.value}')",
            name="state_companies_size_by_origin_check",
        ),
        CheckConstraint(
            f"num_nonnulls(mean_return, seed, founded_on) = (CASE WHEN origin = '{StateCompanyOrigin.FOUNDED.value}' THEN 3 ELSE 0 END)",
            name="state_companies_founding_by_origin_check",
        ),
        # A oferta abre na privatização e o desfecho vem só com a estatal privatizada
        CheckConstraint(
            f"(offer_opened_on IS NOT NULL) = ({_in('status', STATE_COMPANY_STATUSES_WITH_OFFER)})",
            name="state_companies_offer_by_status_check",
        ),
        CheckConstraint(
            f"num_nonnulls(privatized_on, proceeds) = (CASE WHEN status = '{StateCompanyStatus.PRIVATIZED.value}' THEN 2 ELSE 0 END)",
            name="state_companies_privatization_by_status_check",
        ),
        UniqueConstraint(
            "simulation_id", "stock_id", name="state_companies_simulation_stock_key"
        ),
        # Alvo da chave composta das reservas da oferta
        UniqueConstraint(
            "simulation_id", "id", name="state_companies_simulation_id_id_key"
        ),
    )

    id: Mapped[int] = _identity_key(BigInteger)
    simulation_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    stock_id: Mapped[int] = mapped_column(Integer, nullable=False)
    origin: Mapped[str] = mapped_column(
        _native_enum(StateCompanyOrigin, "state_company_origin"), nullable=False
    )
    government_share: Mapped[decimal.Decimal] = mapped_column(
        Numeric(6, 5), nullable=False
    )
    shares: Mapped[int] = mapped_column(BigInteger, nullable=False)
    # Nulo sem preço a segurar
    lever: Mapped[str | None] = mapped_column(_native_enum(StateLever, "state_lever"))
    # Só a fundada tem porte
    size: Mapped[str | None] = mapped_column(
        _native_enum(StateCompanySize, "state_company_size")
    )
    # Capital que o governo pôs na fundação; zero na importada
    invested: Mapped[decimal.Decimal] = mapped_column(
        Numeric(20, 6), nullable=False, server_default=text("0")
    )
    # Retorno anual médio e semente do sorteio do valor justo; nulos na importada, que segue a história
    mean_return: Mapped[decimal.Decimal | None] = mapped_column(Numeric(8, 6))
    seed: Mapped[int | None] = mapped_column(BigInteger)
    status: Mapped[str] = mapped_column(
        _native_enum(StateCompanyStatus, "state_company_status"), nullable=False
    )
    founded_on: Mapped[datetime.date | None] = mapped_column(Date)
    # Dia em que a oferta de privatização abriu
    offer_opened_on: Mapped[datetime.date | None] = mapped_column(Date)
    privatized_on: Mapped[datetime.date | None] = mapped_column(Date)
    # O que o governo recebeu pela fatia na privatização
    proceeds: Mapped[decimal.Decimal | None] = mapped_column(Numeric(20, 6))


class StateCompanyMonths(Base):
    """O mês de uma estatal: o valor justo, o lucro e o dividendo que foi ao Tesouro."""

    __tablename__ = "state_company_months"
    __table_args__ = (
        ForeignKeyConstraint(
            ["state_company_id"],
            ["state_companies.id"],
            ondelete="CASCADE",
            onupdate="CASCADE",
            name="state_company_months_state_company_id_fkey",
        ),
        PrimaryKeyConstraint(
            "state_company_id", "month", name="state_company_months_pkey"
        ),
    )

    state_company_id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    # Primeiro dia do mês
    month: Mapped[datetime.date] = mapped_column(Date, primary_key=True)
    fair_value: Mapped[decimal.Decimal] = mapped_column(Numeric(20, 6), nullable=False)
    profit: Mapped[decimal.Decimal] = mapped_column(Numeric(20, 6), nullable=False)
    treasury_dividend: Mapped[decimal.Decimal] = mapped_column(
        Numeric(20, 6), nullable=False
    )


class StateOfferReservations(Base):
    """A reserva de uma conta na oferta de privatização: quantas ações ela pede, sem gastar caixa."""

    __tablename__ = "state_offer_reservations"
    __table_args__ = (
        ForeignKeyConstraint(
            ["simulation_id", "state_company_id"],
            ["state_companies.simulation_id", "state_companies.id"],
            ondelete="CASCADE",
            onupdate="CASCADE",
            name="state_offer_reservations_state_company_fkey",
        ),
        ForeignKeyConstraint(
            ["simulation_id", "player_id"],
            ["players.simulation_id", "players.id"],
            ondelete="CASCADE",
            onupdate="CASCADE",
            name="state_offer_reservations_player_fkey",
        ),
        PrimaryKeyConstraint(
            "state_company_id", "player_id", name="state_offer_reservations_pkey"
        ),
        CheckConstraint("quantity > 0", name="state_offer_reservations_quantity_check"),
    )

    state_company_id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    simulation_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    # A conta que reserva: o jogador ou a gestora que ele comanda
    player_id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    quantity: Mapped[decimal.Decimal] = mapped_column(Numeric(20, 8), nullable=False)
    reserved_on: Mapped[datetime.date] = mapped_column(Date, nullable=False)


class SovereignFundFlows(Base):
    """Cada movimento entre o fundo e o Tesouro: aporte, venda e dividendo, com o dia em que aconteceu."""

    __tablename__ = "sovereign_fund_flows"
    __table_args__ = (
        ForeignKeyConstraint(
            ["simulation_id"],
            ["simulations.id"],
            ondelete="CASCADE",
            onupdate="CASCADE",
            name="sovereign_fund_flows_simulation_id_fkey",
        ),
        PrimaryKeyConstraint("id", name="sovereign_fund_flows_pkey"),
        # Cada aporte aprovado entra uma vez só
        UniqueConstraint(
            "simulation_id",
            "kind",
            "measure_id",
            name="sovereign_fund_flows_measure_key",
        ),
        CheckConstraint("amount > 0", name="sovereign_fund_flows_amount_check"),
    )

    id: Mapped[int] = _identity_key(BigInteger)
    simulation_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    day: Mapped[datetime.date] = mapped_column(Date, nullable=False)
    kind: Mapped[str] = mapped_column(
        _native_enum(SovereignFlowKind, "sovereign_flow_kind"), nullable=False
    )
    amount: Mapped[decimal.Decimal] = mapped_column(Numeric(20, 6), nullable=False)
    # A medida do aporte; nulo na venda e no dividendo
    measure_id: Mapped[int | None] = mapped_column(Integer)


class ProfessionStates(Base):
    """O estado da mecânica da profissão de um jogador numa partida: uma linha por jogador."""

    __tablename__ = "profession_states"
    __table_args__ = (
        ForeignKeyConstraint(
            ["simulation_id", "player_id"],
            ["players.simulation_id", "players.id"],
            ondelete="CASCADE",
            onupdate="CASCADE",
            name="profession_states_player_fkey",
        ),
        PrimaryKeyConstraint(
            "simulation_id", "player_id", name="profession_states_pkey"
        ),
    )

    simulation_id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    player_id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    # `MechanicState.model_dump(mode="json")` do tipo da profissão atual do jogador
    state: Mapped[dict] = mapped_column(JSONB, nullable=False)


class ProfessionPeriods(Base):
    """A profissão que o jogador exerce a partir de um dia; o período dura até o início do seguinte."""

    __tablename__ = "profession_periods"
    __table_args__ = (
        ForeignKeyConstraint(
            ["simulation_id", "player_id"],
            ["players.simulation_id", "players.id"],
            ondelete="CASCADE",
            onupdate="CASCADE",
            name="profession_periods_player_fkey",
        ),
        PrimaryKeyConstraint(
            "simulation_id", "player_id", "start_date", name="profession_periods_pkey"
        ),
    )

    simulation_id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    player_id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    start_date: Mapped[datetime.date] = mapped_column(Date, primary_key=True)
    profession: Mapped[str] = mapped_column(
        _native_enum(Profession, "profession"), nullable=False
    )


class RealEstateProperties(Base):
    """Os imóveis de um jogador Locador numa partida: uma linha por imóvel, o vendido incluído; o preço do dia e o aluguel em vigor saem da data de início da sala, do preço base e do contrato."""

    __tablename__ = "real_estate_properties"
    __table_args__ = (
        ForeignKeyConstraint(
            ["simulation_id", "player_id"],
            ["players.simulation_id", "players.id"],
            ondelete="CASCADE",
            onupdate="CASCADE",
            name="real_estate_properties_player_fkey",
        ),
        PrimaryKeyConstraint("id", name="real_estate_properties_pkey"),
        # Alvo da chave composta dos lançamentos do Locador
        UniqueConstraint(
            "simulation_id", "id", name="real_estate_properties_simulation_id_id_key"
        ),
        CheckConstraint(
            f"(sold_on IS NOT NULL) = (status = '{PropertyStatus.SOLD.value}')",
            name="real_estate_properties_sold_on_by_status_check",
        ),
        CheckConstraint(
            f"(vacant_since IS NOT NULL) = (status = '{PropertyStatus.VACANT.value}')",
            name="real_estate_properties_vacant_since_by_status_check",
        ),
        CheckConstraint(
            f"(sale_due IS NOT NULL) = (status = '{PropertyStatus.SELLING.value}')",
            name="real_estate_properties_sale_due_by_status_check",
        ),
        Index(
            "real_estate_properties_player_idx",
            "simulation_id",
            "player_id",
        ),
    )

    id: Mapped[int] = _identity_key(BigInteger)
    simulation_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    player_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    size: Mapped[str] = mapped_column(
        _native_enum(PropertySize, "property_size"), nullable=False
    )
    name: Mapped[str] = mapped_column(Text, nullable=False)
    # O preço do imóvel na data de início da sala: o do dia sai dele vezes o IVG-R acumulado
    base_price: Mapped[decimal.Decimal] = mapped_column(Numeric(20, 6), nullable=False)
    # O mês da oferta de que o imóvel saiu; nulo nos imóveis iniciais
    offer_month: Mapped[datetime.date | None] = mapped_column(Date)
    # O aluguel fixado na assinatura do contrato; o IGP-M o reajusta a cada 12 meses do contrato
    contract_rent: Mapped[decimal.Decimal] = mapped_column(
        Numeric(20, 6), nullable=False
    )
    contract_start: Mapped[datetime.date] = mapped_column(Date, nullable=False)
    status: Mapped[str] = mapped_column(
        _native_enum(PropertyStatus, "property_status"), nullable=False
    )
    # Desde quando está vago; nulo fora da vacância
    vacant_since: Mapped[datetime.date | None] = mapped_column(Date)
    # O dia em que a venda pedida conclui; nulo fora da venda
    sale_due: Mapped[datetime.date | None] = mapped_column(Date)
    # O dia em que a venda concluiu; só o imóvel vendido tem
    sold_on: Mapped[datetime.date | None] = mapped_column(Date)
