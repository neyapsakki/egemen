import React, {useCallback, useEffect, useState} from 'react';
import {AppState, View} from 'react-native';

import {observer} from 'mobx-react-lite';
import {Button, Card, Text} from 'react-native-paper';

import {useTheme} from '../../hooks';
import NativeEkranYardimcisi from '../../specs/NativeEkranYardimcisi';
import {serverStore} from '../../store';

import {createStyles} from './styles';

/** Kayıtlı sunucular içinden Depo'yu bulur: anahtarı «egm_» ile başlar. Yalnız https adres aktarılır. */
export async function depoBaglantisi(): Promise<string> {
  for (const s of serverStore.servers) {
    const anahtar = (await serverStore.getApiKey(s.id))?.trim();
    if (anahtar?.startsWith('egm_') && s.url.startsWith('https://')) {
      const ev = s.url.trim().replace(/\/+$/, '').replace(/\/v1$/, '');
      return `${ev}/v1#anahtar=${anahtar}`;
    }
  }
  return '';
}

export const EkranYardimcisiCard: React.FC = observer(() => {
  const theme = useTheme();
  const styles = createStyles(theme);
  const [acik, setAcik] = useState<boolean | null>(null);

  useEffect(() => {
    const bak = () => {
      NativeEkranYardimcisi?.acikMi().then(setAcik, () => setAcik(null));
    };
    bak();
    const abone = AppState.addEventListener('change', d => {
      if (d === 'active') {
        bak();
      }
    });
    return () => abone.remove();
  }, []);

  const ac = useCallback(async (tasi: boolean) => {
    NativeEkranYardimcisi?.ac(tasi ? await depoBaglantisi() : '');
  }, []);

  if (!NativeEkranYardimcisi) {
    return null;
  }

  return (
    <Card elevation={0} style={styles.card} testID="ekran-yardimcisi-card">
      <Card.Title title="Ekran yardımcısı" />
      <Card.Content>
        <View>
          <Text variant="bodyMedium">
            {acik
              ? 'Açık. Ekranın kenarındaki düğmeye dokunun.'
              : 'Hangi uygulamada olursanız olun: ekranı okutun, resimdeki yazıyı seçin, seçtiğinizi nota gönderin, ekrana çizin, soru sorun.'}
          </Text>
          <Button
            mode="contained-tonal"
            style={{marginTop: 12}}
            testID="ekran-yardimcisi-ac"
            onPress={() => ac(!acik)}>
            {acik ? 'Ayarları aç' : 'Kur'}
          </Button>
        </View>
      </Card.Content>
    </Card>
  );
});
