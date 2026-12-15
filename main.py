import math
from datetime import date, datetime

from urun import Urun
from market import Market
from analiz import (
    satislariDataFrameYap,
    urunleriDataFrameYap,
    toplamGelir,
    toplamSatilanAdet,
    enCokSatanUrun,
    enFazlaGelirGetirenUrun,
    kategoriyeGoreGelir,
    esikUzeriSatislar,
    stoguAzalanUrunler,
    satisTutarlariDizisi,
    tutarIstatistikleri,
    csvKaydet,
)
from grafikler import grafikleriGoster
from depolama import VERI_DOSYASI, VeriDosyasiHatasi, marketiKaydet, marketiYukle

MENU = """
====== MARKET YÖNETİM SİSTEMİ ======

1. Ürün ekle
2. Ürün sil
3. Ürünleri listele
4. Stok güncelle
5. Satış gerçekleştir
6. Satışları görüntüle
7. Pandas ile satış analizi
8. NumPy ile istatistiksel analiz
9. Grafikleri görüntüle
10. Satış raporunu CSV olarak kaydet
0. Çıkış
"""


ORNEK_URUNLER = [
    (1, "Elma", "Meyve", 25.5, 100),
    (2, "Muz", "Meyve", 60, 40),
    (3, "Portakal", "Meyve", 30, 80),
    (4, "Süt", "Süt Ürünleri", 40, 50),
    (5, "Peynir", "Süt Ürünleri", 180, 15),
    (6, "Yoğurt", "Süt Ürünleri", 55, 30),
    (7, "Ekmek", "Fırın", 10, 200),
    (8, "Simit", "Fırın", 15, 100),
    (9, "Zeytinyağı", "Temel Gıda", 320, 10),
    (10, "Pirinç", "Temel Gıda", 75, 40),
    (11, "Makarna", "Temel Gıda", 20, 60),
    (12, "Çay", "İçecek", 140, 20),
]

ORNEK_SATISLAR = [
    (7, 20, "2026-12-05"), (1, 5, "2026-12-05"), (4, 6, "2026-12-05"),
    (10, 2, "2026-12-05"), (12, 3, "2026-12-05"),
    (8, 15, "2026-12-06"), (5, 3, "2026-12-06"), (3, 8, "2026-12-06"),
    (11, 10, "2026-12-06"), (2, 2, "2026-12-06"),
    (7, 25, "2026-12-07"), (6, 4, "2026-12-07"), (9, 2, "2026-12-07"),
    (1, 7, "2026-12-07"), (4, 5, "2026-12-07"),
    (12, 6, "2026-12-08"), (5, 2, "2026-12-08"), (8, 12, "2026-12-08"),
    (10, 3, "2026-12-08"), (3, 6, "2026-12-08"),
    (7, 18, "2026-12-09"), (9, 3, "2026-12-09"), (2, 4, "2026-12-09"),
    (11, 8, "2026-12-09"), (6, 5, "2026-12-09"),
    (5, 4, "2026-12-10"), (1, 10, "2026-12-10"), (4, 8, "2026-12-10"),
    (12, 4, "2026-12-10"), (7, 22, "2026-12-10"),
    (9, 1, "2026-12-11"), (8, 10, "2026-12-11"),
]


def ornekVerileriYukle(market):
    for urun_id, ad, kategori, fiyat, stok in ORNEK_URUNLER:
        market.urunEkle(Urun(urun_id, ad, kategori, fiyat, stok))
    for urun_id, adet, tarih in ORNEK_SATISLAR:
        market.satisYap(urun_id, adet, tarih)


def tamSayiAl(mesaj):
    while True:
        try:
            return int(input(mesaj))
        except ValueError:
            print("Lütfen geçerli bir tam sayı girin.")


