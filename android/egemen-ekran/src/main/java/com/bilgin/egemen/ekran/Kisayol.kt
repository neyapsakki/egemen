package com.bilgin.egemen.ekran

import android.annotation.SuppressLint
import android.app.PendingIntent
import android.app.StatusBarManager
import android.appwidget.AppWidgetManager
import android.appwidget.AppWidgetProvider
import android.content.ComponentName
import android.content.Context
import android.content.Intent
import android.content.pm.ShortcutInfo
import android.content.pm.ShortcutManager
import android.graphics.drawable.Icon
import android.os.Build
import android.service.quicksettings.Tile
import android.service.quicksettings.TileService
import android.view.View
import android.widget.RemoteViews
import com.bilgin.soz.An

/** Uygulamayı aramadan not almanın kısa yolları: simgeye basılı tutunca, ana ekrandaki araçtan, yukarıdan inen hızlı düğmelerden. */
object Kisayol {
    fun niyet(c: Context, ne: String): Intent = Intent(c, EvActivity::class.java).setAction("com.bilgin.egemen.$ne").putExtra("ac", ne).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)
    fun bekleyen(c: Context, no: Int, ne: String): PendingIntent = PendingIntent.getActivity(c, no, niyet(c, ne), PendingIntent.FLAG_UPDATE_CURRENT or PendingIntent.FLAG_IMMUTABLE)
    /** Simgeye basılı tutunca çıkanlar. */
    fun kur(c: Context) { if (Build.VERSION.SDK_INT < 25) return; try { val m = c.getSystemService(ShortcutManager::class.java)
        m.dynamicShortcuts = listOf(Triple("konus", "Konuşarak not", R.drawable.kisa_mik), Triple("yeni", "Yeni not", R.drawable.kisa_not), Triple("hatirlat_yeni", "Hatırlat", R.drawable.kisa_zil)).mapIndexed { i, (k, ad, r) -> ShortcutInfo.Builder(c, k).setShortLabel(ad).setLongLabel(ad).setIcon(Icon.createWithResource(c, r)).setIntent(niyet(c, k)).setRank(i).build() } } catch (_: Exception) {} }
    fun aracEkle(c: Context): Boolean { if (Build.VERSION.SDK_INT < 26) return false; val m = AppWidgetManager.getInstance(c); return m.isRequestPinAppWidgetSupported && m.requestPinAppWidget(ComponentName(c, EvAraci::class.java), null, null) }
    fun soyleEkle(c: Context, sonra: (Boolean) -> Unit) = karo(c, HizliSoyle::class.java, "Egemen'e söyle", R.drawable.eg_mik, sonra)
    fun hizliEkle(c: Context, sonra: (Boolean) -> Unit) = karo(c, HizliNot::class.java, "Yeni not", R.drawable.eg_not, sonra)
    private fun karo(c: Context, k: Class<*>, ad: String, r_: Int, sonra: (Boolean) -> Unit) { if (Build.VERSION.SDK_INT < 33) { sonra(false); return }; c.getSystemService(StatusBarManager::class.java).requestAddTileService(ComponentName(c, k), ad, Icon.createWithResource(c, r_), c.mainExecutor) { r -> sonra(r == StatusBarManager.TILE_ADD_REQUEST_RESULT_TILE_ADDED || r == StatusBarManager.TILE_ADD_REQUEST_RESULT_TILE_ALREADY_ADDED) } }
}

/** Yukarıdan inen hızlı düğmelerdeki «Yeni not». Telefon kilitliyken önce kilit açılır. */
class HizliNot : TileService() {
    override fun onStartListening() { qsTile?.apply { state = Tile.STATE_INACTIVE; label = "Yeni not"; icon = Icon.createWithResource(this@HizliNot, R.drawable.eg_not); updateTile() } }
    @SuppressLint("StartActivityAndCollapseDeprecated") @Suppress("DEPRECATION")
    override fun onClick() { val ac = { if (Build.VERSION.SDK_INT >= 34) startActivityAndCollapse(Kisayol.bekleyen(this, 41, "yeni")) else startActivityAndCollapse(Kisayol.niyet(this, "yeni")) }; if (isLocked) unlockAndRun { ac() } else ac() }
}

/** Yukarıdan inen hızlı düğmelerdeki «Egemen'e söyle»: panel kapanır, önde duran uygulama kapanmadan Egemen dinler. */
class HizliSoyle : TileService() {
    override fun onStartListening() { qsTile?.apply { state = Tile.STATE_INACTIVE; label = "Egemen'e söyle"; icon = Icon.createWithResource(this@HizliSoyle, R.drawable.eg_mik); updateTile() } }
    @SuppressLint("StartActivityAndCollapseDeprecated") @Suppress("DEPRECATION")
    override fun onClick() { val i = Intent(this, AsistanActivity::class.java).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK); val ac = { if (Build.VERSION.SDK_INT >= 34) startActivityAndCollapse(PendingIntent.getActivity(this, 46, i, PendingIntent.FLAG_UPDATE_CURRENT or PendingIntent.FLAG_IMMUTABLE)) else startActivityAndCollapse(i) }; if (isLocked) unlockAndRun { ac() } else ac() }
}

/** Ana ekran aracı: sıradaki hatırlatmalar ve üç düğme (konuş, yaz, hatırlat). */
class EvAraci : AppWidgetProvider() {
    override fun onUpdate(c: Context, m: AppWidgetManager, l: IntArray) { for (i in l) try { m.updateAppWidget(i, yap(c)) } catch (_: Exception) {} }
    companion object {
        fun tazele(c: Context) { try { val m = AppWidgetManager.getInstance(c) ?: return; val l = m.getAppWidgetIds(ComponentName(c, EvAraci::class.java)); if (l.isNotEmpty()) for (i in l) m.updateAppWidget(i, yap(c)) } catch (_: Exception) {} }
        private val SATIR = listOf(Triple(R.id.arac_s1, R.id.arac_z1, R.id.arac_m1), Triple(R.id.arac_s2, R.id.arac_z2, R.id.arac_m2), Triple(R.id.arac_s3, R.id.arac_z3, R.id.arac_m3))
        fun yap(c: Context): RemoteViews { val v = RemoteViews(c.packageName, R.layout.ev_araci); val s = An.simdi(); val l = Hatirlat.gruplar(c).take(3)
            for ((i, x) in SATIR.withIndex()) { val h = l.getOrNull(i); v.setViewVisibility(x.first, if (h == null) View.GONE else View.VISIBLE); if (h != null) { val z = An.ms(h.ms); val f = z.gun - s.gun; v.setTextViewText(x.second, (if (f <= 0) "" else if (f == 1) "Yarın " else com.bilgin.soz.Tekrar.GUN_AD[z.hafta].take(3).replaceFirstChar { it.titlecase(java.util.Locale("tr")) } + " ") + z.saatYazi); v.setTextViewText(x.third, h.metin) } }
            v.setViewVisibility(R.id.arac_bos, if (l.isEmpty()) View.VISIBLE else View.GONE)
            v.setOnClickPendingIntent(R.id.arac_kok, Kisayol.bekleyen(c, 42, "hatirlat")); v.setOnClickPendingIntent(R.id.arac_konus, Kisayol.bekleyen(c, 43, "konus")); v.setOnClickPendingIntent(R.id.arac_yaz, Kisayol.bekleyen(c, 44, "yeni")); v.setOnClickPendingIntent(R.id.arac_hatirlat, Kisayol.bekleyen(c, 45, "hatirlat_yeni")); return v }
    }
}
