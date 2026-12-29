
import re
import psycopg2
from psycopg2 import pool
from psycopg2.extras import RealDictCursor
from flask import session
from backend.config import Config


_pool = None


PRIMARY_KEYS = {
    'users': 'user_id',
    'network_measurements': 'measurement_id',
    'anomaly_alerts': 'alert_id',
    'student_reports': 'report_id',
    'report_correlations': 'correlation_id',
    'audit_logs': 'log_id',
}


def get_pool():
    global _pool

    if _pool is None:
        if not Config.DATABASE_URL:
            raise RuntimeError(
                'DATABASE_URL is not configured.'
            )

        _pool = pool.ThreadedConnectionPool(
            1,
            Config.DB_POOL_SIZE,
            dsn=Config.DATABASE_URL
        )

    return _pool


def get_db_connection():
    return get_pool().getconn()


def release_db_connection(conn):
    if conn:
        get_pool().putconn(conn)


def query_all(sql, params=()):
    conn = get_db_connection()

    try:
        with conn.cursor(
            cursor_factory=RealDictCursor
        ) as cur:
            cur.execute(sql, params)
            return cur.fetchall()

    finally:
        conn.rollback()
        release_db_connection(conn)


def query_one(sql, params=()):
    rows = query_all(sql, params)

    return rows[0] if rows else None


def execute(sql, params=()):
    conn = get_db_connection()

    try:
        match = re.match(
            r'\s*INSERT\s+INTO\s+([a-zA-Z_]+)',
            sql,
            re.IGNORECASE
        )

        table = match.group(1).lower() if match else None
        primary_key = PRIMARY_KEYS.get(table)

        if (
            primary_key
            and 'RETURNING' not in sql.upper()
        ):
            sql = (
                sql.rstrip().rstrip(';')
                + f' RETURNING {primary_key}'
            )

        with conn.cursor(
            cursor_factory=RealDictCursor
        ) as cur:
            cur.execute(sql, params)

            result = (
                cur.fetchone()
                if primary_key
                else None
            )

        conn.commit()

        if result:
            return result[primary_key]

        return None

    except Exception:
        conn.rollback()
        raise

    finally:
        release_db_connection(conn)


def log_action(action, details=''):
    try:
        execute(
            '''INSERT INTO audit_logs
            (user_id, action, details)
            VALUES (%s, %s, %s)''',
            (
                session.get('user_id'),
                action,
                details[:250]
            ),
        )

    except Exception:
        pass
