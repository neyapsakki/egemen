"""Sahte llama-server: ekip akışını (yönetici → uzman → denetçi → danışman) Depo ile uçtan uca sınamak için senaryolu cevaplar."""
import json, re, sys, threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

KAYIT = []


def cagri(ad, arg, n):
    return {"role": "assistant", "content": "", "tool_calls": [{"id": "c%d" % n, "type": "function", "function": {"name": ad, "arguments": json.dumps(arg, ensure_ascii=False)}}]}


def _kabul(kul):
    """2.1 kabul listesi çıkarımı (sahte): isteğe göre kontrollü / kontrolsüz maddeler."""
    if "IKI_MADDE" in kul:
        return [{"metin": "a.txt oluşturulmuş", "kontrol": {"tur": "dosya_var", "deger": "a.txt"}},
                {"metin": "b.txt oluşturulmuş", "kontrol": {"tur": "dosya_var", "deger": "b.txt"}}]
    if "topla.py" in kul:      # 2.1: modelin «komut» kontrolü atılır (kesin sayılmaz); dosya / yazı kontrolleri istekte geçiyorsa kalır
        return [{"metin": "topla.py yazılmış", "kontrol": {"tur": "dosya_var", "deger": "topla.py"}},
                {"metin": "topla fonksiyonu var", "kontrol": {"tur": "metin_var", "dosya": "topla.py", "deger": "topla"}},
                {"metin": "Program çalışınca 5 yazıyor", "kontrol": {"tur": "komut", "deger": "echo 5 > cikti.txt"}}]
    return [{"metin": "İstenen iş eksiksiz yapılmış", "kontrol": None}]


def _denetci(kul, seed):
    """2.1 denetçi (sahte): ÇIKTILAR'daki ilk kod bloğunun ilk satırını alıntılar. SAHTE_ALINTI → uydurma alıntı;
    ANLASMAZLIK → örnekler (tohum) farklı karar verir; HATALI → karşılanmadı."""
    nolar = re.findall(r"(?m)^(M\d+)\. ", kul.split("KABUL MADDELERİ")[-1].split("PROGRAMIN YAPTIĞI")[0])
    blok = re.findall(r"```(?:diff)?\n(.*?)```", kul.split("ÇIKTILAR:")[-1], re.S)
    satirlar = [x.strip().lstrip("+") for b in blok for x in b.splitlines() if len(x.strip().lstrip("+")) >= 10 and not x.startswith(("---", "+++", "@@"))]
    alinti = satirlar[0] if satirlar else ""
    l = []
    for no in nolar:
        ok = "HATALI" not in kul
        if "ANLASMAZLIK" in kul:
            ok = seed == 101
        al = "bu cümle çıktıda hiç geçmiyor ve uydurma" if "SAHTE_ALINTI" in kul else alinti
        l.append({"no": no, "karsilandi": ok, "alinti": al if ok else "", "neden": "sahte"})
    return {"maddeler": l, "listede_olmayan_eksikler": []}


