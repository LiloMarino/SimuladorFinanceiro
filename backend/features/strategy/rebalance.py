from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass, replace
from datetime import date
from decimal import ROUND_DOWN, ROUND_HALF_EVEN, Decimal

from backend.core.dto.fixed_income_asset import FixedIncomeOfferDTO
from backend.core.dto.strategy import (
    AllocationItemDTO,
    AllocationViewDTO,
    AssetTargetDTO,
    RankingViewDTO,
    StrategyParamOptionDTO,
    StrategyParamValue,
)
from backend.core.enum import (
    FixedIncomeType,
    RateIndexType,
    StrategyGroup,
    StrategyKey,
    StrategyParamKind,
    StrategyView,
    TargetKind,
)
from backend.core.money import CENT, round_cents
from backend.core.utils import (
    format_money,
    format_percent_one_decimal,
    format_quantity,
    required,
)
from backend.features.strategy.allocation import Item, distribute, whole_shares
from backend.features.strategy.asset_rule import (
    COUNT_KEY,
    RULE_KEY,
    asset_list,
    quotas_hint,
    quotas_param,
    rule_label,
    sell_leaving,
)
from backend.features.strategy.base_strategy import (
    KIND_NAMES,
    BaseStrategy,
    ParamSpec,
    param_fraction,
    param_int,
    param_targets,
)
from backend.features.strategy.buy_and_hold import DEFAULT_ASSET
from backend.features.strategy.context import FixedHolding, StrategyContext
from backend.features.strategy.leverage import financed_debt, risk_budget
from backend.features.strategy.liquidity import liquid_offer, redeem_liquid

ZERO = Decimal(0)
TENTH = Decimal("0.1")
HUNDRED = Decimal(100)
# Abaixo disto uma movimentação não vale uma ordem
MIN_MOVE = Decimal(1)

TARGETS_KEY = "targets"
MAX_DEVIATION_KEY = "max_deviation"
MAX_IMBALANCE_KEY = "max_imbalance"
CASH_THRESHOLD_KEY = "cash_threshold"
FIXED_INCOME_LABEL = "Renda fixa"

# A dívida financia a renda variável: as ações e as ações da regra
_RISK_KINDS = (TargetKind.STOCK, TargetKind.RULE_STOCKS)
# O indexador do título de cada alvo do Tesouro
_TREASURY_INDEX = {
    TargetKind.TREASURY_SELIC: RateIndexType.SELIC,
    TargetKind.TREASURY_PREFIXED: RateIndexType.PREFIXADO,
    TargetKind.TREASURY_IPCA: RateIndexType.IPCA,
}

