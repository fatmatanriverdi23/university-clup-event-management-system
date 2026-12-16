from config.db_config import get_connection
from datetime import date, datetime, time

AYLAR = [
    "Ocak", "Şubat", "Mart", "Nisan", "Mayıs", "Haziran",
    "Temmuz", "Ağustos", "Eylül", "Ekim", "Kasım", "Aralık",
]


def format_date(value):
    """DATE değerini '10 Aralık 2026' biçiminde döndürür."""
    if not isinstance(value, date):
        return "Belirtilmedi"
    return f"{value.day} {AYLAR[value.month - 1]} {value.year}"


def event_status_text(value):
    """EtkinlikDurumu değerini üyeye gösterilecek metne çevirir."""
    text = (value or "").strip().lower()
    if text in ("iptal", "i̇ptal", "pasif", "iptal edildi"):
        return "Etkinlik İptal Edildi"
    return "Aktif Etkinlik"


def format_time(value):
    """TIME değerini '14:30' biçiminde döndürür; saat girilmemişse '-'."""
    if not isinstance(value, time):
        return "-"
    return value.strftime("%H:%M")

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
                    E.EtkinlikSaati,
                    E.MekanAd,
                    E.EtkinlikDurumu,
                    EK.KatilimDurumu
                FROM dbo.ETKINLIK_KAYIT EK
                INNER JOIN dbo.ETKINLIK E
                    ON EK.EtkinlikID = E.EtkinlikID
                INNER JOIN dbo.KULUP K
                    ON E.KulupID = K.KulupID
                WHERE EK.OgrenciNo = ?
                ORDER BY E.EtkinlikTarihi, E.EtkinlikSaati
            """, (member_id,))

            events = cursor.fetchall()

            return [
                {
                    "id": event.EtkinlikID,
                    "name": event.EtkinlikAd,
                    "club": event.KulupAd,
                    "date": format_date(event.EtkinlikTarihi),
                    "time": format_time(event.EtkinlikSaati),
                    "location": event.MekanAd or "Belirtilmedi",
                    "event_status": event_status_text(event.EtkinlikDurumu),
                    "is_past": (
                        event.EtkinlikTarihi is not None
                        and event.EtkinlikTarihi < date.today()
                    ),
                    "status": (
                        "Katılacağım"
                        if event.EtkinlikTarihi is not None
                        and event.EtkinlikTarihi >= date.today()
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
        # İptal edilen etkinlikler sayılmaz; tarih yerel saate göre karşılaştırılır.
        today = date.today()
        connection = get_connection()

        try:
            cursor = connection.cursor()

            cursor.execute("""
                SELECT
                    K.KulupID,
                    K.KulupAd,
                    U.Rol,
                    K.KurulusTarihi,
                    (
                        SELECT COUNT(*)
                        FROM dbo.ETKINLIK E
                        WHERE E.KulupID = K.KulupID
                          AND E.EtkinlikTarihi < ?
                          AND E.EtkinlikDurumu = N'Aktif'
                    ) AS GecmisEtkinlik,
                    (
                        SELECT COUNT(*)
                        FROM dbo.ETKINLIK E
                        WHERE E.KulupID = K.KulupID
                          AND E.EtkinlikTarihi >= ?
                          AND E.EtkinlikDurumu = N'Aktif'
                    ) AS YaklasanEtkinlik,
                    K.Aciklama
                FROM dbo.UYELIK U
                INNER JOIN dbo.KULUP K
                    ON U.KulupID = K.KulupID
                WHERE U.OgrenciNo = ?
                    AND U.UyelikDurumu = N'Aktif'
            """, (today, today, member_id))

            clubs = cursor.fetchall()

            return [
                {
                    "id": club.KulupID,
                    "name": club.KulupAd,
                    "role": club.Rol,
                    "founded_date": format_date(club.KurulusTarihi),
                    "past_events": club.GecmisEtkinlik,
                    "upcoming_events": club.YaklasanEtkinlik,
                    "description": club.Aciklama or ""
                }
                for club in clubs
            ]

        finally:
            connection.close()

    def get_available_clubs(self, member_id):
        # İptal edilen etkinlikler sayılmaz; tarih yerel saate göre karşılaştırılır.
        today = date.today()
        connection = get_connection()

        try:
            cursor = connection.cursor()

            cursor.execute("""
                SELECT
                    K.KulupID,
                    K.KulupAd,
                    K.KurulusTarihi,
                    (
                        SELECT COUNT(*)
                        FROM dbo.ETKINLIK E
                        WHERE E.KulupID = K.KulupID
                          AND E.EtkinlikTarihi < ?
                          AND E.EtkinlikDurumu = N'Aktif'
                    ) AS GecmisEtkinlik,
                    (
                        SELECT COUNT(*)
                        FROM dbo.ETKINLIK E
                        WHERE E.KulupID = K.KulupID
                          AND E.EtkinlikTarihi >= ?
                          AND E.EtkinlikDurumu = N'Aktif'
                    ) AS YaklasanEtkinlik,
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
            """, (today, today, member_id))

            clubs = cursor.fetchall()

            return [
                {
                    "id": club.KulupID,
                    "name": club.KulupAd,
                    "founded_date": format_date(club.KurulusTarihi),
                    "past_events": club.GecmisEtkinlik,
                    "upcoming_events": club.YaklasanEtkinlik,
                    "description": club.Aciklama or ""
                }
                for club in clubs
            ]

        finally:
            connection.close()

    def get_announcements(self, member_id):
        # SQL Server UTC saatinde çalışabildiği için GETDATE() yerine
        # uygulamanın çalıştığı bilgisayarın yerel tarih/saatini kullanıyoruz.
        now = datetime.now()
        today = now.date()
        now_time = now.time().replace(second=0, microsecond=0)

        connection = get_connection()

        try:
            cursor = connection.cursor()

            cursor.execute("""
                SELECT
                    E.EtkinlikID,
                    E.EtkinlikAd,
                    K.KulupAd,
                    E.EtkinlikTarihi,
                    E.EtkinlikSaati,
                    E.MekanAd,
                    E.Aciklama
                FROM dbo.ETKINLIK E
                INNER JOIN dbo.KULUP K
                    ON E.KulupID = K.KulupID
                WHERE (
                        E.EtkinlikTarihi > ?
                        OR (
                            E.EtkinlikTarihi = ?
                            AND (
                                E.EtkinlikSaati IS NULL
                                OR E.EtkinlikSaati >= ?
                            )
                        )
                    )
                    AND E.EtkinlikDurumu = N'Aktif'
                    AND NOT EXISTS (
                        SELECT 1
                        FROM dbo.ETKINLIK_KAYIT EK
                        WHERE EK.EtkinlikID = E.EtkinlikID
                            AND EK.OgrenciNo = ?
                    )
                ORDER BY E.EtkinlikTarihi ASC, E.EtkinlikSaati ASC
            """, (today, today, now_time, member_id))

            events = cursor.fetchall()

            return [
                {
                    "id": event.EtkinlikID,
                    "title": event.EtkinlikAd,
                    "club": event.KulupAd,
                    "date": format_date(event.EtkinlikTarihi),
                    "description": event.Aciklama or "",
                    "event": {
                        "id": event.EtkinlikID,
                        "name": event.EtkinlikAd,
                        "club": event.KulupAd,
                        "date": format_date(event.EtkinlikTarihi),
                        "time": format_time(event.EtkinlikSaati),
                        "location": event.MekanAd or "Belirtilmedi",
                        "event_status": "Aktif Etkinlik",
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
                        UyelikTarihi = ?
                    WHERE OgrenciNo = ? AND KulupID = ?
                """, (date.today(), member_id, club_id))

            else:
                cursor.execute("""
                    INSERT INTO dbo.UYELIK
                        (OgrenciNo, KulupID, Rol, UyelikDurumu, UyelikTarihi)
                    VALUES (?, ?, N'Üye', N'Aktif', ?)
                """, (member_id, club_id, date.today()))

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

            # UPDLOCK/HOLDLOCK: aynı anda iki kişi son boş yere kaydolursa
            # kontenjanın aşılmaması için etkinlik satırını işlem boyunca kilitler.
            cursor.execute("""
                SELECT EtkinlikDurumu, EtkinlikTarihi, EtkinlikSaati, Kontenjan
                FROM dbo.ETKINLIK WITH (UPDLOCK, HOLDLOCK)
                WHERE EtkinlikID = ?
            """, (event_id,))
            event = cursor.fetchone()

            if event is None:
                raise ValueError("Etkinlik bulunamadı.")
            if event_status_text(event.EtkinlikDurumu) == "Etkinlik İptal Edildi":
                raise ValueError("Bu etkinlik iptal edildiği için kayıt yapılamaz.")

            # Geçmiş etkinlik: tarihi geçmiş ya da bugün olup saati geçmiş
            now = datetime.now()
            if event.EtkinlikTarihi is not None and (
                event.EtkinlikTarihi < now.date()
                or (
                    event.EtkinlikTarihi == now.date()
                    and event.EtkinlikSaati is not None
                    and event.EtkinlikSaati < now.time()
                )
            ):
                raise ValueError("Bu etkinlik gerçekleştiği için kayıt yapılamaz.")

            cursor.execute("""
                SELECT 1
                FROM dbo.ETKINLIK_KAYIT
                WHERE EtkinlikID = ?
                  AND OgrenciNo = ?
            """, (event_id, member_id))
            if cursor.fetchone() is not None:
                raise ValueError("Bu etkinliğe zaten kayıtlısınız.")

            if event.Kontenjan is not None:
                cursor.execute("""
                    SELECT COUNT(*)
                    FROM dbo.ETKINLIK_KAYIT
                    WHERE EtkinlikID = ?
                """, (event_id,))
                if cursor.fetchone()[0] >= event.Kontenjan:
                    raise ValueError("Etkinliğin kontenjanı dolu, kayıt yapılamaz.")

            cursor.execute("""
                INSERT INTO dbo.ETKINLIK_KAYIT
                    (OgrenciNo, EtkinlikID, KayitTarihi, KatilimDurumu)
                VALUES (?, ?, ?, NULL)
            """, (member_id, event_id, date.today()))

            connection.commit()
            return True

        except Exception:
            connection.rollback()
            raise

        finally:
            connection.close()