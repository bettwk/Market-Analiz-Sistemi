import io
import sys
import json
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
from satis import Satis
from market import Market
import main as m
import analiz as a
import grafikler as g
import depolama as d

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


def hataTuru(fonk):
    try:
        fonk()
    except Exception as h:
        return type(h)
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
urun_adet, urun_gelir, kat_gelir, urun_adlari = {}, {}, {}, {}
for s, t in zip(satislar, tutarlar):
    urun_adet[s.urun_id] = urun_adet.get(s.urun_id, 0) + s.adet
    urun_gelir[s.urun_id] = urun_gelir.get(s.urun_id, 0) + t
    kat_gelir[s.kategori] = kat_gelir.get(s.kategori, 0) + t
    urun_adlari[s.urun_id] = s.urun_ad
en_cok = max(urun_adet, key=urun_adet.get)
en_gelir = max(urun_gelir, key=urun_gelir.get)
ustu_150 = sorted(s.satis_id for s, t in zip(satislar, tutarlar) if t > 150)
az_stok = sorted(u.ad for u in market.urunler if u.stok < 10)

kontrol("8a. Pandas toplam gelir", math.isclose(a.toplamGelir(df), beklenen_gelir), f"{beklenen_gelir}")
kontrol("8b. Pandas toplam adet", a.toplamSatilanAdet(df) == beklenen_adet, f"{beklenen_adet}")
kontrol("8c. Pandas en çok satan", a.enCokSatanUrun(df) == (en_cok, urun_adlari[en_cok], urun_adet[en_cok]),
        f"{urun_adlari[en_cok]} ({urun_adet[en_cok]} adet)")
sonuc_gelir = a.enFazlaGelirGetirenUrun(df)
kontrol("8d. Pandas en çok gelir",
        sonuc_gelir[:2] == (en_gelir, urun_adlari[en_gelir]) and math.isclose(sonuc_gelir[2], urun_gelir[en_gelir]),
        f"{urun_adlari[en_gelir]} ({urun_gelir[en_gelir]} TL)")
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
        len(cubuk) == len(urun_gelir)
        and all(math.isclose(cubuk[urun_adlari[k]], v) for k, v in urun_gelir.items())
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
okunan, dogru, _ = a.csvKaydet(df, csv_yolu)
kontrol("10. CSV kaydedildi ve tekrar okunan veri aynı",
        csv_yolu.exists() and dogru and len(okunan) == len(satislar),
        f"{len(okunan)} satır, {len(okunan.columns)} sütun")

print("\n--- Düzeltme kontrolleri ---")


def urunOzeti(mk):
    return [(u.urun_id, u.ad, u.kategori, u.fiyat, u.stok) for u in mk.urunler]


def satisOzeti(mk):
    return [(s.satis_id, s.urun_id, s.urun_ad, s.kategori, s.adet, s.birim_fiyat, s.tarih) for s in mk.satislar]


veri_yolu = CIKTI / "market_verisi.json"
d.marketiKaydet(market, veri_yolu)
yuklenen = d.marketiYukle(veri_yolu)
kontrol("11a. Ürün, stok ve satışlar JSON'a kaydedilip aynen geri yükleniyor",
        yuklenen is not None and urunOzeti(yuklenen) == urunOzeti(market)
        and satisOzeti(yuklenen) == satisOzeti(market) and yuklenen.ad == market.ad,
        f"{len(yuklenen.urunler)} ürün, {len(yuklenen.satislar)} satış")
kontrol("11b. Yüklenen veriden oluşan rapor aynı",
        a.satislariDataFrameYap(yuklenen).equals(df))
yeni = yuklenen.satisYap(7, 1, "2026-12-12")
kontrol("11c. Yüklenen markette satış yapılabiliyor, yeni satış id'si benzersiz",
        yeni.satis_id == len(market.satislar) + 1 and yuklenen.urunBul(7).stok == market.urunBul(7).stok - 1)
kontrol("11d. Dosya yoksa yükleme None döndürüyor", d.marketiYukle(CIKTI / "olmayan.json") is None)
bozuk_yol = CIKTI / "bozuk.json"
bozuk_yol.write_text("{bozuk", encoding="utf-8")
kontrol("11e. Bozuk JSON açıklayıcı hata veriyor",
        hataTuru(lambda: d.marketiYukle(bozuk_yol)) is d.VeriDosyasiHatasi, hataBekle(lambda: d.marketiYukle(bozuk_yol)))
