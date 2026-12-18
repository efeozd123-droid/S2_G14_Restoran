PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS kategoriler (
    kategori_id INTEGER PRIMARY KEY AUTOINCREMENT,
    kategori_adi TEXT NOT NULL UNIQUE,
    aciklama TEXT,
    aktif INTEGER NOT NULL DEFAULT 1 CHECK (aktif IN (0, 1))
);

CREATE TABLE IF NOT EXISTS menu_urunleri (
    urun_id INTEGER PRIMARY KEY AUTOINCREMENT,
    kategori_id INTEGER NOT NULL,
    urun_adi TEXT NOT NULL UNIQUE,
    aciklama TEXT,
    fiyat REAL NOT NULL CHECK (fiyat >= 0),
    aktif INTEGER NOT NULL DEFAULT 1 CHECK (aktif IN (0, 1)),
    FOREIGN KEY (kategori_id) REFERENCES kategoriler (kategori_id) ON DELETE RESTRICT
);

CREATE TABLE IF NOT EXISTS masalar (
    masa_id INTEGER PRIMARY KEY AUTOINCREMENT,
    masa_no INTEGER NOT NULL UNIQUE CHECK (masa_no > 0),
    kapasite INTEGER NOT NULL CHECK (kapasite BETWEEN 1 AND 20),
    durum TEXT NOT NULL DEFAULT 'Boş' CHECK (durum IN ('Boş', 'Dolu', 'Rezerve')),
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
    FOREIGN KEY (masa_id) REFERENCES masalar (masa_id) ON DELETE RESTRICT
);

CREATE TABLE IF NOT EXISTS siparis_detaylari (
    detay_id INTEGER PRIMARY KEY AUTOINCREMENT,
    siparis_id INTEGER NOT NULL,
    urun_id INTEGER NOT NULL,
    miktar INTEGER NOT NULL CHECK (miktar > 0),
    birim_fiyat REAL NOT NULL CHECK (birim_fiyat > 0),
    notlar TEXT,
    FOREIGN KEY (siparis_id) REFERENCES siparisler (siparis_id) ON DELETE CASCADE,
    FOREIGN KEY (urun_id) REFERENCES menu_urunleri (urun_id) ON DELETE RESTRICT
);

CREATE TABLE IF NOT EXISTS odemeler (
    odeme_id INTEGER PRIMARY KEY AUTOINCREMENT,
    siparis_id INTEGER NOT NULL UNIQUE,
    odeme_zamani TEXT NOT NULL DEFAULT (datetime('now', 'localtime')),
    odeme_yontemi TEXT NOT NULL CHECK (odeme_yontemi IN ('Nakit', 'Kredi Kartı', 'Banka Kartı')),
    tutar REAL NOT NULL CHECK (tutar > 0),
    FOREIGN KEY (siparis_id) REFERENCES siparisler (siparis_id) ON DELETE RESTRICT
);
