"""
O programa que abre o link pela internet (`cloudflared`): versão fixa, baixada no
primeiro uso e conferida pelo SHA-256 publicado.
"""

import hashlib
import http.client
import logging
import os
import platform
import shutil
import sys
import tarfile
import tempfile
import threading
from collections.abc import Callable
from contextlib import suppress
from dataclasses import dataclass
from pathlib import Path
from urllib.request import urlopen

logger = logging.getLogger(__name__)

VERSION = "2026.12.2"
RELEASE_URL = f"https://github.com/cloudflare/cloudflared/releases/download/{VERSION}"
TIMEOUT_SECONDS = 30
CHUNK_BYTES = 256 * 1024

DOWNLOAD_FAILED = (
    "Não foi possível baixar o programa que gera o link. "
    "Confira a internet e tente de novo."
)


class TunnelError(RuntimeError):
    """Motivo, em texto de tela, de o link pela internet não ter ficado no ar."""


@dataclass(frozen=True)
class Asset:
    name: str
    sha256: str


ASSETS: dict[tuple[str, str], Asset] = {
    ("win32", "amd64"): Asset(
        "cloudflared-windows-amd64.exe",
        "6957105acaf646bd45a85f651057bde93738a7124dc41d6324f8abfe530a7264",
    ),
    ("linux", "amd64"): Asset(
        "cloudflared-linux-amd64",
        "758796d8fdea3c095a6899865e50a7a80b99d12d63a6e0e881ac14dcb1da51c2",
    ),
    ("linux", "arm64"): Asset(
        "cloudflared-linux-arm64",
        "4dcab96c353485a9b7f3919c2762f2875560553469460c821a696b6f16e2d947",
    ),
    ("darwin", "amd64"): Asset(
        "cloudflared-darwin-amd64.tgz",
        "f64432dc7b116f78f70853900cc2bb2fd8bc2d9b38acd704b23dcdce2cacfa97",
    ),
    ("darwin", "arm64"): Asset(
        "cloudflared-darwin-arm64.tgz",
        "9a01239dc2fbdb1af4b7ea7230db612069ae2e6a2ca4466ee70e18b04b7156e3",
    ),
}

MACHINES = {"amd64": "amd64", "x86_64": "amd64", "arm64": "arm64", "aarch64": "arm64"}


def current_asset() -> Asset | None:
    machine = MACHINES.get(platform.machine().lower(), "")
    return ASSETS.get((sys.platform, machine))


def ensure_cloudflared(
    folder: Path,
    on_progress: Callable[[int | None], None],
    cancelled: threading.Event,
) -> Path:
    """
    Devolve o executável pronto em `<folder>/<versão>`, baixando quando falta. Bloqueia:
    roda fora do event loop. `on_progress` recebe o percentual só quando há download, e
    `cancelled` o interrompe.
    """
    asset = current_asset()
    if asset is None:
        raise TunnelError(
            "Este computador não tem uma versão do programa que gera o link. "
            "Para quem está fora da sua rede, use uma VPN."
        )
    versioned = folder / VERSION
    target = versioned / asset.name
    try:
        versioned.mkdir(parents=True, exist_ok=True)
        if not (target.exists() and _sha256(target) == asset.sha256):
            target.unlink(missing_ok=True)
            _download(asset, target, on_progress, cancelled)
        binary = _extract(target) if asset.name.endswith(".tgz") else target
        if sys.platform != "win32":
            binary.chmod(0o755)
    except (OSError, tarfile.TarError, KeyError) as error:
        logger.warning("Falha ao preparar o cloudflared em %s: %s", versioned, error)
        raise TunnelError(
            "Não foi possível gravar o programa que gera o link. Confira o espaço em "
            "disco e se o antivírus não bloqueou a pasta do jogo."
        ) from error
    return binary.resolve()


def _sha256(path: Path) -> str:
    with path.open("rb") as file:
        return hashlib.file_digest(file, "sha256").hexdigest()


def _download(
    asset: Asset,
    target: Path,
    on_progress: Callable[[int | None], None],
    cancelled: threading.Event,
) -> None:
    """Baixa num arquivo temporário, que só ganha o nome final depois de conferido."""
    for stale in target.parent.glob("*.partial"):
        with suppress(OSError):
            stale.unlink()
    handle, name = tempfile.mkstemp(dir=target.parent, suffix=".partial")
    partial = Path(name)
    try:
        with os.fdopen(handle, "wb") as file:
            digest = _fetch(
                f"{RELEASE_URL}/{asset.name}", file.write, on_progress, cancelled
            )
        if digest != asset.sha256:
            logger.warning("SHA-256 do %s não confere: %s", asset.name, digest)
            raise TunnelError(
                "O arquivo baixado não é o original e foi apagado. Tente de novo."
            )
        partial.replace(target)
    finally:
        partial.unlink(missing_ok=True)


def _fetch(
    url: str,
    write: Callable[[bytes], object],
    on_progress: Callable[[int | None], None],
    cancelled: threading.Event,
) -> str:
    """Grava o conteúdo do endereço por `write` e devolve o SHA-256 do que chegou."""
    digest = hashlib.sha256()
    received = 0
    logger.info("Baixando %s", url)
    try:
        with urlopen(url, timeout=TIMEOUT_SECONDS) as response:  # noqa: S310
            total = int(response.headers.get("Content-Length") or 0)
            percent = 0 if total else None
            on_progress(percent)
            while True:
                if cancelled.is_set():
                    raise TunnelError(DOWNLOAD_FAILED)
                chunk = response.read(CHUNK_BYTES)
                if not chunk:
                    break
                write(chunk)
                digest.update(chunk)
                received += len(chunk)
                if total and (current := received * 100 // total) != percent:
                    percent = current
                    on_progress(percent)
    except (OSError, http.client.HTTPException) as error:
        logger.warning("Falha ao baixar %s: %s", url, error)
        raise TunnelError(DOWNLOAD_FAILED) from error
    if received < total:
        logger.warning("Download de %s incompleto: %s de %s", url, received, total)
        raise TunnelError(DOWNLOAD_FAILED)
    return digest.hexdigest()


def _extract(archive: Path) -> Path:
    """Tira do `.tgz` conferido só o executável."""
    binary = archive.parent / "cloudflared"
    partial = archive.parent / "cloudflared.partial"
    with tarfile.open(archive) as tar:
        source = tar.extractfile("cloudflared")
        if source is None:
            raise KeyError("cloudflared")
        with source, partial.open("wb") as destination:
            shutil.copyfileobj(source, destination)
    partial.replace(binary)
    return binary
