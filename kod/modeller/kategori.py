

from .dogrulama import aktif_degerine_cevir
from .temel_kayit import TemelKayit


class Kategori(TemelKayit):
    def __init__(self, kategori_adi, aciklama="", aktif=True, kategori_id=None):
        super().__init__(kategori_id)
        self.kategori_id = self.kimlik
        self.kategori_adi = kategori_adi
        self.aciklama = (aciklama or "").strip()
        self.aktif = aktif

    @property
    def kategori_adi(self):
        return self._kategori_adi

    @kategori_adi.setter
    def kategori_adi(self, deger):
        ad = str(deger or "").strip()
        if not ad:
            raise ValueError("Kategori adı boş bırakılamaz.")
        self._kategori_adi = ad

    @property
    def aktif(self):
        return self._aktif

    @aktif.setter
    def aktif(self, deger):
        self._aktif = aktif_degerine_cevir(deger)

    def bilgileri_guncelle(self, kategori_adi, aciklama="", aktif=True):
        self.kategori_adi = kategori_adi
        self.aciklama = (aciklama or "").strip()
        self.aktif = aktif
