--------------------------------------------------
-- GEÇMİŞ ETKİNLİKLER (15 ETKİNLİK, KULÜP BAŞINA 1) VE KATILIM KAYITLARI
-- sample_data.sql'den SONRA çalıştırılır.
-- Birden fazla kez çalıştırılabilir: zaten eklenmiş etkinlikler tekrar eklenmez.
--------------------------------------------------

USE UniversiteKulupSistemi;
GO

DECLARE @GecmisEtkinlikler TABLE (
    KulupID INT,
    EtkinlikAd NVARCHAR(50),
    MekanAd NVARCHAR(50),
    Aciklama NVARCHAR(200),
    EtkinlikTarihi DATE,
    EtkinlikSaati TIME(0),
    Tur NVARCHAR(50),
    Kontenjan INT
);

INSERT INTO @GecmisEtkinlikler
(KulupID, EtkinlikAd, MekanAd, Aciklama, EtkinlikTarihi, EtkinlikSaati, Tur, Kontenjan)
VALUES
(1, N'Git ve GitHub Eğitimi', N'B-201', N'Versiyon kontrolü ve ekip çalışması temelleri.', '2026-09-22', '14:00', N'Eğitim', 40),
(2, N'Lehimleme Atölyesi', N'Elektronik Lab 1', N'Temel lehimleme teknikleri ve devre kartı montajı.', '2026-09-29', '13:30', N'Atölye', 20),
(3, N'Startup Hikayeleri', N'Konferans Salonu', N'Başarılı girişimcilerin deneyimlerini paylaştığı söyleşi.', '2026-10-06', '16:00', N'Söyleşi', 100),
(4, N'LinkedIn Profil Atölyesi', N'A-101', N'Etkili bir LinkedIn profili oluşturma.', '2026-09-24', '10:30', N'Atölye', 30),
(5, N'Zihin ve Bellek Semineri', N'C-101', N'Bellek nasıl çalışır, verimli öğrenme teknikleri.', '2026-10-01', '14:00', N'Seminer', 50),
(6, N'Derin Öğrenmeye Giriş', N'B-301', N'Yapay sinir ağlarının temel kavramları.', '2026-10-08', '10:00', N'Eğitim', 45),
(7, N'Pixel Art Atölyesi', N'B-303', N'Oyunlar için pixel art karakter tasarımı.', '2026-09-30', '13:30', N'Atölye', 25),
(8, N'Portre Fotoğrafçılığı', N'D-201', N'Işık kullanımı ve portre çekim teknikleri.', '2026-10-03', '10:00', N'Eğitim', 25),
(9, N'Kripto Paralar Semineri', N'A-301', N'Blok zinciri ve kripto paraların temelleri.', '2026-10-13', '14:00', N'Seminer', 70),
(10, N'Münazara Temelleri', N'C-202', N'Münazara kuralları ve argüman kurma.', '2026-09-23', '15:30', N'Eğitim', 40),
(11, N'Sensörler ve Motorlar', N'Robotik Lab', N'Robot projelerinde sensör ve motor kullanımı.', '2026-10-07', '13:30', N'Atölye', 25),
(12, N'Figma ile Prototipleme', N'D-101', N'Figma ile uygulama arayüzü prototipi oluşturma.', '2026-10-14', '10:30', N'Atölye', 30),
(13, N'Veri Görselleştirme', N'B-401', N'Python ile veriden anlamlı grafikler üretme.', '2026-10-15', '14:00', N'Eğitim', 40),
(14, N'Basketbol Turnuvası', N'Spor Salonu', N'Fakülteler arası basketbol turnuvası.', '2026-10-17', '12:00', N'Turnuva', 80),
(15, N'Geri Dönüşüm Atölyesi', N'C-301', N'Atık malzemelerden yeniden kullanılabilir ürünler.', '2026-10-10', '13:30', N'Atölye', 30);

DECLARE @Eklenenler TABLE (EtkinlikID INT, KulupID INT, EtkinlikTarihi DATE, Kontenjan INT);

-- Daha önce eklenmemiş olanları ekle
INSERT INTO dbo.ETKINLIK
(KulupID, EtkinlikAd, MekanAd, Aciklama, EtkinlikTarihi, EtkinlikSaati, Tur, Kontenjan, EtkinlikDurumu)
OUTPUT INSERTED.EtkinlikID, INSERTED.KulupID, INSERTED.EtkinlikTarihi, INSERTED.Kontenjan
INTO @Eklenenler
SELECT g.KulupID, g.EtkinlikAd, g.MekanAd, g.Aciklama, g.EtkinlikTarihi, g.EtkinlikSaati, g.Tur, g.Kontenjan, N'Aktif'
FROM @GecmisEtkinlikler g
WHERE NOT EXISTS (
    SELECT 1
    FROM dbo.ETKINLIK e
    WHERE e.KulupID = g.KulupID
      AND e.EtkinlikAd = g.EtkinlikAd
      AND e.EtkinlikTarihi = g.EtkinlikTarihi
);

-- Yeni eklenen etkinliklere, kulübün aktif üyelerinin yaklaşık üçte ikisini kaydet
-- (kontenjanı aşmadan). Kayıtlıların yaklaşık %80'i katılmış, kalanı katılmamış.
INSERT INTO dbo.ETKINLIK_KAYIT
(OgrenciNo, EtkinlikID, KayitTarihi, KatilimDurumu)
SELECT
    aday.OgrenciNo,
    aday.EtkinlikID,
    DATEADD(DAY, -((aday.Numara % 14) + 1), aday.EtkinlikTarihi),
    CASE
        WHEN (aday.Numara * 7 + aday.EtkinlikID) % 5 = 0 THEN N'Katılmadı'
        ELSE N'Katıldı'
    END
FROM (
    SELECT
        u.OgrenciNo,
        y.EtkinlikID,
        y.EtkinlikTarihi,
        y.Kontenjan,
        CONVERT(INT, RIGHT(u.OgrenciNo, 3)) AS Numara,
        ROW_NUMBER() OVER (PARTITION BY y.EtkinlikID ORDER BY u.OgrenciNo) AS Sira
    FROM @Eklenenler y
    INNER JOIN dbo.UYELIK u
        ON u.KulupID = y.KulupID
       AND u.UyelikDurumu = N'Aktif'
    WHERE (CONVERT(INT, RIGHT(u.OgrenciNo, 3)) + y.EtkinlikID) % 3 <> 0
) aday
WHERE aday.Sira <= ISNULL(aday.Kontenjan, aday.Sira);

SELECT
    (SELECT COUNT(*) FROM @Eklenenler) AS EklenenEtkinlik,
    (SELECT COUNT(*) FROM dbo.ETKINLIK_KAYIT k
        WHERE k.EtkinlikID IN (SELECT EtkinlikID FROM @Eklenenler)) AS EklenenKayit;
GO
