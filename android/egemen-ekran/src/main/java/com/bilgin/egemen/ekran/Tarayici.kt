package com.bilgin.egemen.ekran

import android.content.Context
import android.content.Intent
import android.content.pm.PackageManager
import android.net.Uri

/** 1.0.44 — İnternet sayfaları kullanıcının seçtiği tarayıcıda açılır. Seçilmediyse telefonun kendi varsayılan tarayıcısı kullanılır. */
object Tarayici {
    private fun genel() = Intent(Intent.ACTION_VIEW, Uri.fromParts("http", "", null)).addCategory(Intent.CATEGORY_BROWSABLE)
    /** Telefondaki tarayıcılar: (ad, paket). Yalnız tek bir siteyi açan uygulamalar sayılmaz. */
    fun hepsi(c: Context): List<Pair<String, String>> = try { val pm = c.packageManager; pm.queryIntentActivities(genel(), PackageManager.MATCH_ALL).map { it.activityInfo.packageName }.distinct().filter { it != c.packageName && pm.getLaunchIntentForPackage(it) != null }.map { p -> pm.getApplicationLabel(pm.getApplicationInfo(p, 0)).toString() to p }.sortedBy { it.first.lowercase() } } catch (_: Exception) { emptyList() }
    /** Kullanılacak tarayıcının paketi; hiçbiri belli değilse null (Android'e bırakılır). */
    fun paket(c: Context): String? { val pm = c.packageManager; val s = Ayar(c).tarayici; if (s.isNotEmpty() && pm.getLaunchIntentForPackage(s) != null) return s
        val v = try { pm.resolveActivity(genel(), PackageManager.MATCH_DEFAULT_ONLY)?.activityInfo?.packageName } catch (_: Exception) { null }; return v?.takeIf { it != "android" && pm.getLaunchIntentForPackage(it) != null } }
    fun ad(c: Context): String = paket(c)?.let { p -> try { c.packageManager.let { it.getApplicationLabel(it.getApplicationInfo(p, 0)).toString() } } catch (_: Exception) { null } } ?: "Telefonun tarayıcısı"
    private fun sayfaMi(u: Uri) = u.scheme == "http" || u.scheme == "https"
    fun niyet(c: Context, u: Uri): Intent = Intent(Intent.ACTION_VIEW, u).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK).apply { if (sayfaMi(u)) paket(c)?.let { setPackage(it) } }
    /** Seçilen tarayıcıda, o açamazsa telefonun bulduğunda açar. */
    fun ac(c: Context, u: Uri): Boolean { for (i in listOf(niyet(c, u), Intent(Intent.ACTION_VIEW, u).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK))) try { c.startActivity(i); return true } catch (_: Exception) {}; return false }
}
