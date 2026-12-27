package com.bilgin.egemen.ekran

import android.app.Activity
import android.app.role.RoleManager
import android.content.Context
import android.content.Intent
import android.os.Build
import android.os.Bundle
import android.provider.Settings

/**
 * Telefonun «yardımcı uygulama» hareketi (güç düğmesine basılı tutma, alt köşeden çekme): önde duran uygulama kapanmadan Egemen dinlemeye başlar.
 * Kullanıcı Ayarlar'dan seçmedikçe telefonun kendi yardımcısı (Gemini) durur. Görünümü yoktur, açılır açılmaz kapanır.
 */
class AsistanActivity : Activity() {
    override fun onCreate(b: Bundle?) { super.onCreate(b)
        if (!(EkranServisi.BU?.asistan() ?: false)) startActivity(Intent(this, AyarActivity::class.java).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)); finish(); @Suppress("DEPRECATION") overridePendingTransition(0, 0) }
    companion object {
        /** null: bu telefonda sorulamıyor. */
        fun secili(c: Context): Boolean? = if (Build.VERSION.SDK_INT < 29) null else try { c.getSystemService(RoleManager::class.java)?.takeIf { it.isRoleAvailable(RoleManager.ROLE_ASSISTANT) }?.isRoleHeld(RoleManager.ROLE_ASSISTANT) } catch (_: Exception) { null }
        fun sayfa(c: Context): Intent = listOf(Settings.ACTION_VOICE_INPUT_SETTINGS, Settings.ACTION_MANAGE_DEFAULT_APPS_SETTINGS).map { Intent(it) }.firstOrNull { it.resolveActivity(c.packageManager) != null } ?: Intent(Settings.ACTION_MANAGE_DEFAULT_APPS_SETTINGS)
    }
}
