"""«Kafa»: Türkçe cümle vektörü modeli + kendi örneklerimiz + MASSIVE tr-TR (CC BY 4.0) → ne istendiğini bulan küçük model.
Çıktı: /tmp/kafa/{kafa.onnx(.1,.2), kafaheceler.txt, kafa.bin} ve ölçümler. Sınama: sozler.txt (kendi zor sözlerimiz), yeni.txt (sonradan yazılmış), MASSIVE test (başkalarının yazdığı)."""
import hashlib, io, json, os, struct, sys, tarfile, time, urllib.request
import numpy as np, torch
from sentence_transformers import SentenceTransformer
from sklearn.linear_model import LogisticRegression
M = sys.argv[1]; B = os.path.dirname(os.path.abspath(__file__)); C = "/tmp/kafa"; os.makedirs(C, exist_ok=True)
ES = {"alarm_set": "hatirlat", "calendar_set": "hatirlat", "alarm_query": "hatirlatma_liste", "calendar_query": "hatirlatma_liste", "alarm_remove": "hatirlatma_sil", "calendar_remove": "hatirlatma_sil", "lists_createoradd": "listeye_ekle", "lists_remove": "listeden_cikar", "weather_query": "hava", "news_query": "haber", "datetime_query": "saat_tarih",
      "audio_volume_up": "telefon_ayar", "audio_volume_down": "telefon_ayar", "audio_volume_mute": "telefon_ayar", "audio_volume_other": "telefon_ayar", "qa_currency": "doviz", "qa_maths": "hesap", "qa_factoid": "soru", "qa_definition": "soru", "general_joke": "soru", "general_quirky": "soru", "general_greet": "soru", "cooking_recipe": "soru", "cooking_query": "soru", "recommendation_locations": "harita"}
def massive():
    r = urllib.request.urlopen("https://amazon-massive-nlu-dataset.s3.amazonaws.com/amazon-massive-dataset-1.0.tar.gz", timeout=300).read(); t = tarfile.open(fileobj=io.BytesIO(r)); f = next(n for n in t.getnames() if n.endswith("tr-TR.jsonl")); d = {"train": [], "test": []}
    for l in t.extractfile(f): o = json.loads(l); a = ES.get(o["intent"]); p = "test" if o["partition"] == "test" else "train"; a and d[p].append((o["utt"], a))
    return d
def oku(ad): return [(l.split("|")[0], l.split("|")[1]) for l in open(B + "/" + ad, encoding="utf-8").read().splitlines() if "|" in l] if os.path.exists(B + "/" + ad) else []
kendi = []; ad = ""
for s in open(B + "/egitim.txt", encoding="utf-8").read().splitlines():
    if s.startswith("#"): ad = s[1:]
    elif s.strip(): kendi.append((s.strip(), ad))
ms = massive(); rng = np.random.RandomState(1); say = {}; mt = []
for i in rng.permutation(len(ms["train"])):
    x = ms["train"][i]; say[x[1]] = say.get(x[1], 0) + 1
    if say[x[1]] <= 250: mt.append(x)
sinama = {"kendi zor sözler": oku("sozler.txt"), "yeni sözler": oku("yeni.txt"), "başkalarının sözleri": [ms["test"][i] for i in rng.permutation(len(ms["test"]))[:800]]}
print("KFA eğitim: kendi %d, MASSIVE %d" % (len(kendi), len(mt)), {k: len(v) for k, v in sinama.items()}, flush=True)
m = SentenceTransformer(M); print("KFA model", M, type(m[0].auto_model).__name__, "sözlük", len(m.tokenizer), "boy", m.get_sentence_embedding_dimension(), "havuz", m[1].get_config_dict(), "lower", getattr(m.tokenizer, "do_lower_case", None), flush=True)
def vek(l): return m.encode([x[0] for x in l], normalize_embeddings=True, batch_size=64)
def olc(ad, sin, p, T, yaz=False):
    k = p.argmax(1); g = p.max(1); y = np.array([sin[i] == t[1] for i, t in zip(k, T)]); e = g >= .5; print("KFA SONUÇ %s: %d/%d (%%%d) · emin olduğu %d sözde %d doğru" % (ad, y.sum(), len(T), 100 * y.mean(), e.sum(), y[e].sum()), flush=True)
    if yaz: [print("KFA    ", t[0], "→", sin[i], "%.2f" % q, "beklenen", t[1]) for t, i, q, z in zip(T, k, g, y) if not z]
