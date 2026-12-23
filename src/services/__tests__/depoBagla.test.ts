import NativeEkranYardimcisi from '../../specs/NativeEkranYardimcisi';
import {modelStore, serverStore} from '../../store';
import {baglantiCoz, depoyuBagla} from '../depoBagla';

const mockDepo = new Map<string, string>();
jest.mock('@react-native-async-storage/async-storage', () => ({
  __esModule: true,
  default: {
    getItem: jest.fn((k: string) => Promise.resolve(mockDepo.get(k) ?? null)),
    setItem: jest.fn((k: string, v: string) => {
      mockDepo.set(k, v);
      return Promise.resolve();
    }),
  },
}));
jest.mock('mobx-persist-store', () => ({
  ...jest.requireActual('mobx-persist-store'),
  isHydrated: jest.fn(() => true),
}));
jest.mock('../../specs/NativeEkranYardimcisi', () => ({
  __esModule: true,
  default: {ac: jest.fn(), acikMi: jest.fn(), baglanti: jest.fn()},
}));

const ANAHTAR = 'egm_' + 'a'.repeat(40);
const Q = 'https://depo.example/v1#anahtar=' + ANAHTAR;
const yerel = (q: string) =>
  (NativeEkranYardimcisi!.baglanti as jest.Mock).mockResolvedValue(q);

describe('depoyuBagla', () => {
  let anahtarlar: Record<string, string>;
  beforeEach(() => {
    mockDepo.clear();
    anahtarlar = {};
    const s = serverStore as any;
    s.servers = [];
    s.secili = [];
    s.addServer = jest.fn((c: any) => {
      s.servers.push({...c, id: 'depo'});
      return 'depo';
    });
    s.updateServer = jest.fn((id: string, u: any) =>
      Object.assign(
        s.servers.find((x: any) => x.id === id),
        u,
      ),
    );
    s.setApiKey = jest.fn((id: string, k: string) => {
      anahtarlar[id] = k;
      return Promise.resolve();
    });
    s.getApiKey = jest.fn((id: string) => Promise.resolve(anahtarlar[id]));
    const m = modelStore as any;
    Object.defineProperty(m, 'remoteModels', {
      configurable: true,
      get: () =>
        s.servers.map((x: any) => ({
          id: x.id + '/egemen',
          serverId: x.id,
          remoteModelId: 'egemen',
        })),
    });
    s.addUserSelectedModel = jest.fn();
    m.activeModelId = undefined;
    m.isContextLoading = false;
    m.selectModel = jest.fn(() => Promise.resolve());
  });

  it('yalnız https + egm_ anahtarlı bağlantıyı kabul eder', () => {
    expect(baglantiCoz(Q)).toEqual({
      url: 'https://depo.example/v1',
      anahtar: ANAHTAR,
    });
    for (const k of [
      '',
      'http://depo.example/v1#anahtar=' + ANAHTAR,
      'https://depo.example/v1#anahtar=sk-1',
      'https://depo.example/v1',
    ]) {
      expect(baglantiCoz(k)).toBeNull();
    }
  });

  it('ilk bağlantıda sunucuyu ekler ve seçer; ikinci kez eklemez', async () => {
    yerel(Q);
    expect(await depoyuBagla()).toBe(true);
    expect(serverStore.addServer).toHaveBeenCalledWith({
      name: 'Depo',
      url: 'https://depo.example/v1',
    });
    expect(anahtarlar.depo).toBe(ANAHTAR);
    expect(modelStore.selectModel).toHaveBeenCalledTimes(1);
    (modelStore as any).activeModelId = 'depo/egemen';
    expect(await depoyuBagla()).toBe(false);
    expect(serverStore.addServer).toHaveBeenCalledTimes(1);
    expect(modelStore.selectModel).toHaveBeenCalledTimes(1);
  });

  it('adres değişince aynı sunucu güncellenir', async () => {
    yerel(Q);
    await depoyuBagla();
    yerel('https://yeni.example/v1#anahtar=egm_' + 'b'.repeat(40));
    expect(await depoyuBagla()).toBe(true);
    expect(serverStore.servers).toHaveLength(1);
    expect(serverStore.servers[0].url).toBe('https://yeni.example/v1');
    expect(anahtarlar.depo).toBe('egm_' + 'b'.repeat(40));
  });

  it('elle silinen bağlantı geri gelmez', async () => {
    yerel(Q);
    await depoyuBagla();
    (serverStore as any).servers = [];
    expect(await depoyuBagla()).toBe(false);
    expect(serverStore.servers).toHaveLength(0);
  });

  it('açılışta model seçili değilse Depo seçilir, seçiliyse dokunulmaz', async () => {
    yerel(Q);
    await depoyuBagla();
    (modelStore.selectModel as jest.Mock).mockClear();
    (modelStore as any).activeModelId = 'yerel-model';
    await depoyuBagla();
    expect(modelStore.selectModel).not.toHaveBeenCalled();
    (modelStore as any).activeModelId = undefined;
    await depoyuBagla();
    expect(modelStore.selectModel).toHaveBeenCalledTimes(1);
  });

  it('bağlantı yokken bir şey yapmaz', async () => {
    yerel('');
    expect(await depoyuBagla()).toBe(false);
    expect(serverStore.addServer).not.toHaveBeenCalled();
    expect(modelStore.selectModel).not.toHaveBeenCalled();
  });
});
