// Sunucuyla konuşan tek yer: bütün istekler istekGonder'den geçer.

const API_ADRESI = import.meta.env.VITE_API_URL ?? 'http://127.0.0.1:8000';

/** Token'lı bir istek 401 aldığında yayılır; OturumProvider dinleyip çıkış yapar. */
export const OTURUM_BITTI = 'oturum-bitti';

/** http(s) adresini ws(s) yapar; "/api" gibi göreli bir adres de olabilir. */
export function wsAdresi(yol: string): string {
  const url = new URL(API_ADRESI + yol, window.location.href);
  url.protocol = url.protocol.replace('http', 'ws');
  return url.href;
}

export class ApiHatasi extends Error {
  durum: number;

  constructor(durum: number, mesaj: string) {
    super(mesaj);
    this.durum = durum;
  }
}

interface IstekSecenekleri {
  metot?: 'GET' | 'POST' | 'PUT' | 'DELETE';
  /** Nesne JSON olarak, URLSearchParams form olarak gönderilir. */
  govde?: object;
  token?: string | null;
  signal?: AbortSignal;
}

export async function istekGonder<T>(
  yol: string,
  { metot = 'GET', govde, token, signal }: IstekSecenekleri = {},
): Promise<T> {
  const basliklar: Record<string, string> = {};
  if (token) basliklar.Authorization = `Bearer ${token}`;

  let icerik: string | URLSearchParams | undefined;
  if (govde instanceof URLSearchParams) {
    icerik = govde;
  } else if (govde) {
    basliklar['Content-Type'] = 'application/json';
    icerik = JSON.stringify(govde);
  }

  let cevap: Response;
  try {
    cevap = await fetch(API_ADRESI + yol, {
      method: metot,
      headers: basliklar,
      body: icerik,
      signal,
    });
  } catch (hata) {
    if (signal?.aborted) throw hata;
    throw new ApiHatasi(0, 'Sunucuya ulaşılamadı. Çalıştığından emin olun.');
  }

  if (!cevap.ok) {
    if (cevap.status === 401 && token) {
      window.dispatchEvent(new Event(OTURUM_BITTI));
    }
    throw new ApiHatasi(cevap.status, await hataMesajiniOku(cevap));
  }
  // 204 No Content cevabının gövdesi yoktur.
  return (cevap.status === 204 ? undefined : await cevap.json()) as T;
}

async function hataMesajiniOku(cevap: Response): Promise<string> {
  const govde: unknown = await cevap.json().catch(() => null);
  if (typeof govde === 'object' && govde !== null && 'detail' in govde) {
    // 422'de detail bir listedir; yalnız metin olanı doğrudan gösterilir.
    if (typeof govde.detail === 'string') return govde.detail;
  }
  return cevap.status === 422
    ? 'Girilen bilgiler geçersiz, alanları kontrol edin.'
    : `Beklenmeyen bir hata oluştu (${cevap.status}).`;
}

export function hataMetni(hata: unknown): string {
  return hata instanceof Error ? hata.message : 'Beklenmeyen bir hata oluştu.';
}
