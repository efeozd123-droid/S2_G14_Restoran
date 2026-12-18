"""Masalar ekranı: salondaki masaların listesi ve ekle / güncelle / sil işlemleri.

Görünüm ve davranış KayitEkrani şablonundan gelir; burada yalnızca Masa sınıfına ait
sütunlar, form alanları ve VeriTabani bağlantıları bulunur.
"""

from gui.kayit_ekrani import KayitEkrani
from gui.tema import RENKLER
from modeller import Masa


class MasalarEkrani(KayitEkrani):
    baslik = "Masalar"
    aciklama = "Salondaki masalar ve anlık durumları."
    form_basligi = "Masa Bilgisi"

    SUTUNLAR = [
        ("masa_id", "Kimlik", 80),
        ("masa_no", "Masa no", 100),
        ("kapasite", "Kapasite", 100),
        ("durum", "Durum", 120),
        ("konum", "Konum", 180),
    ]
    ALANLAR = [
        ("masa_no", "Masa no"),
        ("kapasite", "Kapasite (1-20)"),
        ("durum", "Durum", Masa.DURUMLAR),
        ("konum", "Konum"),
    ]
    durum_sutunu = "durum"
    DURUM_RENKLERI = {
        "Boş": RENKLER["basari"],
        "Dolu": RENKLER["tehlike"],
        "Rezerve": RENKLER["uyari"],
    }

    @staticmethod
    def _masa_olustur(degerler):
        """Form değerlerinden Masa üretir; geçersiz değerde ValueError verir."""
        return Masa(
            masa_no=degerler["masa_no"],
            kapasite=degerler["kapasite"],
            durum=degerler["durum"] or "Boş",
            konum=degerler["konum"],
        )

    def kayitlari_getir(self):
        return self.vt.masalari_getir()

    def kayit_ekle(self, degerler):
        self.vt.masa_ekle(self._masa_olustur(degerler))

    def kayit_guncelle(self, kimlik, degerler):
        self.vt.masa_guncelle(kimlik, self._masa_olustur(degerler))

    def kayit_sil(self, kimlik):
        self.vt.masa_sil(kimlik)