_KIND_OPTIONS = (
    StrategyParamOptionDTO(
        value=TargetKind.STOCK.value,
        label=KIND_NAMES[TargetKind.STOCK],
        summary="Uma ação ou ETF que você escolhe.",
        hint=(
            "A estratégia compra e vende este ativo para manter a meta. Ex.: com "
            "R$ 10.000 na carteira, BOVA11 em 40% são R$ 4.000 em BOVA11."
        ),
    ),
    StrategyParamOptionDTO(
        value=TargetKind.RULE_STOCKS.value,
        label=KIND_NAMES[TargetKind.RULE_STOCKS],
        summary="As ações que uma regra escolhe, em partes iguais.",
        hint=(
            "A meta é dividida em partes iguais entre as ações da lista que a regra "
            "monta todo mês. Ex.: regra Mais negociadas, 10 ações e meta de 30%: cada "
            "ação fica com 3% da carteira. A ação que sai da lista é vendida. Só um "
            "alvo pode usar a regra."
        ),
    ),
    StrategyParamOptionDTO(
        value=TargetKind.DAILY_CDI.value,
        label=KIND_NAMES[TargetKind.DAILY_CDI],
        summary="Renda fixa que rende o CDI e sai em qualquer dia.",
        hint=(
            "É onde fica o que sobra até 100%, e este alvo soma a meta dele à dessa "
            "sobra. Ex.: com 60% em ações e 10% neste alvo, a renda fixa de liquidez "
            "diária fica com 40%."
        ),
    ),
    StrategyParamOptionDTO(
        value=TargetKind.TREASURY_SELIC.value,
        label=KIND_NAMES[TargetKind.TREASURY_SELIC],
        summary="Título do governo que rende a taxa básica mais uma taxa pequena.",
        hint=(
            "Rende a SELIC mais uma taxa pequena, e o preço quase não oscila antes do "
            "vencimento. Ex.: com a SELIC a 10% ao ano e taxa de 0,10%, rende cerca de "
            "10,1% ao ano. Para reduzir a posição, vende primeiro o que vence antes. "
            "Sem Tesouro à venda, a meta fica na renda fixa de liquidez diária."
        ),
    ),
    StrategyParamOptionDTO(
        value=TargetKind.TREASURY_PREFIXED.value,
        label=KIND_NAMES[TargetKind.TREASURY_PREFIXED],
        summary="Título do governo com a taxa travada na compra.",
        hint=(
            "A taxa fica travada na compra; se os juros caem depois, o título vale "
            "mais e o bot pode vender com lucro. Compra o de vencimento mais longo do "
            "dia e, para reduzir a posição, vende primeiro o que vence antes. Sem "
            "Tesouro à venda, a meta fica na renda fixa de liquidez diária."
        ),
    ),
    StrategyParamOptionDTO(
        value=TargetKind.TREASURY_IPCA.value,
        label=KIND_NAMES[TargetKind.TREASURY_IPCA],
        summary="Título do governo que rende a inflação mais uma taxa fixa.",
        hint=(
            "Rende o IPCA mais uma taxa fixa, e o preço oscila antes do vencimento: se "
            "os juros sobem, o título vale menos. Compra o de vencimento mais longo do "
            "dia e vende primeiro o que vence antes. Sem Tesouro à venda, a meta fica "
            "na renda fixa de liquidez diária."
        ),
    ),
    StrategyParamOptionDTO(
        value=TargetKind.DOLLAR_ACCOUNT.value,
        label=KIND_NAMES[TargetKind.DOLLAR_ACCOUNT],
        summary="Dólar aplicado, que protege contra a alta da moeda.",
        hint=(
            "Compra dólar e aplica a taxa básica americana; paga o IOF do câmbio na "
            "entrada, e o valor em reais sobe e desce com o dólar. Ex.: R$ 1.000 em "
            "dólar com a moeda 10% mais cara valem R$ 1.100. Sem a conta em dólar, a "
            "meta fica na renda fixa de liquidez diária."
        ),
    ),
)


@dataclass(frozen=True)
class _Member:
    """Uma ação de um alvo: o valor de hoje e a parte que a estratégia não mexe."""

    ticker: str
    value: Decimal
    floor: Decimal


@dataclass(frozen=True)
class _Position:
    """
    Um item da carteira da estratégia: o valor de hoje, a parte que ela não mexe e a meta
    como fração da carteira. `kind` nulo é a renda fixa de liquidez diária (o que sobra
    até 100%). Alvos de ação e de regra levam as ações em `members`; os de renda fixa,
    os títulos que já têm e a oferta que compram.
    """

    kind: TargetKind | None
    label: str
    value: Decimal
    floor: Decimal
    target: Decimal
    members: tuple[_Member, ...] = ()
    holdings: tuple[FixedHolding, ...] = ()
    offer: FixedIncomeOfferDTO | None = None


@dataclass(frozen=True)
class _Portfolio:
    """Os alvos na ordem da lista, a renda fixa de liquidez diária por último, e as ações que saíram da lista da regra."""

    positions: list[_Position]
    leaving: tuple[str, ...] = ()

    @property
    def total(self) -> Decimal:
        return sum((p.value for p in self.positions), ZERO)

    def share(self, position: _Position) -> Decimal:
        """Fração do item na carteira; zero sem nada investido."""
        return position.value / self.total if self.total > 0 else ZERO

    def deviation(self, position: _Position) -> Decimal:
        return self.share(position) - position.target

    def imbalance_squared(self) -> Decimal:
        """A soma dos quadrados dos desvios de todos os itens, a renda fixa incluída."""
        return sum((self.deviation(p) ** 2 for p in self.positions), ZERO)

    @property
    def fixed(self) -> _Position:
        return self.positions[-1]

    @property
    def targets(self) -> list[_Position]:
        return self.positions[:-1]


