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
                check=ConnectionPool.check_connection,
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

    def fetch_all(self, sql: str, params: Optional[tuple] = None) -> list[dict]:
        """Ejecuta un SELECT y devuelve todas las filas como lista de diccionarios."""
        with self.get_conn() as conn:
            with conn.cursor() as cur:
                cur.execute(sql, params)
                return cur.fetchall()

    def fetch_one(self, sql: str, params: Optional[tuple] = None) -> Optional[dict]:
        """Ejecuta un SELECT y devuelve una sola fila (o None si no existe)."""
        with self.get_conn() as conn:
            with conn.cursor() as cur:
                cur.execute(sql, params)
                return cur.fetchone()

    def execute_returning(self, sql: str, params: Optional[tuple] = None) -> Optional[dict]:
        """Ejecuta INSERT/UPDATE/DELETE con RETURNING, hace commit y devuelve la fila."""
        with self.get_conn() as conn:
            with conn.cursor() as cur:
                cur.execute(sql, params)
                row = cur.fetchone()
            conn.commit()
            return row


db = DatabaseSingleton()