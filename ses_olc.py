import json,re,sys,time,os,io,numpy as np,av,resource
from faster_whisper import WhisperModel
from huggingface_hub import snapshot_download
MOD={'simdiki':('Systran/faster-whisper-large-v3','.'),'turkce':('darkem0/whisper-large-v3-turbo-turkish','formats/ct2-fp16'),'turkce48':('darkem0/whisperturbo-fp','formats/ct2-fp16'),'turbo':('mobiuslabsgmbh/faster-whisper-large-v3-turbo','.')}
ad,is_=sys.argv[1:3]; d,k=MOD[ad]; y=snapshot_download(d,allow_patterns=[(k+'/' if k!='.' else '')+'*'],ignore_patterns=['*.safetensors','*.zip']); y=os.path.join(y,k)
b=time.time(); m=WhisperModel(y,device='cpu',compute_type='int8',cpu_threads=4); print('yükleme %.1f sn'%(time.time()-b)); J=json.load(open('s/l.json'))
def coz(f):
    o=[]; c=av.open(f); r=av.AudioResampler(format='s16',layout='mono',rate=16000)
    for fr in c.decode(audio=0): o+=[z.to_ndarray().reshape(-1) for z in r.resample(fr)]
    o+=[z.to_ndarray().reshape(-1) for z in r.resample(None)]; return np.concatenate(o).astype(np.float32)/32768
def yaz(x,ip): # Depo'daki kapının aynısı
    p,_=m.transcribe(x,language='tr',task='transcribe',beam_size=1 if len(x)/16000>12 else 5,best_of=1,vad_filter=True,vad_parameters={'min_silence_duration_ms':400},condition_on_previous_text=False,initial_prompt='Türkçe konuşma.'+(' '+ip if ip else ''),without_timestamps=False,temperature=(0.0,0.2,0.4),compression_ratio_threshold=2.2,no_speech_threshold=0.6); return ' '.join(q.text.strip() for q in p).strip()
kucuk=lambda t:t.replace('I','ı').replace('İ','i').lower().replace('â','a').replace('î','i')
S={'sıfır':0,'bir':1,'iki':2,'üç':3,'dört':4,'beş':5,'altı':6,'yedi':7,'sekiz':8,'dokuz':9,'on':10,'yirmi':20,'otuz':30,'kırk':40,'elli':50,'altmış':60,'yetmiş':70,'seksen':80,'doksan':90,'yüz':100,'bin':1000}
def rakam(t):
    t=re.sub(r'(?<=\d)[.](?=\d{3}(?!\d))','',kucuk(t)); w=re.findall(r'\d+|[^\W\d_]+',t); o=[]; a=None
    for x in w+['.']:
        if x in S:
            v=S[x]; a=a or [0,0]
            if v==1000: a=[(a[0]+(a[1] or 1))*1000,0]
            elif v==100: a[1]=(a[1] or 1)*100
            else: a[1]+=v
        else:
            if a: o.append(str(sum(a))); a=None
            if x!='.': o.append(x)
    return o
sade=lambda t:re.sub(r'[\W_]','',kucuk(t))
def wer(a,b):
    a=rakam(a.replace("'",'').replace('’','')); b=rakam(b.replace("'",'').replace('’','')); d=list(range(len(b)+1))
    for i,x in enumerate(a,1):
        o,d[0]=d[0],i
        for j,z in enumerate(b,1): o,d[j]=d[j],min(d[j]+1,d[j-1]+1,o+(x!=z))
    return d[len(b)],len(a)
yaz(coz(J['L'][0]['f']),''); st=[]; top=[0,0]; say=dict(ad=0,urun=0,sayi=0,hepsi=0); gur={}
if is_=='fleurs':
    for x in J['F']:
        s=coz(x['f']); b=time.time(); t=yaz(s,''); st.append(time.time()-b); e,n=wer(x['m'],t); top[0]+=e; top[1]+=n; e>2 and print('  %d/%d «%s» → «%s»'%(e,n,x['m'][:110],t[:110]))
    print('SONUÇ %s fleurs: %d insan sesi, sözcük hatası %%%.1f, ort %.1f sn'%(ad,len(J['F']),100*top[0]/top[1],np.mean(st)))
else:
    for x in J['L']:
        s=coz(x['f']); b=time.time(); t=yaz(s,J['ipucu'] if is_=='ipuclu' else ''); st.append(time.time()-b); q=rakam(t); a=sade(x['ad']) in sade(t); u=sade(x['urun'])[:-1] in sade(t); n=all(str(v) in q for v in x['sayi']); e,k_=wer(x['m'],t); top[0]+=e; top[1]+=k_
        say['ad']+=a; say['urun']+=u; say['sayi']+=n; say['hepsi']+=a and u and n; g=gur.setdefault(str(x['snr']),[0,0,0,0,0]); g[0]+=a; g[1]+=u; g[2]+=n; g[3]+=a and u and n; g[4]+=1
        if not(a and u and n): print('  [%s%s%s g=%s] «%s» → «%s»'%('' if a else 'AD ','' if u else 'ÜRÜN ','' if n else 'SAYI',x['snr'],x['m'],t[:140]))
    print('SONUÇ %s %s: ad %d ürün %d sayı %d hepsi %d / %d, sözcük hatası %%%.1f, ort %.1f sn · gürültüye göre (ad,ürün,sayı,hepsi,kaç) %s'%(ad,is_,say['ad'],say['urun'],say['sayi'],say['hepsi'],len(J['L']),100*top[0]/top[1],np.mean(st),gur))
print('bellek %.2f GB, dosya %.2f GB'%(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1e6,os.path.getsize(os.path.join(y,'model.bin'))/1e9))