@dataclass(frozen=True)
class _Order:
    """
    Uma compra ou aplicação já calculada, à espera do motivo com que sai. `amount` é o
    que ela planeja gastar (cotas inteiras vezes o preço, ou o valor aplicado) e `target` diz
    onde ("em BOVA11", "no CDB Liquidez"), para a frase da divisão do caixa.
    """

    target: str
    amount: Decimal
    action: str
    submit: Callable[[str], None]


class TargetRebalance(BaseStrategy):
    """
    Mantém a carteira nas metas escolhidas para cada alvo (ações, ações de uma regra,
    Tesouro, conta em dólar), com a renda fixa de liquidez diária no que sobra até 100%.
    Todo dia confere o desvio de cada item e o desbalanceamento da carteira toda contra
    os limites: se um deles estoura, vende e resgata o que passou da meta e compra o que
    ficou abaixo; dentro deles, o caixa parado que chega ao valor escolhido é aplicado de
    uma vez, dividido entre todos os itens o mais perto possível das metas, sem vender
    nada.
    """

    key = StrategyKey.TARGET_REBALANCE
    name = "Rebalanceamento por meta"
    bot_names = ("Equilibrista", "Mestre da Meta", "Balanceado")
    summary = "Volta às metas escolhidas quando a carteira sai delas."
    description = (
        "Mantém uma meta para cada alvo da lista: uma ação ou ETF, as ações que uma "
        "regra escolhe, o Tesouro Selic, prefixado ou IPCA+, a conta em dólar ou o CDI "
        "de liquidez diária. A renda fixa de liquidez diária fica com o que sobra até "
        "100%. Quando um item passa do desvio máximo, ou a carteira toda passa do "
        "desbalanceamento máximo, vende o que está acima e compra o que está abaixo "
        "para voltar às metas; dentro dos limites, o caixa parado é aplicado quando "
        "passa do valor escolhido, dividido entre os itens o mais perto possível das "
        "metas."
    )
    group = StrategyGroup.REFERENCE
    supports_leverage = True
    view_kind = StrategyView.ALLOCATION
    term_hint = (
        "Rebalancear é voltar às metas que você escolheu. p.p. é a diferença entre "
        "dois percentuais: 66% em um item contra a meta de 60% são 6 p.p. acima. O "
        "desbalanceamento junta os desvios de todos os itens num número só (a raiz da "
        "soma dos quadrados): desvios de +4, +3 e -5 p.p. dão √(16+9+25) ≈ 7,1 p.p. "
        "Perto de zero, a carteira está nas metas; acima do limite escolhido, ela "
        "inteira volta a elas. Dentro dos limites, o caixa parado só vira ordem quando "
        "passa do valor escolhido: aí ele é aplicado de uma vez, dividido entre os "
        "itens o mais perto das metas."
    )
    params = (
        ParamSpec(
            key=TARGETS_KEY,
            label="Alvos",
            kind=StrategyParamKind.TARGETS,
            default=[{"ticker": DEFAULT_ASSET, "target_pct": 60}],
            min=1,
            max=100,
            unit="%",
            options=_KIND_OPTIONS,
            hint=(
                "O que a estratégia compra e vende, cada alvo com a sua meta em % da "
                "carteira: ações ou ETFs, as ações que uma regra escolhe, Tesouro "
                "Selic, prefixado ou IPCA+, conta em dólar e CDI de liquidez diária. A renda "
                "fixa de liquidez diária fica com o que sobra até 100%. Para uma "
                "classe inteira (FII, por exemplo), escolha um FII ou um ETF dela. "
                "Com BOVA11 em 40%, um FII em 20% e outra ação em 10%, a renda fixa "
                "fica com 30%. As ações fora da lista não entram na conta. O padrão é "
                "60% no BOVA11; se a partida não tem o BOVA11, o padrão é a ação mais "
                "negociada dela."
            ),
        ),
        quotas_param("Vale para os alvos de ações pela regra. " + quotas_hint()),
        ParamSpec(
            key=MAX_DEVIATION_KEY,
            label="Desvio máximo de um item",
            kind=StrategyParamKind.INT,
            default=5,
            min=1,
            max=20,
            unit="p.p.",
            hint=(
                "Quanto um item (um alvo da lista ou a renda fixa) pode se afastar da "
                "meta antes de a carteira inteira voltar a ela. Com meta de 60% e limite "
                "de 5 p.p., ela age quando o item passa de 65% ou cai de 55%. Quanto "
                "menor, mais ordens (e mais custo)."
            ),
        ),
        ParamSpec(
            key=MAX_IMBALANCE_KEY,
            label="Desbalanceamento máximo",
            kind=StrategyParamKind.INT,
            default=8,
            min=1,
            max=30,
            unit="p.p.",
            hint=(
                "Junta os desvios de todos os itens, a renda fixa incluída, num número "
                "só: a raiz da soma dos quadrados. Desvios de +4, +3 e -5 p.p. dão "
                "√(16+9+25) ≈ 7,1 p.p., mesmo que nenhum passe do desvio máximo de 5. "
                "Passou do limite, a carteira inteira volta às metas: com limite 8 esse "
                "exemplo fica quieto, com 7 ela age. Quanto menor, mais ordens (e mais "
                "custo)."
            ),
        ),
        ParamSpec(
            key=CASH_THRESHOLD_KEY,
            label="Aplicar o caixa quando passar de",
            kind=StrategyParamKind.INT,
            default=1000,
            min=1,
            max=1_000_000,
            unit="R$",
            hint=(
                "Dentro dos limites, o caixa parado fica quieto até chegar a este valor; "
                "aí é aplicado de uma vez, dividido entre todos os itens o mais perto "
                "possível das metas, e vira uma ordem para cada item. Item cuja parte "
                "não paga nem 1 cota espera no caixa para a próxima vez. Com R$ 1.000, "
                "um caixa de R$ 400 espera e um de R$ 1.230 é aplicado. Quando um limite "
                "estoura, a carteira volta às metas com todo o caixa, seja qual for o "
                "valor. Quanto menor, mais ordens (e mais custo)."
            ),
        ),
    )

    def next(self, ctx: StrategyContext, params: dict[str, StrategyParamValue]) -> None:
        portfolio = _portfolio(ctx, params)
        # A ação que saiu da lista da regra é vendida no dia, dentro ou fora dos limites
        sell_leaving(ctx, list(portfolio.leaving))
        # O motivo de voltar às metas; nulo dentro dos limites, onde só o caixa se move
        reason = _breach(portfolio, params) if portfolio.total > 0 else None
        if reason is None and ctx.cash < Decimal(param_int(params, CASH_THRESHOLD_KEY)):
            return

        # Fora dos limites a carteira volta às metas com venda e resgate; dentro deles
        # nenhum item desce do valor de hoje
        values = distribute(
            [
                Item(
                    value=p.value,
                    target=p.target,
                    floor=p.floor if reason is not None else p.value,
                )
                for p in portfolio.positions
            ],
            ctx.cash,
        )
        moves = [
            new - p.value for p, new in zip(portfolio.positions, values, strict=True)
        ]
        targets = portfolio.targets
        # O alvo de várias ações divide a meta em partes iguais entre elas
        member_moves = {
            index: _member_moves(position, moves[index], reason is not None)
            for index, position in enumerate(targets)
            if position.members
        }

        # Cada ordem conta com o caixa que as anteriores deixam: o resgate e as vendas
        # entram antes das compras, e a mais abaixo da meta compra primeiro
        available = ctx.cash
        fixed_move = moves[-1]
        if reason is not None:
            if fixed_move <= -MIN_MOVE:
                available += redeem_liquid(
                    ctx, -fixed_move, reason, portfolio.fixed.holdings
                )
            for index, position in enumerate(targets):
                available += _sell(
                    ctx, position, moves[index], member_moves.get(index), reason
                )

        # As ordens ficam calculadas antes de sair: a aplicação do caixa leva a divisão
        # inteira no motivo de todas elas
        orders: list[_Order] = []
        for index in sorted(
            range(len(targets)), key=lambda i: portfolio.deviation(targets[i])
        ):
            for order in _plan_buys(
                ctx, targets[index], moves[index], member_moves.get(index), available
            ):
                available -= order.amount
                orders.append(order)
        order = _plan_invest(ctx, liquid_offer(ctx), fixed_move, available)
        if order is not None:
            orders.append(order)

        if not orders:
            return
        cash_reason = _cash_reason(orders)
        for order in orders:
            order.submit(cash_reason if reason is None else f"{reason}: {order.action}")

    def view(
        self, ctx: StrategyContext, params: dict[str, StrategyParamValue]
    ) -> RankingViewDTO | AllocationViewDTO | None:
        portfolio = _portfolio(ctx, params)

        def item(position: _Position) -> AllocationItemDTO:
            current = portfolio.share(position) * 100
            goal = position.target * 100
            return AllocationItemDTO(
                label=position.label,
                value=round_cents(position.value, ROUND_HALF_EVEN),
                current_pct=current.quantize(TENTH),
                target_pct=goal.quantize(TENTH),
                deviation_pp=(current - goal).quantize(TENTH),
            )

        # O que ela faria hoje sai da própria regra, sobre uma fila de intenções vazia
        self.next(ctx, params)
        return AllocationViewDTO(
            items=[item(p) for p in portfolio.positions],
            limit_pp=param_int(params, MAX_DEVIATION_KEY),
            imbalance_pp=(portfolio.imbalance_squared().sqrt() * 100).quantize(TENTH),
            imbalance_limit_pp=param_int(params, MAX_IMBALANCE_KEY),
            has_liquid_offer=liquid_offer(ctx) is not None,
            today=list(dict.fromkeys(intent.reason for intent in ctx.intents)),
        )


