"""Siparişler, Ana Panel ve Ödeme ekranlarını gerçek pencere ve geçici veri tabanı ile test eder."""

import sqlite3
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


def setUpModule():
    global PENCERE
    PENCERE = AnaPencere()
    PENCERE.withdraw()


def tearDownModule():
    for islem in PENCERE.tk.call("after", "info"):
        PENCERE.after_cancel(islem)
    PENCERE.destroy()


class EkranTestTabani(unittest.TestCase):
    def setUp(self):
        self.pencere = PENCERE
        gecici = tempfile.TemporaryDirectory()
        self.addCleanup(gecici.cleanup)
        self.vt = VeriTabani(Path(gecici.name) / "test.db")
        self.addCleanup(self.vt.baglantiyi_kapat)
        self.masa_id = self.vt.masa_ekle(Masa(5, 4))
        self.dolu_id = self.vt.masa_ekle(Masa(6, 4, "Dolu"))
        kategori_id = self.vt.kategori_ekle(Kategori("İçecekler"))
        self.ayran = self.vt.menu_urunu_ekle(MenuUrunu(kategori_id, "Ayran", 55))
        self.cay = self.vt.menu_urunu_ekle(MenuUrunu(kategori_id, "Çay", 12.5))
        self.vt.menu_urunu_ekle(MenuUrunu(kategori_id, "Limonata", 80, aktif=False))
        self.pencere.vt = self.vt

    def sayfa_ac(self, anahtar, sinif_adi):
        self.pencere.sayfa_ac(anahtar)
        self.ekran = self.pencere.aktif_sayfa
        self.assertEqual(type(self.ekran).__name__, sinif_adi)

    def siparis_ac(self):
        return self.vt.siparis_olustur(
            Siparis(self.masa_id, detaylar=[SiparisDetayi(self.ayran, 2, 55)])
        )

    def satirlar(self, tablo):
        return [tuple(str(d) for d in tablo.agac.item(i, "values"))
                for i in tablo.agac.get_children()]

    def sec(self, tablo, sira=0):
        tablo.agac.selection_set(tablo.agac.get_children()[sira])
        self.pencere.update()


