
USE UniversiteKulupSistemi;
GO

--------------------------------------------------
-- 1. BOLUM (12 BOLUM)
--------------------------------------------------

INSERT INTO dbo.BOLUM (BolumAd) VALUES
(N'Bilgisayar Mühendisliği'),
(N'Elektrik Elektronik Mühendisliği'),
(N'Endüstri Mühendisliği'),
(N'İşletme'),
(N'Psikoloji'),
(N'Yazılım Mühendisliği'),
(N'Yönetim Bilişim Sistemleri'),
(N'Endüstriyel Tasarım'),
(N'İktisat'),
(N'Uluslararası İlişkiler'),
(N'İnşaat Mühendisliği'),
(N'Makine Mühendisliği');


--------------------------------------------------
-- 2. OGRENCI (65 OGRENCI)
--------------------------------------------------

INSERT INTO dbo.OGRENCI
(OgrenciNo, AdSoyad, Bolum, Sinif, Eposta, Telefon)
VALUES
('202400001', N'Ayşe Yılmaz', 1, N'3', 'ayse@marun.edu.tr', '05551111111'),
('202400002', N'Mehmet Demir', 1, N'2', 'mehmet@marun.edu.tr', '05552222222'),
('202400003', N'Zeynep Kaya', 2, N'3', 'zeynep@marun.edu.tr', '05553333333'),
('202400004', N'Emre Şahin', 2, N'4', 'emre@marun.edu.tr', '05554444444'),
('202400005', N'Elif Çelik', 3, N'2', 'elif@marun.edu.tr', '05555555555'),
('202400006', N'Burak Aydın', 3, N'3', 'burak@marun.edu.tr', '05556666666'),
('202400007', N'Deniz Arslan', 4, N'1', 'deniz@marun.edu.tr', '05557777777'),
('202400008', N'Ece Koç', 4, N'2', 'ece@marun.edu.tr', '05558888888'),
('202400009', N'Mert Özdemir', 5, N'3', 'mert@marun.edu.tr', '05559999999'),
('202400010', N'Selin Yıldız', 5, N'4', 'selin@marun.edu.tr', '05550000000'),
('202400011', N'Can Polat', 1, N'1', 'can@marun.edu.tr', '05551234567'),
('202400012', N'Naz Demir', 2, N'2', 'naz@marun.edu.tr', '05557654321'),
('202400013', N'Berk Akın', 3, N'4', 'berk@marun.edu.tr', '05559876543'),
('202400014', N'İrem Kurt', 4, N'3', 'irem@marun.edu.tr', '05553456789'),
('202400015', N'Furkan Güneş', 5, N'1', 'furkan@marun.edu.tr', '05554321987'),

