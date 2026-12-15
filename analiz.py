from pathlib import Path

import numpy as np
import pandas as pd

PROJE_KLASORU = Path(__file__).resolve().parent

SATIS_SEMASI = {
    "satis_id": "int64",
    "tarih": "datetime64[ns]",
    "urun_id": "int64",
    "urun_ad": str,
    "kategori": str,
    "adet": "int64",
    "birim_fiyat": "float64",
    "toplam": "float64",
}

URUN_SEMASI = {
    "urun_id": "int64",
    "ad": str,
    "kategori": str,
    "fiyat": "float64",
    "stok": "int64",
}


class BosVeriHatasi(ValueError):
    pass


def bosVeriKontrolu(satis_df, islem):
    if satis_df.empty:
        raise BosVeriHatasi(f"{islem} hesaplanamadı: satış verisi yok.")


def _semayaUygula(df, sema):
    return df[list(sema)].astype(sema)


def semaFarklari(df, sema):
    farklar = []
    if list(df.columns) != list(sema):
        farklar.append(f"sütunlar {list(df.columns)}, beklenen {list(sema)}")
        return farklar
    beklenen_turler = pd.DataFrame(columns=list(sema)).astype(sema).dtypes
    for sutun in sema:
        if df[sutun].dtype != beklenen_turler[sutun]:
            farklar.append(f"'{sutun}' türü {df[sutun].dtype}, beklenen {beklenen_turler[sutun]}")
    return farklar


def satislariDataFrameYap(market):
    satirlar = []
    for satis in market.satislar:
        satirlar.append({
            "satis_id": satis.satis_id,
            "tarih": satis.tarih,
            "urun_id": satis.urun_id,
            "urun_ad": satis.urun_ad,
            "kategori": satis.kategori,
            "adet": satis.adet,
            "birim_fiyat": satis.birim_fiyat,
            "toplam": satis.toplamTutar(),
        })
    df = pd.DataFrame(satirlar, columns=list(SATIS_SEMASI))
    df["tarih"] = pd.to_datetime(df["tarih"], format="%Y-%m-%d")
    return _semayaUygula(df, SATIS_SEMASI)


def urunleriDataFrameYap(market):
    satirlar = []
    for urun in market.urunler:
        satirlar.append({
            "urun_id": urun.urun_id,
            "ad": urun.ad,
            "kategori": urun.kategori,
            "fiyat": urun.fiyat,
            "stok": urun.stok,
        })
    return _semayaUygula(pd.DataFrame(satirlar, columns=list(URUN_SEMASI)), URUN_SEMASI)


def urunBazindaOzet(satis_df):
    ozet = (
        satis_df.sort_values("satis_id")
        .groupby("urun_id")
        .agg(urun_ad=("urun_ad", "last"), adet=("adet", "sum"), toplam=("toplam", "sum"))
    )
    ayni_ad = ozet["urun_ad"].duplicated(keep=False)
    ozet["etiket"] = [
        f"{ad} (#{urun_id})" if tekrar else ad
        for urun_id, ad, tekrar in zip(ozet.index, ozet["urun_ad"], ayni_ad)
    ]
    return ozet


def toplamGelir(satis_df):
    return float(satis_df["toplam"].sum())


def toplamSatilanAdet(satis_df):
    return int(satis_df["adet"].sum())


def enCokSatanUrun(satis_df):
    bosVeriKontrolu(satis_df, "En çok satılan ürün")
    ozet = urunBazindaOzet(satis_df)
    urun_id = ozet["adet"].idxmax()
    return int(urun_id), ozet.at[urun_id, "etiket"], int(ozet.at[urun_id, "adet"])


def enFazlaGelirGetirenUrun(satis_df):
    bosVeriKontrolu(satis_df, "En fazla gelir getiren ürün")
    ozet = urunBazindaOzet(satis_df)
    urun_id = ozet["toplam"].idxmax()
    return int(urun_id), ozet.at[urun_id, "etiket"], float(ozet.at[urun_id, "toplam"])


def kategoriyeGoreGelir(satis_df):
    return satis_df.groupby("kategori")["toplam"].sum().sort_values(ascending=False)


def esikUzeriSatislar(satis_df, esik=150):
    return satis_df[satis_df["toplam"] > esik].sort_values("toplam", ascending=False)


def stoguAzalanUrunler(urun_df, esik=10):
    return urun_df[urun_df["stok"] < esik].sort_values("stok")


def csvDogrula(satis_df, dosya_adi):
    farklar = semaFarklari(satis_df, SATIS_SEMASI)
    if farklar:
        return None, False, "Kaydedilen tablo beklenen yapıda değil: " + "; ".join(farklar)

    try:
        okunan = pd.read_csv(dosya_adi, encoding="utf-8-sig", dtype=str, keep_default_na=False)
    except ValueError as hata:
        return None, False, f"CSV dosyası okunamadı: {hata}"
    if list(okunan.columns) != list(SATIS_SEMASI):
        return okunan, False, f"Dosyadaki sütunlar farklı: {list(okunan.columns)}"
    try:
        okunan["tarih"] = pd.to_datetime(okunan["tarih"], format="ISO8601")
        okunan = _semayaUygula(okunan, SATIS_SEMASI)
    except (ValueError, TypeError) as hata:
        return okunan, False, f"Dosyadaki değerler beklenen türlere çevrilemedi: {hata}"

    try:
        pd.testing.assert_frame_equal(
            okunan, satis_df.reset_index(drop=True),
            check_dtype=True, check_exact=False, rtol=1e-9, atol=1e-9,
        )
    except AssertionError as hata:
        ilk_satir = next((s for s in str(hata).splitlines() if s.strip()), "")
        return okunan, False, f"Okunan veriler kaydedilenle uyuşmuyor: {ilk_satir}"
    return okunan, True, "Tüm sütunlar, değerler ve veri türleri aynı."


def csvKaydet(satis_df, dosya_adi=PROJE_KLASORU / "satis_raporu.csv"):
    satis_df.to_csv(dosya_adi, index=False, encoding="utf-8-sig")
    return csvDogrula(satis_df, dosya_adi)


def satisTutarlariDizisi(satis_df):
    return satis_df["toplam"].to_numpy(dtype=float)


def tutarIstatistikleri(tutarlar):
    tutarlar = np.asarray(tutarlar, dtype=float)
    if tutarlar.size == 0:
        raise BosVeriHatasi("İstatistikler hesaplanamadı: satış tutarı yok.")
    if not np.all(np.isfinite(tutarlar)):
        raise ValueError("İstatistikler hesaplanamadı: satış tutarları sonlu sayılar olmalı.")
    ortalama = float(np.mean(tutarlar))
    return {
        "ortalama": ortalama,
        "medyan": float(np.median(tutarlar)),
        "en_yuksek": float(np.max(tutarlar)),
        "en_dusuk": float(np.min(tutarlar)),
        "standart_sapma": float(np.std(tutarlar)),
        "varyans": float(np.var(tutarlar)),
        "ortalama_ustu_sayi": int(np.sum(tutarlar > ortalama)),
    }
