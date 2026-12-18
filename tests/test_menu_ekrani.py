"""Menü ekranını gerçek pencere ve geçici veri tabanı ile test eder."""

import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

KOK = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(KOK / "kod"))

from gui.ana_pencere import AnaPencere
from modeller import Kategori, MenuUrunu
from modeller.veritabani import VeriTabani


class MenuEkraniTestleri(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pencere = AnaPencere()
        cls.pencere.withdraw()

    @classmethod
    def tearDownClass(cls):
        for islem in cls.pencere.tk.call("after", "info"):
            cls.pencere.after_cancel(islem)
        cls.pencere.destroy()

    def setUp(self):
        gecici = tempfile.TemporaryDirectory()
        self.addCleanup(gecici.cleanup)
        self.vt = VeriTabani(Path(gecici.name) / "test.db")
        self.addCleanup(self.vt.baglantiyi_kapat)
        self.icecek = self.vt.kategori_ekle(Kategori("İçecekler"))
        self.tatli = self.vt.kategori_ekle(Kategori("Tatlılar"))
        self.urun_id = self.vt.menu_urunu_ekle(
            MenuUrunu(self.icecek, "Ayran", 55, "Yayık ayranı", aktif=False)
        )
        self.pencere.vt = self.vt
        self.pencere.sayfa_ac("menu")
        self.ekran = self.pencere.aktif_sayfa
        self.assertEqual(type(self.ekran).__name__, "MenuYonetimiEkrani")

    def satirlar(self):
        agac = self.ekran.tablo.agac
        return [tuple(str(d) for d in agac.item(i, "values")) for i in agac.get_children()]

    def ilk_urunu_sec(self):
        agac = self.ekran.tablo.agac
        agac.selection_set(agac.get_children()[0])
        self.pencere.update()

    def test_urunler_listelenir(self):
        self.assertEqual(
            self.satirlar(),
            [(str(self.urun_id), "Ayran", "İçecekler", "55.0", "Satış dışı", "Yayık ayranı")],
        )

    def test_yeni_urun_eklenir(self):
        self.ekran.form.doldur({"urun_adi": "Sütlaç", "kategori": "Tatlılar", "fiyat": "80"})
        self.ekran.kaydet()
        urun = self.vt.menu_urunlerini_getir(arama="Sütlaç")[0]
        self.assertEqual(urun[2:], (self.tatli, "Tatlılar", "", 80.0, 1))
        self.assertEqual(len(self.satirlar()), 2)

    def test_virgullu_fiyat_kabul_edilir(self):
        self.ekran.form.doldur({"urun_adi": "Çay", "kategori": "İçecekler", "fiyat": "12,50"})
        self.ekran.kaydet()
        self.assertEqual(self.vt.menu_urunlerini_getir(arama="Çay")[0][5], 12.5)

    def test_guncelleme_diger_alanlari_korur(self):
        self.ilk_urunu_sec()
        self.ekran.form.doldur({"fiyat": "60"})
        self.ekran.kaydet()
        self.assertEqual(
            self.vt.menu_urunu_getir(self.urun_id),
            (self.urun_id, self.icecek, "Ayran", "Yayık ayranı", 60.0, 0),
        )

    def test_secili_urun_onayla_silinir(self):
        self.ilk_urunu_sec()
        with patch("gui.kayit_ekrani.onay_al", return_value=True):
            self.ekran.sil()
        self.assertEqual(self.vt.menu_urunlerini_getir(), [])

    def test_gecersiz_girisler_kaydedilmez(self):
        gecerli = {"urun_adi": "Kola", "kategori": "İçecekler", "fiyat": "40"}
        for hatali in ({"urun_adi": None}, {"kategori": None}, {"fiyat": None},
                       {"fiyat": "ucuz"}, {"fiyat": "-1"}, {"urun_adi": "Ayran"}):
            with self.subTest(hatali=hatali):
                self.ekran.form.doldur({**gecerli, **hatali})
                with patch("gui.kayit_ekrani.hata_goster") as hata_goster:
                    self.ekran.kaydet()
                self.assertEqual(hata_goster.call_args.args[1], "Geçersiz giriş")
                self.assertEqual(len(self.vt.menu_urunlerini_getir()), 1)

    def test_yeni_kategori_eklenir_ve_formda_secilir(self):
        with patch("gui.menu_yonetimi.ctk.CTkInputDialog") as pencere:
            pencere.return_value.get_input.return_value = " Çorbalar "
            self.ekran.kategori_ekle()
        self.assertIn("Çorbalar", [k[1] for k in self.vt.kategorileri_getir()])
        self.assertIn("Çorbalar", self.ekran.form.girdiler["kategori"].cget("values"))
        self.assertEqual(self.ekran.form.degerler()["kategori"], "Çorbalar")

    def test_kategori_penceresi_iptal_edilirse_kayit_yapilmaz(self):
        with patch("gui.menu_yonetimi.ctk.CTkInputDialog") as pencere:
            pencere.return_value.get_input.return_value = None
            self.ekran.kategori_ekle()
        self.assertEqual(len(self.vt.kategorileri_getir()), 2)


if __name__ == "__main__":
    unittest.main()
