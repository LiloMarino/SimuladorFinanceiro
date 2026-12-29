from datetime import date
from decimal import Decimal
from typing import Literal, NotRequired, TypedDict
from uuid import UUID

from pydantic import ConfigDict, Field

from backend.core.dto.base import BaseDTO
from backend.core.enum import (
    OrderType,
    SignalLineStyle,
    SignalPane,
    StrategyAction,
    StrategyGroup,
    StrategyKey,
    StrategyLogKind,
    StrategyOrderStatus,
    StrategyParamKind,
    StrategyPresetLevel,
    StrategyView,
    TargetKind,
)


class AssetTargetDTO(TypedDict):
    """Um alvo da carteira: o instrumento e a meta dele em % inteira. É um dicionário puro, o mesmo JSON que o registro da estratégia grava; sem `kind`, o alvo é uma ação."""

    __pydantic_config__ = ConfigDict(extra="forbid")  # type: ignore[misc]

    target_pct: int
    kind: NotRequired[TargetKind]
    # Só no alvo de ação
    ticker: NotRequired[str]
    # Só no alvo de ações pela regra: a regra (um valor de `AssetRule`, a Lista própria fora) e o tamanho da lista
    rule: NotRequired[str]
    count: NotRequired[int]


# Valor de um parâmetro: chave liga/desliga, número (dias, percentual), um ticker, uma lista de tickers ou uma lista de alvos
type StrategyParamValue = bool | int | str | list[str] | list[AssetTargetDTO]


class StrategyParamOptionDTO(BaseDTO):
    """Uma opção de um parâmetro de escolha: o valor guardado e o que o jogador lê."""

    value: str
    label: str
    # A descrição curta ao lado da opção
    summary: str
    # O critério em português claro, com um exemplo numérico; vem nas opções que a tela explica numa dica
    hint: str | None = None


class StrategyParamDTO(BaseDTO):
    key: str
    label: str
    kind: StrategyParamKind
    default: StrategyParamValue
    min: int | None = None
    max: int | None = None
    unit: str | None = None
    # Como o parâmetro muda o que a estratégia faz
    hint: str
    # A chave (boolean ou escolha) que libera este parâmetro; nulo vale sempre
    enabled_by: str | None = None
    # Com `enabled_by` numa escolha, os valores dela em que este parâmetro vale
    enabled_when: list[str] | None = None
    # Em `choice`, as opções que o jogador escolhe
    options: list[StrategyParamOptionDTO] | None = None
    # Em `targets`, a regra e o tamanho da lista do alvo "ações pela regra"
    rule_param: "StrategyParamDTO | None" = None
    count_param: "StrategyParamDTO | None" = None


class BotTickerDTO(BaseDTO):
    ticker: str
    # Nome da empresa, que a busca das ações da estratégia também olha
    name: str


class StrategyPresetDTO(BaseDTO):
    """Um conjunto completo de parâmetros da estratégia, com o nível e a nota que a medição deu a ele."""

    # Estável: a mesma chave do catálogo (`rsi.default`)
    key: str
    name: str
    # Todos os parâmetros da estratégia já resolvidos para a data: é o que o formulário mostra ao escolher o preset
    params: dict[str, StrategyParamValue]
    level: StrategyPresetLevel
    # 10 vale render igual ao 100% CDI; 18 é terminar com 80% a mais no futuro do meio; sem teto
    score: float
    # A faixa onde a nota cai em 95 de 100 medições em outros 100 futuros
    score_low: float
    score_high: float


class StrategyBotNameDTO(BaseDTO):
    """Um nome sugerido para o bot e os parâmetros que ele exige; vazio serve a qualquer um."""

    name: str
    params: dict[str, str]


