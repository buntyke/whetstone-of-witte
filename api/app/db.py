import os
from contextlib import contextmanager

from psycopg.rows import dict_row
from psycopg_pool import ConnectionPool

pool = ConnectionPool(os.environ["DATABASE_URL"], min_size=1, max_size=5, kwargs={"row_factory": dict_row}, open=False)


@contextmanager
def tx():
    with pool.connection() as conn:
        with conn.transaction():
            yield conn


def all_rows(sql, *args):
    with pool.connection() as conn:
        return conn.execute(sql, args).fetchall()


def one(sql, *args):
    with pool.connection() as conn:
        return conn.execute(sql, args).fetchone()


def total_points(conn=None) -> int:
    sql = "SELECT (SELECT coalesce(sum(points),0) FROM theory_ack) + (SELECT coalesce(sum(points),0) FROM exercise_progress) AS p"
    if conn is not None:
        return conn.execute(sql).fetchone()["p"]
    return one(sql)["p"]
