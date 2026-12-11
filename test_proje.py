import io
import sys
import math
import tempfile
import statistics
import contextlib
from pathlib import Path

PROJE = Path(__file__).resolve().parent
GECICI = tempfile.TemporaryDirectory()
CIKTI = Path(GECICI.name)
sys.path.insert(0, str(PROJE))

import matplotlib
matplotlib.use("Agg")

from urun import Urun
from market import Market
import main as m
import analiz as a
import grafikler as g

sonuclar = []


def kontrol(ad, kosul, detay=""):
    sonuclar.append((ad, bool(kosul)))
    print(f"[{'GEÇTİ' if kosul else 'KALDI'}] {ad}" + (f"  ->  {detay}" if detay else ""))


def hataBekle(fonk):
    try:
        fonk()
    except ValueError as h:
        return str(h)
    return None


market = Market("Test")
m.ornekVerileriYukle(market)

kontrol("1. En az 10 farklı ürün", len({u.urun_id for u in market.urunler}) >= 10,
        f"{len(market.urunler)} ürün")
kategoriler = {u.kategori for u in market.urunler}
kontrol("2. En az 3 farklı kategori", len(kategoriler) >= 3, f"{len(kategoriler)}: {sorted(kategoriler)}")
kontrol("3. En az 30 satış", len(market.satislar) >= 30, f"{len(market.satislar)} satış")

zeytin = market.urunBul(9)
once = (zeytin.stok, len(market.satislar))
h = hataBekle(lambda: market.satisYap(9, 999, "2026-12-11"))
kontrol("4. Yetersiz stokla satış engelleniyor",
        h and (zeytin.stok, len(market.satislar)) == once, h)

h1 = hataBekle(lambda: market.urunEkle(Urun(50, "X", "Y", -5, 10)))
h2 = hataBekle(lambda: market.urunEkle(Urun(51, "X", "Y", 0, 10)))
h3 = hataBekle(lambda: market.urunEkle(Urun(52, "X", "Y", 10, -3)))
h4 = hataBekle(lambda: market.satisYap(1, -2, "2026-12-11"))
h5 = hataBekle(lambda: market.satisYap(1, 0, "2026-12-11"))
h6 = hataBekle(lambda: market.stokGuncelle(9, -999))
kontrol("5a. Negatif fiyat reddediliyor", h1, h1)
kontrol("5b. Sıfır fiyat reddediliyor", h2, h2)
kontrol("5c. Negatif stok reddediliyor", h3, h3)
kontrol("5d. Negatif satış miktarı reddediliyor", h4, h4)
kontrol("5e. Sıfır satış miktarı reddediliyor", h5, h5)
kontrol("5f. Stoğu eksiye düşüren güncelleme reddediliyor", h6, h6)
kontrol("5g. Reddedilen ürünler listeye eklenmedi",
        all(market.urunBul(i) is None for i in (50, 51, 52)))

urun_sayisi = len(market.urunler)
h = hataBekle(lambda: market.urunEkle(Urun(1, "Armut", "Meyve", 30, 10)))
kontrol("6. Aynı ID ile ürün eklenemiyor",
        h and len(market.urunler) == urun_sayisi and market.urunBul(1).ad == "Elma", h)

bos = Market("Boş")
bos.urunEkle(Urun(1, "Elma", "Meyve", 25.5, 100))
cikti = io.StringIO()
hata = None
try:
    with contextlib.redirect_stdout(cikti):
        m.pandasAnaliziMenu(bos)
        m.numpyAnaliziMenu(bos)
        m.grafiklerMenu(bos)
        m.csvKaydetMenu(bos)
except Exception as e:
    hata = repr(e)
yazilan = cikti.getvalue()
kontrol("7. Satış yokken analizler çökmüyor ve uyarı veriyor",
        hata is None and yazilan.count("Henüz satış yapılmadı") == 4,
        hata or yazilan.splitlines()[0])

satislar = market.satislar
tutarlar = [s.adet * s.birim_fiyat for s in satislar]
df = a.satislariDataFrameYap(market)
udf = a.urunleriDataFrameYap(market)

beklenen_gelir = sum(tutarlar)
beklenen_adet = sum(s.adet for s in satislar)
urun_adet, urun_gelir, kat_gelir = {}, {}, {}
for s, t in zip(satislar, tutarlar):
    urun_adet[s.urun.ad] = urun_adet.get(s.urun.ad, 0) + s.adet
    urun_gelir[s.urun.ad] = urun_gelir.get(s.urun.ad, 0) + t
    kat_gelir[s.urun.kategori] = kat_gelir.get(s.urun.kategori, 0) + t
en_cok = max(urun_adet, key=urun_adet.get)
en_gelir = max(urun_gelir, key=urun_gelir.get)
ustu_150 = sorted(s.satis_id for s, t in zip(satislar, tutarlar) if t > 150)
az_stok = sorted(u.ad for u in market.urunler if u.stok < 10)

