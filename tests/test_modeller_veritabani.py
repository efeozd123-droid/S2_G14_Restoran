"""GUI olmadan calisan model ve veritabani testleri."""

import sqlite3
import sys
import tempfile
import unittest
from pathlib import Path


KOK = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(KOK / "kod"))

from modeller import Kategori, MenuUrunu
from modeller.veritabani import VeriTabani


class ModelTestleri(unittest.TestCase):
    def test_bos_kategori_adi_reddedilir(self):
        with self.assertRaises(ValueError):
            Kategori("  ")

    def test_bos_urun_adi_reddedilir(self):
        with self.assertRaises(ValueError):
            MenuUrunu(1, "", fiyat=10)

    def test_gecersiz_fiyatlar_reddedilir(self):
        for fiyat in (0, -1, "fiyat"):
            with self.subTest(fiyat=fiyat), self.assertRaises(ValueError):
                MenuUrunu(1, "Test", fiyat=fiyat)

    def test_aktiflik_degerleri_dogru_cevrilir(self):
        for deger in (True, 1, "1", "true", "Evet", "Aktif", "Satışta"):
            with self.subTest(deger=deger):
                self.assertTrue(Kategori("Test", aktif=deger).aktif)
        for deger in (False, 0, "0", "false", "Hayır", "Pasif", "Satış dışı"):
            with self.subTest(deger=deger):
                self.assertFalse(MenuUrunu(1, "Test", fiyat=10, aktif=deger).aktif)

    def test_gecersiz_aktiflik_degerleri_reddedilir(self):
        for deger in (None, "", "belirsiz", 2, -1):
            with self.subTest(deger=deger), self.assertRaises(ValueError):
                Kategori("Test", aktif=deger)

    def test_kategori_kimligi_pozitif_tam_sayi_olmalidir(self):
        self.assertEqual(MenuUrunu("3", "Test", fiyat=10).kategori, 3)
        for kategori in (None, "", "kategori", 0, -1, True, 1.5):
            with self.subTest(kategori=kategori), self.assertRaises(ValueError):
                MenuUrunu(kategori, "Test", fiyat=10)


class VeriTabaniTestleri(unittest.TestCase):
    def setUp(self):
        self.gecici = tempfile.TemporaryDirectory()
        self.vt = VeriTabani(Path(self.gecici.name) / "test.db")

    def tearDown(self):
        self.vt.baglantiyi_kapat()
        self.gecici.cleanup()

    def test_foreign_keys_aciktir(self):
        self.assertEqual(self.vt.baglanti.execute("PRAGMA foreign_keys").fetchone()[0], 1)

    def test_ayni_kategori_ve_urun_tekrar_eklenemez(self):
        kategori = Kategori("Test kategorisi")
        kategori_id = self.vt.kategori_ekle(kategori)
        with self.assertRaises(ValueError):
            self.vt.kategori_ekle(kategori)
        urun = MenuUrunu(kategori_id, "Test urunu", fiyat=15)
        self.vt.menu_urunu_ekle(urun)
        with self.assertRaises(ValueError):
            self.vt.menu_urunu_ekle(urun)

    def test_kullanilan_kategori_silinemez(self):
        kategori_id = self.vt.kategori_ekle(Kategori("Kullanilan"))
        self.vt.menu_urunu_ekle(MenuUrunu(kategori_id, "Bagli urun", fiyat=20))
        with self.assertRaises(ValueError):
            self.vt.kategori_sil(kategori_id)

    def test_menu_crud(self):
        kategori_id = self.vt.kategori_ekle(Kategori("CRUD"))
        urun_id = self.vt.menu_urunu_ekle(MenuUrunu(kategori_id, "Ilk", fiyat=10))
        self.assertTrue(any(s[0] == urun_id for s in self.vt.menu_urunlerini_getir()))
        self.vt.menu_urunu_guncelle(urun_id, MenuUrunu(kategori_id, "Yeni", fiyat=25))
        self.assertEqual(self.vt.menu_urunlerini_getir(arama="Yeni")[0][5], 25)
        self.vt.menu_urunu_sil(urun_id)
        self.assertEqual(self.vt.menu_urunlerini_getir(arama="Yeni"), [])

    def test_bulunamayan_kayitlar_guncellenemez_ve_silinemez(self):
        kategori = Kategori("Olmayan")
        urun = MenuUrunu(1, "Olmayan", fiyat=10)
        islemler = (
            lambda: self.vt.kategori_guncelle(99999, kategori),
            lambda: self.vt.kategori_sil(99999),
            lambda: self.vt.menu_urunu_guncelle(99999, urun),
            lambda: self.vt.menu_urunu_sil(99999),
            lambda: self.vt.masa_guncelle(99999, 99, 2, "Boş"),
            lambda: self.vt.masa_sil(99999),
        )
        for islem in islemler:
            with self.subTest(islem=islem), self.assertRaises(ValueError):
                islem()

    def test_eksik_sema_dosyasinda_baglanti_kapanir(self):
        nesne = VeriTabani.__new__(VeriTabani)
        eksik = Path(self.gecici.name) / "eksik.sql"
        with self.assertRaises(OSError):
            nesne.__init__(Path(self.gecici.name) / "eksik.db", eksik)
        self.assertIsNone(nesne.baglanti)

    def test_hatali_sema_dosyasinda_baglanti_kapanir(self):
        nesne = VeriTabani.__new__(VeriTabani)
        hatali = Path(self.gecici.name) / "hatali.sql"
        hatali.write_text("BU SQL DEĞİL;", encoding="utf-8")
        with self.assertRaises(sqlite3.Error):
            nesne.__init__(Path(self.gecici.name) / "hatali.db", hatali)
        self.assertIsNone(nesne.baglanti)


if __name__ == "__main__":
    unittest.main()
