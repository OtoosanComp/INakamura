# Afina el "mmm" de Tsuki (ElevenLabs) a una melodía. Antes: ffmpeg -i tsuki-mmm-original.mp3 -ac 1 -ar 44100 hum.wav
# Requiere pyworld, soundfile y scipy. Sale dryS.wav (luego: filtro, eco corto y loudnorm).
import numpy as np,soundfile as sf,pyworld as pw
from scipy.ndimage import gaussian_filter1d
x,sr=sf.read('hum.wav'); f,t=pw.harvest(x,sr,f0_floor=90,f0_ceil=700); f=pw.stonemask(x,f,t,sr)
sp=pw.cheaptrick(x,f,t,sr); ap=pw.d4c(x,f,t,sr); e=np.log10(sp.sum(1)+1e-12)
print('dur',len(x)/sr); 
v=f>0; i=0; seg=[]
while i<len(f):
    if v[i]:
        j=i
        while j<len(f) and v[j]: j+=1
        if j-i>40: seg.append((i,j)); print('tramo %.2f-%.2f s  f0 %d..%d med %d  e %.2f'%(i*.005,j*.005,f[i:j].min(),f[i:j].max(),np.median(f[i:j]),e[i:j].mean()))
        i=j
    else: i+=1
# notas en Fa mayor: (midi, corcheas). "Noche de paz" (Gruber, 1818), dominio público
N={'fa':57,'mi':56,'sol':59,'la':61,'si':63,'do':64}
# mismo orden y pulso que el tarareo de Sachi (medido del audio), 4 semitonos abajo
frases=[[('sol',.5),('la',1),('sol',.5),('mi',1),('do',1),('la',1),('sol',2.6)],
        [('sol',.5),('la',.5),('sol',.5),('la',.5),('sol',1),('do',1),('si',2.6)],
        [('la',1),('la',1),('do',1),('la',1),('sol',1),('mi',.5),('sol',2.0)],
        [('fa',1),('la',1),('sol',1),('fa',1),('mi',3.2)]]
B=.52; hop=.005; seg.sort(key=lambda s:-(s[1]-s[0])); F=[];SP=[];AP=[]
rng=np.random.default_rng(3)
for k,fr in enumerate(frases):
    n=sum(d for _,d in fr)*B; n=int((n-.0)/hop); a,b=sorted(seg[:3])[k%min(3,len(seg))]
    m=np.zeros(n); amp=np.ones(n); p=0; prev=None
    for name,d in fr:
        q=min(n,p+int(d*B/hop)); m[p:q]=N[name]
        if p>0:
            w=int(.045/hop); amp[max(0,p-w):p+w]*=1-(.55 if N[name]==prev else .22)*np.hanning(len(amp[max(0,p-w):p+w]))
        prev=N[name]; p=q
    m=gaussian_filter1d(m,7,mode='nearest'); tt=np.arange(n)*hop
    m+=gaussian_filter1d(rng.normal(0,1,n),25)*.9*.35            # imperfección humana
    vib=np.clip((tt-(tt[-1]-.95))/.35,0,1); m+=vib*.22*np.sin(2*np.pi*5.1*tt)
    m-=.7*np.exp(-tt/.05)                                          # entra un poco por debajo
    # marcos de Tsuki: ida y vuelta por el centro del tramo, sin repetir en seco
    a2,b2=a+int(.12*(b-a)),b-int(.12*(b-a)); L=b2-a2; ph=(np.arange(n)*.8)%(2*L); idx=(a2+np.where(ph<L,ph,2*L-ph-1)).astype(int)
    s=sp[idx].copy(); g=e[idx]; s*=10**(np.median(e[a2:b2])-g)[:,None]
    env=amp*np.minimum(1,tt/.09)*np.minimum(1,(tt[-1]-tt)/.28)*(1-.12*tt/tt[-1]); s*=np.maximum(env,1e-3)[:,None]**2
    F.append(440*2**((m-69)/12)); SP.append(s); AP.append(ap[idx])
    g=int(.42/hop); F.append(np.zeros(g)); SP.append(np.full((g,sp.shape[1]),1e-14)); AP.append(np.ones((g,sp.shape[1])))
y=pw.synthesize(np.concatenate(F),np.ascontiguousarray(np.vstack(SP)),np.ascontiguousarray(np.vstack(AP)),sr,5.0)
sf.write('dryS.wav',y/np.abs(y).max()*.7,sr); obj=np.concatenate(F)
f2,_=pw.harvest(y,sr,f0_floor=90,f0_ceil=700); k=min(len(f2),len(obj)); ok=(f2[:k]>0)&(obj[:k]>0); c=1200*np.log2(f2[:k][ok]/obj[:k][ok]); print('desafinación media (cents)',np.abs(c).mean().round(1),'cubierto',ok.sum()/(obj>0).sum())
