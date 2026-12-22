// Sunucunun döndürdüğü JSON'un TypeScript karşılıkları.

export type Rol = 'uye' | 'kutuphaneci';

export interface Kullanici {
  id: number;
  kullaniciAdi: string;
  rol: Rol;
}

export interface KitapGirdi {
  baslik: string;
  yazar: string;
  isbn: string;
  yayinYili: number;
  kategori: string;
}

export interface Kitap extends KitapGirdi {
  id: number;
  raftaSayisi: number;
}

export type NushaDurumu = 'rafta' | 'oduncte' | 'kayip';

export interface Nusha {
  id: number;
  kitapId: number;
  barkod: string;
  durum: NushaDurumu;
}

export interface NushaPanel extends Nusha {
  kitapBasligi: string;
  aktifOduncId: number | null;
}

export interface KitapDetay extends Kitap {
  musaitSayisi: number;
  nushalar: Nusha[];
}

export interface Odunc {
  id: number;
  nushaId: number;
  kullaniciId: number;
  kullaniciAdi: string;
  kitapId: number;
  kitapBasligi: string;
  barkod: string;
  alisTarihi: string;
  sonIadeTarihi: string;
  iadeTarihi: string | null;
  durum: 'aktif' | 'iade_edildi';
  uzatildi: boolean;
}

export type RezervasyonDurumu = 'bekliyor' | 'hazir' | 'iptal' | 'tamamlandi';

export interface Rezervasyon {
  id: number;
  kitapId: number;
  kullaniciId: number;
  kitapBasligi: string;
  olusturmaZamani: string;
  durum: RezervasyonDurumu;
}