def _kind_of(target: AssetTargetDTO) -> TargetKind:
    """O tipo do alvo; o gravado sem tipo é uma ação."""
    return TargetKind(target.get("kind", TargetKind.STOCK))


def _member(ctx: StrategyContext, ticker: str) -> _Member:
    """A ação a preço de hoje; sem posição, valor zero."""
    holding = ctx.holdings.get(ticker)
    if holding is None:
        return _Member(ticker, ZERO, ZERO)
    quote = ctx.quotes.get(holding.ticker)
    price = Decimal(str(quote.close)) if quote else holding.avg_price
    return _Member(ticker, price * holding.size, price * (holding.size - holding.free))


def _treasury_offer(
    ctx: StrategyContext, index: RateIndexType
) -> FixedIncomeOfferDTO | None:
    """O título do Tesouro do indexador com o vencimento mais longo do dia; o código desempata."""
    offers = [
        o
        for o in ctx.fixed_offers
        if o.investment_type is FixedIncomeType.TESOURO_DIRETO
        and o.rate_index is index
        and o.player_cap is None
    ]
    return min(
        offers,
        key=lambda o: (-o.maturity_date.toordinal(), str(o.asset_uuid)),
        default=None,
    )


def _dollar_offer(ctx: StrategyContext) -> FixedIncomeOfferDTO | None:
    """A conta em dólar sem teto por jogador."""
    offers = [
        o
        for o in ctx.fixed_offers
        if o.investment_type is FixedIncomeType.DOLLAR_ACCOUNT and o.player_cap is None
    ]
    return min(offers, key=lambda o: str(o.asset_uuid), default=None)


