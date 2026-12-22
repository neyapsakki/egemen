import type {TurboModule} from 'react-native';
import {Platform, TurboModuleRegistry} from 'react-native';

export interface Spec extends TurboModule {
  ac(baglanti: string): void;
  acikMi(): Promise<boolean>;
}

const NativeEkranYardimcisi: Spec | null | undefined =
  Platform.OS === 'android'
    ? TurboModuleRegistry.get<Spec>('EkranYardimcisiModule')
    : null;

export default NativeEkranYardimcisi;
