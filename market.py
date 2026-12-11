from satis import Satis


class Market:
    def __init__(self, ad):
        self.ad = ad
        self.urunler = []
        self.satislar = []

    def urunEkle(self, urun):
        if self.urunBul(urun.urun_id) is not None:
            raise ValueError(f"{urun.urun_id} id'li ürün zaten var.")
        self.urunler.append(urun)

    def urunSil(self, urun_id):
        if self.urunBul(urun_id) is None:
            raise ValueError(f"{urun_id} id'li urun bulunamadi")
        self.urunler.remove(self.urunBul(urun_id))

    def urunBul(self, urun_id):
        for urun in self.urunler:
            if urun.urun_id == urun_id:
                return urun
        return None

    def urunleriListele(self):
        for urun in self.urunler:
            print(urun.urunBilgileriniGetir())

    def satisYap(self, urun_id, adet, tarih):
        urun = self.urunBul(urun_id)
        if urun is None:
            raise ValueError(f"{urun_id} id'li urun bulunamadi")
        satis_id = len(self.satislar) + 1
        satis = Satis(satis_id, urun, adet, tarih)
        self.satislar.append(satis)
        return satis

    def satislariListele(self):
        if not self.satislar:
            print("Henuz satis yapilmadi.")
            return
        for satis in self.satislar:
            print(satis.satisBilgileriniGetir())

    def stokGuncelle(self, urun_id, miktar):
        urun = self.urunBul(urun_id)
        if urun is None:
            raise ValueError(f"{urun_id} id'li urun bulunamadi")
        if urun.stok + miktar < 0:
            raise ValueError(
                f"Stok eksiye dusemez: {urun.ad} stogu {urun.stok}, istenen degisim {miktar}"
            )
        urun.stokGuncelle(miktar)
