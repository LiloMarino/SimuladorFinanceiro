"""Convites da sala: rede local e link pela internet, sem rede e sem processo real."""

from __future__ import annotations

import asyncio
import hashlib
import io
import tarfile
import threading
import uuid
from collections.abc import Callable
from pathlib import Path
from types import SimpleNamespace
from typing import Any

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from backend import config
from backend.config import toml_settings
from backend.core.dto.user import UserDTO
from backend.features.tunnel import cloudflared, quick_tunnel, tunnel_manager
from backend.features.tunnel.cloudflared import Asset, TunnelError, ensure_cloudflared
from backend.features.tunnel.quick_tunnel import QuickTunnel, dns_resolves
from backend.features.tunnel.tunnel_manager import TunnelManager
from backend.routes.dependencies.auth import get_current_user
from backend.routes.tunnel import tunnel_router

LINK = "https://sala-do-jogo.trycloudflare.com"
PROGRAM = b"programa que gera o link" * 1000


class FakeResponse(io.BytesIO):
    def __init__(self, body: bytes, length: int | None = None):
        super().__init__(body)
        self.headers = {"Content-Length": str(len(body) if length is None else length)}


@pytest.fixture
def downloads(monkeypatch: pytest.MonkeyPatch) -> list[str]:
    """O programa de mentira no lugar do GitHub; a lista guarda os endereços pedidos."""
    requested: list[str] = []
    asset = Asset("cloudflared-teste.exe", hashlib.sha256(PROGRAM).hexdigest())

    def urlopen(url: str, timeout: float) -> FakeResponse:
        requested.append(url)
        return FakeResponse(PROGRAM)

    monkeypatch.setattr(cloudflared, "current_asset", lambda: asset)
    monkeypatch.setattr(cloudflared, "urlopen", urlopen)
    return requested


def install(folder: Path, progress: list[int | None] | None = None) -> Path:
    report = (progress if progress is not None else []).append
    return ensure_cloudflared(folder, report, threading.Event())


def files_in(folder: Path) -> list[str]:
    return sorted(path.name for path in folder.rglob("*") if path.is_file())


# ---------------------------------------------------------------------
# Download
# ---------------------------------------------------------------------


def test_the_program_is_downloaded_once_and_checked(
    tmp_path: Path, downloads: list[str]
):
    progress: list[int | None] = []

    binary = install(tmp_path, progress)

    assert binary.read_bytes() == PROGRAM
    assert downloads == [f"{cloudflared.RELEASE_URL}/cloudflared-teste.exe"]
    assert "/2026.12.2/" in downloads[0]
    assert progress[0] == 0
    assert progress[-1] == 100
    assert files_in(tmp_path) == ["cloudflared-teste.exe"]

    again: list[int | None] = []
    assert install(tmp_path, again) == binary
    assert len(downloads) == 1
    assert again == []


def test_a_file_that_differs_from_the_published_one_is_deleted(
    tmp_path: Path, downloads: list[str], monkeypatch: pytest.MonkeyPatch
):
    monkeypatch.setattr(
        cloudflared, "urlopen", lambda url, timeout: FakeResponse(b"outra coisa")
    )

    with pytest.raises(TunnelError, match="não é o original"):
        install(tmp_path)

    assert files_in(tmp_path) == []


def test_a_corrupted_file_on_disk_is_downloaded_again(
    tmp_path: Path, downloads: list[str]
):
    binary = install(tmp_path)
    binary.write_bytes(b"estragado")

    assert install(tmp_path).read_bytes() == PROGRAM
    assert len(downloads) == 2


def test_a_download_cut_short_is_a_network_failure(
    tmp_path: Path, downloads: list[str], monkeypatch: pytest.MonkeyPatch
):
    monkeypatch.setattr(
        cloudflared,
        "urlopen",
        lambda url, timeout: FakeResponse(PROGRAM[:100], length=len(PROGRAM)),
    )

    with pytest.raises(TunnelError, match="Confira a internet"):
        install(tmp_path)

    assert files_in(tmp_path) == []


def test_without_internet_the_reason_is_shown(
    tmp_path: Path, downloads: list[str], monkeypatch: pytest.MonkeyPatch
):
    def offline(url: str, timeout: float):
        raise OSError("sem rede")

    monkeypatch.setattr(cloudflared, "urlopen", offline)

    with pytest.raises(TunnelError, match="Confira a internet"):
        install(tmp_path)


