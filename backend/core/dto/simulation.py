from datetime import date, datetime
from decimal import Decimal

from pydantic import Field, model_validator

from backend.core.dto.backtest import BacktestProgressDTO
from backend.core.dto.bank import MAX_BOT_BANKS
from backend.core.dto.base import BaseDTO
from backend.core.dto.company import MAX_BOT_COMPANIES
from backend.core.dto.fund import (
    DEFAULT_MAX_MANAGEMENT_FEE,
    DEFAULT_MAX_PERFORMANCE_FEE,
)
from backend.core.dto.life import (
    LifeEventTypes,
    LifeFrequenciesDTO,
    default_life_events,
)
from backend.core.enum import (
    ComputerDifficulty,
    GameType,
    GovernmentIntensity,
    InitialAccount,
    PlayerGrouping,
    SalaryMode,
    SelicControl,
    SimulationStatus,
    TeamNaming,
    VictoryCriterion,
)
from backend.core.periods import MONTHS_PER_YEAR

GOVERNMENT_MIN_YEARS = 5

# O ano eleitoral real: 2002, 2006, 2010...
ELECTION_YEAR_REMAINDER = 2
ELECTION_YEAR_CYCLE = 4
ELECTION_MONTH = 10


def _first_october_sunday(year: int) -> date:
    first = date(year, ELECTION_MONTH, 1)
    return first.replace(day=1 + (6 - first.weekday()) % 7)


def fit_first_election(
    start_date: date, end_date: date, first_election: date | None
) -> date | None:
    """
    A data da primeira eleição acompanhando a janela da partida: dentro de
    (início, fim] ela fica como está; fora, vai para o primeiro domingo de outubro
    do primeiro ano eleitoral real que cai nessa janela. Sem ano eleitoral dentro,
    a data fica como está e a validação do governo a recusa.
    """
    if first_election is None or start_date < first_election <= end_date:
        return first_election
    for year in range(start_date.year, end_date.year + 1):
        if year % ELECTION_YEAR_CYCLE != ELECTION_YEAR_REMAINDER:
            continue
        sunday = _first_october_sunday(year)
        if start_date < sunday <= end_date:
            return sunday
    return first_election


def validate_government(
    *,
    game_type: GameType,
    player_grouping: PlayerGrouping,
    government_enabled: bool,
    start_date: date,
    end_date: date,
    first_election: date | None,
    selic_control: SelicControl = SelicControl.AUTONOMOUS,
    government_intensity: GovernmentIntensity = GovernmentIntensity.REAL,
) -> None:
    """As regras da expansão Governo & Política; valem igual para o DTO e para a requisição."""
    if game_type is GameType.POLITICAL and not government_enabled:
        raise ValueError("A vitória política exige a expansão Governo & Política.")
    if selic_control is SelicControl.GOVERNMENT and not government_enabled:
        raise ValueError(
            "A Selic nas mãos do governo exige a expansão Governo & Política."
        )
    if government_intensity is not GovernmentIntensity.REAL and not government_enabled:
        raise ValueError(
            "A intensidade do governo exige a expansão Governo & Política."
        )
    if not government_enabled:
        return
    if game_type is GameType.POLITICAL and player_grouping is PlayerGrouping.TEAMS:
        raise ValueError("A vitória política exige o modo individual.")
    if end_date < _add_years(start_date, GOVERNMENT_MIN_YEARS):
        raise ValueError(
            f"A expansão Governo & Política exige uma partida de {GOVERNMENT_MIN_YEARS} anos ou mais."
        )
    if first_election is None:
        raise ValueError("Escolha a data da primeira eleição.")
    if not start_date < first_election <= end_date:
        raise ValueError("A primeira eleição precisa cair dentro da partida.")


