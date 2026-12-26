package com.bilgin.egemen.ekran

import android.app.Activity
import android.content.Intent
import android.graphics.Bitmap
import android.graphics.BitmapFactory
import android.net.Uri
import android.os.Build
import android.os.Bundle
import android.widget.Toast
import org.json.JSONObject

/** Her uygulamanın yazı seçme menüsündeki «Nota gönder» ve paylaş menüsü. Ekran açmaz; gönderip kapanır. */
class NotaActivity : Activity() {
    override fun onCreate(b: Bundle?) {
        super.onCreate(b)
        val a = Ayar(this); val c = applicationContext; val i = intent
        val m = (i.getCharSequenceExtra(Intent.EXTRA_PROCESS_TEXT) ?: i.getCharSequenceExtra(Intent.EXTRA_TEXT))?.toString()?.trim() ?: ""
        val r: Bitmap? = if (i.type?.startsWith("image/") == true) try {
            @Suppress("DEPRECATION") val u = if (Build.VERSION.SDK_INT >= 33) i.getParcelableExtra(Intent.EXTRA_STREAM, Uri::class.java) else i.getParcelableExtra(Intent.EXTRA_STREAM)
            val o = BitmapFactory.Options().apply { inJustDecodeBounds = true }; contentResolver.openInputStream(u!!).use { BitmapFactory.decodeStream(it, null, o) }
            var k = 1; while (maxOf(o.outWidth, o.outHeight) / k > 3200) k *= 2
            contentResolver.openInputStream(u).use { BitmapFactory.decodeStream(it, null, BitmapFactory.Options().apply { inSampleSize = k }) }
        } catch (e: Exception) { null } else null
        val y = { t: String -> Toast.makeText(c, t, Toast.LENGTH_LONG).show() }
        val kay0 = referrer?.host?.takeIf { it != packageName }?.let { try { packageManager.getApplicationLabel(packageManager.getApplicationInfo(it, 0)).toString() } catch (e: Exception) { "" } } ?: ""
        if (r == null) { if (m.isEmpty()) y("Yazı yok.") else { com.bilgin.defter.Esitleme.kur(c); val n = com.bilgin.defter.Defter.al(c).yazidan((i.getStringExtra(Intent.EXTRA_SUBJECT)?.takeIf { it.isNotBlank() && it !in m }?.let { it + "\n" } ?: "") + m, kay0); y("✓ Not alındı: «${n.baslik.take(40)}»") } } else if (!a.bagli) { y("Önce Depo'ya bağlayın."); startActivity(Intent(this, AyarActivity::class.java)) } else if (m.isEmpty() && r == null) y("Gönderilecek bir şey yok.") else {
            val kay = referrer?.host?.let { try { packageManager.getApplicationLabel(packageManager.getApplicationInfo(it, 0)).toString() } catch (e: Exception) { "" } } ?: ""
            val j = JSONObject().put("metin", m).put("uygulama", kay).put("baslik", i.getStringExtra(Intent.EXTRA_SUBJECT) ?: ""); if (a.notId > 0) j.put("not_id", a.notId)
            DepoAg(a).yolla("not", j, r, { y("✓ «${it.optString("baslik")}» notunda") }, { h -> y(h) })
        }
        finish(); @Suppress("DEPRECATION") overridePendingTransition(0, 0)
    }
}