def test_a_system_without_the_program_is_refused(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
):
    monkeypatch.setattr(cloudflared.platform, "machine", lambda: "riscv64")

    with pytest.raises(TunnelError, match="use uma VPN"):
        install(tmp_path)

    assert files_in(tmp_path) == []


@pytest.mark.parametrize(
    ("system", "machine", "name"),
    [
        ("win32", "AMD64", "cloudflared-windows-amd64.exe"),
        ("linux", "x86_64", "cloudflared-linux-amd64"),
        ("linux", "aarch64", "cloudflared-linux-arm64"),
        ("darwin", "arm64", "cloudflared-darwin-arm64.tgz"),
    ],
)
def test_each_system_has_its_file(
    monkeypatch: pytest.MonkeyPatch, system: str, machine: str, name: str
):
    monkeypatch.setattr(cloudflared.sys, "platform", system)
    monkeypatch.setattr(cloudflared.platform, "machine", lambda: machine)

    asset = cloudflared.current_asset()

    assert asset is not None
    assert asset.name == name


def test_only_the_program_leaves_the_compressed_file(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
):
    packed = io.BytesIO()
    with tarfile.open(fileobj=packed, mode="w:gz") as tar:
        for name, body in (("cloudflared", PROGRAM), ("leia-me", b"x")):
            member = tarfile.TarInfo(name)
            member.size = len(body)
            tar.addfile(member, io.BytesIO(body))
    archive = packed.getvalue()
    asset = Asset("cloudflared-teste.tgz", hashlib.sha256(archive).hexdigest())
    monkeypatch.setattr(cloudflared, "current_asset", lambda: asset)
    monkeypatch.setattr(
        cloudflared, "urlopen", lambda url, timeout: FakeResponse(archive)
    )

    binary = install(tmp_path)

    assert binary.name == "cloudflared"
    assert binary.read_bytes() == PROGRAM
    assert files_in(tmp_path) == ["cloudflared", "cloudflared-teste.tgz"]


# ---------------------------------------------------------------------
# O processo do túnel
# ---------------------------------------------------------------------


class FakeProcess:
    pid = 4321

    def __init__(self, lines: list[str], exits: bool):
        self.returncode: int | None = None
        self.stderr = asyncio.StreamReader()
        self._exited = asyncio.Event()
        for line in lines:
            self.stderr.feed_data(f"{line}\n".encode())
        if exits:
            self.kill()

    def kill(self) -> None:
        self.returncode = 1
        self.stderr.feed_eof()
        self._exited.set()

    async def wait(self) -> int:
        await self._exited.wait()
        return 1


CONNECTED = [
    f"INF |  {LINK}  |",
    "INF Registered tunnel connection connIndex=0",
]


def spawn_fake(
    monkeypatch: pytest.MonkeyPatch, lines: list[str], exits: bool = False
) -> SimpleNamespace:
    spawned = SimpleNamespace(command=(), process=None, pinned=[])

    async def spawn(*command: str, **_: Any) -> FakeProcess:
        spawned.command = command
        spawned.process = FakeProcess(lines, exits)
        return spawned.process

    monkeypatch.setattr(quick_tunnel.asyncio, "create_subprocess_exec", spawn)
    monkeypatch.setattr(quick_tunnel, "end_with_this_process", spawned.pinned.append)
    monkeypatch.setattr(quick_tunnel, "DNS_RETRY_SECONDS", 0)
    return spawned


def test_the_link_is_returned_only_after_the_public_dns_answers(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
):
    spawned = spawn_fake(monkeypatch, CONNECTED)
    asked: list[str] = []

    def resolves(host: str) -> bool:
        asked.append(host)
        return len(asked) == 3

    monkeypatch.setattr(quick_tunnel, "dns_resolves", resolves)

    async def scenario() -> str:
        tunnel = QuickTunnel(Path("cloudflared"), tmp_path / "config.yml", 8000)
        url = await tunnel.open()
        await tunnel.close()
        return url

    assert asyncio.run(scenario()) == LINK
    assert asked == ["sala-do-jogo.trycloudflare.com"] * 3
    assert spawned.command[1:3] == ("tunnel", "--no-autoupdate")
    assert spawned.command[-1] == "http://127.0.0.1:8000"
    assert Path(spawned.command[4]).read_text("utf-8") == ""
    assert spawned.pinned == [4321]
    assert spawned.process.returncode is not None


