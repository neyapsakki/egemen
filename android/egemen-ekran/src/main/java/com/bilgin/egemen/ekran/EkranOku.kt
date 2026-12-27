package com.bilgin.egemen.ekran

import android.accessibilityservice.AccessibilityService
import android.graphics.Rect
import android.view.accessibility.AccessibilityNodeInfo
import android.view.accessibility.AccessibilityWindowInfo
import org.json.JSONArray
import org.json.JSONObject

/** O an görünen ekran: uygulama, başlık, adres, yazılar ve dokunulabilir öğeler. Şifre kutularının içi hiç alınmaz. */
class EkranOku(s: AccessibilityService) {
    class Oge(val n: Int, val dugum: AccessibilityNodeInfo, val yazi: String, val tikla: Boolean, val yaz: Boolean, val sifre: Boolean, val yer: Rect)

    val paket: String
    val uygulama: String
    var baslik = ""; private set
    var adres = ""; private set
    val ogeler = ArrayList<Oge>()
    private val yazilar = LinkedHashSet<String>()
    val yazi: String get() = yazilar.joinToString("\n").take(12000)
    val kaydirilan = ArrayList<Pair<AccessibilityNodeInfo, Int>>()

    init {
        val b = s.packageName
        // Sistem, dinlemediğimiz olaylarda (kaydırma, yeni içerik) eski ekranı önbellekten verebiliyor: her bakışta tazelenir
        if (android.os.Build.VERSION.SDK_INT >= 33) s.clearCache()
        val w = try { s.windows } catch (e: Exception) { emptyList<AccessibilityWindowInfo>() }
        val pen = w.filter { it.type == AccessibilityWindowInfo.TYPE_APPLICATION }.sortedByDescending { it.layer }
        val kok = pen.firstOrNull { it.isActive || it.isFocused }?.root?.takeIf { it.packageName != b } ?: pen.mapNotNull { it.root }.firstOrNull { it.packageName != b } ?: s.rootInActiveWindow?.takeIf { it.packageName != b }
        paket = kok?.packageName?.toString() ?: ""
        uygulama = try { s.packageManager.let { it.getApplicationLabel(it.getApplicationInfo(paket, 0)).toString() } } catch (e: Exception) { paket.substringAfterLast('.') }
        baslik = pen.firstOrNull { it.root?.packageName == paket }?.title?.toString() ?: ""
        val m = s.resources.displayMetrics
        if (kok != null) gez(kok, Rect(0, 0, m.widthPixels, m.heightPixels + 400), 0, intArrayOf(0))
    }

    companion object {
    /** 1.0.43: hafif bakış. [p] önde mi ve yazı kutusu çıktı mı: (görülen öğe sayısı, kutunun yeri). Uygulama açılırken bütün ekranı okuyup onu yavaşlatmaz. */
    fun kutuAra(s: AccessibilityService, p: String): Pair<Int, Rect?> { if (android.os.Build.VERSION.SDK_INT >= 33) s.clearCache()
        val w = try { s.windows } catch (e: Exception) { emptyList<AccessibilityWindowInfo>() }; val pen = w.filter { it.type == AccessibilityWindowInfo.TYPE_APPLICATION }; val kok = (pen.firstOrNull { it.isActive || it.isFocused } ?: pen.maxByOrNull { it.layer })?.root ?: return 0 to null
        if (kok.packageName?.toString() != p) return 0 to null; var say = 0; var bul: Rect? = null; val m = s.resources.displayMetrics
        fun gez(n: AccessibilityNodeInfo, d: Int) { if (d > 60 || say > 1500) return; if (android.os.Build.VERSION.SDK_INT < 33 && !n.refresh() || !n.isVisibleToUser) return; say++
            if (n.isEditable && !n.isPassword) { val r = Rect(); n.getBoundsInScreen(r); if (r.width() > 1 && r.height() > 1 && r.top < m.heightPixels + 400 && (bul == null || n.isFocused || r.bottom > bul!!.bottom)) bul = r }
            for (i in 0 until n.childCount) n.getChild(i)?.let { gez(it, d + 1) } }
        gez(kok, 0); return say to bul }
    private fun ad(n: AccessibilityNodeInfo) = (n.text?.toString()?.takeIf { it.isNotBlank() } ?: n.contentDescription?.toString() ?: "").trim()

    private fun ic(n: AccessibilityNodeInfo, d: Int, o: LinkedHashSet<String>) {      // adsız düğmenin içindeki yazılar
        if (d > 6 || o.size > 4) return
        for (i in 0 until n.childCount) { val c = n.getChild(i) ?: continue; if (c.isPassword) continue; ad(c).takeIf { it.isNotEmpty() }?.let { o.add(it) }; if (!c.isClickable) ic(c, d + 1, o) }
    }

    /** Dokunulabilen bir yerin adı: kendi yazısı, kutuysa soluk yazısı, yoksa içindeki yazılar. */
    fun adi(n: AccessibilityNodeInfo): String { val t = if (n.isPassword) "" else ad(n); return (if (t.isNotEmpty()) t else if (n.isEditable) n.hintText() else LinkedHashSet<String>().also { ic(n, 0, it) }.joinToString(" · ")).take(160) }
    private fun AccessibilityNodeInfo.hintText() = if (android.os.Build.VERSION.SDK_INT >= 26) hintText?.toString() ?: "" else ""
    }

    private fun gez(n: AccessibilityNodeInfo, ek: Rect, d: Int, say: IntArray) {
        if (d > 60 || say[0]++ > 4000) return
        if (android.os.Build.VERSION.SDK_INT < 33 && !n.refresh() || !n.isVisibleToUser) return
        val r = Rect(); n.getBoundsInScreen(r)
        val icinde = Rect.intersects(r, ek) && r.width() > 1 && r.height() > 1
        if (icinde) {
            val t = if (n.isPassword) "" else ad(n)
            val vid = n.viewIdResourceName ?: ""
            if (t.isNotEmpty() && adres.isEmpty() && Regex("url_bar|url_view|location_bar_edit|url_field|mozac_browser_toolbar_(url|origin)").containsMatchIn(vid)) {
                adres = if (t.startsWith("http")) t else if (t.contains('.') && !t.contains(' ')) "https://$t" else ""
            }
            if (t.isNotEmpty() && t.length < 6000) yazilar.add(t)
            if (n.isScrollable) kaydirilan.add(n to r.width() * r.height())
            val yz = n.isEditable
            if ((n.isClickable || yz || n.isPassword) && ogeler.size < 500) {
                ogeler.add(Oge(ogeler.size + 1, n, if (n.isPassword) "Şifre kutusu" else adi(n), n.isClickable, yz && !n.isPassword, n.isPassword, r))
            }
        }
        for (i in 0 until n.childCount) n.getChild(i)?.let { gez(it, ek, d + 1, say) }
    }


    fun json(): JSONObject = JSONObject().put("yazi", yazi).put("uygulama", uygulama).put("paket", paket).put("baslik", baslik.takeIf { it != uygulama } ?: "").put("adres", adres)
    fun ogelerJson() = JSONArray().also { a -> ogeler.take(140).forEach { o -> a.put(JSONObject().put("n", o.n).put("yazi", o.yazi).put("tikla", o.tikla).put("yaz", o.yaz).put("sifre", o.sifre)) } }
}
