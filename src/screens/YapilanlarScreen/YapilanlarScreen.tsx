import React, {useCallback, useEffect, useRef, useState} from 'react';
import {ActivityIndicator, BackHandler, StyleSheet, View} from 'react-native';
import {Button, Text} from 'react-native-paper';
import {WebView} from 'react-native-webview';
import {useFocusEffect} from '@react-navigation/native';

import {useTheme} from '../../hooks';
import {serverStore} from '../../store';

/** Depo'nun adresi ve bu telefonun cihaz anahtarı (yalnız «egm_» ile başlayan bağlantı). */
export async function depoBaglantisi(): Promise<{
  kok: string;
  anahtar: string;
} | null> {
  for (const s of serverStore.servers) {
    const anahtar = await serverStore.getApiKey(s.id);
    const m = /^(https:\/\/[^/\s#?]+)\/v1\/?$/.exec(s.url);
    if (anahtar?.startsWith('egm_') && m) {
      return {kok: m[1], anahtar};
    }
  }
  return null;
}

/** Cihaz anahtarı sayfaya hiç verilmez; yerine 12 saatlik bilet alınır. */
export async function sayfaAdresi(): Promise<{kok: string; adres: string}> {
  const b = await depoBaglantisi();
  if (!b) {
    throw new Error(
      'Bu telefon Depo’ya bağlı değil. Depo → Ayarlar → Egemen → «Telefon bağla».',
    );
  }
  let r: Response;
  try {
    r = await fetch(`${b.kok}/v1/bilet`, {
      method: 'POST',
      headers: {Authorization: `Bearer ${b.anahtar}`},
    });
  } catch {
    throw new Error('Depo’ya ulaşılamadı. İnterneti denetleyip yeniden dene.');
  }
  if (r.status === 404) {
    throw new Error('Depo bu sayfayı daha tanımıyor. Depo’yu güncelle.');
  }
  const j = await r.json().catch(() => null);
  if (!r.ok || !/^\/v1\/yap\/[\w-]+\/$/.test(j?.yol ?? '')) {
    throw new Error(
      j?.error?.message ?? `Sayfa açılamadı (${r.status}). Yeniden dene.`,
    );
  }
  return {kok: b.kok, adres: b.kok + j.yol};
}

/** Egemen'in yaptıkları: iş verme, gidişini görme, yapılanları açıp deneme. Sayfanın kendisi Depo'dan gelir. */
export const DepoSayfasi: React.FC<{alt?: string}> = ({alt = ''}) => {
  const theme = useTheme();
  const [sayfa, setSayfa] = useState<{kok: string; adres: string} | null>(null);
  const [hata, setHata] = useState('');
  const web = useRef<WebView>(null);
  const geri = useRef(false);
  const son = useRef(0);

  const ac = useCallback(async () => {
    setHata('');
    setSayfa(null);
    son.current = Date.now();
    try {
      const s = await sayfaAdresi();
      setSayfa({kok: s.kok, adres: s.adres + alt});
    } catch (e) {
      setHata((e as Error).message);
    }
  }, [alt]);

  useEffect(() => {
    ac();
  }, [ac]);

  useFocusEffect(
    useCallback(() => {
      const d = BackHandler.addEventListener('hardwareBackPress', () => {
        if (geri.current) {
          web.current?.goBack();
          return true;
        }
        return false;
      });
      return () => d.remove();
    }, []),
  );

  const zemin = {backgroundColor: theme.colors.background};
  if (hata) {
    return (
      <View style={[styles.orta, zemin]}>
        <Text style={styles.yazi}>{hata}</Text>
        <Button mode="contained" onPress={ac} testID="yapilanlar-yeniden">
          Yeniden dene
        </Button>
      </View>
    );
  }
  if (!sayfa) {
    return (
      <View style={[styles.orta, zemin]}>
        <ActivityIndicator color={theme.colors.primary} />
      </View>
    );
  }
  return (
    <WebView
      ref={web}
      testID="yapilanlar-web"
      style={[styles.tam, zemin]}
      source={{uri: sayfa.adres}}
      originWhitelist={['https://*']}
      onShouldStartLoadWithRequest={i =>
        i.url.startsWith(sayfa.kok + '/v1/yap/')
      }
      onNavigationStateChange={n => {
        geri.current = n.canGoBack;
      }}
      onMessage={m => {
        // Bilet bitti (12 saat ya da Depo yeniden açıldı): yenisi alınır; art arda istenmez.
        if (m.nativeEvent.data === 'bilet' && Date.now() - son.current > 5000) {
          ac();
        }
      }}
      onError={() => setHata('Sayfa açılamadı. İnterneti denetle.')}
      mediaPlaybackRequiresUserAction={false}
      allowsFullscreenVideo
      setSupportMultipleWindows={false}
      allowFileAccess={false}
      domStorageEnabled={false}
      thirdPartyCookiesEnabled={false}
    />
  );
};

export const YapilanlarScreen: React.FC = () => <DepoSayfasi />;

/** Gerçek Linux masaüstü: bilgisayarda çalışır, burada açılır; ayrı uygulama ya da tarayıcı gerekmez. */
export const LinuxScreen: React.FC = () => <DepoSayfasi alt="linux/" />;

const styles = StyleSheet.create({
  tam: {flex: 1},
  orta: {
    flex: 1,
    alignItems: 'center',
    justifyContent: 'center',
    padding: 24,
    gap: 16,
  },
  yazi: {textAlign: 'center', fontSize: 16},
});
