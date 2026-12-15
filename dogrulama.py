import math
from datetime import date
from numbers import Integral, Real


def tamSayiDogrula(deger, alan_adi):
    if isinstance(deger, bool) or not isinstance(deger, Integral):
        raise ValueError(f"{alan_adi} tam sayi olmali, girilen: {deger!r}")
    return int(deger)


def fiyatDogrula(fiyat, alan_adi="Fiyat"):
    if isinstance(fiyat, bool) or not isinstance(fiyat, Real):
        raise ValueError(f"{alan_adi} sayi olmali, girilen: {fiyat!r}")
    try:
        fiyat = float(fiyat)
    except OverflowError:
        raise ValueError(f"{alan_adi} sonlu bir sayi olmali, girilen deger cok buyuk.") from None
    if not math.isfinite(fiyat):
        raise ValueError(f"{alan_adi} sonlu bir sayi olmali, girilen: {fiyat}")
    if fiyat <= 0:
        raise ValueError(f"{alan_adi} 0'dan buyuk olmali, girilen: {fiyat}")
    return fiyat


def metinDogrula(deger, alan_adi):
    if not isinstance(deger, str) or not deger.strip():
        raise ValueError(f"{alan_adi} bos olmayan bir metin olmali, girilen: {deger!r}")
    return deger.strip()


def tarihDogrula(tarih):
    if isinstance(tarih, date):
        return tarih.isoformat()
    if not isinstance(tarih, str):
        raise ValueError(f"Tarih YYYY-AA-GG biciminde olmali, girilen: {tarih!r}")
    try:
        return date.fromisoformat(tarih.strip()).isoformat()
    except ValueError:
        raise ValueError(f"Tarih YYYY-AA-GG biciminde olmali, girilen: {tarih!r}") from None
