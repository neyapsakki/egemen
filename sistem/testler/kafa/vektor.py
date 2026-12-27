"""Anlam vektörü + küçük sınıflandırıcı: kendi örneklerimizle eğitilen «kafa» dağınık sözü kaçta kaç anlıyor? pip: sentence-transformers scikit-learn"""
import os, sys, time, numpy as np
from sentence_transformers import SentenceTransformer
from sklearn.linear_model import LogisticRegression
B = os.path.dirname(os.path.abspath(__file__)); X = []; Y = []; ad = ""
for s in open(B + "/egitim.txt", encoding="utf-8").read().splitlines():
    if s.startswith("#"): ad = s[1:]
    elif s.strip(): X.append(s.strip()); Y.append(ad)
T = [l.split("|") for l in open(B + "/sozler.txt", encoding="utf-8").read().splitlines() if l]; print("KFA örnek", len(X), "sınama", len(T))
for M in sys.argv[1:]:
    try:
        m = SentenceTransformer(M, trust_remote_code=True); on = "query: " if "e5" in M else ""; f = lambda l: m.encode([on + x for x in l], normalize_embeddings=True); a = f(X); t = time.time(); b = f([x[0] for x in T]); sn = (time.time() - t) / len(T); par = sum(p.numel() for p in m.parameters()) / 1e6
        s = b @ a.T; knn = [Y[i] for i in s.argmax(1)]; c = LogisticRegression(C=30, max_iter=3000).fit(a, Y); p = c.predict_proba(b); lr = c.classes_[p.argmax(1)]; g = p.max(1); dog = [x == t[1] for x, t in zip(lr, T)]
        print("KFA SONUÇ %s: en yakın örnek %d/%d, sınıflandırıcı %d/%d · %.0f M parametre · %.0f ms" % (M, sum(x == t[1] for x, t in zip(knn, T)), len(T), sum(dog), len(T), par, sn * 1000)); e = g > .35; print("KFA   güven>.35: %d söz, %d doğru" % (e.sum(), sum(x for x, y in zip(dog, e) if y)))
        for t_, x, q, k in zip(T, lr, g, dog):
            if not k: print("KFA    ", t_[0], "→", x, "%.2f" % q, "beklenen", t_[1])
    except Exception as e: print("KFA HATA", M, str(e)[:200])
