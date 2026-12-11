# Market Analiz Sistemi

Bir marketin ürünlerini, stoklarını ve satışlarını yöneten; satış verilerini Pandas ve NumPy ile analiz edip Matplotlib ile görselleştiren konsol uygulaması.

## Özellikler

- Ürün ekleme, silme, listeleme ve stok güncelleme
- Stok kontrolüyle satış yapma (yetersiz stokta satış engellenir)
- Aynı id ile ürün eklenmesinin engellenmesi
- Pandas ile satış analizi: toplam gelir, toplam adet, en çok satan ürün, en çok gelir getiren ürün, kategori gelirleri, 150 TL üzerindeki satışlar, stoğu azalan ürünler
- NumPy ile istatistik: ortalama, medyan, en yüksek, en düşük, standart sapma, varyans, ortalamanın üzerindeki satış sayısı
- Matplotlib grafikleri: ürünlere göre gelir (çubuk), kategori payları (pasta), günlük gelir (çizgi)
- Satış raporunu `satis_raporu.csv` olarak kaydetme ve tekrar okuyarak doğrulama

## Kurulum

```bash
pip install -r requirements.txt
```

## Çalıştırma

```bash
python main.py
```

Program örnek ürün ve satış verileriyle başlar ve aşağıdaki menüyü gösterir:

```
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
```

## Testler

```bash
python test_proje.py
```

Test dosyası ödevdeki 11. maddenin tüm kontrollerini yapar: ürün, kategori ve satış sayıları; yetersiz stok; negatif fiyat ve miktar; aynı ID; satış yokken analiz; Pandas ve NumPy sonuçlarının düz Python hesaplarıyla karşılaştırılması; üç grafiğin değerleri; CSV kaydı. Her kontrol için `GEÇTİ` / `KALDI` yazar. Test sırasında oluşan dosyalar geçici bir klasöre yazılır ve test bitince silinir.

## Proje yapısı

```
market-analiz-sistemi/
├── main.py            Konsol menüsü ve örnek veriler
├── urun.py            Urun sınıfı
├── satis.py           Satis sınıfı (stok kontrolü, toplam tutar)
├── market.py          Market sınıfı (ürün ve satış listeleri)
├── analiz.py          DataFrame dönüşümleri, Pandas/NumPy analizleri, CSV kaydı
├── grafikler.py       Matplotlib grafikleri
├── test_proje.py      Proje test kontrolleri
├── satis_raporu.csv   Menüden oluşturulan satış raporu
├── requirements.txt   Gerekli kütüphaneler
├── .gitignore
└── README.md
```

## Kullanılan teknolojiler

- Python 3
- Pandas
- NumPy
- Matplotlib