('202400016', N'Ahmet Yıldırım', 1, N'1', 'ahmet.yildirim@marun.edu.tr', '05551000016'),
('202400017', N'Buse Demir', 6, N'2', 'buse.demir@marun.edu.tr', '05551000017'),
('202400018', N'Kerem Acar', 2, N'3', 'kerem.acar@marun.edu.tr', '05551000018'),
('202400019', N'Duru Şahin', 5, N'1', 'duru.sahin@marun.edu.tr', '05551000019'),
('202400020', N'Onur Çetin', 3, N'4', 'onur.cetin@marun.edu.tr', '05551000020'),
('202400021', N'Eylül Arslan', 4, N'2', 'eylul.arslan@marun.edu.tr', '05551000021'),
('202400022', N'Kaan Özkan', 7, N'3', 'kaan.ozkan@marun.edu.tr', '05551000022'),
('202400023', N'İlayda Kurt', 6, N'4', 'ilayda.kurt@marun.edu.tr', '05551000023'),
('202400024', N'Berkay Polat', 12, N'2', 'berkay.polat@marun.edu.tr', '05551000024'),
('202400025', N'Nazlı Akın', 9, N'1', 'nazli.akin@marun.edu.tr', '05551000025'),
('202400026', N'Yiğit Koç', 1, N'3', 'yigit.koc@marun.edu.tr', '05551000026'),
('202400027', N'Elif Aydın', 5, N'2', 'elif.aydin@marun.edu.tr', '05551000027'),
('202400028', N'Mert Güneş', 11, N'4', 'mert.gunes@marun.edu.tr', '05551000028'),
('202400029', N'Aslı Yalçın', 4, N'3', 'asli.yalcin@marun.edu.tr', '05551000029'),
('202400030', N'Emir Kılıç', 2, N'1', 'emir.kilic@marun.edu.tr', '05551000030'),
('202400031', N'Yağmur Erdem', 6, N'2', 'yagmur.erdem@marun.edu.tr', '05551000031'),
('202400032', N'Barış Kaplan', 3, N'4', 'baris.kaplan@marun.edu.tr', '05551000032'),
('202400033', N'Melis Şen', 10, N'1', 'melis.sen@marun.edu.tr', '05551000033'),
('202400034', N'Caner Taş', 12, N'3', 'caner.tas@marun.edu.tr', '05551000034'),
('202400035', N'Sude Bulut', 1, N'2', 'sude.bulut@marun.edu.tr', '05551000035'),
('202400036', N'Furkan Arı', 7, N'4', 'furkan.ari@marun.edu.tr', '05551000036'),
('202400037', N'Gizem Özdemir', 5, N'3', 'gizem.ozdemir@marun.edu.tr', '05551000037'),
('202400038', N'Bora Yılmaz', 11, N'2', 'bora.yilmaz@marun.edu.tr', '05551000038'),
('202400039', N'Deniz Karaca', 4, N'1', 'deniz.karaca@marun.edu.tr', '05551000039'),
('202400040', N'Ömer Faruk Aslan', 2, N'4', 'omer.aslan@marun.edu.tr', '05551000040'),
('202400041', N'Zehra Çakır', 6, N'3', 'zehra.cakir@marun.edu.tr', '05551000041'),
('202400042', N'Kübra Doğan', 9, N'2', 'kubra.dogan@marun.edu.tr', '05551000042'),
('202400043', N'Batu Eren', 1, N'1', 'batu.eren@marun.edu.tr', '05551000043'),
('202400044', N'İrem Yücel', 3, N'4', 'irem.yucel@marun.edu.tr', '05551000044'),
('202400045', N'Batuhan Korkmaz', 12, N'2', 'batuhan.korkmaz@marun.edu.tr', '05551000045'),
('202400046', N'Leyla Aksoy', 10, N'3', 'leyla.aksoy@marun.edu.tr', '05551000046'),
('202400047', N'Enes Şimşek', 7, N'1', 'enes.simsek@marun.edu.tr', '05551000047'),
('202400048', N'Naz Ekinci', 5, N'4', 'naz.ekinci@marun.edu.tr', '05551000048'),
('202400049', N'Kadir Uçar', 11, N'3', 'kadir.ucar@marun.edu.tr', '05551000049'),
('202400050', N'Esma Toprak', 4, N'2', 'esma.toprak@marun.edu.tr', '05551000050'),
('202400051', N'Rüzgar Aktaş', 1, N'4', 'ruzgar.aktas@marun.edu.tr', '05551000051'),
('202400052', N'Pelin Yıldız', 2, N'1', 'pelin.yildiz@marun.edu.tr', '05551000052'),
('202400053', N'Emrehan Öz', 6, N'3', 'emrehan.oz@marun.edu.tr', '05551000053'),
('202400054', N'Beyza Sönmez', 9, N'4', 'beyza.sonmez@marun.edu.tr', '05551000054'),
('202400055', N'Koray Duman', 12, N'2', 'koray.duman@marun.edu.tr', '05551000055'),
('202400056', N'Nazım Efe', 3, N'1', 'nazim.efe@marun.edu.tr', '05551000056'),
('202400057', N'İpek Güler', 10, N'3', 'ipek.guler@marun.edu.tr', '05551000057'),
('202400058', N'Ahsen Kılıç', 5, N'2', 'ahsen.kilic@marun.edu.tr', '05551000058'),
('202400059', N'Berke Yavuz', 7, N'4', 'berke.yavuz@marun.edu.tr', '05551000059'),
('202400060', N'Gökçe Ergin', 1, N'1', 'gokce.ergin@marun.edu.tr', '05551000060'),
('202400061', N'Veda Çalışkan', 4, N'3', 'veda.caliskan@marun.edu.tr', '05551000061'),
('202400062', N'Poyraz Şen', 11, N'2', 'poyraz.sen@marun.edu.tr', '05551000062'),
('202400063', N'Büşra Keskin', 6, N'4', 'busra.keskin@marun.edu.tr', '05551000063'),
('202400064', N'Veysel Can', 2, N'3', 'veysel.can@marun.edu.tr', '05551000064'),
('202400065', N'Asena Özer', 3, N'2', 'asena.ozer@marun.edu.tr', '05551000065');


