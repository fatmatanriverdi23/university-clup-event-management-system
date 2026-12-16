-- Var olan veritabanına etkinlik saati kolonunu ekler.
-- create_tables.sql ile sıfırdan kurulan veritabanında bu kolon zaten vardır.
USE UniversiteKulupSistemi;
GO

IF COL_LENGTH('dbo.ETKINLIK', 'EtkinlikSaati') IS NULL
BEGIN
    ALTER TABLE dbo.ETKINLIK
        ADD EtkinlikSaati TIME(0) NULL;
END;
GO
