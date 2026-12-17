"""Fictional 24 s bilingual teaser, original analytic streetscape and overlay layers."""
import numpy as np,moderngl as gl
import json,os,math,time,subprocess,sys
from pathlib import Path
from math import cos,sin,pi
from PIL import Image,ImageDraw,ImageFont,ImageFilter
from functools import lru_cache
os.chdir(Path(__file__).resolve().parent)
ctx=gl.create_standalone_context(require=330)
vs='''#version 330
in vec2 xy;
void main(){gl_Position=vec4(xy,0.,1.);}'''
W,H=1080,1920
size=(W,H)
pg=ctx.program(vertex_shader=vs,fragment_shader=Path('night.glsl').read_text('utf8'))
verts=ctx.buffer(np.array([-1,-1,3,-1,-1,3],'f4'))
quad=ctx.simple_vertex_array(pg,verts,'xy')
btex=ctx.texture(size,4);btex.repeat_x=False;btex.repeat_y=False
back=ctx.framebuffer([btex])
front=ctx.simple_framebuffer(size,components=4)
glass=ctx.texture(size,4);capt=ctx.texture(size,4)
for i,k in enumerate(('base','face','words')):pg[k]=i
pg['wh']=size
capt.use(2);glass.use(1)
cd=json.loads(Path('cues.json').read_text('utf8'))
fonts={'a':'bahnschrift.ttf','s':'NotoSerifSC-VF.ttf','n':'msyh.ttc','d':'consolab.ttf','b':'msyhbd.ttc'}
@lru_cache(260)
def font(k,s):
 x=ImageFont.truetype('C:/Windows/Fonts/'+fonts[k],round(s))
 if k=='s':
  try:x.set_variation_by_axes([640])
  except Exception:pass
 return x
def text(g,x,y,txt,k,s,col,anc='mm',border=0):
 g.text((x,y),txt,font=font(k,s),fill=col,anchor=anc,stroke_width=border,stroke_fill=(0,0,0,115))
def rr(g,b,r,c,edge=None,w=1):g.rounded_rectangle(tuple(round(v) for v in b),round(r),fill=c,outline=edge,width=w)
def sat(x):return min(1,max(0,x))
def sm(x):
 u=sat(x);return u*u*(3-2*u)
def circle(g,x,y,r,c,edge=None,w=1):g.ellipse((x-r,y-r,x+r,y+r),fill=c,outline=edge,width=w)
def blank():return Image.new('RGBA',size)
@lru_cache(16)
def caption(idx):
 arr=blank();g=ImageDraw.Draw(arr)
 for j in range(240):
  y=j+1280
  a=int(145*sm(j/82))
  g.line((0,y,W,y),fill=(4,8,13,a))
 for j in range(400):
  g.line((0,j+1520,W,j+1520),fill=(4,8,13,int(145+71*sm(j/400))))
 for j in range(245):
  g.line((0,j,W,j),fill=(2,7,13,int(172*(1-sm(j/245)))))
 if idx>=0:
  # English intertitles with speaker labels for sound-off viewing.
  who=['PASSENGER','DRIVER','PASSENGER','PASSENGER','PASSENGER','DRIVER','PASSENGER','DAD','PASSENGER','PASSENGER'][idx]
  text(g,540,1386,'   '.join(who),'a',27,'#f1b86e',border=1)
  text(g,539,1470,cd[idx]['en'],'a',59,'#f5f2e8',border=2)
 text(g,76,105,'MIDNIGHT   /   0603','a',25,'#ccccc9','lm')
 text(g,992,105,'NIGHT CAB','n',24,'#efe2bd','rm')
 text(g,540,1820,'ORIGINAL SHORT    /    AI-ASSISTED    /    EN','n',22,(244,243,237,156))
 return arr.tobytes()
