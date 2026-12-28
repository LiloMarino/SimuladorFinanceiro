import asyncio
import logging
import threading
from collections.abc import Callable
from pathlib import Path

from backend import config
from backend.config.paths import app_files_dir
from backend.core.dto.tunnel_status import InternetLinkState, TunnelStatusDTO
from backend.core.logger import TERMINAL
from backend.core.runtime.realtime import notify
from backend.features.tunnel.cloudflared import TunnelError, ensure_cloudflared
from backend.features.tunnel.lan_link import LanLink
from backend.features.tunnel.quick_tunnel import QuickTunnel

logger = logging.getLogger(__name__)

LINK_DROPPED = (
    "O link caiu. Gere outro e mande de novo para quem está fora da sua rede."
)


class TunnelManager:
    """
    Os dois convites da sala: o da rede local, descoberto na subida do app, e o da
    internet, que o host gera e desliga. O estado só muda no event loop, e cada mudança
    sai inteira por `tunnel_status_update`.
    """

    def __init__(
        self,
        folder: Path,
        install: Callable[
            [Path, Callable[[int | None], None], threading.Event], Path
        ] = ensure_cloudflared,
        tunnel: Callable[[Path, Path, int], QuickTunnel] = QuickTunnel,
    ):
        self._folder = folder
        self._install = install
        self._tunnel = tunnel
        self._lan = LanLink()
        self._state: InternetLinkState = "off"
        self._url: str | None = None
        self._percent: int | None = None
        self._error: str | None = None
        self._task: asyncio.Task[None] | None = None

    def detect_lan(self) -> None:
        self._lan.detect(config.toml.server.port)

    def status(self) -> TunnelStatusDTO:
        return TunnelStatusDTO(
            lan_url=self._lan.url,
            internet_state=self._state,
            internet_url=self._url,
            download_percent=self._percent,
            error=self._error,
        )

    def start(self) -> TunnelStatusDTO:
        """Dispara o trabalho em segundo plano; com um link a caminho ou no ar, só informa."""
        if self._state in ("off", "failed"):
            self._publish("connecting")
            self._task = asyncio.create_task(self._run(config.toml.server.port))
        return self.status()

    async def stop(self) -> None:
        task, self._task = self._task, None
        if task is not None:
            task.cancel()
        if self._state != "off":
            self._publish("off")
        if task is not None:
            await asyncio.wait([task])

    async def _run(self, port: int) -> None:
        loop = asyncio.get_running_loop()
        # Encerra o download, que roda numa thread e não recebe o cancelamento da tarefa
        finished = threading.Event()

        def report(percent: int | None) -> None:
            loop.call_soon_threadsafe(self._report_download, finished, percent)

        tunnel: QuickTunnel | None = None
        try:
            binary = await asyncio.to_thread(
                self._install, self._folder, report, finished
            )
            # Os avisos de progresso já na fila do event loop saem antes dos estados seguintes
            await asyncio.sleep(0)
            if self._state == "downloading":
                self._publish("connecting")
            tunnel = self._tunnel(binary, self._folder / "config.yml", port)
            url = await tunnel.open()
            logger.info("Link pela internet: %s", url, extra=TERMINAL)
            self._publish("online", url=url)
            await tunnel.wait()
            self._publish("failed", error=LINK_DROPPED)
        except TunnelError as error:
            self._publish("failed", error=str(error))
        except Exception:
            logger.exception("Falha inesperada no link pela internet")
            self._publish("failed", error="Não foi possível gerar o link.")
        finally:
            finished.set()
            if tunnel is not None:
                await tunnel.close()

    def _report_download(self, finished: threading.Event, percent: int | None) -> None:
        if not finished.is_set():
            self._publish("downloading", percent=percent)

    def _publish(
        self,
        state: InternetLinkState,
        *,
        url: str | None = None,
        percent: int | None = None,
        error: str | None = None,
    ) -> None:
        self._state = state
        self._url = url
        self._percent = percent
        self._error = error
        notify("tunnel_status_update", self.status().to_json())


tunnel_manager = TunnelManager(app_files_dir() / "cloudflared")