def validate_funds(
    *,
    game_type: GameType,
    funds_enabled: bool,
) -> None:
    """As regras da expansão Gestoras; valem igual para o DTO e para a requisição."""
    if game_type is not GameType.FUND_TAKEOVER:
        return
    if not funds_enabled:
        raise ValueError("A vitória por aquisição hostil exige a expansão Gestoras.")


def validate_goal(
    *,
    game_type: GameType,
    goal_net_worth: Decimal,
    starting_cash: Decimal,
) -> None:
    """A regra da corrida à meta; vale igual para o DTO e para a requisição."""
    if game_type is GameType.GOAL_RACE and goal_net_worth <= starting_cash:
        raise ValueError("A meta precisa ser maior que o saldo inicial.")


def validate_life(
    *,
    game_type: GameType,
    life_enabled: bool,
    monthly_salary: Decimal,
    monthly_expense: Decimal,
) -> None:
    """As regras da expansão Vida e profissão; valem igual para o DTO e para a requisição."""
    if game_type.has_independence_goal and not life_enabled:
        raise ValueError(
            "A vitória por viver de renda exige a expansão Vida e profissão."
        )
    if life_enabled and (monthly_salary <= 0 or monthly_expense <= 0):
        raise ValueError("Salário e despesa mensais precisam ser maiores que zero.")


def validate_independence(
    *,
    game_type: GameType,
    monthly_expense: Decimal,
    withdrawal_rate: Decimal,
    starting_cash: Decimal,
) -> None:
    """A meta do viver de renda; vale igual para o DTO e para a requisição."""
    if not game_type.has_independence_goal:
        return
    goal = MONTHS_PER_YEAR * monthly_expense / withdrawal_rate
    if goal <= starting_cash:
        raise ValueError(
            "A meta de independência (12 x a despesa ÷ a taxa de retirada) "
            "precisa ser maior que o saldo inicial."
        )


def _add_years(day: date, years: int) -> date:
    try:
        return day.replace(year=day.year + years)
    except ValueError:
        # 29 de fevereiro num ano sem ele
        return day.replace(year=day.year + years, day=28)