def _fixed_position(ctx: StrategyContext, kind: TargetKind) -> _Position | None:
    """
    O alvo de renda fixa com o que a conta já tem do instrumento e a oferta que o compra;
    nulo sem uma coisa nem outra, e a meta dele fica na renda fixa de liquidez diária.
    """
    if kind is TargetKind.DOLLAR_ACCOUNT:
        holdings = tuple(
            h
            for h in ctx.fixed_holdings
            if h.investment_type is FixedIncomeType.DOLLAR_ACCOUNT
        )
        offer = _dollar_offer(ctx)
    else:
        index = _TREASURY_INDEX[kind]
        holdings = tuple(
            h
            for h in ctx.fixed_holdings
            if h.investment_type is FixedIncomeType.TESOURO_DIRETO
            and h.rate_index is index
        )
        offer = _treasury_offer(ctx, index)
    if offer is None and not holdings:
        return None
    # O Tesouro e a conta em dólar saem em qualquer dia: nada nelas fica preso
    value = sum((h.current_value for h in holdings), ZERO)
    return _Position(
        kind, KIND_NAMES[kind], value, ZERO, ZERO, holdings=holdings, offer=offer
    )


def _member_budget(
    ctx: StrategyContext,
    params: dict[str, StrategyParamValue],
    target: AssetTargetDTO,
) -> Decimal:
    """
    A meta em reais de cada ativo do alvo de ações pela regra, sobre o caixa, a renda
    variável e a renda fixa da conta: a posição que um ativo novo abriria.
    """
    total = ctx.investable + sum((h.current_value for h in ctx.fixed_holdings), ZERO)
    percent = target["target_pct"]
    risk_percent = sum(
        t["target_pct"]
        for t in param_targets(params, TARGETS_KEY)
        if _kind_of(t) in _RISK_KINDS
    )
    budget = risk_budget(Decimal(risk_percent) / 100, total, financed_debt(ctx, params))
    return budget * percent / risk_percent / required(target.get("count"))


