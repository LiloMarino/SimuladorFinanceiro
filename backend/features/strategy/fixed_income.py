from __future__ import annotations

from decimal import ROUND_DOWN, Decimal

from backend.core.dates import add_months
from backend.core.dto.fixed_income_asset import FixedIncomeOfferDTO
from backend.core.dto.strategy import StrategyParamOptionDTO, StrategyParamValue
from backend.core.enum import (
    RateIndexType,
    StrategyGroup,
    StrategyKey,
    StrategyParamKind,
)
from backend.core.money import CENT
from backend.features.strategy.base_strategy import BaseStrategy, ParamSpec
from backend.features.strategy.context import StrategyContext

# Abaixo disto o caixa parado não vale uma aplicação
MIN_INVESTMENT = Decimal(1)

INDEXER_KEY = "indexer"
TERM_KEY = "term"

CDI = "cdi"
SELIC = "selic"
IPCA = "ipca"
PREFIXED = "prefixed"
DEFAULT_INDEXER = CDI

ANY_TERM = "any"
DAILY_TERM = "daily"
DEFAULT_TERM = ANY_TERM
# Os vencimentos-alvo, em anos
TERM_YEARS = (1, 2, 3, 5, 10, 20)

INDEXERS = {
    CDI: RateIndexType.CDI,
    SELIC: RateIndexType.SELIC,
    IPCA: RateIndexType.IPCA,
    PREFIXED: RateIndexType.PREFIXADO,
}

# Os indexadores sem oferta de liquidez diária, com o nome que o erro usa
NO_DAILY_LIQUIDITY = {
    SELIC: "A SELIC",
    IPCA: "O IPCA+",
    PREFIXED: "O prefixado",
}


def _term_options() -> tuple[StrategyParamOptionDTO, ...]:
    years = tuple(
        StrategyParamOptionDTO(
            value=str(n),
            label=f"{n} ano" if n == 1 else f"{n} anos",
            summary=f"O título que vence mais perto de {n} "
            f"{'ano' if n == 1 else 'anos'}.",
            hint=(
                f"Escolhe a oferta cujo vencimento fica mais perto de hoje mais {n} "
                f"{'ano' if n == 1 else 'anos'}. Ex.: hoje em 10/03/2010, o alvo é "
                f"10/03/{2010 + n}; entre um título que vence em "
                f"{2010 + n - 1} e outro em {2010 + n + 1}, vale o mais perto (em "
                "empate, o que vence antes e depois o que paga mais)."
            ),
        )
        for n in TERM_YEARS
    )
    return (
        StrategyParamOptionDTO(
            value=ANY_TERM,
            label="Qualquer vencimento",
            summary="A melhor taxa depois do imposto.",
            hint=(
                "Escolhe a oferta que paga mais depois do imposto de renda, seja qual "
                "for o vencimento. Ex.: entre uma que rende R$ 110 líquidos em cada "
                "R$ 1.000 e outra que rende R$ 100, vale a primeira."
            ),
        ),
        StrategyParamOptionDTO(
            value=DAILY_TERM,
            label="Liquidez diária",
            summary="Só títulos que dá para resgatar em qualquer dia.",
            hint=(
                "Entre as ofertas que podem ser resgatadas em qualquer pregão, escolhe "
                "a que paga mais. O dinheiro fica sempre à mão, mas a taxa costuma "
                "ser menor que a de um título com prazo."
            ),
        ),
        *years,
    )


