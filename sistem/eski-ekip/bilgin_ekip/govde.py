"""2.1 — Modele giden HER isteğin tek hazırlık yeri (OpenCode yolu, sohbet, denetçi, kabul listesi aynı kuraldan geçer).

Neden (araştırma 21.12.2026, kaynak koddan doğrulanmış):
* llama-server şablona «enable_thinking»i her zaman gönderiyor (varsayılan true). Üst düzey reasoning_effort:"off" tek başına
  HTTP 500 «Conflicting thinking settings» veriyor (llama.cpp #33743); enable_thinking:false + low/high/xhigh da 500.
  Doğru gövde: kapalı → yalnız {enable_thinking:false}; açık → yalnız {reasoning_effort: low|high|xhigh}. «medium» → 400.
* Qwen4 düşünme seviyeleri: ajan adımında «low» en iyi günlük ayar (high'dan 3–12 kat hızlı, başarı aynı); «off» araç durdurma
  kontrollerinde başarısız → ajan adımında kullanılmaz. 8.192 sınırında yüksek seviyeler kesildiği için kaybediyor → «en çok» geniş.
* Qwen4 Türkçe yanıtlarda Çince / Japonca / Korece / Kiril harf sızdırabiliyor (nicemleme, sıcaklık, istem çözmüyor) → yakala."""
import json
import re

# adım → (düşünme seviyesi, düşünme bütçesi, en çok üretim)
BUTCE = {
    "ajan": ("low", 2048, 16384),        # Kademe 1
    "duzeltme": ("high", 8192, 16384),   # Kademe 2
    "temiz": ("xhigh", 12288, 16384),    # Kademe 3 (sınırda kesilirse high)
    "denetci": ("high", 4096, 8192),
    "kabul": ("low", 1024, 2048),
    "sohbet": ("low", 1024, 4096),
    "yardimci": ("off", 0, 2048),        # araçsız kısa yardımcı istemler
}
SEVIYE = ("off", "low", "high", "xhigh")
ORNEKLEME = {
    "dusun": {"temperature": 1.0, "top_p": 0.95, "top_k": 20, "min_p": 0.0, "presence_penalty": 0.0, "repeat_penalty": 1.0},
    "off": {"temperature": 0.7, "top_p": 0.8, "top_k": 20, "min_p": 0.0, "presence_penalty": 0.0, "repeat_penalty": 1.0},
    "gemma": {"temperature": 0.3, "top_p": 0.95, "top_k": 64, "min_p": 0.0},
}

YABANCI = re.compile(r"[\u3040-\u30ff\u3400-\u4dbf\u4e00-\u9fff\uac00-\ud7af\u0400-\u04ff]")


def seviye_duzelt(s):
    s = (s or "off").lower()
    if s in ("medium", "orta"):
        return "high"
    if s in ("none", "kapali", "false"):
        return "off"
    return s if s in SEVIYE else "low"


def hazirla(j, seviye="off", butce=None, en_cok=None, aile="qwen", ornekleme=True):
    """Gövdeyi yerinde düzeltir ve döndürür. seviye: off|low|high|xhigh. butce: düşünme bütçesi (token). en_cok: max_tokens."""
    if not isinstance(j, dict):
        return j
    seviye = seviye_duzelt(seviye)
    for k in ("reasoning_effort", "reasoning", "thinking", "enable_thinking", "reasoning_budget_tokens", "thinking_budget_tokens"):
        j.pop(k, None)
    kw = dict(j.get("chat_template_kwargs") or {})
    for k in ("reasoning_effort", "enable_thinking"):
        kw.pop(k, None)
    if aile == "gemma":
        kw["enable_thinking"] = False      # denetçi: düşünmesiz, kısa JSON (işlemcide hız)
        if ornekleme:
            j.update(ORNEKLEME["gemma"])
    elif seviye == "off":
        kw["enable_thinking"] = False
        if ornekleme:
            j.update(ORNEKLEME["off"])
    else:
        kw["reasoning_effort"] = seviye
        if butce:
            j["reasoning_budget_tokens"] = int(butce)
        if ornekleme:
            j.update(ORNEKLEME["dusun"])
    j["chat_template_kwargs"] = kw
    if en_cok:
        j["max_tokens"] = int(en_cok)
    return j


def adim(ad):
    return BUTCE.get(ad, BUTCE["ajan"])


def hedef_kilidi_ekle(j, blok):
    """Sistem mesajının SONUNA iş boyunca bayt bayt aynı kısa blok (öneki bozmamak için sona)."""
    if not blok or not isinstance(j, dict):
        return j
    m = j.get("messages") or []
    if m and isinstance(m[0], dict) and m[0].get("role") == "system":
        c = m[0].get("content")
        if isinstance(c, str):
            if blok not in c:
                m[0]["content"] = c.rstrip() + "\n\n" + blok
        elif isinstance(c, list):
            if not any(isinstance(x, dict) and x.get("text") == blok for x in c):
                c.append({"type": "text", "text": blok})
    else:
        m.insert(0, {"role": "system", "content": blok})
        j["messages"] = m
    return j


def arguman_onar(j):
    """Geçmişteki araç çağrısının «arguments» değeri geçerli JSON NESNESİ değilse llama.cpp 500 verir (#35088). "{}" yapılır.
    Döner: onarılan sayısı."""
    n = 0
    for m in j.get("messages") or []:
        if not isinstance(m, dict):
            continue
        for tc in m.get("tool_calls") or []:
            f = tc.get("function") if isinstance(tc, dict) else None
            if not isinstance(f, dict):
                continue
            a = f.get("arguments")
            if isinstance(a, dict):
                f["arguments"] = json.dumps(a, ensure_ascii=False)
                continue
            try:
                ok = isinstance(json.loads(a), dict) if isinstance(a, str) and a.strip() else False
            except ValueError:
                ok = False
            if not ok:
                f["arguments"] = "{}"
                n += 1
    return n


def yabanci_harf(metin):
    """Türkçe çıktıya karışmış Çince / Japonca / Korece / Kiril harfleri. Döner: bulunan harfler (ilk 20) ya da ''."""
    return "".join(YABANCI.findall(metin or "")[:20])


def yabanci_serbest(*kaynaklar):
    """İstek ya da girdi dosyaları bu yazıları zaten içeriyorsa (çeviri, Rusça metin…) denetim kapanır."""
    return any(YABANCI.search(k or "") for k in kaynaklar)


def tahmini_token(j):
    """İsteğin yaklaşık token sayısı (Türkçe ~3,2 karakter / token). Sunucu sayısı bilinmezse bağlam devri için."""
    try:
        return int(len(json.dumps(j.get("messages") or [], ensure_ascii=False)) / 3.2)
    except (TypeError, ValueError):
        return 0
