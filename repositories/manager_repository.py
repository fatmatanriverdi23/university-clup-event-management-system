from config.db_config import get_connection
import random


class ManagerRepository:
    
    def get_club_info(self, club_id):
        connection = get_connection()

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
                    (
                        SELECT COUNT(*)
                        FROM UYELIK U
                        WHERE U.KulupID = K.KulupID
                        AND U.UyelikDurumu = N'Aktif'
                    ) AS UyeSayisi,
                    (
                        SELECT COUNT(*)
                        FROM ETKINLIK E
                        WHERE E.KulupID = K.KulupID
                    ) AS EtkinlikSayisi
                FROM KULUP K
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
                "total_events": club.EtkinlikSayisi
            }

        finally:
            connection.close()

    def get_club_edit_options(self, club_id):
        connection = get_connection()

        try:
            cursor = connection.cursor()

            # Yalnızca bu kulübün aktif üyeleri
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
                "departments": [d.BolumAd for d in departments]
            }

        finally:
            connection.close()

    
    def update_club_info(self, club_id, updated_data):
        connection = get_connection()

        try:
            cursor = connection.cursor()

            # Yönetim kurulu için 2 veya 4 kişi seçilmeli
            board_members = updated_data["board_members"]

            if len(board_members) not in (2, 3, 4):
                raise ValueError(
                    "Yönetim kurulu için 2 veya 4 öğrenci seçmelisiniz."
                )

            # Başkan ve sekreter aynı kişi olamaz
            president_name = updated_data["president"]
            secretary_name = updated_data["secretary"]

            if president_name == secretary_name:
                raise ValueError("Başkan ve sekreter aynı kişi olamaz.")

            # Bölüm ID'sini bul
            cursor.execute("""
                SELECT BolumID
                FROM BOLUM
                WHERE BolumAd = ?
            """, (updated_data["advisor_department"],))

            department = cursor.fetchone()

            if department is None:
                raise ValueError("Seçilen bölüm bulunamadı.")

            # Danışmanı bul veya ekle
            cursor.execute("""
                SELECT DanismanID
                FROM DANISMAN
                WHERE DanismanAd = ?
                  AND DanismanBolum = ?
            """, (
                updated_data["advisor_name"],
                department.BolumID
            ))

            advisor = cursor.fetchone()

            if advisor is None:
                cursor.execute("""
                    INSERT INTO DANISMAN (DanismanAd, DanismanBolum)
                    OUTPUT INSERTED.DanismanID
                    VALUES (?, ?)
                """, (
                    updated_data["advisor_name"],
                    department.BolumID
                ))

                advisor_id = cursor.fetchone().DanismanID
            else:
                advisor_id = advisor.DanismanID

            # Başkanın öğrenci numarasını bul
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

            # Sekreterin öğrenci numarasını bul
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

            # Başkan ve sekreter bu kulübün aktif üyeleri olmalı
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

            # Yönetim kurulu üyelerinin öğrenci numaralarını bul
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

            # Seçilen öğrenciler bu kulübün aktif üyeleri olmalı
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

                # Öğrenci başka bir kulübün başkanı veya sekreteri mi?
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

                # Öğrenci başka bir kulübün yönetim kurulunda mı?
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

            # Kulüp bilgilerini güncelle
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
                club_id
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

            # Başkan ve sekreter rollerini güncelle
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
                secretary_no
            ))

            # Yeni yönetim kurulu üyelerini güncelle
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
        connection = get_connection()

        try:
            cursor = connection.cursor()

            # Bütün kulüpleri getir
            cursor.execute("""
                SELECT KulupID, KulupAd, BaskanNo, SekreterNo
                FROM KULUP
            """)

            clubs = cursor.fetchall()

            # Bütün başkan ve sekreterleri ayır
            reserved_students = set()

            for club in clubs:
                if club.BaskanNo:
                    reserved_students.add(club.BaskanNo)

                if club.SekreterNo:
                    reserved_students.add(club.SekreterNo)

            # Kulüplerin aktif üyelerini getir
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
                    "candidates": candidates
                }

            # Her kulüpte en az iki aday bulunmalı
            for club_id, data in club_candidates.items():
                if len(data["candidates"]) < 2:
                    raise ValueError(
                        f"{data['name']} kulübünde yeterli aday yok."
                    )

            # Kulüpleri aday sayısına göre sırala.
            # Önce aday havuzu küçük olanlar işlenecek.
            ordered_clubs = sorted(
                club_candidates.keys(),
                key=lambda cid: len(
                    club_candidates[cid]["candidates"]
                )
            )

            assigned_students = set()
            assignments = {club_id: [] for club_id in club_candidates}

            # Birinci aşama: Her kulübe iki kişi ata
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

                # Başka kulüplerde de aday olanları mümkün olduğunca koru
                def candidate_priority(student):
                    other_clubs = sum(
                        student in data["candidates"]
                        for other_id, data in club_candidates.items()
                        if other_id != club_id
                    )
                    return other_clubs

                candidates.sort(key=candidate_priority)

                selected = random.sample(candidates[:max(2, len(candidates))],
                                         2)

                assignments[club_id].extend(selected)
                assigned_students.update(selected)

            # İkinci aşama: Kalan uygun öğrencileri dağıt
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

            # Her kulübe en az iki kişi atanmış mı?
            for club_id, members in assignments.items():
                if len(members) < 2:
                    raise ValueError(
                        f"{club_candidates[club_id]['name']} "
                        "kulübüne yeterli kişi atanamadı."
                    )

            # Eski yönetim kurulu rollerini sıfırla
            cursor.execute("""
                UPDATE UYELIK
                SET Rol = N'Üye'
                WHERE UyelikDurumu = N'Aktif'
                  AND Rol = N'Yönetim Kurulu'
            """)

            # Yeni rolleri veritabanına kaydet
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
                    "board_count": len(members)
                })

            connection.commit()
            return results

        except Exception:
            connection.rollback()
            raise

        finally:
            connection.close()

    def get_club_members(self, club_id):
        connection = get_connection()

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
                    )
                }
                for member in members
            ]

        finally:
            connection.close()

    def update_member_status(self, club_id, member_id, new_status):
        connection = get_connection()

        try:
            cursor = connection.cursor()

            if new_status == "Pasif":
                # Başkan veya sekreter pasife alınamaz.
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
