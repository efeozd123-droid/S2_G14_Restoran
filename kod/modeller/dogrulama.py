

def aktif_degerine_cevir(deger):
    """Desteklenen aktif/pasif değerlerini bool türüne çevirir."""
    if isinstance(deger, bool):
        return deger
    if isinstance(deger, int) and deger in (0, 1):
        return bool(deger)
    if isinstance(deger, str):
        metin = deger.strip().casefold()
        if metin in {"1", "true", "evet", "aktif", "satışta"}:
            return True
        if metin in {"0", "false", "hayır", "pasif", "satış dışı"}:
            return False
    raise ValueError("Aktiflik değeri True/False veya 1/0 olmalıdır.")


def pozitif_tam_sayiya_cevir(deger, alan_adi):
  
    if isinstance(deger, bool):
        raise ValueError(f"{alan_adi} pozitif bir tam sayı olmalıdır.")
    try:
        kimlik = int(deger)
    except (TypeError, ValueError) as hata:
        raise ValueError(f"{alan_adi} pozitif bir tam sayı olmalıdır.") from hata
    if kimlik <= 0 or isinstance(deger, float) and not deger.is_integer():
        raise ValueError(f"{alan_adi} pozitif bir tam sayı olmalıdır.")
    return kimlik


def pozitif_kimlige_cevir(deger, alan_adi):
    """Kimlik alanları için pozitif tam sayı doğrulaması yapar."""
    return pozitif_tam_sayiya_cevir(deger, alan_adi)
