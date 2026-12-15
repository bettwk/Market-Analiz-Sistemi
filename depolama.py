import json
import os
from pathlib import Path

from urun import Urun
from satis import Satis
from market import Market

PROJE_KLASORU = Path(__file__).resolve().parent
VERI_DOSYASI = PROJE_KLASORU / "market_verisi.json"
DOSYA_SURUMU = 1

URUN_ALANLARI = ["urun_id", "ad", "kategori", "fiyat", "stok"]
SATIS_ALANLARI = ["satis_id", "urun_id", "urun_ad", "kategori", "adet", "birim_fiyat", "tarih"]


class VeriDosyasiHatasi(ValueError):
    pass


def marketiSozlugeCevir(market):
    return {
        "surum": DOSYA_SURUMU,
        "market_adi": market.ad,
        "urunler": [{alan: getattr(urun, alan) for alan in URUN_ALANLARI} for urun in market.urunler],
        "satislar": [{alan: getattr(satis, alan) for alan in SATIS_ALANLARI} for satis in market.satislar],
    }


def _alanAl(kayit, alan, nerede):
    if not isinstance(kayit, dict):
        raise VeriDosyasiHatasi(f"{nerede} bir nesne olmalı.")
    if alan not in kayit:
        raise VeriDosyasiHatasi(f"{nerede} içinde '{alan}' alanı eksik.")
    return kayit[alan]


def _listeAl(veri, alan):
    deger = _alanAl(veri, alan, "Dosya")
    if not isinstance(deger, list):
        raise VeriDosyasiHatasi(f"'{alan}' alanı bir liste olmalı.")
    return deger


def sozluktenMarketOlustur(veri):
    if _alanAl(veri, "surum", "Dosya") != DOSYA_SURUMU:
        raise VeriDosyasiHatasi(f"Desteklenmeyen dosya sürümü: {veri['surum']!r}")
    market_adi = _alanAl(veri, "market_adi", "Dosya")
    if not isinstance(market_adi, str):
        raise VeriDosyasiHatasi("'market_adi' alanı metin olmalı.")
    market = Market(market_adi)

    for sira, kayit in enumerate(_listeAl(veri, "urunler"), 1):
        nerede = f"{sira}. ürün kaydı"
        degerler = [_alanAl(kayit, alan, nerede) for alan in URUN_ALANLARI]
        try:
            market.urunEkle(Urun(*degerler))
        except ValueError as hata:
            raise VeriDosyasiHatasi(f"{nerede}: {hata}") from hata

    for sira, kayit in enumerate(_listeAl(veri, "satislar"), 1):
        nerede = f"{sira}. satış kaydı"
        degerler = {alan: _alanAl(kayit, alan, nerede) for alan in SATIS_ALANLARI}
        try:
            market.satisKaydiEkle(Satis(**degerler))
        except ValueError as hata:
            raise VeriDosyasiHatasi(f"{nerede}: {hata}") from hata

    return market


def marketiKaydet(market, dosya_yolu=VERI_DOSYASI):
    dosya_yolu = Path(dosya_yolu)
    gecici = dosya_yolu.with_name(dosya_yolu.name + ".tmp")
    with open(gecici, "w", encoding="utf-8") as dosya:
        json.dump(marketiSozlugeCevir(market), dosya, ensure_ascii=False, indent=2, allow_nan=False)
    os.replace(gecici, dosya_yolu)


def marketiYukle(dosya_yolu=VERI_DOSYASI):
    dosya_yolu = Path(dosya_yolu)
    if not dosya_yolu.exists():
        return None
    try:
        with open(dosya_yolu, encoding="utf-8") as dosya:
            veri = json.load(dosya)
        return sozluktenMarketOlustur(veri)
    except VeriDosyasiHatasi as hata:
        raise VeriDosyasiHatasi(f"{dosya_yolu.name} okunamadı: {hata}") from hata
    except ValueError as hata:
        raise VeriDosyasiHatasi(f"{dosya_yolu.name} geçerli bir JSON dosyası değil: {hata}") from hata
