#version 330
uniform float T;
uniform vec2 wh;
uniform sampler2D base;
uniform sampler2D face;
uniform sampler2D words;
uniform int phase;
out vec4 frag;
#define S(a,b,x) smoothstep(a,b,x)
float sat(float x){return clamp(x,0.,1.);}
float h(float n){return fract(sin(n)*43758.5453);}
float hash(vec2 v){vec3 p=fract(vec3(v.xyx)*vec3(.1031,.1030,.0973));p+=dot(p,p.yzx+33.33);return fract((p.x+p.y)*p.z);}
float noise(vec2 p){
 vec2 a=floor(p),b=fract(p);b=b*b*(3.-2.*b);
 return mix(mix(hash(a),hash(a+vec2(1,0)),b.x),mix(hash(a+vec2(0,1)),hash(a+1.),b.x),b.y);}
mat2 R(float x){return mat2(cos(x),-sin(x),sin(x),cos(x));}
float box(vec2 p,vec2 b,float r){vec2 d=abs(p)-b+r;return length(max(d,vec2(0)))+min(max(d.x,d.y),0.)-r;}
float body(float d){return 1.-S(-.001,.001,d);}
const vec3 ice=vec3(.23,.79,1.0),amber=vec3(1.,.46,.13),red=vec3(1.,.082,.025);
float surge(float t){return S(7.3,9.42,t)*(1.-S(10.68,11.94,t));}
float travel(float t){return t*7.5+64.*(max(0.,t-7.5)-max(0.,t-11.85));}
vec3 light(vec2 d,float rad,vec3 tint){
 float r=length(d)/rad;
 return (vec3(1.25,.95,.78)*.64+tint)*(1.-S(.45,1.,r)) + tint*(.55/(1.+.26*r*r)+.17*exp(-.09*r));
}
vec3 scene(vec2 q,float t){
 float w=surge(t), late=S(11.2,12.5,t);
 float z=travel(t);
 q.y-=.041+sin(t*2.4)*.002;
 q.x-=.067*sin(t*.25+.82);
 q=R(.015*sin(t*.9)+.035*w)*q;
 q.y/=1.+.51*w;
 q+=.041*dot(q,q)*q;
 vec3 sky=vec3(.016,.043,.081)+vec3(.065,.198,.247)*exp(-max(0.,q.y)*3.1);
 vec3 fog=vec3(.18,.38,.47)+.2*w;
 float y=max(0.,-q.y);
 float x=max(.003,abs(q.x)),side=sign(q.x);
 float hz=1.2;
 float floorZ=1.28*hz/max(.002,y);
 float sideZ=6.8*hz/x;
 bool road=y>0.&&floorZ<sideZ;
 vec3 col=sky;
 vec2 r=q;
 if(road){
  float waves=noise(vec2(floorZ*.9+z,q.x*45.));
  float spec=noise(vec2(floorZ*6.+z*6.,q.x*177.));
  float ripple=(spec+waves-1.)*min(.11,.015+1.8*y*y);
  r=vec2(q.x+ripple*.22,y*.91+ripple);
 }
 float hmod=abs(r.x);
 // deep skyline with scattered, independently lit windows
 for(int k=0;k<3;k++){
  float v=1.+float(k)*.62;
  float ux=r.x*14./v+float(k)*9.+.013*sin(.2*t);
  float id=floor(ux);
  float high=(.052+hash(vec2(id,v))*.34)*v;
  float roof=r.y-high;
  vec2 d=vec2(fract(ux),r.y);
  if(roof<0.&&d.x<.95){
   vec2 p=vec2(d.x*6.,r.y*112./v);
   float n=hash(floor(p)+vec2(id*14.,v*80.));
   float m=body(box(fract(p)-.5,vec2(.29,.19),.05));
   col=mix(vec3(.02,.052,.09),fog,.28/v)+m*step(.7,n)*(.13+.26*n)*(n>.93?amber:ice);
   col+=vec3(.06,.18,.2)*exp(-.5*abs(roof-.12));
  }
 }
 // the building facades on both sides are ray/plane intersections
 float D=8.9/max(.001,hmod),loc=D+z;
 float id=floor(loc/14.)+side*75.,bld=hash(vec2(id,2.1));
 float wy=r.y*D/hz+1.28;
 float f=exp(-D*.015);
 if(D<250.&& wy<(7.+bld*40.)&&mod(loc,14.)<13.6){
  vec2 uv=vec2(loc,wy);
  vec2 panel=fract(uv/vec2(1.65,3.2))-.5;
  float lit=hash(floor(uv/vec2(1.65,3.2))+side*34.);
  float outline=body(box(panel,vec2(.34,.33),.022));
  vec3 win=lit>.83?amber:ice*.94;
  vec3 c=vec3(.023,.038,.058)+bld*.042;
  if(wy>3.8){
    c+=outline*(.054+step(.52,lit)*lit*.62)*win;
    c+=win*.067*body(box(panel,vec2(.375,.392),.055));
    c+=step(.48,abs(panel.x))*.048;
  }else{
    vec3 neon=mix(vec3(.0,.78,.97),vec3(1.,.22,.067),step(.44,bld));
    float signbox=body(box(vec2(mod(loc,14.)-6.7,wy-3.28),vec2(6.18,.37),.11));
    c+=neon*(signbox*(.98+.12*sin(loc*16.))+.18*exp(-3.*abs(wy-3.28)));
    c+=step(.1,fract(loc/2.1))*step(.38,wy)*step(wy,2.73)*vec3(.19,.29,.32)*(.75+noise(vec2(loc*2.,wy)));
  }
  col=mix(col,c,f);
 }
 col=mix(fog,col,.52+.48*S(.035,.20,hmod+.34*r.y));
 if(road){
   float worldX=floorZ*q.x/hz;
   vec3 wet=vec3(.046,.085,.104)+.05*noise(vec2(worldX*8.,3.*(floorZ+z)));
   col=wet+col*vec3(.54,.61,.68)*(.77+.22*noise(vec2(worldX*11.,floorZ*7.+z*7.)));
   float stripe=1.-S(.028,.036+.06*y,abs(abs(worldX)-1.56));
   col+=stripe*step(3.7,mod((floorZ+z),7.6))*vec3(.52,.48,.32);
   col+=vec3(.71,.52,.21)*body(abs(abs(worldX)-5.15)-.065);
   col+=vec3(.4)*body(abs(abs(worldX)-4.91)-.027);
   col+=.035*step(.96,fract((floorZ+z)/6.3));
 }
 for(int k=0;k<12;k++){
    float i=float(k);
    float dist=mod(i*14.-z,168.)+.12;
    float x=5.5*side;
    vec2 spot=hz*vec2(x,4.2)/dist;
    float wid=.08*hz/dist;
    vec2 lamp=hz*vec2(x*.87,4.3)/dist;
    vec3 bulb=side>0.?amber*1.4:ice*1.09;
    if(!road){
     col=mix(col,vec3(.031,.044,.051),.86*body(box(q-spot+vec2(0,2.8*hz/dist),vec2(wid,2.8*hz/dist),0.)));
     col=mix(col,vec3(.06,.085,.088),body(box(q-(spot+lamp)*.5,vec2(.41,.07)*hz/dist,.001)));
     col+=light(q-lamp,max(.0012,.24/dist),bulb);
    }else{
     col+=bulb*exp(-pow(abs(r.x-lamp.x)*dist/.4,1.3))*exp(-abs(r.y-lamp.y)*dist*.19)*.44;
    }
 }
 // paired taillights, wet asphalt reflections, and moving headlights
 for(int n=0;n<7;n++){
   float a=float(n);
   float d=n==0?15.+2.*sin(t*.8):mod(19.*a-(n%2==0?1.86:.19)*z,118.)+.2;
   float xo=n==0?.15:((n%2==0?-1.:1.)*(3.0+.18*sin(a*7.+t)));
   vec2 cn=vec2(xo,-.53)*hz/d;
   vec2 u=(q-cn)*d/hz;
   vec3 bulbs=n>0&&n%2==0?vec3(.69,.83,.99):red;
   float distAtt=exp(-d*.009);
   if(abs(u.x)<1.2&&abs(u.y)<1.1){
    float bod=min(box(u+vec2(0,.15),vec2(.94,.43),.12),box(u-vec2(0,.22),vec2(.77,.41),.18));
    col=mix(col,vec3(.022,.047,.062)+vec3(.08,.136,.155)*body(box(u-vec2(0,.332),vec2(.67,.20),.095)),body(bod)*distAtt);
    col+=vec3(.25,.26,.21)*body(box(u+vec2(0,.23),vec2(.23,.062),.01))*distAtt;
   }
   vec2 head=vec2(abs(u.x)-.66,u.y+.12);
   col+=light(vec2(head.x*.65,head.y),.11,bulbs*1.2)*distAtt;
   if(u.y<-.75&&road)col+=bulbs*distAtt*1.2*exp(-abs(u.y+.9)*.52)*exp(-abs(abs(u.x*.82+u.y*.21)-.56)*3.)*(.34+.7*noise(vec2(q.x*90.,q.y*690.+z)));
 }
 col+=w*(.05+.35*noise(vec2(atan(q.y,q.x)*68.,length(q)))*smoothstep(.08,.33,length(q)))*mix(ice,amber,step(0.,q.x));
 return mix(col,col*vec3(1.5,.84,.6)+vec3(.13,.012,.005),late*.58);
}
vec3 drop(vec2 q,float n,float t){
 vec2 p=q*vec2(n,n*.56);float band=floor(p.x);
 p.y+=t*.28+band*9.13;
 vec2 i=floor(p);
 float seed=hash(i);
 vec2 local=fract(p)-vec2(.48+.29*sin(18.*seed),.35+.19*sin(t*2.13+seed*12.));
 float rad=.044+.08*seed;
 local.x+=sin(local.y*13.+seed*9.)*.012;
 vec2 s=local*vec2(1.,1.36);
 float v=length(s);
 float mask=(1.-S(rad-.013,rad+.009,v))*step(.36,seed);
 vec2 v1=s*mask;
 float trail=(1.-S(.002,.024,abs(local.x)))*S(.04,.07,local.y)*(1.-S(.12,.42,local.y))*step(.65,seed);
 return vec3(v1+trail*local.x*.2,mask+.5*trail);
}
vec3 sampleBase(vec2 coord,float blur){
 vec2 uv=coord*vec2(1.,wh.x/wh.y)+.5;
 vec3 c=textureLod(base,uv,blur).rgb;
 return c;
}
void main(){
 vec2 uv=gl_FragCoord.xy/wh,q=(gl_FragCoord.xy-wh*.5)/wh.x;
 if(phase==0){frag=vec4(scene(q,T),1.);return;}
 float blur=(.24+S(4.,4.54,T)*2.82-S(7.45,7.99,T)*2.72+S(11.50,12.28,T)*3.48+S(18.8,20.1,T)*1.2);
 vec3 dr=drop(q,11.,T)+drop(q*.91+1.76,27.,T*.7)+drop(q+2.12,49.,T*.45);
 dr.xy*=1.-S(11.86,12.85,T)*.7;
 vec3 c=sampleBase(q+dr.xy*.34,blur*(1.-.72*dr.z));
 c+=vec3(.36,.63,.69)*(smoothstep(.048,.126,dr.y)+.05*dr.z);
 c+=sampleBase(q+.001,blur+3.)*.14;
 float flash=exp(-abs(T-11.82)*7.3);
 c+=vec3(.84,.93,.97)*flash;
 c*=1.-.29*dot(q,q);
 c*=vec3(.82,.94,1.04);
 float sunset=S(18.3,21.,T);
 c=mix(c,vec3(.11,.055,.038)+c*vec3(1.01,.41,.084),sunset);
 c*=1.-S(22.,23.4,T)*.85;
 vec2 st=vec2(uv.x,1.-uv.y);
 vec4 f=texture(face,st);
 c=mix(c,f.rgb,f.a);
 vec4 l=texture(words,st);
 c=mix(c,l.rgb,l.a);
 c+=(hash(gl_FragCoord.xy+floor(T*24.)*3.41)-.5)*.024;
 c*=.12+.88*S(0.,.22,T);
 c*=1.-S(23.52,23.97,T);
 frag=vec4(c,1.);
}
