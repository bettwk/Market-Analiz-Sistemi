# Market Analiz Sistemi

Bir marketin ürünlerini, stoklarını ve satışlarını yöneten; satış verilerini Pandas ve NumPy ile analiz edip Matplotlib ile görselleştiren konsol uygulaması.

## Özellikler

- Ürün ekleme, silme, listeleme ve stok güncelleme
- Stok kontrolüyle satış yapma (yetersiz stokta satış engellenir)
- Aynı id ile ürün eklenmesinin engellenmesi
- Ürün, stok ve satış verilerinin `market_verisi.json` dosyasında saklanması: her değişiklikten sonra kaydedilir, program açılırken geri yüklenir
- Satış kayıtları satış anındaki ürün ID'si, adı, kategorisi ve fiyatını kendisi saklar; ürün silmek geçmiş raporları değiştirmez
- Fiyat doğrulaması `math.isfinite()` ile yapılır: `nan`, `inf` ve `-inf` reddedilir
- Pandas ile satış analizi: toplam gelir, toplam adet, en çok satan ürün, en çok gelir getiren ürün, kategori gelirleri, 150 TL üzerindeki satışlar, stoğu azalan ürünler. Ürün bazlı gruplama ürün ID'si üzerinden yapılır, ürün adı yalnızca etiket olarak kullanılır
- NumPy ile istatistik: ortalama, medyan, en yüksek, en düşük, standart sapma, varyans, ortalamanın üzerindeki satış sayısı
- Matplotlib grafikleri: ürünlere göre gelir (çubuk), kategori payları (pasta), günlük gelir (çizgi)
- Analiz ve grafik fonksiyonları boş veride uygun sonuç (0 ya da boş tablo) döndürür veya açıklayıcı bir `BosVeriHatasi` verir
- Satış raporunu `satis_raporu.csv` olarak kaydetme ve tekrar okuyup bütün sütunları ve veri türlerini karşılaştırarak doğrulama

## Kurulum

```bash
pip install -r requirements.txt
```

## Çalıştırma

```bash
python main.py
```

İlk açılışta `market_verisi.json` yoksa program örnek ürün ve satış verilerini yükleyip bu dosyaya kaydeder. Sonraki açılışlarda veriler dosyadan geri yüklenir. Baştan başlamak için dosyayı silmek yeterlidir. Program aşağıdaki menüyü gösterir:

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

Test dosyası ödevdeki 11. maddenin tüm kontrollerini yapar: ürün, kategori ve satış sayıları; yetersiz stok; negatif fiyat ve miktar; aynı ID; satış yokken analiz; Pandas ve NumPy sonuçlarının düz Python hesaplarıyla karşılaştırılması; üç grafiğin değerleri; CSV kaydı. Ayrıca düzeltmeleri de kontrol eder: JSON'a kaydedip geri yükleme, bozuk ve eksik dosyalar, aynı adlı farklı ürünlerin ID ile ayrı gruplanması, ürün silmenin geçmiş raporları etkilememesi, boş veride fonksiyonların davranışı, `nan`/`inf` fiyatlar ve CSV'de her sütundaki değişikliğin ve tür bozulmasının yakalanması. Her kontrol için `GEÇTİ` / `KALDI` yazar. Test sırasında oluşan dosyalar geçici bir klasöre yazılır ve test bitince silinir.

## Proje yapısı

```
market-analiz-sistemi/
├── main.py            Konsol menüsü, örnek veriler, açılışta yükleme ve kayıt
├── urun.py            Urun sınıfı
├── satis.py           Satis sınıfı (satış anındaki ürün bilgileri, toplam tutar)
├── market.py          Market sınıfı (ürün ve satış listeleri, stok kontrolü)
├── dogrulama.py       Ortak doğrulamalar (tam sayı, sonlu fiyat, metin, tarih)
├── depolama.py        Verilerin market_verisi.json dosyasına kaydı ve geri yüklenmesi
├── analiz.py          DataFrame dönüşümleri, Pandas/NumPy analizleri, CSV kaydı ve doğrulaması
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
