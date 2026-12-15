from satis import Satis
from dogrulama import tamSayiDogrula


class Market:
    def __init__(self, ad):
        self.ad = ad
        self.urunler = []
        self.satislar = []

    def urunEkle(self, urun):
        if self.urunBul(urun.urun_id) is not None:
            raise ValueError(f"{urun.urun_id} id'li ürün zaten var.")
        if any(satis.urun_id == urun.urun_id for satis in self.satislar):
            raise ValueError(
                f"{urun.urun_id} id'si silinmiş bir ürünün satış geçmişinde kullanılıyor, "
                f"başka bir id seçin."
            )
        self.urunler.append(urun)

    def urunSil(self, urun_id):
        urun = self.urunBul(urun_id)
        if urun is None:
            raise ValueError(f"{urun_id} id'li urun bulunamadi")
        self.urunler.remove(urun)

    def urunBul(self, urun_id):
        for urun in self.urunler:
            if urun.urun_id == urun_id:
                return urun
        return None

    def urunleriListele(self):
        for urun in self.urunler:
            print(urun.urunBilgileriniGetir())

    def yeniSatisId(self):
        return max((satis.satis_id for satis in self.satislar), default=0) + 1

    def satisYap(self, urun_id, adet, tarih):
        urun = self.urunBul(urun_id)
        if urun is None:
            raise ValueError(f"{urun_id} id'li urun bulunamadi")
        satis = Satis.urundenOlustur(self.yeniSatisId(), urun, adet, tarih)
        if not urun.stokKontrolu(satis.adet):
            raise ValueError(
                f"Yetersiz stok: {urun.ad} için {satis.adet} adet istendi, stokta {urun.stok} adet var."
            )
        urun.stokGuncelle(-satis.adet)
        self.satislar.append(satis)
        return satis

    def satisKaydiEkle(self, satis):
        if any(kayit.satis_id == satis.satis_id for kayit in self.satislar):
            raise ValueError(f"{satis.satis_id} id'li satis zaten var.")
        self.satislar.append(satis)

    def satislariListele(self):
        if not self.satislar:
            print("Henuz satis yapilmadi.")
            return
        for satis in self.satislar:
            print(satis.satisBilgileriniGetir())

    def stokGuncelle(self, urun_id, miktar):
        miktar = tamSayiDogrula(miktar, "Stok degisimi")
        urun = self.urunBul(urun_id)
        if urun is None:
            raise ValueError(f"{urun_id} id'li urun bulunamadi")
        if urun.stok + miktar < 0:
            raise ValueError(
                f"Stok eksiye dusemez: {urun.ad} stogu {urun.stok}, istenen degisim {miktar}"
            )
        urun.stokGuncelle(miktar)
