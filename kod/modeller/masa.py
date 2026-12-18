from .dogrulama import pozitif_kimlige_cevir, pozitif_tam_sayiya_cevir
from .temel_kayit import TemelKayit


class Masa(TemelKayit):
    DURUMLAR = ("Boş", "Dolu", "Rezerve")

    def __init__(self, masa_no, kapasite, durum="Boş", konum="", masa_id=None):
        super().__init__(masa_id)
        self.masa_no = masa_no
        self.kapasite = kapasite
        self.durum = durum
        self.konum = konum

    @property
    def masa_id(self):
        return self.kimlik

    @masa_id.setter
    def masa_id(self, deger):
        self.kimlik = deger

    @property
    def masa_no(self):
        return self._masa_no

    @masa_no.setter
    def masa_no(self, deger):
        self._masa_no = pozitif_kimlige_cevir(deger, "Masa numarası")

    @property
    def kapasite(self):
        return self._kapasite

    @kapasite.setter
    def kapasite(self, deger):
        kapasite = pozitif_tam_sayiya_cevir(deger, "Kapasite")
        if not 1 <= kapasite <= 20:
            raise ValueError("Kapasite 1 ile 20 arasında olmalıdır.")
        self._kapasite = kapasite

    @property
    def durum(self):
        return self._durum

    @durum.setter
    def durum(self, deger):
        if deger not in self.DURUMLAR:
            raise ValueError("Masa durumu geçersiz.")
        self._durum = deger

    @property
    def konum(self):
        return self._konum

    @konum.setter
    def konum(self, deger):
        self._konum = (deger or "").strip()

    @classmethod
    def from_row(cls, satir):
        return cls(
            masa_id=satir[0],
            masa_no=satir[1],
            kapasite=satir[2],
            durum=satir[3],
            konum=satir[4] or "",
        )

    def to_params(self):
        return (self.masa_no, self.kapasite, self.durum, self.konum or None)