nan_veri = d.marketiSozlugeCevir(market)
nan_veri["urunler"][0]["fiyat"] = float("nan")
nan_yol = CIKTI / "nan.json"
nan_yol.write_text(json.dumps(nan_veri), encoding="utf-8")
h = hataBekle(lambda: d.marketiYukle(nan_yol))
kontrol("11f. Dosyadaki NaN fiyat reddediliyor", h and "sonlu" in h, h)

def eksikAlanliYukle():
    eksik = d.marketiSozlugeCevir(market)
    del eksik["satislar"][0]["urun_ad"]
    return d.sozluktenMarketOlustur(eksik)
h = hataBekle(eksikAlanliYukle)
kontrol("11g. Eksik alanlı kayıt reddediliyor", h and "urun_ad" in h, h)

ikiz = Market("İkiz")
ikiz.urunEkle(Urun(1, "Elma", "Meyve", 10, 100))
ikiz.urunEkle(Urun(2, "Elma", "Meyve", 20, 100))
ikiz.urunEkle(Urun(3, "Armut", "Meyve", 5, 100))
ikiz.satisYap(1, 6, "2026-12-01")
ikiz.satisYap(2, 5, "2026-12-01")
ikiz.satisYap(3, 8, "2026-12-02")
ikiz_df = a.satislariDataFrameYap(ikiz)
kontrol("12a. Aynı adlı farklı ürünler ayrı sayılıyor (en çok satan)",
        a.enCokSatanUrun(ikiz_df) == (3, "Armut", 8), a.enCokSatanUrun(ikiz_df))
kontrol("12b. Aynı adlı farklı ürünler ayrı sayılıyor (en çok gelir)",
        a.enFazlaGelirGetirenUrun(ikiz_df) == (2, "Elma (#2)", 100.0), a.enFazlaGelirGetirenUrun(ikiz_df))
fi = g.urunGelirGrafigi(ikiz_df)
etiketler = sorted(t.get_text() for t in fi.axes[0].get_yticklabels())
genislik = sorted(p.get_width() for p in fi.axes[0].patches)
kontrol("12c. Grafik 1 aynı adlı ürünleri ayrı çubuk olarak çiziyor",
        etiketler == ["Armut", "Elma (#1)", "Elma (#2)"] and genislik == [40.0, 60.0, 100.0], etiketler)
matplotlib.pyplot.close("all")

silme = d.marketiYukle(veri_yolu)
rapor_once = a.satislariDataFrameYap(silme)
silme.urunSil(5)
rapor_sonra = a.satislariDataFrameYap(silme)
kontrol("13a. Ürün silinince geçmiş satış raporu değişmiyor",
        rapor_once.equals(rapor_sonra) and "Peynir" in set(rapor_sonra["urun_ad"]))
kontrol("13b. Silinen ürün analizlerde ID ve adıyla kalıyor",
        5 in a.urunBazindaOzet(rapor_sonra).index
        and a.urunBazindaOzet(rapor_sonra).at[5, "urun_ad"] == "Peynir")
d.marketiKaydet(silme, veri_yolu)
tekrar = d.marketiYukle(veri_yolu)
kontrol("13c. Silme sonrası kaydedip açınca satış geçmişi korunuyor",
        tekrar.urunBul(5) is None and a.satislariDataFrameYap(tekrar).equals(rapor_once))
h = hataBekle(lambda: tekrar.urunEkle(Urun(5, "Kola", "İçecek", 30, 10)))
kontrol("13d. Silinen ürünün ID'si başka ürüne verilemiyor", h and tekrar.urunBul(5) is None, h)

bos_df = a.satislariDataFrameYap(bos)
kontrol("14a. Boş veride toplam gelir 0 ve toplam adet 0",
        a.toplamGelir(bos_df) == 0 and a.toplamSatilanAdet(bos_df) == 0)
kontrol("14b. Boş veride kategori, eşik üstü ve ürün özeti boş tablo",
        a.kategoriyeGoreGelir(bos_df).empty and a.esikUzeriSatislar(bos_df).empty
        and a.urunBazindaOzet(bos_df).empty and a.satisTutarlariDizisi(bos_df).size == 0)
