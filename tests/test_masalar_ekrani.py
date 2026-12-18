"""Masalar ekranını gerçek pencere ve geçici veri tabanı ile test eder."""

import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

KOK = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(KOK / "kod"))

from gui.ana_pencere import AnaPencere
from modeller import Kategori, Masa, MenuUrunu, Siparis, SiparisDetayi
from modeller.veritabani import VeriTabani


class MasalarEkraniTestleri(unittest.TestCase):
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
        self.masa_id = self.vt.masa_ekle(Masa(5, 4, "Rezerve", "Teras"))
        self.pencere.vt = self.vt
        self.pencere.sayfa_ac("masalar")
        self.ekran = self.pencere.aktif_sayfa
        self.assertFalse(self.ekran.bekliyor, "Masalar ekranı hâlâ veri bağlantısı bekliyor")

    def satirlar(self):
        agac = self.ekran.tablo.agac
        return [tuple(str(d) for d in agac.item(i, "values")) for i in agac.get_children()]

    def ilk_masayi_sec(self):
        agac = self.ekran.tablo.agac
        agac.selection_set(agac.get_children()[0])
        self.pencere.update()

    def test_masalar_listelenir(self):
        self.assertEqual(self.satirlar(), [(str(self.masa_id), "5", "4", "Rezerve", "Teras")])

    def test_secilen_masa_forma_gelir(self):
        self.ilk_masayi_sec()
        self.assertEqual(
            self.ekran.form.degerler(),
            {"masa_no": "5", "kapasite": "4", "durum": "Rezerve", "konum": "Teras"},
        )

    def test_yeni_masa_eklenir(self):
        self.ekran.form.doldur({"masa_no": 9, "kapasite": 2, "durum": "Dolu", "konum": "Salon"})
        self.ekran.kaydet()
        self.assertEqual(self.vt.masalari_getir()[1][1:], (9, 2, "Dolu", "Salon"))
        self.assertEqual(len(self.satirlar()), 2)

    def test_durum_secilmezse_masa_bos_eklenir(self):
        self.ekran.form.doldur({"masa_no": 9, "kapasite": 2})
        self.ekran.kaydet()
        self.assertEqual(self.vt.masalari_getir()[1][1:], (9, 2, "Boş", None))

    def test_secili_masa_guncellenir(self):
        self.ilk_masayi_sec()
        self.ekran.form.doldur({"kapasite": 6, "durum": "Boş"})
        self.ekran.kaydet()
        self.assertEqual(self.vt.masalari_getir(), [(self.masa_id, 5, 6, "Boş", "Teras")])

    def test_secili_masa_onayla_silinir(self):
        self.ilk_masayi_sec()
        with patch("gui.kayit_ekrani.onay_al", return_value=True):
            self.ekran.sil()
        self.assertEqual(self.vt.masalari_getir(), [])
        self.assertEqual(self.satirlar(), [])

    def test_gecersiz_girisler_hata_gosterir_ve_kaydedilmez(self):
        for masa_no, kapasite in ((None, 4), (9, "dört"), (9, 21), (5, 4)):
            with self.subTest(masa_no=masa_no, kapasite=kapasite):
                self.ekran.form.doldur({"masa_no": masa_no, "kapasite": kapasite})
                with patch("gui.kayit_ekrani.hata_goster") as hata_goster:
                    self.ekran.kaydet()
                self.assertEqual(hata_goster.call_args.args[1], "Geçersiz giriş")
                self.assertEqual(len(self.vt.masalari_getir()), 1)

    def siparis_ac(self):
        kategori_id = self.vt.kategori_ekle(Kategori("İçecekler"))
        urun_id = self.vt.menu_urunu_ekle(MenuUrunu(kategori_id, "Ayran", 55))
        siparis_id = self.vt.siparis_olustur(
            Siparis(self.masa_id, detaylar=[SiparisDetayi(urun_id, 1, 55)])
        )
        self.ekran.listeyi_yenile()
        return siparis_id

    def test_acik_siparisli_masa_dolu_disinda_duruma_alinamaz(self):
        self.siparis_ac()
        self.ilk_masayi_sec()
        for durum in ("Boş", "Rezerve"):
            with self.subTest(durum=durum):
                self.ekran.form.doldur({"durum": durum})
                with patch("gui.kayit_ekrani.hata_goster") as hata_goster:
                    self.ekran.kaydet()
                self.assertEqual(self.vt.masalari_getir()[0][3], "Dolu")
                self.assertIn("açık sipariş", str(hata_goster.call_args.args[0]))

    def test_acik_siparisli_masanin_diger_bilgileri_guncellenir(self):
        self.siparis_ac()
        self.ilk_masayi_sec()
        self.ekran.form.doldur({"kapasite": 6})
        self.ekran.kaydet()
        self.assertEqual(self.vt.masalari_getir(), [(self.masa_id, 5, 6, "Dolu", "Teras")])

    def test_siparisi_kapanan_masa_yeniden_rezerve_edilebilir(self):
        self.vt.siparis_durum_guncelle(self.siparis_ac(), "İptal")
        self.vt.masa_guncelle(self.masa_id, Masa(5, 4, "Rezerve", "Teras"))
        self.assertEqual(self.vt.masalari_getir()[0][3], "Rezerve")


if __name__ == "__main__":
    unittest.main()
