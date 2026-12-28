"""«Kafa»nın uçtan uca eğitimi (açık lisanslı BERT'ten). Önceki ölçüm sözleri 2. eğitimde eğitime katıldı; son3.txt yalnız en sonda bir kez ölçülür."""
import hashlib, io, json, os, sys, tarfile, time, urllib.request, random
import numpy as np, torch
from transformers import AutoTokenizer, AutoModel, get_linear_schedule_with_warmup
B = os.path.dirname(os.path.abspath(__file__)); C = "/tmp/kafa"; os.makedirs(C, exist_ok=True); M = sys.argv[1]; TUR = int(sys.argv[2]) if len(sys.argv) > 2 else 4; KAT = int(sys.argv[3]) if len(sys.argv) > 3 else 4; torch.manual_seed(7); random.seed(7); np.random.seed(7)
kod = open(B + "/egit.py", encoding="utf-8").read(); exec(kod[kod.index("ES = {"):kod.index("kendi = []")]); kendi = []; ad = ""
for s in (open(B + "/egitim.txt", encoding="utf-8").read() + "\n" + open(B + "/egitim2.txt", encoding="utf-8").read() + "\n" + open(B + "/egitim3.txt", encoding="utf-8").read()).splitlines():
    if s.startswith("#"): ad = s[1:]
    elif s.strip(): kendi.append((s.strip(), ad))
ms = massive(); random.shuffle(ms["train"]); say = {}; mt = []
for x in ms["train"]:
    say[x[1]] = say.get(x[1], 0) + 1
    if say[x[1]] <= 300: mt.append(x)
SIN = sorted({a for _, a in kendi}); N = {a: i for i, a in enumerate(SIN)}; T = {"kendi zor sözler": oku("sozler.txt"), "yeni sözler": oku("yeni.txt"), "son3": oku("son3.txt"), "SON rahat (hiç bakılmadı)": oku("rahatson.txt"), "başkalarının sözleri": random.Random(1).sample(ms["test"], 800)}
print("KFA eğitim kendi %d, MASSIVE %d, sınıf %d, model %s" % (len(kendi), len(mt), len(SIN), M), flush=True)
tk = AutoTokenizer.from_pretrained(M); g = AutoModel.from_pretrained(M)
class Kafa(torch.nn.Module):
    def __init__(s): super().__init__(); s.g = g; s.d = torch.nn.Dropout(.1); s.w = torch.nn.Linear(g.config.hidden_size, len(SIN))
    def forward(s, ids, maske): h = s.g(input_ids=ids, attention_mask=maske).last_hidden_state; return s.w(s.d((h * maske.unsqueeze(-1)).sum(1) / maske.sum(1, keepdim=True).clamp(min=1)))