def ondalikSayiAl(mesaj):
    while True:
        try:
            deger = float(input(mesaj).replace(",", "."))
        except ValueError:
            print("Lütfen geçerli bir sayı girin.")
            continue
        if math.isfinite(deger):
            return deger
        print("Lütfen sonlu bir sayı girin (nan ve inf kabul edilmez).")


def metinAl(mesaj):
    while True:
        deger = input(mesaj).strip()
        if deger:
            return deger
        print("Bu alan boş bırakılamaz.")


def tarihAl(mesaj):
    while True:
        deger = input(mesaj).strip()
        if not deger:
            return date.today().isoformat()
        try:
            return datetime.strptime(deger, "%Y-%m-%d").date().isoformat()
        except ValueError:
            print("Tarih YYYY-AA-GG biçiminde olmalı (ör. 2026-12-11).")


def satisVarMi(market):
    if not market.satislar:
        print("Henüz satış yapılmadı, önce satış gerçekleştirin.")
        return False
    return True


def urunEkleMenu(market):
    urun_id = tamSayiAl("Ürün id: ")
    ad = metinAl("Ürün adı: ")
    kategori = metinAl("Kategori: ")
    fiyat = ondalikSayiAl("Fiyat (TL): ")
    stok = tamSayiAl("Stok miktarı: ")
    market.urunEkle(Urun(urun_id, ad, kategori, fiyat, stok))
    print(f"{ad} eklendi.")


def urunSilMenu(market):
    urun_id = tamSayiAl("Silinecek ürünün id'si: ")
    market.urunSil(urun_id)
    print(f"{urun_id} id'li ürün silindi. Geçmiş satış kayıtları korunuyor.")


def urunleriListeleMenu(market):
    if not market.urunler:
        print("Kayıtlı ürün yok.")
        return
    market.urunleriListele()


def stokGuncelleMenu(market):
    urun_id = tamSayiAl("Ürün id: ")
    miktar = tamSayiAl("Değişim miktarı (eklemek için +, düşmek için -): ")
    market.stokGuncelle(urun_id, miktar)
    print(f"Yeni stok: {market.urunBul(urun_id).stok}")


def satisYapMenu(market):
    urun_id = tamSayiAl("Ürün id: ")
    adet = tamSayiAl("Adet: ")
    tarih = tarihAl("Tarih (YYYY-AA-GG, boş bırakılırsa bugün): ")
    satis = market.satisYap(urun_id, adet, tarih)
    print("Satış gerçekleşti:", satis.satisBilgileriniGetir())


def pandasAnaliziMenu(market):
    if not satisVarMi(market):
        return
    satis_df = satislariDataFrameYap(market)
    urun_df = urunleriDataFrameYap(market)

    print("\n=== Pandas ile Satış Analizi ===")
    print(f"1) Toplam gelir: {toplamGelir(satis_df):.2f} TL")
    print(f"2) Toplam satılan adet: {toplamSatilanAdet(satis_df)}")

    urun_id, ad, adet = enCokSatanUrun(satis_df)
    print(f"3) En çok satılan ürün: {ad} (ID {urun_id}, {adet} adet)")

    urun_id, ad, gelir = enFazlaGelirGetirenUrun(satis_df)
    print(f"4) En fazla gelir getiren ürün: {ad} (ID {urun_id}, {gelir:.2f} TL)")

    print("5) Kategorilere göre toplam gelir:")
    print(kategoriyeGoreGelir(satis_df).to_string())

    print("6) 150 TL üzerindeki satışlar:")
    yuksek = esikUzeriSatislar(satis_df)
    if yuksek.empty:
        print("   Yok.")
    else:
        print(yuksek[["satis_id", "tarih", "urun_id", "urun_ad", "adet", "toplam"]].to_string(index=False))

    print("7) Stoğu 10'un altındaki ürünler:")
    azalan = stoguAzalanUrunler(urun_df)
    if azalan.empty:
        print("   Yok.")
    else:
        print(azalan[["urun_id", "ad", "stok"]].to_string(index=False))


