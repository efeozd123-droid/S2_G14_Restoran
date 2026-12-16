

from .dogrulama import pozitif_kimlige_cevir, pozitif_tam_sayiya_cevir
from .temel_kayit import TemelKayit


class Masa(TemelKayit):
    DURUMLAR = ("Boş", "Dolu", "Rezerve")

    def __init__(self, masa_no, kapasite, durum="Boş", konum="", masa_id=None):
        super().__init__(masa_id)
        self.masa_no = pozitif_kimlige_cevir(masa_no, "Masa numarası")
        self.kapasite = pozitif_tam_sayiya_cevir(kapasite, "Kapasite")
        if not 1 <= self.kapasite <= 20:
            raise ValueError("Kapasite 1 ile 20 arasında olmalıdır.")
        if durum not in self.DURUMLAR:
            raise ValueError("Masa durumu geçersiz.")
        self.durum = durum
        self.konum = (konum or "").strip()
