"""Uygulamayı başlatır."""

import sqlite3

from gui.ana_pencere import AnaPencere


def veritabanina_baglan():
    """(vt, hata_metni) döner. Bağlantı yoksa vt None olur."""
    try:
        from veritabani import VeriTabani
    except ImportError:
        return None, None
    try:
        return VeriTabani(), None
    except (OSError, sqlite3.Error, TypeError, ValueError) as hata:
        return None, hata


def main():
    vt, hata = veritabanina_baglan()
    pencere = AnaPencere(vt, hata)
    pencere.mainloop()


if __name__ == "__main__":
    main()
