from __future__ import annotations

from dataclasses import dataclass, field
from decimal import Decimal
from typing import ClassVar

import pandas as pd

from backend.core.dto.strategy import (
    AllocationViewDTO,
    AssetTargetDTO,
    RankingViewDTO,
    SignalLevelDTO,
    SignalLineDTO,
    SignalMarkerDTO,
    StrategyParamOptionDTO,
    StrategyParamValue,
    ThermometerViewDTO,
)
from backend.core.enum import (
    AssetRule,
    StrategyGroup,
    StrategyKey,
    StrategyParamKind,
    StrategyView,
    TargetKind,
)
from backend.core.professions import Expansion
from backend.core.utils import format_money
from backend.features.strategy.context import StrategyContext

# Ações que uma estratégia pode operar de uma vez
MAX_TICKERS = 30
# O tamanho da lista que uma regra de escolha de ações aceita
MIN_COUNT = 3
MAX_COUNT = 15
# As metas de uma lista de alvos somam, no máximo, a carteira inteira
MAX_TARGETS_SUM = 100
# Pregões desenhados no gráfico do sinal (cerca de um ano)
CHART_DAYS = 252


@dataclass(frozen=True)
class ParamSpec:
    """Um parâmetro que o jogador ajusta: o que é, a faixa que vale e o padrão."""

    key: str
    label: str
    kind: StrategyParamKind
    hint: str
    # Nulo no padrão de `tickers`, que é calculado para a partida ao ligar. Em
    # `ticker` é o ativo preferido, que cede à ação mais negociada quando a
    # partida não o tem; em `targets`, são os alvos preferidos, e o de uma ação
    # que a partida não tem cede à mais negociada que ainda não é alvo.
    default: bool | int | str | list[AssetTargetDTO] | None = None
    # Em `targets`, a faixa da meta de cada alvo
    min: int | None = None
    max: int | None = None
    unit: str | None = None
    # A chave (boolean ou escolha) que libera este parâmetro: o boolean precisa
    # estar ligado e a escolha, num dos valores de `enabled_when`
    enabled_by: str | None = None
    enabled_when: tuple[str, ...] | None = None
    # Em `choice`, as opções que o jogador escolhe; `default` é o valor de uma delas
    options: tuple[StrategyParamOptionDTO, ...] | None = None
    # Só faz efeito onde há cota de gestora; ausente, vale o padrão, e a busca de
    # presets, que joga sem as expansões, fica sem ele
    funds_only: bool = False


# Os dois parâmetros que toda estratégia com `supports_leverage` recebe da base
LEVERAGE_KEY = "leverage"
TARGET_DEBT_KEY = "target_debt"
LEVERAGE_PARAMS = (
    ParamSpec(
        key=LEVERAGE_KEY,
        label="Alavancar",
        kind=StrategyParamKind.BOOLEAN,
        default=False,
        hint=(
            "Liga o crédito: o automático toma empréstimo até a dívida-alvo e investe "
            "esse dinheiro quando o Ibovespa sobe 2% acima da média dos últimos 200 "
            "pregões; quando ele cai 2% abaixo da média, vende ações, quita a dívida e "
            "volta a investir só o patrimônio. Entre os dois, fica como estava. "
            "Alavancar amplia ganhos e perdas, e o juro do "
            "empréstimo entra na conta: com patrimônio de R$ 100.000 e dívida de "
            "R$ 20.000, uma queda de 10% na carteira (R$ 120.000) tira R$ 12.000, e o "
            "patrimônio cai 12%, para R$ 88.000."
        ),
    ),
    ParamSpec(
        key=TARGET_DEBT_KEY,
        label="Dívida-alvo",
        kind=StrategyParamKind.PERCENT,
        default=20,
        min=5,
        max=50,
        unit="%",
        enabled_by=LEVERAGE_KEY,
        hint=(
            "A dívida que o automático mantém, em % do patrimônio líquido (o que você "
            "tem menos o que deve). Com patrimônio de R$ 100.000 e 20%, a dívida chega "
            "a R$ 20.000. O limite da sua nota de crédito também vale: o automático "
            "nunca passa dele."
        ),
    ),
)


@dataclass(frozen=True)
class Signal:
    """O que a estratégia olha num ativo e onde ela compraria e venderia."""

    lines: list[SignalLineDTO]
    markers: list[SignalMarkerDTO]
    # Linhas horizontais do painel do oscilador
    levels: list[SignalLevelDTO] = field(default_factory=list)


