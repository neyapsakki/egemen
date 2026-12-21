"""Yerel model ile konuşma (llama.cpp «llama-server», OpenAI uyumlu /v1/chat/completions).

Düşünme ayarı: «off» (hızlı adımlar), «low», «high» (plan, denetim), «xhigh» (danışman). Qwen4'ün önerdiği örnekleme değerleri
kullanılır. Model aracı OpenAI biçiminde çağırmazsa yazının içindeki <tool_call>{...}</tool_call> ya da ```json bloğu da okunur."""
import json
import re
import time
import urllib.error
import urllib.request

from . import ayar

ORNEKLEME = {
    "off": {"temperature": 0.7, "top_p": 0.8, "top_k": 20, "min_p": 0.0, "presence_penalty": 1.5},
    "dusun": {"temperature": 1.0, "top_p": 0.95, "top_k": 20, "min_p": 0.0, "presence_penalty": 0.0},
}


class ModelHata(Exception):
    pass


class Cevap:
    def __init__(self, icerik="", dusunce="", araclar=None, kullanim=None, sure=0.0):
        self.icerik, self.dusunce, self.araclar, self.kullanim, self.sure = icerik or "", dusunce or "", araclar or [], kullanim or {}, sure

    def __repr__(self):
        return "Cevap(%r, araclar=%r)" % (self.icerik[:60], [a["ad"] for a in self.araclar])


_ARAC_ETIKET = re.compile(r"<tool_call>\s*(\{.*?\})\s*</tool_call>", re.S)
_JSON_BLOK = re.compile(r"```(?:json)?\s*(\{.*?\})\s*```", re.S)


_XML_ARAC = re.compile(r"<function=([\w.-]+)>(.*?)</function>", re.S)
_XML_PARAM = re.compile(r"<parameter=([\w.-]+)>\n?(.*?)\n?</parameter>", re.S)


def _xml_arac(metin, bilinen):
    """Qwen 3.5+ biçimi: <function=ad><parameter=x>değer</parameter></function> (sunucu çözemezse yazıya düşer)."""
    l = []
    for m in _XML_ARAC.finditer(metin or ""):
        if m.group(1) not in bilinen:
            continue
        arg = {}
        for p in _XML_PARAM.finditer(m.group(2)):
            v = p.group(2)
            if re.fullmatch(r"-?\d+", v.strip()):      # yalnız tam sayı ve doğru/yanlış çevrilir; yazı (dosya içeriği) olduğu gibi kalır
                v = int(v.strip())
            elif v.strip() in ("true", "false"):
                v = v.strip() == "true"
            arg[p.group(1)] = v
        l.append({"id": "x%d" % len(l), "ad": m.group(1), "arg": arg})
    return l


def _yazidan_arac(metin, bilinen):
    """Model aracı yazının içine koyduysa (bazı şablonlar / llama.cpp sürümleri) yakala."""
    x = _xml_arac(metin, bilinen)
    if x:
        return x
    l = []
    for m in list(_ARAC_ETIKET.finditer(metin)) or list(_JSON_BLOK.finditer(metin)):
        try:
            j = json.loads(m.group(1))
        except ValueError:
            continue
        ad = j.get("name") or j.get("arac") or j.get("tool")
        arg = j.get("arguments") or j.get("parametreler") or j.get("args") or {}
        if isinstance(arg, str):
            try:
                arg = json.loads(arg)
            except ValueError:
                arg = {}
        if ad in bilinen:
            l.append({"id": "y%d" % len(l), "ad": ad, "arg": arg})
    return l


def json_cikar(metin):
    """Yazının içindeki ilk geçerli JSON nesnesini döndürür (``` bloğu ya da düz)."""
    for m in _JSON_BLOK.finditer(metin or ""):
        try:
            return json.loads(m.group(1))
        except ValueError:
            pass
    s = metin or ""
    bas = s.find("{")
    while bas >= 0:
        derin, tirnak, kac = 0, False, False
        for i in range(bas, len(s)):
            c = s[i]
            if tirnak:
                if kac:
                    kac = False
                elif c == "\\":
                    kac = True
                elif c == '"':
                    tirnak = False
            elif c == '"':
                tirnak = True
            elif c == "{":
                derin += 1
            elif c == "}":
                derin -= 1
                if derin == 0:
                    try:
                        return json.loads(s[bas:i + 1])
                    except ValueError:
                        break
        bas = s.find("{", bas + 1)
    return None


