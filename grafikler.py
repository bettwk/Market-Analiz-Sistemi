import numpy as np
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from matplotlib.ticker import FuncFormatter

from analiz import bosVeriKontrolu, urunBazindaOzet

SERI_RENKLERI = ["#257de0", "#f47230", "#00b894", "#f2a600",
                 "#ee7fac", "#008a17", "#6a4ce2", "#ec4647"]
ANA_RENK = SERI_RENKLERI[0]
YAZI_RENGI = "#191919"
IKINCIL_YAZI = "#666666"
IZGARA_RENGI = "#e7e7e7"
EKSEN_RENGI = "#c2c2c2"
ZEMIN = "#ffffff"

TL_FORMAT = FuncFormatter(lambda deger, _: f"{deger:,.0f} TL".replace(",", "."))


def _eksenleriDuzenle(ax, izgara_ekseni):
    ax.set_facecolor(ZEMIN)
    for kenar in ["top", "right"]:
        ax.spines[kenar].set_visible(False)
    for kenar in ["left", "bottom"]:
        ax.spines[kenar].set_color(EKSEN_RENGI)
    ax.tick_params(colors=IKINCIL_YAZI, labelsize=10)
    ax.grid(axis=izgara_ekseni, color=IZGARA_RENGI, linewidth=0.8)
    ax.set_axisbelow(True)


def _basliklariYaz(ax, baslik, alt_baslik):
    ax.set_title(baslik, loc="left", fontsize=14, fontweight="bold",
                 color=YAZI_RENGI, pad=24)
    ax.text(0, 1.02, alt_baslik, transform=ax.transAxes,
            fontsize=10, color=IKINCIL_YAZI, va="bottom")


def urunGelirGrafigi(satis_df):
    bosVeriKontrolu(satis_df, "Ürün gelir grafiği")
    ozet = urunBazindaOzet(satis_df).sort_values("toplam")
    konumlar = np.arange(len(ozet))

    fig, ax = plt.subplots(figsize=(9, 5), facecolor=ZEMIN)
    cubuklar = ax.barh(konumlar, ozet["toplam"].to_numpy(), color=ANA_RENK,
                       height=0.6, edgecolor=ZEMIN, linewidth=2)
    ax.set_yticks(konumlar, ozet["etiket"].tolist())
    ax.bar_label(cubuklar, labels=[f"{d:,.1f} TL".replace(",", ".") for d in ozet["toplam"]],
                 padding=6, fontsize=10, color=YAZI_RENGI)

    _eksenleriDuzenle(ax, "x")
    ax.xaxis.set_major_formatter(TL_FORMAT)
    ax.set_xlim(0, ozet["toplam"].max() * 1.18)
    ax.set_xlabel("Toplam gelir (TL)", color=IKINCIL_YAZI)
    ax.set_ylabel("Ürün", color=IKINCIL_YAZI)
    _basliklariYaz(ax, "Grafik 1 — Ürünlere göre toplam gelir",
                   f"Tüm satışlar, {len(satis_df)} satış işlemi · büyükten küçüğe")
    fig.tight_layout()
    return fig


def kategoriPastaGrafigi(satis_df):
    bosVeriKontrolu(satis_df, "Kategori pasta grafiği")
    gelirler = satis_df.groupby("kategori")["toplam"].sum()
    renkler = [SERI_RENKLERI[i % len(SERI_RENKLERI)] for i in range(len(gelirler))]
    gelirler_sirali = gelirler.sort_values(ascending=False)
    renk_eslesmesi = dict(zip(gelirler.index, renkler))
    sirali_renkler = [renk_eslesmesi[k] for k in gelirler_sirali.index]
    toplam = gelirler_sirali.sum()

    fig, ax = plt.subplots(figsize=(9, 5.5), facecolor=ZEMIN)
    dilimler, _, yuzdeler = ax.pie(
        gelirler_sirali.values,
        colors=sirali_renkler,
        autopct="%1.1f%%",
        pctdistance=0.72,
        startangle=90,
        counterclock=False,
        wedgeprops={"edgecolor": ZEMIN, "linewidth": 2},
        textprops={"fontsize": 11, "fontweight": "bold"},
    )
    for yazi, renk in zip(yuzdeler, sirali_renkler):
        yazi.set_color("#0b0b0b" if renk == "#f2a600" else "#ffffff")

    etiketler = [f"{k} — {v:,.1f} TL".replace(",", ".") for k, v in gelirler_sirali.items()]
    ax.legend(dilimler, etiketler, title="Kategori", loc="center left",
              bbox_to_anchor=(1.0, 0.5), frameon=False,
              labelcolor=YAZI_RENGI, title_fontproperties={"weight": "bold"})
    ax.axis("equal")
    _basliklariYaz(ax, "Grafik 2 — Kategorilere göre gelir dağılımı",
                   f"Toplam gelir içindeki pay · toplam {toplam:,.1f} TL".replace(",", "."))
    fig.tight_layout()
    return fig


def gunlukSatisGrafigi(satis_df):
    bosVeriKontrolu(satis_df, "Günlük satış grafiği")
    gunluk = satis_df.groupby(satis_df["tarih"].dt.normalize())["toplam"].sum().sort_index()

    fig, ax = plt.subplots(figsize=(9, 5), facecolor=ZEMIN)
    ax.plot(gunluk.index, gunluk.values, color=ANA_RENK, linewidth=2,
            marker="o", markersize=8, markerfacecolor=ANA_RENK,
            markeredgecolor=ZEMIN, markeredgewidth=2)

    en_yuksek_gun = gunluk.idxmax()
    ax.annotate(f"En yüksek: {gunluk.max():,.1f} TL".replace(",", "."),
                xy=(en_yuksek_gun, gunluk.max()), xytext=(0, 12),
                textcoords="offset points", ha="center",
                fontsize=10, color=YAZI_RENGI)

    _eksenleriDuzenle(ax, "y")
    ax.yaxis.set_major_formatter(TL_FORMAT)
    ax.set_ylim(0, gunluk.max() * 1.2)
    ax.margins(x=0.06)
    ax.xaxis.set_major_locator(mdates.DayLocator())
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%d.%m.%Y"))
    ax.set_xlabel("Tarih", color=IKINCIL_YAZI)
    ax.set_ylabel("Günlük gelir (TL)", color=IKINCIL_YAZI)
    _basliklariYaz(ax, "Grafik 3 — Günlük satış performansı",
                   "Her gün yapılan satışların toplam geliri")
    fig.autofmt_xdate(rotation=0, ha="center")
    fig.tight_layout()
    return fig


def grafikleriGoster(satis_df):
    bosVeriKontrolu(satis_df, "Grafikler")
    urunGelirGrafigi(satis_df)
    kategoriPastaGrafigi(satis_df)
    gunlukSatisGrafigi(satis_df)
    plt.show()