def _rule_position(
    ctx: StrategyContext,
    params: dict[str, StrategyParamValue],
    target: AssetTargetDTO,
    explicit: set[str],
) -> tuple[_Position | None, list[str]]:
    """O alvo das ações da regra: as da lista do mês que têm cotação e não são alvo próprio, e as que saíram da lista."""
    rule = required(target.get("rule"))
    count = required(target.get("count"))
    listing = asset_list(
        ctx,
        {**params, RULE_KEY: rule, COUNT_KEY: count},
        _member_budget(ctx, params, target),
    )
    leaving = [t for t in listing.leaving if t not in explicit]
    tickers = [t for t in listing.tickers if t in ctx.quotes and t not in explicit]
    if not tickers:
        return None, leaving
    members = tuple(_member(ctx, t) for t in tickers)
    label = f"{KIND_NAMES[TargetKind.RULE_STOCKS]}: {rule_label(rule).lower()}, {count}"
    position = _Position(
        TargetKind.RULE_STOCKS,
        label,
        sum((m.value for m in members), ZERO),
        sum((m.floor for m in members), ZERO),
        ZERO,
        members=members,
    )
    return position, leaving


def _portfolio(
    ctx: StrategyContext, params: dict[str, StrategyParamValue]
) -> _Portfolio:
    """
    A carteira da estratégia a preço de hoje: cada alvo e a renda fixa de liquidez
    diária, que reúne o que sobra até 100% e o CDI de liquidez diária. O piso é o que ela
    não mexe: a parte do alvo presa em ordens abertas ou emprestada e os títulos que só
    saem no vencimento. As ações fora da lista não entram na conta.
    """
    targets = param_targets(params, TARGETS_KEY)
    explicit = {
        t["ticker"]
        for t in targets
        if _kind_of(t) is TargetKind.STOCK and "ticker" in t
    }
    placed: list[tuple[int, _Position]] = []
    leaving: list[str] = []
    cdi_target = False
    for target in targets:
        kind = _kind_of(target)
        percent = target["target_pct"]
        position: _Position | None
        if kind is TargetKind.STOCK:
            member = _member(ctx, target.get("ticker", ""))
            position = _Position(
                kind, member.ticker, member.value, member.floor, ZERO, members=(member,)
            )
        elif kind is TargetKind.RULE_STOCKS:
            position, left = _rule_position(ctx, params, target, explicit)
            leaving.extend(left)
        elif kind is TargetKind.DAILY_CDI:
            cdi_target = True
            position = None
        else:
            position = _fixed_position(ctx, kind)
        if position is not None:
            placed.append((percent, position))

    claimed = {h.asset_uuid for _, p in placed for h in p.holdings}
    rest = tuple(h for h in ctx.fixed_holdings if h.asset_uuid not in claimed)
    fixed_value = sum((h.current_value for h in rest), ZERO)
    fixed_floor = sum((h.current_value for h in rest if not h.daily_liquidity), ZERO)
    held = sum((p.value for _, p in placed), ZERO) + fixed_value
    fractions = _target_fractions(ctx, params, placed, held)

    positions = [
        replace(position, target=fraction)
        for (_, position), fraction in zip(placed, fractions, strict=True)
    ]
    positions.append(
        _Position(
            None,
            KIND_NAMES[TargetKind.DAILY_CDI] if cdi_target else FIXED_INCOME_LABEL,
            fixed_value,
            fixed_floor,
            1 - sum(fractions, ZERO),
            holdings=rest,
        )
    )
    return _Portfolio(positions, tuple(dict.fromkeys(leaving)))


