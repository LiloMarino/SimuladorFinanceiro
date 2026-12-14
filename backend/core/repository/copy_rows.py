"""A gravação em lote pelo COPY do psycopg, na transação da sessão."""

from collections.abc import Sequence

import psycopg
from psycopg import Connection, sql
from psycopg.types.json import Jsonb
from sqlalchemy.exc import DBAPIError
from sqlalchemy.orm import Session

from backend.core.models.models import Base


def copy_rows(
    session: Session, model: type[Base], rows: Sequence[dict[str, object]]
) -> None:
    """
    Grava `rows` em `model` na ordem dada: o COPY numera o `id` de identidade nessa
    ordem, a mesma em que os leitores ordenam por `(event_date, id)`. Toda linha traz as
    mesmas colunas, e a que fica de fora leva o padrão do banco. O valor `dict` é JSON.
    """
    if not rows:
        return
    columns = list(rows[0])
    statement = sql.SQL("COPY {} ({}) FROM STDIN").format(
        sql.Identifier(model.__tablename__),
        sql.SQL(", ").join(sql.Identifier(column) for column in columns),
    )
    # O pendente da sessão vai antes, porque as linhas do lote podem apontar para ele. A
    # conexão da sessão é a da transação: o COPY entra no mesmo commit ou rollback
    session.flush()
    connection: Connection = session.connection().connection.driver_connection  # pyright: ignore[reportAssignmentType]
    try:
        with connection.cursor().copy(statement) as copy:
            for row in rows:
                copy.write_row(
                    [
                        Jsonb(value) if isinstance(value, dict) else value
                        for value in (row[column] for column in columns)
                    ]
                )
    except psycopg.Error as error:
        # A falha do banco sai como a do SQLAlchemy, a mesma de um INSERT pela sessão
        raise DBAPIError.instance(
            statement.as_string(), None, error, psycopg.Error
        ) from error
