from uuid import UUID

from backend.core import repository
from backend.core.dto.bot import RoomBotDTO
from backend.core.dto.player import RoomPlayerDTO
from backend.core.enum import PlayerKind
from backend.core.runtime.user_manager import BotConfig
from backend.features.strategy.registry import STRATEGIES, get_strategy
from backend.features.strategy.state import derive_state


def saved_bots(simulation_id: int) -> list[tuple[RoomPlayerDTO, BotConfig]]:
    """
    Os bots de uma partida salva com a estratégia em que ficaram: a ligada ou, se ela
    deu erro, a que deu. Voltam à sala travados e com o `client_id` que já tinham.
    """
    bots = [
        p
        for p in repository.player.participants(simulation_id)
        if p.kind is PlayerKind.BOT
    ]
    if not bots:
        return []

    rows = repository.strategy.mode_rows(simulation_id)
    result: list[tuple[RoomPlayerDTO, BotConfig]] = []
    for bot in bots:
        state = derive_state([r for r in rows if r.player_id == bot.id])
        key = state.key or (state.error.strategy_key if state.error else None)
        params = state.params or (state.error.params if state.error else None)
        if key in STRATEGIES:
            result.append(
                (
                    RoomPlayerDTO(
                        client_id=bot.client_id,
                        nickname=bot.nickname,
                        kind=PlayerKind.BOT,
                        user_id=None,
                    ),
                    BotConfig(
                        key.value, STRATEGIES[key].name, params or {}, locked=True
                    ),
                )
            )
    return result


def saved_bot_infos(simulation_id: int) -> dict[UUID, RoomBotDTO]:
    """O bot de cada participante que é bot, por `client_id`, como a lista da sala o mostra."""
    return {
        bot.client_id: RoomBotDTO(
            strategy_key=config.strategy_key,
            strategy_name=get_strategy(config.strategy_key).name,
            params=config.params,
            locked=True,
        )
        for bot, config in saved_bots(simulation_id)
    }
