"""Masalar ekranı: salondaki masaların listesi ve ekle / güncelle / sil işlemleri.

Görünüm ve davranış KayitEkrani şablonundan gelir. Bu dosya yalnızca back end'i çağırır:
  - Masa sınıfı: formdan gelen değerleri doğrular ve sayıya çevirir
  - VeriTabani: masalari_getir, masa_ekle, masa_guncelle, masa_sil
Doğrulama ve SQL bu dosyada yoktur; hatalı girişte Masa'nın ValueError mesajı gösterilir.
"""

from gui.kayit_ekrani import KayitEkrani
from gui.tema import RENKLER

try:
    from modeller import Masa
    DURUMLAR = list(Masa.DURUMLAR)
except Exception:  # back end yüklenemezse ekran "bekleniyor" kartını gösterir
    Masa = None
    DURUMLAR = []


class MasalarEkrani(KayitEkrani):
    baslik = "Masalar"
    aciklama = "Salondaki masalar ve anlık durumları."
    form_basligi = "Masa Bilgisi"
    bekleme_mesaji = "Masa sınıfı yüklenemedi; kod/modeller klasörünü kontrol edin."

    # masalari_getir() satırları: (masa_id, masa_no, kapasite, durum, konum)
    SUTUNLAR = [
        ("masa_id", "Kayıt", 60),
        ("masa_no", "Masa No", 90),
        ("kapasite", "Kapasite", 90),
        ("durum", "Durum", 110),
        ("konum", "Konum", 200),
    ]
    ALANLAR = [
        ("masa_no", "Masa numarası"),
        ("kapasite", "Kapasite (1-20)"),
        ("durum", "Durum", DURUMLAR),
        ("konum", "Konum (ör. Bahçe, Salon)"),
    ]
    durum_sutunu = "durum"
    DURUM_RENKLERI = {"Boş": RENKLER["basari"], "Dolu": RENKLER["tehlike"],
                      "Rezerve": RENKLER["uyari"]}

    # ------------------------------------------------ back end bağlantısı

    @staticmethod
    def _masa_olustur(degerler, masa_id=None):
        """Form değerlerinden Masa nesnesi kurar; geçersizse Masa ValueError verir."""
        return Masa(degerler["masa_no"], degerler["kapasite"],
                    degerler["durum"] or DURUMLAR[0], degerler["konum"] or "", masa_id)

    def kayitlari_getir(self):
        if Masa is None:
            raise NotImplementedError
        return self.vt.masalari_getir()

    def kayit_ekle(self, degerler):
        masa = self._masa_olustur(degerler)
        self.vt.masa_ekle(masa.masa_no, masa.kapasite, masa.durum, masa.konum)

    def kayit_guncelle(self, kimlik, degerler):
        masa = self._masa_olustur(degerler, int(kimlik))
        self.vt.masa_guncelle(int(kimlik), masa.masa_no, masa.kapasite, masa.durum, masa.konum)

    def kayit_sil(self, kimlik):
        self.vt.masa_sil(int(kimlik))
