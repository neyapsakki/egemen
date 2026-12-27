import numpy as np,onnxruntime as o,time,subprocess,os
from tokenizers import Tokenizer
N=["Kombi servisi: petekler ılık kalıyorsa basınç 1,5 olacak","Arabanın muayenesi mart ayında bitiyor","Annemin tansiyon ilacı sabah akşam birer tane","Depodaki yedek anahtar mavi çekmecede","Süt, yumurta, ekmek, deterjan","Selim'e 3000 lira borç verdim","İnternet modeminin kutusu balkondaki dolapta","Güneş panelleri 620 watt, sekiz tane alınacak","Kızımın okul toplantısı perşembe saat üçte","Hamur için 50 kilo una 30 litre su","Dişçi kanal tedavisi için iki seans dedi","Otel rezervasyonu Antalya, 5 gece, kahvaltı dahil","Kiracı aidatı geç yatırıyor, konuşulacak","Klima filtresi altı ayda bir temizlenmeli","Yangın tüpünün tarihi geçmiş, doldurulacak","Kitap önerisi: Kürk Mantolu Madonna","Bahçedeki domatesler iki günde bir sulanacak","Sigorta poliçesi yenilenecek, eski acente pahalı verdi","Köpeğin aşısı ağustosta yapıldı","Çatıdan yağmur yağınca su damlıyor","Yeni işe başlayan arkadaşın adı Orhan, cumartesi izinli","Telefonun ekranı çatladı, tamirci 2500 istedi","Ehliyet yenileme için sağlık raporu lazım","Spor salonu üyeliği yılbaşında bitiyor","Tarif: mercimek çorbasına biraz da havuç koy","Bilgisayar yavaşladı, bellek eklenebilir","Kargo adresi değişti, yeni iş yeri sanayi sitesi","Dedemin doğum günü 12 Nisan, seksen yaşına giriyor","Elektrik faturası bu ay iki katı geldi","Toplantıda yeni araç almaya karar verildi"]
Q=[("ev ısınmıyor ne yapacaktım",0),("araç kontrolü ne zaman",1),("hap saatleri",2),("yedek anahtarı nereye koymuştuk",3),("marketten alınacaklar",4),("bana kimin borcu var",5),("wifi cihazının paketi nerede",6),("solar enerji",7),("veli görüşmesi",8),("ekmek yapımı ölçüleri",9),("diş ağrısı",10),("tatil planı",11),("ev sahibi olarak kira derdi",12),("soğutucu bakımı",13),("yangın güvenliği",14),("okunacak roman",15),("sebzelere su vermek",16),("kasko yenileme",17),("evcil hayvanın veteriner işleri",18),("dam akıtıyor",19),("yeni eleman kimdi",20),("cep telefonu tamiri",21),("sürücü belgesi işlemleri",22),("jimnastik kaydı",23),("yemek tarifi",24),("pc ağır çalışıyor",25),("paket nereye gönderilecek",26),("yaşlı akrabamın yaş günü",27),("cereyan parası çok tuttu",28),("yeni kamyonet meselesi",29)]
def olc(ad,E,qp,np_):
    t=time.time(); D=E([np_+x for x in N]); t1=time.time(); S=E([qp+q for q,_ in Q]); s=S@D.T; r=[int((s[i]>s[i,k]).sum()) for i,(_,k) in enumerate(Q)]
    print('%s: 1. sırada %d/30 · ilk üçte %d/30 · %.0f ms/not'%(ad,sum(x==0 for x in r),sum(x<3 for x in r),1000*(t1-t)/30)); print('   doğru %.3f  yanlışların en iyisi %.3f'%(np.mean([s[i,k] for i,(_,k) in enumerate(Q)]),np.mean([np.delete(s[i],k).max() for i,(_,k) in enumerate(Q)]))); print('   kaçan:',[q for (q,_),x in zip(Q,r) if x])
def al(u,f): os.path.exists(f) or subprocess.run(['curl','-sL','-o',f,'https://huggingface.co/'+u],check=True)
def nor(x): return x/np.linalg.norm(x,axis=-1,keepdims=True)
def bert(m,t,tt):
    S=o.InferenceSession(m); T=Tokenizer.from_file(t); ad=[i.name for i in S.get_inputs()]
    def E(l):
        r=[]
        for x in l:
            k=T.encode(x); i=np.array([[a for a,m in zip(k.ids,k.attention_mask) if m][:256]]); g={'input_ids':i,'attention_mask':np.ones_like(i),'token_type_ids':np.zeros_like(i)}; y=S.run(None,{a:g[a] for a in ad}); r.append(nor((y[1][0] if tt=='gemma' else y[0][0].mean(0))))
        return np.stack(r)
    return E
al('Xenova/multilingual-e5-small/resolve/main/onnx/model_int8.onnx','e5.onnx'); al('Xenova/multilingual-e5-small/resolve/main/tokenizer.json','e5.json'); olc('e5-small int8 (118 MB)',bert('e5.onnx','e5.json',''),'query: ','passage: ')
b='onnx-community/embeddinggemma-300m-ONNX/resolve/main/'; al(b+'tokenizer.json','g.json')
for f in ('model_q4','model_quantized'):
    al(b+'onnx/%s.onnx'%f,f+'.onnx'); al(b+'onnx/%s.onnx_data'%f,f+'.onnx_data'); E=bert(f+'.onnx','g.json','gemma'); olc('EmbeddingGemma '+f,E,'task: search result | query: ','title: none | text: ')
    F=lambda l:nor(E(l)[:,:256]); olc('  256 boyut',F,'task: search result | query: ','title: none | text: ')