class BaseStrategy:
    """
    Estratégia do app: uma classe sem estado, que a cada dia lê o contexto do
    jogador e enfileira intenções. Bot, automático e backtest usam esta mesma interface.

    Responsável por:
    - Declarar nome, descrição, grupo e parâmetros (com faixa e padrão)
    - Validar os parâmetros em português, campo a campo
    - Decidir o dia em `next` e desenhar o que olha em `signal` ou em `view`
    """

    key: ClassVar[StrategyKey]
    name: ClassVar[str]
    summary: ClassVar[str]
    description: ClassVar[str]
    group: ClassVar[StrategyGroup]
    params: ClassVar[tuple[ParamSpec, ...]] = ()
    # O bloco do detalhe: `signal` desenha o gráfico de um ativo; `view` monta o
    # ranking ou a alocação a partir da carteira do jogador
    view_kind: ClassVar[StrategyView] = StrategyView.NONE
    # Explicação do termo técnico que a regra usa
    term_hint: ClassVar[str | None] = None
    # Nomes sugeridos para o bot que joga esta estratégia
    bot_names: ClassVar[tuple[str, ...]] = ()
    # Os parâmetros que um nome sugerido exige, por nome; o nome de fora serve a qualquer parâmetro
    bot_name_params: ClassVar[dict[str, dict[str, str]]] = {}
    # A expansão da partida que a estratégia exige; nulo é a que toda sala tem
    requires_expansion: ClassVar[Expansion | None] = None
    # Se a estratégia também opera a carteira de uma gestora; a gestora não compra cota de outras gestoras
    fund_account: ClassVar[bool] = True
    # Se a estratégia aceita alavancar com crédito: a base acrescenta "Alavancar" e "Dívida-alvo" aos parâmetros
    supports_leverage: ClassVar[bool] = False

    def __init_subclass__(cls, **kwargs: object) -> None:
        super().__init_subclass__(**kwargs)
        own = {spec.key for spec in cls.params}
        if cls.supports_leverage and LEVERAGE_KEY not in own:
            cls.params = (*cls.params, *LEVERAGE_PARAMS)

    @classmethod
    def available(cls, *, funds_enabled: bool, government_enabled: bool) -> bool:
        """Se a sala tem a expansão que a estratégia exige."""
        expansions = {
            Expansion.FUNDS: funds_enabled,
            Expansion.GOVERNMENT: government_enabled,
        }
        return cls.requires_expansion is None or expansions.get(
            cls.requires_expansion, False
        )

    @classmethod
    def validate(
        cls, params: dict[str, StrategyParamValue], known_tickers: set[str]
    ) -> dict[str, str]:
        """Erros por campo; vazio quando os parâmetros valem."""
        errors: dict[str, str] = {}
        for spec in cls.params:
            if not released(spec, params):
                continue
            value = params.get(spec.key)
            if spec.funds_only and value is None:
                continue
            if spec.kind is StrategyParamKind.CHOICE:
                message = _choice_error(spec, value)
            elif spec.kind is StrategyParamKind.TICKERS:
                message = _tickers_error(spec, value, known_tickers)
            elif spec.kind is StrategyParamKind.TICKER:
                message = _ticker_error(spec, value, known_tickers)
            elif spec.kind is StrategyParamKind.TARGETS:
                message = _targets_error(spec, value, known_tickers)
            elif spec.kind is StrategyParamKind.BOOLEAN:
                message = _boolean_error(spec, value)
            else:
                message = _number_error(spec, value)
            if message:
                errors[spec.key] = message
        return errors

    @classmethod
    def needed_days(cls, params: dict[str, StrategyParamValue]) -> int:
        """Pregões de histórico que a estratégia pede para ter sinal."""
        return 0

    def next(self, ctx: StrategyContext, params: dict[str, StrategyParamValue]) -> None:
        """Decide o dia: enfileira intenções no contexto."""

    def signal(
        self, history: pd.DataFrame, params: dict[str, StrategyParamValue]
    ) -> Signal | None:
        """As linhas e os marcadores do ativo; nulo quando o histórico não basta."""
        return None

    def view(
        self, ctx: StrategyContext, params: dict[str, StrategyParamValue]
    ) -> RankingViewDTO | AllocationViewDTO | ThermometerViewDTO | None:
        """O ranking, a alocação ou o termômetro do jogador hoje."""
        return None


