import type { NushaDurumu, Odunc, RezervasyonDurumu } from './tipler';

export function tarihBicimle(iso: string): string {
  return new Date(iso).toLocaleDateString('tr-TR');
}

export function gecikmisMi(odunc: Odunc): boolean {
  return odunc.durum === 'aktif' && new Date(odunc.sonIadeTarihi) < new Date();
}

export const NUSHA_ETIKETLERI: Record<NushaDurumu, string> = {
  rafta: 'Rafta',
  oduncte: 'Ödünçte',
  kayip: 'Kayıp',
};

export const REZERVASYON_ETIKETLERI: Record<RezervasyonDurumu, string> = {
  bekliyor: 'Sırada bekliyor',
  hazir: 'Hazır, kütüphaneden alabilirsiniz',
  iptal: 'İptal edildi',
  tamamlandi: 'Tamamlandı',
};
