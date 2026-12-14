from config.db_config import get_connection
from datetime import date
class MemberRepository:
    """Şimdilik arayüz için örnek veri sağlar."""

    def get_member(self, member_id):
        connection = get_connection()

        try:
            cursor = connection.cursor()

            cursor.execute("""
                SELECT OgrenciNo, AdSoyad, Eposta
                FROM OGRENCI
                WHERE OgrenciNo = ?
            """, (member_id,))

            student = cursor.fetchone()

            if student is None:
                raise ValueError("Öğrenci bulunamadı.")

            return {
                "id": student.OgrenciNo,
                "name": student.AdSoyad,
                "email": student.Eposta
            }

        finally:
            connection.close()

    def get_events(self, member_id):
        connection = get_connection()

        try:
            cursor = connection.cursor()

            cursor.execute("""
                SELECT
                    E.EtkinlikID,
                    E.EtkinlikAd,
                    K.KulupAd,
                    E.EtkinlikTarihi,
                    E.MekanAd,
                    EK.KatilimDurumu
                FROM dbo.ETKINLIK_KAYIT EK
                INNER JOIN dbo.ETKINLIK E
                    ON EK.EtkinlikID = E.EtkinlikID
                INNER JOIN dbo.KULUP K
                    ON E.KulupID = K.KulupID
                WHERE EK.OgrenciNo = ?
                ORDER BY E.EtkinlikTarihi
            """, (member_id,))

            events = cursor.fetchall()

            return [
                {
                    "id": event.EtkinlikID,
                    "name": event.EtkinlikAd,
                    "club": event.KulupAd,
                    "date": event.EtkinlikTarihi.strftime("%d %B %Y"),
                    "time": event.EtkinlikTarihi.strftime("%H:%M"),
                    "location": event.MekanAd or "Belirtilmedi",
                    "status": (
                        "Katılacağım"
                        if event.EtkinlikTarihi >= date.today()
                        else "Katıldım"
                        if event.KatilimDurumu == "Katıldı"
                        else "Katılmadım"
                    )
                }
                for event in events
            ]

        finally:
            connection.close()

    def get_clubs(self, member_id):
        connection = get_connection()

        try:
            cursor = connection.cursor()

            cursor.execute("""
                SELECT
                    K.KulupID,
                    K.KulupAd,
                    U.Rol,
                    K.Aciklama
                FROM dbo.UYELIK U
                INNER JOIN dbo.KULUP K
                    ON U.KulupID = K.KulupID
                WHERE U.OgrenciNo = ?
                    AND U.UyelikDurumu = N'Aktif'
            """, (member_id,))

            clubs = cursor.fetchall()

            return [
                {
                    "id": club.KulupID,
                    "name": club.KulupAd,
                    "role": club.Rol,
                    "location": "Belirtilmedi",
                    "description": club.Aciklama or ""
                }
                for club in clubs
            ]

        finally:
            connection.close()

    def get_available_clubs(self, member_id):
        connection = get_connection()

        try:
            cursor = connection.cursor()

            cursor.execute("""
                SELECT
                    K.KulupID,
                    K.KulupAd,
                    K.Aciklama
                FROM dbo.KULUP K
                WHERE NOT EXISTS (
                    SELECT 1
                    FROM dbo.UYELIK U
                    WHERE U.KulupID = K.KulupID
                        AND U.OgrenciNo = ?
                        AND U.UyelikDurumu = N'Aktif'
                )
                ORDER BY K.KulupAd
            """, (member_id,))

            clubs = cursor.fetchall()

            return [
                {
                    "id": club.KulupID,
                    "name": club.KulupAd,
                    "location": "Belirtilmedi",
                    "description": club.Aciklama or ""
                }
                for club in clubs
            ]

        finally:
            connection.close()

    def get_announcements(self, member_id):
        connection = get_connection()

        try:
            cursor = connection.cursor()

            cursor.execute("""
                SELECT
                    E.EtkinlikID,
                    E.EtkinlikAd,
                    K.KulupAd,
                    E.EtkinlikTarihi,
                    E.MekanAd,
                    E.Aciklama
                FROM dbo.ETKINLIK E
                INNER JOIN dbo.KULUP K
                    ON E.KulupID = K.KulupID
                WHERE E.EtkinlikTarihi >= GETDATE()
                    AND E.EtkinlikDurumu = N'Aktif'
                    AND NOT EXISTS (
                        SELECT 1
                        FROM dbo.ETKINLIK_KAYIT EK
                        WHERE EK.EtkinlikID = E.EtkinlikID
                            AND EK.OgrenciNo = ?
                    )
                ORDER BY E.EtkinlikTarihi ASC
            """, (member_id,))

            events = cursor.fetchall()

            return [
                {
                    "id": event.EtkinlikID,
                    "title": event.EtkinlikAd,
                    "club": event.KulupAd,
                    "date": event.EtkinlikTarihi.strftime("%d %B %Y"),
                    "description": event.Aciklama or "",
                    "event": {
                        "id": event.EtkinlikID,
                        "name": event.EtkinlikAd,
                        "club": event.KulupAd,
                        "date": event.EtkinlikTarihi.strftime("%d %B %Y"),
                        "time": event.EtkinlikTarihi.strftime("%H:%M"),
                        "location": event.MekanAd or "Belirtilmedi",
                        "status": "Kaydolmadı"
                    }
                }
                for event in events
            ]

        finally:
            connection.close()

    def join_club(self, member_id, club_id):
        connection = get_connection()

        try:
            cursor = connection.cursor()

            cursor.execute("""
                SELECT UyelikDurumu
                FROM dbo.UYELIK
                WHERE OgrenciNo = ? AND KulupID = ?
            """, (member_id, club_id))

            existing = cursor.fetchone()

            if existing:
                if existing.UyelikDurumu == "Aktif":
                    raise ValueError("Bu kulübe zaten üyesiniz.")

                cursor.execute("""
                    UPDATE dbo.UYELIK
                    SET Rol = N'Üye',
                        UyelikDurumu = N'Aktif',
                        UyelikTarihi = GETDATE()
                    WHERE OgrenciNo = ? AND KulupID = ?
                """, (member_id, club_id))

            else:
                cursor.execute("""
                    INSERT INTO dbo.UYELIK
                        (OgrenciNo, KulupID, Rol, UyelikDurumu, UyelikTarihi)
                    VALUES (?, ?, N'Üye', N'Aktif', GETDATE())
                """, (member_id, club_id))

            connection.commit()
            return True

        except Exception:
            connection.rollback()
            raise

        finally:
            connection.close()

    def register_event(self, member_id, event_id):
        connection = get_connection()

        try:
            cursor = connection.cursor()

            cursor.execute("""
                INSERT INTO dbo.ETKINLIK_KAYIT
                    (OgrenciNo, EtkinlikID, KayitTarihi, KatilimDurumu)
                VALUES (?, ?, GETDATE(), NULL)
            """, (member_id, event_id))

            connection.commit()
            return True

        except Exception:
            connection.rollback()
            raise

        finally:
            connection.close()