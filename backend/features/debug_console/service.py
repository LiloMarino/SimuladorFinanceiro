"""O catálogo e a execução dos comandos do console do modo debug sobre a partida em andamento."""

from backend.core import repository
from backend.core.dto.debug_console import (
    DebugArgumentDTO,
    DebugCommandDTO,
    DebugCommandResultDTO,
    DebugCommandsDTO,
)
from backend.core.dto.user import UserDTO
from backend.features.debug_console.choices import available_commands, choices
from backend.features.debug_console.commands import COMMANDS
from backend.features.debug_console.parser import parse
from backend.features.debug_console.registry import ConsoleContext
from backend.features.simulation.simulation import Simulation


def _context(simulation: Simulation, author: UserDTO) -> ConsoleContext:
    return ConsoleContext(
        simulation=simulation,
        players=repository.player.participants(simulation.settings.id),
        author=author,
    )


def catalog(simulation: Simulation, author: UserDTO) -> DebugCommandsDTO:
    """Os comandos com as escolhas atuais de cada argumento; o comando sem opção na partida não entra."""
    with simulation.lock:
        context = _context(simulation, author)
        listed = available_commands(COMMANDS.values(), context)
        return DebugCommandsDTO(
            commands=[
                DebugCommandDTO(
                    name=command.name,
                    help=command.help,
                    arguments=[
                        DebugArgumentDTO(
                            name=argument.name,
                            help=argument.help,
                            required=argument.required,
                            choices=choices(argument, context, listed),
                        )
                        for argument in command.arguments
                    ],
                )
                for command in listed.values()
            ]
        )


def run(simulation: Simulation, line: str, author: UserDTO) -> DebugCommandResultDTO:
    """Interpreta a linha e executa o comando sob o lock da partida; o erro do comando volta como erro do projeto."""
    with simulation.lock:
        context = _context(simulation, author)
        command, values = parse(line, context)
        return DebugCommandResultDTO(message=command.handler(context, *values))