m = Kafa(); X = kendi * KAT + mt; top = TUR * (len(X) // 32 + 1); op = torch.optim.AdamW([{"params": m.g.parameters(), "lr": 3e-5}, {"params": m.w.parameters(), "lr": 1e-3}], weight_decay=.01); sc = get_linear_schedule_with_warmup(op, top // 10, top)
SEB = open(B + "/sebep.txt", encoding="utf-8").read().split("\n")
SEB = [x for x in SEB if x]
def boz(s):      # ses tanımanın yaptığı gibi: virgül, büyük harf, dolgu
    r = random.random(); w = s.split()
    if random.random() < .22 and len(w) < 12:      # insan işi sebebiyle söyler: sebep başa ya da sona gelir, niyeti değiştirmez
        q = random.choice(SEB); s = s.rstrip(".?!") + ", " + q if random.random() < .7 else q + ", " + s[0].lower() + s[1:]; w = s.split()
    if r < .15 and len(w) > 3: i = random.randrange(1, len(w)); w[i - 1] += ","; s = " ".join(w)
    elif r < .3: s = random.choice(["ya ", "şey ", "bak ", "hadi ", "bana ", "bir "]) + s
    elif r < .4: s = s + random.choice([" ya", " bakalım", " lütfen", " tamam mı", " hadi"])
    elif r < .5 and len(w) > 4: del w[random.randrange(len(w))]; s = " ".join(w)
    return s[0].upper() + s[1:] + random.choice(["", ".", "?"]) if random.random() < .5 else s
def olc(f, son=False):
    for ad, l in T.items():
        if ad.startswith("SON") and not son: continue
        P = f([x[0] for x in l]); k = P.argmax(1); q = P.max(1); y = np.array([SIN[i] == x[1] for i, x in zip(k, l)]); e = q >= .7; print("KFA SONUÇ %s: %d/%d (%%%d) · emin %d, doğru %d" % (ad, y.sum(), len(l), 100 * y.mean(), e.sum(), y[e].sum()), flush=True)
        if ad == "yeni sözler" or son and ad.startswith("SON"): [print("KFA    ", x[0], "→", SIN[i], "%.2f" % z, "beklenen", x[1]) for x, i, z, o in zip(l, k, q, y) if not o]
def tahmin(l):
    m.eval(); r = []
    with torch.no_grad():
        for i in range(0, len(l), 64): z = tk(l[i:i + 64], padding=True, truncation=True, max_length=48, return_tensors="pt"); r.append(torch.softmax(m(z["input_ids"], z["attention_mask"]), 1).numpy())
    return np.concatenate(r)
t0 = time.time()
for e in range(TUR):
    random.shuffle(X); m.train(); L = 0
    for i in range(0, len(X), 32):
        b = X[i:i + 32]; z = tk([boz(x[0]) for x in b], padding=True, truncation=True, max_length=48, return_tensors="pt"); k = torch.nn.functional.cross_entropy(m(z["input_ids"], z["attention_mask"]), torch.tensor([N[x[1]] for x in b]), label_smoothing=.05); k.backward(); torch.nn.utils.clip_grad_norm_(m.parameters(), 1.); op.step(); sc.step(); op.zero_grad(); L += float(k.detach())
    print("KFA tur %d kayıp %.3f %d sn" % (e + 1, L / (len(X) // 32 + 1), time.time() - t0), flush=True); olc(tahmin)
m.eval(); z = tk(["merhaba dünya nasılsın"], return_tensors="pt")
torch.onnx.export(m, (z["input_ids"], z["attention_mask"]), C + "/tam.onnx", input_names=["ids", "maske"], output_names=["p"], dynamic_axes={"ids": {0: "n", 1: "t"}, "maske": {0: "n", 1: "t"}, "p": {0: "n"}}, opset_version=17, dynamo=False)
from onnxruntime.quantization import quantize_dynamic, QuantType; import onnxruntime as ort
quantize_dynamic(C + "/tam.onnx", C + "/kafa.onnx", weight_type=QuantType.QInt8); os.remove(C + "/tam.onnx"); so = ort.SessionOptions(); so.intra_op_num_threads = 2; q = ort.InferenceSession(C + "/kafa.onnx", so)
def kucuk(l):
    r = []
    for x in l: z = tk([x], return_tensors="np", truncation=True, max_length=48); p = q.run(None, {"ids": z["input_ids"].astype("int64"), "maske": z["attention_mask"].astype("int64")})[0][0]; p = np.exp(p - p.max()); r.append(p / p.sum())
    return np.array(r)
print("KFA ---- telefona giden küçültülmüş hâli"); olc(kucuk, True); v = tk.get_vocab(); open(C + "/kafaheceler.txt", "w", encoding="utf-8").write("\n".join(sorted(v, key=v.get)) + "\n"); open(C + "/kafasinif.txt", "w").write("\n".join(SIN) + "\n"); print("KFA lower", getattr(tk, "do_lower_case", None), "sözlük", len(v), tk.special_tokens_map)
o = [x[0] for l in ("kendi zor sözler", "yeni sözler") for x in T[l]] + ["İstanbul'a IŞIK 12:30 %18, Âlâ kâğıt!"]; P = kucuk(o); json.dump([{"soz": s, "ids": tk(s, truncation=True, max_length=48)["input_ids"], "is": SIN[p.argmax()], "g": round(float(p.max()), 3)} for s, p in zip(o, P)], open(C + "/ornek.json", "w", encoding="utf-8"), ensure_ascii=False)
h = open(C + "/kafa.onnx", "rb").read(); os.remove(C + "/kafa.onnx"); n = 60_000_000; [open("%s/kafa.onnx.%d" % (C, i), "wb").write(h[i * n:(i + 1) * n]) for i in range((len(h) + n - 1) // n)]; print("KFA boy", len(h), hashlib.sha256(h).hexdigest())
for f in sorted(os.listdir(C)): b = open(C + "/" + f, "rb").read(); print("KFA dosya", f, len(b), hashlib.sha256(b).hexdigest())
