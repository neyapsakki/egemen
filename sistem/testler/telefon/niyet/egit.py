import json, re, struct, zlib, numpy as np, sys
from sklearn.linear_model import SGDClassifier, LogisticRegression
from sklearn.preprocessing import normalize
import scipy.sparse as sp
M = json.load(open('m.json')); E = {'alarm_set':'kur','calendar_set':'kur','alarm_query':'listele','calendar_query':'listele','alarm_remove':'sil','calendar_remove':'sil','audio_volume_up':'ses_ac','audio_volume_down':'ses_kis','audio_volume_mute':'sessiz','datetime_query':'saat','qa_maths':'hesap','lists_createoradd':'not','weather_query':'hava','play_music':'muzik'}
S = ['diger','kur','listele','sil','ses_ac','ses_kis','sessiz','saat','hesap','not','hava','muzik']; B = 1 << 15
T = str.maketrans('çğıöşüâîû','cgiosuaiu')
def duz(s): return re.sub(r'\s+',' ',re.sub(r"[^a-z0-9 ]",' ',s.replace('I','ı').replace('İ','i').lower().replace("'",'').replace('’','').translate(T))).strip()
def h(s):      # FNV-1a 32
    x = 2166136261
    for c in s.encode(): x = ((x ^ c) * 16777619) & 0xffffffff
    return (x ^ (x >> 15)) % B
def oz(m):
    w = duz(m); w = re.sub(r'\d+','0',w).split(); f = set()
    for i, x in enumerate(w):
        f.add(h('w' + x)); y = '<' + x + '>'
        if i + 1 < len(w): f.add(h('b' + x + ' ' + w[i+1]))
        for n in (3,4,5):
            for k in range(len(y) - n + 1): f.add(h(y[k:k+n]))
    f.add(h('n%d' % min(len(w), 8)))
    if w: f.add(h('i' + w[0])); f.add(h('s' + w[-1]))
    return sorted(f)
def mat(l):
    r, c = [], []
    for i, m in enumerate(l):
        for k in oz(m): r.append(i); c.append(k)
    X = sp.csr_matrix((np.ones(len(r), dtype=np.float32), (r, c)), shape=(len(l), B)); return normalize(X)
if __name__ == '__main__':
    d = {p: [(u, S.index(E.get(i,'diger'))) for q, i, u in M if q == p] for p in ('train','dev','test')}
    X = {p: mat([u for u, _ in d[p]]) for p in d}; Y = {p: np.array([y for _, y in d[p]]) for p in d}
    for C in (8, 25, 60):
        m = LogisticRegression(C=C, max_iter=400, class_weight=None).fit(X['train'], Y['train']); P = m.predict_proba(X['dev']); print(C, 'dev', (P.argmax(1) == Y['dev']).mean())
    m = LogisticRegression(C=25, max_iter=400).fit(sp.vstack([X['train'], X['dev']]), np.r_[Y['train'], Y['dev']]); P = m.predict_proba(X['test']); y = Y['test']; a = P.argmax(1); g = P.max(1); print('test', (a == y).mean())
    for k, s in enumerate(S):
        if k == 0: continue
        print('%-8s' % s, *('≥%.2f: kesinlik %.2f kapsama %.2f |' % (t, (y[(a == k) & (g >= t)] == k).mean(), ((a == k) & (g >= t) & (y == k)).sum() / (y == k).sum()) for t in (.5, .65, .8)))
    W = m.coef_; b = m.intercept_; o = np.abs(W).max() / 127; q = np.round(W / o).astype(np.int8); P2 = X['test'] @ (q.T * o) + b; print('int8', (P2.argmax(1) == y).mean(), 'boy', q.nbytes)
    ham = struct.pack('<4sIIf', b'NYT1', len(S), B, o) + b.astype('<f4').tobytes() + q.T.tobytes(); open('niyet.bin','wb').write(zlib.compress(ham, 9)); print('dosya', len(zlib.compress(ham, 9)))
    json.dump([[u, S[k], round(float(v), 4)] for (u, _), k, v in zip(d['test'], a, g)], open('test_cikti.json','w'), ensure_ascii=False)
