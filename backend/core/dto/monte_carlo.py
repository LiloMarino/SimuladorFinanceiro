from datetime import datetime
from decimal import Decimal

from pydantic import Field, field_validator

from backend.core.dto.backtest import BacktestParticipantDTO
from backend.core.dto.base import NAME_MAX_LENGTH, BaseDTO
from backend.core.enum import BacktestPriceImpact
from backend.core.player_colors import MAX_PLAYERS

# O 100% CDI entra sozinho em toda rodada, com cadeira própria
REFERENCE_NICKNAME = "100% CDI"
MAX_ROUND_PARTICIPANTS = MAX_PLAYERS - 1
MIN_FUTURES = 10
MAX_FUTURES = 200
# Os futuros padrão são as sementes 1..N; os novos partem de um sorteio daqui em diante
DEFAULT_SEED_START = 1
NEW_SEED_FLOOR = 1_000_000
NEW_SEED_CEILING = 2**40


class MonteCarloConfigDTO(BaseDTO):
    """O que o host escolhe para uma rodada: as estratégias, o prazo de cada futuro e quantos futuros."""

    name: str = Field(min_length=1, max_length=NAME_MAX_LENGTH)
    years: int = Field(ge=1)
    future_count: int = Field(ge=MIN_FUTURES, le=MAX_FUTURES)
    # Falso: futuros padrão (sementes 1..N, os mesmos em toda rodada); verdadeiro: sementes nunca usadas
    new_futures: bool
    starting_cash: Decimal = Field(gt=0)
    monthly_contribution: Decimal = Field(ge=0)
    price_impact: BacktestPriceImpact
    participants: list[BacktestParticipantDTO] = Field(
        min_length=1, max_length=MAX_ROUND_PARTICIPANTS
    )
    # Quantos futuros correm ao mesmo tempo; nulo é o automático. O limite de cima são os núcleos do computador, conferidos ao iniciar
    processes: int | None = Field(default=None, ge=1)

    @field_validator("price_impact")
    @classmethod
    def validate_price_impact(cls, value: BacktestPriceImpact) -> BacktestPriceImpact:
        if value not in (BacktestPriceImpact.OFF, BacktestPriceImpact.REALISTIC):
            raise ValueError("A rodada usa o impacto de preço desligado ou o realista.")
        return value


class MonteCarloSetupDTO(BaseDTO):
    # O maior prazo de futuro que o gerador cobre
    max_years: int
    suggested_name: str
    min_futures: int
    max_futures: int
    max_participants: int
    # Os núcleos do computador: o teto da escolha manual de processos
    cores: int
    # Quantos processos o automático usa, sem contar o limite de um por futuro
    auto_processes: int
    # A memória total do computador, em MB
    total_memory_mb: int
    # Memória de um processo, em MB: base + cada ano do futuro * (por_ano + estratégias * por_estratégia_ano)
    process_memory_base_mb: float
    process_memory_per_year_mb: float
    process_memory_per_strategy_year_mb: float
    # A configuração com que o formulário abre: a da rodada salva pedida ou a da última rodada iniciada; nula sem nenhuma
    config: MonteCarloConfigDTO | None


class MonteCarloOutcomeDTO(BaseDTO):
    """O resultado de um participante em um dos futuros: o patrimônio final e quanto rendeu sobre o aportado."""

    net_worth: Decimal
    # Fração: 0.35 é +35% sobre saldo inicial mais aportes
    return_on_contributed: float


class MonteCarloSummaryDTO(BaseDTO):
    """O consolidado de um participante nos N futuros."""

    nickname: str
    color: str
    is_reference: bool
    # Nos futuros em que o patrimônio final passou o do 100% CDI; nulo no próprio 100% CDI
    wins: int | None
    futures: int
    # Mediana do patrimônio final ÷ patrimônio do 100% CDI no mesmo futuro; nula no próprio 100% CDI
    median_ratio: float | None
    worst: MonteCarloOutcomeDTO
    median: MonteCarloOutcomeDTO
    best: MonteCarloOutcomeDTO


class MonteCarloProgressDTO(BaseDTO):
    name: str
    years: int
    future_count: int
    new_futures: bool
    done_futures: int
    elapsed_seconds: float
    # Média por futuro já feito vezes os futuros que faltam; nulo antes do primeiro futuro
    seconds_left: float | None
    cancelling: bool
    # O consolidado dos futuros prontos até o último aviso; nulo com menos de três
    partial: list[MonteCarloSummaryDTO] | None


class MonteCarloStatusDTO(BaseDTO):
    progress: MonteCarloProgressDTO | None
    participants: list[BacktestParticipantDTO]


class MonteCarloEndedEventDTO(BaseDTO):
    # "completed", "cancelled" ou "error"
    reason: str
    run_id: int | None
    message: str | None


class MonteCarloRunDTO(BaseDTO):
    """Uma rodada salva: a configuração e o consolidado por participante."""

    id: int
    name: str
    created_at: datetime
    years: int
    price_impact: BacktestPriceImpact
    starting_cash: Decimal
    monthly_contribution: Decimal
    seed_start: int
    future_count: int
    new_futures: bool
    participants: list[BacktestParticipantDTO]
    summary: list[MonteCarloSummaryDTO]
