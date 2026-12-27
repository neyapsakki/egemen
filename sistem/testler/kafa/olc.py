"""Küçük yapay zekâ modeli, dağınık Türkçe sözden ne istendiğini kaçta kaç anlıyor? llama-server 8090'da açık olmalı."""
import json, os, re, time, urllib.request
A = """hatirlat: ileri bir zamanda haber verme, alarm, uyandırma; ileri zamanlı bir işini söylüyorsa da budur
hatirlatma_liste: kurulu hatırlatmaları, günün ya da haftanın işlerini sorma
hatirlatma_sil: hatırlatmayı iptal etme
hatirlatma_tasi: hatırlatmanın zamanını değiştirme, erteleme
sayac: birkaç dakikalık geri sayım
not_al: söylenen bilgiyi nota yazma
listeye_ekle: alışveriş ya da iş listesine ekleme
listeden_cikar: listeden çıkarma
not_ara: daha önce yazdığı bir bilgiyi notlarında bulma
tabloya_ekle: harcanan ya da gelen parayı tabloya yazma
tablo_toplam: tablodan toplam, ne kadar harcadığını sorma
hesap: matematik
doviz: dolar, euro, altın fiyatı
hava: hava durumu
haber: haberler, gündem
kisi_ara: birini telefonla arama
mesaj: birine mesaj yazma, haber iletme
uygulama_ac: bir uygulamayı açma
uygulamada_ara: YouTube, Trendyol gibi bir uygulamada bir şey arama
harita: yer bulma, yol tarifi, uzaklık
telefon_ayar: ses, fener, ekran parlaklığı, wifi, bluetooth
muzik: müziği durdurma, sonraki şarkı
saat_tarih: saat ya da tarih sorma
telefon_durum: şarj, pil
soru: bilgi sorusu, sohbet, yukarıdakilerin hiçbiri"""
ISLER = [x.split(":")[0] for x in A.splitlines()]
SIS = "Sen bir telefon asistanısın. Kullanıcının dağınık Türkçe sözünden ne istediğini bul. Söz sesten yazıya çevrildiği için virgüller ve kimi sözcükler yanlış olabilir.\nŞu an: 27 Aralık 2026 Pazar, saat 10:00.\nİşler:\n" + A + "\nCevabı yalnız JSON olarak ver: is = yukarıdaki işlerden biri; konu = işin konusu (ne hatırlatılacak, ne yazılacak, ne aranacak; kısa); zaman = sözde geçen zaman, saat ise SS:DD biçiminde, yoksa boş."
SEMA = {"type": "object", "properties": {"is": {"type": "string", "enum": ISLER}, "konu": {"type": "string", "maxLength": 80}, "zaman": {"type": "string", "maxLength": 40}}, "required": ["is", "konu", "zaman"], "additionalProperties": False}
def sor(s, sis=SIS, sema=SEMA, n=90):
    g = {"messages": [{"role": "system", "content": sis}, {"role": "user", "content": s}], "temperature": 0, "max_tokens": n, "cache_prompt": True, "chat_template_kwargs": {"enable_thinking": False}}
    if sema: g["response_format"] = {"type": "json_schema", "json_schema": {"name": "is", "schema": sema, "strict": True}}
    r = urllib.request.Request("http://localhost:8090/v1/chat/completions", json.dumps(g).encode(), {"Content-Type": "application/json"}); return json.load(urllib.request.urlopen(r, timeout=300))
kucuk = lambda s: s.replace("I", "ı").replace("İ", "i").lower()
sor("merhaba"); dogru = konulu = 0; sure = []; top = 0
for x in open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "sozler.txt"), encoding="utf-8").read().splitlines():
    s, is_, *k = x.split("|"); k = [z for z in k if z]; t = time.time()
    try: c = json.loads(sor(s)["choices"][0]["message"]["content"])
    except Exception as e: c = {"is": "HATA", "konu": str(e)[:80], "zaman": ""}
    sure.append(time.time() - t); top += 1; a = c["is"] == is_; b = a and (not k or any(kucuk(z) in kucuk(c["konu"] + " " + c["zaman"]) for z in k)); dogru += a; konulu += b
    print("KFA", "OK  " if b else "YARI" if a else "HATA", "%.1f sn" % sure[-1], s, "→", json.dumps(c, ensure_ascii=False), "" if a else "beklenen " + is_, flush=True)
print("KFA SONUÇ %s: iş %d/%d, konusuyla %d/%d, ortalama %.1f sn, en uzun %.1f sn" % (os.environ.get("M"), dogru, top, konulu, top, sum(sure) / len(sure), max(sure)), flush=True)
for s in ["Atatürk kaç yılında doğdu?", "Hamur neden ekşir?", "Bana kısa bir fıkra anlat.", "Çankırı'nın plakası kaç?", "Canım çok sıkılıyor."]:
    t = time.time(); r = sor(s, "Sen kısa ve doğru cevap veren Türkçe bir asistansın. En çok iki cümle. Bilmiyorsan bilmiyorum de.", None, 120); print("KFA CEVAP %.1f sn" % (time.time() - t), s, "→", r["choices"][0]["message"]["content"].replace("\n", " "), "| hız", round(r.get("timings", {}).get("predicted_per_second", 0), 1), flush=True)