bos_fonksiyonlar = {
    "enCokSatanUrun": lambda: a.enCokSatanUrun(bos_df),
    "enFazlaGelirGetirenUrun": lambda: a.enFazlaGelirGetirenUrun(bos_df),
    "tutarIstatistikleri": lambda: a.tutarIstatistikleri(a.satisTutarlariDizisi(bos_df)),
    "tutarIstatistikleri([])": lambda: a.tutarIstatistikleri([]),
    "urunGelirGrafigi": lambda: g.urunGelirGrafigi(bos_df),
    "kategoriPastaGrafigi": lambda: g.kategoriPastaGrafigi(bos_df),
    "gunlukSatisGrafigi": lambda: g.gunlukSatisGrafigi(bos_df),
}
turler = {ad: hataTuru(f) for ad, f in bos_fonksiyonlar.items()}
kontrol("14c. Boş veride sonuç üretemeyen fonksiyonlar açıklayıcı BosVeriHatasi veriyor",
        all(t is a.BosVeriHatasi for t in turler.values()),
        hataBekle(bos_fonksiyonlar["enCokSatanUrun"]))
_, bos_dogru, bos_mesaj = a.csvKaydet(bos_df, CIKTI / "bos.csv")
kontrol("14d. Boş satış raporu CSV'ye kaydedilip doğrulanıyor", bos_dogru, bos_mesaj)
kontrol("14e. Boş tablolar da doğru veri türlerinde",
        not a.semaFarklari(bos_df, a.SATIS_SEMASI)
        and not a.semaFarklari(a.urunleriDataFrameYap(Market("x")), a.URUN_SEMASI))

for i, (deger, ad) in enumerate([(float("nan"), "NaN"), (float("inf"), "sonsuz"), (float("-inf"), "eksi sonsuz")]):
    h = hataBekle(lambda: market.urunEkle(Urun(60 + i, "X", "Y", deger, 10)))
    kontrol(f"15{'abc'[i]}. {ad} fiyat reddediliyor", h and "sonlu" in h and market.urunBul(60 + i) is None, h)
h1 = hataBekle(lambda: Urun(70, "X", "Y", "10", 10))
h2 = hataBekle(lambda: Urun(71, "X", "Y", True, 10))
h3 = hataBekle(lambda: Satis(1, 1, "X", "Y", 1, float("nan"), "2026-12-01"))
kontrol("15d. Metin / bool fiyat ve NaN satış fiyatı reddediliyor", h1 and h2 and h3, h3)

dogrulama_yolu = CIKTI / "dogrulama.csv"
_, dogru, mesaj = a.csvKaydet(df, dogrulama_yolu)
kontrol("16a. Tüm sütun ve türleri karşılaştıran CSV doğrulaması geçiyor", dogru, mesaj)
orijinal = dogrulama_yolu.read_text(encoding="utf-8-sig").splitlines()


def degistirilmisDogrula(satir_no, sutun_no, yeni_deger):
    satirlar = [satir.split(",") for satir in orijinal]
    satirlar[satir_no][sutun_no] = yeni_deger
    yol = CIKTI / "degismis.csv"
    yol.write_text("\n".join(",".join(s) for s in satirlar) + "\n", encoding="utf-8-sig")
    return a.csvDogrula(df, yol)[1:]


bozulmalar = {
    "kategori değişti": (1, 4, "Meyve"),
    "urun_id değişti": (1, 2, "70"),
    "birim_fiyat değişti": (1, 6, "11.0"),
    "adet ondalıklı yazıldı": (1, 5, "20.5"),
    "tarih bozuk": (1, 1, "2026-13-40"),
    "sütun adı değişti": (0, 3, "ad"),
}
yakalanan = {ad: not degistirilmisDogrula(*arg)[0] for ad, arg in bozulmalar.items()}
kontrol("16b. CSV'de her sütundaki değişiklik ve tür bozulması yakalanıyor",
        all(yakalanan.values()), [ad for ad, y in yakalanan.items() if not y] or "hepsi yakalandı")
_, dogru_tur, mesaj_tur = a.csvDogrula(df.astype({"urun_id": "float64"}), dogrulama_yolu)
kontrol("16c. Tablonun veri türü farklıysa doğrulama başarısız", not dogru_tur, mesaj_tur)

gecen = sum(1 for _, s in sonuclar if s)
print(f"\nSONUÇ: {gecen}/{len(sonuclar)} kontrol geçti")
GECICI.cleanup()
sys.exit(0 if gecen == len(sonuclar) else 1)
