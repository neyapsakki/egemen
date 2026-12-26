package com.bilgin.egemen.ekran

import android.os.Build
import android.os.Bundle
import android.view.accessibility.AccessibilityNodeInfo

/**
 * Yazı kutusunda gerçekten yazılı olan. Kutunun soluk ipucu («Mesaj», «Ara») yazı sayılmaz.
 * 1.0.25: WhatsApp ipucuyu gerçek yazı gibi bildiriyor («ipucu gösteriliyor» demiyor); söylenen söz «Mesaj Anne ne yapıyorsun» diye yazılıyordu.
 */
object KutuYazi {
    private val BILINEN = Regex("^(?:bir )?(?:mesaj|ileti|message|yorum|cevap|yanit|ara|arama yap|search|reply|comment|aciklama|not|yaz|sor)(?: ?(?:yaz|yazin|ekle|ekleyin|gonder|gir|girin|at|a message|here|with google|a comment|et|sor|sorun))?(?: ?[.…]+)?$|^(?:type|write|enter|send|add) an? .{3,20}$|.{2,25} (?:ile sohbet et|ile sohbet|a yanit ver|e yanit ver|yanitla)$")
    /** Yoklamadan bilinenler: true ipucu, false gerçek yazı, null emin değil. */
    fun ipucuMu(yazi: String, ipucu: String, gosteriliyor: Boolean, imlec: Int): Boolean? = when {
        yazi.isEmpty() -> false; gosteriliyor -> true
        tanidik(yazi, ipucu) -> if (imlec == yazi.length) null else true
        imlec > 0 && imlec <= yazi.length -> false      // imleç yazının içindeyse yazı gerçektir
        else -> null
    }
    private fun tanidik(yazi: String, ipucu: String) = ipucu.isNotEmpty() && yazi.trim() == ipucu.trim() || yazi.length <= 60 && BILINEN.containsMatchIn(Komut.duz(yazi))
    private fun sec(n: AccessibilityNodeInfo, i: Int) = try { n.performAction(AccessibilityNodeInfo.ACTION_SET_SELECTION, Bundle().apply { putInt(AccessibilityNodeInfo.ACTION_ARGUMENT_SELECTION_START_INT, i); putInt(AccessibilityNodeInfo.ACTION_ARGUMENT_SELECTION_END_INT, i) }) } catch (_: Exception) { false }
    fun oku(n: AccessibilityNodeInfo): String {
        val y = n.text?.toString() ?: ""; val i = n.textSelectionStart; val s = Build.VERSION.SDK_INT >= 26
        val b = ipucuMu(y, if (s) n.hintText?.toString() ?: "" else "", s && n.isShowingHintText, i)
        if (b != null) return if (b) "" else y
        // Emin değiliz: dolu kutuda imleç ya sona ya başa taşınabilir, boş kutuda ikisi de olmaz. Kuşkuda kullanıcının yazısı korunur.
        if (sec(n, y.length)) { if (i in 0 until y.length) sec(n, i); return y }
        if (sec(n, 0)) { sec(n, y.length); return y }
        return if (i == 0 && y.length <= 40 || tanidik(y, if (s) n.hintText?.toString() ?: "" else "")) "" else y
    }
}
