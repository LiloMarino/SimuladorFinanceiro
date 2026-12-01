"""A requisição HTTP das fontes externas de dados: cabeçalhos e prazo iguais para todas."""

from contextlib import AbstractContextManager
from typing import IO
from urllib.request import Request, urlopen

TIMEOUT_SECONDS = 30


def open_url(url: str, accept: str) -> AbstractContextManager[IO[bytes]]:
    """Abre `url` pedindo o formato `accept`; o prazo de resposta é `TIMEOUT_SECONDS`."""
    request = Request(  # noqa: S310
        url, headers={"Accept": accept, "User-Agent": "SimuladorFinanceiro"}
    )
    return urlopen(request, timeout=TIMEOUT_SECONDS)  # noqa: S310