class SiparisEkraniTestleri(EkranTestTabani):
    def setUp(self):
        super().setUp()
        self.sayfa_ac("siparisler", "SiparislerEkrani")

    def sepete_ekle(self, sira, miktar):
        self.sec(self.ekran.urun_tablosu, sira)
        self.ekran.miktar.delete(0, "end")
        self.ekran.miktar.insert(0, miktar)
        self.ekran._urunu_ekle()

    def test_yalniz_satistaki_urunler_ve_uygun_masalar_gelir(self):
        self.assertEqual([s[1] for s in self.satirlar(self.ekran.urun_tablosu)], ["Ayran", "Çay"])
        self.assertEqual(self.ekran.masa.cget("values"), ["Masa 5"])

    def test_siparis_olusturulur_ve_masa_dolar(self):
        self.ekran.masa.set("Masa 5")
        self.sepete_ekle(0, "2")
        self.sepete_ekle(1, "1")
        self.assertIn("122.50", self.ekran.toplam.cget("text"))
        self.ekran.notlar.insert(0, "Acele")
        with patch("gui.siparisler.bilgi_goster"):
            self.ekran._siparisi_olustur()
        siparis = self.vt.acik_siparisleri_getir()[0]
        self.assertEqual((siparis[1], siparis[3], siparis[4]), (5, "Açık", "Acele"))
        self.assertEqual(self.vt.siparis_toplami(siparis[0]), 122.5)
        self.assertEqual(self.vt.masalari_getir()[0][3], "Dolu")
        self.assertEqual(self.satirlar(self.ekran.sepet_tablosu), [])
        self.assertEqual(len(self.satirlar(self.ekran.siparis_tablosu)), 1)

    def test_sepetten_urun_cikarilir(self):
        self.sepete_ekle(0, "2")
        self.sepete_ekle(1, "1")
        self.sec(self.ekran.sepet_tablosu, 0)
        self.ekran._urunu_cikar()
        self.assertEqual([s[1] for s in self.satirlar(self.ekran.sepet_tablosu)], ["Çay"])
        self.assertIn("12.50", self.ekran.toplam.cget("text"))

    def test_gecersiz_miktar_sepete_eklenmez(self):
        for miktar in ("", "0", "-1", "iki", "1.5"):
            with self.subTest(miktar=miktar), patch("gui.siparisler.hata_goster") as hata:
                self.sepete_ekle(0, miktar)
                hata.assert_called_once()
                self.assertEqual(self.ekran._sepet, [])

    def test_masasiz_veya_bos_siparis_kaydedilmez(self):
        with patch("gui.siparisler.hata_goster") as hata:
            self.ekran._siparisi_olustur()
            self.ekran.masa.set("Masa 5")
            self.ekran._siparisi_olustur()
        self.assertEqual(hata.call_count, 2)
        self.assertEqual(self.vt.acik_siparisleri_getir(), [])

    def test_durum_guncellenir_ve_detaylar_gorunur(self):
        siparis_id = self.siparis_ac()
        self.ekran._siparisleri_yukle()
        self.sec(self.ekran.siparis_tablosu)
        self.assertEqual(self.satirlar(self.ekran.detay_tablosu),
                         [("Ayran", "2", "55.00", "110.00")])
        self.ekran.durum.set("Hazırlanıyor")
        self.ekran._durumu_guncelle()
        self.assertEqual(self.vt.siparis_getir(siparis_id)[4], "Hazırlanıyor")

    def test_iptal_onay_ister_ve_masayi_bosaltir(self):
        siparis_id = self.siparis_ac()
        self.ekran._siparisleri_yukle()
        for onay, durum, masa in ((False, "Açık", "Dolu"), (True, "İptal", "Boş")):
            with self.subTest(onay=onay):
                self.sec(self.ekran.siparis_tablosu)
                self.ekran.durum.set("İptal")
                with patch("gui.siparisler.onay_al", return_value=onay):
                    self.ekran._durumu_guncelle()
                self.assertEqual(self.vt.siparis_getir(siparis_id)[4], durum)
                self.assertEqual(self.vt.masalari_getir()[0][3], masa)

    def test_kapanmis_siparis_degistirilemez(self):
        self.vt.siparis_durum_guncelle(self.siparis_ac(), "İptal")
        self.ekran._siparisleri_yukle()
        self.sec(self.ekran.siparis_tablosu)
        self.ekran.durum.set("Açık")
        with patch("gui.siparisler.hata_goster") as hata:
            self.ekran._durumu_guncelle()
        self.assertIn("Kapanmış", str(hata.call_args.args[0]))


class DigerEkranTestleri(EkranTestTabani):
    def test_ana_panel_sayilari_gosterir(self):
        self.siparis_ac()
        self.sayfa_ac("ana_panel", "AnaPanel")
        degerler = {ad: kart.deger_etiketi.cget("text") for ad, kart in self.ekran.kartlar.items()}
        self.assertEqual(degerler, {"Toplam masa": "2", "Dolu masa": "2",
                                    "Açık sipariş": "1", "Bugünkü satış": "0.00 TL"})

    def test_odeme_sirasinda_veritabani_hatasi_gosterilir(self):
        self.siparis_ac()
        self.sayfa_ac("odemeler", "OdemelerEkrani")
        self.ekran.masa.set(next(iter(self.ekran._siparisler)))
        with patch.object(self.vt, "odeme_yap", side_effect=sqlite3.OperationalError("kilitli")), \
                patch("gui.odemeler.hata_goster") as hata:
            self.ekran._odemeyi_onayla()
        hata.assert_called_once()

    def test_fiyat_sifir_sonsuz_veya_nan_olamaz(self):
        for fiyat in (0, 0.001, "nan", "inf"):
            with self.subTest(fiyat=fiyat), self.assertRaises(ValueError):
                MenuUrunu(1, "Test", fiyat)


if __name__ == "__main__":
    unittest.main()
