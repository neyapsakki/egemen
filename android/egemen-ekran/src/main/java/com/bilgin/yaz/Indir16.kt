package com.bilgin.yaz

import kotlin.math.PI
import kotlin.math.cos
import kotlin.math.sin

/** Her hızdaki, her kanaldaki sesi ses tanımanın istediği biçime (16 kHz, tek kanal, 16 bit) çevirir. Parça parça beslenir. Android'e bağımlı değildir. */
class Indir16(private val hiz: Int, private val kanal: Int) {
    private val adim = hiz / 16000.0; private val yari = if (hiz <= 16000) 0 else (12 * adim).toInt().coerceIn(8, 160)
    /** Alçak geçiren süzgeç: 16 kHz'e inerken üst sesler geri katlanmasın. */
    private val suz: FloatArray = if (yari == 0) floatArrayOf(1f) else { val k = 7200.0 / hiz; val a = DoubleArray(2 * yari + 1) { i -> val n = i - yari; (if (n == 0) 2 * k else sin(2 * PI * k * n) / (PI * n)) * (0.54 - 0.46 * cos(2 * PI * i / (2 * yari))) }; val t = a.sum(); FloatArray(a.size) { (a[it] / t).toFloat() } }
    private var bek = FloatArray(yari); private var yer = 0.0      // bek: işlenmeyi bekleyen örnekler; yer: sıradaki çıkışın bek içindeki yeri (yari kaydırılmış)
    private fun suzulmus(i: Int): Float { if (yari == 0) return bek[i]; var t = 0f; for (j in suz.indices) t += suz[j] * bek[i - yari + j]; return t }
    /** [x]: kanalları iç içe, -1..1. */
    fun ver(x: FloatArray, n: Int = x.size): ByteArray { val c = n / kanal; val y = FloatArray(bek.size + c); bek.copyInto(y); for (i in 0 until c) { var t = 0f; for (k in 0 until kanal) t += x[i * kanal + k]; y[bek.size + i] = t / kanal }; bek = y
        val o = java.io.ByteArrayOutputStream(); var son = yari.toDouble() + yer; var a0 = -1; var v0 = 0f; var v1 = 0f
        while (son + 1 + yari < bek.size) { val i = son.toInt(); val f = (son - i).toFloat(); if (i != a0) { v0 = if (i == a0 + 1) v1 else suzulmus(i); v1 = suzulmus(i + 1); a0 = i }; val s = ((v0 + (v1 - v0) * f) * 32767f).toInt().coerceIn(-32768, 32767); o.write(s and 255); o.write(s shr 8 and 255); son += adim }
        val at = (son.toInt() - yari).coerceIn(0, bek.size); bek = bek.copyOfRange(at, bek.size); yer = son - at - yari; return o.toByteArray() }
}
