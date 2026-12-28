package com.bilgin.egemen.ekran

import android.content.Context
import android.content.Intent
import android.net.Uri

/** Kullanıcının isterse yanına koyduğu başka uygulamalar (kurmayı ve kaldırmayı telefon kendisi sorar). */
object Baska {
    const val DICIO = "org.stypox.dicio"; const val TERMUX = "com.termux"
    fun kurulu(c: Context, p: String) = c.packageManager.getLaunchIntentForPackage(p) != null
    fun ac(c: Context, p: String) = try { c.startActivity(c.packageManager.getLaunchIntentForPackage(p)!!.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)); true } catch (_: Exception) { false }
    fun sayfa(c: Context, u: String) = try { c.startActivity(Intent(Intent.ACTION_VIEW, Uri.parse(u)).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)); true } catch (_: Exception) { false }
    /** Önce mağaza, yoksa tarayıcıdaki mağaza sayfası. */
    fun magaza(c: Context, p: String) = sayfa(c, "market://details?id=$p") || sayfa(c, "https://play.google.com/store/apps/details?id=$p")
    fun kaldir(c: Context, p: String) = try { c.startActivity(Intent(Intent.ACTION_DELETE, Uri.parse("package:$p")).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)); true } catch (_: Exception) { false }
}