def test_a_dns_that_never_answers_fails_and_ends_the_process(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
):
    spawned = spawn_fake(monkeypatch, CONNECTED)
    monkeypatch.setattr(quick_tunnel, "dns_resolves", lambda host: False)
    monkeypatch.setattr(quick_tunnel, "DNS_TIMEOUT_SECONDS", 0)

    async def scenario() -> None:
        tunnel = QuickTunnel(Path("cloudflared"), tmp_path / "config.yml", 8000)
        try:
            with pytest.raises(TunnelError, match="não ficou disponível a tempo"):
                await tunnel.open()
        finally:
            await tunnel.close()

    asyncio.run(scenario())
    assert spawned.process.returncode is not None


def test_a_program_that_exits_before_connecting_fails(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
):
    refused = ['ERR Post "https://api.trycloudflare.com/tunnel": 429']
    spawn_fake(monkeypatch, refused, exits=True)

    async def scenario() -> None:
        tunnel = QuickTunnel(Path("cloudflared"), tmp_path / "config.yml", 8000)
        with pytest.raises(TunnelError, match="não respondeu"):
            await tunnel.open()

    asyncio.run(scenario())


@pytest.mark.parametrize(
    ("answer", "resolved"),
    [(b'{"Status": 0, "Answer": [{"data": "1.2.3.4"}]}', True), (b"{}", False)],
)
def test_the_dns_query_reads_the_answer(
    monkeypatch: pytest.MonkeyPatch, answer: bytes, resolved: bool
):
    requests: list[Any] = []

    def urlopen(request: Any, timeout: float) -> io.BytesIO:
        requests.append(request)
        return io.BytesIO(answer)

    monkeypatch.setattr(quick_tunnel, "urlopen", urlopen)

    assert dns_resolves("sala.trycloudflare.com") is resolved
    assert requests[0].full_url == (
        "https://cloudflare-dns.com/dns-query?name=sala.trycloudflare.com&type=A"
    )
    assert requests[0].get_header("Accept") == "application/dns-json"


# ---------------------------------------------------------------------
# Estado do link
# ---------------------------------------------------------------------


class FakeTunnel:
    def __init__(self) -> None:
        self.dropped = asyncio.Event()
        self.closed = False

    async def open(self) -> str:
        return LINK

    async def wait(self) -> None:
        await self.dropped.wait()

    async def close(self) -> None:
        self.closed = True


@pytest.fixture
def published(monkeypatch: pytest.MonkeyPatch) -> list[dict[str, Any]]:
    events: list[dict[str, Any]] = []

    def notify(event: str, payload: dict[str, Any]) -> None:
        assert event == "tunnel_status_update"
        events.append(payload)

    monkeypatch.setattr(tunnel_manager, "notify", notify)
    return events


def states(events: list[dict[str, Any]]) -> list[str]:
    return [event["internet_state"] for event in events]


def manager(
    install: Callable[..., Path] = lambda *_: Path("cloudflared"),
) -> tuple[TunnelManager, list[FakeTunnel]]:
    tunnels: list[FakeTunnel] = []

    def open_tunnel(*_: Any) -> Any:
        tunnels.append(FakeTunnel())
        return tunnels[-1]

    return TunnelManager(Path("pasta"), install, open_tunnel), tunnels


async def until(condition: Callable[[], bool]) -> None:
    async with asyncio.timeout(5):
        while not condition():
            await asyncio.sleep(0.01)


def test_two_clicks_open_a_single_link(published: list[dict[str, Any]]):
    installs: list[int] = []

    def install(
        folder: Path, report: Callable[[int | None], None], _: threading.Event
    ) -> Path:
        installs.append(1)
        report(0)
        report(50)
        return folder / "cloudflared"

    async def scenario() -> None:
        links, tunnels = manager(install)
        assert links.start().internet_state == "connecting"
        assert links.start().internet_state == "connecting"
        await until(lambda: links.status().internet_state == "online")
        assert links.start().internet_url == LINK
        assert len(tunnels) == 1
        await links.stop()
        assert tunnels[0].closed

    asyncio.run(scenario())

    assert installs == [1]
    assert states(published) == [
        "connecting",
        "downloading",
        "downloading",
        "connecting",
        "online",
        "off",
    ]
    assert [event["download_percent"] for event in published[1:3]] == [0, 50]
    assert published[-1]["internet_url"] is None


