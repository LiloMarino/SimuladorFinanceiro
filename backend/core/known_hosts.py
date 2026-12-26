"""O nome pelo qual o navegador chama o servidor, conferido antes de qualquer rota ou socket.

Quem abre o jogo chega por um endereço conhecido: este computador, um IP da rede ou da VPN,
o nome do computador ou o link pela internet. Um site qualquer que aponte o próprio domínio
para cá traz o nome dele no Host, e a conferência o para aqui."""

import socket
from ipaddress import ip_address

from starlette.responses import PlainTextResponse
from starlette.types import ASGIApp, Receive, Scope, Send

TUNNEL_SUFFIX = ".trycloudflare.com"
REFUSED = "Endereço não reconhecido. Abra o jogo pelo endereço que o host mandou."
# Código do WebSocket para conexão recusada por regra do servidor
POLICY_VIOLATION = 1008


def _without_port(host: str) -> str:
    """O nome do Host, em minúsculas; o IPv6 vem entre colchetes."""
    if host.startswith("["):
        return host[1:].partition("]")[0].lower()
    return host.partition(":")[0].lower()


def _is_ip(name: str) -> bool:
    try:
        ip_address(name)
    except ValueError:
        return False
    return True


def is_known_host(host: str) -> bool:
    name = _without_port(host)
    computer = socket.gethostname().lower()
    return (
        name in {"localhost", computer, f"{computer}.local"}
        or name.endswith(TUNNEL_SUFFIX)
        or _is_ip(name)
    )


class KnownHostMiddleware:
    """Por fora do app inteiro: vale para as rotas, a interface e o Socket.IO."""

    def __init__(self, app: ASGIApp) -> None:
        self._app = app

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] not in {"http", "websocket"}:
            await self._app(scope, receive, send)
            return

        hosts = [
            value.decode("latin-1")
            for name, value in scope["headers"]
            if name == b"host"
        ]
        if len(hosts) == 1 and is_known_host(hosts[0]):
            await self._app(scope, receive, send)
        elif scope["type"] == "http":
            await PlainTextResponse(REFUSED, status_code=400)(scope, receive, send)
        else:
            await send({"type": "websocket.close", "code": POLICY_VIOLATION})