def _target_fractions(
    ctx: StrategyContext,
    params: dict[str, StrategyParamValue],
    placed: list[tuple[int, _Position]],
    held: Decimal,
) -> list[Decimal]:
    """
    A fração de cada alvo na carteira inteira. Com dívida, ela toda financia a renda
    variável (ações e ações da regra), dividida entre os alvos dela na proporção das
    metas; o Tesouro, a conta em dólar e a renda fixa ficam na meta sobre o patrimônio
    próprio. Patrimônio de 100, dívida de 20 e metas de ações que somam 60% são 80 em
    ações e 40 em renda fixa, ou seja, 66,7% da carteira de 120.
    """
    total = held + ctx.cash
    if total <= 0:
        return [Decimal(percent) / 100 for percent, _ in placed]
    debt = financed_debt(ctx, params)
    own = max(total - debt, ZERO)
    risk_percent = sum((pct for pct, p in placed if p.kind in _RISK_KINDS), 0)
    budget = (
        risk_budget(Decimal(risk_percent) / 100, total, debt) if risk_percent else ZERO
    )
    return [
        budget * (Decimal(pct) / Decimal(risk_percent)) / total
        if p.kind in _RISK_KINDS
        else Decimal(pct) / 100 * own / total
        for pct, p in placed
    ]


def _member_moves(position: _Position, move: Decimal, breach: bool) -> list[Decimal]:
    """O quanto cada ação do alvo sobe ou desce: o alvo de uma ação leva a movimentação inteira, o de várias divide a meta em partes iguais."""
    if len(position.members) == 1:
        return [move]
    share = Decimal(1) / len(position.members)
    values = distribute(
        [
            Item(value=m.value, target=share, floor=m.floor if breach else m.value)
            for m in position.members
        ],
        move,
    )
    return [new - m.value for m, new in zip(position.members, values, strict=True)]


def _breach(portfolio: _Portfolio, params: dict[str, StrategyParamValue]) -> str | None:
    """
    O motivo de a carteira voltar às metas, ou nulo dentro dos limites: um item passou do
    desvio máximo (o que mais se afastou fala por todos) ou a carteira toda passou do
    desbalanceamento máximo.
    """
    item_limit = param_fraction(params, MAX_DEVIATION_KEY)
    imbalance_limit = param_fraction(params, MAX_IMBALANCE_KEY)
    worst = max(portfolio.positions, key=lambda p: abs(portfolio.deviation(p)))
    if abs(portfolio.deviation(worst)) > item_limit:
        return (
            f"{worst.label} estava em {format_percent_one_decimal(portfolio.share(worst))} "
            f"e a meta é {format_percent_one_decimal(worst.target)}"
        )
    # Compara os quadrados: a raiz só entra para mostrar o número
    if portfolio.imbalance_squared() > imbalance_limit**2:
        shown = portfolio.imbalance_squared().sqrt() * 100
        return (
            f"A carteira estava {shown.quantize(TENTH)} p.p. desbalanceada e o limite é "
            f"{imbalance_limit * 100:.0f} p.p."
        )
    return None


def _sell(
    ctx: StrategyContext,
    position: _Position,
    move: Decimal,
    member_moves: list[Decimal] | None,
    why: str,
) -> Decimal:
    """Vende o alvo até a meta, sem tocar na parte presa; devolve o que entra no caixa."""
    if member_moves is not None:
        return sum(
            (
                _sell_stock(ctx, member.ticker, member_move, why)
                for member, member_move in zip(
                    position.members, member_moves, strict=True
                )
                if member_move < 0
            ),
            ZERO,
        )
    if move > -MIN_MOVE:
        return ZERO
    if position.kind is TargetKind.DOLLAR_ACCOUNT:
        return redeem_liquid(ctx, -move, why, position.holdings)
    return _sell_treasury(ctx, position.holdings, -move, why)


