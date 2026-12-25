"""
Histórico da vida financeira: os imprevistos, as demissões e o cheque especial de
um jogador, montados dos eventos de caixa. Entrar e sair do cheque especial não é
evento gravado: sai do saldo reconstruído evento a evento. As mudanças de salário,
despesa e juro do cheque especial, com a origem na economia da partida, vêm do
orçamento e entram na ordem das datas.
"""

from collections.abc import Callable, Iterator, Sequence
from dataclasses import dataclass
from datetime import date
from decimal import Decimal
from typing import Literal, cast

from backend.core.dates import MONTH_NAMES, next_month_start
from backend.core.dto.events.cashflow import CashflowEventDTO
from backend.core.dto.life import (
    LifeEventTypeDTO,
    LifeHistoryCountsDTO,
    LifeHistoryPageDTO,
    LifeHistoryRowDTO,
)
from backend.core.dto.profession import (
    PROPERTY_READJUSTED,
    PROPERTY_RENTED,
    PROPERTY_VACATED,
)
from backend.core.enum import (
    CashflowEventType,
    IncomeLoss,
    IndicatorSeries,
    LifeEventEffect,
    LifeHistoryCategory,
    LifeHistoryKind,
    LifeHistorySort,
    Profession,
)
from backend.core.indicators import annual_index_rate
from backend.core.life_budget import LifeBudget
from backend.core.life_events import life_event_label
from backend.core.professions import (
    DRIVER_CURVES,
    IncomeDriver,
    RealRaise,
    TaxBase,
    driver_factor,
)
from backend.core.utils import format_money, format_percent_one_decimal


@dataclass(frozen=True)
class BudgetChange:
    """Uma mudança do orçamento num dia, com o valor novo e a origem no rótulo."""

    day: date
    kind: LifeHistoryKind
    label: str


@dataclass(frozen=True)
class HistoryPeriod:
    """O trecho do histórico em que o jogador exerce uma profissão, a partir de `start`."""

    start: date
    # Nulo na partida sem profissões: o imprevisto leva o nome geral
    profession: Profession | None
    # O que o sorteio da demissão é para a profissão do trecho
    loss: IncomeLoss | None


# O trecho único de quem nunca trocou de profissão e sofre a demissão de carteira
DEFAULT_PERIODS = (HistoryPeriod(date.min, None, IncomeLoss.LAYOFF),)


# As linhas sem dinheiro da profissão: o evento guarda a nova profissão ou o nome da ação em `life_event_key`
PROFESSION_ROWS = {
    CashflowEventType.PROFESSION_SWITCHED: LifeHistoryKind.PROFESSION_SWITCHED,
    CashflowEventType.PROFESSION_ACTION: LifeHistoryKind.PROFESSION_ACTION,
    CashflowEventType.PROFESSION_EXPENSE: LifeHistoryKind.PROFESSION_ACTION,
    CashflowEventType.FGTS_WITHDRAWAL: LifeHistoryKind.FGTS_WITHDRAWAL,
}


def property_label(event: CashflowEventDTO) -> str | None:
    """O texto do lançamento do Locador sobre um imóvel, com o nome e o aluguel; a compra e a venda não têm rótulo, e a tela mostra o texto geral da ação."""
    detail = event.property_detail
    if detail is None:
        return None
    name = f"“{detail.name}”"
    key = event.life_event_key
    if key == PROPERTY_VACATED:
        return f"Imóvel {name} ficou vago"
    if key == PROPERTY_RENTED and detail.rent is not None:
        return f"Imóvel {name} voltou a alugar por {format_money(detail.rent)}"
    if (
        key == PROPERTY_READJUSTED
        and detail.rent is not None
        and detail.igpm_rate is not None
    ):
        rate = format_percent_one_decimal(detail.igpm_rate)
        return f"Aluguel do imóvel {name} reajustado para {format_money(detail.rent)}: IGP-M de {rate}"
    return None


def period_at(periods: Sequence[HistoryPeriod], day: date) -> HistoryPeriod:
    """O trecho em vigor em `day`: o último que começou até lá; antes do primeiro, o primeiro."""
    current = periods[0]
    for period in periods:
        if period.start > day:
            break
        current = period
    return current


