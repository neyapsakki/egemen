package com.bilgin.egemen.ekran

import android.content.Context
import org.json.JSONArray
import org.json.JSONObject
import java.net.HttpURLConnection
import java.net.URL
import java.util.concurrent.Executors

/** 1.0.24 — İnternet yokken söylenen notlar telefonda durur; internet gelince sırasıyla Depo'ya yazılır. Depo «aldım» demeden silinmez. */
object NotKuyruk {
    private val hv = Executors.newSingleThreadExecutor(); private val kilit = Any()
    private fun p(c: Context) = c.applicationContext.getSharedPreferences("egemen_notlar", Context.MODE_PRIVATE)
    private fun oku(c: Context) = try { val a = JSONArray(p(c).getString("l", "[]")); (0 until a.length()).map { a.getJSONObject(it) } } catch (e: Exception) { emptyList() }
    private fun yaz(c: Context, l: List<JSONObject>) = p(c).edit().putString("l", JSONArray(l).toString()).commit()
    fun ekle(c: Context, metin: String, notId: Int): String { val id = java.util.UUID.randomUUID().toString(); synchronized(kilit) { yaz(c, oku(c) + JSONObject().put("kimlik", id).put("metin", metin).put("ms", System.currentTimeMillis()).put("not_id", notId)) }; return id }
    fun sil(c: Context, kimlik: String): Boolean = synchronized(kilit) { val l = oku(c); yaz(c, l.filter { it.getString("kimlik") != kimlik }); l.any { it.getString("kimlik") == kimlik } }
    /** (kimlik, metin, ne zaman söylendi) */
    fun liste(c: Context) = synchronized(kilit) { oku(c) }.map { Triple(it.getString("kimlik"), it.getString("metin"), it.getLong("ms")) }

    /** [sonra]: Depo'nun son nota verdiği cevap; yazılamadıysa null (not telefonda durur, sonra yeniden denenir). */
    fun gonder(c0: Context, sonra: ((JSONObject?) -> Unit)? = null) { val c = c0.applicationContext; if (synchronized(kilit) { oku(c) }.isEmpty()) return
        hv.execute { val a = Ayar(c); var son: JSONObject? = null; try { if (!a.bagli || !SesModeli.internetVar(c)) return@execute
            for (o in synchronized(kilit) { oku(c) }) try {
                val h = (URL(a.adres + "/v1/egemen/not?istek_id=" + o.getString("kimlik")).openConnection() as HttpURLConnection).apply { connectTimeout = 7000; readTimeout = 20000; requestMethod = "POST"; doOutput = true; setRequestProperty("Authorization", "Bearer " + a.anahtar); setRequestProperty("Content-Type", "application/json") }
                h.outputStream.use { it.write(JSONObject().put("metin", o.getString("metin")).apply { if (o.optInt("not_id") > 0) put("not_id", o.getInt("not_id")) }.toString().toByteArray()) }
                if (h.responseCode != 200) { son = null; return@execute }; son = try { JSONObject(h.inputStream.bufferedReader().readText()) } catch (_: Exception) { JSONObject() }; h.disconnect(); sil(c, o.getString("kimlik"))
            } catch (_: Exception) { son = null; return@execute }
            } finally { val x = son; if (sonra != null) android.os.Handler(android.os.Looper.getMainLooper()).post { sonra(x) } } }
    }
}
