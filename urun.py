from dogrulama import tamSayiDogrula, fiyatDogrula, metinDogrula


class Urun:
    def __init__(self, urun_id, ad, kategori, fiyat, stok):
        urun_id = tamSayiDogrula(urun_id, "Urun id")
        ad = metinDogrula(ad, "Urun adi")
        kategori = metinDogrula(kategori, "Kategori")
        fiyat = fiyatDogrula(fiyat)
        stok = tamSayiDogrula(stok, "Stok")
        if stok < 0:
            raise ValueError(f"Stok negatif olamaz, girilen: {stok}")
        self.urun_id = urun_id
        self.ad = ad
        self.kategori = kategori
        self.fiyat = fiyat
        self.stok = stok

    def urunBilgileriniGetir(self):
        return f"{self.urun_id} - {self.ad} ({self.kategori}) | Fiyat: {self.fiyat} TL | Stok: {self.stok}"

    def stokGuncelle(self, miktar):
        self.stok += miktar

    def stokKontrolu(self, istenen_miktar):
        return self.stok >= istenen_miktar
