import re,json,sys,collections
from wordfreq import zipf_frequency as Z, top_n_list
TR=str.maketrans({'I':'ı','İ':'i'})
def kucuk(s): return s.translate(TR).lower().replace('â','a').replace('î','i').replace('û','u')
def key(s):
    s=re.sub(r"[^a-zçğıöşü0-9]",'',kucuk(s))
    for a,b in (('sch','ş'),('sh','ş'),('ch','ç'),('ph','f'),('th','t'),('ck','k'),('w','v'),('x','ks'),('q','k'),('ğ',''),('j','c')): s=s.replace(a,b)
    s=s.replace('ı','i').replace('ü','u').replace('ö','o'); s=re.sub(r'iy(?=[aeiou])','i',s); s=re.sub(r'(.)\1+',r'\1',s)
    if s and s[-1] in 'bdgc': s=s[:-1]+{'b':'p','d':'t','g':'k','c':'ç'}[s[-1]]
    return s
EK=re.compile(r"(?:l[ae]r)?(?:[ıiuü]?m(?:[ıiuü]z)?|[ıiuü]?n(?:[ıiuü]z)?|s?[ıiuü])?(?:n?[ıiuü]n|[yn]?[ıiuü]|[yn]?[ae]|n?[dt][ae]n?|n?[dt][ae]ki(?:l[ae]r)?|[yn]?l[ae]|c[ae]|l[ıiuü]|s[ıiuü]z)?")
def ekler(w):
    """(gövde, ek) bölünmeleri; önce eksiz."""
    yield w,''
    for i in range(len(w)-1,max(2,len(w)-9),-1):
        if EK.fullmatch(w[i:]): yield w[:i],w[i:]
class Bul:
    def __init__(s,tab): s.t=tab; s.kal=collections.Counter()
    def bir(s,w): # w: küçük harfli sözcük listesi -> (ad, ek)
        for g,e in ekler(w[-1]):
            k=key(''.join(w[:-1])+g); a=s.t.get(k)
            if a and len(k)>=4: s.kal[k]+=1; return a,e
    def isle(s,m):
        p=re.findall(r"\w+(?:['’]\w+)?|[^\w]+",m); o=[]; i=0
        while i<len(p):
            if not re.match(r'\w',p[i]): o.append(p[i]); i+=1; continue
            for n in (3,2,1):
                q=p[i:i+2*n-1]
                if len(q)<2*n-1 or any(q[j]!=' ' for j in range(1,len(q),2)) or any(re.search(r"\d|['’]",q[j]) for j in range(0,len(q)-1,2)): continue
                w=[kucuk(x) for x in q[::2]]; ks=''
                m_=re.match(r"(\w+)['’](\w+)$",w[-1])
                if m_: w[-1]=m_[1]; ks=m_[2]
                r=s.bir(w)
                if r and (not ks or not r[1]) and not (q[0].isupper() and len(q[0])>1 and kucuk(' '.join(w))==kucuk(r[0])): o.append(r[0]+("'"+(ks or r[1]) if (ks or r[1]) and r[0][0].isupper() or (ks or r[1]) and not r[0].islower() else (ks or r[1]))); i+=len(q); break
            else: o.append(p[i]); i+=1
        return ''.join(o)
kok=[l.split()[0] for l in open('kok.dict') if l.strip() and not l.startswith('#')]
kokk=set(kucuk(x) for x in kok if x[0]==x[0].lower() or x[0] in 'iı')
sozluk={w:Z(w,'tr') for w in top_n_list('tr',400000)}
OZEL=('Office','Word','Steam','Teams','Mango','Zara','Puma','Seat','Visa','Sharp','Amazon','Subway','Zoom','Brother','Zebra','Getir','online','Gemini','Mark','Copilot')
EKLER='a e ı i u ü ya ye yı yi yu yü da de ta te dan den tan ten ın in un ün nın nin nun nün la le yla yle lar ler ları leri lara lere ların lerin ım im um üm ımı imi umu ümü m n sı si su sü sına sine sını sini unu ünü ını ini una üne ına ine mız miz cı ci ca ce lı li lu lü sız siz luk lik ki'.split()
def turkce():
    w=set(x for x in sozluk if x.isalpha() and Z(x,'en')<Z(x,'tr')-1.0 and len(x)>2)|kokk
    for k in kokk:
        if len(k)>2: w.update(k+e for e in EKLER)
    return w
IZINLI=set('cemini payton autluk barselona vikipedi yutup dekatlon maus vatsapp mercedes'.split())
ELLE_SIKI=set('şami dokir ertek fosil filips vort'.split())
def oku():
    for l in open('adlar.txt'):
        l=l.strip()
        if l: a,o=l.split('|'); yield a,o.split(',')
