import sqlite3
from pathlib import Path

from modeller import Kategori, Masa, MenuUrunu, Odeme, Siparis


class VeriTabani:
    def __init__(self, db_yolu=None, sql_yolu=None):
        kok = Path(__file__).resolve().parents[1]
        self.db_yolu = Path(db_yolu) if db_yolu else Path(__file__).with_name("restoran.db")
        self.sql_yolu = Path(sql_yolu) if sql_yolu else kok / "veritabani.sql"
        self.baglanti = None
        try:
            self.baglantiyi_ac()
            self.semayi_olustur()
        except (OSError, sqlite3.Error):
            self.baglantiyi_kapat()
            raise

    def baglantiyi_ac(self):
        if self.baglanti is None:
            self.baglanti = sqlite3.connect(str(self.db_yolu))
            self.baglanti.execute("PRAGMA foreign_keys = ON")
        return self.baglanti

    def baglantiyi_kapat(self):
        if self.baglanti is not None:
            self.baglanti.close()
            self.baglanti = None

    def __enter__(self):
        return self

    def __exit__(self, hata_turu, hata, iz):
        self.baglantiyi_kapat()

    def semayi_olustur(self):
        baglanti = self.baglantiyi_ac()
        try:
            baglanti.executescript(self.sql_yolu.read_text(encoding="utf-8"))
        except (OSError, sqlite3.Error):
            baglanti.rollback()
            raise

    @staticmethod
    def _modele_cevir(deger, model_sinifi):
        if isinstance(deger, model_sinifi):
            return deger
        if isinstance(deger, dict):
            return model_sinifi(**deger)
        raise TypeError(
            f"{model_sinifi.__name__} veya dict bekleniyordu, {type(deger).__name__} geldi."
        )

    @staticmethod
    def _kategori_id_al(urun):
        kategori_id = getattr(urun, "kategori_id", None)
        if kategori_id is None:
            kategori_id = getattr(urun, "kategori", None)
        if hasattr(kategori_id, "kimlik"):
            kategori_id = kategori_id.kimlik
        return int(kategori_id)

    def _yaz(self, sorgu, parametreler=(), bulunamadi_mesaji=None):
        baglanti = self.baglantiyi_ac()
        try:
            with baglanti:
                imlec = baglanti.execute(sorgu, parametreler)
                if bulunamadi_mesaji and imlec.rowcount == 0:
                    raise ValueError(bulunamadi_mesaji)
                return imlec.lastrowid
        except sqlite3.IntegrityError as hata:
            mesaj = str(hata).lower()
            if "unique" in mesaj:
                raise ValueError("Aynı ad veya numarayla ikinci bir kayıt eklenemez.") from hata
            if "foreign key" in mesaj:
                raise ValueError(
                    "Bu kayıt kullanıldığı için silinemez veya ilişkisi geçersizdir."
                ) from hata
            if "check" in mesaj:
                raise ValueError("Girilen değer veri tabanı kurallarına uygun değil.") from hata
            raise

    # Kategoriler CRUD
    def kategori_ekle(self, kategori):
        kategori = self._modele_cevir(kategori, Kategori)
        return self._yaz(
            "INSERT INTO kategoriler (kategori_adi, aciklama, aktif) VALUES (?, ?, ?)",
            (kategori.kategori_adi, kategori.aciklama, int(kategori.aktif)),
        )

    def kategori_getir(self, kategori_id):
        baglanti = self.baglantiyi_ac()
        return baglanti.execute(
            "SELECT kategori_id, kategori_adi, aciklama, aktif FROM kategoriler WHERE kategori_id = ?",
            (int(kategori_id),),
        ).fetchone()

    def kategorileri_getir(self):
        baglanti = self.baglantiyi_ac()
        return baglanti.execute(
            "SELECT kategori_id, kategori_adi, aciklama, aktif FROM kategoriler ORDER BY kategori_adi"
        ).fetchall()

    def kategori_guncelle(self, kategori_id, kategori):
        kategori = self._modele_cevir(kategori, Kategori)
        self._yaz(
            "UPDATE kategoriler SET kategori_adi = ?, aciklama = ?, aktif = ? WHERE kategori_id = ?",
            (kategori.kategori_adi, kategori.aciklama, int(kategori.aktif), int(kategori_id)),
            "Güncellenecek kategori bulunamadı.",
        )

    def kategori_sil(self, kategori_id):
        self._yaz(
            "DELETE FROM kategoriler WHERE kategori_id = ?",
            (int(kategori_id),),
            "Silinecek kategori bulunamadı.",
        )

    # Menü ürünleri CRUD
    def menu_urunu_ekle(self, urun):
        urun = self._modele_cevir(urun, MenuUrunu)
        kategori_id = self._kategori_id_al(urun)
        return self._yaz(
            "INSERT INTO menu_urunleri (kategori_id, urun_adi, aciklama, fiyat, aktif) VALUES (?, ?, ?, ?, ?)",
            (kategori_id, urun.urun_adi, urun.aciklama, urun.fiyat, int(urun.aktif)),
        )

    def menu_urunu_getir(self, urun_id):
        baglanti = self.baglantiyi_ac()
        return baglanti.execute(
            "SELECT urun_id, kategori_id, urun_adi, aciklama, fiyat, aktif "
            "FROM menu_urunleri WHERE urun_id = ?",
            (int(urun_id),),
        ).fetchone()

    def menu_urunlerini_getir(self, kategori_id=None, arama=""):
        baglanti = self.baglantiyi_ac()
        desen = f"%{arama or ''}%"
        return baglanti.execute(
            "SELECT u.urun_id, u.urun_adi, u.kategori_id, k.kategori_adi, u.aciklama, u.fiyat, u.aktif "
            "FROM menu_urunleri AS u JOIN kategoriler AS k ON k.kategori_id = u.kategori_id "
            "WHERE (? IS NULL OR u.kategori_id = ?) AND u.urun_adi LIKE ? ORDER BY u.urun_adi",
            (kategori_id, kategori_id, desen),
        ).fetchall()

    def menu_urunu_guncelle(self, urun_id, urun):
        urun = self._modele_cevir(urun, MenuUrunu)
        kategori_id = self._kategori_id_al(urun)
        self._yaz(
            "UPDATE menu_urunleri SET kategori_id = ?, urun_adi = ?, aciklama = ?, "
            "fiyat = ?, aktif = ? WHERE urun_id = ?",
            (kategori_id, urun.urun_adi, urun.aciklama, urun.fiyat, int(urun.aktif), int(urun_id)),
            "Güncellenecek menü ürünü bulunamadı.",
        )

    def menu_urunu_sil(self, urun_id):
        self._yaz(
            "DELETE FROM menu_urunleri WHERE urun_id = ?",
            (int(urun_id),),
            "Silinecek menü ürünü bulunamadı.",
        )

    # Masa CRUD
    def masalari_getir(self):
        baglanti = self.baglantiyi_ac()
        return baglanti.execute(
            "SELECT masa_id, masa_no, kapasite, durum, konum FROM masalar ORDER BY masa_no"
        ).fetchall()

    def masa_ekle(self, masa_no, kapasite=None, durum="Boş", konum=""):
        masa = masa_no if isinstance(masa_no, Masa) else Masa(masa_no, kapasite, durum, konum)
        return self._yaz(
            "INSERT INTO masalar (masa_no, kapasite, durum, konum) VALUES (?, ?, ?, ?)",
            (masa.masa_no, masa.kapasite, masa.durum, masa.konum or None),
        )

    def _acik_siparis_var_mi(self, masa_id):
        return self.baglantiyi_ac().execute(
            "SELECT 1 FROM siparisler WHERE masa_id = ? AND durum NOT IN ('Ödendi', 'İptal') LIMIT 1",
            (int(masa_id),),
        ).fetchone() is not None

    def masa_guncelle(self, masa_id, masa_no, kapasite=None, durum="Boş", konum=""):
        masa = masa_no if isinstance(masa_no, Masa) else Masa(masa_no, kapasite, durum, konum)
        if masa.durum != "Dolu" and self._acik_siparis_var_mi(masa_id):
            raise ValueError(
                "Bu masada açık sipariş var; sipariş kapanmadan masa durumu değiştirilemez."
            )
        self._yaz(
            "UPDATE masalar SET masa_no = ?, kapasite = ?, durum = ?, konum = ? WHERE masa_id = ?",
            (masa.masa_no, masa.kapasite, masa.durum, masa.konum or None, int(masa_id)),
            "Güncellenecek masa bulunamadı.",
        )

    def masa_sil(self, masa_id):
        self._yaz(
            "DELETE FROM masalar WHERE masa_id = ?",
            (int(masa_id),),
            "Silinecek masa bulunamadı.",
        )

    # Siparişler
    def siparis_getir(self, siparis_id):
        baglanti = self.baglantiyi_ac()
        return baglanti.execute(
            "SELECT siparis_id, masa_id, acilis_zamani, kapanis_zamani, durum, notlar "
            "FROM siparisler WHERE siparis_id = ?",
            (int(siparis_id),),
        ).fetchone()

    def acik_siparisleri_getir(self):
        baglanti = self.baglantiyi_ac()
        return baglanti.execute(
            "SELECT s.siparis_id, m.masa_no, s.acilis_zamani, s.durum, s.notlar "
            "FROM siparisler AS s JOIN masalar AS m ON m.masa_id = s.masa_id "
            "WHERE s.durum NOT IN ('Ödendi', 'İptal') ORDER BY s.acilis_zamani"
        ).fetchall()

    def siparis_gecmisini_getir(self):
        baglanti = self.baglantiyi_ac()
        return baglanti.execute(
            "SELECT s.siparis_id, m.masa_no, s.acilis_zamani, s.durum, "
            "COALESCE(SUM(d.miktar * d.birim_fiyat), 0) "
            "FROM siparisler AS s JOIN masalar AS m ON m.masa_id = s.masa_id "
            "LEFT JOIN siparis_detaylari AS d ON d.siparis_id = s.siparis_id "
            "GROUP BY s.siparis_id, m.masa_no, s.acilis_zamani, s.durum "
            "ORDER BY s.siparis_id DESC"
        ).fetchall()

    def siparis_durum_guncelle(self, siparis_id, yeni_durum):
        izinli_durumlar = ("Açık", "Hazırlanıyor", "Servis Edildi", "İptal")
        if yeni_durum not in izinli_durumlar:
            raise ValueError("Sipariş durumu geçersiz.")
        baglanti = self.baglantiyi_ac()
        with baglanti:
            satir = baglanti.execute(
                "SELECT masa_id, durum FROM siparisler WHERE siparis_id = ?",
                (int(siparis_id),),
            ).fetchone()
            if satir is None:
                raise ValueError("Güncellenecek sipariş bulunamadı.")
            if satir[1] in ("Ödendi", "İptal"):
                raise ValueError("Kapanmış siparişin durumu değiştirilemez.")
            if yeni_durum == "İptal":
                baglanti.execute(
                    "UPDATE siparisler SET durum = ?, "
                    "kapanis_zamani = datetime('now', 'localtime') WHERE siparis_id = ?",
                    (yeni_durum, int(siparis_id)),
                )
                baglanti.execute(
                    "UPDATE masalar SET durum = 'Boş' WHERE masa_id = ?", (satir[0],)
                )
            else:
                baglanti.execute(
                    "UPDATE siparisler SET durum = ?, kapanis_zamani = NULL "
                    "WHERE siparis_id = ?",
                    (yeni_durum, int(siparis_id)),
                )

    def siparis_icin_masalari_getir(self, rezerve_dahil=True):
        baglanti = self.baglantiyi_ac()
        kosul = "durum != 'Dolu'" if rezerve_dahil else "durum = 'Boş'"
        return baglanti.execute(
            f"SELECT masa_id, masa_no FROM masalar WHERE {kosul} ORDER BY masa_no"
        ).fetchall()

    def aktif_menu_urunlerini_getir(self):
        baglanti = self.baglantiyi_ac()
        return baglanti.execute(
            "SELECT u.urun_id, u.urun_adi, u.fiyat, k.kategori_adi "
            "FROM menu_urunleri AS u JOIN kategoriler AS k ON k.kategori_id = u.kategori_id "
            "WHERE u.aktif = 1 AND k.aktif = 1 ORDER BY k.kategori_adi, u.urun_adi"
        ).fetchall()

    def siparis_olustur(self, siparis):
        if not isinstance(siparis, Siparis):
            raise ValueError("Geçerli bir Siparis nesnesi gereklidir.")
        if not siparis.detaylar:
            raise ValueError("Siparişte en az bir ürün bulunmalıdır.")
        baglanti = self.baglantiyi_ac()
        try:
            with baglanti:
                masa = baglanti.execute(
                    "SELECT durum FROM masalar WHERE masa_id = ?", (siparis.masa_id,)
                ).fetchone()
                if masa is None:
                    raise ValueError("Seçilen masa bulunamadı.")
                if masa[0] == "Dolu":
                    raise ValueError("Seçilen masada zaten açık sipariş var.")
                imlec = baglanti.execute(
                    "INSERT INTO siparisler (masa_id, acilis_zamani, durum, notlar) "
                    "VALUES (?, datetime('now', 'localtime'), ?, ?)",
                    (siparis.masa_id, siparis.durum, siparis.notlar or None),
                )
                siparis_id = imlec.lastrowid
                for detay in siparis.detaylar:
                    urun = baglanti.execute(
                        "SELECT fiyat FROM menu_urunleri WHERE urun_id = ? AND aktif = 1",
                        (detay.urun_id,),
                    ).fetchone()
                    if urun is None:
                        raise ValueError("Siparişteki ürün bulunamadı veya satışta değil.")
                    baglanti.execute(
                        "INSERT INTO siparis_detaylari "
                        "(siparis_id, urun_id, miktar, birim_fiyat, notlar) VALUES (?, ?, ?, ?, ?)",
                        (siparis_id, detay.urun_id, detay.miktar, urun[0], detay.notlar or None),
                    )
                baglanti.execute(
                    "UPDATE masalar SET durum = 'Dolu' WHERE masa_id = ?", (siparis.masa_id,)
                )
                return siparis_id
        except sqlite3.IntegrityError as hata:
            raise ValueError("Sipariş veri tabanı kurallarına uygun değil.") from hata

    def siparis_detaylarini_getir(self, siparis_id):
        baglanti = self.baglantiyi_ac()
        return baglanti.execute(
            "SELECT d.detay_id, u.urun_adi, d.miktar, d.birim_fiyat, d.miktar * d.birim_fiyat "
            "FROM siparis_detaylari AS d JOIN menu_urunleri AS u ON u.urun_id = d.urun_id "
            "WHERE d.siparis_id = ? ORDER BY d.detay_id",
            (int(siparis_id),),
        ).fetchall()

    def siparis_toplami(self, siparis_id):
        baglanti = self.baglantiyi_ac()
        return baglanti.execute(
            "SELECT COALESCE(SUM(miktar * birim_fiyat), 0) FROM siparis_detaylari WHERE siparis_id = ?",
            (int(siparis_id),),
        ).fetchone()[0]

    # Ödemeler
    def odeme_getir(self, siparis_id):
        baglanti = self.baglantiyi_ac()
        return baglanti.execute(
            "SELECT odeme_id, siparis_id, odeme_zamani, odeme_yontemi, tutar FROM odemeler WHERE siparis_id = ?",
            (int(siparis_id),),
        ).fetchone()

    def odenecek_siparisleri_getir(self):
        baglanti = self.baglantiyi_ac()
        return baglanti.execute(
            "SELECT s.siparis_id, m.masa_no, COALESCE(SUM(d.miktar * d.birim_fiyat), 0) "
            "FROM siparisler AS s JOIN masalar AS m ON m.masa_id = s.masa_id "
            "LEFT JOIN siparis_detaylari AS d ON d.siparis_id = s.siparis_id "
            "WHERE s.durum NOT IN ('Ödendi', 'İptal') "
            "GROUP BY s.siparis_id, m.masa_no ORDER BY s.acilis_zamani"
        ).fetchall()

    def odeme_yap(self, odeme):
        if not isinstance(odeme, Odeme):
            raise ValueError("Geçerli bir Odeme nesnesi gereklidir.")
        baglanti = self.baglantiyi_ac()
        try:
            with baglanti:
                satir = baglanti.execute(
                    "SELECT masa_id, durum FROM siparisler WHERE siparis_id = ?",
                    (odeme.siparis_id,),
                ).fetchone()
                if satir is None or satir[1] in ("Ödendi", "İptal"):
                    raise ValueError("Ödemeye uygun açık sipariş bulunamadı.")
                toplam = float(
                    baglanti.execute(
                        "SELECT COALESCE(SUM(miktar * birim_fiyat), 0) "
                        "FROM siparis_detaylari WHERE siparis_id = ?",
                        (odeme.siparis_id,),
                    ).fetchone()[0]
                )
                if toplam <= 0:
                    raise ValueError("Ödenecek sipariş bulunamadı veya sipariş toplamı sıfır.")
                if abs(toplam - odeme.tutar) > 0.001:
                    raise ValueError("Ödeme tutarı sipariş toplamıyla uyuşmuyor.")
                imlec = baglanti.execute(
                    "INSERT INTO odemeler "
                    "(siparis_id, odeme_zamani, odeme_yontemi, tutar) "
                    "VALUES (?, datetime('now', 'localtime'), ?, ?)",
                    (odeme.siparis_id, odeme.odeme_yontemi, odeme.tutar),
                )
                baglanti.execute(
                    "UPDATE siparisler SET durum = 'Ödendi', "
                    "kapanis_zamani = datetime('now', 'localtime') "
                    "WHERE siparis_id = ?",
                    (odeme.siparis_id,),
                )
                baglanti.execute(
                    "UPDATE masalar SET durum = 'Boş' WHERE masa_id = ?", (satir[0],)
                )
                return imlec.lastrowid
        except sqlite3.IntegrityError as hata:
            if "unique" in str(hata).lower():
                raise ValueError("Bu sipariş için ödeme daha önce kaydedilmiş.") from hata
            raise ValueError("Ödeme veri tabanı kurallarına uygun değil.") from hata

    def ana_panel_sayaclari(self):
        baglanti = self.baglantiyi_ac()
        toplam = baglanti.execute("SELECT COUNT(*) FROM masalar").fetchone()[0]
        dolu = baglanti.execute("SELECT COUNT(*) FROM masalar WHERE durum = 'Dolu'").fetchone()[0]
        acik = baglanti.execute(
            "SELECT COUNT(*) FROM siparisler WHERE durum NOT IN ('Ödendi', 'İptal')"
        ).fetchone()[0]
        satis = baglanti.execute(
            "SELECT COALESCE(SUM(tutar), 0) FROM odemeler WHERE date(odeme_zamani) = date('now', 'localtime')"
        ).fetchone()[0]
        return {
            "toplam_masa": toplam,
            "dolu_masa": dolu,
            "acik_siparis": acik,
            "gunluk_satis": satis,
        }