def _sell_stock(ctx: StrategyContext, ticker: str, move: Decimal, why: str) -> Decimal:
    """Vende a ação até a meta, sem tocar na parte presa em ordens abertas ou emprestada."""
    quote = ctx.quotes.get(ticker)
    holding = ctx.holdings.get(ticker)
    if quote is None or holding is None:
        return ZERO
    price = Decimal(str(quote.close))
    shares = min(
        whole_shares(move, price, fractional=quote.fractional),
        holding.free,
    )
    if shares <= 0:
        return ZERO
    ctx.sell(ticker, shares, f"{why}: vendeu {format_quantity(shares)} {ticker}")
    return price * shares


def _sell_treasury(
    ctx: StrategyContext, holdings: tuple[FixedHolding, ...], need: Decimal, why: str
) -> Decimal:
    """
    Vende `need` (valor de mercado) do Tesouro, o de vencimento mais curto primeiro; o
    valor da ordem é o bruto vendido. Devolve o líquido estimado que entra no caixa.
    """
    proceeds = ZERO
    for holding in sorted(
        holdings, key=lambda h: (h.maturity_date or date.max, str(h.asset_uuid))
    ):
        if holding.sale_net is None or holding.current_value <= 0:
            continue
        gross = min(need, holding.current_value).quantize(CENT, ROUND_DOWN)
        if gross < MIN_MOVE:
            continue
        ctx.redeem(
            holding.asset_uuid,
            gross,
            f"{why}: vendeu {format_money(gross)} de {holding.name}",
        )
        need -= gross
        proceeds += gross * holding.sale_net / holding.current_value
    return proceeds


def _plan_buys(
    ctx: StrategyContext,
    position: _Position,
    move: Decimal,
    member_moves: list[Decimal] | None,
    available: Decimal,
) -> list[_Order]:
    """As compras do alvo até a meta com o caixa disponível, a mais abaixo da meta primeiro."""
    orders: list[_Order] = []
    if member_moves is not None:
        pairs = sorted(
            zip(position.members, member_moves, strict=True), key=lambda p: -p[1]
        )
        for member, member_move in pairs:
            if member_move <= 0:
                continue
            order = _plan_buy(ctx, member.ticker, member_move, available)
            if order is not None:
                available -= order.amount
                orders.append(order)
        return orders
    if move <= 0 or position.offer is None:
        return orders
    wanted = move
    if position.kind is TargetKind.DOLLAR_ACCOUNT:
        # O IOF do câmbio sai do que se aplica: para a posição subir `move`, aplica-se mais
        wanted = move / (1 - (position.offer.fx_iof_rate or ZERO))
    order = _plan_invest(ctx, position.offer, wanted, available)
    if order is not None:
        orders.append(order)
    return orders


def _plan_buy(
    ctx: StrategyContext, ticker: str, move: Decimal, available: Decimal
) -> _Order | None:
    """A compra da ação até a meta com o caixa disponível; nula quando a parte não paga 1 cota."""
    quote = ctx.quotes.get(ticker)
    if quote is None:
        return None
    price = Decimal(str(quote.close))
    shares = min(
        whole_shares(move, price, fractional=quote.fractional),
        ctx.affordable(ticker, available),
    )
    if shares <= 0:
        return None
    return _Order(
        target=f"em {ticker}",
        amount=price * shares,
        action=f"comprou {format_quantity(shares)} {ticker}",
        submit=lambda reason: ctx.buy(ticker, shares, reason),
    )


def _plan_invest(
    ctx: StrategyContext,
    offer: FixedIncomeOfferDTO | None,
    wanted: Decimal,
    available: Decimal,
) -> _Order | None:
    """A aplicação na oferta, limitada ao caixa que sobra das compras."""
    value = min(wanted, available).quantize(CENT, ROUND_DOWN)
    if offer is None or value < MIN_MOVE:
        return None
    return _Order(
        target=f"no {offer.name}",
        amount=value,
        action=f"aplicou {format_money(value)} em {offer.name}",
        submit=lambda reason: ctx.invest(offer.asset_uuid, value, reason),
    )


def _cash_reason(orders: list[_Order]) -> str:
    """O motivo das ordens de uma aplicação do caixa: o total e a divisão entre os itens."""
    total = sum((order.amount for order in orders), ZERO)
    parts = [f"{format_money(order.amount)} {order.target}" for order in orders]
    split = parts[0] if len(parts) == 1 else f"{', '.join(parts[:-1])} e {parts[-1]}"
    return f"Caixa de {format_money(total)} aplicado: {split}"
