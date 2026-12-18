import math

from .dogrulama import aktif_degerine_cevir, pozitif_kimlige_cevir
from .temel_kayit import TemelKayit


class MenuUrunu(TemelKayit):
    def __init__(
        self,
        kategori_id=None,
        urun_adi="",
        fiyat=0.0,
        aciklama="",
        aktif=True,
        urun_id=None,
        kategori=None,
    ):
        super().__init__(urun_id)
        secilen_kategori = kategori if kategori is not None else kategori_id
        self.kategori = secilen_kategori
        self.urun_adi = urun_adi
        self.aciklama = aciklama
        self.fiyat = fiyat
        self.aktif = aktif

    @property
    def urun_id(self):
        return self.kimlik

    @urun_id.setter
    def urun_id(self, deger):
        self.kimlik = deger

    @property
    def kategori(self):
        return self._kategori

    @kategori.setter
    def kategori(self, deger):
        if isinstance(deger, TemelKayit):
            if deger.kimlik is None:
                raise ValueError("Kategori kimliği tanımlı olmalıdır.")
            self._kategori = pozitif_kimlige_cevir(deger.kimlik, "Kategori kimliği")
        else:
            self._kategori = pozitif_kimlige_cevir(deger, "Kategori kimliği")

    @property
    def kategori_id(self):
        return self._kategori

    @kategori_id.setter
    def kategori_id(self, deger):
        self.kategori = deger

    @property
    def urun_adi(self):
        return self._urun_adi

    @urun_adi.setter
    def urun_adi(self, deger):
        temiz = "" if deger is None else str(deger).strip()
        if not temiz:
            raise ValueError("Ürün adı boş olamaz.")
        self._urun_adi = temiz

    @property
    def aciklama(self):
        return self._aciklama

    @aciklama.setter
    def aciklama(self, deger):
        self._aciklama = "" if deger is None else str(deger).strip()

    @property
    def fiyat(self):
        return self._fiyat

    @fiyat.setter
    def fiyat(self, deger):
        if isinstance(deger, bool):
            raise ValueError("Fiyat sayısal olmalıdır.")
        try:
            tutar = float(deger)
        except (TypeError, ValueError) as hata:
            raise ValueError("Fiyat sayısal olmalıdır.") from hata
        if not math.isfinite(tutar):
            raise ValueError("Fiyat sayısal olmalıdır.")
        tutar = round(tutar, 2)
        if tutar <= 0:
            raise ValueError("Fiyat sıfırdan büyük olmalıdır.")
        self._fiyat = tutar

    @property
    def aktif(self):
        return self._aktif

    @aktif.setter
    def aktif(self, deger):
        self._aktif = aktif_degerine_cevir(deger)