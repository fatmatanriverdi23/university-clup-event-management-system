from datetime import date, datetime, time
import random
import pyodbc
from config.db_config import get_connection


EVENT_ACTIVE = "Aktif"
EVENT_CANCELLED = "İptal"


def normalize_event_status(value):
    """Veritabanındaki EtkinlikDurumu değerini 'Aktif' veya 'İptal' olarak döndürür."""
    text = (value or "").strip().lower()
    if text in ("iptal", "i̇ptal", "pasif", "iptal edildi"):
        return EVENT_CANCELLED
    return EVENT_ACTIVE


class EventHasRegistrationsError(ValueError):
    """Kaydı olan etkinlik silinmeye çalışıldığında fırlatılır."""

    def __init__(self, count):
        self.count = count
        super().__init__(
            f"Bu etkinliğe kayıt yaptıran {count} kişi var. "
            "Etkinliği iptal edemezsiniz."
        )


class ManagerRepository:
    def _open_connection(self):
        try:
            return get_connection()
        except Exception as exc:
            raise RuntimeError(f"Veritabanı bağlantı hatası: {exc}") from exc

    def get_club_info(self, club_id):
        connection = self._open_connection()

        try:
            cursor = connection.cursor()

            cursor.execute("""
                SELECT
                    K.KulupID,
                    K.KulupAd,
                    K.Aciklama,
                    K.KurulusTarihi,
                    Baskan.AdSoyad AS Baskan,
                    Sekreter.AdSoyad AS Sekreter,
                    D.DanismanAd,
                    B.BolumAd,
                    -- Aktif üye sayısı vw_KulupAktifUyeSayilari view'ından gelir.
                    -- Hiç aktif üyesi olmayan kulüp view'da yer almaz, o yüzden 0 yazılır.
                    ISNULL(V.AktifUyeSayisi, 0) AS UyeSayisi,
                    (
                        SELECT COUNT(*)
                        FROM ETKINLIK E
                        WHERE E.KulupID = K.KulupID
                        AND E.EtkinlikDurumu = N'Aktif'
                    ) AS EtkinlikSayisi
                FROM KULUP K
                LEFT JOIN vw_KulupAktifUyeSayilari V
                    ON V.KulupID = K.KulupID
                LEFT JOIN OGRENCI Baskan
                    ON K.BaskanNo = Baskan.OgrenciNo
                LEFT JOIN OGRENCI Sekreter
                    ON K.SekreterNo = Sekreter.OgrenciNo
                LEFT JOIN DANISMAN D
                    ON K.DanismanID = D.DanismanID
                LEFT JOIN BOLUM B
                    ON D.DanismanBolum = B.BolumID
                WHERE K.KulupID = ?
            """, (club_id,))

            club = cursor.fetchone()

            if club is None:
                raise ValueError("Kulüp bulunamadı.")

            cursor.execute("""
                SELECT O.AdSoyad
                FROM UYELIK U
                INNER JOIN OGRENCI O
                    ON U.OgrenciNo = O.OgrenciNo
                WHERE U.KulupID = ?
                AND U.UyelikDurumu = N'Aktif'
                AND U.Rol = N'Yönetim Kurulu'
                ORDER BY O.AdSoyad
            """, (club_id,))

            board_members = [row.AdSoyad for row in cursor.fetchall()]

            return {
                "club_id": club.KulupID,
                "club_name": club.KulupAd,
                "description": club.Aciklama or "",
                "president": club.Baskan or "—",
                "secretary": club.Sekreter or "—",
                "board_members": board_members,
                "advisor_name": club.DanismanAd or "—",
                "advisor_department": club.BolumAd or "—",
                "founded_date": (
                    club.KurulusTarihi.strftime("%d.%m.%Y")
                    if club.KurulusTarihi else "—"
                ),
                "total_members": club.UyeSayisi,
                "total_events": club.EtkinlikSayisi,
            }

        finally:
            connection.close()

    def get_club_edit_options(self, club_id):
        connection = self._open_connection()

        try:
            cursor = connection.cursor()

            cursor.execute("""
                SELECT O.OgrenciNo, O.AdSoyad
                FROM OGRENCI O
                INNER JOIN UYELIK U
                    ON O.OgrenciNo = U.OgrenciNo
                WHERE U.KulupID = ?
                  AND U.UyelikDurumu = N'Aktif'
                ORDER BY O.AdSoyad
            """, (club_id,))

            members = cursor.fetchall()

            cursor.execute("""
                SELECT DanismanAd
                FROM DANISMAN
                ORDER BY DanismanAd
            """)
            advisors = cursor.fetchall()

            cursor.execute("""
                SELECT BolumAd
                FROM BOLUM
                ORDER BY BolumAd
            """)
            departments = cursor.fetchall()

            return {
                "members": [m.AdSoyad for m in members],
                "advisors": [a.DanismanAd for a in advisors],
                "departments": [d.BolumAd for d in departments],
            }

        finally:
            connection.close()

    def update_club_info(self, club_id, updated_data):
        connection = self._open_connection()

        try:
            cursor = connection.cursor()

            board_members = updated_data["board_members"]

            if len(board_members) not in (2, 3, 4):
                raise ValueError(
                    "Yönetim kurulu için en az iki öğrenci seçmelisiniz (en fazla dört)."
                )

            president_name = updated_data["president"]
            secretary_name = updated_data["secretary"]

            if president_name == secretary_name:
                raise ValueError("Başkan ve sekreter aynı kişi olamaz.")

            cursor.execute("""
                SELECT BolumID
                FROM BOLUM
                WHERE BolumAd = ?
            """, (updated_data["advisor_department"],))

            department = cursor.fetchone()

            if department is None:
                raise ValueError("Seçilen bölüm bulunamadı.")

            advisor_name = (updated_data["advisor_name"] or "").strip()
            if not advisor_name:
                raise ValueError("Lütfen bir danışman seçin.")

            # Danışmanı adına göre bul. Bölümü değiştirildiyse yeni kayıt açmak
            # yerine mevcut danışmanın bölümünü güncelle.
            cursor.execute("""
                SELECT DanismanID, DanismanBolum
                FROM DANISMAN
                WHERE DanismanAd = ?
            """, (advisor_name,))
            advisors = cursor.fetchall()

            same_department = [
                a for a in advisors if a.DanismanBolum == department.BolumID
            ]

            if same_department:
                advisor_id = same_department[0].DanismanID
            elif len(advisors) == 1:
                advisor_id = advisors[0].DanismanID
            elif len(advisors) > 1:
                raise ValueError(
                    "Bu isimde birden fazla danışman var. Lütfen danışmanın "
                    "kayıtlı olduğu bölümü seçin."
                )
            else:
                cursor.execute("""
                    INSERT INTO DANISMAN (DanismanAd, DanismanBolum)
                    OUTPUT INSERTED.DanismanID
                    VALUES (?, ?)
                """, (advisor_name, department.BolumID))
                advisor_id = cursor.fetchone().DanismanID

            # Bir danışman yalnızca bir kulübe danışmanlık yapabilir (UQ_KULUPDANISMAN)
            cursor.execute("""
                SELECT KulupAd
                FROM KULUP
                WHERE DanismanID = ?
                  AND KulupID <> ?
            """, (advisor_id, club_id))
            other_club = cursor.fetchone()

            if other_club is not None:
                raise ValueError(
                    f"{advisor_name} zaten {other_club.KulupAd} danışmanı. "
                    "Bir danışman yalnızca bir kulübe danışmanlık yapabilir."
                )

            cursor.execute("""
                UPDATE DANISMAN
                SET DanismanBolum = ?
                WHERE DanismanID = ?
                  AND DanismanBolum <> ?
            """, (department.BolumID, advisor_id, department.BolumID))

            cursor.execute("""
                SELECT OgrenciNo
                FROM OGRENCI
                WHERE AdSoyad = ?
            """, (president_name,))

            president_rows = cursor.fetchall()

            if len(president_rows) != 1:
                raise ValueError(
                    "Başkan bulunamadı veya aynı isimde birden fazla öğrenci var."
                )

            president_no = president_rows[0].OgrenciNo

            cursor.execute("""
                SELECT OgrenciNo
                FROM OGRENCI
                WHERE AdSoyad = ?
            """, (secretary_name,))

            secretary_rows = cursor.fetchall()

            if len(secretary_rows) != 1:
                raise ValueError(
                    "Sekreter bulunamadı veya aynı isimde birden fazla öğrenci var."
                )

            secretary_no = secretary_rows[0].OgrenciNo

            cursor.execute("""
                SELECT COUNT(*)
                FROM UYELIK
                WHERE KulupID = ?
                  AND OgrenciNo IN (?, ?)
                  AND UyelikDurumu = N'Aktif'
            """, (club_id, president_no, secretary_no))

            if cursor.fetchone()[0] != 2:
                raise ValueError(
                    "Başkan ve sekreter kulübün aktif üyeleri olmalıdır."
                )

            # TR_KULUP_YONETICI_KONTROL trigger'ının kuralı: bir öğrenci birden fazla
            # kulübün başkanı/sekreteri olamaz. Veritabanı hatası yerine burada uyar.
            for student_no in (president_no, secretary_no):
                cursor.execute("""
                    SELECT COUNT(*)
                    FROM KULUP
                    WHERE KulupID <> ?
                      AND (BaskanNo = ? OR SekreterNo = ?)
                """, (club_id, student_no, student_no))

                if cursor.fetchone()[0] > 0:
                    raise ValueError(
                        "Bir öğrenci birden fazla kulübün yönetiminde yer alamaz."
                    )

            board_numbers = []

            for name in board_members:
                cursor.execute("""
                    SELECT OgrenciNo
                    FROM OGRENCI
                    WHERE AdSoyad = ?
                """, (name,))

                rows = cursor.fetchall()

                if len(rows) != 1:
                    raise ValueError(
                        f"{name} bulunamadı veya aynı isimde birden fazla öğrenci var."
                    )

                student_no = rows[0].OgrenciNo

                if student_no in (president_no, secretary_no):
                    raise ValueError(
                        "Başkan veya sekreter yönetim kuruluna seçilemez."
                    )

                if student_no in board_numbers:
                    raise ValueError("Aynı öğrenci birden fazla seçilemez.")

                board_numbers.append(student_no)

            for student_no in board_numbers:
                cursor.execute("""
                    SELECT COUNT(*)
                    FROM UYELIK
                    WHERE OgrenciNo = ?
                      AND KulupID = ?
                      AND UyelikDurumu = N'Aktif'
                """, (student_no, club_id))

                if cursor.fetchone()[0] != 1:
                    raise ValueError(
                        "Yönetim kurulu üyeleri kulübün aktif üyeleri olmalıdır."
                    )

                cursor.execute("""
                    SELECT COUNT(*)
                    FROM KULUP
                    WHERE (BaskanNo = ? OR SekreterNo = ?)
                      AND KulupID <> ?
                """, (student_no, student_no, club_id))

                if cursor.fetchone()[0] > 0:
                    raise ValueError(
                        "Başka bir kulübün başkanı veya sekreteri "
                        "yönetim kuruluna seçilemez."
                    )

                cursor.execute("""
                    SELECT COUNT(*)
                    FROM UYELIK
                    WHERE OgrenciNo = ?
                      AND KulupID <> ?
                      AND UyelikDurumu = N'Aktif'
                      AND Rol = N'Yönetim Kurulu'
                """, (student_no, club_id))

                if cursor.fetchone()[0] > 0:
                    raise ValueError(
                        "Bir öğrenci birden fazla kulübün yönetim "
                        "kurulunda bulunamaz."
                    )

            cursor.execute("""
                UPDATE KULUP
                SET Aciklama = ?,
                    DanismanID = ?,
                    BaskanNo = ?,
                    SekreterNo = ?
                WHERE KulupID = ?
            """, (
                updated_data["description"],
                advisor_id,
                president_no,
                secretary_no,
                club_id,
            ))

            if cursor.rowcount == 0:
                raise ValueError("Kulüp bulunamadı.")

            cursor.execute("""
                UPDATE UYELIK
                SET Rol = N'Üye'
                WHERE KulupID = ?
                AND UyelikDurumu = N'Aktif'
                AND Rol IN (
                    N'Başkan',
                    N'Sekreter',
                    N'Yönetim Kurulu'
                )
            """, (club_id,))

            cursor.execute("""
                UPDATE UYELIK
                SET Rol = CASE
                    WHEN OgrenciNo = ? THEN N'Başkan'
                    WHEN OgrenciNo = ? THEN N'Sekreter'
                END
                WHERE KulupID = ?
                  AND OgrenciNo IN (?, ?)
                  AND UyelikDurumu = N'Aktif'
            """, (
                president_no,
                secretary_no,
                club_id,
                president_no,
                secretary_no,
            ))

            for student_no in board_numbers:
                cursor.execute("""
                    UPDATE UYELIK
                    SET Rol = N'Yönetim Kurulu'
                    WHERE KulupID = ?
                      AND OgrenciNo = ?
                      AND UyelikDurumu = N'Aktif'
                """, (club_id, student_no))

            connection.commit()
            return True

        except Exception:
            connection.rollback()
            raise

        finally:
            connection.close()

    def assign_all_board_members(self):
        connection = self._open_connection()

        try:
            cursor = connection.cursor()

            cursor.execute("""
                SELECT KulupID, KulupAd, BaskanNo, SekreterNo
                FROM KULUP
            """)

            clubs = cursor.fetchall()

            reserved_students = set()

            for club in clubs:
                if club.BaskanNo:
                    reserved_students.add(club.BaskanNo)

                if club.SekreterNo:
                    reserved_students.add(club.SekreterNo)

            club_candidates = {}

            for club in clubs:
                cursor.execute("""
                    SELECT OgrenciNo
                    FROM UYELIK
                    WHERE KulupID = ?
                      AND UyelikDurumu = N'Aktif'
                """, (club.KulupID,))

                members = [row.OgrenciNo for row in cursor.fetchall()]

                candidates = [
                    student
                    for student in members
                    if student not in reserved_students
                ]

                club_candidates[club.KulupID] = {
                    "name": club.KulupAd,
                    "candidates": candidates,
                }

            for club_id, data in club_candidates.items():
                if len(data["candidates"]) < 2:
                    raise ValueError(
                        f"{data['name']} kulübünde yeterli aday yok."
                    )

            ordered_clubs = sorted(
                club_candidates.keys(),
                key=lambda cid: len(club_candidates[cid]["candidates"]),
            )

            assigned_students = set()
            assignments = {club_id: [] for club_id in club_candidates}

            for club_id in ordered_clubs:
                candidates = [
                    student
                    for student in club_candidates[club_id]["candidates"]
                    if student not in assigned_students
                ]

                if len(candidates) < 2:
                    raise ValueError(
                        f"{club_candidates[club_id]['name']} "
                        "kulübüne iki kişi atanamadı."
                    )

                def candidate_priority(student):
                    return sum(
                        student in data["candidates"]
                        for other_id, data in club_candidates.items()
                        if other_id != club_id
                    )

                candidates.sort(key=candidate_priority)

                selected = random.sample(candidates[:max(2, len(candidates))], 2)

                assignments[club_id].extend(selected)
                assigned_students.update(selected)

            for club_id in ordered_clubs:
                target_size = random.randint(2, 4)

                while len(assignments[club_id]) < target_size:
                    candidates = [
                        student
                        for student in club_candidates[club_id]["candidates"]
                        if student not in assigned_students
                    ]

                    if not candidates:
                        break

                    selected = random.choice(candidates)

                    assignments[club_id].append(selected)
                    assigned_students.add(selected)

            for club_id, members in assignments.items():
                if len(members) < 2:
                    raise ValueError(
                        f"{club_candidates[club_id]['name']} "
                        "kulübüne yeterli kişi atanamadı."
                    )

            cursor.execute("""
                UPDATE UYELIK
                SET Rol = N'Üye'
                WHERE UyelikDurumu = N'Aktif'
                  AND Rol = N'Yönetim Kurulu'
            """)

            results = []

            for club_id, members in assignments.items():
                for student in members:
                    cursor.execute("""
                        UPDATE UYELIK
                        SET Rol = N'Yönetim Kurulu'
                        WHERE KulupID = ?
                          AND OgrenciNo = ?
                          AND UyelikDurumu = N'Aktif'
                    """, (club_id, student))

                results.append({
                    "club_name": club_candidates[club_id]["name"],
                    "board_count": len(members),
                })

            connection.commit()
            return results

        except Exception:
            connection.rollback()
            raise

        finally:
            connection.close()

    def get_club_members(self, club_id):
        connection = self._open_connection()

        try:
            cursor = connection.cursor()

            cursor.execute("""
                SELECT
                    O.OgrenciNo,
                    O.AdSoyad,
                    B.BolumAd,
                    U.UyelikTarihi,
                    U.UyelikDurumu,
                    U.Rol,
                    (
                        SELECT COUNT(*)
                        FROM ETKINLIK_KAYIT EK
                        INNER JOIN ETKINLIK E
                            ON EK.EtkinlikID = E.EtkinlikID
                        WHERE EK.OgrenciNo = U.OgrenciNo
                          AND E.KulupID = U.KulupID
                          AND EK.KatilimDurumu = N'Katıldı'
                    ) AS KatildigiEtkinlik
                FROM UYELIK U
                INNER JOIN OGRENCI O
                    ON U.OgrenciNo = O.OgrenciNo
                LEFT JOIN BOLUM B
                    ON O.Bolum = B.BolumID
                WHERE U.KulupID = ?
                ORDER BY U.UyelikTarihi DESC
            """, (club_id,))

            members = cursor.fetchall()

            return [
                {
                    "member_id": member.OgrenciNo,
                    "student_no": member.OgrenciNo,
                    "full_name": member.AdSoyad,
                    "department": member.BolumAd or "Belirtilmedi",
                    "joined_date": (
                        member.UyelikTarihi.strftime("%Y-%m-%d")
                        if member.UyelikTarihi else "Belirtilmedi"
                    ),
                    "attended_events": member.KatildigiEtkinlik,
                    "status": member.UyelikDurumu,
                    "role": (
                        "Yönetim Kurulu Üyesi"
                        if member.Rol == "Yönetim Kurulu"
                        else member.Rol
                    ),
                }
                for member in members
            ]

        finally:
            connection.close()

    def update_member_status(self, club_id, member_id, new_status):
        connection = self._open_connection()

        try:
            cursor = connection.cursor()

            if new_status == "Pasif":
                cursor.execute("""
                    SELECT COUNT(*)
                    FROM KULUP
                    WHERE KulupID = ?
                      AND (
                          BaskanNo = ?
                          OR SekreterNo = ?
                      )
                """, (club_id, member_id, member_id))

                if cursor.fetchone()[0] > 0:
                    raise ValueError(
                        "Kulüp başkanı veya sekreteri doğrudan pasife alınamaz."
                    )

                cursor.execute("""
                    UPDATE UYELIK
                    SET UyelikDurumu = N'Pasif',
                        Rol = NULL
                    WHERE KulupID = ?
                      AND OgrenciNo = ?
                """, (club_id, member_id))

            elif new_status == "Aktif":
                cursor.execute("""
                    UPDATE UYELIK
                    SET UyelikDurumu = N'Aktif',
                        Rol = N'Üye'
                    WHERE KulupID = ?
                      AND OgrenciNo = ?
                """, (club_id, member_id))

            else:
                raise ValueError("Geçersiz üyelik durumu.")

            if cursor.rowcount == 0:
                raise ValueError("Üyelik kaydı bulunamadı.")

            connection.commit()
            return True

        except Exception:
            connection.rollback()
            raise

        finally:
            connection.close()

    def get_club_events(self, club_id):
        connection = self._open_connection()

        try:
            cursor = connection.cursor()
            cursor.execute("""
                SELECT
                    E.EtkinlikID,
                    E.KulupID,
                    K.KulupAd,
                    E.EtkinlikAd,
                    E.MekanAd,
                    E.Aciklama,
                    E.EtkinlikTarihi,
                    E.EtkinlikSaati,
                    E.Tur,
                    E.Kontenjan,
                    E.EtkinlikDurumu
                FROM ETKINLIK E
                INNER JOIN KULUP K
                    ON E.KulupID = K.KulupID
                WHERE E.KulupID = ?
                ORDER BY E.EtkinlikTarihi DESC, E.EtkinlikSaati DESC, E.EtkinlikID DESC
            """, (club_id,))

            event_rows = cursor.fetchall()
            today = date.today()
            events = []

            for ev in event_rows:
                raw_date = ev.EtkinlikTarihi
                ev_date_obj = None
                if isinstance(raw_date, datetime):
                    ev_date_obj = raw_date.date()
                elif isinstance(raw_date, date):
                    ev_date_obj = raw_date
                elif isinstance(raw_date, str) and raw_date:
                    for fmt in ("%Y-%m-%d", "%d.%m.%Y"):
                        try:
                            ev_date_obj = datetime.strptime(raw_date[:10], fmt).date()
                            break
                        except ValueError:
                            continue

                durum = (ev.EtkinlikDurumu or "").strip().lower()
                if ev_date_obj is not None:
                    category = "Geçmiş" if ev_date_obj < today else "Yaklaşan"
                elif durum in ("geçmiş", "gecmis", "tamamlandı", "tamamlandi", "pasif"):
                    category = "Geçmiş"
                else:
                    category = "Yaklaşan"

                date_str = (
                    raw_date.strftime("%d.%m.%Y")
                    if isinstance(raw_date, (date, datetime))
                    else (str(raw_date)[:10] if raw_date else "-")
                )
                time_str = (
                    ev.EtkinlikSaati.strftime("%H:%M")
                    if isinstance(ev.EtkinlikSaati, time)
                    else "-"
                )

                cursor.execute("""
                    SELECT
                        O.OgrenciNo,
                        O.AdSoyad,
                        O.Eposta,
                        EK.KatilimDurumu
                    FROM ETKINLIK_KAYIT EK
                    INNER JOIN OGRENCI O
                        ON EK.OgrenciNo = O.OgrenciNo
                    WHERE EK.EtkinlikID = ?
                    ORDER BY O.AdSoyad ASC, O.OgrenciNo ASC
                """, (ev.EtkinlikID,))

                participants = []
                for p in cursor.fetchall():
                    katilim = (p.KatilimDurumu or "").strip().lower()
                    participants.append({
                        "ogrenci_no": str(p.OgrenciNo).strip(),
                        "name": (p.AdSoyad or "").strip(),
                        "email": (p.Eposta or "").strip(),
                        "attended": katilim in ("katıldı", "katildi", "1", "true", "evet"),
                    })

                events.append({
                    "id": ev.EtkinlikID,
                    "club_id": ev.KulupID,
                    "name": (ev.EtkinlikAd or "Etkinlik").strip(),
                    "club": (ev.KulupAd or "").strip(),
                    "event_type": "" if ev.Tur is None else str(ev.Tur).strip(),
                    "date": date_str,
                    "time": time_str,
                    "location": (ev.MekanAd or "-").strip(),
                    "capacity": "" if ev.Kontenjan is None else str(ev.Kontenjan),
                    "description": "" if ev.Aciklama is None else str(ev.Aciklama).strip(),
                    "category": category,
                    "status": normalize_event_status(ev.EtkinlikDurumu),
                    "participants": participants,
                })

            return events
        finally:
            connection.close()

    @staticmethod
    def _clean_event_fields(name, event_date, location, event_time,
                            event_type, capacity, description):
        """Etkinlik oluşturma ve güncellemede ortak alan kontrolleri."""
        name = (name or "").strip()
        location = (location or "").strip()
        event_type = (event_type or "").strip() or None
        description = (description or "").strip() or None

        if not name:
            raise ValueError("Etkinlik adı boş olamaz.")
        if len(name) > 50:
            raise ValueError("Etkinlik adı en fazla 50 karakter olabilir.")
        if not location:
            raise ValueError("Etkinlik yeri boş olamaz.")
        if len(location) > 50:
            raise ValueError("Etkinlik yeri en fazla 50 karakter olabilir.")
        if event_type and len(event_type) > 50:
            raise ValueError("Etkinlik türü en fazla 50 karakter olabilir.")
        if description and len(description) > 200:
            raise ValueError("Açıklama en fazla 200 karakter olabilir.")
        if not isinstance(event_date, date):
            raise ValueError("Geçerli bir etkinlik tarihi girin.")
        if event_time is not None and not isinstance(event_time, time):
            raise ValueError("Geçerli bir etkinlik saati girin.")
        if capacity is not None and capacity <= 0:
            raise ValueError("Kontenjan pozitif bir sayı olmalıdır.")

        return name, location, event_type, description

    def create_event(self, club_id, name, event_date, location,
                     event_time=None, event_type=None, capacity=None,
                     description=None):
        name, location, event_type, description = self._clean_event_fields(
            name, event_date, location, event_time,
            event_type, capacity, description,
        )

        connection = self._open_connection()

        try:
            cursor = connection.cursor()
            cursor.execute("""
                INSERT INTO ETKINLIK
                    (KulupID, EtkinlikAd, MekanAd, Aciklama,
                     EtkinlikTarihi, EtkinlikSaati, Tur, Kontenjan,
                     EtkinlikDurumu)
                OUTPUT INSERTED.EtkinlikID
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, N'Aktif')
            """, (
                club_id,
                name,
                location,
                description,
                event_date,
                event_time,
                event_type,
                capacity,
            ))

            event_id = cursor.fetchone()[0]
            connection.commit()
            return event_id

        except Exception:
            connection.rollback()
            raise

        finally:
            connection.close()

    def update_event(self, club_id, event_id, name, event_date, location,
                     event_time=None, event_type=None, capacity=None,
                     description=None):
        """Kulübün yaklaşan bir etkinliğini günceller."""
        name, location, event_type, description = self._clean_event_fields(
            name, event_date, location, event_time,
            event_type, capacity, description,
        )

        today = date.today()
        if event_date < today:
            raise ValueError("Yaklaşan bir etkinlik geçmiş bir tarihe alınamaz.")

        connection = self._open_connection()

        try:
            cursor = connection.cursor()

            cursor.execute("""
                SELECT EtkinlikTarihi, EtkinlikDurumu
                FROM ETKINLIK
                WHERE EtkinlikID = ?
                  AND KulupID = ?
            """, (event_id, club_id))
            current = cursor.fetchone()

            if current is None:
                raise ValueError("Etkinlik bulunamadı.")
            if current.EtkinlikTarihi is not None and current.EtkinlikTarihi < today:
                raise ValueError("Yalnızca yaklaşan etkinlikler güncellenebilir.")
            if normalize_event_status(current.EtkinlikDurumu) == EVENT_CANCELLED:
                raise ValueError("İptal edilmiş bir etkinlik güncellenemez.")

            if capacity is not None:
                cursor.execute("""
                    SELECT COUNT(*)
                    FROM ETKINLIK_KAYIT
                    WHERE EtkinlikID = ?
                """, (event_id,))
                registered = cursor.fetchone()[0]

                if capacity < registered:
                    raise ValueError(
                        f"Kontenjan, kayıtlı katılımcı sayısından ({registered}) "
                        "az olamaz."
                    )

            cursor.execute("""
                UPDATE ETKINLIK
                SET EtkinlikAd = ?,
                    MekanAd = ?,
                    Aciklama = ?,
                    EtkinlikTarihi = ?,
                    EtkinlikSaati = ?,
                    Tur = ?,
                    Kontenjan = ?
                WHERE EtkinlikID = ?
                  AND KulupID = ?
            """, (
                name,
                location,
                description,
                event_date,
                event_time,
                event_type,
                capacity,
                event_id,
                club_id,
            ))

            connection.commit()
            return True

        except Exception:
            connection.rollback()
            raise

        finally:
            connection.close()

    def count_event_registrations(self, club_id, event_id):
        connection = self._open_connection()

        try:
            cursor = connection.cursor()
            cursor.execute("""
                SELECT COUNT(*)
                FROM ETKINLIK_KAYIT EK
                INNER JOIN ETKINLIK E
                    ON EK.EtkinlikID = E.EtkinlikID
                WHERE EK.EtkinlikID = ?
                  AND E.KulupID = ?
            """, (event_id, club_id))
            return cursor.fetchone()[0]

        finally:
            connection.close()

    def cancel_event(self, club_id, event_id):
        """
        Kayıtlı katılımcısı olan yaklaşan bir etkinliği silmeden iptal eder:
        EtkinlikDurumu 'İptal' olur, etkinlik ve kayıtlar korunur.
        Duyurular yalnızca 'Aktif' etkinlikleri gösterdiği için oradan kalkar.
        """
        connection = self._open_connection()

        try:
            cursor = connection.cursor()

            cursor.execute("""
                SELECT EtkinlikTarihi, EtkinlikDurumu
                FROM ETKINLIK
                WHERE EtkinlikID = ?
                  AND KulupID = ?
            """, (event_id, club_id))
            current = cursor.fetchone()

            if current is None:
                raise ValueError("Etkinlik bulunamadı.")
            if current.EtkinlikTarihi is not None and current.EtkinlikTarihi < date.today():
                raise ValueError("Yalnızca yaklaşan etkinlikler iptal edilebilir.")
            if normalize_event_status(current.EtkinlikDurumu) == EVENT_CANCELLED:
                raise ValueError("Bu etkinlik zaten iptal edilmiş.")

            cursor.execute("""
                UPDATE ETKINLIK
                SET EtkinlikDurumu = ?
                WHERE EtkinlikID = ?
                  AND KulupID = ?
            """, (EVENT_CANCELLED, event_id, club_id))

            connection.commit()
            return True

        except Exception:
            connection.rollback()
            raise

        finally:
            connection.close()

    def delete_event(self, club_id, event_id):
        """
        Kulübün yaklaşan bir etkinliğini siler (iptal eder).
        Etkinliğe kayıt yaptıran varsa silinmez: hem burada kontrol edilir hem de
        ETKINLIK_KAYIT -> ETKINLIK foreign key'i (NO ACTION) silmeyi engeller.
        Duyurular ETKINLIK tablosundan üretildiği için etkinlik her yerden kalkar.
        """
        connection = self._open_connection()

        try:
            cursor = connection.cursor()

            cursor.execute("""
                SELECT EtkinlikTarihi
                FROM ETKINLIK
                WHERE EtkinlikID = ?
                  AND KulupID = ?
            """, (event_id, club_id))
            current = cursor.fetchone()

            if current is None:
                raise ValueError("Etkinlik bulunamadı.")
            if current.EtkinlikTarihi is not None and current.EtkinlikTarihi < date.today():
                raise ValueError("Yalnızca yaklaşan etkinlikler iptal edilebilir.")

            cursor.execute("""
                SELECT COUNT(*)
                FROM ETKINLIK_KAYIT
                WHERE EtkinlikID = ?
            """, (event_id,))
            registered = cursor.fetchone()[0]

            if registered > 0:
                raise EventHasRegistrationsError(registered)

            try:
                cursor.execute("""
                    DELETE FROM ETKINLIK
                    WHERE EtkinlikID = ?
                      AND KulupID = ?
                """, (event_id, club_id))
            except pyodbc.IntegrityError:
                # Kontrolden hemen sonra biri kayıt olduysa foreign key engeller
                raise EventHasRegistrationsError(
                    self.count_event_registrations(club_id, event_id) or 1
                ) from None

            connection.commit()
            return True

        except Exception:
            connection.rollback()
            raise

        finally:
            connection.close()

    def find_student_for_attendance(self, query):
        cleaned = (query or "").strip()
        if not cleaned:
            return None

        like_pattern = f"%{cleaned}%"
        connection = self._open_connection()

        try:
            cursor = connection.cursor()
            cursor.execute("""
                SELECT TOP 1
                    OgrenciNo,
                    AdSoyad,
                    Eposta
                FROM OGRENCI
                WHERE LOWER(OgrenciNo) = LOWER(?)
                   OR LOWER(Eposta) = LOWER(?)
                   OR LOWER(AdSoyad) LIKE LOWER(?)
                ORDER BY
                    CASE
                        WHEN LOWER(OgrenciNo) = LOWER(?) THEN 0
                        WHEN LOWER(Eposta) = LOWER(?) THEN 1
                        ELSE 2
                    END
            """, (cleaned, cleaned, like_pattern, cleaned, cleaned))

            row = cursor.fetchone()
            if not row:
                return None

            return {
                "ogrenci_no": str(row.OgrenciNo).strip(),
                "name": (row.AdSoyad or "").strip(),
                "email": (row.Eposta or "").strip(),
            }
        finally:
            connection.close()

    def save_event_attendance(self, event_id, participants):
        connection = self._open_connection()

        try:
            cursor = connection.cursor()

            cursor.execute("""
                SELECT EtkinlikDurumu
                FROM ETKINLIK
                WHERE EtkinlikID = ?
            """, (event_id,))
            event = cursor.fetchone()

            if event is None:
                raise ValueError("Etkinlik bulunamadı.")
            if normalize_event_status(event.EtkinlikDurumu) == EVENT_CANCELLED:
                raise ValueError("İptal edilen etkinlik için yoklama girilemez.")
            for person in participants:
                ogrenci_no = str(person["ogrenci_no"]).strip()
                durum_text = "Katıldı" if person.get("attended") else "Katılmadı"

                cursor.execute("""
                    SELECT 1
                    FROM ETKINLIK_KAYIT
                    WHERE EtkinlikID = ?
                      AND OgrenciNo = ?
                """, (event_id, ogrenci_no))

                if cursor.fetchone() is not None:
                    cursor.execute("""
                        UPDATE ETKINLIK_KAYIT
                        SET KatilimDurumu = ?
                        WHERE EtkinlikID = ?
                          AND OgrenciNo = ?
                    """, (durum_text, event_id, ogrenci_no))
                else:
                    cursor.execute("""
                        INSERT INTO ETKINLIK_KAYIT (OgrenciNo, EtkinlikID, KayitTarihi, KatilimDurumu)
                        VALUES (?, ?, ?, ?)
                    """, (ogrenci_no, event_id, date.today(), durum_text))

            connection.commit()
            return True
        except Exception:
            connection.rollback()
            raise
        finally:
            connection.close()