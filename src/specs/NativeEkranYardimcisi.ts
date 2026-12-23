import type {TurboModule} from 'react-native';
import {Platform, TurboModuleRegistry} from 'react-native';

export interface Spec extends TurboModule {
  ac(baglanti: string): void;
  acikMi(): Promise<boolean>;
  baglanti(): Promise<string>;
}

const NativeEkranYardimcisi: Spec | null | undefined =
  Platform.OS === 'android'
    ? TurboModuleRegistry.get<Spec>('EkranYardimcisiModule')
    : null;

export default NativeEkranYardimcisi;
