from pathlib import Path
import os,subprocess,numpy as np,json,math
from scipy.io import wavfile
from scipy.signal import sosfilt,butter,fftconvolve
os.chdir(Path(__file__).resolve().parent)
R=48000; D=24
buf=np.zeros((D*R,2));rand=np.random.default_rng(9228)
pi2=2*np.pi
def filt(x,low,high):
 return sosfilt(butter(3,[low,high],fs=R,btype='bandpass',output='sos'),x)
def unit(x):return x/max(1e-8,np.max(abs(x)))
def wave(d):return np.arange(round(R*d))/R
def smooth(x):return np.sin(np.clip(x,0,1)*np.pi/2)**2
def env(t,a=.08,b=.22):return smooth(t/a)*smooth((t[-1]-t)/b)
def place(at,x,p=0):
 start=round(at*R);u=min(len(x),len(buf)-start)
 if u<=0:return
 if x.ndim==1:x=np.stack([x*np.sqrt(1-p),x*np.sqrt(1+p)],axis=1)
 buf[start:start+u]+=x[:u]
def noise(d,f0,f1):
 t=wave(d);return t,unit(filt(rand.normal(size=len(t)),f0,f1))
# Two surfaces of rain with gently pulsing tire noise; room tone changes after the cut.
for side in [0,1]:
 for band,level in [((60,320),.078),((480,5200),.044),((7100,10100),.012)]:
  t,x=noise(D,*band)
  buf[:,side]+=x*level*(.87+.13*np.sin(.83*t+side*1.5))*env(t,.34,.7)*(1-.79*smooth((t-11.7)/1.4))
 for i in range(210):
  t,x=noise(.07,1250,rand.uniform(2800,8500));scale=rand.uniform(.0017,.013)
  t0=rand.uniform(.01,12.7)
  buf[int(t0*R):int(t0*R)+len(t),side]+=np.exp(-118*t)*x*scale
for i in [1.2,4.12,8.67,10.52]:
 t,x=noise(1.48,170,2050)
 x*=np.sin(np.pi*t/1.48)**2*(.14 if i==10.52 else .065)
 place(i,np.stack([x*np.cos(t*.92),x*np.sin(t*.92)],axis=1))
# Original felt keyboard, evolving unison strings and room response.
def piano(start,n,d,vol,p=0):
 f=440*2**((n-69)/12);t=wave(d)
 x=np.zeros(len(t))
 for j,w in enumerate([1,.46,.26,.16,.09,.06,.022],1):
  phi=rand.uniform(-.13,.13)
  freq=f*j*math.sqrt(1+.00018*j*j)
  x+=w*(.55*np.sin(pi2*freq*t+phi)+.45*np.sin(pi2*(freq+f*.0016)*t-phi))*np.exp(-t*(.56+.20*j+f*.0007))
 x+=.04*rand.normal(size=len(t))*np.exp(-120*t)
 place(start,unit(x)*env(t,.009,.36)*vol,p)
def strings(start,notes,d,vol):
 t=wave(d)
 for i,n in enumerate(notes):
  f=440*2**((n-69)/12)
  x=np.zeros(len(t))
  for drift in (-.004,.001,.004):
   phase=pi2*(t*f*(1+drift)+.017*np.sin(30*t+rand.uniform(0,3)))+rand.uniform(-1,1)
   x+=np.sin(phase)+.24*np.sin(2*phase)+.11*np.sin(3*phase)+.02*np.sin(5*phase)
  place(start,unit(x)*env(t,d*.41,d*.47)*vol*(.93+.07*np.cos(2*t)),p=(-.7 if i%2==0 else .7))
for ts,ch,du,level in [(0,[38,45,53,60,64],5.1,.030),(3.3,[34,41,53,57,62],5.9,.026),(7.25,[36,43,55,62,65],5.1,.030),(10.7,[31,50,58,62],3.3,.023),(15.6,[41,48,57,60,67],5.6,.030),(18.8,[34,41,50,57,65],4.1,.034),(20.6,[41,48,57,60,65,69],3.45,.031)]:strings(ts,ch,du,level)
for at,n,v in [(0.10,62,.085),(.36,69,.072),(2.65,65,.06),(4.21,58,.086),(4.38,65,.049),(5.81,72,.048),(8.40,67,.056),(9.67,60,.06),(10.12,65,.06),(10.64,69,.069),(11.16,72,.066),(15.94,69,.080),(16.39,72,.045),(18.64,65,.075),(19.85,62,.079),(20.49,60,.088),(20.90,65,.096),(21.41,69,.082),(22.15,72,.053)]:piano(at,n,min(D-at,4.0),v,rand.uniform(-.46,.46))
# A dry relay, meter chime, time rewind, then a phone vibration and two notes.
def beep(t0,f,d,vol):
 t=wave(d)
 place(t0,(np.sin(pi2*f*t)+.13*np.sin(2*pi2*f*t))*vol*env(t,.004,.085),.12)
for at in (2.54,5.50,6.46,7.1,7.62,8.00,8.27,8.47,8.6,8.72,8.82,8.91,9.01,9.13,9.34,9.61,9.97,10.43,11.05,11.8,15.08):
 t,x=noise(.085,460,3850)
 place(at,.093*x*np.exp(-60*t),.3)
beep(2.56,1060,.15,.055);beep(11.84,1390,.24,.047)
t=wave(4.9);place(7.1,.037*env(t,2.6,.27)*np.sin(pi2*(48*t+1.38*t**3)),.0)
for a in (13.10,14.04):
 t=wave(.56)
 place(a,(np.sin(pi2*146*t)+.6*np.sin(pi2*292*t))*env(t,.05,.13)*.073,-.21)
 beep(a,784,.32,.084);beep(a+.18,988,.36,.07);beep(a+.3,1174.66,.32,.051)
# Compact synthetic space for the underscoring.
ir=rand.normal(size=R)*np.exp(-wave(1)*6)
ir[:1098]=0;ir/=np.linalg.norm(ir)
for i in (0,1):buf[:,i]+=fftconvolve(buf[:,i],ir,mode='full')[:D*R]*.17
buf*=env(wave(D),.047,.55)[:,None]
buf*=.79/max(.001,np.max(abs(buf)))
wavfile.write('mix.wav',R,(np.clip(buf,-.91,.91)*32767).astype('int16'))