class Model:
    def __init__(self, adres=None, ad=None, kurtar=None):
        """kurtar: model sunucusu çöktüyse onu yeniden başlatan işlev (işçi verir); bir kez denenir."""
        self.kurtar = kurtar
        a = ayar.oku()["model"]
        self.adres = (adres or a["adres"]).rstrip("/")
        self.ad = ad or a.get("ad") or "yerel"
        self.toplam = {"girdi": 0, "cikti": 0, "istek": 0, "sure": 0.0}

    def hazir_mi(self, sure=3):
        try:
            with urllib.request.urlopen(self.adres + "/health", timeout=sure) as r:
                return r.status == 200
        except Exception:      # noqa: BLE001
            return False

    def sohbet(self, mesajlar, araclar=None, dusunme="off", en_cok=8192, sure=1800, json_kip=False):
        govde = {"model": self.ad, "messages": mesajlar, "max_tokens": en_cok, "stream": False}
        govde.update(ORNEKLEME["off" if dusunme == "off" else "dusun"])
        govde["reasoning_effort"] = dusunme
        govde["chat_template_kwargs"] = {"reasoning_effort": dusunme, "enable_thinking": dusunme != "off"}
        if araclar:
            govde["tools"] = [{"type": "function", "function": {"name": a["ad"], "description": a["aciklama"], "parameters": a["parametreler"]}}
                              for a in araclar]
            govde["tool_choice"] = "auto"
            govde["parallel_tool_calls"] = False
        if json_kip:
            govde["response_format"] = {"type": "json_object"}
        t0 = time.time()
        veri = json.dumps(govde, ensure_ascii=False).encode("utf-8")
        for deneme in range(3):
            try:
                with urllib.request.urlopen(urllib.request.Request(self.adres + "/v1/chat/completions", data=veri,
                                                                   headers={"Content-Type": "application/json"}), timeout=sure) as r:
                    j = json.loads(r.read().decode("utf-8"))
                break
            except urllib.error.HTTPError as e:
                metin = e.read().decode("utf-8", "replace")[:500]
                if e.code == 400 and json_kip and "response_format" in govde:      # bazı sürümler desteklemez
                    del govde["response_format"]
                    veri = json.dumps(govde, ensure_ascii=False).encode("utf-8")
                    continue
                if e.code in (500, 503) and deneme < 2:
                    time.sleep(3 * (deneme + 1))
                    continue
                raise ModelHata("Model hatası %d: %s" % (e.code, metin)) from None
            except (urllib.error.URLError, OSError) as e:
                if deneme < 2:
                    if deneme == 1 and self.kurtar and not self.hazir_mi():      # sunucu kapanmış: yeniden başlat
                        self.kurtar()
                    else:
                        time.sleep(3 * (deneme + 1))
                    continue
                raise ModelHata("Modele ulaşılamadı: %s" % e) from None
        sec = (j.get("choices") or [{}])[0].get("message") or {}
        icerik = sec.get("content") or ""
        dusunce = sec.get("reasoning_content") or ""
        if not dusunce and "<think>" in icerik:
            m = re.search(r"<think>(.*?)</think>", icerik, re.S)
            if m:
                dusunce, icerik = m.group(1), icerik.replace(m.group(0), "")
        l = []
        for t in sec.get("tool_calls") or []:
            f = t.get("function") or {}
            arg = f.get("arguments") or {}
            if isinstance(arg, str):
                try:
                    arg = json.loads(arg) if arg.strip() else {}
                except ValueError:
                    arg = {"_bozuk": arg}
            l.append({"id": t.get("id") or "c%d" % len(l), "ad": f.get("name"), "arg": arg})
        if not l and araclar:
            bilinen = {a["ad"] for a in araclar}
            # bilinen llama.cpp hatası: araç çağrısı düşünce bölümüne düşebiliyor; önce cevapta, sonra düşüncenin sonunda ara
            l = _yazidan_arac(icerik, bilinen) or _yazidan_arac(dusunce[-6000:], bilinen)
            if l:
                icerik = _ARAC_ETIKET.sub("", _XML_ARAC.sub("", icerik)).replace("<tool_call>", "").replace("</tool_call>", "").strip()
        k = j.get("usage") or {}
        self.toplam["girdi"] += k.get("prompt_tokens", 0)
        self.toplam["cikti"] += k.get("completion_tokens", 0)
        self.toplam["istek"] += 1
        self.toplam["sure"] += time.time() - t0
        return Cevap(icerik.strip(), dusunce.strip(), l, k, time.time() - t0)
