from .dogrulama import aktif_degerine_cevir, pozitif_kimlige_cevir
from .temel_kayit import TemelKayit


class Kategori(TemelKayit):
    def __init__(self, kategori_adi, aciklama="", aktif=True, kategori_id=None, id=None):
        kayit_id = kategori_id if kategori_id is not None else id
        super().__init__(kayit_id)
        self.kategori_adi = kategori_adi
        self.aciklama = aciklama
        self.aktif = aktif

    @property
    def kategori_id(self):
        return self.kimlik

    @kategori_id.setter
    def kategori_id(self, deger):
        self.kimlik = deger

    @property
    def kategori_adi(self):
        return self._kategori_adi

    @kategori_adi.setter
    def kategori_adi(self, deger):
        temiz = "" if deger is None else str(deger).strip()
        if not temiz:
            raise ValueError("Kategori adı boş olamaz.")
        self._kategori_adi = temiz

    @property
    def aciklama(self):
        return self._aciklama

    @aciklama.setter
    def aciklama(self, deger):
        self._aciklama = "" if deger is None else str(deger).strip()

    @property
    def aktif(self):
        return self._aktif

    @aktif.setter
    def aktif(self, deger):
        self._aktif = aktif_degerine_cevir(deger)