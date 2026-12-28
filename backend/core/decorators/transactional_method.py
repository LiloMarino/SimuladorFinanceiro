from collections.abc import Callable, Generator
from contextlib import contextmanager
from contextvars import ContextVar
from functools import wraps
from types import TracebackType
from typing import Concatenate, ParamSpec, TypeVar

from sqlalchemy.orm import Session

from backend.core.database import get_session_factory
from backend.core.utils import required

T = TypeVar("T")
P = ParamSpec("P")
R = TypeVar("R")

_DEPTH = "transactional_depth"

_session: ContextVar[Session | None] = ContextVar("unit_of_work_session", default=None)
_after_commit: ContextVar[list[Callable[[], None]] | None] = ContextVar(
    "unit_of_work_after_commit", default=None
)
_on_rollback: ContextVar[list[Callable[[], None]] | None] = ContextVar(
    "unit_of_work_on_rollback", default=None
)


def current_session() -> Session | None:
    """A sessão da unidade de trabalho aberta nesta thread, se houver."""
    return _session.get()


def after_commit(callback: Callable[[], None]) -> None:
    """
    Roda o callback quando o que foi gravado até aqui estiver confirmado: na hora,
    fora de uma unidade de trabalho; no commit dela, dentro. O rollback o descarta.
    """
    pending = _after_commit.get()
    if pending is None:
        callback()
    else:
        pending.append(callback)


def on_rollback(callback: Callable[[], None]) -> None:
    """
    Roda o callback se a unidade de trabalho for desfeita: quem guarda em memória o
    que gravou dentro dela o esquece aqui. Fora de uma unidade de trabalho cada
    chamada transacional é a própria transação e não há o que desfazer depois dela.
    """
    pending = _on_rollback.get()
    if pending is not None:
        pending.append(callback)


class unit_of_work:  # noqa: N801 - usado como bloco `with`, igual a um contextmanager
    """
    As chamadas transacionais dentro do bloco gravam numa transação só, confirmada
    ao sair dele; uma exceção desfaz o bloco inteiro. Um bloco aberto dentro de
    outro junta-se ao de fora.
    """

    def __enter__(self) -> None:
        self._owner = _session.get() is None
        if not self._owner:
            return
        self._pending: list[Callable[[], None]] = []
        self._undo: list[Callable[[], None]] = []
        self._session = get_session_factory()()
        self._session_token = _session.set(self._session)
        self._pending_token = _after_commit.set(self._pending)
        self._undo_token = _on_rollback.set(self._undo)

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc: BaseException | None,
        traceback: TracebackType | None,
    ) -> None:
        if not self._owner:
            return
        committed = False
        try:
            if exc_type is None:
                self._session.commit()
                committed = True
            else:
                self._session.rollback()
        finally:
            _session.reset(self._session_token)
            _after_commit.reset(self._pending_token)
            _on_rollback.reset(self._undo_token)
            self._session.close()
            if not committed:
                for undo in self._undo:
                    undo()
        if committed:
            for callback in self._pending:
                callback()


def transactional(
    func: Callable[Concatenate[T, Session, P], R],
) -> Callable[Concatenate[T, P], R]:
    @wraps(func)
    def wrapper(self: T, *args: P.args, **kwargs: P.kwargs) -> R:
        shared = current_session()
        if shared is not None:
            return _within(shared, func, self, *args, **kwargs)
        session = get_session_factory()()
        try:
            result = func(self, session, *args, **kwargs)
            session.commit()
        except Exception:
            session.rollback()
            raise
        else:
            return result
        finally:
            session.close()

    return wrapper


def _within(
    session: Session,
    func: Callable[Concatenate[T, Session, P], R],
    self: T,
    *args: P.args,
    **kwargs: P.kwargs,
) -> R:
    """
    Dentro da unidade de trabalho, a chamada grava na transação dela. Ao fim da
    chamada mais externa a sessão esquece os objetos carregados, e a chamada
    seguinte relê do banco, como numa sessão nova.
    """
    depth = session.info.get(_DEPTH, 0)
    session.info[_DEPTH] = depth + 1
    try:
        result = func(self, session, *args, **kwargs)
        session.flush()
        return result
    finally:
        session.info[_DEPTH] = depth
        if depth == 0:
            session.expunge_all()


@contextmanager
def savepoint() -> Generator[None]:
    """
    Dentro da unidade de trabalho, o bloco grava num savepoint: a exceção que sai
    dele desfaz só o que ele gravou, e quem a captura segue com o resto da
    transação. Os `on_rollback` registrados dentro do bloco rodam já com o banco de
    volta, e os `after_commit` dele são descartados. Fora dela, cada chamada
    transacional já é a própria transação.
    """
    session = _session.get()
    if session is None:
        yield
        return
    pending = required(_after_commit.get())
    undo = required(_on_rollback.get())
    pending_mark, undo_mark = len(pending), len(undo)
    try:
        with session.begin_nested():
            yield
    except BaseException:
        del pending[pending_mark:]
        undone = undo[undo_mark:]
        del undo[undo_mark:]
        for callback in undone:
            callback()
        raise
