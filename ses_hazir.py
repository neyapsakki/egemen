import json,os,subprocess,tarfile,csv,numpy as np,soundfile as sf
from supertonic import TTS
R=np.random.default_rng(7); os.makedirs('s',exist_ok=True); M=["Selim Market","Yeşilvadi Lokantası","Karataş Bakkal","Demirkan Ticaret","Hacı Nuri","Gülüm Pastanesi","Şimşek Büfe","Doğanay Yurdu","Ilgaz Otel","Tepebaşı Kantin","Çınar Kafe","Mercan Balıkçılık","Köroğlu Tesisleri","Bahçeli İlkokulu","Uğurlu Gıda","Akpınar Market","Zümrüt Restoran","Sarıkaya Kasabı","Nazlı Abla","Beypınarı Köyü"]
U=["somun","tırnaklı pide","kepekli ekmek","francala","simit","poğaça","çavdar ekmeği","Trabzon ekmeği","sandviç ekmeği","köy ekmeği"]
C=["%s kırk beş %s|45","%s için yüz yirmi %s yaz|120","%s bugün otuz beş %s, on iki de iade|35,12","%s yetmiş %s ekle|70","%s iki yüz elli %s istiyor|250","%s bin beş yüz lira ödedi, %s borcu kaldı|1500","%s yarın altmış sekiz %s|68","%s seksen %s, beş de bayat|80,5","%s üç yüz yetmiş beş %s al|375","%s on beş %s bıraktım|15","%s dokuz yüz lira verdi, yirmi %s aldı|900,20","%s bir tane fazla, yüz bir %s olsun|1,101"]
L=[]
for i in range(60):
    m=M[i%20]; u=U[(i*3+i//10)%10]; c,s=C[(i*5+i//12)%12].split('|'); L.append(dict(m=c%(m,u),ad=m,urun=u,sayi=[int(x) for x in s.split(',')]))
t=TTS(auto_download=True); adlar=["F1","F2","F3","F4","F5","M1","M2","M3","M4","M5"]
def gur(n):
    b=np.cumsum(R.normal(size=n)); b-=np.convolve(b,np.ones(800)/800,'same'); b/=b.std(); z=np.arange(n)/16000; return b*.6+.5*np.sin(2*np.pi*100*z)+.3*np.sin(2*np.pi*237*z)+.35*R.normal(size=n)
for i,x in enumerate(L):
    w,_=t.synthesize(x['m']+'.',t.get_voice_style(adlar[i%10]),total_steps=8,speed=[1.0,1.15,1.3][i%3],lang='tr'); w=np.asarray(w).reshape(-1); sf.write('g.wav',w,t.sample_rate if hasattr(t,'sample_rate') else 44100); subprocess.run('ffmpeg -loglevel error -y -i g.wav -ar 16000 -ac 1 h.wav',shell=True,check=True); y,_=sf.read('h.wav'); y=np.concatenate([np.zeros(4000),y,np.zeros(6000)])
    x['snr']=[None,10,5][(i//3)%3]
    if x['snr'] is not None: g=gur(len(y)); y=y+g/g.std()*np.sqrt((y[np.abs(y)>.01]**2).mean())/10**(x['snr']/20)
    y=y/max(1,np.abs(y).max()/.95); sf.write('h.wav',y,16000); x['f']='s/%02d.webm'%i; subprocess.run('ffmpeg -loglevel error -y -i h.wav -c:a libopus -b:a 32k '+x['f'],shell=True,check=True)
B='https://huggingface.co/datasets/google/fleurs/resolve/main/data/tr_tr/'; subprocess.run('curl -sL -o t.tsv %stest.tsv; curl -sL -o t.tgz %saudio/test.tar.gz; mkdir -p f; tar xzf t.tgz -C f'%(B,B),shell=True,check=True); F=[]; gor=set()
for r in csv.reader(open('t.tsv',encoding='utf-8'),delimiter='\t',quoting=3):
    if r[0] in gor or len(F)>=80: continue
    p=[os.path.join(d,r[1]) for d,_,fs in os.walk('f') if r[1] in fs]
    if p: gor.add(r[0]); o='s/f%s.webm'%r[0]; subprocess.run(['ffmpeg','-loglevel','error','-y','-i',p[0],'-ar','16000','-ac','1','-c:a','libopus','-b:a','32k',o],check=True); F.append(dict(m=r[3],f=o))
json.dump(dict(L=L,F=F,ipucu=', '.join(M+U)),open('s/l.json','w'),ensure_ascii=False); print(len(L),len(F))
