package com.bilgin.egemen.ekran

import android.content.ClipDescription
import android.content.ClipboardManager
import android.content.Context
import android.os.Build
import com.bilgin.soz.An
import com.bilgin.soz.Taninan

/** Az önce kopyalanan yazıda IBAN, kargo numarası, telefon ya da tarih varsa, Egemen açılınca tek satırlık öneri. Yazı telefondan çıkmaz, saklanmaz; aynı kopya bir kez sorulur. */
object Pano {
    private const val YENI = 10 * 60000L
    fun bak(e: EvActivity) { if (!Ayar(e).pano || Build.VERSION.SDK_INT < 26) return; try { val m = e.getSystemService(Context.CLIPBOARD_SERVICE) as ClipboardManager; val d = m.primaryClipDescription ?: return; val z = d.timestamp; val p = e.getSharedPreferences("pano", Context.MODE_PRIVATE)
            if (z <= 0 || System.currentTimeMillis() - z !in 0..YENI || p.getLong("son", 0) == z || !d.hasMimeType("text/*") || d.label in listOf("Not", "Egemen", "Sesli mesaj")) return; if (Build.VERSION.SDK_INT >= 33 && d.extras?.getBoolean(ClipDescription.EXTRA_IS_SENSITIVE) == true) return
            p.edit().putLong("son", z).apply(); val y = m.primaryClip?.takeIf { it.itemCount > 0 }?.getItemAt(0)?.coerceToText(e)?.toString() ?: return; val s = Taninan.bul(y, An.simdi()) ?: return
            if (s.tur == Taninan.Tur.TARIH) e.bilgi("Kopyaladığınızda tarih var: ${s.deger.take(70)}", "Hatırlat", 9000) { ZamanSayfasi.ac(e, s.deger.take(200)) }
            else e.bilgi("Kopyaladığınız ${s.tur.ad}: ${s.deger}", "Nota ekle", 9000) { val n = com.bilgin.defter.Defter.al(e).yeni(s.baslik, (listOf(s.deger) + (if (y.trim().length in s.deger.length + 4..300) listOf(y.trim()) else emptyList())).map { com.bilgin.defter.Paragraf(it) }); e.bilgi("Nota eklendi.", "Aç", 5000) { e.notAc(n.k) } } } catch (_: Exception) {} }
}