def digits(g,cx,cy,num,sc=1):
 dx=cx-230*sc
 for j,v in enumerate(num):
  x=dx+sc*(j*59+2);y=cy
  if v==':':
   for oy in (-17,17):
    circle(g,x+20*sc,y+sc*oy,4.5*sc,'#ff9251')
   continue
  bars=[(4,-41,38,-41),(41,-37,41,-4),(41,4,41,37),(38,41,4,41),(1,37,1,4),(1,-4,1,-37),(4,0,38,0)]
  for k,(x1,y1,x2,y2) in enumerate(bars):
   fill='#ff9750' if str(k) in ['012345','12','01643','01623','5612','05623','056234','012','0123456','012356'][int(v)] else '#411e19'
   g.line((x1*sc+x,y1*sc+y,x2*sc+x,y2*sc+y),fill,width=max(3,round(6*sc)))
def meter(g,t,zoom=1):
 s=zoom
 x=540+13*math.sin(1.6*t);y=1205-289*sat((zoom-1)/.43)+4*math.sin(6.3*t)
 def box(a,b,c,d,r,col,edge=None,w=1):rr(g,(x+a*s,y+b*s,x+c*s,y+d*s),r*s,col,edge,w)
 box(-356,-197,356,246,38,'#090f17','#455767',3)
 box(-348,-193,348,227,37,'#23343d','#67828b',2)
 box(-348,-176,348,236,30,'#111e26','#263239',2)
 box(-306,-124,306,56,21,'#050b10','#464d4b',4)
 box(-292,-111,292,42,13,'#1c1111','#000508',6)
 for k in [-1,1]:
  for oy in (-139,194):
   circle(g,x+322*s*k,y+oy*s,8*s,'#354043','#495960')
   g.line((x+322*s*k-6*s,y+oy*s+3*s,x+322*s*k+6*s,y+oy*s-3*s),'#10181a',3)
 text(g,x,y-150*s,'T A X I     /     T I M E     M E T E R','n',24*s,'#b1aba0')
 if t<4.3:num='23:59:58'
 elif t<6.33:num='18:03:00'
 elif t<6.58:num='18:02:59'
 elif t<6.91:num='18:02:58'
 elif t<7.8:num='18:02:57'
 elif t>=10.1:num=f'18:02:{min(59,57+int(t-10.1)):02d}'
 else:
  m=int(42420*(1-sm((t-7.8)/2.3)))+18*3600+177
  num=f'{m//3600%24:02d}:{m//60%60:02d}:{m%60:02d}'
 digits(g,x,y-34*s,num,s)
 for i,v in enumerate(['IDLE','REWIND','HOME']):
  px=-197+i*197
  lit=(i==0 and t<2.55 or i==1 and t>=2.55)
  box(px-86,84,px+86,177,17,'#0a0e12','#223437',3)
  box(px-80,90,px+80,166,12,('#fbd673' if i==0 else '#e26138') if lit else '#314349','#77735c' if lit else '#0d1b20',2)
  text(g,x+px*s,y+129*s,v,'a',25*s,'#162325' if lit else '#a4b5b6')
 text(g,x,y+200*s,'7 2    ·    N I G H T     S E R V I C E','a',17*s,'#829397')
def dial(g,t,x,y,rad):
 circle(g,x,y,rad+16,'#080e14','#30404a',8);circle(g,x,y,rad,'#081618','#023f50',3)
 for i in range(51):
  a=-pi*.92+pi*i/54
  r=rad-(17 if i%5!=0 else 40)
  g.line((x+rad*cos(a),y+rad*sin(a),x+r*cos(a),y+r*sin(a)),'#628b8f' if i<42 else '#be543e',6)
 a= -pi*.83+math.sin(t)*.14+sm((t-7)/3)*1.35
 g.line((x,y,x+(rad-36)*cos(a),y+(rad-36)*sin(a)),'#e84625',8)
 circle(g,x,y,25,'#203342')
