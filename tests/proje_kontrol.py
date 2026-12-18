"""GUI kaynaklarını ve veritabani.sql dosyasını doğrular."""

import sqlite3
import sys
from pathlib import Path


KOK = Path(__file__).resolve().parents[1]
KOD = KOK / "kod"
sys.path.insert(0, str(KOD))


def sql_kontrolu():
    sql = (KOD / "veritabani.sql").read_text(encoding="utf-8")
    baglanti = sqlite3.connect(":memory:")
    baglanti.executescript(sql)

    tablolar = [
        satir[0]
        for satir in baglanti.execute(
            "SELECT name FROM sqlite_master "
            "WHERE type = 'table' AND name NOT LIKE 'sqlite_%' ORDER BY name"
        )
    ]
    beklenen = [
        "kategoriler", "masalar", "menu_urunleri", "odemeler",
        "siparis_detaylari", "siparisler",
    ]
    assert tablolar == beklenen, tablolar
    assert list(baglanti.execute("PRAGMA foreign_key_check")) == []

    baglanti.executescript("""
        INSERT INTO kategoriler (kategori_adi) VALUES ('Ana yemekler');
        INSERT INTO menu_urunleri (kategori_id, urun_adi, fiyat) VALUES (1, 'Izgara köfte', 375);
        INSERT INTO masalar (masa_no, kapasite) VALUES (1, 4);
        INSERT INTO siparisler (masa_id) VALUES (1);
        INSERT INTO siparis_detaylari (siparis_id, urun_id, miktar, birim_fiyat) VALUES (1, 1, 2, 375);
    """)
    toplam = baglanti.execute(
        "SELECT SUM(miktar * birim_fiyat) FROM siparis_detaylari WHERE siparis_id = ?",
        (1,),
    ).fetchone()[0]
    assert toplam == 750.0, toplam

    try:
        baglanti.execute(
            "INSERT INTO menu_urunleri (kategori_id, urun_adi, fiyat) VALUES (?, ?, ?)",
            (999, "Geçersiz ürün", 10),
        )
    except sqlite3.IntegrityError:
        pass
    else:
        raise AssertionError("Foreign key kısıtı geçersiz kategori kaydını engellemedi")

    baglanti.close()
    return tablolar


def modul_kontrolu():
    from gui.ana_panel import AnaPanel
    from gui.ana_pencere import AnaPencere, MODULLER
    from gui.masalar import MasalarEkrani
    from gui.menu_yonetimi import MenuYonetimiEkrani
    from gui.odemeler import OdemelerEkrani
    from gui.siparisler import SiparislerEkrani

    assert AnaPanel and AnaPencere and MasalarEkrani
    assert MenuYonetimiEkrani and SiparislerEkrani and OdemelerEkrani
    assert [modul["anahtar"] for modul in MODULLER] == [
        "ana_panel", "masalar", "siparisler", "menu", "odemeler"
    ]
    return len(MODULLER)


if __name__ == "__main__":
    tablolar = sql_kontrolu()
    ekran_sayisi = modul_kontrolu()
    print(f"SQL kontrolü başarılı: {len(tablolar)} tablo, foreign key bütünlüğü sağlam.")
    print(f"GUI modül kontrolü başarılı: {ekran_sayisi} ekran içe aktarıldı.")
