"""Quem pode o quê: cada papel é um conjunto de permissões, e o que fica de fora é recusado."""

from backend.core.enum import Permission, Role

ROLE_PERMISSIONS: dict[Role, frozenset[Permission]] = {
    Role.HOST: frozenset(Permission),
    Role.MODERATOR: frozenset(
        {
            Permission.EDIT_RULES,
            Permission.MANAGE_ROOM,
            Permission.RUN_MATCH,
            Permission.IMPORT_DATA,
        }
    ),
    Role.PLAYER: frozenset(),
}
