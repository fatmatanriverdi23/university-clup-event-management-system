
# repositories/member_repository.py

class MemberRepository:
    """Member ekranında kullanılacak verileri sağlar.
    Şimdilik örnek veriler kullanılır; ileride SQL'e bağlanacak.
    """

    def get_member(self, member_id):
        return {
            "id": member_id,
            "name": "Ayşe Yılmaz",
            "email": "ayse.yilmaz@marun.edu.tr",
        }

    def get_events(self, member_id):
        return [
            {
                "id": 1,
                "name": "Yapay Zeka ve Gelecek",
                "club": "Yazılım Kulübü",
                "date": "15 Aralık 2026",
                "time": "14:00",
                "location": "Göztepe Kampüsü",
                "status": "Katılacağım",
            },
            {
                "id": 2,
                "name": "Kariyer Günleri",
                "club": "IEEE Öğrenci Kolu",
                "date": "18 Aralık 2026",
                "time": "10:00",
                "location": "Recep Tayyip Erdoğan Külliyesi",
                "status": "Katıldım",
            },
            {
                "id": 3,
                "name": "Python Atölyesi",
                "club": "Yazılım Kulübü",
                "date": "22 Aralık 2026",
                "time": "13:30",
                "location": "Göztepe Kampüsü",
                "status": "Katılacağım",
            },
        ]

    def get_clubs(self, member_id):
        return [
            {
                "name": "Yazılım Kulübü",
                "role": "Yönetim Kurulu Üyesi",
                "location": "Göztepe Kampüsü",
                "description": "Yazılım, teknoloji ve programlama etkinlikleri.",
            },
            {
                "name": "IEEE Öğrenci Kolu",
                "role": "Üye",
                "location": "Recep Tayyip Erdoğan Külliyesi",
                "description": "Teknoloji, mühendislik ve kariyer etkinlikleri.",
            },
        ]

    def get_announcements(self, member_id):
        # Duyurular üye olunan kulüplerle sınırlı değildir.
        return [
            {
                "title": "Bahar Dönemi Kulüp Başvuruları",
                "club": "Öğrenci Kulüpleri Koordinatörlüğü",
                "date": "8 Aralık 2026",
                "description": "Bahar dönemi kulüp başvuruları ve üyelik işlemleri hakkında bilgilendirme.",
            },
            {
                "title": "Teknoloji Zirvesi Başlıyor",
                "club": "IEEE Öğrenci Kolu",
                "date": "7 Aralık 2026",
                "description": "Üniversitemizde düzenlenecek teknoloji zirvesinin kayıtları açılmıştır.",
            },
            {
                "title": "Gönüllülük Projesi",
                "club": "Sosyal Sorumluluk Kulübü",
                "date": "5 Aralık 2026",
                "description": "Yeni gönüllülük projemize katılmak isteyen öğrenciler başvurabilir.",
            },
        ]
