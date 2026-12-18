

import sqlite3

import customtkinter as ctk

from gui.bilesenler import Tablo, ana_dugme, bilgi_goster, hata_goster
from gui.sayfa import Sayfa
from gui.tema import RENKLER, yazi
from modeller import Odeme


class OdemelerEkrani(Sayfa):
    baslik = "Hesap ve Ödeme"
    aciklama = "Açık hesabı inceleyin ve ödeme yöntemini seçin."

    def icerigi_olustur(self):
        self._siparisler = {}
        kart = ctk.CTkFrame(
            self.govde, fg_color=RENKLER["kart"], corner_radius=12,
            border_width=1, border_color=RENKLER["kenar"],
        )
        kart.pack(fill="both", expand=True)
        ust = ctk.CTkFrame(kart, fg_color="transparent")
        ust.pack(fill="x", padx=20, pady=(18, 12))
        ctk.CTkLabel(
            ust, text="Kapatılacak hesap", font=yazi(16, True),
            text_color=RENKLER["yazi"],
        ).pack(side="left")
        self.masa = ctk.CTkComboBox(
            ust, values=["Açık hesap seçin"], state="readonly",
            width=230, command=self._hesabi_goster,
        )
        self.masa.set("Açık hesap seçin")
        self.masa.pack(side="right")
        self.detaylar = Tablo(kart, [
            ("urun", "Ürün", 250), ("miktar", "Adet", 90),
            ("birim", "Birim fiyat", 120), ("toplam", "Tutar", 120),
        ], yukseklik=12)
        self.detaylar.pack(fill="both", expand=True, padx=20)
        alt = ctk.CTkFrame(kart, fg_color="transparent")
        alt.pack(fill="x", padx=20, pady=18)
        yontem = ctk.CTkFrame(alt, fg_color="transparent")
        yontem.pack(side="left")
        ctk.CTkLabel(
            yontem, text="Ödeme yöntemi", font=yazi(12),
            text_color=RENKLER["soluk_yazi"],
        ).pack(fill="x")
        self.odeme_yontemi = ctk.CTkComboBox(
            yontem, values=list(Odeme.YONTEMLER), state="readonly", width=190,
        )
        self.odeme_yontemi.set("Nakit")
        self.odeme_yontemi.pack()
        onay = ctk.CTkFrame(alt, fg_color="transparent")
        onay.pack(side="right")
        self.toplam = ctk.CTkLabel(
            onay, text="Toplam: 0.00 TL", font=yazi(22, True),
            text_color=RENKLER["yazi"],
        )
        self.toplam.pack(anchor="e", pady=(0, 8))
        ana_dugme(onay, "Ödemeyi onayla", self._odemeyi_onayla, width=190).pack(anchor="e")
        if self.vt is not None:
            self._hesaplari_yukle()

    def _hesaplari_yukle(self):
        try:
            satirlar = self.vt.odenecek_siparisleri_getir()
            self._siparisler = {
                f"Masa {masa} - Sipariş {kimlik}": (kimlik, float(toplam))
                for kimlik, masa, toplam in satirlar
            }
            self.masa.configure(values=list(self._siparisler) or ["Açık hesap yok"])
            self.masa.set("Açık hesap seçin")
            self.detaylar.temizle()
            self.toplam.configure(text="Toplam: 0.00 TL")
        except (AttributeError, TypeError, ValueError, sqlite3.Error) as hata:
            hata_goster(f"Açık hesaplar yüklenemedi:\n{hata}")

    def _hesabi_goster(self, secim):
        bilgi = self._siparisler.get(secim)
        if bilgi is None:
            return
        siparis_id, toplam = bilgi
        try:
            detaylar = self.vt.siparis_detaylarini_getir(siparis_id)
        except (AttributeError, TypeError, ValueError, sqlite3.Error) as hata:
            hata_goster(f"Hesap ayrıntıları yüklenemedi:\n{hata}")
            return
        self.detaylar.doldur([
            (ad, miktar, f"{birim:.2f}", f"{satir_toplami:.2f}")
            for _id, ad, miktar, birim, satir_toplami in detaylar
        ])
        self.toplam.configure(text=f"Toplam: {toplam:.2f} TL")

    def _odemeyi_onayla(self):
        bilgi = self._siparisler.get(self.masa.get())
        if bilgi is None:
            hata_goster("Ödeme için açık bir hesap seçin.", "Geçersiz seçim")
            return
        try:
            self.vt.odeme_yap(Odeme(bilgi[0], self.odeme_yontemi.get(), bilgi[1]))
        except (ValueError, TypeError, sqlite3.Error) as hata:
            hata_goster(hata, "Ödeme kaydedilemedi")
            return
        bilgi_goster("Ödeme kaydedildi ve masa boş durumuna alındı.")
        self._hesaplari_yukle()