# O que o sorteio da demissão é para quem não é CLT; a demissão mantém o rótulo do tipo
_LOSS_NAMES = {
    IncomeLoss.GIG_LOSS: "Bico perdido",
    IncomeLoss.NO_CLIENTS: "Mês sem cliente",
}

# A variável que move a renda, como a linha de mudança a conta
_DRIVER_NAMES = {
    IncomeDriver.GDP: "o PIB a {}",
    IncomeDriver.DOLLAR: "o dólar variando {} em 12 meses",
    IncomeDriver.SELIC: "a Selic a {} ao ano",
}

_TAX_NAMES = {
    TaxBase.PERSONAL: "IR das pessoas",
    TaxBase.CORPORATE: "IR das empresas",
    TaxBase.CONSUMPTION: "Imposto sobre consumo",
}

_RAISE_NAMES = {
    RealRaise.SERVANTS: "reajuste dos servidores",
    RealRaise.RETIREES: "reajuste das aposentadorias",
}


def budget_changes(
    life: LifeBudget,
    until: date,
    overdraft_rate_on: Callable[[date], Decimal],
    since: date | None = None,
) -> list[BudgetChange]:
    """
    Cada reajuste de renda e despesa, cada mudança do imposto que mexe na renda da
    profissão, do auxílio e do PIB que movem a renda dela e cada mudança do juro do
    cheque especial (a taxa mensal mostrada com uma casa) até `until`. O que muda de
    mês a mês é lido no primeiro dia de cada mês. Com `since`, só as dos dias depois
    dele: o trecho de uma profissão que veio de outra.
    """
    changes: list[BudgetChange] = []
    for anniversary in life.readjustments(until)[1:]:
        ipca, growth = life.salary_raise_inputs(anniversary)
        expense = format_money(life.expense_on(anniversary))
        if (
            life.rule.inflation_indexed
            and life.rule.income_multiple > 0
            and life.rule.rent_share == 0
        ):
            salary = format_money(life.salary_on(anniversary))
            changes.append(
                BudgetChange(
                    anniversary,
                    LifeHistoryKind.SALARY_READJUSTED,
                    f"Salário base reajustado para {salary}: {_raise_origin(life, anniversary, ipca, growth)}",
                )
            )
        changes.append(
            BudgetChange(
                anniversary,
                LifeHistoryKind.EXPENSE_READJUSTED,
                f"Despesa reajustada para {expense}: IPCA de {format_percent_one_decimal(ipca)}",
            )
        )

    tax_name = _TAX_NAMES[life.rule.tax]
    reference = life.tax_reference()
    tax_rate = reference
    shown_rate: Decimal | None = None
    shown_welfare: Decimal | None = None
    shown_driver: Decimal | None = None
    for day in _month_starts(life.start_date, until):
        rate = overdraft_rate_on(day)
        if round(rate * 100, 1) != shown_rate:
            shown_rate = round(rate * 100, 1)
            selic = annual_index_rate(IndicatorSeries.SELIC, day)
            changes.append(
                BudgetChange(
                    day,
                    LifeHistoryKind.OVERDRAFT_RATE_CHANGED,
                    f"Juro do cheque especial a {format_percent_one_decimal(rate)} ao mês: Selic de {format_percent_one_decimal(selic)} ao ano",
                )
            )
        current = life.tax_rate_on(day)
        if current != tax_rate:
            tax_rate = current
            net = format_money(life.net_salary_on(day))
            changes.append(
                BudgetChange(
                    day,
                    LifeHistoryKind.SALARY_TAX_CHANGED,
                    f"{tax_name} em {format_percent_one_decimal(current)} (referência de {format_percent_one_decimal(reference)}): renda líquida de {net}",
                )
            )
        if life.rule.benefit_multiple > 0:
            welfare = life.levers_on(day).welfare_spending
            if welfare != shown_welfare:
                if shown_welfare is not None:
                    net = format_money(life.net_salary_on(day))
                    changes.append(
                        BudgetChange(
                            day,
                            LifeHistoryKind.SALARY_TAX_CHANGED,
                            f"Auxílio do governo a {format_percent_one_decimal(welfare)} do PIB: renda líquida de {net}",
                        )
                    )
                shown_welfare = welfare
        driver = life.rule.driver
        value = life.driver_value_on(day)
        if (
            driver is not None
            and value is not None
            and round(value * 100, 1) != shown_driver
        ):
            if shown_driver is not None:
                factor = driver_factor(DRIVER_CURVES[driver], value)
                net = format_money(life.net_salary_on(day))
                changes.append(
                    BudgetChange(
                        day,
                        LifeHistoryKind.SALARY_TAX_CHANGED,
                        f"Renda do mês com {_DRIVER_NAMES[driver].format(format_percent_one_decimal(value))} (fator de {factor:.2f}): {net} líquidos",
                    )
                )
            shown_driver = round(value * 100, 1)
    return sorted(
        (c for c in changes if since is None or c.day > since),
        key=lambda change: change.day,
    )


