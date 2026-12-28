"""O que acontece quando o app não sobe: o erro no log e a janela do executável à espera."""

import sys

import pytest

import main
from backend.core.migration import MigrationError


@pytest.fixture
def pauses(monkeypatch: pytest.MonkeyPatch) -> list[str]:
    """As vezes em que a janela esperou o Enter."""
    asked: list[str] = []
    monkeypatch.setattr("builtins.input", asked.append)
    return asked


@pytest.fixture
def logged(monkeypatch: pytest.MonkeyPatch) -> list[str]:
    messages: list[str] = []
    monkeypatch.setattr(
        main.logger,
        "critical",
        lambda message, **_kwargs: messages.append(str(message)),
    )
    return messages


def stop_with(monkeypatch: pytest.MonkeyPatch, error: BaseException) -> object:
    """Roda o app com `error` na subida e devolve o código de saída."""

    def serve() -> None:
        raise error

    monkeypatch.setattr(main, "serve", serve)
    with pytest.raises(SystemExit) as stop:
        main.run()
    return stop.value.code


@pytest.mark.parametrize(
    ("error", "message"),
    [
        (MigrationError("o banco é de uma versão mais nova"), "versão mais nova"),
        (RuntimeError("falha de propósito"), "erro inesperado"),
    ],
)
@pytest.mark.parametrize("frozen", [True, False])
def test_an_error_is_logged_and_only_the_executable_waits(
    monkeypatch, pauses, logged, error, message, frozen
):
    monkeypatch.setattr(sys, "frozen", frozen, raising=False)

    assert stop_with(monkeypatch, error) == 1

    assert len(logged) == 1
    assert message in logged[0]
    assert len(pauses) == int(frozen)


@pytest.mark.parametrize(("code", "waits"), [(3, True), (0, False), (None, False)])
def test_the_executable_waits_only_when_the_server_exits_with_an_error(
    monkeypatch, pauses, code, waits
):
    monkeypatch.setattr(sys, "frozen", True, raising=False)

    assert stop_with(monkeypatch, SystemExit(code)) == code

    assert bool(pauses) == waits