def kur(W=None):
    """T: anahtar -> ad (serbest); S: harfi harfine okunuş -> ad (sıkı); C: iki sözcüklü bildirilmiş okunuşlar"""
    W=W or turkce(); T={}; raw=collections.defaultdict(list)
    for a,o in oku():
        for r in dict.fromkeys(o+([a] if len(a)>3 and a not in OZEL else [])):
            k=key(r)
            if len(k)>=4 and all(x!=a for x,_ in raw[k][:1]) and raw[k]: continue
            if len(k)>=4: raw[k].append((a,kucuk(r)))
    b=Bul({k:v[0][0] for k,v in raw.items()}); at=collections.Counter()
    for w in W:
        for g,e in ekler(w):
            k=key(g)
            if len(k)>=4 and k in b.t and kucuk(b.t[k])!=w and w not in IZINLI and not (k in ('peyton','payton')): at[k]+=1; break
    T={}; S={}
    for k,v in raw.items():
        if k not in at and k not in ELLE_SIKI: T[k]=v[0][0]
        else:
            for a,r in v:
                if r in IZINLI or ' ' in r or r not in W: S[r]=a
    return T,S,at
TEMEL=set(top_n_list('tr',400000))|kokk
class Bul2(Bul):
    def __init__(s,T,S): s.t=T; s.s=S; s.cok={r for _,o in oku() for r in o if ' ' in r}|{kucuk(a) for a,_ in oku() if ' ' in a}
    def bir(s,w):
        if len(w)>1 and all(x in TEMEL for x in w) and not any(' '.join(w[:-1]+[g]) in s.cok for g,_ in ekler(w[-1])): return
        if len(w)>1 and any(len(x)<2 for x in w[1:]) and ' '.join(w) not in s.cok: return
        for g,e in ekler(w[-1]):
            d=' '.join(w[:-1]+[g]); a=s.s.get(d)
            if a: return a,e
            k=key(''.join(w[:-1])+g); a=s.t.get(k)
            if a and len(k)>=4 and not (len(w)==1 and w[0] in TEMEL and e and w[0]!=kucuk(a) and kucuk(a)!=g): return a,e
def uzak(a,b,en):
    if abs(len(a)-len(b))>en: return 9
    d=list(range(len(b)+1)); p=None
    for i,x in enumerate(a,1):
        o=d[:]; d[0]=i
        for j,y in enumerate(b,1):
            d[j]=min(o[j]+1,d[j-1]+1,o[j-1]+(x!=y))
        if min(d)>en: return 9
    return d[-1]
SES={}
class Bul3(Bul2):
    """Bulunamazsa ve sözcük Türkçede yoksa: okunuşu bir harf farkla tutan tek ad."""
    def __init__(s,T,S):
        super().__init__(T,S); s.boy=collections.defaultdict(list); s.on={}
        for k,a in T.items():
            if len(k)>=6 and not a.islower(): s.boy[len(k)].append((k,a))
    def bir(s,w):
        r=super().bir(w)
        if r: return r
        if len(w)>1: return      # yakın benzerlik yalnız tek sözcükte
        x=w[-1]
        if len(x)<6 or x in TEMEL: return
        if x in s.on: return s.on[x]
        en=None
        for g,e in ekler(x):
            if g in TEMEL: en=None; break
            k=key(g)
            if len(k)<6: continue
            h=2 if len(k)>=10 else 1 if len(k)>=7 or k[-1] in 'aeiou' and len(k)==6 else 0
            if not h: continue
            for n in range(len(k)-h,len(k)+h+1):
                for q,a in s.boy[n]:
                    if q[0]!=k[0] and not (q[1:3]==k[1:3]): continue
                    u=uzak(k,q,h)
                    if u<=h:
                        z=(u,len(e),a,e)
                        if en is None or z[:2]<en[:2]: en=z
        s.on[x]=en and (en[2],en[3]); return s.on[x]
if __name__=='__main__':
    W=turkce(); T,S,at=kur(W); print(len(T),'serbest',len(S),'sıkı'); print('sıkı:',sorted((a,r) for r,a in S.items())); b=Bul3(T,S)
    json.dump([T,S],open('adlar.json','w'),ensure_ascii=False)
    c=collections.Counter(); n=0
    for l in open('cumle.txt'):
        y=b.isle(l.strip())
        if kucuk(y)!=kucuk(l.strip()):
            n+=1
            for x,z in zip(re.findall(r"[\w'’]+",l),re.findall(r"[\w'’-]+",y)):
                if kucuk(x)!=kucuk(z): c[(x,z)]+=1; break
    print(n,'cümle değişti',len(c)); print(c.most_common(150))
