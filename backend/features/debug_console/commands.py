"""Os comandos do console do modo debug. Cada um chama a ação da partida pelo mesmo caminho do jogo e devolve a mensagem que o console mostra."""

from decimal import Decimal

from backend.core import repository
from backend.core.dto.player import PlayerDTO
from backend.core.enum import CreditGrade
from backend.core.exceptions.http_exceptions import UnprocessableEntityError
from backend.core.utils import format_money
from backend.features.achievements.catalog import Achievement
from backend.features.debug_console.choices import available_commands
from backend.features.debug_console.registry import (
    CONFIRMATION_WORD,
    Argument,
    ArgumentKind,
    Command,
    ConsoleContext,
)
from backend.features.government import measures


def _help(context: ConsoleContext, name: str | None = None) -> str:
    if name is None:
        listed = available_commands(COMMANDS.values(), context).values()
        width = max(len(c.usage) for c in listed)
        return "\n".join(f"{c.usage.ljust(width)}  {c.help}" for c in listed)
    found = COMMANDS.get(name)
    if found is None:
        raise UnprocessableEntityError(
            f"Comando desconhecido: {name}. help lista os disponíveis."
        )
    lines = [f"{found.usage}  {found.help}"]
    lines += [f"  <{a.name}>  {a.help}" for a in found.arguments]
    return "\n".join(lines)


def _signed(value: Decimal) -> str:
    return ("+" if value > 0 else "") + format_money(value)


def _add_cash(context: ConsoleContext, player: PlayerDTO, amount: Decimal) -> str:
    cash = context.simulation.debug_add_cash(player, amount)
    return f"Caixa de {player.nickname}: {format_money(cash)} ({_signed(amount)})."


def _set_cash(context: ConsoleContext, player: PlayerDTO, amount: Decimal) -> str:
    difference = context.simulation.debug_set_cash(player, amount)
    return (
        f"Caixa de {player.nickname}: {format_money(amount)} "
        f"({_signed(difference)} no extrato)."
    )


def _give_stock(
    context: ConsoleContext, player: PlayerDTO, ticker: str, quantity: Decimal
) -> str:
    price = context.simulation.debug_give_stock(player, ticker, quantity)
    return (
        f"{quantity.normalize():f} de {ticker} na carteira de {player.nickname}, "
        f"ao custo de {format_money(price)} cada."
    )


def _give_title(
    context: ConsoleContext, player: PlayerDTO, code: str, value: Decimal
) -> str:
    asset = context.simulation.debug_give_title(player, code, value)
    return f"{format_money(value)} em {asset.name} na carteira de {player.nickname}."


def _give_event(context: ConsoleContext, player: PlayerDTO, key: str) -> str:
    amount = context.simulation.debug_give_event(player, key)
    return f"Imprevisto {key} aplicado a {player.nickname} ({format_money(amount)})."


def _give_presidency(context: ConsoleContext, player: PlayerDTO) -> str:
    context.simulation.debug_assume_presidency(player)
    return f"{player.nickname} assumiu a presidência até a próxima posse."


def _start_impeachment(context: ConsoleContext) -> str:
    context.simulation.debug_start_impeachment()
    return "Pedido de impeachment aberto: a casa vota no próximo dia de votação."


def _set_selic(context: ConsoleContext, rate: Decimal) -> str:
    context.simulation.debug_set_selic(rate)
    return (
        f"Selic em {measures.percent(rate)} ao ano a partir de amanhã, "
        "até a próxima reunião do Copom."
    )


def _set_grade(context: ConsoleContext, ticker: str, grade: CreditGrade) -> str:
    changed = context.simulation.debug_set_grade(ticker, grade)
    return (
        f"Nota {grade.value} em {', '.join(changed)} a partir de hoje; "
        "a virada do mês calcula a nota de novo."
    )


def _force_default(context: ConsoleContext, ticker: str) -> str:
    titles, day = context.simulation.debug_force_default(ticker)
    noun = "título em aberto" if titles == 1 else "títulos em aberto"
    return (
        f"A empresa de {ticker} dá calote no pregão de {day:%d/%m/%Y}: {titles} {noun}."
    )


def _join_party(context: ConsoleContext, player: PlayerDTO, abbr: str) -> str:
    context.simulation.debug_join_party(player, abbr)
    return f"{player.nickname} filiado ao {abbr}, já valendo para a próxima eleição."


def _pass_exam(context: ConsoleContext, player: PlayerDTO) -> str:
    context.simulation.debug_pass_exam(player)
    return f"{player.nickname} passa no concurso: o resultado sai na data de sempre."


def _unlock_achievement(
    context: ConsoleContext, player: PlayerDTO, achievement: Achievement
) -> str:
    if context.simulation.debug_unlock_achievement(player, achievement):
        return f"Conquista {achievement.name} desbloqueada para {player.nickname}, com o aviso na tela dele."
    return f"{player.nickname} já tem a conquista {achievement.name} desbloqueada."


