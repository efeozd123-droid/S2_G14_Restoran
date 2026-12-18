"""Masa, sipariş ve ödeme modelleri ile veri tabanı akış testleri."""

import sys
import tempfile
import unittest
from pathlib import Path

KOK = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(KOK / "kod"))

from modeller import Kategori, Masa, MenuUrunu, Odeme, Siparis, SiparisDetayi
from modeller.veritabani import VeriTabani


class ModelDogrulamaTestleri(unittest.TestCase):
    def test_masa_dogrulamalari(self):
        self.assertEqual(Masa("7", "4", "Boş").kapasite, 4)
        for kapasite in (0, 21, "dört", 1.5, "4.5"):
            with self.subTest(kapasite=kapasite), self.assertRaises(ValueError):
                Masa(7, kapasite)
        with self.assertRaises(ValueError):
            Masa(7, 4, "Bilinmiyor")

    def test_siparis_detayi_toplami(self):
        detay = SiparisDetayi(3, 2, 125.5)
        self.assertEqual(detay.satir_toplami(), 251.0)
        for miktar in (0, -1, 1.5, "2.5"):
            with self.subTest(miktar=miktar), self.assertRaises(ValueError):
                SiparisDetayi(3, miktar, 125.5)

    def test_odeme_dogrulamalari(self):
        with self.assertRaises(ValueError):
            Odeme(1, "Çek", 100)
        with self.assertRaises(ValueError):
            Odeme(1, "Nakit", 0)


class RestoranAkisiTestleri(unittest.TestCase):
    def setUp(self):
        self.gecici = tempfile.TemporaryDirectory()
        self.vt = VeriTabani(Path(self.gecici.name) / "akış.db")
        # Testlerin kullandığı kayıtlar: 1 numaralı ürün, boş 1. masa ve dolu 2. masa.
        kategori_id = self.vt.kategori_ekle(Kategori("Çorbalar"))
        self.vt.menu_urunu_ekle(MenuUrunu(kategori_id, "Mercimek çorbası", 95))
        self.vt.masa_ekle(Masa(1, 4))
        self.vt.masa_ekle(Masa(2, 4, "Dolu"))

    def tearDown(self):
        self.vt.baglantiyi_kapat()
        self.gecici.cleanup()

    def test_masa_crud(self):
        masa_id = self.vt.masa_ekle(Masa(20, 4, "Boş", "Teras"))
        self.assertTrue(any(s[0] == masa_id for s in self.vt.masalari_getir()))
        self.vt.masa_guncelle(masa_id, Masa(20, 6, "Rezerve", "Bahçe"))
        satir = next(s for s in self.vt.masalari_getir() if s[0] == masa_id)
        self.assertEqual(satir[2:], (6, "Rezerve", "Bahçe"))
        self.vt.masa_sil(masa_id)
        self.assertFalse(any(s[0] == masa_id for s in self.vt.masalari_getir()))

    def test_siparis_ve_odeme_akisi(self):
        onceki_satis = self.vt.ana_panel_sayaclari()["gunluk_satis"]
        masa_id = self.vt.masa_ekle(Masa(21, 2))
        detay = SiparisDetayi(1, 2, 95)
        siparis_id = self.vt.siparis_olustur(Siparis(masa_id, detaylar=[detay]))
        masa = next(s for s in self.vt.masalari_getir() if s[0] == masa_id)
        self.assertEqual(masa[3], "Dolu")
        self.assertEqual(self.vt.siparis_toplami(siparis_id), 190)

        odeme_id = self.vt.odeme_yap(Odeme(siparis_id, "Nakit", 190))
        self.assertGreater(odeme_id, 0)
        self.assertEqual(self.vt.odeme_getir(siparis_id)[3], "Nakit")
        self.assertEqual(self.vt.ana_panel_sayaclari()["gunluk_satis"], onceki_satis + 190)
        masa = next(s for s in self.vt.masalari_getir() if s[0] == masa_id)
        self.assertEqual(masa[3], "Boş")
        with self.assertRaises(ValueError):
            self.vt.odeme_yap(Odeme(siparis_id, "Nakit", 190))

    def test_bos_siparis_reddedilir(self):
        with self.assertRaises(ValueError):
            self.vt.siparis_olustur(Siparis(1))

    def test_dolu_masaya_ikinci_siparis_acilamaz(self):
        ilk = Siparis(2, detaylar=[SiparisDetayi(1, 1, 95)])
        with self.assertRaisesRegex(ValueError, "zaten açık sipariş"):
            self.vt.siparis_olustur(ilk)

    def test_olmayan_masaya_siparis_acilamaz(self):
        siparis = Siparis(99999, detaylar=[SiparisDetayi(1, 1, 95)])
        with self.assertRaisesRegex(ValueError, "masa bulunamadı"):
            self.vt.siparis_olustur(siparis)

    def test_satis_disindaki_urun_siparise_eklenemez(self):
        masa_id = self.vt.masa_ekle(Masa(22, 2))
        self.vt.baglanti.execute("UPDATE menu_urunleri SET aktif = 0 WHERE urun_id = 1")
        self.vt.baglanti.commit()
        siparis = Siparis(masa_id, detaylar=[SiparisDetayi(1, 1, 95)])
        with self.assertRaisesRegex(ValueError, "satışta değil"):
            self.vt.siparis_olustur(siparis)
        masa = next(s for s in self.vt.masalari_getir() if s[0] == masa_id)
        self.assertEqual(masa[3], "Boş")

    def test_yanlis_odeme_tutari_reddedilir(self):
        masa_id = self.vt.masa_ekle(Masa(23, 2))
        siparis_id = self.vt.siparis_olustur(
            Siparis(masa_id, detaylar=[SiparisDetayi(1, 1, 95)])
        )
        with self.assertRaisesRegex(ValueError, "uyuşmuyor"):
            self.vt.odeme_yap(Odeme(siparis_id, "Nakit", 50))
        self.assertIsNone(self.vt.odeme_getir(siparis_id))

    def test_siparis_gecmisi_ve_durum_guncelleme(self):
        masa_id = self.vt.masa_ekle(Masa(24, 2))
        siparis_id = self.vt.siparis_olustur(
            Siparis(masa_id, detaylar=[SiparisDetayi(1, 1, 95)])
        )
        self.vt.siparis_durum_guncelle(siparis_id, "Hazırlanıyor")
        gecmis = next(s for s in self.vt.siparis_gecmisini_getir() if s[0] == siparis_id)
        self.assertEqual(gecmis[3], "Hazırlanıyor")
        self.assertEqual(gecmis[4], 95)

        self.vt.siparis_durum_guncelle(siparis_id, "İptal")
        masa = next(s for s in self.vt.masalari_getir() if s[0] == masa_id)
        self.assertEqual(masa[3], "Boş")
        with self.assertRaisesRegex(ValueError, "Kapanmış"):
            self.vt.siparis_durum_guncelle(siparis_id, "Açık")


if __name__ == "__main__":
    unittest.main()