--------------------------------------------------
-- 3. DANISMAN (15 DANISMAN)
--------------------------------------------------

INSERT INTO dbo.DANISMAN (DanismanAd, DanismanBolum)
VALUES
(N'Dr. Ahmet Öztürk', 1),
(N'Dr. Selma Aksoy', 2),
(N'Dr. Murat Yalçın', 3),
(N'Dr. Esra Karaca', 4),
(N'Dr. Cem Ergin', 5),
(N'Dr. Ayşe Korkmaz', 6),
(N'Dr. Burak Eren', 7),
(N'Dr. Zeynep Arslan', 8),
(N'Dr. Murat Demir', 9),
(N'Dr. Selin Yıldırım', 10),
(N'Dr. Emre Çelik', 11),
(N'Dr. Ece Aydın', 12),
(N'Dr. Can Aksoy', 1),
(N'Dr. Derya Şahin', 4),
(N'Dr. Okan Yalçın', 2);


--------------------------------------------------
-- 4. KULUP (15 KULUP)
--------------------------------------------------

INSERT INTO dbo.KULUP
(KulupAd, DanismanID, Aciklama, KurulusTarihi, BaskanNo, SekreterNo)
VALUES
(N'Yazılım Kulübü', 1, N'Yazılım ve teknoloji etkinlikleri düzenler.', '2022-10-01', '202400001', '202400002'),
(N'Elektronik Kulübü', 2, N'Elektronik ve devre projeleri yapar.', '2021-05-15', '202400003', '202400004'),
(N'Girişimcilik Kulübü', 3, N'Girişimcilik ve iş fikirleri üzerine çalışmalar yapar.', '2023-03-20', '202400005', '202400006'),
(N'Kariyer Kulübü', 4, N'Kariyer etkinlikleri ve seminerler düzenler.', '2020-09-10', '202400007', '202400008'),
(N'Psikoloji Kulübü', 5, N'Psikoloji alanında etkinlikler düzenler.', '2022-11-05', '202400009', '202400010'),
(N'Yapay Zeka Kulübü', 6, N'Yapay zeka ve makine öğrenmesi çalışmaları.', '2023-02-10', '202400016', '202400017'),
(N'Oyun Geliştirme Kulübü', 7, N'Oyun tasarımı ve geliştirme çalışmaları.', '2022-04-15', '202400018', '202400019'),
(N'Fotoğrafçılık Kulübü', 8, N'Fotoğrafçılık gezileri ve sergiler.', '2021-11-20', '202400020', '202400021'),
(N'Finans Kulübü', 9, N'Finans ve yatırım alanında eğitimler.', '2022-09-01', '202400022', '202400023'),
(N'Debate Kulübü', 10, N'Münazara ve hitabet etkinlikleri.', '2023-10-05', '202400024', '202400025'),
(N'Robotik Kulübü', 11, N'Robotik ve otonom sistem projeleri.', '2021-03-12', '202400026', '202400027'),
(N'Tasarım Kulübü', 12, N'Grafik tasarım ve kullanıcı deneyimi çalışmaları.', '2024-01-15', '202400028', '202400029'),
(N'Veri Bilimi Kulübü', 13, N'Bilimsel araştırma ve veri bilimi etkinlikleri.', '2022-06-18', '202400030', '202400031'),
(N'Spor Kulübü', 14, N'Spor turnuvaları ve sağlıklı yaşam etkinlikleri.', '2020-10-10', '202400032', '202400033'),
(N'Çevre Kulübü', 15, N'Çevre bilinci ve sürdürülebilirlik projeleri.', '2023-05-22', '202400034', '202400035');


