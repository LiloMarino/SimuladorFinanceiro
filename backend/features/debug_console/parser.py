"""A linha do console vira um comando do registro com os argumentos convertidos."""

import shlex
from decimal import ROUND_HALF_EVEN, Decimal, InvalidOperation

from backend.core.enum import AchievementCode, CreditGrade
from backend.core.exceptions.http_exceptions import (
    NotFoundError,
    UnprocessableEntityError,
)
from backend.core.money import round_cents
from backend.features.achievements.catalog import BY_CODE, Achievement
from backend.features.debentures.rules import GRADES
from backend.features.debug_console.commands import COMMANDS
from backend.features.debug_console.registry import (
    CONFIRMATION_WORD,
    Argument,
    ArgumentKind,
    Command,
    ConsoleContext,
)

HUNDRED = Decimal(100)


def parse(line: str, context: ConsoleContext) -> tuple[Command, list[object]]:
    """O comando da linha e os argumentos convertidos; a linha malformada volta como erro em português."""
    try:
        words = shlex.split(line)
    except ValueError as error:
        raise UnprocessableEntityError(
            "Aspas sem fechar: feche-as ou tire-as da linha."
        ) from error
    if not words:
        raise UnprocessableEntityError("Digite um comando; help lista os disponíveis.")
    found = COMMANDS.get(words[0].lower())
    if found is None:
        raise UnprocessableEntityError(
            f"Comando desconhecido: {words[0]}. help lista os disponíveis."
        )
    given = words[1:]
    arguments = found.arguments
    # A confirmação é a palavra no fim da linha, com ou sem os opcionais antes dela
    confirms = bool(arguments) and arguments[-1].kind is ArgumentKind.CONFIRMATION
    confirmed = False
    if confirms:
        arguments = arguments[:-1]
        if given and given[-1].casefold() == CONFIRMATION_WORD:
            given, confirmed = given[:-1], True
    required = sum(1 for argument in arguments if argument.required)
    if len(given) < required:
        missing = arguments[len(given)]
        raise UnprocessableEntityError(
            f"Falta o argumento <{missing.name}>. Uso: {found.usage}"
        )
    if len(given) > len(arguments):
        raise UnprocessableEntityError(f"Argumentos demais. Uso: {found.usage}")
    values = [
        _convert(argument, text, context)
        for argument, text in zip(arguments, given, strict=False)
    ]
    # O handler de um comando com confirmação recebe os opcionais omitidos como nulos
    if confirms:
        values += [None] * (len(arguments) - len(given)) + [confirmed]
    return found, values


def _convert(argument: Argument, text: str, context: ConsoleContext) -> object:
    match argument.kind:
        case ArgumentKind.PLAYER:
            return _player(text, context)
        case ArgumentKind.TICKER | ArgumentKind.EVENT:
            return text.upper()
        case ArgumentKind.TITLE | ArgumentKind.COMMAND:
            return text.lower()
        case ArgumentKind.PARTY:
            return _party(text, context)
        case ArgumentKind.GRADE:
            return _grade(text)
        case ArgumentKind.ACHIEVEMENT:
            return _achievement(text)
        case ArgumentKind.MONEY:
            return round_cents(_number(argument, text), ROUND_HALF_EVEN)
        case ArgumentKind.QUANTITY:
            return _number(argument, text)
        case ArgumentKind.PERCENT:
            return _number(argument, text) / HUNDRED


def _player(text: str, context: ConsoleContext):
    wanted = text.casefold()
    for player in context.players:
        if player.nickname.casefold() == wanted:
            return player
    raise NotFoundError(f"Não há jogador com o apelido {text} nesta partida.")


def _grade(text: str) -> CreditGrade:
    """A nota de debênture pelo nome, sem diferenciar maiúsculas."""
    wanted = text.upper()
    for grade in GRADES:
        if grade.value == wanted:
            return grade
    raise UnprocessableEntityError(
        f"Não há a nota {text}. As notas vão de "
        f"{GRADES[0].value} (a melhor) a {GRADES[-1].value} (a pior)."
    )


def _achievement(text: str) -> Achievement:
    """A conquista do catálogo pelo código, sem diferenciar maiúsculas."""
    try:
        return BY_CODE[AchievementCode(text.lower())]
    except ValueError as error:
        raise NotFoundError(
            f"Não há conquista com o código {text}. As escolhas listam os códigos do catálogo."
        ) from error


def _party(text: str, context: ConsoleContext) -> str:
    """A sigla como a partida a escreve, quando o texto bate sem diferenciar maiúsculas."""
    wanted = text.casefold()
    for abbr in context.simulation.party_abbrs():
        if abbr.casefold() == wanted:
            return abbr
    return text


def _number(argument: Argument, text: str) -> Decimal:
    """O número digitado, com ponto ou vírgula decimal; texto que não é número finito volta como erro."""
    normalized = text.replace(",", ".") if "." not in text else text
    try:
        number = Decimal(normalized)
    except InvalidOperation:
        number = None
    if number is None or not number.is_finite():
        raise UnprocessableEntityError(
            f"<{argument.name}> pede um número, e {text} não é um."
        )
    return number