def _raise_origin(
    life: LifeBudget, anniversary: date, ipca: Decimal, growth: Decimal
) -> str:
    """O que reajustou a renda da profissão no aniversário: o IPCA e, acima dele, a parte que a profissão ganha."""
    source = life.rule.real_raise
    if source is RealRaise.GDP_SHARE:
        return (
            f"IPCA de {format_percent_one_decimal(ipca)} e PIB de {format_percent_one_decimal(growth)}"
            if growth > 0
            else f"IPCA de {format_percent_one_decimal(ipca)}, sem reajuste real (PIB de {format_percent_one_decimal(growth)})"
        )
    if source is RealRaise.NONE:
        return f"IPCA de {format_percent_one_decimal(ipca)}"
    return f"IPCA de {format_percent_one_decimal(ipca)} e {_RAISE_NAMES[source]} de {format_percent_one_decimal(life.real_raise_on(anniversary))}"


def build_history(
    events: list[CashflowEventDTO],
    life_events: Sequence[LifeEventTypeDTO],
    changes: Sequence[BudgetChange] = (),
    unemployment_on: Callable[[date], Decimal] | None = None,
    periods: Sequence[HistoryPeriod] = DEFAULT_PERIODS,
) -> list[LifeHistoryRowDTO]:
    """
    As linhas do mais antigo ao mais novo, a partir de todos os eventos de caixa do
    jogador em ordem e das mudanças do orçamento, na ordem das datas. O rótulo e o
    efeito de cada imprevisto vêm dos tipos das regras da partida (`life_events`);
    a chave de um tipo que saiu da lista aparece como está. O juro é
    cobrado por pregão e vira uma linha por mês, datada do último pregão cobrado
    nele. Com `unemployment_on`, a demissão cita o desemprego do dia; `periods`, do
    mais antigo ao mais novo, dizem a profissão de cada data: o que o sorteio da
    demissão é para ela e o nome que o imprevisto lê nela. A troca de profissão e a
    ação da mecânica entram como linhas sem dinheiro.
    """
    kinds = {kind.key.value: kind for kind in life_events}
    rows: list[LifeHistoryRowDTO] = []
    interest: LifeHistoryRowDTO | None = None
    cash = Decimal(0)
    pending = iter(sorted(changes, key=lambda change: change.day))
    upcoming = next(pending, None)

    def flush_interest() -> None:
        nonlocal interest
        if interest is not None:
            rows.append(interest)
            interest = None

    for event in events:
        # As mudanças do orçamento até o dia do evento entram antes dele
        while upcoming is not None and upcoming.day <= event.event_date:
            rows.append(_budget_row(upcoming, cash))
            upcoming = next(pending, None)
        before = cash
        cash += event.event_type.sign * event.amount

        if event.event_type is CashflowEventType.OVERDRAFT_INTEREST:
            same_month = interest is not None and (
                (interest.event_date.year, interest.event_date.month)
                == (event.event_date.year, event.event_date.month)
            )
            if not same_month:
                flush_interest()
            previous = (
                interest.amount
                if interest is not None and interest.amount is not None
                else Decimal(0)
            )
            interest = _row(
                event,
                LifeHistoryCategory.OVERDRAFT,
                LifeHistoryKind.OVERDRAFT_INTEREST,
                cash,
                amount=previous - event.amount,
            )
            continue

        if event.event_type in (
            CashflowEventType.UNEXPECTED_EXPENSE,
            CashflowEventType.UNEXPECTED_INCOME,
        ):
            flush_interest()
            rows.append(
                _unexpected_row(
                    event,
                    kinds,
                    cash,
                    unemployment_on,
                    period_at(periods, event.event_date),
                )
            )

        if event.event_type in PROFESSION_ROWS:
            flush_interest()
            rows.append(
                _row(
                    event,
                    LifeHistoryCategory.PROFESSION,
                    PROFESSION_ROWS[event.event_type],
                    cash,
                    property_label(event),
                    amount=event.event_type.sign * event.amount
                    if event.amount
                    else None,
                )
            )

        if before >= 0 > cash:
            flush_interest()
            rows.append(
                _row(
                    event,
                    LifeHistoryCategory.OVERDRAFT,
                    LifeHistoryKind.OVERDRAFT_STARTED,
                    cash,
                )
            )
        elif before < 0 <= cash:
            flush_interest()
            rows.append(
                _row(
                    event,
                    LifeHistoryCategory.OVERDRAFT,
                    LifeHistoryKind.OVERDRAFT_ENDED,
                    cash,
                )
            )

    flush_interest()
    while upcoming is not None:
        rows.append(_budget_row(upcoming, cash))
        upcoming = next(pending, None)
    return rows