--------------------------------------------------
-- 5. UYELIK
--------------------------------------------------

-- Kulup baskanlari ve sekreterleri

INSERT INTO dbo.UYELIK
(OgrenciNo, KulupID, Rol, UyelikDurumu, UyelikTarihi)
SELECT BaskanNo, KulupID, N'Başkan', N'Aktif', '2024-09-01'
FROM dbo.KULUP;

INSERT INTO dbo.UYELIK
(OgrenciNo, KulupID, Rol, UyelikDurumu, UyelikTarihi)
SELECT SekreterNo, KulupID, N'Sekreter', N'Aktif', '2024-09-01'
FROM dbo.KULUP;


-- Diger ogrencilerin kulup uyelikleri

INSERT INTO dbo.UYELIK
(OgrenciNo, KulupID, Rol, UyelikDurumu, UyelikTarihi)
SELECT
    o.OgrenciNo,
    k.KulupID,
    N'Üye',
    N'Aktif',
    DATEADD(DAY, CONVERT(INT, RIGHT(o.OgrenciNo, 3)) % 300, '2025-01-01')
FROM dbo.OGRENCI o
CROSS JOIN dbo.KULUP k
WHERE
    (CONVERT(INT, RIGHT(o.OgrenciNo, 3)) + k.KulupID) % 4 = 0
    AND NOT EXISTS
    (
        SELECT 1
        FROM dbo.UYELIK u
        WHERE u.OgrenciNo = o.OgrenciNo
          AND u.KulupID = k.KulupID
    );


-- Pasif uyelik ornegi

INSERT INTO dbo.UYELIK
(OgrenciNo, KulupID, Rol, UyelikDurumu, UyelikTarihi)
VALUES
('202400011', 2, NULL, N'Pasif', '2024-09-10');


--------------------------------------------------
-- 6. ETKINLIK (35 ETKINLIK)
--------------------------------------------------

INSERT INTO dbo.ETKINLIK
(KulupID, EtkinlikAd, MekanAd, Aciklama, EtkinlikTarihi, EtkinlikSaati, Tur, Kontenjan, EtkinlikDurumu)
VALUES
(1, N'Python Workshop', N'B-201', N'Python programlama workshop etkinliği.', '2026-12-10', '10:00', N'Eğitim', 40, N'Aktif'),
(2, N'Arduino Atölyesi', N'Laboratuvar 2', N'Arduino ile uygulamalı devre çalışması.', '2026-12-12', '13:30', N'Atölye', 25, N'Aktif'),
(3, N'Girişimcilik Zirvesi', N'Konferans Salonu', N'Girişimcilik üzerine konuşmalar.', '2026-12-15', '14:00', N'Seminer', 100, N'Aktif'),
(4, N'CV Hazırlama', N'A-101', N'CV hazırlama ve kariyer planlama.', '2026-12-18', '14:00', N'Eğitim', 50, N'Aktif'),
(5, N'Psikoloji Söyleşisi', N'Konferans Salonu', N'Psikoloji alanında söyleşi.', '2026-12-20', '16:00', N'Söyleşi', 80, N'Aktif'),

