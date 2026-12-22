import numpy as np
from PIL import Image, ImageFilter
rng=np.random.default_rng(7)
# puff sprite: fbm density
n=512; g=np.real(np.fft.ifft2(np.fft.fft2(rng.standard_normal((n,n)))*np.where(np.hypot(*np.meshgrid(np.fft.fftfreq(n)*n,np.fft.fftfreq(n)*n))<1,0,1/np.maximum(np.hypot(*np.meshgrid(np.fft.fftfreq(n)*n,np.fft.fftfreq(n)*n)),1)**1.7)))
g/=g.std(); yy,xx=np.mgrid[0:n,0:n]/(n/2)-1; r=np.hypot(xx,yy)
a=np.clip((1-r)*1.7+g*.22-.12,0,1)*np.clip((1-r)*6,0,1); a=a*a*(3-2*a)
ff=np.fft.fftfreq(n)*n;gs=np.real(np.fft.ifft2(np.fft.fft2(g)*np.exp(-(np.hypot(*np.meshgrid(ff,ff))/9)**2)));gy,gx=np.gradient(gs); s=9
Image.fromarray(np.stack([np.clip(.5+gx*s,0,1),np.clip(.5+gy*s,0,1),np.clip(.5+g*.18,0,1),a],-1).__mul__(255).astype(np.uint8),'RGBA').save('tex/puff.png')
