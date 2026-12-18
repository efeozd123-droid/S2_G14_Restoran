"""Uygulamayı başlatır."""

from gui.ana_pencere import AnaPencere


def veritabani_sinifini_bul():
    """VeriTabani sınıfını önce kod/modeller/veritabani.py, sonra kod/veritabani.py içinde arar."""
    for modul_adi in ("modeller.veritabani", "veritabani"):
        try:
            modul = __import__(modul_adi, fromlist=["VeriTabani"])
            return modul.VeriTabani, None
        except ModuleNotFoundError as hata:
            if hata.name in (modul_adi, modul_adi.split(".")[0]):
                continue              # bu konumda dosya yok, sıradakine bak
            return None, hata         # dosya var ama içindeki bir import eksik
        except Exception as hata:  # dosya var ama yüklenirken hata verdi
            return None, hata
    return None, None


def veritabanina_baglan():
    """(vt, hata) döner. Bağlantı kurulamazsa vt None olur, arayüz yine açılır."""
    sinif, hata = veritabani_sinifini_bul()
    if sinif is None:
        return None, hata
    try:
        return sinif(), None
    except Exception as hata:
        return None, hata


def main():
    vt, hata = veritabanina_baglan()
    pencere = AnaPencere(vt, hata)
    pencere.mainloop()


if __name__ == "__main__":
    main()
