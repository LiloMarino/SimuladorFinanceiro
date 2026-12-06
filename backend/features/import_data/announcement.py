from backend.core.runtime.realtime import notify
from backend.features.realtime.schemas import ImportAssetsUpdateEventDTO


def announce_import_change() -> None:
    """Avisa a sala de que a base de ativos mudou: cada tela da Central de dados relê o que mostra."""
    notify("import_assets_update", ImportAssetsUpdateEventDTO().to_json())
