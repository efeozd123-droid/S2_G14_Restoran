
from .dogrulama import pozitif_kimlige_cevir
from .temel_kayit import TemelKayit


class Odeme(TemelKayit):
    YONTEMLER = ("Nakit", "Kredi Kartı", "Banka Kartı")

    def __init__(self, siparis_id, odeme_yontemi, tutar, odeme_id=None):
        super().__init__(odeme_id)
        self.siparis_id = pozitif_kimlige_cevir(siparis_id, "Sipariş kimliği")
        if odeme_yontemi not in self.YONTEMLER:
            raise ValueError("Ödeme yöntemi geçersiz.")
        self.odeme_yontemi = odeme_yontemi
        try:
            self.tutar = float(tutar)
        except (TypeError, ValueError) as hata:
            raise ValueError("Ödeme tutarı sayısal olmalıdır.") from hata
        if self.tutar <= 0:
            raise ValueError("Ödeme tutarı sıfırdan büyük olmalıdır.")
