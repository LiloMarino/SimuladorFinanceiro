"""Um link pela internet no ar: o processo do Quick Tunnel da Cloudflare."""

import asyncio
import http.client
import json
import logging
import re
import subprocess
from collections import deque
from contextlib import suppress
from pathlib import Path
from urllib.parse import urlsplit
from urllib.request import Request, urlopen

from backend.core.child_process import end_with_this_process, parent_death_signal
from backend.features.tunnel.cloudflared import TunnelError

logger = logging.getLogger(__name__)

# `api.trycloudflare.com` aparece nas mensagens de erro e não é o link da sala
PUBLIC_URL = re.compile(r"https://(?!api\.)[a-z0-9-]+\.trycloudflare\.com")
REGISTERED = "Registered tunnel connection"
DNS_URL = "https://cloudflare-dns.com/dns-query?name={host}&type=A"
CONNECT_TIMEOUT_SECONDS = 60
DNS_TIMEOUT_SECONDS = 30
DNS_RETRY_SECONDS = 1.0

NO_ANSWER = "O serviço que gera o link não respondeu. Tente de novo em instantes."


def dns_resolves(host: str) -> bool:
    """Pergunta ao DNS público por HTTPS, sem passar pelo cache deste computador."""
    request = Request(  # noqa: S310
        DNS_URL.format(host=host), headers={"accept": "application/dns-json"}
    )
    try:
        with urlopen(request, timeout=5) as response:  # noqa: S310
            return bool(json.load(response).get("Answer"))
    except (OSError, ValueError, http.client.HTTPException):
        return False


class QuickTunnel:
    """`open()` devolve o endereço já utilizável, `wait()` espera cair e `close()` encerra."""

    def __init__(self, binary: Path, config_file: Path, port: int):
        self._binary = binary
        self._config_file = config_file
        self._port = port
        self._process: asyncio.subprocess.Process | None = None
        self._reader: asyncio.Task[None] | None = None
        # Marcado quando o processo anuncia o link conectado ou fecha a saída
        self._settled = asyncio.Event()
        self._url: str | None = None
        self._registered = False
        self._tail: deque[str] = deque(maxlen=15)

    async def open(self) -> str:
        # Um arquivo de configuração próprio e vazio: com um `~/.cloudflared/config.yml`
        # no computador, o Quick Tunnel não abre
        self._config_file.parent.mkdir(parents=True, exist_ok=True)
        self._config_file.write_text("", "utf-8")
        try:
            self._process = await asyncio.create_subprocess_exec(
                str(self._binary),
                "tunnel",
                "--no-autoupdate",
                "--config",
                str(self._config_file.resolve()),
                "--url",
                f"http://127.0.0.1:{self._port}",
                stdin=subprocess.DEVNULL,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.PIPE,
                creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
                preexec_fn=parent_death_signal(),
            )
        except OSError as error:
            logger.warning("O cloudflared não abriu: %s", error)
            raise TunnelError(
                "Não foi possível abrir o programa que gera o link. "
                "Confira se o antivírus não o bloqueou."
            ) from error
        end_with_this_process(self._process.pid)
        self._reader = asyncio.create_task(self._read(self._process))

        with suppress(TimeoutError):
            await asyncio.wait_for(self._settled.wait(), CONNECT_TIMEOUT_SECONDS)
        if not (self._url and self._registered):
            logger.warning("O cloudflared não conectou:\n%s", "\n".join(self._tail))
            raise TunnelError(NO_ANSWER)
        await self._wait_for_dns(self._url)
        return self._url

    async def wait(self) -> None:
        if self._process is not None:
            await self._process.wait()
            logger.warning(
                "O cloudflared encerrou com código %s:\n%s",
                self._process.returncode,
                "\n".join(self._tail),
            )

    async def close(self) -> None:
        if self._process is not None and self._process.returncode is None:
            with suppress(ProcessLookupError):
                self._process.kill()
            await self._process.wait()
        if self._reader is not None:
            self._reader.cancel()
            await asyncio.wait([self._reader])

    async def _read(self, process: asyncio.subprocess.Process) -> None:
        """Lê a saída até o fim: o pipe cheio travaria o processo."""
        try:
            while process.stderr and (line := await process.stderr.readline()):
                text = line.decode("utf-8", errors="replace").rstrip()
                logger.debug("cloudflared: %s", text)
                self._tail.append(text)
                if match := PUBLIC_URL.search(text):
                    self._url = match.group()
                if REGISTERED in text:
                    self._registered = True
                if self._url and self._registered:
                    self._settled.set()
        finally:
            self._settled.set()

    async def _wait_for_dns(self, url: str) -> None:
        """
        O endereço só sai daqui quando o DNS público responde: um acesso antes disso
        deixa o computador um bom tempo sem encontrar o link.
        """
        host = urlsplit(url).hostname or ""
        loop = asyncio.get_running_loop()
        deadline = loop.time() + DNS_TIMEOUT_SECONDS
        while not await asyncio.to_thread(dns_resolves, host):
            if loop.time() >= deadline:
                raise TunnelError(
                    "O link foi criado, mas não ficou disponível a tempo. Tente de novo."
                )
            await asyncio.sleep(DNS_RETRY_SECONDS)
        if self._process is not None and self._process.returncode is not None:
            raise TunnelError(NO_ANSWER)
