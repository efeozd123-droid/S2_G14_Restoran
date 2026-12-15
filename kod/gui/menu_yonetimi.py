

import sqlite3

from gui.bilesenler import hata_goster
from gui.kayit_ekrani import KayitEkrani
from gui.tema import RENKLER
from modeller import MenuUrunu


class MenuYonetimiEkrani(KayitEkrani):
    baslik = "Menü Yönetimi"
    aciklama = "Kategoriler, ürünler, fiyatlar ve satış durumları."
    form_basligi = "Ürün Bilgisi"

    SUTUNLAR = [
        ("id", "No", 60), ("urun_adi", "Ürün", 190),
        ("kategori", "Kategori", 140), ("fiyat", "Fiyat", 100),
        ("durum", "Durum", 120),
    ]
    ALANLAR = [
        ("urun_adi", "Ürün adı"), ("kategori", "Kategori"),
        ("fiyat", "Fiyat (TL)"),
        ("durum", "Satış durumu", ["Satışta", "Satış dışı"]),
    ]
    durum_sutunu = "durum"
    DURUM_RENKLERI = {
        "Satışta": RENKLER["basari"],
        "Satış dışı": RENKLER["soluk_yazi"],
    }

    def icerigi_olustur(self):
        self._kategori_idleri = {}
        if self.vt is not None:
            try:
                kategoriler = self.vt.kategorileri_getir()
            except (AttributeError, TypeError, sqlite3.Error) as hata:
                hata_goster(f"Kategoriler yüklenemedi:\n{hata}")
                kategoriler = []
            self._kategori_idleri = {
                satir[1]: satir[0] for satir in kategoriler if satir[3]
            }
            self.ALANLAR = [
                ("urun_adi", "Ürün adı"),
                ("kategori", "Kategori", list(self._kategori_idleri) or ["Kategori yok"]),
                ("fiyat", "Fiyat (TL)"),
                ("durum", "Satış durumu", ["Satışta", "Satış dışı"]),
            ]
        super().icerigi_olustur()

    def kayitlari_getir(self):
        return [(i, ad, kategori, fiyat, "Satışta" if aktif else "Satış dışı")
                for i, ad, kategori, fiyat, aktif in self.vt.menu_urunlerini_getir()]

    def kayit_ekle(self, degerler):
        self.vt.menu_urunu_ekle(self._urun_olustur(degerler))

    def kayit_guncelle(self, kimlik, degerler):
        self.vt.menu_urunu_guncelle(kimlik, self._urun_olustur(degerler))

    def kayit_sil(self, kimlik):
        self.vt.menu_urunu_sil(kimlik)

    def _urun_olustur(self, degerler):
        kategori = degerler.get("kategori")
        if kategori not in self._kategori_idleri:
            raise ValueError("Geçerli bir kategori seçin.")
        return MenuUrunu(degerler.get("urun_adi"), self._kategori_idleri[kategori], "",
                         degerler.get("fiyat"), degerler.get("durum") == "Satışta")
