"""Uygulama açıldığında görünen özet ekranı."""

import sqlite3

import customtkinter as ctk

from gui.bilesenler import BilgiKarti, hata_goster, ikincil_dugme
from gui.sayfa import Sayfa
from gui.tema import RENKLER, yazi


class AnaPanel(Sayfa):
    baslik = "Ana Panel"
    aciklama = "Restoranın bugünkü durumu ve modüllere hızlı erişim."

    def icerigi_olustur(self):
        kartlar = ctk.CTkFrame(self.govde, fg_color="transparent")
        kartlar.pack(fill="x")
        sayilar = self._sayilari_getir()
        bilgiler = [
            ("Toplam masa", sayilar.get("toplam_masa", "—"), "Salonda kayıtlı masalar",
             RENKLER["basari"]),
            ("Dolu masa", sayilar.get("dolu_masa", "—"), "Şu an servis verilen masalar",
             RENKLER["vurgu"]),
            ("Açık sipariş", sayilar.get("acik_siparis", "—"), "Henüz ödenmemiş siparişler",
             RENKLER["uyari"]),
            ("Bugünkü satış",
             f"{sayilar['gunluk_satis']:.2f} TL" if sayilar else "—",
             "Bugün alınan ödemeler", RENKLER["tehlike"]),
        ]
        self.kartlar = {}
        for sutun, (baslik, deger, aciklama, renk) in enumerate(bilgiler):
            kart = BilgiKarti(kartlar, baslik, deger, aciklama, renk)
            kart.grid(row=0, column=sutun, sticky="nsew", padx=(0 if sutun == 0 else 12, 0))
            kartlar.grid_columnconfigure(sutun, weight=1, uniform="kart")
            self.kartlar[baslik] = kart

        ctk.CTkLabel(self.govde, text="Hızlı erişim", font=yazi(15, True),
                     text_color=RENKLER["yazi"], anchor="w").pack(fill="x", pady=(28, 8))
        dugmeler = ctk.CTkFrame(self.govde, fg_color="transparent")
        dugmeler.pack(fill="x")
        for sira, modul in enumerate(self.uygulama.moduller):
            if modul["anahtar"] == "ana_panel":
                continue
            dugme = ikincil_dugme(dugmeler, modul["baslik"],
                                  lambda a=modul["anahtar"]: self.uygulama.sayfa_ac(a))
            dugme.grid(row=0, column=sira, sticky="ew", padx=(0, 10))
            dugmeler.grid_columnconfigure(sira, weight=1, uniform="dugme")

    def _sayilari_getir(self):
        """Kart sayılarını döner; bağlantı yoksa veya okunamazsa boş sözlük döner."""
        if self.vt is None:
            return {}
        try:
            return self.vt.ana_panel_sayaclari()
        except sqlite3.Error as hata:
            hata_goster(f"Ana panel sayıları yüklenemedi:\n{hata}")
            return {}
