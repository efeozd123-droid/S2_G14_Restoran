"""Menü ekranı: ürünlerin listesi, ekle / güncelle / sil işlemleri ve yeni kategori ekleme.

Görünüm ve davranış KayitEkrani şablonundan gelir; burada yalnızca MenuUrunu sınıfına ait
sütunlar, form alanları ve VeriTabani bağlantıları bulunur.
"""

import customtkinter as ctk

from gui.bilesenler import ikincil_dugme
from gui.kayit_ekrani import KayitEkrani
from gui.tema import RENKLER
from modeller import Kategori, MenuUrunu


class MenuYonetimiEkrani(KayitEkrani):
    baslik = "Menü"
    aciklama = "Menüdeki yemek ve içecekler."
    form_basligi = "Ürün Bilgisi"

    SUTUNLAR = [
        ("urun_id", "Kimlik", 70),
        ("urun_adi", "Ürün adı", 150),
        ("kategori", "Kategori", 120),
        ("fiyat", "Fiyat (TL)", 90),
        ("durum", "Durum", 100),
        ("aciklama", "Açıklama", 160),
    ]
    durum_sutunu = "durum"
    DURUM_RENKLERI = {"Satışta": RENKLER["basari"], "Satış dışı": RENKLER["tehlike"]}

    def icerigi_olustur(self):
        self._kategorileri_yukle()
        # Kategori seçenekleri veri tabanından geldiği için form alanları burada tanımlanır.
        self.ALANLAR = [
            ("urun_adi", "Ürün adı"),
            ("kategori", "Kategori", list(self._kategori_idleri)),
            ("fiyat", "Fiyat (TL)"),
            ("durum", "Durum", tuple(self.DURUM_RENKLERI)),
            ("aciklama", "Açıklama"),
        ]
        super().icerigi_olustur()

    def _form_bolumu(self):
        kart = super()._form_bolumu()
        ikincil_dugme(kart, "Yeni kategori", self.kategori_ekle).pack(
            fill="x", padx=20, pady=(0, 18))
        return kart

    # ------------------------------------------------ kategoriler

    def _kategorileri_yukle(self):
        satirlar = self.vt.kategorileri_getir() if self.vt is not None else []
        self._kategori_idleri = {satir[1]: satir[0] for satir in satirlar}

    def kategori_ekle(self):
        """Kategori adını sorar, kaydeder ve formda seçili hâle getirir."""
        if not self._baglanti_var_mi():
            return
        ad = ctk.CTkInputDialog(title="Yeni kategori", text="Kategori adı:").get_input()
        if ad is None:
            return

        def ekle():
            kategori = Kategori(ad)
            self.vt.kategori_ekle(kategori)
            self._kategorileri_yukle()
            self.form.girdiler["kategori"].configure(values=list(self._kategori_idleri))
            self.form.doldur({"kategori": kategori.kategori_adi})

        self._islem_yap(ekle)

    # ------------------------------------------------ ürünler

    def _urun_olustur(self, degerler):
        """Form değerlerinden MenuUrunu üretir; geçersiz değerde ValueError verir."""
        kategori_id = self._kategori_idleri.get(degerler["kategori"])
        if kategori_id is None:
            raise ValueError("Geçerli bir kategori seçin.")
        return MenuUrunu(
            kategori_id=kategori_id,
            urun_adi=degerler["urun_adi"],
            fiyat=(degerler["fiyat"] or "").replace(",", "."),
            aciklama=degerler.get("aciklama"),
            aktif=degerler["durum"] or "Satışta",
        )

    def kayitlari_getir(self):
        return [
            (urun_id, ad, kategori, fiyat, "Satışta" if aktif else "Satış dışı", aciklama)
            for urun_id, ad, _kategori_id, kategori, aciklama, fiyat, aktif
            in self.vt.menu_urunlerini_getir()
        ]

    def kayit_ekle(self, degerler):
        self.vt.menu_urunu_ekle(self._urun_olustur(degerler))

    def kayit_guncelle(self, kimlik, degerler):
        self.vt.menu_urunu_guncelle(kimlik, self._urun_olustur(degerler))

    def kayit_sil(self, kimlik):
        self.vt.menu_urunu_sil(kimlik)
