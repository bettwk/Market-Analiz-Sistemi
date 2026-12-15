from dogrulama import tamSayiDogrula, fiyatDogrula, metinDogrula, tarihDogrula


class Satis:
    def __init__(self, satis_id, urun_id, urun_ad, kategori, adet, birim_fiyat, tarih):
        adet = tamSayiDogrula(adet, "Satis adedi")
        if adet <= 0:
            raise ValueError("Satis adedi 0'dan buyuk olmali.")
        self.satis_id = tamSayiDogrula(satis_id, "Satis id")
        self.urun_id = tamSayiDogrula(urun_id, "Urun id")
        self.urun_ad = metinDogrula(urun_ad, "Urun adi")
        self.kategori = metinDogrula(kategori, "Kategori")
        self.adet = adet
        self.birim_fiyat = fiyatDogrula(birim_fiyat, "Birim fiyat")
        self.tarih = tarihDogrula(tarih)

    @classmethod
    def urundenOlustur(cls, satis_id, urun, adet, tarih):
        return cls(satis_id, urun.urun_id, urun.ad, urun.kategori, adet, urun.fiyat, tarih)

    def toplamTutar(self):
        return self.adet * self.birim_fiyat

    def satisBilgileriniGetir(self):
        return (f"#{self.satis_id} | {self.tarih} | {self.urun_ad} (ID {self.urun_id}) | "
                f"{self.adet} adet x {self.birim_fiyat} TL = {self.toplamTutar()} TL")
