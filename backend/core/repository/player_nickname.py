from sqlalchemy import func

from backend.core.enum import PLAYER_KINDS_WITH_COLOR
from backend.core.models.models import Players, Users

# O apelido do jogador: o do bot mora em `players`, o da pessoa no usuário dela. As consultas
# que o leem juntam o usuário com `outerjoin` (o bot não tem) e filtram por `HAS_NICKNAME`,
# que deixa de fora a gestora e o Fundo Soberano.
PLAYER_NICKNAME = func.coalesce(Players.nickname, Users.nickname)
HAS_NICKNAME = Players.kind.in_([kind.value for kind in PLAYER_KINDS_WITH_COLOR])
