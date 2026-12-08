
class MemberRepository:
    """Şimdilik arayüz için örnek veri sağlar."""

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
                "status": "Kaydolmadı",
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
                "status": "Kaydolmadı",
            },
            {
                "id": 4,
                "name": "Veri Bilimi Semineri",
                "club": "Yazılım Kulübü",
                "date": "24 Aralık 2026",
                "time": "15:00",
                "location": "Göztepe Kampüsü",
                "status": "Kaydolmadı",
            },
            {
                "id": 5,
                "name": "Robotik ve Otomasyon Atölyesi",
                "club": "IEEE Öğrenci Kolu",
                "date": "26 Aralık 2026",
                "time": "11:00",
                "location": "Recep Tayyip Erdoğan Külliyesi",
                "status": "Kaydolmadı",
            },
        ]

    def get_clubs(self, member_id):
        return [
            {
                "id": 1,
                "name": "Yazılım Kulübü",
                "role": "Yönetim Kurulu Üyesi",
                "location": "Göztepe Kampüsü",
                "description": "Yazılım, teknoloji ve programlama etkinlikleri.",
            },
            {
                "id": 2,
                "name": "IEEE Öğrenci Kolu",
                "role": "Üye",
                "location": "Recep Tayyip Erdoğan Külliyesi",
                "description": "Teknoloji, mühendislik ve kariyer etkinlikleri.",
            },
        ]

    def get_available_clubs(self, member_id):
        return [
            {
                "id": 3,
                "name": "Girişimcilik Kulübü",
                "location": "Göztepe Kampüsü",
                "description": "Girişimcilik ve yenilikçi fikirler üzerine çalışmalar.",
            },
            {
                "id": 4,
                "name": "Sosyal Sorumluluk Kulübü",
                "location": "Göztepe Kampüsü",
                "description": "Toplumsal fayda ve gönüllülük projeleri.",
            },
        ]

    def get_announcements(self, member_id):
        events = {
            event["id"]: event
            for event in self.get_events(member_id)
        }

        return [
            {
                "id": 1,
                "title": "Bahar Dönemi Kulüp Başvuruları",
                "club": "Öğrenci Kulüpleri Koordinatörlüğü",
                "date": "8 Aralık 2026",
                "description": (
                    "Bahar dönemi kulüp başvuruları ve üyelik işlemleri "
                    "hakkında bilgilendirme."
                ),
            },
            {
                "id": 2,
                "title": "Yapay Zeka ve Gelecek",
                "club": "Yazılım Kulübü",
                "date": "8 Aralık 2026",
                "description": (
                    "Yapay zekânın geleceğinin konuşulacağı etkinliğimiz "
                    "için kayıtlar başladı."
                ),
                "event": events[1],
            },
            {
                "id": 3,
                "title": "Python Atölyesi",
                "club": "Yazılım Kulübü",
                "date": "7 Aralık 2026",
                "description": (
                    "Temel Python uygulamalarının yapılacağı atölyemize "
                    "katılabilirsiniz."
                ),
                "event": events[3],
            },
            {
                "id": 4,
                "title": "Veri Bilimi Semineri",
                "club": "Yazılım Kulübü",
                "date": "8 Aralık 2026",
                "description": (
                    "Veri bilimi ve makine öğrenmesi üzerine "
                    "gerçekleştirilecek seminerimize kayıt olabilirsiniz."
                ),
                "event": events[4],
            },
            {
                "id": 5,
                "title": "Gönüllülük Projesi",
                "club": "Sosyal Sorumluluk Kulübü",
                "date": "5 Aralık 2026",
                "description": (
                    "Yeni gönüllülük projemize katılmak isteyen "
                    "öğrenciler başvurabilir."
                ),
            },
        ]