(1, N'Java Programlama Eğitimi', N'B-202', N'Java ile nesne yönelimli programlama.', '2027-01-10', '15:30', N'Eğitim', 40, N'Aktif'),
(1, N'Web Geliştirme Günleri', N'B-203', N'HTML, CSS ve JavaScript etkinliği.', '2027-01-17', '10:30', N'Atölye', 35, N'Aktif'),
(2, N'Robotik Devre Tasarımı', N'Elektronik Lab 1', N'Robotik devrelerin tasarlanması.', '2027-01-12', '14:00', N'Atölye', 25, N'Aktif'),
(2, N'Mikrodenetleyici Semineri', N'B-101', N'Mikrodenetleyici uygulamaları.', '2027-01-20', '15:00', N'Seminer', 60, N'Aktif'),
(3, N'İş Fikri Yarışması', N'Konferans Salonu', N'Öğrencilerin iş fikirlerini sunması.', '2027-02-01', '11:00', N'Yarışma', 100, N'Aktif'),
(3, N'Girişimcilik ve Yatırım', N'A-202', N'Girişimcilik üzerine uzman konuşmaları.', '2027-02-08', '11:00', N'Seminer', 80, N'Aktif'),
(4, N'Mülakat Simülasyonu', N'A-101', N'İş görüşmesi uygulamaları.', '2027-01-15', '10:00', N'Eğitim', 30, N'Aktif'),
(4, N'Teknoloji Kariyer Zirvesi', N'Konferans Salonu', N'Teknoloji sektöründen konuşmacılar.', '2027-02-12', '10:30', N'Konferans', 120, N'Aktif'),
(5, N'Stres Yönetimi', N'C-101', N'Sınav döneminde stres yönetimi.', '2027-01-18', '14:00', N'Seminer', 50, N'Aktif'),
(5, N'Psikoloji Film Gecesi', N'Konferans Salonu', N'Film gösterimi ve değerlendirme.', '2027-02-15', '19:00', N'Sosyal', 70, N'Aktif'),

(6, N'Makine Öğrenmesine Giriş', N'B-301', N'Makine öğrenmesi temel kavramları.', '2027-01-11', '14:00', N'Eğitim', 45, N'Aktif'),
(6, N'Python ile Veri Bilimi', N'B-302', N'Python ile veri analizi uygulamaları.', '2027-01-25', '13:30', N'Atölye', 35, N'Aktif'),
(7, N'Unity Oyun Geliştirme', N'B-303', N'Unity ile oyun geliştirme atölyesi.', '2027-01-14', '10:30', N'Atölye', 30, N'Aktif'),
(7, N'Oyun Jam', N'Bilgisayar Lab 2', N'Takımlar halinde oyun geliştirme.', '2027-02-05', '13:00', N'Yarışma', 50, N'Aktif'),
(8, N'Fotoğrafçılık Gezisi', N'İstanbul', N'Dış mekân fotoğraf çekimi.', '2027-01-16', '09:00', N'Gezi', 25, N'Aktif'),
(8, N'Fotoğraf Sergisi', N'Fuaye Alanı', N'Öğrenci fotoğraflarının sergilenmesi.', '2027-02-20', '11:00', N'Sergi', 100, N'Aktif'),
(9, N'Borsa ve Finans Eğitimi', N'A-301', N'Finansal piyasaların temel kavramları.', '2027-01-19', '15:30', N'Eğitim', 60, N'Aktif'),
(9, N'Finansal Okuryazarlık', N'A-302', N'Bütçe ve tasarruf yönetimi.', '2027-02-10', '15:00', N'Seminer', 80, N'Aktif'),
(10, N'Münazara Turnuvası', N'Konferans Salonu', N'Üniversiteler arası münazara.', '2027-01-22', '11:00', N'Yarışma', 80, N'Aktif'),
(10, N'Etkili Konuşma Eğitimi', N'C-202', N'Hitabet ve sunum teknikleri.', '2027-02-18', '10:00', N'Eğitim', 40, N'Aktif'),
(11, N'Çizgi İzleyen Robot', N'Robotik Lab', N'Çizgi izleyen robot uygulaması.', '2027-01-21', '14:00', N'Atölye', 25, N'Aktif'),
(11, N'Robotik Proje Sergisi', N'Fuaye Alanı', N'Öğrenci robot projelerinin sergilenmesi.', '2027-02-22', '13:00', N'Sergi', 100, N'Aktif'),
(12, N'UI/UX Tasarım Atölyesi', N'D-101', N'Kullanıcı deneyimi ve arayüz tasarımı.', '2027-01-23', '13:30', N'Atölye', 30, N'Aktif'),
(12, N'Grafik Tasarım Semineri', N'D-102', N'Grafik tasarımın temel ilkeleri.', '2027-02-16', '11:00', N'Seminer', 60, N'Aktif'),
(13, N'Bilim ve Teknoloji Paneli', N'Konferans Salonu', N'Bilimsel gelişmeler üzerine panel.', '2027-01-27', '15:00', N'Panel', 100, N'Aktif'),
(13, N'Bilimsel Araştırma Eğitimi', N'B-401', N'Araştırma yöntemleri eğitimi.', '2027-02-25', '14:00', N'Eğitim', 40, N'Aktif'),
(14, N'Futbol Turnuvası', N'Spor Sahası', N'Kulüpler arası futbol turnuvası.', '2027-01-28', '12:00', N'Turnuva', 100, N'Aktif'),
(14, N'Voleybol Turnuvası', N'Spor Salonu', N'Öğrenciler arası voleybol turnuvası.', '2027-02-28', '16:30', N'Turnuva', 80, N'Aktif'),
(15, N'Fidan Dikme Etkinliği', N'Üniversite Bahçesi', N'Çevre bilinci için fidan dikimi.', '2027-03-05', '10:00', N'Sosyal', 100, N'Aktif'),
(15, N'Sıfır Atık Semineri', N'Konferans Salonu', N'Sürdürülebilirlik ve atık yönetimi.', '2027-03-12', '14:00', N'Seminer', 70, N'Aktif');