def history_page(
    rows: list[LifeHistoryRowDTO],
    category: LifeHistoryCategory | None,
    offset: int,
    limit: int,
    sort_by: LifeHistorySort = LifeHistorySort.DATE,
    sort_direction: Literal["asc", "desc"] = "desc",
) -> LifeHistoryPageDTO:
    """Filtra e ordena o histórico inteiro antes de recortar a página."""
    chosen = [r for r in reversed(rows) if category is None or r.category is category]
    kinds = {
        LifeHistoryKind.UNEXPECTED_EXPENSE: "Imprevisto",
        LifeHistoryKind.UNEXPECTED_INCOME: "Imprevisto",
        LifeHistoryKind.LAYOFF: "Demissão",
        LifeHistoryKind.OVERDRAFT_STARTED: "Cheque especial",
        LifeHistoryKind.OVERDRAFT_ENDED: "Cheque especial",
        LifeHistoryKind.OVERDRAFT_INTEREST: "Cheque especial",
        LifeHistoryKind.SALARY_READJUSTED: "Salário",
        LifeHistoryKind.EXPENSE_READJUSTED: "Despesa",
        LifeHistoryKind.SALARY_TAX_CHANGED: "Salário",
        LifeHistoryKind.OVERDRAFT_RATE_CHANGED: "Cheque especial",
        LifeHistoryKind.PROFESSION_SWITCHED: "Profissão",
        LifeHistoryKind.PROFESSION_ACTION: "Profissão",
        LifeHistoryKind.FGTS_WITHDRAWAL: "Profissão",
    }
    getters = {
        LifeHistorySort.DATE: lambda r: r.event_date,
        LifeHistorySort.TYPE: lambda r: kinds[r.kind].casefold(),
        LifeHistorySort.DESCRIPTION: _description_key,
        LifeHistorySort.AMOUNT: lambda r: r.amount,
        LifeHistorySort.CASH: lambda r: r.cash_after,
    }
    key = getters[sort_by]
    present = [r for r in chosen if key(r) is not None]
    absent = [r for r in chosen if key(r) is None]
    chosen = sorted(present, key=key, reverse=sort_direction == "desc") + absent

    def count(c: LifeHistoryCategory) -> int:
        return sum(1 for r in rows if r.category is c)

    return LifeHistoryPageDTO(
        items=chosen[offset : offset + limit],
        total=len(chosen),
        counts=LifeHistoryCountsDTO(
            all=len(rows),
            unexpected=count(LifeHistoryCategory.UNEXPECTED),
            layoff=count(LifeHistoryCategory.LAYOFF),
            overdraft=count(LifeHistoryCategory.OVERDRAFT),
            budget=count(LifeHistoryCategory.BUDGET),
            profession=count(LifeHistoryCategory.PROFESSION),
        ),
        interest_paid=-sum(
            (
                r.amount
                for r in rows
                if r.kind is LifeHistoryKind.OVERDRAFT_INTEREST and r.amount is not None
            ),
            Decimal(0),
        ),
    )


