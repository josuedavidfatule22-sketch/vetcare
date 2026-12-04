from contextlib import contextmanager
from typing import Optional
from psycopg.rows import dict_row
from psycopg_pool import ConnectionPool
from app.core.config import settings


class DatabaseSingleton:
    _instance: Optional["DatabaseSingleton"] = None
    _pool: Optional[ConnectionPool] = None

    def __new__(cls) -> "DatabaseSingleton":
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._pool = ConnectionPool(
                conninfo=settings.DATABASE_URL,
                min_size=1,
                max_size=5,
                open=False,
                kwargs={"row_factory": dict_row},
            )
        return cls._instance

    def open_pool(self) -> None:
        if self._pool is not None and self._pool.closed:
            self._pool.open()

    def close_pool(self) -> None:
        if self._pool is not None and not self._pool.closed:
            self._pool.close()

    @contextmanager
    def get_conn(self):
        if self._pool is None:
            raise RuntimeError("El pool de conexiones no ha sido inicializado.")
        with self._pool.connection() as conn:
            yield conn


db = DatabaseSingleton()