def test_progress_still_queued_does_not_overwrite_the_link(
    published: list[dict[str, Any]], monkeypatch: pytest.MonkeyPatch
):
    """A instalação que acaba na hora devolve o resultado sem o event loop girar."""

    async def finished_at_once(function: Callable[..., Path], *args: Any) -> Path:
        return function(*args)

    def install(
        folder: Path, report: Callable[[int | None], None], _: threading.Event
    ) -> Path:
        report(50)
        return folder / "cloudflared"

    monkeypatch.setattr(tunnel_manager.asyncio, "to_thread", finished_at_once)

    async def scenario() -> None:
        links, _ = manager(install)
        links.start()
        await until(lambda: links.status().internet_state == "online")
        await links.stop()

    asyncio.run(scenario())

    assert states(published) == [
        "connecting",
        "downloading",
        "connecting",
        "online",
        "off",
    ]


def test_a_link_that_drops_is_reported_and_can_be_generated_again(
    published: list[dict[str, Any]],
):
    async def scenario() -> None:
        links, tunnels = manager()
        links.start()
        await until(lambda: links.status().internet_state == "online")

        tunnels[0].dropped.set()
        await until(lambda: links.status().internet_state == "failed")
        status = links.status()
        assert status.internet_url is None
        assert status.error == tunnel_manager.LINK_DROPPED

        links.start()
        await until(lambda: links.status().internet_state == "online")
        assert len(tunnels) == 2
        assert tunnels[0].closed
        await links.stop()

    asyncio.run(scenario())


def test_turning_off_during_the_download_cancels_it(
    published: list[dict[str, Any]],
):
    interrupted = threading.Event()

    def install(
        folder: Path,
        report: Callable[[int | None], None],
        cancelled: threading.Event,
    ) -> Path:
        report(10)
        if cancelled.wait(5):
            interrupted.set()
        report(20)
        return folder / "cloudflared"

    async def scenario() -> None:
        links, tunnels = manager(install)
        links.start()
        await until(lambda: links.status().internet_state == "downloading")
        await links.stop()
        await asyncio.to_thread(interrupted.wait, 5)
        await asyncio.sleep(0.05)
        assert links.status().internet_state == "off"
        assert tunnels == []

    asyncio.run(scenario())

    assert interrupted.is_set()
    assert states(published) == ["connecting", "downloading", "off"]


def test_a_failure_carries_the_reason(published: list[dict[str, Any]]):
    def install(*_: Any) -> Path:
        raise TunnelError("Sem programa para este sistema.")

    async def scenario() -> None:
        links, _ = manager(install)
        links.start()
        await until(lambda: links.status().internet_state == "failed")
        assert links.status().error == "Sem programa para este sistema."
        await links.stop()
        assert links.status().internet_state == "off"

    asyncio.run(scenario())


def test_turning_off_what_is_off_says_nothing(published: list[dict[str, Any]]):
    links, _ = manager()

    asyncio.run(links.stop())

    assert published == []


# ---------------------------------------------------------------------
# Rotas e configuração
# ---------------------------------------------------------------------


@pytest.mark.parametrize("path", ["/api/tunnel/start", "/api/tunnel/stop"])
def test_only_the_host_generates_and_turns_off(path: str):
    app = FastAPI()
    app.include_router(tunnel_router)
    nickname = f"{config.toml.host.nickname}-convidado"
    guest = UserDTO(id=2, client_id=uuid.uuid4(), nickname=nickname)
    app.dependency_overrides[get_current_user] = lambda: guest

    assert TestClient(app).post(path).status_code == 403


def test_a_config_that_still_names_a_provider_loads(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
):
    path = tmp_path / "config.toml"
    path.write_text('[server]\nport = 8123\nprovider = "lan"\n', "utf-8")
    monkeypatch.setattr(toml_settings, "CONFIG_PATH", path)

    settings = toml_settings.load_toml_settings()

    assert settings.server.port == 8123
    assert "provider" not in settings.server.model_dump()