def _description_key(row: LifeHistoryRowDTO) -> str:
    """Mesmos textos da coluna de descrição; a taxa de juros é igual em todas as linhas."""
    match row.kind:
        case LifeHistoryKind.UNEXPECTED_EXPENSE | LifeHistoryKind.UNEXPECTED_INCOME:
            return (row.label or "Imprevisto").casefold()
        case LifeHistoryKind.LAYOFF:
            text = f"salário de {MONTH_NAMES[row.event_date.month % 12]} não entrou"
            return f"{text} · {row.label.casefold()}" if row.label else text
        case LifeHistoryKind.OVERDRAFT_STARTED:
            return "caixa ficou negativo"
        case LifeHistoryKind.OVERDRAFT_ENDED:
            return "caixa voltou ao positivo"
        case LifeHistoryKind.OVERDRAFT_INTEREST:
            return "juros"
        case (
            LifeHistoryKind.SALARY_READJUSTED
            | LifeHistoryKind.EXPENSE_READJUSTED
            | LifeHistoryKind.SALARY_TAX_CHANGED
            | LifeHistoryKind.OVERDRAFT_RATE_CHANGED
        ):
            return (row.label or "").casefold()
        case LifeHistoryKind.PROFESSION_SWITCHED:
            return f"mudou de profissão para {(row.life_event_key or '').casefold()}"
        case LifeHistoryKind.PROFESSION_ACTION:
            return (row.label or row.life_event_key or "").casefold()
        case LifeHistoryKind.FGTS_WITHDRAWAL:
            return "saque do fgts"


def _unexpected_row(
    event: CashflowEventDTO,
    kinds: dict[str, LifeEventTypeDTO],
    cash: Decimal,
    unemployment_on: Callable[[date], Decimal] | None,
    period: HistoryPeriod,
) -> LifeHistoryRowDTO:
    # O imprevisto sempre guarda a chave de um tipo das regras da partida
    kind = kinds[cast(str, event.life_event_key)]
    if kind.effect is LifeEventEffect.SKIP_NEXT_SALARY:
        name = _LOSS_NAMES.get(period.loss) if period.loss is not None else None
        if unemployment_on is None:
            label = name or kind.label
        else:
            unemployment = format_percent_one_decimal(unemployment_on(event.event_date))
            label = (
                f"{name} com desemprego de {unemployment}"
                if name
                else f"Desemprego de {unemployment}"
            )
        return _row(
            event, LifeHistoryCategory.LAYOFF, LifeHistoryKind.LAYOFF, cash, label
        )
    income = event.event_type is CashflowEventType.UNEXPECTED_INCOME
    return _row(
        event,
        LifeHistoryCategory.UNEXPECTED,
        LifeHistoryKind.UNEXPECTED_INCOME
        if income
        else LifeHistoryKind.UNEXPECTED_EXPENSE,
        cash,
        life_event_label(kind.key, kind.label, period.profession),
        amount=event.amount if income else -event.amount,
    )


def _row(
    event: CashflowEventDTO,
    category: LifeHistoryCategory,
    kind: LifeHistoryKind,
    cash: Decimal,
    label: str | None = None,
    amount: Decimal | None = None,
) -> LifeHistoryRowDTO:
    return LifeHistoryRowDTO(
        event_date=event.event_date,
        category=category,
        kind=kind,
        life_event_key=event.life_event_key,
        label=label,
        amount=amount,
        cash_after=cash,
    )


def _budget_row(change: BudgetChange, cash: Decimal) -> LifeHistoryRowDTO:
    return LifeHistoryRowDTO(
        event_date=change.day,
        category=LifeHistoryCategory.BUDGET,
        kind=change.kind,
        label=change.label,
        cash_after=cash,
    )


def _month_starts(start: date, until: date) -> Iterator[date]:
    """O dia do início e o dia 1 de cada mês seguinte, até `until`."""
    day = start
    while day <= until:
        yield day
        day = next_month_start(day)
