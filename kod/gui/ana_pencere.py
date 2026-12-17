

import customtkinter as ctk

from gui.ana_panel import AnaPanel
from gui.masalar import MasalarEkrani
from gui.menu_yonetimi import MenuYonetimiEkrani
from gui.odemeler import OdemelerEkrani
from gui.siparisler import SiparislerEkrani
from gui.tema import RENKLER, temayi_uygula, yazi

MODULLER = [
    {"anahtar": "ana_panel", "baslik": "Ana Panel", "sinif": AnaPanel},
    {
        "anahtar": "masalar", "baslik": "Masalar", "sinif": MasalarEkrani,
        "aciklama": "Salondaki masalar ve anlık durumları.",
        "ozellikler": ["Masa listesi ve durumu (boş, dolu, rezerve)",
                       "Masa ekleme, düzenleme ve silme",
                       "Masaya sipariş açma"],
    },
    {
        "anahtar": "siparisler", "baslik": "Siparişler", "sinif": SiparislerEkrani,
        "aciklama": "Sipariş oluşturma, geçmiş ve hazırlık durumu.",
        "ozellikler": ["Açık ve kapanmış siparişlerin listesi",
                       "Siparişe menüden ürün ekleme ve çıkarma",
                       "Sipariş durumunu güncelleme; ödeme ekranında hesabı kapatma"],
    },
    {
        "anahtar": "menu", "baslik": "Menü", "sinif": MenuYonetimiEkrani,
        "aciklama": "Menüdeki yemek ve içecekler.",
        "ozellikler": ["Kategoriye göre ürün listesi",
                       "Ürün ekleme, fiyat güncelleme ve silme"],
    },
    {"anahtar": "odemeler", "baslik": "Hesap ve Ödeme", "sinif": OdemelerEkrani},
]


class AnaPencere(ctk.CTk):

    def __init__(self, vt=None, baglanti_hatasi=None):
        temayi_uygula()
        super().__init__(fg_color=RENKLER["arka_plan"])
        self.vt = vt
        self.baglanti_hatasi = baglanti_hatasi
        self.moduller = MODULLER
        self.aktif_sayfa = None
        self.menu_dugmeleri = {}

        self.title("S2_G14 Restoran")
        self.geometry("1200x740")
        self.minsize(1000, 640)
        self.protocol("WM_DELETE_WINDOW", self._pencereyi_kapat)

        self._yan_menu_olustur()
        self.icerik = ctk.CTkFrame(self, fg_color=RENKLER["arka_plan"], corner_radius=0)
        self.icerik.pack(side="left", fill="both", expand=True)

        self.sayfa_ac("ana_panel")

    def _yan_menu_olustur(self):
        menu = ctk.CTkFrame(self, width=220, fg_color=RENKLER["yan_menu"], corner_radius=0)
        menu.pack(side="left", fill="y")
        menu.pack_propagate(False)

        ctk.CTkLabel(menu, text="Restoran", font=yazi(22, True),
                     text_color=RENKLER["yan_menu_yazi"], anchor="w").pack(fill="x", padx=22,
                                                                           pady=(26, 0))
        ctk.CTkLabel(menu, text="Yönetim Sistemi", font=yazi(12),
                     text_color=RENKLER["yan_menu_soluk"], anchor="w").pack(fill="x", padx=22,
                                                                            pady=(0, 22))

        for modul in self.moduller:
            dugme = ctk.CTkButton(menu, text=modul["baslik"], anchor="w", height=40,
                                  corner_radius=8, font=yazi(14),
                                  fg_color="transparent", text_color=RENKLER["yan_menu_yazi"],
                                  hover_color=RENKLER["yan_menu_secili"],
                                  command=lambda a=modul["anahtar"]: self.sayfa_ac(a))
            dugme.pack(fill="x", padx=12, pady=2)
            self.menu_dugmeleri[modul["anahtar"]] = dugme

        durum = "Veri tabanı bağlı" if self.vt is not None else "Veri tabanı bağlı değil"
        renk = RENKLER["basari"] if self.vt is not None else RENKLER["uyari"]
        alt = ctk.CTkFrame(menu, fg_color="transparent")
        alt.pack(side="bottom", fill="x", padx=22, pady=18)
        ctk.CTkFrame(alt, width=8, height=8, corner_radius=4,
                     fg_color=renk).pack(side="left", padx=(0, 8))
        ctk.CTkLabel(alt, text=durum, font=yazi(11), text_color=RENKLER["yan_menu_soluk"],
                     anchor="w").pack(side="left")

    def sayfa_ac(self, anahtar):
        """Menüden seçilen ekranı açar. Ekran her açılışta yeniden kurulur, veriler tazelenir."""
        modul = next((m for m in self.moduller if m["anahtar"] == anahtar), None)
        if modul is None:
            raise ValueError(f"Bilinmeyen ekran anahtarı: {anahtar}")

        if self.aktif_sayfa is not None:
            self.aktif_sayfa.destroy()

        self.aktif_sayfa = modul["sinif"](self.icerik, self)
        self.aktif_sayfa.pack(fill="both", expand=True)

        for a, dugme in self.menu_dugmeleri.items():
            secili = a == anahtar
            dugme.configure(
                fg_color=RENKLER["vurgu"] if secili else "transparent",
                hover_color=RENKLER["vurgu_koyu"] if secili else RENKLER["yan_menu_secili"],
                font=yazi(14, secili),
            )

    def _pencereyi_kapat(self):
        """Varsa veri tabanı bağlantısını kapatıp uygulamadan çıkar."""
        if self.vt is not None:
            self.vt.baglantiyi_kapat()
        self.destroy()