for ad, ek, kat in (("yalnız kendi", [], 1), ("kendi + MASSIVE", mt, 6)):
    X = kendi + ek; w = np.array([kat] * len(kendi) + [1] * len(ek)); c = LogisticRegression(C=20, max_iter=4000).fit(vek(X), [x[1] for x in X], sample_weight=w)
    for s, T in sinama.items():
        if T: olc(ad + " / " + s, c.classes_, c.predict_proba(vek(T)), T, ek and s != "başkalarının sözleri")
# ---- telefona: int8 ONNX
class Sar(torch.nn.Module):
    def __init__(s): super().__init__(); s.a = m[0].auto_model; s.cls = bool(m[1].get_config_dict().get("pooling_mode_cls_token") or m[1].get_config_dict().get("pooling_mode") == "cls")
    def forward(s, ids, maske):
        h = s.a(input_ids=ids, attention_mask=maske).last_hidden_state; v = h[:, 0] if s.cls else (h * maske.unsqueeze(-1)).sum(1) / maske.sum(1, keepdim=True).clamp(min=1); return torch.nn.functional.normalize(v, dim=1)
s = Sar().cpu().eval(); o = m.tokenizer(["merhaba dünya nasılsın"], return_tensors="pt")
torch.onnx.export(s, (o["input_ids"], o["attention_mask"]), C + "/tam.onnx", input_names=["ids", "maske"], output_names=["v"], dynamic_axes={"ids": {0: "n", 1: "t"}, "maske": {0: "n", 1: "t"}, "v": {0: "n"}}, opset_version=17, dynamo=False)
from onnxruntime.quantization import quantize_dynamic, QuantType; import onnxruntime as ort
quantize_dynamic(C + "/tam.onnx", C + "/kafa.onnx", weight_type=QuantType.QInt8); os.remove(C + "/tam.onnx"); so = ort.SessionOptions(); so.intra_op_num_threads = 2; q = ort.InferenceSession(C + "/kafa.onnx", so)
def qv(l):
    r = []
    for x in l: z = m.tokenizer([x[0]], return_tensors="np", truncation=True, max_length=48); r.append(q.run(None, {"ids": z["input_ids"].astype("int64"), "maske": z["attention_mask"].astype("int64")})[0][0])
    return np.array(r)
X = kendi + mt; w = np.array([6] * len(kendi) + [1] * len(mt)); t = time.time(); Q = qv(X); print("KFA int8 söz başına %.1f ms, dosya %.1f MB" % ((time.time() - t) / len(X) * 1000, os.path.getsize(C + "/kafa.onnx") / 1e6)); c = LogisticRegression(C=20, max_iter=4000).fit(Q, [x[1] for x in X], sample_weight=w)
for s_, T in sinama.items():
    if T: olc("INT8 / " + s_, c.classes_, c.predict_proba(qv(T)), T)
W = np.concatenate([c.coef_, c.intercept_[:, None]], 1).astype("<f4"); open(C + "/kafa.bin", "wb").write(("\n".join(c.classes_) + "\n\n").encode() + W.tobytes()); v = m.tokenizer.get_vocab(); open(C + "/kafaheceler.txt", "w", encoding="utf-8").write("\n".join(sorted(v, key=v.get)) + "\n")
json.dump([{"soz": x[0], "ids": m.tokenizer(x[0], truncation=True, max_length=48)["input_ids"], "is": c.classes_[c.predict_proba(qv([x])).argmax()]} for x in sinama["kendi zor sözler"] + sinama["yeni sözler"] + kendi[::6]], open(C + "/ornek.json", "w", encoding="utf-8"), ensure_ascii=False)
h = open(C + "/kafa.onnx", "rb").read(); n = 60_000_000; [open("%s/kafa.onnx.%d" % (C, i), "wb").write(h[i * n:(i + 1) * n]) for i in range((len(h) + n - 1) // n)]
for f in sorted(os.listdir(C)): b = open(C + "/" + f, "rb").read(); print("KFA dosya", f, len(b), hashlib.sha256(b).hexdigest())