def taxi(im,t):
 g=ImageDraw.Draw(im)
 sc=sm((t-2.9)/1.38)*(1-sm((t-7.05)/.55))
 # dashboard
 base=int(1170-318*sc+5*sin(t*4))
 g.polygon([(0,base-76),(320,base-114),(860,base-65),(1080,base-21),(1080,H),(0,H)],fill='#07101a')
 g.line([(0,base-70),(320,base-108),(860,base-59),(1080,base-15)],'#355665',7)
 dial(g,t,-93,base+215,246);dial(g,t,1244,base+223,259)
 for i in range(6):rr(g,(193,base+348+i*28,903,base+363+i*28),8,'#162028','#233543')
 # rear view mirror and reflected lights
 y=int(240-420*sc+2*sin(t*7))
 rr(g,(489,-530,563,y),18,'#0d1d22')
 rr(g,(160,y-55,927,y+145),67,'#060d10','#324a54',8)
 rr(g,(177,y-40,909,y+127),58,'#0b2232','#112e3d',5)
 for i in range(17):
  a=211+(57*i+23*t)%651
  circle(g,a,y+50+31*sin(2*i+t),8+6*math.sin(i+.1*t),['#ffa658','#9fd1c9','#4f7591'][i%3])
 g.line([(289,y+113),(424,y-30)],'#143442',7)
 if sc>0:meter(g,t,1+sc*.43)
 else:meter(g,t)
 # on the dashboard a yellow taxi licence panel
 if t<2.9:
  dy=round(1100*sm((t-2.43)/.47))
  rr(g,(330+dy,797,750+dy,968),22,'#161611','#070b0e',5)
  rr(g,(347+dy,810,732+dy,939),20,'#ffce6c','#473920',6)
  text(g,540+dy,880,'T A X I','a',85,'#282318')
def phone(t):
 im=blank();g=ImageDraw.Draw(im)
 buzz=sin(120*t)*4 if (13.06<t<13.7 or 14<t<14.6) else 0
 dx=540+34*math.sin(.64*t)+buzz
 y=370-48*math.sin(t*.68)+1740*(1-sm((t-12.83)/.82))+1520*sm((t-19.58)/.88)
 def r(x0,y0,x1,y1,c,edge=None,rds=76,w=2):rr(g,(dx+x0,y+y0,dx+x1,y+y1),rds,c,edge,w)
 r(-312,0,312,1214,'#1e2927','#bb9477',w=5)
 r(-305,4,305,1211,'#020407','#161313',70,4)
 r(-283,28,283,1188,'#162f37' if t<15.05 else '#242428')
 # reflected night window
 for k in range(17):
  col='#162f37' if t<15.05 else '#242428'
  circle(g,dx,y+363,48+k*8,col,'#204049' if t<15 else '#363237',1)
 rr(g,(dx-79,y+42,dx+79,y+77),22,'#04080a')
 text(g,dx-183,y+81,'18:03','a',24,'#e4e4e0')
 for i in range(4):
  rr(g,(dx+165+i*9,y+84-i*5,dx+171+i*9,y+91),1,'#d2d9d7')
 r(215,70,248,87,'#ecebdc',rds=4)
 text(g,dx,y+346,'DAD','a',100,'#fff5dd')
 text(g,dx,y+426,'M O B I L E','a',24,'#efdbae')
 active=t>=15.06
 text(g,dx,y+584,f'00:0{min(9,int(t-15.06))}' if active else 'I N C O M I N G   C A L L','n',31,'#d4e2d7')
 if active:
  for i in range(-18,19):
   height=5+abs(sin(i*.5+t*14)*sin(i*.15+t*3))*(72 if 17.28<t<19.45 or 15.52<t<16.6 else 7)
   rr(g,(dx+i*11-2.6,y+717-height,dx+i*11+2.6,y+717+height),3,'#eec382')
 for k in ([0] if active else [-1,1]):
  x=dx+149*k;yy=y+(898 if active else 828)
  if k==1:
   circle(g,x,yy,78+18*sin(11*t),'#1c624e','#73db9b',2)
  circle(g,x,yy,66,'#2ba670' if k>0 else '#bc433c')
  g.arc((x-35,yy-14,x+35,yy+28),170,355,'#fff4db',12)
  for v in (-1,1):rr(g,(x+29*v-7,yy-2,x+29*v+7,yy+15),4,'#fff4db')
 return im.rotate(6.7+1.9*sin(t*.95),resample=Image.Resampling.BILINEAR,center=(dx,y+595))