class SimulationSettingsDTO(BaseDTO):
    name: str
    start_date: date
    end_date: date
    starting_cash: Decimal = Field(gt=0)
    monthly_contribution: Decimal = Field(ge=0)
    price_impact_enabled: bool
    price_impact_k: float = Field(ge=0)
    price_impact_decay_days: int = Field(ge=1)
    # O jornal publica rumores de 3 a 10 pregões antes de um fato; independe das ajudas de tela
    rumors_enabled: bool = False
    # Só decide a partida na Clássica; nos outros tipos vence quem chega à meta
    victory_criterion: VictoryCriterion
    game_type: GameType
    # Patrimônio-alvo da corrida à meta
    goal_net_worth: Decimal = Field(gt=0)
    # Expansão Vida e profissão: o salário e a despesa do mês tomam o lugar do aporte;
    # trava quando a partida começa
    life_enabled: bool = False
    # O salário e a despesa do mês, os imprevistos por ano e, no viver de renda, a
    # fração retirada por ano que dá a meta (12 x despesa / taxa)
    monthly_salary: Decimal = Field(ge=0)
    monthly_expense: Decimal = Field(ge=0)
    unexpected_per_year: int = Field(ge=0, le=52)
    # Os tipos de imprevisto: valor e liga/desliga de cada um
    life_events: LifeEventTypes = Field(default_factory=default_life_events)
    # O quanto cada família de imprevistos sai; ausente, tudo em Normal
    life_frequencies: LifeFrequenciesDTO = Field(default_factory=LifeFrequenciesDTO)
    withdrawal_rate: Decimal = Field(ge=Decimal("0.01"), le=Decimal("0.10"))
    inflation_adjusted: bool
    # Com a vida ligada: o mesmo salário para todos ou uma profissão para cada jogador
    salary_mode: SalaryMode = SalaryMode.EQUAL
    player_grouping: PlayerGrouping = PlayerGrouping.INDIVIDUAL
    team_naming: TeamNaming = TeamNaming.COLOR
    # Ajudas da renda fixa: desligadas, o servidor omite os campos que dão a resposta
    show_equivalent_rate: bool = True
    show_maturity_projection: bool = True
    # Dicas de análise técnica no gráfico: padrões de vela e legendas dos indicadores
    show_chart_hints: bool = True
    # Operações alavancadas: o aluguel anual que o vendido paga, o que o doador recebe e o
    # acréscimo, em pontos ao ano, que a margem soma à SELIC
    short_rental_rate: Decimal = Field(
        default=Decimal("0.03"), ge=0, le=1, decimal_places=4
    )
    lending_income_rate: Decimal = Field(
        default=Decimal("0.01"), ge=0, le=1, decimal_places=4
    )
    margin_spread: Decimal = Field(
        default=Decimal("0.04"), ge=0, le=Decimal("0.20"), decimal_places=4
    )
    # Opções e contratos futuros
    derivatives_enabled: bool = False
    # Expansão Governo & Política: trava quando a partida começa
    government_enabled: bool = False
    # Expansão Gestoras: trava quando a partida começa
    funds_enabled: bool = False
    # Expansão Banco: trava quando a partida começa
    bank_enabled: bool = False
    # Quantos bots da sala fundam banco no segundo mês
    bot_banks: int = Field(default=0, ge=0, le=MAX_BOT_BANKS)
    # Expansão Empresas: trava quando a partida começa
    company_enabled: bool = False
    # Quantos bots da sala fundam empresa
    bot_companies: int = Field(default=0, ge=0, le=MAX_BOT_COMPANIES)
    # Os tetos das taxas que o gestor escolhe: administração e performance, por ano
    fund_max_management_fee: Decimal = Field(
        default=DEFAULT_MAX_MANAGEMENT_FEE, ge=0, le=1, decimal_places=4
    )
    fund_max_performance_fee: Decimal = Field(
        default=DEFAULT_MAX_PERFORMANCE_FEE, ge=0, le=1, decimal_places=4
    )
    # Vitória por aquisição hostil: meses em que a assembleia de troca de gestor não abre,
    # a contar do início da partida
    fund_grace_months: int = Field(default=12, ge=1, le=120)
    # Fração mínima das cotas de cada gestora que fica com o mercado ao fim da carência
    fund_min_market_share: Decimal = Field(
        default=Decimal("0.50"),
        ge=Decimal("0.10"),
        le=Decimal("0.90"),
        decimal_places=4,
    )
    # O formador de mercado paga o que compra nas emissões e nas ofertas de abertura com o dinheiro
    # dos investidores, finito e comum às gestoras; desligada, ele compra sem limite
    fund_investor_pool_enabled: bool = True
    # Data do 1º turno da primeira eleição; as seguintes caem a cada 4 anos
    first_election: date | None = None
    computer_difficulty: ComputerDifficulty = ComputerDifficulty.NORMAL
    # A pesquisa eleitoral mostra cada número com a margem de erro, sorteada pela semente
    poll_margin: bool = True
    # A conta do governo na largada: a jogável parte de números redondos, a realista da tabela do ano
    initial_account: InitialAccount = InitialAccount.PLAYABLE
    # Quem decide a SELIC: o Banco Central autônomo ou o presidente, nas reuniões do Copom
    selic_control: SelicControl = SelicControl.AUTONOMOUS
    # O tamanho do efeito de cada medida do governo na economia; só a Real destrava conquistas
    government_intensity: GovernmentIntensity = GovernmentIntensity.REAL

    @property
    def is_fund_takeover(self) -> bool:
        """Aquisição hostil: toda a carteira entra na gestora e perder a assembleia elimina o dono."""
        return self.game_type is GameType.FUND_TAKEOVER

    @property
    def is_takeover_teams(self) -> bool:
        """Aquisição hostil em equipes: a equipe é a gestora, com o fundador e os co-gestores do lobby."""
        return self.is_fund_takeover and self.player_grouping is PlayerGrouping.TEAMS

    @property
    def uses_professions(self) -> bool:
        """Cada jogador escolhe a profissão: com a vida ligada e o modo de profissões."""
        return self.life_enabled and self.salary_mode is SalaryMode.PROFESSIONS

    @property
    def expert_mode(self) -> bool:
        """Modo Especialista: todas as ajudas escondidas."""
        return not (
            self.show_equivalent_rate
            or self.show_maturity_projection
            or self.show_chart_hints
        )

    @model_validator(mode="after")
    def validate_rules(self):
        if self.start_date > self.end_date:
            raise ValueError("Data de início deve ser antes da data de fim.")
        validate_government(
            game_type=self.game_type,
            player_grouping=self.player_grouping,
            government_enabled=self.government_enabled,
            start_date=self.start_date,
            end_date=self.end_date,
            first_election=self.first_election,
            selic_control=self.selic_control,
            government_intensity=self.government_intensity,
        )
        validate_funds(
            game_type=self.game_type,
            funds_enabled=self.funds_enabled,
        )
        if self.lending_income_rate > self.short_rental_rate:
            raise ValueError(
                "O aluguel recebido por quem empresta não pode passar do aluguel pago por quem vende a descoberto."
            )
        validate_goal(
            game_type=self.game_type,
            goal_net_worth=self.goal_net_worth,
            starting_cash=self.starting_cash,
        )
        validate_life(
            game_type=self.game_type,
            life_enabled=self.life_enabled,
            monthly_salary=self.monthly_salary,
            monthly_expense=self.monthly_expense,
        )
        validate_independence(
            game_type=self.game_type,
            monthly_expense=self.monthly_expense,
            withdrawal_rate=self.withdrawal_rate,
            starting_cash=self.starting_cash,
        )
        return self