class StrategyInfoDTO(BaseDTO):
    key: str
    name: str
    # Nomes sugeridos para o bot que joga esta estratégia
    bot_names: list[StrategyBotNameDTO]
    # Uma linha, para a lista
    summary: str
    # A regra completa, para o detalhe
    description: str
    group: StrategyGroup
    # O bloco do detalhe: gráfico do sinal, ranking, alocação ou nenhum
    view: StrategyView
    # Explicação do termo técnico que a regra usa; nulo quando não há
    term_hint: str | None
    # Aceita alavancar com crédito: traz os parâmetros "Alavancar" e "Dívida-alvo"
    supports_leverage: bool
    params: list[StrategyParamDTO]
    # Os presets da estratégia, da maior nota para a menor
    presets: list[StrategyPresetDTO]


class StrategyActiveDTO(BaseDTO):
    key: StrategyKey
    params: dict[str, StrategyParamValue]
    # Dia da partida em que o jogador ligou esta estratégia
    since: date


class StrategyErrorDTO(BaseDTO):
    strategy_key: StrategyKey | None
    error_date: date
    # A causa em português
    message: str
    # Rastro técnico do erro, para copiar e investigar
    traceback: str | None
    seen: bool


class StrategyLastOrderDTO(BaseDTO):
    action: StrategyAction
    ticker: str | None
    asset_name: str | None
    quantity: Decimal | None
    price: Decimal | None
    annual_rate: Decimal | None
    term_months: int | None
    loan_number: int | None
    order_date: date
    order_type: OrderType | None


class StrategyPanelDTO(BaseDTO):
    """O que a estratégia fez desde que o jogador a ligou."""

    orders_total: int
    executed: int
    partial: int
    open: int
    canceled: int
    refused: int
    # Retorno do patrimônio sem os aportes, e o Ibovespa no mesmo período (0.0382 = +3,82%)
    return_pct: Decimal | None
    ibov_pct: Decimal | None
    last_order: StrategyLastOrderDTO | None


class MyStrategyDTO(BaseDTO):
    # Nulo é o modo manual
    active: StrategyActiveDTO | None
    # Presente quando a última coisa que aconteceu foi um erro que devolveu ao manual
    error: StrategyErrorDTO | None
    # A partida foi retomada com a estratégia ligada
    resumed: bool
    # Ordens abertas do jogador no mercado, canceladas ao ligar, trocar ou desligar
    open_orders: int
    panel: StrategyPanelDTO | None


class SetStrategyRequestDTO(BaseDTO):
    # Nulo volta ao manual
    key: str | None
    params: dict[str, StrategyParamValue] = Field(default_factory=dict)


class SignalRequestDTO(BaseDTO):
    params: dict[str, StrategyParamValue]
    ticker: str
    # As linhas da configuração salva, pedidas ao lado das do rascunho: cada uma tem o seu aviso
    saved: bool = False


class SignalPointDTO(BaseDTO):
    date: date
    value: float


class SignalLineDTO(BaseDTO):
    key: str
    label: str
    # Como a linha é desenhada e em qual painel
    style: SignalLineStyle
    pane: SignalPane
    points: list[SignalPointDTO]


class SignalLevelDTO(BaseDTO):
    """Linha horizontal do oscilador, como o 30 e o 70 do IFR."""

    value: float
    label: str


class SignalMarkerDTO(BaseDTO):
    date: date
    side: Literal["buy", "sell"]


class SignalDTO(BaseDTO):
    """O que a estratégia olha num ativo: as linhas do gráfico e onde ela compraria e venderia."""

    # Erros por campo, em português; com erro não há linhas
    errors: dict[str, str]
    lines: list[SignalLineDTO]
    levels: list[SignalLevelDTO]
    markers: list[SignalMarkerDTO]
    # Dias de histórico que o ativo tem e quantos a estratégia pede
    available_days: int
    needed_days: int


class StrategyViewRequestDTO(BaseDTO):
    params: dict[str, StrategyParamValue]


class RankingRowDTO(BaseDTO):
    ticker: str
    name: str
    # Retorno dos últimos 252 pregões (0.18 = +18%); nulo sem histórico para o cálculo
    return_12m: Decimal | None
    # Está entre as que a estratégia fica
    selected: bool


