"""GUI sözleşmelerini pencere açmadan ve SQL başlangıç davranışını test eder."""

import sqlite3
import sys
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch


KOK = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(KOK / "kod"))

from gui.ana_pencere import AnaPencere
from gui.bilesenler import FormPaneli
from gui.menu_yonetimi import MenuYonetimiEkrani
from gui.masalar import MasalarEkrani
from gui.siparisler import SiparislerEkrani
from modeller import Masa, Odeme


class SahteGirdi:
    def __init__(self, deger):
        self.deger = deger

    def get(self):
        return self.deger


class SahteDugme:
    def __init__(self):
        self.ayarlar = None

    def configure(self, **ayarlar):
        self.ayarlar = ayarlar


class SahteSayfa:
    def __init__(self, master, uygulama):
        self.master = master
        self.uygulama = uygulama
        self.paketlendi = False
        self.silindi = False

    def pack(self, **_ayarlar):
        self.paketlendi = True

    def destroy(self):
        self.silindi = True


class GuiSozlesmeTestleri(unittest.TestCase):
    def test_form_bosluklari_temizler_ve_bos_alani_none_yapar(self):
        form = SimpleNamespace(girdiler={
            "urun_adi": SahteGirdi("  Çorba  "),
            "aciklama": SahteGirdi("   "),
        })
        self.assertEqual(
            FormPaneli.degerler(form),
            {"urun_adi": "Çorba", "aciklama": None},
        )

    def test_sayfa_gecisi_eski_sayfayi_kapatir_ve_secimi_gunceller(self):
        eski = SahteSayfa(None, None)
        dugmeler = {"ana_panel": SahteDugme(), "menu": SahteDugme()}
        uygulama = SimpleNamespace(
            moduller=[
                {"anahtar": "ana_panel", "sinif": SahteSayfa},
                {"anahtar": "menu", "sinif": SahteSayfa},
            ],
            aktif_sayfa=eski,
            icerik=object(),
            menu_dugmeleri=dugmeler,
        )
        uygulama._sayfayi_kur = lambda modul: AnaPencere._sayfayi_kur(uygulama, modul)

        with patch("gui.ana_pencere.yazi", side_effect=lambda boyut, kalin=False: (boyut, kalin)):
            AnaPencere.sayfa_ac(uygulama, "menu")

        self.assertTrue(eski.silindi)
        self.assertTrue(uygulama.aktif_sayfa.paketlendi)
        self.assertEqual(dugmeler["menu"].ayarlar["fg_color"], "#C8553D")
        self.assertEqual(dugmeler["ana_panel"].ayarlar["fg_color"], "transparent")

    def test_bilinmeyen_sayfa_acik_hata_verir(self):
        uygulama = SimpleNamespace(moduller=[])
        with self.assertRaisesRegex(ValueError, "Bilinmeyen ekran"):
            AnaPencere.sayfa_ac(uygulama, "olmayan")

    def test_pencere_kapanirken_veritabani_kapanir(self):
        durum = {"vt": False, "pencere": False}
        vt = SimpleNamespace(baglantiyi_kapat=lambda: durum.__setitem__("vt", True))
        uygulama = SimpleNamespace(
            vt=vt,
            destroy=lambda: durum.__setitem__("pencere", True),
        )
        AnaPencere._pencereyi_kapat(uygulama)
        self.assertEqual(durum, {"vt": True, "pencere": True})


class SahteMenuVeriTabani:
    def __init__(self):
        self.eklenen = None
        self.guncellenen = None
        self.silinen = None

    def menu_urunlerini_getir(self):
        return [(1, "Ayran", 3, "İçecekler", "Yayık ayranı", 55.0, 1)]

    def menu_urunu_ekle(self, urun):
        self.eklenen = urun

    def menu_urunu_guncelle(self, kimlik, urun):
        self.guncellenen = (kimlik, urun)

    def menu_urunu_sil(self, kimlik):
        self.silinen = kimlik


