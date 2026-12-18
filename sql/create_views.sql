-- Uygulamanın kullandığı view'lar.
-- create_tables.sql'den sonra çalıştırılır; tekrar çalıştırılması sorun çıkarmaz.

-- Her kulübün aktif üye sayısı.
-- Yönetici panelindeki "Kulüp Bilgileri" sayfası toplam üye sayısını buradan alır
-- (ManagerRepository.get_club_info).
CREATE OR ALTER VIEW vw_KulupAktifUyeSayilari
AS
SELECT
    K.KulupID,
    K.KulupAd,
    COUNT(U.OgrenciNo) AS AktifUyeSayisi
FROM KULUP K
INNER JOIN UYELIK U
    ON K.KulupID = U.KulupID
WHERE U.UyelikDurumu = N'Aktif'
GROUP BY K.KulupID, K.KulupAd;
GO