class RankingViewDTO(BaseDTO):
    """As ações da lista da mais para a menos valorizada em 12 meses."""

    rows: list[RankingRowDTO]
    # Primeiro dia do mês da próxima troca
    next_switch: date
    # Pregões de histórico que o cálculo pede
    needed_days: int


class ThermometerVotesDTO(BaseDTO):
    """O voto de cada indicador, de -1 (vender) a +1 (comprar)."""

    rsi: float
    # Preço contra a média de 200 dias
    trend: float
    bollinger: float
    macd: float


class ThermometerRowDTO(BaseDTO):
    ticker: str
    name: str
    # Média dos quatro votos; nulo na ação sem os 200 pregões da média longa, que não vota
    score: float | None
    votes: ThermometerVotesDTO | None
    # O que a nota pede hoje diante dos limites: comprar, vender ou esperar; nulo sem nota
    verdict: Literal["buy", "hold", "sell"] | None
    # A ação já está na carteira
    held: bool


class ThermometerViewDTO(BaseDTO):
    """As ações da lista da maior para a menor nota do termômetro."""

    rows: list[ThermometerRowDTO]
    # Nota a partir da qual compra e abaixo da qual vende (0.3 = +0,30)
    buy_limit: float
    sell_limit: float
    # Pregões de histórico que o cálculo pede
    needed_days: int


class AllocationItemDTO(BaseDTO):
    label: str
    value: Decimal
    # Percentuais da carteira da estratégia (60.0 = 60%)
    current_pct: Decimal
    target_pct: Decimal
    # Atual menos meta, em pontos percentuais
    deviation_pp: Decimal


class AllocationViewDTO(BaseDTO):
    """A carteira da estratégia contra a meta e o que ela faria hoje."""

    items: list[AllocationItemDTO]
    # Desvio máximo de um item, em pontos percentuais
    limit_pp: int
    # Raiz da soma dos quadrados dos desvios de todos os itens, e o limite dela, em pontos percentuais
    imbalance_pp: Decimal
    imbalance_limit_pp: int
    # Existe oferta de renda fixa de liquidez diária para receber o dinheiro
    has_liquid_offer: bool
    # As ordens que ela mandaria hoje, com o motivo de cada uma
    today: list[str]


class StrategyViewDTO(BaseDTO):
    """O bloco do detalhe que depende da carteira do jogador."""

    # Erros por campo, em português; com erro não há bloco
    errors: dict[str, str]
    ranking: RankingViewDTO | None
    allocation: AllocationViewDTO | None
    thermometer: ThermometerViewDTO | None = None


class StrategyLogRowDTO(BaseDTO):
    id: int
    event_date: date
    kind: StrategyLogKind
    strategy_key: StrategyKey | None
    strategy_name: str | None
    action: StrategyAction | None
    ticker: str | None
    asset_name: str | None
    quantity: Decimal | None
    price: Decimal | None
    order_type: OrderType | None
    reason: str | None
    status: StrategyOrderStatus | None
    # Por que o mercado ou o caixa recusou a ordem
    detail: str | None
    # Nas linhas de empréstimo, o valor fica em `price` e `quantity` é nula; aqui, o juro e o prazo do contrato (contratação) e o número do empréstimo (amortização e quitação)
    annual_rate: Decimal | None = None
    term_months: int | None = None
    loan_number: int | None = None


class StrategyLogPageDTO(BaseDTO):
    items: list[StrategyLogRowDTO]
    total: int


class StrategyOrderLineDTO(BaseDTO):
    action: StrategyAction
    ticker: str | None
    asset_name: str | None
    quantity: Decimal | None
    price: Decimal | None
    status: StrategyOrderStatus
    reason: str | None
    asset_uuid: UUID | None = None
    annual_rate: Decimal | None = None
    term_months: int | None = None
    loan_number: int | None = None