def _reset_achievements(
    context: ConsoleContext, achievement: Achievement | None, confirmed: bool
) -> str:
    author = context.author
    unlocked = repository.achievements.unlocked_codes(author.id)
    line = "reset_achievements"
    if achievement is None:
        noun = (
            "conquista desbloqueada"
            if len(unlocked) == 1
            else "conquistas desbloqueadas"
        )
        target = f"{len(unlocked)} {noun} e o progresso de todas"
    else:
        line += f" {achievement.code.value}"
        target = (
            f"a conquista {achievement.name} e o progresso dela"
            if achievement.code in unlocked
            else f"o progresso da conquista {achievement.name}, ainda não desbloqueada"
        )
    if not confirmed:
        return (
            f"Vai apagar da sua conta: {target}. Nada foi apagado ainda; "
            f"para apagar, rode {line} {CONFIRMATION_WORD}."
        )
    context.simulation.debug_reset_achievements(author.id, achievement)
    return f"Apagado da sua conta: {target}."


def _unban_fund(context: ConsoleContext, player: PlayerDTO) -> str:
    context.simulation.debug_unban_fund(player)
    return f"{player.nickname} já pode fundar de novo."


_PLAYER = Argument("jogador", ArgumentKind.PLAYER, "apelido do jogador na sala")

COMMANDS: dict[str, Command] = {
    c.name: c
    for c in (
        Command(
            "help",
            "lista os comandos, ou explica um",
            (
                Argument(
                    "comando",
                    ArgumentKind.COMMAND,
                    "o comando a explicar",
                    required=False,
                ),
            ),
            _help,
        ),
        Command(
            "add_cash",
            "soma ao caixa (negativo retira); o caixa não fica negativo",
            (_PLAYER, Argument("valor", ArgumentKind.MONEY, "em reais, com sinal")),
            _add_cash,
        ),
        Command(
            "set_cash",
            "leva o caixa ao valor, gravando a diferença como depósito ou saque",
            (_PLAYER, Argument("valor", ArgumentKind.MONEY, "o caixa final, em reais")),
            _set_cash,
        ),
        Command(
            "give_stock",
            "põe ativos na carteira ao preço do dia, sem debitar o caixa",
            (
                _PLAYER,
                Argument("ticker", ArgumentKind.TICKER, "o código do ativo"),
                Argument("quantidade", ArgumentKind.QUANTITY, "quantas unidades"),
            ),
            _give_stock,
        ),
        Command(
            "give_title",
            "aplica em um título de renda fixa em oferta, sem debitar o caixa",
            (
                _PLAYER,
                Argument("título", ArgumentKind.TITLE, "o código curto do título"),
                Argument("valor", ArgumentKind.MONEY, "o valor aplicado, em reais"),
            ),
            _give_title,
        ),
        Command(
            "give_event",
            "aplica um imprevisto como se tivesse sido sorteado; a demissão também corta o salário do mês seguinte",
            (_PLAYER, Argument("evento", ArgumentKind.EVENT, "a chave do imprevisto")),
            _give_event,
        ),
        Command(
            "give_presidency",
            "o jogador assume hoje pelo partido dele, até a próxima posse",
            (_PLAYER,),
            _give_presidency,
        ),
        Command(
            "start_impeachment",
            "abre o pedido de impeachment do presidente em exercício",
            (),
            _start_impeachment,
        ),
        Command(
            "set_selic",
            "decide a Selic de amanhã até a próxima reunião (só com a Selic do governo)",
            (
                Argument(
                    "taxa",
                    ArgumentKind.PERCENT,
                    "% ao ano, em passos de 0,25 (13,75)",
                ),
            ),
            _set_selic,
        ),
        Command(
            "set_grade",
            "dá hoje uma nota de risco à empresa da ação, até a virada do mês",
            (
                Argument("ticker", ArgumentKind.TICKER, "o código da ação"),
                Argument(
                    "nota", ArgumentKind.GRADE, "de AAA (a melhor) a CCC (a pior)"
                ),
            ),
            _set_grade,
        ),
        Command(
            "force_default",
            "a empresa da ação dá calote nas debêntures em aberto no próximo pregão",
            (Argument("ticker", ArgumentKind.TICKER, "o código da ação"),),
            _force_default,
        ),
        Command(
            "join_party",
            "filia o jogador a um partido, já valendo para a próxima eleição",
            (_PLAYER, Argument("sigla", ArgumentKind.PARTY, "a sigla do partido")),
            _join_party,
        ),
        Command(
            "pass_exam",
            "garante a aprovação do Administrador inscrito no concurso",
            (_PLAYER,),
            _pass_exam,
        ),
        Command(
            "unlock_achievement",
            "desbloqueia uma conquista do jogador e dispara o aviso de verdade na tela dele",
            (
                _PLAYER,
                Argument("código", ArgumentKind.ACHIEVEMENT, "o código da conquista"),
            ),
            _unlock_achievement,
        ),
        Command(
            "reset_achievements",
            "apaga as suas conquistas e o progresso, todas ou uma só, com confirmação",
            (
                Argument(
                    "código",
                    ArgumentKind.ACHIEVEMENT,
                    "a única conquista a apagar; sem ele, todas",
                    required=False,
                ),
                Argument(
                    CONFIRMATION_WORD,
                    ArgumentKind.CONFIRMATION,
                    "apaga de verdade; sem ela o comando só diz o que vai apagar",
                    required=False,
                ),
            ),
            _reset_achievements,
        ),
        Command(
            "unban_fund",
            "encerra a quarentena de 6 meses para fundar gestora ou banco",
            (_PLAYER,),
            _unban_fund,
        ),
    )
}