class FixedIncome(BaseStrategy):
    """
    Renda fixa: todo o caixa parado vai, a cada pregão, para a oferta do indexador
    escolhido que combina com o prazo escolhido. Com os padrões (CDI, qualquer
    vencimento) é a régua do 100% no CDI.
    """

    key = StrategyKey.FIXED_INCOME
    name = "Renda fixa"
    bot_names = ("Rentista", "Dona Selic", "Conservador")
    summary = "Todo o dinheiro na renda fixa que você escolher."
    description = (
        "Aplica o caixa parado, a cada dia, numa oferta de renda fixa do indexador "
        "e do prazo que você escolher: CDI, SELIC, IPCA+ ou prefixado, com a melhor "
        "taxa depois do imposto, só liquidez diária ou o vencimento mais perto de 1 a "
        "20 anos. Com o CDI e qualquer vencimento, é a régua para comparar as outras "
        "estratégias."
    )
    group = StrategyGroup.REFERENCE
    term_hint = (
        "CDI é a taxa de juros que os bancos cobram entre si, a régua da renda fixa. "
        "Um título que paga 100% do CDI rende o mesmo que ela; 110% rende 10% a mais. "
        "SELIC é a taxa básica do país, e o Tesouro Selic paga ela mais uma taxa pequena. "
        "IPCA+ paga a inflação mais uma taxa fixa; prefixado trava a taxa na compra."
    )
    params = (
        ParamSpec(
            key=INDEXER_KEY,
            label="Indexador",
            kind=StrategyParamKind.CHOICE,
            default=DEFAULT_INDEXER,
            options=(
                StrategyParamOptionDTO(
                    value=CDI,
                    label="CDI",
                    summary="Rende a taxa básica do dia.",
                    hint=(
                        "O título rende uma porcentagem do CDI, a taxa básica do dia. "
                        "Ex.: com o CDI a 10% ao ano, um título de 100% do CDI rende "
                        "10% ao ano e um de 110% rende 11%."
                    ),
                ),
                StrategyParamOptionDTO(
                    value=SELIC,
                    label="SELIC",
                    summary="O Tesouro Selic: a taxa básica mais uma taxa pequena.",
                    hint=(
                        "Aplica no Tesouro Selic, o título do governo que rende a SELIC "
                        "mais uma taxa pequena. Ex.: com a SELIC a 10% ao ano e taxa de "
                        "0,10%, rende cerca de 10,1% ao ano. O título vence em cerca de "
                        "3 anos."
                    ),
                ),
                StrategyParamOptionDTO(
                    value=IPCA,
                    label="IPCA+",
                    summary="A inflação mais uma taxa fixa.",
                    hint=(
                        "O título rende a inflação do período (o IPCA) mais uma taxa "
                        "fixa. Ex.: com IPCA de 4% e taxa de 6%, rende cerca de 10% ao "
                        "ano, e o ganho acima da inflação fica travado em 6%."
                    ),
                ),
                StrategyParamOptionDTO(
                    value=PREFIXED,
                    label="Prefixado",
                    summary="A taxa fica travada na compra.",
                    hint=(
                        "A taxa é combinada na compra e vale até o vencimento. Ex.: "
                        "12% ao ano do primeiro ao último dia, mesmo que os juros do "
                        "mercado mudem depois."
                    ),
                ),
            ),
            hint=(
                "Com o que o título é corrigido. CDI: rende a taxa básica do dia. "
                "SELIC: o Tesouro Selic, a taxa básica mais uma taxa pequena. "
                "IPCA+: a inflação mais uma taxa fixa (IPCA de 4% + 6% rende cerca de "
                "10%). Prefixado: a taxa fica travada na compra (12% ao ano do "
                "primeiro ao último dia). Sem oferta do indexador no dia, o caixa "
                "fica parado."
            ),
        ),
        ParamSpec(
            key=TERM_KEY,
            label="Vencimento",
            kind=StrategyParamKind.CHOICE,
            default=DEFAULT_TERM,
            options=_term_options(),
            hint=(
                "Qual oferta do indexador recebe o caixa: a de melhor taxa depois do "
                "imposto, a de liquidez diária ou a que vence mais perto de 1 a 20 "
                "anos. Título que vence devolve o dinheiro ao caixa, e o caixa é "
                "aplicado de novo no pregão seguinte."
            ),
        ),
    )

    @classmethod
    def validate(
        cls, params: dict[str, StrategyParamValue], known_tickers: set[str]
    ) -> dict[str, str]:
        errors = super().validate(params, known_tickers)
        # Liquidez diária só existe no CDI: os outros indexadores ficam sem oferta todo dia
        indexer = params.get(INDEXER_KEY)
        if (
            TERM_KEY not in errors
            and params.get(TERM_KEY) == DAILY_TERM
            and indexer in NO_DAILY_LIQUIDITY
        ):
            errors[TERM_KEY] = (
                f"{NO_DAILY_LIQUIDITY[str(indexer)]} não tem título de liquidez "
                "diária: escolha um vencimento ou o CDI."
            )
        return errors

    def next(self, ctx: StrategyContext, params: dict[str, StrategyParamValue]) -> None:
        value = ctx.cash.quantize(CENT, ROUND_DOWN)
        if value < MIN_INVESTMENT:
            return

        indexer = _choice(params, INDEXER_KEY, DEFAULT_INDEXER)
        term = _choice(params, TERM_KEY, DEFAULT_TERM)
        best = chosen_offer(ctx, INDEXERS.get(indexer, RateIndexType.CDI), term)
        if best is None:
            return
        ctx.invest(
            best.asset_uuid,
            value,
            f"Aplicou o caixa parado em {best.name}, que paga {_rate_text(best)}",
        )


def chosen_offer(
    ctx: StrategyContext, rate_index: RateIndexType, term: str
) -> FixedIncomeOfferDTO | None:
    """A oferta do indexador que o prazo escolhe; nula sem oferta que comporte o caixa inteiro."""
    # Oferta com teto por jogador não comporta o caixa inteiro
    offers = [
        o
        for o in ctx.fixed_offers
        if o.rate_index is rate_index and o.player_cap is None
    ]
    if term == DAILY_TERM:
        offers = [o for o in offers if o.daily_liquidity]
    if not offers:
        return None
    if term in (ANY_TERM, DAILY_TERM):
        return min(offers, key=lambda o: (-_net_rate(o), str(o.asset_uuid)))
    target = add_months(ctx.date, 12 * int(term))
    return min(
        offers,
        key=lambda o: (
            abs((o.maturity_date - target).days),
            o.maturity_date,
            -_net_rate(o),
            str(o.asset_uuid),
        ),
    )


def _choice(params: dict[str, StrategyParamValue], key: str, default: str) -> str:
    value = params.get(key)
    return value if isinstance(value, str) else default


def _net_rate(offer: FixedIncomeOfferDTO) -> Decimal:
    """A taxa que sobra depois do IR no vencimento: a do título no CDI, a efetiva ao ano nos demais indexadores."""
    if offer.rate_index is RateIndexType.CDI or offer.effective_annual_rate is None:
        rate = offer.interest_rate
    else:
        rate = offer.effective_annual_rate
    return rate * (1 - offer.income_tax_rate_at_maturity)


def _rate_text(offer: FixedIncomeOfferDTO) -> str:
    """A taxa como o jogador lê: 105% do CDI, SELIC + 0,10% ao ano, IPCA + 6% ao ano ou 12% ao ano."""
    if offer.rate_index is RateIndexType.SELIC:
        # A taxa sobre a SELIC é de centésimos de ponto: sem as casas ela viraria 0%
        spread = f"{offer.interest_rate * 100:.2f}".replace(".", ",")
        return f"SELIC + {spread}% ao ano"
    rate = f"{offer.interest_rate * 100:.0f}".replace(".", ",")
    if offer.rate_index is RateIndexType.CDI:
        return f"{rate}% do CDI"
    if offer.rate_index is RateIndexType.IPCA:
        return f"IPCA + {rate}% ao ano"
    return f"{rate}% ao ano"
