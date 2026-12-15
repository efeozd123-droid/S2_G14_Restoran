-- S2 G14 Restoran Yönetim Sistemi
-- SQLite şeması, örnek veriler ve uygulamada kullanılacak temel sorgular.
-- Uygulama bağlantısı açılırken PRAGMA foreign_keys = ON çalıştırılmalıdır.

PRAGMA foreign_keys = ON;

BEGIN TRANSACTION;

CREATE TABLE IF NOT EXISTS kategoriler (
    kategori_id INTEGER PRIMARY KEY AUTOINCREMENT,
    kategori_adi TEXT NOT NULL COLLATE NOCASE UNIQUE,
    aciklama TEXT,
    aktif INTEGER NOT NULL DEFAULT 1 CHECK (aktif IN (0, 1))
);

CREATE TABLE IF NOT EXISTS menu_urunleri (
    urun_id INTEGER PRIMARY KEY AUTOINCREMENT,
    kategori_id INTEGER NOT NULL,
    urun_adi TEXT NOT NULL COLLATE NOCASE UNIQUE,
    aciklama TEXT,
    fiyat REAL NOT NULL CHECK (fiyat > 0),
    aktif INTEGER NOT NULL DEFAULT 1 CHECK (aktif IN (0, 1)),
    FOREIGN KEY (kategori_id) REFERENCES kategoriler(kategori_id)
        ON UPDATE CASCADE ON DELETE RESTRICT
);

CREATE TABLE IF NOT EXISTS masalar (
    masa_id INTEGER PRIMARY KEY AUTOINCREMENT,
    masa_no INTEGER NOT NULL UNIQUE CHECK (masa_no > 0),
    kapasite INTEGER NOT NULL CHECK (kapasite BETWEEN 1 AND 20),
    durum TEXT NOT NULL DEFAULT 'Boş'
        CHECK (durum IN ('Boş', 'Dolu', 'Rezerve')),
    konum TEXT
);

CREATE TABLE IF NOT EXISTS siparisler (
    siparis_id INTEGER PRIMARY KEY AUTOINCREMENT,
    masa_id INTEGER NOT NULL,
    acilis_zamani TEXT NOT NULL DEFAULT (datetime('now', 'localtime')),
    kapanis_zamani TEXT,
    durum TEXT NOT NULL DEFAULT 'Açık'
        CHECK (durum IN ('Açık', 'Hazırlanıyor', 'Servis Edildi', 'Ödendi', 'İptal')),
    notlar TEXT,
    FOREIGN KEY (masa_id) REFERENCES masalar(masa_id)
        ON UPDATE CASCADE ON DELETE RESTRICT,
    CHECK (kapanis_zamani IS NULL OR kapanis_zamani >= acilis_zamani)
);

CREATE TABLE IF NOT EXISTS siparis_detaylari (
    detay_id INTEGER PRIMARY KEY AUTOINCREMENT,
    siparis_id INTEGER NOT NULL,
    urun_id INTEGER NOT NULL,
    miktar INTEGER NOT NULL CHECK (miktar > 0),
    birim_fiyat REAL NOT NULL CHECK (birim_fiyat > 0),
    notlar TEXT,
    UNIQUE (siparis_id, urun_id),
    FOREIGN KEY (siparis_id) REFERENCES siparisler(siparis_id)
        ON UPDATE CASCADE ON DELETE CASCADE,
    FOREIGN KEY (urun_id) REFERENCES menu_urunleri(urun_id)
        ON UPDATE CASCADE ON DELETE RESTRICT
);

CREATE TABLE IF NOT EXISTS odemeler (
    odeme_id INTEGER PRIMARY KEY AUTOINCREMENT,
    siparis_id INTEGER NOT NULL UNIQUE,
    odeme_zamani TEXT NOT NULL DEFAULT (datetime('now', 'localtime')),
    odeme_yontemi TEXT NOT NULL
        CHECK (odeme_yontemi IN ('Nakit', 'Kredi Kartı', 'Banka Kartı')),
    tutar REAL NOT NULL CHECK (tutar > 0),
    FOREIGN KEY (siparis_id) REFERENCES siparisler(siparis_id)
        ON UPDATE CASCADE ON DELETE RESTRICT
);

CREATE INDEX IF NOT EXISTS idx_menu_urunleri_kategori
    ON menu_urunleri(kategori_id);
