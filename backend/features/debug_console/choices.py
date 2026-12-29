"""As escolhas que cada argumento aceita na partida e os comandos que têm opção para oferecer."""

from collections.abc import Iterable

from backend.core.dto.debug_console import DebugChoiceDTO
from backend.core.enum import PlayerKind
from backend.features.achievements.catalog import CATALOG
from backend.features.debentures.rules import GRADES
from backend.features.debug_console.registry import (
    CONFIRMATION_WORD,
    Argument,
    ArgumentKind,
    Command,
    ConsoleContext,
)


def _own_choices(
    argument: Argument, context: ConsoleContext
) -> list[DebugChoiceDTO] | None:
    """As escolhas que a partida dá ao argumento; nulas quando o valor é livre ou quando a lista é a dos comandos."""
    simulation = context.simulation
    match argument.kind:
        case ArgumentKind.PLAYER:
            return [
                DebugChoiceDTO(
                    value=p.nickname, label="bot" if p.kind == PlayerKind.BOT else None
                )
                for p in context.players
            ]
        case ArgumentKind.TICKER:
            return [
                DebugChoiceDTO(value=t, label=None) for t in simulation.debug_tickers()
            ]
        case ArgumentKind.TITLE:
            return [
                DebugChoiceDTO(value=code, label=asset.name)
                for code, asset in simulation.debug_titles(None).items()
            ]
        case ArgumentKind.EVENT:
            return [
                DebugChoiceDTO(value=e.key.value, label=e.label)
                for e in simulation.debug_life_events()
            ]
        case ArgumentKind.GRADE:
            return [DebugChoiceDTO(value=g.value, label=None) for g in GRADES]
        case ArgumentKind.ACHIEVEMENT:
            return [DebugChoiceDTO(value=a.code.value, label=a.name) for a in CATALOG]
        case ArgumentKind.CONFIRMATION:
            return [DebugChoiceDTO(value=CONFIRMATION_WORD, label="apaga de verdade")]
        case ArgumentKind.PARTY:
            return [
                DebugChoiceDTO(value=abbr, label=None)
                for abbr in simulation.debug_party_abbrs()
            ]
        case (
            ArgumentKind.COMMAND
            | ArgumentKind.MONEY
            | ArgumentKind.QUANTITY
            | ArgumentKind.PERCENT
        ):
            return None


def available_commands(
    commands: Iterable[Command], context: ConsoleContext
) -> dict[str, Command]:
    """Os comandos listados agora: o que tem argumento de escolha sem nenhuma opção na partida fica de fora."""
    return {
        command.name: command
        for command in commands
        if all(_own_choices(a, context) != [] for a in command.arguments)
    }


def choices(
    argument: Argument, context: ConsoleContext, listed: Iterable[str]
) -> list[DebugChoiceDTO] | None:
    """As escolhas que o argumento aceita agora; nulas quando é um valor livre. O argumento de comando oferece os `listed`."""
    if argument.kind is ArgumentKind.COMMAND:
        return [DebugChoiceDTO(value=name, label=None) for name in listed]
    return _own_choices(argument, context)