kontrol("8a. Pandas toplam gelir", math.isclose(a.toplamGelir(df), beklenen_gelir), f"{beklenen_gelir}")
kontrol("8b. Pandas toplam adet", a.toplamSatilanAdet(df) == beklenen_adet, f"{beklenen_adet}")
kontrol("8c. Pandas en çok satan", a.enCokSatanUrun(df)[0] == en_cok, f"{en_cok} ({urun_adet[en_cok]} adet)")
kontrol("8d. Pandas en çok gelir", a.enFazlaGelirGetirenUrun(df)[0] == en_gelir,
        f"{en_gelir} ({urun_gelir[en_gelir]} TL)")
kg = a.kategoriyeGoreGelir(df)
kontrol("8e. Pandas kategori gelirleri",
        all(math.isclose(kg[k], v) for k, v in kat_gelir.items()) and len(kg) == len(kat_gelir),
        dict(kg.round(2)))
kontrol("8f. Pandas 150 TL üzeri satışlar",
        sorted(a.esikUzeriSatislar(df)["satis_id"]) == ustu_150, f"{len(ustu_150)} satış")
kontrol("8g. Pandas stoğu 10'un altında",
        sorted(a.stoguAzalanUrunler(udf)["ad"]) == az_stok, az_stok)

ist = a.tutarIstatistikleri(a.satisTutarlariDizisi(df))
ort = statistics.mean(tutarlar)
kontrol("8h. NumPy ortalama", math.isclose(ist["ortalama"], ort), f"{ort:.2f}")
kontrol("8i. NumPy medyan", math.isclose(ist["medyan"], statistics.median(tutarlar)),
        f"{statistics.median(tutarlar):.2f}")
kontrol("8j. NumPy en yüksek / en düşük",
        ist["en_yuksek"] == max(tutarlar) and ist["en_dusuk"] == min(tutarlar),
        f"{max(tutarlar)} / {min(tutarlar)}")
kontrol("8k. NumPy standart sapma", math.isclose(ist["standart_sapma"], statistics.pstdev(tutarlar)),
        f"{statistics.pstdev(tutarlar):.2f}")
kontrol("8l. NumPy varyans", math.isclose(ist["varyans"], statistics.pvariance(tutarlar)),
        f"{statistics.pvariance(tutarlar):.2f}")
kontrol("8m. NumPy ortalama üstü sayısı",
        ist["ortalama_ustu_sayi"] == sum(t > ort for t in tutarlar), f"{ist['ortalama_ustu_sayi']}")

f1 = g.urunGelirGrafigi(df)
ax1 = f1.axes[0]
cubuk = {t.get_text(): p.get_width() for t, p in zip(ax1.get_yticklabels(), ax1.patches)}
kontrol("9a. Grafik 1 çubukları ürün gelirleriyle aynı",
        len(cubuk) == len(urun_gelir) and all(math.isclose(cubuk[k], v) for k, v in urun_gelir.items())
        and ax1.get_title(loc="left") and ax1.get_xlabel() and ax1.get_ylabel())
f2 = g.kategoriPastaGrafigi(df)
ax2 = f2.axes[0]
yuzdeler = [float(t.get_text().rstrip("%")) for t in ax2.texts if t.get_text().endswith("%")]
kontrol("9b. Grafik 2 yüzdeleri toplamı ~100 ve açıklama var",
        abs(sum(yuzdeler) - 100) < 0.5 and len(yuzdeler) == len(kat_gelir)
        and ax2.get_legend() is not None and ax2.get_title(loc="left"), f"{yuzdeler}")
f3 = g.gunlukSatisGrafigi(df)
ax3 = f3.axes[0]
gunluk = {}
for s, t in zip(satislar, tutarlar):
    gunluk[s.tarih] = gunluk.get(s.tarih, 0) + t
y = list(ax3.lines[0].get_ydata())
kontrol("9c. Grafik 3 günlük gelirlerle aynı",
        len(y) == len(gunluk) and all(math.isclose(a_, b_) for a_, b_ in zip(y, [gunluk[k] for k in sorted(gunluk)]))
        and ax3.get_title(loc="left") and ax3.get_xlabel() and ax3.get_ylabel(), f"{len(y)} gün")
for i, f in enumerate([f1, f2, f3], 1):
    f.savefig(CIKTI / f"test_grafik{i}.png", dpi=80)
matplotlib.pyplot.close("all")

csv_yolu = CIKTI / "test_satis_raporu.csv"
okunan, dogru = a.csvKaydet(df, csv_yolu)
kontrol("10. CSV kaydedildi ve tekrar okunan veri aynı",
        csv_yolu.exists() and dogru and len(okunan) == len(satislar),
        f"{len(okunan)} satır, {len(okunan.columns)} sütun")

gecen = sum(1 for _, s in sonuclar if s)
print(f"\nSONUÇ: {gecen}/{len(sonuclar)} kontrol geçti")
GECICI.cleanup()
sys.exit(0 if gecen == len(sonuclar) else 1)