CREATE INDEX IF NOT EXISTS idx_siparisler_masa_durum
    ON siparisler(masa_id, durum);
CREATE INDEX IF NOT EXISTS idx_siparis_detaylari_siparis
    ON siparis_detaylari(siparis_id);
CREATE INDEX IF NOT EXISTS idx_odemeler_zaman
    ON odemeler(odeme_zamani);

-- Örnek veriler yalnızca ilgili tablo boşken yüklenir. Böylece kullanıcının
-- sildiği demo kayıtları uygulama yeniden açıldığında geri gelmez.
INSERT INTO kategoriler (kategori_id, kategori_adi, aciklama, aktif)
SELECT * FROM (VALUES
    (1, 'Başlangıçlar', 'Servis öncesi sıcak ve soğuk seçenekler', 1),
    (2, 'Ana Yemekler', 'Et, tavuk ve sebze yemekleri', 1),
    (3, 'İçecekler', 'Soğuk ve sıcak içecekler', 1),
    (4, 'Tatlılar', 'Günlük hazırlanan tatlılar', 1)
) WHERE NOT EXISTS (SELECT 1 FROM kategoriler);

INSERT INTO menu_urunleri
    (urun_id, kategori_id, urun_adi, aciklama, fiyat, aktif)
SELECT * FROM (VALUES
    (1, 1, 'Mercimek Çorbası', 'Limon ve kıtır ekmek ile', 95.00, 1),
    (2, 1, 'Mevsim Salata', 'Mevsim yeşillikleri ve zeytinyağı', 135.00, 1),
    (3, 2, 'Izgara Köfte', 'Pilav ve közlenmiş sebze ile', 320.00, 1),
    (4, 2, 'Tavuk Şiş', 'Bulgur pilavı ve salata ile', 285.00, 1),
    (5, 3, 'Ayran', 'Ev yapımı', 55.00, 1),
    (6, 3, 'Türk Kahvesi', 'Sade, orta veya şekerli', 75.00, 1),
    (7, 4, 'Fırın Sütlaç', 'Fındık ile', 125.00, 1),
    (8, 4, 'Çikolatalı Sufle', 'Dondurma ile', 165.00, 1)
) WHERE NOT EXISTS (SELECT 1 FROM menu_urunleri);

INSERT INTO masalar (masa_id, masa_no, kapasite, durum, konum)
SELECT * FROM (VALUES
    (1, 1, 2, 'Boş', 'Pencere'),
    (2, 2, 4, 'Dolu', 'Salon'),
    (3, 3, 4, 'Boş', 'Salon'),
    (4, 4, 6, 'Rezerve', 'Bahçe'),
    (5, 5, 2, 'Boş', 'Bahçe'),
    (6, 6, 8, 'Boş', 'Salon')
) WHERE NOT EXISTS (SELECT 1 FROM masalar);

INSERT INTO siparisler
    (siparis_id, masa_id, acilis_zamani, kapanis_zamani, durum, notlar)
SELECT * FROM (VALUES
    (1, 2, '2026-12-15 18:30:00', NULL, 'Hazırlanıyor', 'Köfte iyi pişmiş olsun'),
    (2, 1, '2026-12-15 12:10:00', '2026-12-15 13:00:00', 'Ödendi', NULL)
) WHERE NOT EXISTS (SELECT 1 FROM siparisler);

INSERT INTO siparis_detaylari
    (detay_id, siparis_id, urun_id, miktar, birim_fiyat, notlar)
SELECT * FROM (VALUES
    (1, 1, 3, 2, 320.00, 'İyi pişmiş'),
    (2, 1, 5, 2, 55.00, NULL),
    (3, 2, 1, 1, 95.00, NULL),
    (4, 2, 6, 1, 75.00, 'Orta şekerli')
) WHERE NOT EXISTS (SELECT 1 FROM siparis_detaylari);

INSERT INTO odemeler
    (odeme_id, siparis_id, odeme_zamani, odeme_yontemi, tutar)
SELECT * FROM (VALUES
    (1, 2, '2026-12-15 13:00:00', 'Kredi Kartı', 170.00)
) WHERE NOT EXISTS (SELECT 1 FROM odemeler);

COMMIT;

-- PARAMETRELİ CRUD SORGU KATALOĞU
-- Aşağıdaki ? işaretleri sqlite3 parametreleridir. Bu bölüm dokümantasyon amaçlıdır.