def cevap(m):
    sistem = m["messages"][0]["content"]
    kul = next((x["content"] for x in m["messages"] if x["role"] == "user"), "")
    if sistem.startswith("Kullanıcının isteğini, yapılan işin denetlenebileceği"):
        return {"role": "assistant", "content": json.dumps({"maddeler": _kabul(kul)}, ensure_ascii=False)}
    if sistem.startswith("Sen bağımsız ve titiz bir denetçisin"):
        return {"role": "assistant", "content": json.dumps(_denetci(kul, m.get("seed")), ensure_ascii=False)}
    if sistem.startswith("Sen bağımsız bir denetçisin"):      # 2.0 motor: temiz bağlamlı inceleme
        son = [x["content"] for x in m["messages"] if x["role"] == "user"][-1]
        ok = "HATALI" not in son and "(dosya değişmedi)" not in son
        return {"role": "assistant", "content": json.dumps({"gecti": ok, "eksikler": [] if ok else ["çıktı eksik"], "gerekce": "sahte inceleme"})}
    if sistem.startswith("Sen Egemen'sin"):      # 2.0 Egemen sohbet (tek çağrı)
        son = [x["content"] for x in m["messages"] if x["role"] == "user"][-1]
        return {"role": "assistant", "content": "Yerel model cevabı: " + son[:80]}
    araclar = [x for x in m["messages"] if x["role"] == "tool"]
    n = len(araclar)
    sen = re.findall(r"SENARYO:(\w+)", json.dumps(m["messages"], ensure_ascii=False))
    sen = sen[-1] if sen else "basit"
    if "YÖNETİCİ" in sistem:
        tur = "soru" if sen == "soru" else ("arastirma" if sen == "not" else "kod")
        return {"role": "assistant", "content": "```json\n" + json.dumps({"tur": tur, "ozet": "deneme işi (%s)" % sen, "adimlar": ["1. dosya yaz", "2. çalıştır"],
                                                                          "basari_olcutleri": ["merhaba.py çalışınca MERHABA yazar"], "riskli": False, "degisiklik_yapar": True}) + "\n```"}
    if "DANIŞMAN" in sistem:
        return {"role": "assistant", "content": "TAMAM. Danışman önerisi: önce dosyayı yaz, sonra python ile çalıştır."}
    if "DENETÇİ" in sistem:
        if n == 0:
            return cagri("komut", {"komut": "python3 merhaba.py"}, n)
        son = araclar[-1]["content"]
        gecti = "MERHABA" in son and sen not in ("hep_kal",)
        return cagri("karar", {"gecti": gecti, "kanit": "python3 merhaba.py çıktısı: %s" % son.splitlines()[-1][:60],
                               "eksikler": [] if gecti else ["çıktıda MERHABA yok"]}, n)
    if sen in ("xml", "dusunce") and "DENETÇİ" not in sistem and "YÖNETİCİ" not in sistem and "DANIŞMAN" not in sistem:
        c = cevap_basit(m, n, araclar, kul)
        f = c["tool_calls"][0]["function"]; arg = json.loads(f["arguments"])
        if sen == "xml":
            yazi = "<tool_call>\n<function=%s>\n%s\n</function>\n</tool_call>" % (f["name"], "\n".join("<parameter=%s>\n%s\n</parameter>" % (k, v) for k, v in arg.items()))
            return {"role": "assistant", "content": yazi}
        return {"role": "assistant", "content": "", "reasoning_content": "düşünüyorum… <tool_call>%s</tool_call>" % json.dumps({"name": f["name"], "arguments": arg}, ensure_ascii=False)}
    if sen == "soru":
        return cagri("bitti", {"ozet": "Cevap: 42."}, n)
    if sen == "not":
        if n == 0:
            return cagri("nota_ekle", {"baslik": "ÖRNEK Asistan notu", "metin": "Birinci.\n\nİkinci."}, n)
        return cagri("bitti", {"ozet": "Nota yazıldı: " + araclar[-1]["content"][:80]}, n)
    if sen == "riskli":
        if n == 0:
            return cagri("komut", {"komut": "Remove-Item -Recurse C:/onemli"}, n)
        return cagri("bitti", {"ozet": "Sonuç: " + araclar[-1]["content"][:120]}, n)
    if sen == "uzun":
        import time; time.sleep(1.0)
        return cagri("komut", {"komut": "echo bekle"}, n)
    if sen in ("hata", "hep_kal") and n < 4:
        return cagri("komut", {"komut": "python3 -c 'import sys; sys.exit(3)'"}, n)
    return cevap_basit(m, n, araclar, kul, sen)


def cevap_basit(m, n, araclar, kul, sen="basit"):
    yazildi = any("Yazıldı:" in a["content"] for a in araclar)
    if not yazildi:
        icerik = "print('MERHABA')\n" if sen != "hep_kal" else "print('selam')\n"
        if "TALİMAT" in kul:
            icerik = "print('MERHABA')  # talimatla\n"
        return cagri("dosya_yaz", {"yol": "merhaba.py", "icerik": icerik}, n)
    if not any("Çıkış kodu 0" in a["content"] and "MERHABA" in a["content"] for a in araclar) and n < 6:
        return cagri("komut", {"komut": "python3 merhaba.py"}, n)
    return cagri("bitti", {"ozet": "merhaba.py yazıldı ve çalıştırıldı.", "kontrol": "python3 merhaba.py"}, n)


class H(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def do_GET(self):
        self.send_response(200); self.send_header("Content-Type", "application/json"); self.end_headers(); self.wfile.write(b'{"status":"ok"}')

    def do_POST(self):
        m = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        KAYIT.append(m)
        c = cevap(m)
        j = {"choices": [{"message": c, "finish_reason": "tool_calls" if c.get("tool_calls") else "stop"}], "usage": {"prompt_tokens": max(100, len(json.dumps(m.get("messages"), ensure_ascii=False)) // 3), "completion_tokens": 20}}
        b = json.dumps(j, ensure_ascii=False).encode()
        self.send_response(200); self.send_header("Content-Type", "application/json"); self.send_header("Content-Length", str(len(b))); self.end_headers(); self.wfile.write(b)


if __name__ == "__main__":
    ThreadingHTTPServer(("127.0.0.1", int(sys.argv[1] if len(sys.argv) > 1 else 8099)), H).serve_forever()
