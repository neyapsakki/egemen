import AsyncStorage from '@react-native-async-storage/async-storage';
import {isHydrated} from 'mobx-persist-store';

import NativeEkranYardimcisi from '../specs/NativeEkranYardimcisi';
import {modelStore, serverStore} from '../store';

/** Egemen 1.0.8: «Bu telefonu bağla» ile kaydedilen Depo bağlantısı sohbete de kendiliğinden eklenir. */
const SON = 'egemen_depo_baglanti';
const MODEL = 'egemen';
let suruyor = false;

export function baglantiCoz(q: string): {url: string; anahtar: string} | null {
  const m = /^(https:\/\/[^\s#]+)\/v1\/?#anahtar=(egm_[A-Za-z0-9]+)$/.exec(
    q.trim(),
  );
  return m ? {url: `${m[1]}/v1`, anahtar: m[2]} : null;
}

async function depoSunucusu(): Promise<string | undefined> {
  for (const s of serverStore.servers) {
    if ((await serverStore.getApiKey(s.id))?.startsWith('egm_')) {
      return s.id;
    }
  }
  return undefined;
}

/**
 * Bağlantı değiştiyse sunucuyu ekler ya da günceller; başka model açık değilse Depo'yu seçer.
 * Kullanıcının elle sildiği bağlantı geri gelmez (aynı bağlantı bir kez eklenir).
 */
export async function depoyuBagla(): Promise<boolean> {
  if (suruyor || !NativeEkranYardimcisi) {
    return false;
  }
  if (!isHydrated(serverStore) || !isHydrated(modelStore)) {
    return false;
  }
  suruyor = true;
  try {
    const q = await NativeEkranYardimcisi.baglanti();
    const b = baglantiCoz(q);
    // Anahtarın kendisi düz yazıyla saklanmaz; yalnız «aynı mı» için son 8 harfi.
    const iz = b ? `${b.url}|${b.anahtar.slice(-8)}` : '';
    let yeni = false;
    let id = await depoSunucusu();
    if (b && (await AsyncStorage.getItem(SON)) !== iz) {
      if (id) {
        serverStore.updateServer(id, {url: b.url});
      } else {
        id = serverStore.addServer({name: 'Depo', url: b.url});
      }
      await serverStore.setApiKey(id, b.anahtar);
      serverStore.addUserSelectedModel(id, MODEL);
      await AsyncStorage.setItem(SON, iz);
      yeni = true;
    }
    const m = id
      ? modelStore.remoteModels.find(
          x => x.serverId === id && x.remoteModelId === MODEL,
        )
      : undefined;
    // Uzak model açılışta hatırlanmaz; her açılışta elle seçtirmemek için boşsa seçilir.
    if (m && (yeni || !modelStore.activeModelId)) {
      if (!modelStore.isContextLoading) {
        await modelStore.selectModel(m);
      }
    }
    return yeni;
  } catch (e) {
    console.warn('Depo bağlantısı eklenemedi:', e);
    return false;
  } finally {
    suruyor = false;
  }
}