-- KATEGORİLER
-- INSERT INTO kategoriler (kategori_adi, aciklama, aktif) VALUES (?, ?, ?);
-- SELECT kategori_id, kategori_adi, aciklama, aktif FROM kategoriler ORDER BY kategori_adi;
-- UPDATE kategoriler SET kategori_adi = ?, aciklama = ?, aktif = ? WHERE kategori_id = ?;
-- DELETE FROM kategoriler WHERE kategori_id = ?;

-- MENÜ ÜRÜNLERİ
-- INSERT INTO menu_urunleri (kategori_id, urun_adi, aciklama, fiyat, aktif) VALUES (?, ?, ?, ?, ?);
-- SELECT u.urun_id, u.urun_adi, k.kategori_adi, u.fiyat, u.aktif
-- FROM menu_urunleri AS u JOIN kategoriler AS k ON k.kategori_id = u.kategori_id
-- WHERE (? IS NULL OR u.kategori_id = ?) AND u.urun_adi LIKE ? ORDER BY u.urun_adi;
-- UPDATE menu_urunleri SET kategori_id = ?, urun_adi = ?, aciklama = ?, fiyat = ?, aktif = ?
-- WHERE urun_id = ?;
-- DELETE FROM menu_urunleri WHERE urun_id = ?;

-- MASALAR
-- INSERT INTO masalar (masa_no, kapasite, durum, konum) VALUES (?, ?, ?, ?);
-- SELECT masa_id, masa_no, kapasite, durum, konum FROM masalar ORDER BY masa_no;
-- UPDATE masalar SET masa_no = ?, kapasite = ?, durum = ?, konum = ? WHERE masa_id = ?;
-- DELETE FROM masalar WHERE masa_id = ?;

-- SİPARİŞLER
-- INSERT INTO siparisler (masa_id, durum, notlar) VALUES (?, 'Açık', ?);
-- SELECT s.siparis_id, m.masa_no, s.acilis_zamani, s.durum, s.notlar
-- FROM siparisler AS s JOIN masalar AS m ON m.masa_id = s.masa_id
-- WHERE s.durum NOT IN ('Ödendi', 'İptal') ORDER BY s.acilis_zamani;
-- UPDATE siparisler SET masa_id = ?, durum = ?, notlar = ?, kapanis_zamani = ?
-- WHERE siparis_id = ?;
-- DELETE FROM siparisler WHERE siparis_id = ?;

-- SİPARİŞ DETAYLARI
-- INSERT INTO siparis_detaylari (siparis_id, urun_id, miktar, birim_fiyat, notlar)
-- VALUES (?, ?, ?, ?, ?);
-- SELECT d.detay_id, u.urun_adi, d.miktar, d.birim_fiyat,
--        d.miktar * d.birim_fiyat AS satir_toplami
-- FROM siparis_detaylari AS d JOIN menu_urunleri AS u ON u.urun_id = d.urun_id
-- WHERE d.siparis_id = ? ORDER BY d.detay_id;
-- UPDATE siparis_detaylari SET urun_id = ?, miktar = ?, birim_fiyat = ?, notlar = ?
-- WHERE detay_id = ?;
-- DELETE FROM siparis_detaylari WHERE detay_id = ?;

-- ÖDEMELER
-- INSERT INTO odemeler (siparis_id, odeme_yontemi, tutar) VALUES (?, ?, ?);
-- SELECT odeme_id, siparis_id, odeme_zamani, odeme_yontemi, tutar
-- FROM odemeler WHERE siparis_id = ?;
-- UPDATE odemeler SET odeme_yontemi = ?, tutar = ? WHERE odeme_id = ?;
-- DELETE FROM odemeler WHERE odeme_id = ?;

-- RAPORLAR / ANA PANEL
-- SELECT COUNT(*) FROM masalar;
-- SELECT COUNT(*) FROM masalar WHERE durum = 'Dolu';
-- SELECT COUNT(*) FROM siparisler WHERE durum NOT IN ('Ödendi', 'İptal');
-- SELECT COALESCE(SUM(tutar), 0) FROM odemeler WHERE date(odeme_zamani) = date('now', 'localtime');
-- SELECT COALESCE(SUM(miktar * birim_fiyat), 0)
-- FROM siparis_detaylari WHERE siparis_id = ?;
