
"""Create or reset an administrator account interactively."""

from getpass import getpass
from werkzeug.security import generate_password_hash
from backend.models.database import (
    get_db_connection,
    release_db_connection
)


email = input('Admin email: ').strip().lower()
name = input('Admin full name: ').strip()
password = getpass('Admin password (minimum 8 characters): ')


if not email or not name or len(password) < 8:
    raise SystemExit(
        'Name/email are required and password must contain at least 8 characters.'
    )


conn = get_db_connection()

try:
    with conn.cursor() as cur:

        cur.execute(
            'SELECT user_id FROM users WHERE email = %s',
            (email,)
        )

        existing = cur.fetchone()

        password_hash = generate_password_hash(password)

        if existing:
            cur.execute(
                '''UPDATE users
                SET full_name = %s,
                    password_hash = %s,
                    role = 'admin'
                WHERE email = %s''',
                (name, password_hash, email)
            )

            print('Existing account updated as administrator.')

        else:
            cur.execute(
                '''INSERT INTO users
                (full_name, email, password_hash, role)
                VALUES (%s, %s, %s, 'admin')''',
                (name, email, password_hash)
            )

            print('Administrator account created.')

    conn.commit()

except Exception:
    conn.rollback()
    raise

finally:
    release_db_connection(conn)
