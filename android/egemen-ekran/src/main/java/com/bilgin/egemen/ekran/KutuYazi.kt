package com.bilgin.egemen.ekran

import android.os.Build
import android.os.Bundle
import android.view.accessibility.AccessibilityNodeInfo

/**
 * Yazı kutusunda gerçekten yazılı olan. Kutunun soluk ipucu («Mesaj», «Ara») yazı sayılmaz.
 * 1.0.25: WhatsApp ipucuyu gerçek yazı gibi bildiriyor («ipucu gösteriliyor» demiyor); söylenen söz «Mesaj Yarın un gelecek» diye yazılıyordu.
 */
object KutuYazi {
    private val BILINEN = Regex("^(?:bir )?(?:mesaj|ileti|message|yorum|cevap|yanit|ara|arama yap|search|reply|comment|aciklama|not|yaz|sor)(?: ?(?:yaz|yazin|ekle|ekleyin|gonder|gir|girin|at|a message|here|with google|a comment|et|sor|sorun))?(?: ?[.…]+)?$|^(?:type|write|enter|send|add) an? .{3,20}$|.{2,25} (?:ile sohbet et|ile sohbet|a yanit ver|e yanit ver|yanitla)$")
    /** «Gemini'a sorun», «ChatGPT'ye mesaj gönder», «Ask anything», «Reply to Claude…»: yapay zekâ ve mesaj kutularının soluk yazıları (duz: küçük harf, aksansız). */
    private val SORUN = Regex("^\\S{2,20}(?: \\S{2,12})?['’](?:y?[ae]|n[ae]) (?:bir sey |herhangi bir sey |mesaj )?(?:sor|sorun|sorabilirsiniz|yaz|yazin|gonder|gonderin|danis|danisin)(?: ?[.…]+)?$|^(?:bir sey|herhangi bir sey|bir seyler|istediginizi|istedigini|ne istersen|ne istersen(?:iz)?|aklindakini|aklinizdakini|sorunuzu|sorunu|mesajinizi|mesajini|yorumunuzu|isteginizi)(?: buraya)? (?:sor|sorun|yaz|yazin|girin|gir|ekle|ekleyin)(?: ?[.…]+)?$|^(?:ask|message|reply to|chat with|talk to|search with|write to) [a-z0-9 .]{2,24}(?: ?[.…]+)?$|^(?:ne sormak istersiniz|nasil yardimci olabilirim|bugun size nasil yardimci olabilirim|how can i help(?: you)?(?: today)?|what(?:'s| is) on your mind|what do you want to know)\\??(?: ?[.…]+)?$")
    /** Kendiliğinden öğrenilenler: gönderince kutuda yeniden beliren kısa yazılar. Yalnız telefonda durur. */
    @Volatile var ogrenilen: Set<String> = emptySet()
    fun anahtar(yazi: String) = Komut.duz(yazi).trim().take(60)
    /** Yoklamadan bilinenler: true ipucu, false gerçek yazı, null emin değil. */
    fun ipucuMu(yazi: String, ipucu: String, gosteriliyor: Boolean, imlec: Int): Boolean? = when {
        yazi.isEmpty() -> false; gosteriliyor -> true
        kesinSoluk(yazi, ipucu) -> true      // imleç nerede olursa olsun: tarayıcı boş kutuda da imleci yazının sonunda gösterebiliyor
        tanidik(yazi, ipucu) -> if (imlec == yazi.length) null else true
        imlec > 0 && imlec <= yazi.length -> false      // imleç yazının içindeyse yazı gerçektir
        else -> null
    }
    private fun kesinSoluk(yazi: String, ipucu: String) = yazi.length <= 60 && (ipucu.isNotEmpty() && yazi.contains(' ') && yazi.trim() == ipucu.trim() || Komut.duz(yazi).trim().let { SORUN.containsMatchIn(it) || it in ogrenilen })
    private fun tanidik(yazi: String, ipucu: String) = ipucu.isNotEmpty() && yazi.trim() == ipucu.trim() || yazi.length <= 60 && (Komut.duz(yazi).trim().let { BILINEN.containsMatchIn(it) })
    private fun sec(n: AccessibilityNodeInfo, i: Int) = try { n.performAction(AccessibilityNodeInfo.ACTION_SET_SELECTION, Bundle().apply { putInt(AccessibilityNodeInfo.ACTION_ARGUMENT_SELECTION_START_INT, i); putInt(AccessibilityNodeInfo.ACTION_ARGUMENT_SELECTION_END_INT, i) }) } catch (_: Exception) { false }
    /** Kutunun bildirdiği yazı. Tarayıcıdaki sohbet kutuları yazının sonuna kendiliğinden bir satır sonu ekler; o yazıdan sayılmaz (yoksa söz yeni satıra düşüyor, düzeltilmiş söz yazılmıyordu). */
    fun ham(n: AccessibilityNodeInfo): String { val t = n.text?.toString() ?: ""; return if (t.endsWith("\n") && n.extras?.containsKey("AccessibilityNodeInfo.chromeRole") == true) t.dropLast(1) else t }
    fun oku(n: AccessibilityNodeInfo): String {
        val y = ham(n); val i = n.textSelectionStart; val s = Build.VERSION.SDK_INT >= 26
        val b = ipucuMu(y, if (s) n.hintText?.toString() ?: "" else "", s && n.isShowingHintText, i)
        if (b != null) return if (b) "" else y
        // Emin değiliz: dolu kutuda imleç ya sona ya başa taşınabilir, boş kutuda ikisi de olmaz. Kuşkuda kullanıcının yazısı korunur.
        if (sec(n, y.length)) { if (i in 0 until y.length) sec(n, i); return y }
        if (sec(n, 0)) { sec(n, y.length); return y }
        return if (i == 0 && y.length <= 40 || tanidik(y, if (s) n.hintText?.toString() ?: "" else "")) "" else y
    }
}
