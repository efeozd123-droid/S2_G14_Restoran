

from .dogrulama import pozitif_kimlige_cevir, pozitif_tam_sayiya_cevir
from .temel_kayit import TemelKayit


class SiparisDetayi(TemelKayit):
    def __init__(self, urun_id, miktar, birim_fiyat, notlar="", siparis_id=None, detay_id=None):
        super().__init__(detay_id)
        self.siparis_id = None if siparis_id is None else pozitif_kimlige_cevir(siparis_id, "Sipariş kimliği")
        self.urun_id = pozitif_kimlige_cevir(urun_id, "Ürün kimliği")
        self.miktar = pozitif_tam_sayiya_cevir(miktar, "Miktar")
        try:
            self.birim_fiyat = float(birim_fiyat)
        except (TypeError, ValueError) as hata:
            raise ValueError("Birim fiyat sayısal olmalıdır.") from hata
        if self.miktar <= 0 or self.birim_fiyat <= 0:
            raise ValueError("Miktar ve birim fiyat sıfırdan büyük olmalıdır.")
        self.notlar = (notlar or "").strip()

    def satir_toplami(self):
        return self.miktar * self.birim_fiyat