def last(im,t):
 g=ImageDraw.Draw(im)
 a=sm((t-19.81)/.45)
 if a<=0:return
 # minimalist supper still life
 for j in range(830):
  col=(int(68+22*sin(j*.031)),int(34+8*sin(j*.031)),19,255)
  g.line((0,1090+j,W,1090+j),col)
 for x,y in [(860,1080),(289,1187)]:
  g.ellipse((x-218,y+70,x+259,y+157),'#301a14')
  for j in range(127):
   w=183-90*(j/127)**2
   g.line((x-w,y+j,x+w,y+j),fill=(223-j,174-int(j*.8),119-int(j*.5)),width=2)
  g.ellipse((x-184,y-51,x+184,y+51),'#42251a','#fae0af',8)
  g.ellipse((x-151,y-29,x+151,y+39),'#ddbf90')
  for k in range(4):
   path=[(x-90+k*55+14*sin(1.15*j+t*4+k),y-34-j*8) for j in np.linspace(0,30,85)]
   for j in range(84):
    g.line((path[j],path[j+1]),(255,219,180,int(88*(1-j/84))),4)
 for j in (0,21):
  g.line((507+j,1342,789+j,1124),'#af662e',11)
  g.line((510+j,1340,791+j,1123),'#e3a15b',3)
 if t>21.46:
  a=sm((t-21.46)/.7)
  text(g,543,576+25*(1-a),'A RIDE TO','a',87,(255,226,170,round(255*a)))
  text(g,540,691+25*(1-a),'Y E S T E R D A Y','a',65,(255,219,163,round(255*a)))
def draw(n):
 t=n/24
 pg['T']=t;pg['phase']=0;back.use();quad.render()
 btex.build_mipmaps();btex.filter=(gl.LINEAR_MIPMAP_LINEAR,gl.LINEAR);btex.use(0)
 im=blank()
 if t<12.52:
  taxi(im,t)
  if t>11.62:im.putalpha(im.getchannel('A').point(lambda v:int(v*(1-sm((t-11.62)/.34)))))
 if 12.83<=t<20.46:im=phone(t)
 if t>=19.81:
  finale=blank();last(finale,t)
  if t<20.26:finale.putalpha(finale.getchannel('A').point(lambda v:int(v*sm((t-19.81)/.45))))
  im=Image.alpha_composite(im,finale)
 glass.write(im.tobytes())
 idx=next((i for i,k in enumerate(cd) if k['start']<=n<k['stop']),-1)
 if draw.last!=idx:
  capt.write(caption(idx));draw.last=idx
 pg['phase']=1;front.use();quad.render()
 return front.read(components=4)
draw.last=999
if __name__=='__main__':
 if '--still' in sys.argv:
  for n in [32,85,119,162,212,271,297,333,379,442,503,546]:
   im=Image.frombytes('RGBA',size,draw(n),'raw','RGBA',0,-1)
   im.save(f'still-{n}.png')
  sys.exit(0)
 proc=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pixel_format','rgba','-video_size',f'{W}x{H}','-framerate','24','-i','-','-i','mix.wav','-vf','vflip,scale=720:1280:out_color_matrix=bt709:out_range=tv:flags=lanczos,format=yuv420p','-c:v','libx264','-preset','fast','-crf','20','-maxrate','2530k','-bufsize','4800k','-threads','5','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-c:a','aac','-b:a','192k','-ar','48000','-movflags','+faststart','yesterday.mp4'],stdin=subprocess.PIPE)
 for n in range(576):
  proc.stdin.write(draw(n))
  if n%144==0:print(n,flush=True)
 proc.stdin.close()
 assert proc.wait()==0

