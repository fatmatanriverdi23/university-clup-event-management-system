
from config.db_config import get_connection


def login_student(email, password):
    if not email or not password:
        return None

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute(
            """
            SELECT OgrenciNo, AdSoyad, Eposta
            FROM OGRENCI
            WHERE Eposta = ?
            """,
            (email,)
        )

        student = cursor.fetchone()
        return student

    finally:
        connection.close()
