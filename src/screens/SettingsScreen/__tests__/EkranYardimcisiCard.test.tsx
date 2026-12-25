import React from 'react';

import {fireEvent, render, waitFor} from '../../../../jest/test-utils';
import NativeEkranYardimcisi from '../../../specs/NativeEkranYardimcisi';
import {serverStore} from '../../../store';
import {
  depoBaglantisi,
  EkranYardimcisiCard,
  GuncelleCard,
} from '../EkranYardimcisiCard';

jest.mock('../../../specs/NativeEkranYardimcisi', () => ({
  __esModule: true,
  default: {ac: jest.fn(), acikMi: jest.fn(() => Promise.resolve(false))},
}));

const kur = (servers: any[], anahtar: Record<string, string>) => {
  (serverStore as any).servers = servers;
  (serverStore as any).getApiKey = jest.fn((id: string) =>
    Promise.resolve(anahtar[id]),
  );
};

describe('EkranYardimcisiCard', () => {
  beforeEach(() => jest.clearAllMocks());

  it('Depo bağlantısını yalnız egm_ anahtarlı https sunucudan alır', async () => {
    kur(
      [
        {id: 'a', url: 'https://baska.example/v1'},
        {id: 'b', url: 'http://192.168.1.5:5800/v1'},
        {id: 'c', url: 'https://depo.example/v1/'},
      ],
      {a: 'sk-1', b: 'egm_yerel', c: ' egm_abc '},
    );
    expect(await depoBaglantisi()).toBe(
      'https://depo.example/v1#anahtar=egm_abc',
    );
    kur([], {});
    expect(await depoBaglantisi()).toBe('');
  });

  it('«Güncelle» sürüm bölümünü açar', () => {
    const {getByTestId} = render(<GuncelleCard />);
    fireEvent.press(getByTestId('guncelle-ac'));
    expect(NativeEkranYardimcisi!.ac).toHaveBeenCalledWith('guncelle');
  });

  it('«Kur» ayar sayfasını bağlantıyla, açıkken bağlantısız açar', async () => {
    kur([{id: 'c', url: 'https://depo.example'}], {c: 'egm_abc'});
    const {getByTestId, getByText, unmount} = render(<EkranYardimcisiCard />);
    await waitFor(() => getByText('Kur'));
    fireEvent.press(getByTestId('ekran-yardimcisi-ac'));
    await waitFor(() =>
      expect(NativeEkranYardimcisi!.ac).toHaveBeenCalledWith(
        'https://depo.example/v1#anahtar=egm_abc',
      ),
    );
    unmount();
    (NativeEkranYardimcisi!.acikMi as jest.Mock).mockResolvedValue(true);
    const r = render(<EkranYardimcisiCard />);
    await waitFor(() => r.getByText('Ayarları aç'));
    fireEvent.press(r.getByTestId('ekran-yardimcisi-ac'));
    await waitFor(() =>
      expect(NativeEkranYardimcisi!.ac).toHaveBeenLastCalledWith(''),
    );
  });
});
