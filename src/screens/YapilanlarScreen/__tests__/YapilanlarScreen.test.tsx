import {serverStore} from '../../../store';
import {depoBaglantisi, sayfaAdresi} from '../YapilanlarScreen';

const sunucu = (url: string, anahtar: string) => {
  (serverStore as any).servers = [{id: 'a', name: 'Depo', url}];
  (serverStore as any).getApiKey = jest.fn().mockResolvedValue(anahtar);
};
const cevap = (status: number, govde: any) => {
  (globalThis as any).fetch = jest.fn().mockResolvedValue({
    status,
    ok: status < 400,
    json: async () => govde,
  });
};

describe('Yapılanlar', () => {
  it('yalnız https Depo bağlantısını kullanır', async () => {
    sunucu('https://depo.ornek/v1', 'egm_abc');
    expect(await depoBaglantisi()).toEqual({
      kok: 'https://depo.ornek',
      anahtar: 'egm_abc',
    });
    sunucu('http://depo.ornek/v1', 'egm_abc');
    expect(await depoBaglantisi()).toBeNull();
    sunucu('https://api.ornek/v1', 'sk-baska');
    expect(await depoBaglantisi()).toBeNull();
  });

  it('bilet alır; anahtar adrese yazılmaz', async () => {
    sunucu('https://depo.ornek/v1', 'egm_abc');
    cevap(200, {ok: true, yol: '/v1/yap/bilet_1-x/'});
    const s = await sayfaAdresi();
    expect(s.adres).toBe('https://depo.ornek/v1/yap/bilet_1-x/');
    expect(s.adres).not.toContain('egm_');
    expect((globalThis as any).fetch.mock.calls[0][1].headers).toEqual({
      Authorization: 'Bearer egm_abc',
    });
  });

  it('sorunu Türkçe söyler, yabancı adrese gitmez', async () => {
    sunucu('https://depo.ornek/v1', 'egm_abc');
    cevap(404, {});
    await expect(sayfaAdresi()).rejects.toThrow('Depo’yu güncelle');
    cevap(200, {ok: true, yol: 'https://kotu.ornek/'});
    await expect(sayfaAdresi()).rejects.toThrow('Sayfa açılamadı');
    sunucu('https://depo.ornek/v1', '');
    await expect(sayfaAdresi()).rejects.toThrow('bağlı değil');
  });
});
