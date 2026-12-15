# S2_G14_Restoran

MBP 207 Görsel Programlama dersi için geliştirilen restoran yönetim sistemi masaüstü uygulaması.
Uygulama; masa, menü, sipariş ve ödeme süreçlerini tek arayüz ve SQLite veri tabanı altında toplar.

## Grup Üyeleri ve Eşit Sorumluluk Dağılımı

Kod üretiminde aşağıda beyan edilen yapay zekâ desteği kullanılmıştır. Üç üye; kendisine ayrılan
bölümü incelemek, test etmek, sunumda açıklamak ve gerçek kişisel katkısını kendi hesabıyla
belgelemekten eşit derecede sorumludur.

| Üye | GitHub | İnceleme, test ve sunum sorumluluğu |
|---|---|---|
| Ada Mısırlı | [adamisirli](https://github.com/adamisirli) | `Kategori`, `MenuUrunu`, menü ekranı, SQL şeması ve dokümantasyon |
| Efe Özdemir | [efeozd123-droid](https://github.com/efeozd123-droid) | `Masa`, `Siparis`, masa/sipariş ekranları ve ilgili testler |
| Deniz Çetin | [dnzctnn](https://github.com/dnzctnn) | `SiparisDetayi`, `Odeme`, ödeme ekranı ve ilgili testler |

## Özelliklerin Güncel Durumu

| Özellik | Durum |
|---|---|
| Ana panel sayaçları | Çalışıyor; veri tabanı erişim hatası kullanıcıya gösterilir |
| Menü ürünü listeleme, arama, ekleme, düzenleme ve silme | Çalışıyor |
| Masa listeleme ve CRUD | Çalışıyor |
| Sipariş oluşturma ve takip | Masa/ürün seçimi, sepet, geçmiş listesi ve durum güncelleme çalışıyor |
| Hesap ve ödeme | Açık hesap görüntüleme, ödeme kaydı ve masa kapatma çalışıyor |
| SQLite şeması | Altı ilişkili tablo, kısıtlar ve ilk kurulum örnek verileri hazır |
| Bağlantısız çalışma | Veri tabanı açılamazsa ekranlar hata bilgisiyle önizleme modunda açılır |

## Kullanılan Teknolojiler

- Python 3
- CustomTkinter
- SQLite (`sqlite3`)
- `ttk.Treeview`

## Kurulum ve Çalıştırma

1. Depoyu PyCharm ile açın.
2. Python yorumlayıcısı için bir sanal ortam oluşturun.
3. `kod/requirements.txt` bağımlılıklarını kurun: `pip install -r kod/requirements.txt`
4. Uygulamayı `kod/main.py` dosyasından çalıştırın.

Veri tabanı açılamazsa uygulama bağlantısız önizleme modunda açılır ve işlemler yapılmaz.

## Proje Yapısı

```text
kod/
  main.py
  veritabani.py
  requirements.txt
  modeller/
    temel_kayit.py
    kategori.py
    menu_urunu.py
    masa.py
    siparis.py
    siparis_detayi.py
    odeme.py
  gui/
    ana_pencere.py
    ana_panel.py
    masalar.py
    menu_yonetimi.py
    siparisler.py
    odemeler.py
    kayit_ekrani.py
    bilesenler.py
    sayfa.py
    tema.py
tests/
  test_modeller_veritabani.py
  test_restoran_akisi.py
  test_gui_sql_akislari.py
  proje_kontrol.py
veritabani.sql
```

`kod/modeller/` altında `TemelKayit`, `Kategori`, `MenuUrunu`, `Masa`, `Siparis`,
`SiparisDetayi` ve `Odeme`; `kod/veritabani.py` içinde SQLite veri erişim katmanı bulunur.

## Veri Tabanı

`veritabani.sql`; `kategoriler`, `menu_urunleri`, `masalar`, `siparisler`,
`siparis_detaylari` ve `odemeler` tablolarını içerir. Dosyada PK/FK ilişkileri, `NOT NULL`, `UNIQUE`
ve `CHECK` kısıtları, indeksler, ilk kurulum örnek verileri ve parametreli CRUD sorgu kataloğu bulunur.
Örnek veriler yalnızca ilgili tablo boşken eklenir; sonradan silinen demo kayıtları uygulama yeniden
açıldığında geri yüklenmez.
Uygulama bağlantısında `PRAGMA foreign_keys = ON` çalıştırılmalıdır. Oluşturulan `.db` dosyası
GitHub'a eklenmez; yalnızca teslim ZIP'ine konur.

## GitHub Deposu

https://github.com/efeozd123-droid/S2_G14_Restoran

## Yapay Zekâ Kullanım Beyanı


Araç	Kullanıldığı dosya / iş
Claude	README.md şablonu ve proje açıklaması
Claude	kod/main.py ve kod/gui/ klasörü: ana pencere, yan menü, ana panel, geçici modül ekranları, tema, ortak arayüz bileşenleri (tablo, form, bilgi kartı), ortak kayıt ekranı şablonu (kayit_ekrani.py) ve Masalar ekranı (masalar.py)
Claude	TESLIM.md (yönergeden çıkarılan teslim kontrol listesi), CLAUDE.md (YZ kullanım kuralları), .gitignore
—	Back end (kod/modeller/, kod/veritabani.py), veri tabanı (veritabani.sql), sınıf diyagramı: YZ kullanılmadı
Öğretim elemanının 25.11.2026 tarihli kararı gereği YZ yalnızca README ve arayüz (GUI) için kullanılmıştır.
