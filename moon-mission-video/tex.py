import numpy as np
from PIL import Image, ImageFilter
rng=np.random.default_rng(7)
W,H=4096,2048
lon=(np.arange(W)+.5)/W*2*np.pi; lat=np.pi/2-(np.arange(H)+.5)/H*np.pi
LO,LA=np.meshgrid(lon,lat)
P=np.stack([np.cos(LA)*np.cos(LO),np.sin(LA),np.cos(LA)*np.sin(LO)],-1).astype(np.float32)
L=rng.random((64,64,64)).astype(np.float32)
def vn(p):
    i=np.floor(p).astype(np.int32); f=p-i; f=f*f*(3-2*f); i0=i&63; i1=(i+1)&63
    x0,y0,z0=[i0[...,k] for k in range(3)]; x1,y1,z1=[i1[...,k] for k in range(3)]
    fx,fy,fz=[f[...,k] for k in range(3)]
    l=lambda a,b,t:a+(b-a)*t
    return l(l(l(L[x0,y0,z0],L[x1,y0,z0],fx),l(L[x0,y1,z0],L[x1,y1,z0],fx),fy),l(l(L[x0,y0,z1],L[x1,y0,z1],fx),l(L[x0,y1,z1],L[x1,y1,z1],fx),fy),fz)
def fbm(p,o,g=.55):
    s=0;a=1;n=0
    for k in range(o): s=s+a*vn(p+k*7.3);n+=a;a*=g;p=p*2.03
    return s/n
q=P*np.array([1,1.7,1],np.float32)
w=np.stack([fbm(q*2.2+9,4),fbm(q*2.2+21,4),fbm(q*2.2+33,4)],-1)-.5
c=fbm(q*3.2+w*2.6+40,9,.6); big=fbm(q*1.6+w+50,3)
c=c+.35*(big-.5)
c=np.clip((c-.5)/.2,0,1)**1.2
Image.fromarray((c*255).astype(np.uint8)).save('tex/clouds.jpg',quality=93)
# moon
h=(fbm(P*6+3,8)-.5)*.5
def stamp(h,n,rmin,rmax,amp):
    for _ in range(n):
        r=rmin*(rmax/rmin)**(rng.random()**3.0); la=np.arcsin(rng.uniform(-.985,.985)); lo=rng.uniform(0,2*np.pi)
        cy=int((np.pi/2-la)/np.pi*H); ry=int(r*2/np.pi*H)+2; rx=int(r*2/np.cos(la)/(2*np.pi)*W)+2
        if rx>W//3: continue
        ys=np.arange(max(0,cy-ry),min(H,cy+ry)); cx=int(lo/2/np.pi*W); xs=np.arange(cx-rx,cx+rx)
        dy=(lat[ys]-la)[:,None]; dx=((xs+.5)/W*2*np.pi-lo)[None]*np.cos(la)
        d=np.sqrt(dx*dx+dy*dy)/r
        prof=np.where(d<1,-1+1.35*d**3,.35*np.exp(-(d-1)*5))*(d<2)
        h[np.ix_(ys,xs%W)]+=prof*amp*min(1,(r/.03)**.6)
    return h
h=stamp(h,9000,.0035,.10,.32)
hn=np.clip((h-np.percentile(h,.1))/(np.percentile(h,99.9)-np.percentile(h,.1)),0,1)
Image.fromarray((hn*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(.7)).save('tex/moonh.png')
m=np.asarray(Image.open('tex/moon_1024.jpg').convert('L').resize((W,H),Image.BICUBIC)).astype(np.float32)
m=m*(.72+.55*hn)*(.85+.3*fbm(P*40,4))
m=np.clip(m,0,255); Image.fromarray(np.stack([m,m*.985,m*.955],-1).astype(np.uint8)).save('tex/moonc.jpg',quality=93)
# tiling regolith bump 1024, periodic
N=1024; g=np.zeros((N,N),np.float32); f=np.fft.fftfreq(N)*N; R=np.hypot(*np.meshgrid(f,f)); R[0,0]=1e9
g=np.real(np.fft.ifft2(np.fft.fft2(rng.standard_normal((N,N)))*R**-1.25*(R>3))); g/=g.std()
yy,xx=np.mgrid[0:N,0:N]
for _ in range(500):
    r=4*(12**(rng.random()**2.5)); cx,cy=rng.random(2)*N
    dx=(xx-cx+N/2)%N-N/2; dy=(yy-cy+N/2)%N-N/2; d=np.hypot(dx,dy)/r
    g+=np.where(d<1,-1+1.35*d**2,.35*np.exp(-(d-1)*4))*min(1.6,r/9)
g=np.clip((g+3.2)/6.4,0,1); Image.fromarray((g*255).astype(np.uint8)).save('tex/rego.png')
# puff sprite: fbm density
n=512; g=np.real(np.fft.ifft2(np.fft.fft2(rng.standard_normal((n,n)))*np.where(np.hypot(*np.meshgrid(np.fft.fftfreq(n)*n,np.fft.fftfreq(n)*n))<1,0,1/np.maximum(np.hypot(*np.meshgrid(np.fft.fftfreq(n)*n,np.fft.fftfreq(n)*n)),1)**1.7)))
g/=g.std(); yy,xx=np.mgrid[0:n,0:n]/(n/2)-1; r=np.hypot(xx,yy)
a=np.clip((1-r)*1.7+g*.22-.12,0,1)*np.clip((1-r)*6,0,1); a=a*a*(3-2*a)
gy,gx=np.gradient(g); s=6
Image.fromarray(np.stack([np.clip(.5+gx*s,0,1),np.clip(.5+gy*s,0,1),np.clip(.5+g*.18,0,1),a],-1).__mul__(255).astype(np.uint8),'RGBA').save('tex/puff.png')
