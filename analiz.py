from pathlib import Path

import numpy as np
import pandas as pd


def satislariDataFrameYap(market):
    sutunlar = ["satis_id", "tarih", "urun_id", "urun_ad", "kategori",
                "adet", "birim_fiyat", "toplam"]
    satirlar = []
    for satis in market.satislar:
        satirlar.append({
            "satis_id": satis.satis_id,
            "tarih": satis.tarih,
            "urun_id": satis.urun.urun_id,
            "urun_ad": satis.urun.ad,
            "kategori": satis.urun.kategori,
            "adet": satis.adet,
            "birim_fiyat": satis.birim_fiyat,
            "toplam": satis.toplamTutar(),
        })
    df = pd.DataFrame(satirlar, columns=sutunlar)
    df["tarih"] = pd.to_datetime(df["tarih"])
    return df


def urunleriDataFrameYap(market):
    sutunlar = ["urun_id", "ad", "kategori", "fiyat", "stok"]
    satirlar = []
    for urun in market.urunler:
        satirlar.append({
            "urun_id": urun.urun_id,
            "ad": urun.ad,
            "kategori": urun.kategori,
            "fiyat": urun.fiyat,
            "stok": urun.stok,
        })
    return pd.DataFrame(satirlar, columns=sutunlar)


def toplamGelir(satis_df):
    return satis_df["toplam"].sum()


def toplamSatilanAdet(satis_df):
    return satis_df["adet"].sum()


def enCokSatanUrun(satis_df):
    sirali = satis_df.groupby("urun_ad")["adet"].sum().sort_values(ascending=False)
    return sirali.index[0], sirali.iloc[0]


def enFazlaGelirGetirenUrun(satis_df):
    sirali = satis_df.groupby("urun_ad")["toplam"].sum().sort_values(ascending=False)
    return sirali.index[0], sirali.iloc[0]


def kategoriyeGoreGelir(satis_df):
    return satis_df.groupby("kategori")["toplam"].sum().sort_values(ascending=False)


def esikUzeriSatislar(satis_df, esik=150):
    return satis_df[satis_df["toplam"] > esik].sort_values("toplam", ascending=False)


def stoguAzalanUrunler(urun_df, esik=10):
    return urun_df[urun_df["stok"] < esik].sort_values("stok")


PROJE_KLASORU = Path(__file__).resolve().parent


def csvKaydet(satis_df, dosya_adi=PROJE_KLASORU / "satis_raporu.csv"):
    satis_df.to_csv(dosya_adi, index=False, encoding="utf-8-sig")
    okunan = pd.read_csv(dosya_adi, encoding="utf-8-sig", parse_dates=["tarih"])
    dogru = (
        okunan.shape == satis_df.shape
        and list(okunan.columns) == list(satis_df.columns)
        and okunan["satis_id"].tolist() == satis_df["satis_id"].tolist()
        and okunan["urun_ad"].tolist() == satis_df["urun_ad"].tolist()
        and okunan["adet"].tolist() == satis_df["adet"].tolist()
        and bool(np.allclose(okunan["toplam"], satis_df["toplam"]))
        and okunan["tarih"].dt.date.tolist() == satis_df["tarih"].dt.date.tolist()
    )
    return okunan, dogru


def satisTutarlariDizisi(satis_df):
    return satis_df["toplam"].to_numpy()


def tutarIstatistikleri(tutarlar):
    ortalama = np.mean(tutarlar)
    return {
        "ortalama": ortalama,
        "medyan": np.median(tutarlar),
        "en_yuksek": np.max(tutarlar),
        "en_dusuk": np.min(tutarlar),
        "standart_sapma": np.std(tutarlar),
        "varyans": np.var(tutarlar),
        "ortalama_ustu_sayi": int(np.sum(tutarlar > ortalama)),
    }
