"""O tamanho máximo do corpo de uma requisição, contado enquanto ele chega.

O FastAPI lê o corpo inteiro antes das dependências da rota, inclusive a da permissão: o
limite fica no caminho da leitura para valer também para quem não pode usar a rota."""

from starlette.types import ASGIApp, Message, Receive, Scope, Send

from backend.core.exceptions.http_exceptions import ContentTooLargeError

# O maior envio é o CSV de preços, de até 5 MB; a folga é a do envelope do formulário
MAX_BODY_BYTES = 6 * 1024 * 1024


class BodyLimitMiddleware:
    def __init__(self, app: ASGIApp) -> None:
        self._app = app

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "http":
            await self._app(scope, receive, send)
            return

        received = 0

        async def counted() -> Message:
            nonlocal received
            message = await receive()
            received += len(message.get("body", b""))
            if received > MAX_BODY_BYTES:
                raise ContentTooLargeError()
            return message

        await self._app(scope, counted, send)
