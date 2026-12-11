class Satis:
    def __init__(self, satis_id, urun, adet, tarih):
        if adet <= 0:
            raise ValueError("Satis adedi 0'dan buyuk olmali.")
        if not urun.stokKontrolu(adet):
            raise ValueError(
                f"Yetersiz stok: {urun.ad} için {adet} adet istendi, stokta {urun.stok} adet var."
            )

        self.satis_id = satis_id
        self.urun = urun
        self.adet = adet
        self.tarih = tarih
        self.birim_fiyat = urun.fiyat

        urun.stokGuncelle(-adet)

    def toplamTutar(self):
        return self.adet * self.birim_fiyat

    def satisBilgileriniGetir(self):
        return (f"#{self.satis_id} | {self.tarih} | {self.urun.ad} | "
                f"{self.adet} adet x {self.birim_fiyat} TL = {self.toplamTutar()} TL")
