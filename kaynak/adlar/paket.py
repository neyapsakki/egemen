import adkur as K,random
T,S=K.json.load(open('adlar.json')); b=K.Bul3(T,S); V='/home/claude/egemen-repo/android/egemen-ekran/src/main/assets/'
with open(V+'egemen-adlar.txt','w') as f:
    for k,a in sorted(T.items()): f.write('T\t%s\t%s\n'%(k,a))
    for k,a in sorted(S.items()): f.write('S\t%s\t%s\n'%(k,a))
    for k in sorted(b.cok): f.write('C\t%s\n'%k)
    for k in open('ipucu.txt').read().split('\n'): f.write('I\t%s\n'%k)
W=sorted(K.TEMEL); m=len(W)*12//8*8; B=bytearray(m//8)
def h(s):
    x=0xcbf29ce484222325
    for c in s.encode(): x=((x^c)*0x100000001b3)&0xffffffffffffffff
    return x
for w in W:
    x=h(w); a=x&0xffffffff; c=(x>>32)|1
    for i in range(7): y=(a+i*c)%m; B[y>>3]|=1<<(y&7)
open(V+'egemen-sozluk.bin','wb').write(B); print(len(W),len(B))
# Kotlin ile karşılaştırma örneği
import os
if os.path.exists('cumle.txt'):
    random.seed(1); L=random.sample([l.strip() for l in open('cumle.txt')],6000)
    open('parite.txt','w').write('\n'.join(L)); open('parite.son','w').write('\n'.join(b.isle(l) for l in L))
