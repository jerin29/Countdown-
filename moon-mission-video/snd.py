import numpy as np, wave
sr=48000; D=71; N=sr*D; t=np.arange(N)/sr; rng=np.random.default_rng(1)
def band(x,lo,hi,o=2):
    F=np.fft.rfft(x,axis=-1); f=np.fft.rfftfreq(x.shape[-1],1/sr); f[0]=1e-3
    return np.fft.irfft(F/np.sqrt((1+(lo/f)**(2*o))*(1+(f/hi)**(2*o))),x.shape[-1])
nz=lambda lo,hi,o=2:(lambda y:y/y.std())(band(rng.standard_normal((2,N)),lo,hi,o))
E=lambda *p:np.interp(t,[a for a,_ in p],[b for _,b in p])
mix=np.zeros((2,N))
# --- rocket engine: rumble + roar + crackle
rum=nz(18,95); roar=nz(90,900,1); hiss=nz(1200,6500,1)
am=1+.35*np.interp(t,np.arange(0,D+1,.07),rng.standard_normal(int((D+1)/.07)+1))
cr=np.abs(nz(200,3000,1))**3; cr=cr/cr.std()*np.sign(nz(300,3000,1))
e=E((0,0),(5.5,0),(6.0,.6),(6.8,1),(9.5,1),(11.4,.75),(15.7,.5),(16.1,.16),(20.6,.10),(24.4,.12),(24.8,0))
mix+=rum*e*.045*am+cr*e*.008
e2=E((26.1,0),(26.6,.13),(36,.11),(37.9,.11),(38.4,0))+E((48.6,0),(49,.07),(52.5,.07),(53,.09),(59,.12),(62.1,.15),(62.3,0))
mix+=band(rum+.5*roar,20,320)*e2*.15
# lunar dust hiss (stylised)
mix+=hiss*E((59.5,0),(61.5,.012),(62.2,.014),(63.4,0))
# wind at pad
mix+=nz(150,700,1)*E((0,.0),(1,.018),(5,.018),(6,0))*(1+.4*np.sin(t*1.3))
def at(x,a,g=1,pan=0):
    i=int(a*sr); x=x[:max(0,N-i)]; mix[0,i:i+len(x)]+=x*g*np.cos((pan+1)*np.pi/4)*1.2; mix[1,i:i+len(x)]+=x*g*np.sin((pan+1)*np.pi/4)*1.2
def tn(d): return np.arange(int(d*sr))/sr
for a in(3.6,4.6,5.6):
    q=tn(.5); at((np.sin(2*np.pi*880*q)+.25*np.sin(2*np.pi*1760*q))*np.exp(-q*9)*np.minimum(1,q*300),a,.16)
# real recordings (Mixkit, free licence); expects 48 kHz stereo WAVs dl/sfx/n<id>.wav
def rec(i,a=0,b=None):
    w=wave.open(f'dl/sfx/n{i}.wav'); x=np.frombuffer(w.readframes(1<<30),'<i2').reshape(-1,2).T/32768
    return x[:,int(a*sr):None if b is None else int(b*sr)].copy()
def put(x,a,g=1,fi=.02,fo=.3,env=None):
    L=x.shape[1]; q=np.arange(L)/sr; x=x*np.minimum(1,q/fi)*np.clip((L/sr-q)/fo,0,1)*g; i=int(a*sr); x=x[:,:N-i]
    if env is not None: x=x*env[i:i+x.shape[1]]
    mix[:,i:i+x.shape[1]]+=x
put(rec(1725),5.35,1.0,.01,1)                         # ignition flames
put(rec(1717,13.5,26.6),5.7,1.55,.9,2.2,E((0,1),(10.5,1),(13,.8),(15.8,.6),(16.2,.2),(20,.12))) # shuttle engines
def low(x,k): # slower, deeper by resampling
    n=int(x.shape[1]*k); return np.stack([np.interp(np.arange(n)/k,np.arange(x.shape[1]),c) for c in x])
far=low(rec(1718,1.5,12),1.35)
put(far,26.1,.75,.5,2.5); put(far[:,:int(3.6*sr)],35.0,.6,1.2,.6); put(far[:,:int(4*sr)],48.6,.4,.5,.8)
put(low(rec(1715,6.5,11.2),1.6),55.2,.38,3,.25)
for a,g in((18,.7),(25,.8),(32,.55),(39,.4),(62.2,.6)): put(low(rec(774),1.15),a,g,.002,1)
put(rec(1714),10.4,.3); put(low(rec(1714),1.3),20.0,.28)
def thud(a,g=1,pan=0):
    g*=.35
    q=tn(2.2); x=np.sin(2*np.pi*(38*q+34*(1-np.exp(-q*16))/16*2))*np.exp(-q*3.2)
    n=band(rng.standard_normal(len(q)),120,2600,1); n/=n.std(); x+=n*np.exp(-q*30)*.35
    for f,k in((412,9),(673,12),(1130,16),(1790,22)): x+=np.sin(2*np.pi*f*q+f)*np.exp(-q*k)*.09
    at(x*np.minimum(1,q*900),a,.42*g,pan)