class SimulationDTO(SimulationSettingsDTO):
    id: int


class SimulationSummaryDTO(SimulationSettingsDTO):
    id: int
    # Partida só de bots, rodada pelo host: a lista de salvas a separa das partidas
    is_backtest: bool
    created_at: datetime
    last_simulated_at: datetime


class SimulationResultDTO(BaseDTO):
    """O ranking de uma simulação até o último dia gravado, guardado para a lista."""

    # Fora da Clássica, o líder chegou na meta e a simulação terminou
    leader_reached_goal: bool
    players_count: int
    # Apelido do líder; em equipes, o nome da equipe líder
    leader_name: str | None
    # Colocação de cada jogador por apelido (a da equipe dele, em equipes)
    positions: dict[str, int]
    # Aquisição hostil: restou um único jogador ativo, que vence, e a simulação terminou
    last_standing: bool = False


class SavedSimulationDTO(SimulationSummaryDTO):
    resume_from: date | None
    status: SimulationStatus
    players_count: int
    # Apelido do vencedor; em equipes, o nome da equipe vencedora
    winner_nickname: str | None
    # Quem lidera até o último dia gravado, com a simulação terminada ou não; mesma forma do vencedor
    leader_nickname: str | None
    # Colocação de quem pede a lista (a da equipe dele, em equipes); None quando não jogou essa partida
    my_position: int | None
    # Quem está na sala, nunca jogou essa partida e não cabe nela; vazio quando dá para selecionar
    room_overflow: list[str]


class PriceImpactPointDTO(BaseDTO):
    day: int
    impact: float


class PriceImpactPreviewDTO(BaseDTO):
    volume_share: float
    first_day_impact: float
    curve: list[PriceImpactPointDTO]


class SimulationStatusResponse(BaseDTO):
    active: bool
    simulation: SimulationDTO | None = None
    # O backtest que roda: para a sala não é partida (`active` fica falso), e este
    # campo leva o andamento dele
    backtest: BacktestProgressDTO | None = None
