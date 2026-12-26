import logging

from backend import config
from backend.core.logger import TERMINAL
from backend.features.tunnel.network_utils.network_detector import NetworkDetector
from backend.features.tunnel.network_utils.network_policy import NetworkPolicy

logger = logging.getLogger(__name__)


class LanLink:
    """
    Endereço da sala na rede local ou na VPN (Radmin, Hamachi, Tailscale): descobre as
    interfaces do computador e escolhe uma pela política de prioridade.
    """

    def __init__(self):
        self.url: str | None = None

    def detect(self, port: int) -> None:
        interfaces = NetworkDetector().detect()
        if not interfaces:
            logger.warning(
                "Nenhuma interface LAN/VPN detectada. "
                "Ative Radmin/Hamachi ou conecte-se a uma rede local."
            )
            self.url = None
            return

        logger.info("Interfaces detectadas (porta %s):", port, extra=TERMINAL)
        for interface in interfaces:
            logger.info(
                "  %s [%s] http://%s:%s",
                interface.icon,
                interface.name,
                interface.ip,
                port,
                extra=TERMINAL,
            )

        best = NetworkPolicy().select(interfaces, config.toml.server.preferred_vpn)
        self.url = f"http://{best.ip}:{port}" if best else None
