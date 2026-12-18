# S2_G14_Restoran

MBP 207 Görsel Programlama dersi için geliştirilen restoran yönetim sistemi masaüstü uygulaması.
Uygulama; masa, menü, sipariş ve ödeme süreçlerini tek bir arayüz ve SQLite veri tabanı altında
toplar.

## Grup Üyeleri ve Görev Dağılımı

| Üye | GitHub | Sorumlu olduğu sınıflar | İnceleme, test ve sunum sorumluluğu |
|---|---|---|---|
| Ada Mısırlı | [adamisirli](https://github.com/adamisirli) | `Kategori`, `MenuUrunu` | Menü yönetimi, SQL şeması ve dokümantasyon |
| Efe Özdemir | [efeozd123-droid](https://github.com/efeozd123-droid) | `Masa`, `Siparis` | Masa ve sipariş ekranları ile ilgili testler |
| Deniz Çetin | [dnzctnn](https://github.com/dnzctnn) | `SiparisDetayi`, `Odeme` | Ödeme ekranı, ortak arayüz bileşenleri ve ilgili testler |

Grup üyeleri sorumlu oldukları bölümleri incelemek, test etmek ve sunumda açıklamakla
yükümlüdür.

## Projenin Amacı

Bu proje, bir restoranın masa, menü, sipariş ve ödeme işlemlerini bilgisayar üzerinden düzenli
şekilde yönetmek amacıyla geliştirilmiştir. Uygulama, verileri SQLite veri tabanında saklar ve
işlemleri CustomTkinter ile hazırlanan masaüstü arayüzü üzerinden gerçekleştirir.

## Özelliklerin Güncel Durumu

| Modül | Özellikler |
|---|---|
| Ana Panel | Toplam masa, dolu masa, açık sipariş ve günlük satış bilgilerini gösterir |
| Masalar | Masa listeleme, arama, ekleme, güncelleme ve silme işlemlerini gerçekleştirir |
| Menü | Menü ürünü listeleme, arama, ekleme, güncelleme ve silme işlemlerini gerçekleştirir |
| Siparişler | Masa ve ürün seçerek sipariş oluşturur, sipariş geçmişini ve ayrıntılarını gösterir, sipariş durumunu günceller |
| Hesap ve Ödeme | Açık hesabı görüntüler, ödeme yöntemini seçtirir, ödemeyi kaydeder ve masayı boş duruma getirir |

## Kullanılan Teknolojiler

- Python 3
- CustomTkinter
- SQLite (`sqlite3`)
- `ttk.Treeview`

## Kurulum ve Çalıştırma

1. ZIP dosyasını bir klasöre çıkarın.
2. Projeyi PyCharm veya Visual Studio Code ile açın.
3. Python için bir sanal ortam oluşturun.
4. Gerekli paketi kurun:

   ```powershell
   pip install -r kod/requirements.txt
   ```

5. Uygulamayı çalıştırın:

   ```powershell
   python kod/main.py
   ```

Uygulama ilk çalıştırıldığında gerekli SQLite veri tabanı ve tablolar otomatik olarak oluşturulur.

## Proje Yapısı

```text
kod/
  main.py
  requirements.txt
  veritabani.sql
  modeller/
    temel_kayit.py
    kategori.py
    menu_urunu.py
    masa.py
    siparis.py
    siparis_detayi.py
    odeme.py
    veritabani.py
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
diyagram/
ekran_goruntuleri/
```

## Nesne Yönelimli Programlama Yapısı

`Kategori`, `MenuUrunu`, `Masa`, `Siparis`, `SiparisDetayi` ve `Odeme` sınıfları
`TemelKayit` sınıfından kalıtım alır. Sınıflardaki özellikler property yapısı ve doğrulama
metotlarıyla kontrol edilir. Sınıflar arasındaki ilişkiler `diyagram/sinif_diyagrami.pdf`
dosyasında gösterilmiştir.

## Veri Tabanı

SQLite veri tabanında aşağıdaki tablolar bulunur:

- `kategoriler`
- `menu_urunleri`
- `masalar`
- `siparisler`
- `siparis_detaylari`
- `odemeler`

Tablolarda primary key, foreign key, unique, not null ve check kısıtları kullanılmıştır. SQL
sorgularında kullanıcı değerleri parametreli sorgularla işlenir.

## Testler

Bütün testleri çalıştırmak için proje ana klasöründe şu komutu kullanın:

```powershell
python -m unittest discover -s tests -p "test_*.py"
```

SQL ve GUI modül kontrolleri için:

```powershell
python tests/proje_kontrol.py
```

## GitHub Deposu

https://github.com/efeozd123-droid/S2_G14_Restoran

## Yapay Zekâ Kullanım Beyanı

| Araç | Kullanıldığı dosya / iş |
|---|---|
| Claude | `README.md` şablonu ve proje açıklaması |
| Claude | `kod/main.py` ve `kod/gui/` klasörü: ana pencere, yan menü, ana panel, geçici modül ekranları, tema, ortak arayüz bileşenleri, ortak kayıt ekranı şablonu ve Masalar ekranı. `odemeler.py` öğrenci tarafından yazılmıştır, Claude içermez. |
| Claude | `.gitignore` |
| — | Back end (`kod/modeller/`, `kod/modeller/veritabani.py` dahil), veri tabanı (`kod/veritabani.sql`) ve sınıf diyagramı: **YZ kullanılmadı** |

Öğretim elemanının 25.11.2026 tarihli kararı gereği YZ yalnızca README ve arayüz (GUI) için
kullanılmıştır.