def param_int(params: dict[str, StrategyParamValue], key: str) -> int:
    value = params[key]
    if not isinstance(value, int):
        raise TypeError(f"O parâmetro {key} precisa ser inteiro")
    return value


def param_fraction(params: dict[str, StrategyParamValue], key: str) -> Decimal:
    """O parâmetro em percentual inteiro (25) como fração (0,25)."""
    return Decimal(param_int(params, key)) / 100


def param_bool(params: dict[str, StrategyParamValue], key: str) -> bool:
    """A chave liga/desliga; a ausente (parâmetros gravados antes dela existir) é desligada."""
    return params.get(key) is True


def param_ticker(params: dict[str, StrategyParamValue], key: str) -> str:
    value = params[key]
    if not isinstance(value, str):
        raise TypeError(f"O parâmetro {key} precisa ser texto")
    return value


def param_tickers(params: dict[str, StrategyParamValue], key: str) -> list[str]:
    value = params[key]
    if not isinstance(value, list):
        raise TypeError(f"O parâmetro {key} precisa ser lista")
    return [item for item in value if isinstance(item, str)]


def param_targets(
    params: dict[str, StrategyParamValue], key: str
) -> list[AssetTargetDTO]:
    value = params[key]
    if not isinstance(value, list) or not all(isinstance(t, dict) for t in value):
        raise TypeError(f"O parâmetro {key} precisa ser lista de alvos")
    return value  # type: ignore[return-value]


def released(spec: ParamSpec, params: dict[str, StrategyParamValue]) -> bool:
    """Se o parâmetro vale: o que nenhuma escolha libera vale sempre; o que uma escolha libera, só nos valores dela. Parâmetros gravados sem a escolha valem como Lista própria."""
    if spec.enabled_when is None or spec.enabled_by is None:
        return True
    return params.get(spec.enabled_by, AssetRule.CUSTOM.value) in spec.enabled_when


def _choice_error(spec: ParamSpec, value: StrategyParamValue | None) -> str | None:
    """A escolha ausente vale como a Lista própria; a presente, só se for uma das opções."""
    if value is None:
        return None
    values = {option.value for option in spec.options or ()}
    if not isinstance(value, str) or value not in values:
        return f"Escolha uma opção válida em {spec.label.lower()}."
    return None


def _boolean_error(spec: ParamSpec, value: StrategyParamValue | None) -> str | None:
    if not isinstance(value, bool):
        return f"{spec.label} precisa ser ligado ou desligado."
    return None


def _number_error(spec: ParamSpec, value: StrategyParamValue | None) -> str | None:
    if isinstance(value, bool) or not isinstance(value, int):
        return f"{spec.label} precisa ser um número inteiro."
    if spec.min is not None and value < spec.min:
        return f"{spec.label} precisa ser {_range(spec)}."
    if spec.max is not None and value > spec.max:
        return f"{spec.label} precisa ser {_range(spec)}."
    return None


def _range(spec: ParamSpec) -> str:
    """A faixa do parâmetro como o jogador lê: "de 5 a 100%", "de 1 a 20 p.p.", "de R$ 1,00 a R$ 1.000.000,00"."""
    low, high = spec.min, spec.max
    if spec.unit == "R$" and low is not None and high is not None:
        return f"de {format_money(Decimal(low))} a {format_money(Decimal(high))}"
    unit = (
        "" if spec.unit is None else spec.unit if spec.unit == "%" else f" {spec.unit}"
    )
    return f"de {low} a {high}{unit}"


def _ticker_error(
    spec: ParamSpec, value: StrategyParamValue | None, known: set[str]
) -> str | None:
    if not isinstance(value, str) or value not in known:
        return f"Escolha uma ação da partida em {spec.label.lower()}."
    return None


def _tickers_error(
    spec: ParamSpec, value: StrategyParamValue | None, known: set[str]
) -> str | None:
    if not isinstance(value, list) or not all(isinstance(t, str) for t in value):
        return f"{spec.label} precisa ser uma lista de tickers."
    if not value:
        return f"Escolha ao menos uma ação em {spec.label.lower()}."
    if len(value) > MAX_TICKERS:
        return f"{spec.label} aceita até {MAX_TICKERS} ações."
    names = {t for t in value if isinstance(t, str)}
    unknown = sorted(names - known)
    if unknown:
        return f"Ação desconhecida em {spec.label.lower()}: {', '.join(unknown)}."
    return None