class MenuAkisiTestleri(unittest.TestCase):
    def setUp(self):
        self.vt = SahteMenuVeriTabani()
        self.ekran = SimpleNamespace(
            vt=self.vt,
            _kategori_idleri={"İçecekler": 3},
        )
        self.ekran._urun_olustur = lambda degerler: MenuYonetimiEkrani._urun_olustur(
            self.ekran, degerler
        )
        self.degerler = {
            "urun_adi": "Limonata",
            "kategori": "İçecekler",
            "fiyat": "80",
            "durum": "Satışta",
        }

    def test_menu_listeleme_donusumu(self):
        self.assertEqual(
            MenuYonetimiEkrani.kayitlari_getir(self.ekran),
            [(1, "Ayran", "İçecekler", 55.0, "Satışta", "Yayık ayranı")],
        )

    def test_menu_ekle_guncelle_sil_baglantilari(self):
        MenuYonetimiEkrani.kayit_ekle(self.ekran, self.degerler)
        self.assertEqual(self.vt.eklenen.urun_adi, "Limonata")
        self.assertEqual(self.vt.eklenen.kategori, 3)

        MenuYonetimiEkrani.kayit_guncelle(self.ekran, "7", self.degerler)
        self.assertEqual(self.vt.guncellenen[0], "7")
        self.assertEqual(self.vt.guncellenen[1].fiyat, 80.0)

        MenuYonetimiEkrani.kayit_sil(self.ekran, "7")
        self.assertEqual(self.vt.silinen, "7")

    def test_gecersiz_kategori_reddedilir(self):
        self.degerler["kategori"] = "Olmayan"
        with self.assertRaisesRegex(ValueError, "Geçerli bir kategori seçin"):
            self.ekran._urun_olustur(self.degerler)


class MasaVeSiparisGuiTestleri(unittest.TestCase):
    def test_masa_gui_baglanti_metotlari(self):
        durum = {}
        vt = SimpleNamespace(
            masalari_getir=lambda: [(1, 1, 2, "Boş", "Salon")],
            masa_ekle=lambda masa: durum.__setitem__("ekle", masa),
            masa_guncelle=lambda kimlik, masa: durum.__setitem__("guncelle", (kimlik, masa)),
            masa_sil=lambda kimlik: durum.__setitem__("sil", kimlik),
        )
        ekran = SimpleNamespace(
            vt=vt,
            _masa_olustur=lambda degerler: MasalarEkrani._masa_olustur(degerler),
        )
        degerler = {"masa_no": "9", "kapasite": "4", "durum": "Boş", "konum": "Teras"}
        self.assertEqual(MasalarEkrani.kayitlari_getir(ekran)[0][1], 1)
        MasalarEkrani.kayit_ekle(ekran, degerler)
        MasalarEkrani.kayit_guncelle(ekran, "3", degerler)
        MasalarEkrani.kayit_sil(ekran, "3")
        self.assertIsInstance(durum["ekle"], Masa)
        self.assertEqual(durum["guncelle"][0], "3")
        self.assertEqual(durum["sil"], "3")

    def test_ayni_urun_sepette_miktar_olarak_birlesir(self):
        ekran = SimpleNamespace(
            urun_tablosu=SimpleNamespace(secili=lambda: ("1", "Ayran", "55.00 TL")),
            miktar=SahteGirdi("2"),
            _urunler=[(1, "Ayran", 55.0, "İçecekler")],
            _sepet=[],
            _sepeti_goster=lambda: None,
        )
        SiparislerEkrani._urunu_ekle(ekran)
        SiparislerEkrani._urunu_ekle(ekran)
        self.assertEqual(len(ekran._sepet), 1)
        self.assertEqual(ekran._sepet[0].miktar, 4)


class SqlBaslangicTestleri(unittest.TestCase):
    def test_silinen_urun_sonraki_acilista_geri_gelmez(self):
        sql = (KOK / "kod" / "veritabani.sql").read_text(encoding="utf-8")
        baglanti = sqlite3.connect(":memory:")
        baglanti.executescript(sql)
        baglanti.execute("INSERT INTO kategoriler (kategori_adi) VALUES ('Çorbalar')")
        baglanti.executemany(
            "INSERT INTO menu_urunleri (kategori_id, urun_adi, fiyat) VALUES (1, ?, 95)",
            [("Mercimek",), ("Ezogelin",)],
        )
        baglanti.execute("DELETE FROM menu_urunleri WHERE urun_id = ?", (2,))
        baglanti.commit()

        baglanti.executescript(sql)

        sonuc = baglanti.execute(
            "SELECT urun_id FROM menu_urunleri WHERE urun_id = ?", (2,)
        ).fetchone()
        self.assertIsNone(sonuc)
        self.assertEqual(
            baglanti.execute("SELECT COUNT(*) FROM menu_urunleri").fetchone()[0], 1
        )
        baglanti.close()

    def test_odeme_ekrani_degerleri_sql_kisitlariyla_uyumlu(self):
        sql = (KOK / "kod" / "veritabani.sql").read_text(encoding="utf-8")
        for yontem in ("Nakit", "Kredi Kartı", "Banka Kartı"):
            self.assertIn(yontem, Odeme.YONTEMLER)
            self.assertIn(yontem, sql)


if __name__ == "__main__":
    unittest.main()
