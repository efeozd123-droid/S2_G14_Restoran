

from .dogrulama import aktif_degerine_cevir, pozitif_kimlige_cevir
from .temel_kayit import TemelKayit


class MenuUrunu(TemelKayit):
    def __init__(self, urun_adi, kategori, aciklama="", fiyat=0, aktif=True, urun_id=None):
        super().__init__(urun_id)
        self.urun_id = self.kimlik
        self.urun_adi = urun_adi
        self.kategori = kategori
        self.aciklama = (aciklama or "").strip()
        self.fiyat = fiyat
        self.aktif = aktif

    @property
    def urun_adi(self):
        return self._urun_adi

    @urun_adi.setter
    def urun_adi(self, deger):
        ad = str(deger or "").strip()
        if not ad:
            raise ValueError("Ürün adı boş bırakılamaz.")
        self._urun_adi = ad

    @property
    def kategori(self):
        return self._kategori

    @kategori.setter
    def kategori(self, deger):
        self._kategori = pozitif_kimlige_cevir(deger, "Kategori kimliği")

    @property
    def fiyat(self):
        return self._fiyat

    @fiyat.setter
    def fiyat(self, deger):
        try:
            fiyat = float(deger)
        except (TypeError, ValueError) as hata:
            raise ValueError("Fiyat sayısal bir değer olmalıdır.") from hata
        if fiyat <= 0:
            raise ValueError("Fiyat sıfırdan büyük olmalıdır.")
        self._fiyat = fiyat

    @property
    def aktif(self):
        return self._aktif

    @aktif.setter
    def aktif(self, deger):
        self._aktif = aktif_degerine_cevir(deger)

    def bilgileri_guncelle(self, urun_adi, kategori, aciklama, fiyat, aktif):
        self.urun_adi = urun_adi
        self.kategori = kategori
        self.aciklama = (aciklama or "").strip()
        self.fiyat = fiyat
        self.aktif = aktif

    def fiyat_guncelle(self, yeni_fiyat):
        self.fiyat = yeni_fiyat

    def aktiflik_guncelle(self, aktif):
        self.aktif = aktif