def _targets_error(
    spec: ParamSpec, value: StrategyParamValue | None, known: set[str]
) -> str | None:
    """A lista de alvos vale com cada instrumento no máximo uma vez (as ações, só as da partida), a meta na faixa e a soma dentro da carteira."""
    if not isinstance(value, list) or not all(_is_target(t) for t in value):
        return f"{spec.label} precisa ser uma lista de alvos com a meta de cada um."
    targets: list[AssetTargetDTO] = value  # type: ignore[assignment]
    if not targets:
        return f"Adicione ao menos um alvo em {spec.label.lower()}."
    if len(targets) > MAX_TICKERS:
        return f"{spec.label} aceita até {MAX_TICKERS} alvos."
    for target in targets:
        message = _target_shape_error(spec, target)
        if message:
            return message
    tickers = [t.get("ticker", "") for t in targets if _kind_of(t) is TargetKind.STOCK]
    unknown = sorted(set(tickers) - known)
    if unknown:
        return f"Ação desconhecida em {spec.label.lower()}: {', '.join(unknown)}."
    repeated = sorted({t for t in tickers if tickers.count(t) > 1})
    if repeated:
        return f"Cada ação aparece uma só vez em {spec.label.lower()}: {', '.join(repeated)} repetida."
    kinds = [_kind_of(t) for t in targets if _kind_of(t) is not TargetKind.STOCK]
    twice = [k for k in dict.fromkeys(kinds) if kinds.count(k) > 1]
    if twice:
        return f"{KIND_NAMES[twice[0]]} aparece uma só vez em {spec.label.lower()}."
    total = sum(t["target_pct"] for t in targets)
    if total > MAX_TARGETS_SUM:
        return f"As metas somam {total}%, e a carteira tem {MAX_TARGETS_SUM}%: reduza alguma meta."
    return None


# O nome de cada tipo de alvo nas mensagens de erro
KIND_NAMES = {
    TargetKind.STOCK: "Ação",
    TargetKind.DAILY_CDI: "CDI de liquidez diária",
    TargetKind.TREASURY_SELIC: "Tesouro Selic",
    TargetKind.TREASURY_PREFIXED: "Tesouro prefixado",
    TargetKind.TREASURY_IPCA: "Tesouro IPCA+",
    TargetKind.DOLLAR_ACCOUNT: "Conta em dólar",
    TargetKind.RULE_STOCKS: "Ações pela regra",
}


def _kind_of(target: AssetTargetDTO) -> TargetKind:
    """O tipo do alvo; o gravado sem tipo é uma ação."""
    return TargetKind(target.get("kind", TargetKind.STOCK))


def _target_shape_error(spec: ParamSpec, target: AssetTargetDTO) -> str | None:
    """Os campos que o tipo do alvo aceita e a meta dentro da faixa."""
    kind = _kind_of(target)
    name = KIND_NAMES[kind]
    if kind is TargetKind.STOCK:
        if not isinstance(target.get("ticker"), str):
            return f"Escolha a ação de cada alvo de ação em {spec.label.lower()}."
        label = target.get("ticker", "")
    else:
        if "ticker" in target:
            return f"{name} não tem ação: tire o código da ação desse alvo."
        label = name
    if kind is TargetKind.RULE_STOCKS:
        rule = target.get("rule")
        valid = {r.value for r in AssetRule if r is not AssetRule.CUSTOM}
        if rule not in valid:
            return f"Escolha uma regra válida para as {name.lower()}."
        count = target.get("count")
        if (
            not isinstance(count, int)
            or isinstance(count, bool)
            or not MIN_COUNT <= count <= MAX_COUNT
        ):
            return f"O tamanho da lista das {name.lower()} precisa ser de {MIN_COUNT} a {MAX_COUNT} ações."
    elif "rule" in target or "count" in target:
        return f"Só as ações pela regra têm regra e tamanho da lista: tire-os do alvo {name}."
    low, high = spec.min or 0, spec.max or MAX_TARGETS_SUM
    if not low <= target["target_pct"] <= high:
        return f"A meta de {label} precisa ser de {low}% a {high}%."
    return None


def _is_target(value: object) -> bool:
    if not (
        isinstance(value, dict)
        and isinstance(value.get("target_pct"), int)
        and not isinstance(value.get("target_pct"), bool)
    ):
        return False
    kind = value.get("kind", TargetKind.STOCK.value)
    return isinstance(kind, str) and kind in {k.value for k in TargetKind}
