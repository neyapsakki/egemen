package com.pocketpal

import android.content.Intent
import android.net.Uri
import com.bilgin.egemen.ekran.Ayar
import com.bilgin.egemen.ekran.AyarActivity
import com.bilgin.egemen.ekran.EkranServisi
import com.facebook.react.bridge.Promise
import com.facebook.react.bridge.ReactApplicationContext
import com.facebook.react.module.annotations.ReactModule
import com.pocketpal.specs.NativeEkranYardimcisiSpec

/** Egemen (22.12.2026): Ayarlar → «Ekran yardımcısı». Ayar sayfasını açar; Depo bağlantısı varsa onu da götürür (sayfa önce sorar). */
@ReactModule(name = NativeEkranYardimcisiSpec.NAME)
class EkranYardimcisiModule(reactContext: ReactApplicationContext) :
    NativeEkranYardimcisiSpec(reactContext) {

  override fun ac(baglanti: String) {
    val i = Intent(reactApplicationContext, AyarActivity::class.java).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)
    if (baglanti == "guncelle") {      // 1.0.19: Ayarlar'ın en üstündeki «Güncelle»
      i.putExtra("guncelle", true)
    } else if (baglanti.isNotEmpty()) {
      i.action = Intent.ACTION_VIEW
      i.data = Uri.parse("egemen://bagla?q=" + Uri.encode(baglanti))
    }
    reactApplicationContext.startActivity(i)
  }

  override fun acikMi(promise: Promise) {
    promise.resolve(EkranServisi.acik(reactApplicationContext))
  }

  /** 1.0.8: kullanıcının onayladığı Depo bağlantısı («https://…/v1#anahtar=egm_…»); yoksa boş. */
  override fun baglanti(promise: Promise) {
    val a = Ayar(reactApplicationContext)
    promise.resolve(if (a.bagli) a.adres + "/v1#anahtar=" + a.anahtar else "")
  }
}