--------------------------------------------------
-- 7. ETKINLIK_KAYIT
-- Etkinliklere ogrenci kayitlari
--------------------------------------------------

INSERT INTO dbo.ETKINLIK_KAYIT
(OgrenciNo, EtkinlikID, KayitTarihi, KatilimDurumu)
SELECT
    o.OgrenciNo,
    e.EtkinlikID,
    DATEADD(
        DAY,
        -((CONVERT(INT, RIGHT(o.OgrenciNo, 3)) % 20) + 1),
        e.EtkinlikTarihi
    ),
    CASE
        WHEN CONVERT(INT, RIGHT(o.OgrenciNo, 3)) % 3 = 0
            THEN N'Katılmadı'
        WHEN CONVERT(INT, RIGHT(o.OgrenciNo, 3)) % 3 = 1
            THEN N'Katıldı'
        ELSE NULL
    END
FROM dbo.OGRENCI o
CROSS JOIN dbo.ETKINLIK e
WHERE
    CONVERT(INT, RIGHT(o.OgrenciNo, 3)) % 7 =
    e.EtkinlikID % 7;


--------------------------------------------------
-- 8. KAYIT SAYILARINI GOSTER
--------------------------------------------------

SELECT 'BOLUM' AS Tablo, COUNT(*) AS KayitSayisi FROM dbo.BOLUM
UNION ALL
SELECT 'OGRENCI', COUNT(*) FROM dbo.OGRENCI
UNION ALL
SELECT 'DANISMAN', COUNT(*) FROM dbo.DANISMAN
UNION ALL
SELECT 'KULUP', COUNT(*) FROM dbo.KULUP
UNION ALL
SELECT 'UYELIK', COUNT(*) FROM dbo.UYELIK
UNION ALL
SELECT 'ETKINLIK', COUNT(*) FROM dbo.ETKINLIK
UNION ALL
SELECT 'ETKINLIK_KAYIT', COUNT(*) FROM dbo.ETKINLIK_KAYIT;

GO
