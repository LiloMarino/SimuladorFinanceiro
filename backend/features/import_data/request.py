"""A requisição HTTP das fontes externas de dados: formato e prazo iguais para todas."""

from contextlib import AbstractContextManager
from typing import IO
from urllib.request import Request, urlopen

TIMEOUT_SECONDS = 30


def open_url(url: str, accept: str) -> AbstractContextManager[IO[bytes]]:
    """
    Abre `url` pedindo o formato `accept`; o prazo de resposta é `TIMEOUT_SECONDS`.

    O pedido se identifica com o User-Agent padrão do urllib: o FRED só responde a
    clientes que reconhece e derruba a conexão dos demais.
    """
    request = Request(url, headers={"Accept": accept})  # noqa: S310
    return urlopen(request, timeout=TIMEOUT_SECONDS)  # noqa: S310
