"""Siparişler ekranı: yeni sipariş oluşturma, sipariş geçmişi ve durum güncelleme."""

import sqlite3

import customtkinter as ctk

from gui.bilesenler import (Tablo, ana_dugme, bilgi_goster, hata_goster, ikincil_dugme, onay_al)
from gui.sayfa import Sayfa
from gui.tema import RENKLER, yazi
from modeller import Siparis, SiparisDetayi

MASA_SECIN = "Masa seçin"
VT_HATALARI = (ValueError, TypeError, sqlite3.Error)


class SiparislerEkrani(Sayfa):
    baslik = "Siparişler"
    aciklama = "Sipariş oluşturma, geçmiş ve hazırlık durumu."

    # "Ödendi" durumu yalnızca Hesap ve Ödeme ekranından verilir.
    DURUMLAR = [durum for durum in Siparis.DURUMLAR if durum != "Ödendi"]
    DURUM_RENKLERI = {
        "Açık": RENKLER["vurgu"],
        "Hazırlanıyor": RENKLER["uyari"],
        "Servis Edildi": RENKLER["basari"],
        "Ödendi": RENKLER["soluk_yazi"],
        "İptal": RENKLER["tehlike"],
    }

    def icerigi_olustur(self):
        self._urunler = []
        self._sepet = []
        self._masa_idleri = {}
        sekmeler = ctk.CTkTabview(
            self.govde, fg_color=RENKLER["kart"], corner_radius=12, border_width=1,
            border_color=RENKLER["kenar"], segmented_button_selected_color=RENKLER["vurgu"],
            segmented_button_selected_hover_color=RENKLER["vurgu_koyu"],
        )
        sekmeler.pack(fill="both", expand=True)
        self._yeni_siparis_sekmesi(sekmeler.add("Yeni sipariş"))
        self._gecmis_sekmesi(sekmeler.add("Sipariş listesi"))
        if self.vt is not None:
            self._secenekleri_yukle()
            self._siparisleri_yukle()

    # ------------------------------------------------ ekran kurulumu

    def _yeni_siparis_sekmesi(self, sekme):
        sekme.grid_columnconfigure((0, 1), weight=1, uniform="bolum")
        sekme.grid_rowconfigure(0, weight=1)

        sol = ctk.CTkFrame(sekme, fg_color="transparent")
        sol.grid(row=0, column=0, sticky="nsew", padx=(8, 8), pady=(0, 8))
        self._bolum_basligi(sol, "Menü")
        alt = ctk.CTkFrame(sol, fg_color="transparent")
        alt.pack(side="bottom", fill="x", pady=(10, 0))
        ctk.CTkLabel(alt, text="Adet", font=yazi(12),
                     text_color=RENKLER["soluk_yazi"]).pack(side="left", padx=(0, 8))
        self.miktar = ctk.CTkEntry(alt, width=60, height=36, border_color=RENKLER["kenar"])
        self.miktar.insert(0, "1")
        self.miktar.pack(side="left")
        ikincil_dugme(alt, "Sepete ekle", self._urunu_ekle).pack(side="right")
        self.urun_tablosu = Tablo(sol, [
            ("urun_id", "Kimlik", 60), ("ad", "Ürün", 140),
            ("fiyat", "Fiyat", 90), ("kategori", "Kategori", 110),
        ], yukseklik=6)
        self.urun_tablosu.pack(fill="both", expand=True)

        sag = ctk.CTkFrame(sekme, fg_color="transparent")
        sag.grid(row=0, column=1, sticky="nsew", padx=(8, 8), pady=(0, 8))
        self._bolum_basligi(sag, "Sepet")
        alt = ctk.CTkFrame(sag, fg_color="transparent")
        alt.pack(side="bottom", fill="x", pady=(10, 0))
        alt.grid_columnconfigure((0, 1), weight=1, uniform="alt")
        self.masa = ctk.CTkComboBox(alt, values=[MASA_SECIN], state="readonly", height=36,
                                    border_color=RENKLER["kenar"], button_color=RENKLER["vurgu"],
                                    button_hover_color=RENKLER["vurgu_koyu"])
        self.masa.set(MASA_SECIN)
        self.masa.grid(row=0, column=0, sticky="ew", padx=(0, 5))
        ikincil_dugme(alt, "Sepetten çıkar", self._urunu_cikar).grid(
            row=0, column=1, sticky="ew", padx=(5, 0))
        self.notlar = ctk.CTkEntry(alt, height=36, placeholder_text="Sipariş notu (isteğe bağlı)",
                                   border_color=RENKLER["kenar"])
        self.notlar.grid(row=1, column=0, columnspan=2, sticky="ew", pady=10)
        self.toplam = ctk.CTkLabel(alt, text="Toplam: 0.00 TL", font=yazi(18, True),
                                   text_color=RENKLER["yazi"], anchor="w")
        self.toplam.grid(row=2, column=0, sticky="ew")
        ana_dugme(alt, "Siparişi oluştur", self._siparisi_olustur).grid(
            row=2, column=1, sticky="ew", padx=(5, 0))
        self.sepet_tablosu = Tablo(sag, [
            ("urun_id", "Kimlik", 60), ("ad", "Ürün", 140),
            ("miktar", "Adet", 60), ("tutar", "Tutar", 90),
        ], yukseklik=4)
        self.sepet_tablosu.pack(fill="both", expand=True)

    def _gecmis_sekmesi(self, sekme):
        sekme.grid_columnconfigure(0, weight=3, uniform="bolum")
        sekme.grid_columnconfigure(1, weight=2, uniform="bolum")
        sekme.grid_rowconfigure(0, weight=1)

        sol = ctk.CTkFrame(sekme, fg_color="transparent")
        sol.grid(row=0, column=0, sticky="nsew", padx=(8, 8), pady=(0, 8))
        self._bolum_basligi(sol, "Açık ve kapanmış siparişler")
        self.siparis_tablosu = Tablo(sol, [
            ("siparis_id", "No", 60), ("masa", "Masa", 60), ("acilis", "Açılış", 150),
            ("durum", "Durum", 110), ("toplam", "Toplam", 90),
        ], yukseklik=6)
        self.siparis_tablosu.pack(fill="both", expand=True)
        for durum, renk in self.DURUM_RENKLERI.items():
            self.siparis_tablosu.renk_etiketi(f"durum_{durum}", renk)
        self.siparis_tablosu.secim_degisince(self._siparis_secildi)

        sag = ctk.CTkFrame(sekme, fg_color="transparent")
        sag.grid(row=0, column=1, sticky="nsew", padx=(8, 8), pady=(0, 8))
        self._bolum_basligi(sag, "Sipariş ayrıntısı")
        alt = ctk.CTkFrame(sag, fg_color="transparent")
        alt.pack(side="bottom", fill="x", pady=(10, 0))
        self.durum = ctk.CTkComboBox(alt, values=self.DURUMLAR, state="readonly", height=36,
                                     border_color=RENKLER["kenar"], button_color=RENKLER["vurgu"],
                                     button_hover_color=RENKLER["vurgu_koyu"])
        self.durum.set("")
        self.durum.pack(fill="x", pady=(0, 10))
        ana_dugme(alt, "Durumu güncelle", self._durumu_guncelle).pack(fill="x")
        self.detay_tablosu = Tablo(sag, [
            ("ad", "Ürün", 110), ("miktar", "Adet", 60),
            ("birim", "Birim", 70), ("tutar", "Tutar", 80),
        ], yukseklik=4)
        self.detay_tablosu.pack(fill="both", expand=True)

    @staticmethod
    def _bolum_basligi(master, metin):
        ctk.CTkLabel(master, text=metin, font=yazi(15, True), text_color=RENKLER["yazi"],
                     anchor="w").pack(fill="x", pady=(0, 8))

    # ------------------------------------------------ yeni sipariş

    def _secenekleri_yukle(self):
        """Satıştaki ürünleri ve sipariş açılabilecek masaları yükler."""
        try:
            self._urunler = self.vt.aktif_menu_urunlerini_getir()
            masalar = self.vt.siparis_icin_masalari_getir()
        except VT_HATALARI as hata:
            hata_goster(f"Menü ve masalar yüklenemedi:\n{hata}")
            return
        self.urun_tablosu.doldur([
            (urun_id, ad, f"{fiyat:.2f} TL", kategori)
            for urun_id, ad, fiyat, kategori in self._urunler
        ])
        self._masa_idleri = {f"Masa {masa_no}": masa_id for masa_id, masa_no in masalar}
        self.masa.configure(values=list(self._masa_idleri) or ["Uygun masa yok"])
        self.masa.set(MASA_SECIN)

    def _urunu_ekle(self):
        secim = self.urun_tablosu.secili()
        if secim is None:
            hata_goster("Önce menüden bir ürün seçin.", "Geçersiz seçim")
            return
        urun = next(u for u in self._urunler if str(u[0]) == secim[0])
        try:
            detay = SiparisDetayi(urun[0], self.miktar.get().strip(), urun[2])
        except ValueError as hata:
            hata_goster(hata, "Geçersiz giriş")
            return
        mevcut = next((d for d in self._sepet if d.urun_id == detay.urun_id), None)
        if mevcut is None:
            self._sepet.append(detay)
        else:
            mevcut.miktar += detay.miktar
        self._sepeti_goster()

    def _urunu_cikar(self):
        secim = self.sepet_tablosu.secili()
        if secim is None:
            hata_goster("Önce sepetten bir ürün seçin.", "Geçersiz seçim")
            return
        self._sepet = [d for d in self._sepet if str(d.urun_id) != secim[0]]
        self._sepeti_goster()

    def _sepeti_goster(self):
        adlar = {urun[0]: urun[1] for urun in self._urunler}
        self.sepet_tablosu.doldur([
            (d.urun_id, adlar[d.urun_id], d.miktar, f"{d.satir_toplami():.2f}")
            for d in self._sepet
        ])
        toplam = sum(d.satir_toplami() for d in self._sepet)
        self.toplam.configure(text=f"Toplam: {toplam:.2f} TL")

    def _siparisi_olustur(self):
        if not self._baglanti_var_mi():
            return
        masa_id = self._masa_idleri.get(self.masa.get())
        if masa_id is None:
            hata_goster("Sipariş için bir masa seçin.", "Geçersiz seçim")
            return
        try:
            siparis_id = self.vt.siparis_olustur(
                Siparis(masa_id, detaylar=self._sepet, notlar=self.notlar.get())
            )
        except VT_HATALARI as hata:
            hata_goster(hata, "Sipariş kaydedilemedi")
            return
        self._sepet = []
        self._sepeti_goster()
        self.notlar.delete(0, "end")
        self._secenekleri_yukle()
        self._siparisleri_yukle()
        bilgi_goster(f"{siparis_id} numaralı sipariş oluşturuldu.")

    # ------------------------------------------------ sipariş listesi

    def _siparisleri_yukle(self):
        try:
            satirlar = self.vt.siparis_gecmisini_getir()
        except VT_HATALARI as hata:
            hata_goster(f"Siparişler yüklenemedi:\n{hata}")
            return
        self.siparis_tablosu.doldur(
            [(no, masa, acilis, durum, f"{toplam:.2f}")
             for no, masa, acilis, durum, toplam in satirlar],
            [(f"durum_{satir[3]}",) for satir in satirlar],
        )
        self.detay_tablosu.temizle()
        self.durum.set("")

    def _siparis_secildi(self):
        secim = self.siparis_tablosu.secili()
        if secim is None:
            return
        try:
            detaylar = self.vt.siparis_detaylarini_getir(secim[0])
        except VT_HATALARI as hata:
            hata_goster(f"Sipariş ayrıntıları yüklenemedi:\n{hata}")
            return
        self.detay_tablosu.doldur([
            (ad, miktar, f"{birim:.2f}", f"{tutar:.2f}")
            for _detay_id, ad, miktar, birim, tutar in detaylar
        ])
        self.durum.set(secim[3])

    def _durumu_guncelle(self):
        if not self._baglanti_var_mi():
            return
        secim = self.siparis_tablosu.secili()
        if secim is None:
            hata_goster("Önce listeden bir sipariş seçin.", "Geçersiz seçim")
            return
        yeni_durum = self.durum.get()
        if yeni_durum == "İptal" and secim[3] not in ("Ödendi", "İptal") and not onay_al(
                f"{secim[0]} numaralı sipariş iptal edilsin mi?\nBu işlem geri alınamaz."):
            return
        try:
            self.vt.siparis_durum_guncelle(secim[0], yeni_durum)
        except VT_HATALARI as hata:
            hata_goster(hata, "Durum güncellenemedi")
            return
        self._siparisleri_yukle()
        self._secenekleri_yukle()

    def _baglanti_var_mi(self):
        if self.vt is None:
            hata_goster("Veri tabanı bağlı değil; kayıt işlemi yapılamaz.")
            return False
        return True
