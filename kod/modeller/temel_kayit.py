
from .dogrulama import pozitif_kimlige_cevir


class TemelKayit:
    def __init__(self, kimlik=None):
        self.kimlik = kimlik

    @property
    def kimlik(self):
        return self._kimlik

    @kimlik.setter
    def kimlik(self, deger):
        self._kimlik = None if deger is None else pozitif_kimlige_cevir(deger, "Kayıt kimliği")
