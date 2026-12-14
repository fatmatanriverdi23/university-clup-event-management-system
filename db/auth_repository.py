from config.db_config import get_connection


def login_student(email, password):
    if not email or not password:
        return None

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute(
            """
            SELECT
                O.OgrenciNo,
                O.AdSoyad,
                O.Eposta,
                K.KulupID,
                K.KulupAd,
                CASE
                    WHEN K.BaskanNo = O.OgrenciNo THEN N'Başkan'
                    WHEN K.SekreterNo = O.OgrenciNo THEN N'Sekreter'
                    ELSE NULL
                END AS ManagerRole
            FROM dbo.OGRENCI AS O
            LEFT JOIN dbo.KULUP AS K
                ON (
                    K.BaskanNo = O.OgrenciNo
                    OR K.SekreterNo = O.OgrenciNo
                )
            WHERE O.Eposta = ?
            """,
            (email,)
        )

        return cursor.fetchone()

    finally:
        connection.close()