def numpyAnaliziMenu(market):
    if not satisVarMi(market):
        return
    tutarlar = satisTutarlariDizisi(satislariDataFrameYap(market))
    ist = tutarIstatistikleri(tutarlar)

    print("\n=== NumPy ile İstatistiksel Analiz ===")
    print("Satış tutarları:", tutarlar)
    print(f"Ortalama satış tutarı      : {ist['ortalama']:>10.2f} TL")
    print(f"Medyan satış tutarı        : {ist['medyan']:>10.2f} TL")
    print(f"En yüksek satış tutarı     : {ist['en_yuksek']:>10.2f} TL")
    print(f"En düşük satış tutarı      : {ist['en_dusuk']:>10.2f} TL")
    print(f"Standart sapma             : {ist['standart_sapma']:>10.2f} TL")
    print(f"Varyans                    : {ist['varyans']:>10.2f}")
    print(f"Ortalamanın üzerindeki satış sayısı: {ist['ortalama_ustu_sayi']} / {len(tutarlar)}")


def grafiklerMenu(market):
    if not satisVarMi(market):
        return
    print("Grafikler açılıyor, devam etmek için grafik pencerelerini kapatın.")
    grafikleriGoster(satislariDataFrameYap(market))


def csvKaydetMenu(market):
    if not satisVarMi(market):
        return
    okunan, dogru, mesaj = csvKaydet(satislariDataFrameYap(market))
    print("Satış raporu satis_raporu.csv dosyasına kaydedildi.")
    if okunan is not None:
        print("Dosyadan tekrar okunan veriler:")
        print(okunan.to_string(index=False))
    if dogru:
        print("Kontrol:", mesaj)
    else:
        print("Kontrol başarısız:", mesaj)


VERIYI_DEGISTIREN_SECIMLER = {"1", "2", "4", "5"}


def marketiHazirla(dosya_yolu=VERI_DOSYASI):
    market = marketiYukle(dosya_yolu)
    if market is not None:
        print(f"Kayıtlı veriler yüklendi: {len(market.urunler)} ürün, {len(market.satislar)} satış.")
        return market
    market = Market("Bizim Market")
    ornekVerileriYukle(market)
    marketiKaydet(market, dosya_yolu)
    print(f"Kayıtlı veri bulunamadı, örnek veriler yüklendi ve {dosya_yolu.name} dosyasına kaydedildi.")
    return market


ISLEMLER = {
    "1": urunEkleMenu,
    "2": urunSilMenu,
    "3": urunleriListeleMenu,
    "4": stokGuncelleMenu,
    "5": satisYapMenu,
    "6": lambda market: market.satislariListele(),
    "7": pandasAnaliziMenu,
    "8": numpyAnaliziMenu,
    "9": grafiklerMenu,
    "10": csvKaydetMenu,
}


def main():
    try:
        market = marketiHazirla()
    except (VeriDosyasiHatasi, OSError) as hata:
        print("Veriler yüklenemedi:", hata)
        print(f"{VERI_DOSYASI.name} dosyasını düzeltin ya da silip programı yeniden başlatın.")
        return

    while True:
        print(MENU)
        secim = input("Seçiminiz: ").strip()
        if secim == "0":
            print("Çıkış yapılıyor. İyi günler!")
            break
        islem = ISLEMLER.get(secim)
        if islem is None:
            print("Geçersiz seçim, 0-10 arasında bir sayı girin.")
            continue
        try:
            islem(market)
        except (ValueError, OSError) as hata:
            print("Hata:", hata)
        else:
            if secim in VERIYI_DEGISTIREN_SECIMLER:
                try:
                    marketiKaydet(market)
                except OSError as hata:
                    print("Uyarı: değişiklikler dosyaya kaydedilemedi:", hata)
        input("\nDevam etmek için Enter'a basın...")


if __name__ == "__main__":
    main()