thud(18,.9);thud(18.06,.5,.4);thud(25,1);thud(32,.8);thud(39,.6);thud(62.2,.75)
def whoosh(c,d,g,lo=200,hi=2200):
    q=tn(d); n=band(rng.standard_normal(len(q)),lo,hi,1); n/=n.std(); at(n*np.sin(np.pi*q/d)**3,c-d/2,g)
for c in(11.4,16.05,42.4,52.5): whoosh(c,2.2,.05)
whoosh(21.8,3.2,.035,90,700)
for a in(40.0,41.3): # panel servo
    q=tn(.8); at(np.sin(2*np.pi*(180*q+60*q*q))*np.sin(np.pi*q/.8)*.3+np.sin(2*np.pi*(362*q+120*q*q))*np.sin(np.pi*q/.8)*.1,a,.05,.2)
# --- music: slow cinematic pad + pulse, D minor -> D major at landing
hz=lambda m:440*2**((m-69)/12)
CH=[(0,6.6,[38,50,57,62]),(6.6,11.4,[38,50,57,62,65]),(11.4,16,[34,53,58,62,65]),(16,20.6,[41,53,57,60,65]),(20.6,25,[36,52,55,60,64]),(25,32,[38,50,57,62,65]),(32,36,[34,53,58,62,65]),(36,42.4,[41,53,57,60,69]),(42.4,47.4,[34,50,58,65,69]),(47.4,52.5,[41,53,60,65,67]),(52.5,57.4,[43,55,58,62,70]),(57.4,62.2,[45,57,61,64,67]),(62.2,71,[38,50,57,62,66,69])]
mus=np.zeros((2,N))
for a,b,ns in CH:
    i=int(a*sr); L=min(N-i,int((b-a+2.2)*sr)); q=np.arange(L)/sr; en=np.minimum(1,q/1.4)*np.clip((b-a+2.2-q)/2.2,0,1)
    for m in ns:
        f=hz(m)
        for ch in(0,1):
            for det in(-.0025,.0022,.0006*(ch*2-1)):
                ph=rng.random()*6.28; bri=1.2+.8*np.sin(q*.35+m)
                for h in range(1,9): mus[ch,i:i+L]+=np.sin(2*np.pi*f*(1+det)*h*q+ph*h)*en*np.exp(-h/(bri+1))/h*(.9 if m<48 else .5)
arp=E((16,0),(18,.6),(42,.75),(52.5,.7),(60,1),(62,0),(63.5,0),(65,.8),(70,0))
for a,b,ns in CH:
    x=a; k=0; up=[n+12 for n in ns if n>=50]
    while x<b-.02:
        g=np.interp(x,t[::4800],arp[::4800])
        if g>.02:
            q=tn(1.4); f=hz(up[k%len(up)]+(12 if k%8>=4 else 0)); v=(np.sin(2*np.pi*f*q)+.35*np.sin(4*np.pi*f*q)*np.exp(-q*6))*np.exp(-q*4)*np.minimum(1,q*200)*g*.9
            i=int(x*sr); v=v[:N-i]; p=.3*np.sin(k*1.7); mus[0,i:i+len(v)]+=v*(1-p); mus[1,i:i+len(v)]+=v*(1+p)
        k+=1; x+=.3
mus/=mus.std(); mus*=.055*E((0,0),(2,.8),(5.5,.9),(6.5,.35),(11,.45),(16.2,1),(42,1.05),(60,1.15),(62.2,.7),(64.5,1.45),(68,1.2),(71,0))
dry=mix+mus
# reverb: noise-tail convolution
q=tn(3); n2=2**int(np.ceil(np.log2(N+len(q)))); wet=np.zeros_like(dry)
for c in(0,1):
    ir=band(rng.standard_normal(len(q)),180,5000,1)*np.exp(-q*2.1); ir/=np.sqrt((ir**2).sum())
    wet[c]=np.fft.irfft(np.fft.rfft(.35*mix[c]*E((0,.6),(15.5,.6),(16,1))+mus[c],n2)*np.fft.rfft(ir,n2),n2)[:N]
o=dry+.38*wet; o*=E((0,1),(69.3,1),(71,0)); o=np.tanh(o*1.1)
o=o/np.abs(o).max()*.8
w=wave.open('snd/mix.wav','wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(sr);w.writeframes((o.T*32767).astype('<i2').tobytes());w.close()
r=[20*np.log10(o[:,i*sr*4:(i+1)*sr*4].std()+1e-9) for i in range(D//4)]; print(np.round(r,1))
