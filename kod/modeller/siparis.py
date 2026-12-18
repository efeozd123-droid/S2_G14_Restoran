from .dogrulama import pozitif_kimlige_cevir
from .siparis_detayi import SiparisDetayi
from .temel_kayit import TemelKayit


class Siparis(TemelKayit):
    DURUMLAR = ("Açık", "Hazırlanıyor", "Servis Edildi", "Ödendi", "İptal")

    def __init__(
        self,
        masa_id,
        detaylar=None,
        durum="Açık",
        notlar="",
        acilis_zamani=None,
        kapanis_zamani=None,
        siparis_id=None,
    ):
        super().__init__(siparis_id)
        self.masa_id = masa_id
        self.durum = durum
        self.notlar = notlar
        self.acilis_zamani = acilis_zamani
        self.kapanis_zamani = kapanis_zamani
        self.detaylar = list(detaylar) if detaylar else []

    @property
    def siparis_id(self):
        return self.kimlik

    @siparis_id.setter
    def siparis_id(self, deger):
        self.kimlik = deger

    @property
    def masa_id(self):
        return self._masa_id

    @masa_id.setter
    def masa_id(self, deger):
        self._masa_id = pozitif_kimlige_cevir(deger, "Masa kimliği")

    @property
    def durum(self):
        return self._durum

    @durum.setter
    def durum(self, deger):
        if deger not in self.DURUMLAR:
            raise ValueError("Sipariş durumu geçersiz.")
        self._durum = deger

    @property
    def notlar(self):
        return self._notlar

    @notlar.setter
    def notlar(self, deger):
        self._notlar = "" if deger is None else str(deger).strip()

    @property
    def detaylar(self):
        return self._detaylar

    @detaylar.setter
    def detaylar(self, deger):
        if deger is None:
            self._detaylar = []
            return
        temiz_liste = []
        for kalem in deger:
            if not isinstance(kalem, SiparisDetayi):
                raise ValueError("Sipariş detayları SiparisDetayi nesnesi olmalıdır.")
            temiz_liste.append(kalem)
        self._detaylar = temiz_liste

    def detay_ekle(self, detay):
        if not isinstance(detay, SiparisDetayi):
            raise ValueError("Eklenen kayıt SiparisDetayi olmalıdır.")
        for mevcut in self._detaylar:
            if mevcut.urun_id == detay.urun_id and mevcut.notlar == detay.notlar:
                mevcut.miktar += detay.miktar
                return
        self._detaylar.append(detay)

    def toplam_tutar(self):
        return round(sum(d.satir_toplami() for d in self._detaylar), 2)