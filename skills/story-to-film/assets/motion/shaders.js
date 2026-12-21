// GLSL ES 3.00. Embedded so both the gallery and exported shots work from file://.
const MotionShaders = {
  full: `#version 300 es
void main(){
  vec2 p=vec2((gl_VertexID<<1)&2,gl_VertexID&2);
  gl_Position=vec4(p*2.-1.,0.,1.);
}`,

  disk: `#version 300 es
precision highp float;
precision highp sampler2D;
uniform vec2 res,center;
uniform vec3 tint;
uniform vec4 optics; // pixels per M, camera elevation, roll, exposure
uniform vec4 act;    // clock, gas presence, source-sector mark, suppress ambient disk
uniform float skyAngle;
uniform sampler2D rays, background, seeds;
out vec4 frag;
const float PI=3.14159265,bc=5.196152423;
mat2 rot(float a){float c=cos(a),s=sin(a);return mat2(c,s,-s,c);}
float hash(vec2 p){vec3 p3=fract(vec3(p.xyx)*vec3(.1031,.1030,.0973));p3+=dot(p3,p3.yzx+33.33);return fract((p3.x+p3.y)*p3.z);}
vec4 N(vec2 p){vec2 u=fract(p);u=u*u*(3.-2.*u);return textureLod(seeds,(floor(p)+.5+u)/1024.,0.)-.5;}
float fbm(vec2 q){
  float d=0.,s=1.;for (int i=0;i<7;i++){d+=s*N(q).r;q=mat2(1.65,-1.2,1.2,1.65)*q+17.;s*=.55;}return d;
}
vec3 stars(vec2 p,float scale,float freq,float spread,float amp){
  vec2 q=scale*p,cell=floor(q),z=fract(q)-.5;
  vec4 h=texelFetch(seeds,(ivec2(cell)+ivec2(4573,4373))&ivec2(1023),0);
  float v=smoothstep(1.-freq,1.-freq*.7,h.r);
  vec2 f=z-(h.gb-.5)*.72;
  float size=spread*(.6+h.a*.6);
  float ff=min(.25,length(fwidth(q))*.42);
  float rad=size*size+ff*ff;
  float l2=dot(f,f);
  float g=(exp(-l2/rad)*size*size/rad+.025*exp(-l2/(rad*11.)));
  if (amp>2.) g+=.042*exp(-18.*(abs(f.x)+abs(f.y)))*exp(-8500.*min(f.x*f.x,f.y*f.y));
  return v*amp*g*mix(vec3(.37,.64,1.),vec3(1.,.77,.56),h.a*.9);
}
vec3 starField(vec3 dir){
  dir.yz=rot(-.12+.10*optics.y)*dir.yz;
  dir.xy=rot(.54)*dir.xy;
  vec2 p=vec2(atan(dir.x,-dir.z),asin(clamp(dir.y,-1.,1.)));
  p.x+=skyAngle;
  float cloud=fbm(p*vec2(2.5,4.5)-17.);
  float ridge=abs(p.y+.205+cloud*.12);
  float dust=fbm(p*vec2(12.,26.)+cloud*2.+3.);
  float wisp=fbm(p*vec2(50.,95.)-85.+dust*2.);
  float halo=.45*exp(-3.8*ridge)+exp(-15.*ridge);
  vec3 col=vec3(.00048,.0011,.0023)+
    mix(vec3(.019,.039,.085),vec3(.093,.039,.015),smoothstep(-.3,.8,cloud+.4*dust))*
      halo*max(.025,.26+cloud*.35+wisp*.12)*exp(-3.4*max(0.,dust+.28*wisp));
  col+=vec3(.045,.064,.10)*max(0.,.25+dust)*exp(-17.*ridge)*max(.0,.17+wisp);
  col+=stars(p,188.,.12,.073,.65)+stars(p+11.,72.,.087,.038,1.8)+stars(p-23.,23.,.083,.016,6.8);
  col+=stars(p,345.,.31,.078,.38)*halo*max(.1,1.+1.45*dust);
  return col;
}
// Turbulence sampled in intrinsic polar disk coordinates. Independent scales advect with the orbital flow.
float gas(vec2 pos,float r,float theta,float clock,float aa){
  float lr=log(r*.125);
  float w=5.5*pow(r,-1.5);
  vec2 d=rot(-w*clock)*pos/r;
  vec2 spiral=rot(4.2*lr)*d;
  float large=N(spiral*3.15+lr*3.75+12.).x;
  float plume=N(spiral*8.7+14.3*lr+large*.89).g;
  float v=lr+.06*large+.0175*plume;
  vec2 ed=rot(-.3*w*clock-.9*lr)*spiral;
  float bands=N(ed*2.9+vec2(v*37.,v*43.)).a;
  float eddy=N(spiral*17.+vec2(v*96.,v*71.)+bands*.39).b;
  float fil=N(ed*19.+vec2(v*274.,v*213.)+eddy*.73).g;
  float thread=N(spiral*69.+vec2(v*613.,v*623.)+fil*.69).a;
  float silk=N(ed*142.+v*1250.+thread*.85).r;
  float flow=1.48*large+1.09*plume+1.82*bands+1.14*eddy*smoothstep(.0,.012,.016-aa)
        +1.30*fil*(1.-smoothstep(.001,.009,aa))+.98*thread*(1.-smoothstep(.00045,.0045,aa))
        +.57*silk*(1.-smoothstep(.00020,.002,aa));
  float ridges=sin(230.*v+4.*eddy+fil);
  flow+=.36*ridges*(1.-smoothstep(.002,.009,aa));
  return exp(flow*.94-.25);
}
vec4 disk(float u,float phi,vec2 unit,float impactX,float order,float ca,float sa,float footprint){
  float r=1./max(u,.0001);
  if (u<=0.||r<5.98||r>37.) return vec4(0.);
  vec3 pt=vec3(unit*sin(phi),cos(phi))*r;
  vec2 pos=vec2(pt.x,pt.y*sa-pt.z*ca);
  float theta=atan(pos.y,pos.x);
  float fade=smoothstep(6.,6.92,r)*(1.-smoothstep(22.,36.,r));
  float g=sqrt(max(.01,1.-3./r))/(1.+ca*impactX*pow(r,-1.5));
  float power=pow(8.6/r,2.9)*(.2+.8*smoothstep(6.,8.,r));
  float whirl=gas(pos,r,theta,act.x,footprint);
  float temp=g*(.56+.42*pow(power,.27))+.035*log(max(whirl,.001));
  vec3 rgb=mix(vec3(1.,.087,.019),vec3(1.,.445,.134),smoothstep(.36,.87,temp));
  rgb=mix(rgb,vec3(1.,.85,.57),smoothstep(.79,1.28,temp));
  rgb=mix(rgb,vec3(.84,.92,1.),smoothstep(1.17,1.58,temp));
  float L=power*pow(g,3.25)*whirl*3.85;
  float spot=smoothstep(10.1,11.25,r)*(1.-smoothstep(16.4,17.75,r))*smoothstep(.979,.993,pos.y/r);
  float blue=spot*act.z;
  vec3 light=mix(rgb*L*(1.-.86*act.w),tint*(.24+1.28*pow(whirl,.83)),blue);
  float trans=fade*act.y;
  return vec4(light*trans*mix(1.,.65,step(1.5,order)),trans*.93);
}
void main(){
  vec2 st=gl_FragCoord.xy/res;
  vec2 p=rot(-optics.z)*(st-center)*(res*(1000./min(res.x,res.y)))/optics.x;
  float b=max(.001,length(p));vec2 e=p/b;
  float logb=log(b/bc);
  float bidx=(.5+.25*sign(logb)*sqrt(abs(logb)))*(4095./4096.)+.5/4096.;
  float ca=cos(optics.y),sa=sin(optics.y);
  float phi=atan(sa,-e.y*ca);
  float inf=texture(background,vec2(bidx,.5)).r;
  // Map the escaping ray into a celestial sphere. The distortion is real, the celestial backdrop is illustrative.
  vec3 dir=vec3(e*sin(inf),cos(inf));
  vec3 sky=starField(dir)*smoothstep(bc+.006,bc+.052,b)*.58;
  vec3 col=vec3(0.);float coverage=0.;
  for(int i=0;i<4;i++){
    float a=phi+float(i)*PI;
    float u=texture(rays,vec2(bidx,(.5+(1536./(4.*PI))*a)/1537.)).r;
    float aa=clamp(.65*fwidth(u)/max(.01,u),0.,.3);
    vec4 layer=disk(u,a,e,p.x,float(i),ca,sa,aa);
    col+=(1.-coverage)*layer.rgb;
    coverage+=(1.-coverage)*layer.a;
  }
  col+=sky*(1.-coverage);
  float d=abs(b-bc)*optics.x;
  col+=act.y*(1.-coverage)*vec3(1.,.48,.163)*(.39*exp(-d*d/1.45)+.047*exp(-d*.39))*(1.-.75*act.w);
  frag=vec4(col*optics.w,1.);
}`,

  glow: `#version 300 es
precision highp float;
uniform highp sampler2D hdr;
uniform vec2 res;
uniform float frame;
out vec4 frag;
vec3 look(vec3 x){
  return clamp((x*(2.51*x+.03))/(x*(2.43*x+.59)+.14),0.,1.);
}
vec3 halo(vec2 uv, float level){
  vec2 scale=.47*exp2(level)/vec2(textureSize(hdr,0));
  vec3 s=textureLod(hdr,uv,level).rgb*.27;
  for (int i=0;i<6;i++){
      float a=1.04719755*float(i);
      s+=textureLod(hdr,uv+vec2(cos(a),sin(a))*scale,level).rgb*(.73/6.);
  }
  return s;
}
void main(){
  vec2 uv=gl_FragCoord.xy/res,d=uv-.5;
  vec3 c=textureLod(hdr,uv,0.).rgb;
  vec3 b0=halo(uv,1.25),b1=halo(uv,2.8),b2=halo(uv,4.25),b3=halo(uv,5.7),b4=halo(uv,7.3);
  vec3 bloom=b0*.072+b1*.082+b2*.086+b3*.090+b4*.078;
  vec3 flare=vec3(0.);
  for(int i=-6;i<=6;i++){
    float x=float(i);
    flare+=textureLod(hdr,uv+vec2(x*.014,.0),3.).rgb*.0015;
  }
  c+=vec3(1.07,.83,.63)*bloom+flare*vec3(1.,.65,.49);
  c*=1.-.72*dot(d,d);
  c=pow(look(c),vec3(.455));
  c=c*vec3(1.,.988,.971)+vec3(.005,.009,.018);
  c=mix(c,vec3(dot(c,vec3(.32,.55,.13))),.06);
  float n=fract(52.982*fract(dot(gl_FragCoord.xy+vec2(5.5,2.4)*frame,vec2(.06711056,.00583715))))-.5;
  c+=n*(.008+.013*sqrt(max(.0,c.r)));
  frag=vec4(c,1.);
}`,

  reelVertex: `#version 300 es
precision highp float;
in vec3 P; in vec3 N; in vec2 T;
out vec2 uv;out vec3 eye;out vec3 norm;
uniform vec4 optics;
uniform vec2 screen;
void main(){
vec3 V=P*optics.z;float f=1.-V.z/optics.w;
gl_Position=vec4((V.xy+optics.xy)*vec2(2.,-2.)/screen,-V.z/2200.,f);
uv=T;eye=V;norm=N;
}`,

  reel: `#version 300 es
precision highp float;
in vec2 uv; in vec3 eye; in vec3 norm;
out vec4 color;
uniform sampler2D film;
uniform float phase, flare;
uniform vec3 rim;
float box(vec2 p,vec2 b,float r){vec2 q=abs(p)-b+r;return min(max(q.x,q.y),0.)+length(max(q,0.))-r;}
float band(float x,float a,float w,float s){return 1.-smoothstep(w,w+s,abs(x-a));}
float sat(float x){return clamp(x,0.,1.);}
void main(){
vec3 N=normalize(norm);vec3 V=normalize(vec3(0.,0.,2150.)-eye);
if(dot(N,V)<0.)N=-N;
vec3 R=reflect(-V,N);
float u=uv.x+phase,v=uv.y, edge=abs(v-.5);
float a=max(.00075,fwidth(v));float b=max(.0008,fwidth(u));
vec2 p=vec2(fract(u)-.5,v-.5);
float hole=box(vec2((fract(u*9.)-.5)*.137,edge-.410),vec2(.042,.047),.012);
if(hole<0.)discard;
float edgeRim=band(edge,.492,.003,a*1.4);
float dotN=max(0.,dot(N,normalize(vec3(-.44,-.64,.7))));
float fren=pow(max(0.,1.-abs(dot(N,V))),2.45);
vec3 base=mix(vec3(.042,.045,.082),vec3(.139,.12,.254),.36*dotN+.62*fren+.27*(.5+N.x*.5));
float key=band(R.x+R.y*.26,-.46,.048,.164)*smoothstep(-.67,.78,R.y+.87);
float strip=band(R.y-R.x*.14,.566,.009,.046)*(.7+.3*R.x);
float cove=band(R.y+R.x*.49,-.74,.050,.32);
float daylight=band(R.x,.74,.035,.36);
float glint=band(.76*eye.x/540.+.64*eye.y/960.,flare,.001,.146);
float k=box(p,vec2(.478,.315),.035);
vec2 st=vec2(mod(floor(u),4.),floor(mod(floor(u),8.)/4.));
vec2 local=p/vec2(.956,.63)+.5;
vec3 photo=textureGrad(film,(st+clamp(local,.011,.989))/vec2(4.,2.),dFdx(uv)*vec2(.261,.794),dFdy(uv)*vec2(.261,.794)).rgb;
photo=pow(photo,vec3(.87))*(1.16-.39*fren);
float mask=1.-smoothstep(-a,a,k);
vec3 col=mix(base,photo+vec3(.016,.014,.044),mask);
col+=vec3(.45,.37,.54)*(.43*band(k,.004,.0015,a)+.69*edgeRim+.59*band(hole,.003,.002,a));
col=mix(col,rim,.93*band(v,.038,.005,a));
col+=vec3(.48,.44,.9)*band(v,.961,.004,a);
col+=vec3(.45,.52,1.)*(.15+fren*.25)*daylight+vec3(.8,.62,.6)*cove*.103;
col+=vec3(.84,.88,1.)*(.31*key+.19*strip+.19*glint+.12*fren);
col+=vec3(.18,.13,.24)*max(0.,.7-abs(eye.y)/320.)*.56;
col*=(.87+.15*dotN);
color=vec4(col,1.);
}`,

  voiceVertex: `#version 300 es
precision highp float;
uniform vec4 pulse;  // (seconds, pressure, circle, spread)
uniform sampler2D peaks;
uniform float scale;
uniform vec2 screen;
uniform float squeeze;
out vec4 light;
float hash(float n) {return fract(sin(n*127.1321)*4375.545);}
float sq(float a){return a*a;}
const float PI=3.14159265359;
void main(){
    int j=gl_VertexID;
    float t=pulse.x,amp=pulse.y,fold=pulse.z,open=pulse.w;
    float g=float(j/1536)/383.;
    float u=float(j%1536)/1535.;
    float q=hash(float(j)+1.5);
    float h=hash(float(j)*31.745);
    float band=step(.50,g);
    float b=fract(g*2.);
    float v=(b-.5)*2.;
    float life=fract(u+(t-16.)*(.051+.053*band+.012*v));
    float A=sin(life*PI*2.15+.95*t+.87*v);
    float B=cos(life*PI*4.6-2.12*t+.63*v);
    float energy=texture(peaks,vec2(life,0.5)).r;
    float phase=sin(life*PI*4.5-3.30*t+1.8*band+v*.93);
    float weight=sin(PI*life);
    float x=(life-.5)*(screen.x+500.);
    float y=(105.+amp*123.)*A+54.*B+(1.-2.*band)*(54.+39.*amp)*phase;
    float mask=sin(2.*PI*life+t*.89+v*.67);
    y+=v*(55.+42.*cos(13.*life-2.27*t)+energy*89.)*(.64+.70*weight);
    y+=34.*sin(life*38.+g+t*1.52)*energy;
    float z=257.*mask+58.*v;
    float theta=life*PI*2.+band*PI+.28*v+t*.68;
    float r=(300.+sin(theta*2.+2.5*t+v)*19.+v*114.+band*42.+q*11.);
    float sy=sin(theta);
    vec3 ring=vec3(r*cos(theta),r*sy*squeeze,r*sy*sqrt(max(.0,1.-squeeze*squeeze))*.43);
    y=295.*tanh(y/322.);
    vec3 p=mix(vec3(x,y,z),ring,fold);
    p.xy+=vec2(q-.5,h-.5)*(2.+13.*abs(v)+107.*step(.955,abs(v)));
    float df=1.-p.z/1920.;
    gl_Position=vec4(p.xy/df*vec2(2.,-2.)/screen,0.,1.);
    float lens=pow(abs(v),15.);
    float size=(3.15+1.68*q+2.07*lens+step(.995,h)*4.6)*scale/df;
    gl_PointSize=max(1.,size);
    vec3 cold=mix(vec3(.025,.23,.94),vec3(.34,.95,1.),.5+.5*A);
    vec3 gold=mix(vec3(.78,.127,.032),vec3(1.,.74,.27),.5+.5*B);
    float trail=1.-smoothstep(.0,.37,abs(life-fract((t-18.93)/2.97)));
    float gleam=exp(-sq(v-.23)*72.);
    float flux=(.104+.275*q+.185*amp+.152*trail+.68*gleam)*(.8+.67*smoothstep(-260.,300.,p.z));
    vec3 rgb=mix(cold,gold,band*.92);
    rgb=mix(rgb,vec3(1.,.56,.15),open*fold*.87);
    rgb+=vec3(.46,.61,.83)*gleam*.57;
    float edge=mix(smoothstep(0.,.13,min(life,1.-life)),1.,smoothstep(.81,1.,fold));
    light=vec4(rgb*min(1.,size*size)*flux*(.47+.38*(1.-fold))*edge,1.);
}`,

  voice: `#version 300 es
precision highp float;
in vec4 light;
out vec4 frag;
void main(){
   vec2 p=(gl_PointCoord-.5)*2.;
   float r=dot(p,p);
   float a=exp(-3.8*r)*(1.-smoothstep(.76,1.,r));
   frag=vec4(light.rgb*a,1.);
}`,

  wallVertex: `#version 300 es
precision highp float;
uniform vec4 cue;
uniform vec2 screen;
uniform vec3 focus;
out vec2 uv;
out vec3 pos;
flat out float piece;
out float gleam;
void main(){
 int i=gl_InstanceID;
 vec2 u=vec2(float((gl_VertexID>>1)&1),float(gl_VertexID&1));
 vec2 v=u-.5;
 float col=float(i%7-3),row=float(i/7-3);
 float idx=abs(col)+abs(row),sharp=1.-step(.001,idx);
 float t=cue.x;
 float jitter=fract(float(i)*.61803);
 float open=smoothstep(.0,.86,cue.y-.038*idx-.13*jitter);
 float depart=cue.z;
 float bend=1.-open;
 float spin=(.92+1.02*jitter)*bend*(col>0.?1.:-1.)*(1.-sharp);
 float radius=1710.;
 float delta=col*.196;
 float aspect=screen.y/screen.x;
 vec3 at=vec3(radius*sin(delta),row*(310.*aspect+17.)+sin(col*3.7)*104.*aspect*(1.-depart),radius*(1.-cos(delta)));
 at.z-=pow(bend,1.75)*1800.*(1.-sharp);
 at.y+=(1.-sharp)*(jitter-.5)*601.*bend;
 at.x+=(1.-sharp)*col*124.*bend;
 at.y+=sin(.87*t+1.34*col)*33.*(1.-depart);
 float yaw=delta+spin;
 float width=310.;
 vec3 pt=at+vec3(v.x*cos(yaw)*width,v.y*(width*aspect),v.x*sin(yaw)*width);
 float orbit=focus.x;
 pt.xz=mat2(cos(orbit),sin(orbit),-sin(orbit),cos(orbit))*pt.xz;
 pt.x+=focus.y;pt.y+=focus.z;
 float z=cue.w-pt.z;
 float k=1430.;
 gl_Position=vec4(pt.xy*k*vec2(2.,-2.)/screen,z-136.,z);
 uv=u;pos=pt;
 piece=sharp>.5?-1.:float((i*13+(i/7)*3)%20);
 gleam=sin(t*2.5-abs(col)*1.3+1.3*row)*.56+sin(1.7*t)*.61;
}`,

  wall: `#version 300 es
precision highp float;
uniform sampler2D tray;
uniform sampler2D live;
uniform vec4 cue;
uniform vec2 screen;
in vec2 uv;
in vec3 pos;
in float gleam;
flat in float piece;
out vec4 color;
void main(){
 vec2 dims=vec2(1.,screen.y/screen.x);
 vec2 p=(uv-.5)*dims;float ctr=piece<0.?1.:0.;
 float r=.040*(1.-cue.z*ctr);
 vec2 q=abs(p)-dims*.5+r;
 float d=min(max(q.x,q.y),0.)+length(max(q,0.))-r;
 if(d>.0)discard;
 vec2 section=vec2(mod(piece,5.),floor(piece/5.));
 vec2 texUV=section+clamp(uv,.004,.996);
 vec3 cover=texture(tray,texUV/vec2(5.,4.)).rgb;
 vec3 surf=piece<0.?texture(live,uv).rgb:cover;
 float edge=(1.-smoothstep(.0001,.0046,-d))*(1.-cue.z);
 float shine=exp(-pow(abs((p.x+p.y*.48+gleam)*5.),2.))*.088;
 float fade=mix(.83,.94,ctr)+.06*cue.z;
 float white=1.-cue.z;
 vec3 col=surf*fade+vec3(.38,.59,.85)*shine*white;
 col+=edge*mix(vec3(.58,.80,1.),vec3(1.,.81,.64),uv.x)*.76;
 color=vec4(col,1.);
}`,

  glass: `#version 300 es
precision highp float;
out vec4 color;
uniform vec2 shot;
uniform vec2 centre;
const vec3 centres=vec3(-.79,0.,.79);
float lens(vec3 p){
 vec2 d=vec2(abs(p.x)-.093,length(p.yz-vec2(1.,0.))-.954);
 return length(max(d,0.))+min(max(d.x,d.y),0.)-.046;
}
float scene(vec3 p){
 return min(lens(p-vec3(-.79,0.,0.)),min(lens(p),lens(p-vec3(.79,0.,0.))));
}
vec3 normalAt(vec3 p){
 vec2 k=vec2(.00042,0.);
 return normalize(vec3(scene(p+k.xyy)-scene(p-k.xyy),scene(p+k.yxy)-scene(p-k.yxy),scene(p+k.yyx)-scene(p-k.yyx)));
}
vec3 dye(int i){return i==0?vec3(8.5,1.15,.105):i==1?vec3(.28,7.5,1.16):vec3(.08,1.48,9.5);}
vec3 sky(vec3 rd){
 float a=smoothstep(-.25,1.,rd.y);
 vec3 col=mix(vec3(.99,.993,.997),vec3(.33,.39,.56),a);
 float m=pow(max(.0,dot(rd,normalize(vec3(-.64,.76,.29)))),17.);
 float strip=smoothstep(.914,.925,dot(rd,normalize(vec3(-.23,.71,-.8))));
 float w=(1.-smoothstep(.024,.05,abs(rd.y+.153)))*(1.-smoothstep(.27,.31,abs(rd.z-.46)));
 return col+vec3(3.1,3.1,3.)*m+strip*2.41+w*2.2;
}
vec3 floorColor(vec3 p){
 float z=smoothstep(-2.,4.,p.z);
 vec3 col=mix(vec3(.873,.89,.956),vec3(.982,.929,.902),z);
 for(int i=0;i<3;i++){
   vec2 xy=p.xz-vec2(centres[i],0.);
   float ao=exp(-length(xy*vec2(10.,2.86))*1.5),top=.16*exp(-dot(xy,xy)*1.22);
   col*=1.-.45*ao-top;
   float shape=length((xy-vec2(.16,.31))*vec2(3.2,1.41));
   vec3 rgb=1.-exp(-.25*dye(i));
   col*=1.-rgb*exp(-shape*shape)*.74;
   col+=pow(max(.0,1.-abs(length((xy-vec2(.08,.22))*vec2(3.85,1.43))-.83)),14.)*.51*(1.-rgb);
 }
 return col;
}
vec3 trace(vec3 ro,vec3 rd,float ior){
 vec3 c=vec3(0.),through=vec3(1.);
 bool inside=false;
 for(int b=0;b<10;b++){
   float travel=0.;bool hit=false;
   for(int j=0;j<96;j++){
     vec3 p=ro+rd*travel;
     float s=abs(scene(p));if(s<.00017){hit=true;break;}
     if(travel>15.||p.y<-.001)break;
     travel+=s*.973;
   }
   float floorT=rd.y<-.000001?-ro.y/rd.y:1.e5;
   if(!hit||floorT<travel){
     vec3 env=sky(rd);
     if(floorT<130.){
       vec3 p=ro+floorT*rd;
       env=mix(floorColor(p),env,smoothstep(5.,30.,floorT));
     }
     c+=through*env;break;
   }
   vec3 p=ro+travel*rd;
   int id=p.x<-.394?0:p.x>.394?2:1;
   vec3 n=normalAt(p)*(inside?-1.:1.);
   float ndv=abs(dot(n,rd));
   vec3 d=refract(rd,n,inside?ior:1./ior);
   if(inside)through*=exp(-dye(id)*travel);
   vec3 refl=reflect(rd,n);
   if(dot(d,d)<.1){
     rd=refl;
   }else{
     float f=.041+.959*pow(clamp(1.-ndv,0.,1.),5.);
     vec3 env=sky(refl);
     if(refl.y<-.09&&p.y>0.)env=mix(env,floorColor(p-refl*p.y/refl.y),.4);
     c+=through*env*f;
     through*=1.-f;
     rd=d;inside=!inside;
   }
   ro=p+rd*.0018;
 }
 return c;
}
void main(){
 vec2 xy=(gl_FragCoord.xy-centre)/(369.*shot.x);
 vec3 target=vec3(0.,.97,0.),ro=vec3(mix(.78,5.2,shot.y),mix(2.97,2.32,shot.y),mix(7.94,6.02,shot.y)),fwd=normalize(target-ro),right=normalize(cross(fwd,vec3(0.,1.,0.))),up=cross(right,fwd);
 vec3 rd=normalize(fwd*7.27+xy.x*right+xy.y*up);
 vec3 c=vec3(trace(ro,rd,1.475).r,trace(ro,rd,1.49).g,trace(ro,rd,1.505).b);
 c=pow(max(vec3(.002),c),vec3(.46));c=mix(c,vec3(.97,.966,.951),1.-smoothstep(.0,895.,(gl_FragCoord.x-centre.x)/shot.x+1320.));
 c+=.008*(fract(52.982*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715))))-.5);
 color=vec4(c,1.);
}`,

  curl: `#version 300 es
precision highp float;
uniform sampler2D cover;
uniform float fraction;
out vec4 color;
const vec2 paper=vec2(465.,261.5625);
uniform vec2 res;
uniform float scale;
float rounded(vec2 p){
   vec2 r=abs(p)-paper+13.;
   return length(max(r,0.))+min(max(r.x,r.y),0.)-13.;
}
vec4 page(vec2 p, float angle, float front){
    float a=1.-smoothstep(-.85,.85,rounded(p));
    vec3 ink=texture(cover,p/(paper*2.)+.5).rgb;
    float lit=.84+.16*cos(angle)+.053*sin(angle);
    float gloss=.162*exp(-pow(abs((angle-.91)*3.5),2.));
    vec3 back=mix(vec3(.973,.976,1.),ink,.082)*(.955+.075*cos(angle));
    back+=.082*exp(-pow(abs((angle-2.39)*3.55),2.));
    vec3 rgb=mix(back,lit*ink+gloss,front);
    return vec4(rgb*a,a);
}
void main(){
    vec2 p=(gl_FragCoord.xy-.5*res)*vec2(1.,-1.)/scale;
    vec2 normal=normalize(vec2(.912,.411));
    float R=86.+42.*sin(fraction*3.14159);
    float offset=mix(560.,-818.,fraction);
    float d=dot(p,normal)-offset;
    float angle=asin(clamp(d/R,0.,1.));
    vec2 pf=p+normal*(R*angle-max(d,0.));
    vec2 pb=p+normal*(R*(3.14159265-angle)-d-min(d,0.));
    float edge=1.-smoothstep(R-.85,R+.85,d);
    vec4 front=page(pf,angle,1.);
    vec4 back=page(pb,3.14159265-angle,0.);
    front.rgb*=1.-.30*exp(-max(rounded(pb),0.)/42.);
    vec4 layer=(front*(1.-back.a)+back)*edge;
    float shade=.31*exp(-max(0.,d-R)/39.)*exp(-max(0.,rounded(pf+vec2(-10.,-15.)))/47.);
    shade*=smoothstep(.03,.18,fraction)*(1.-smoothstep(.82,.99,fraction));
    color=layer+vec4(.009,.023,.048,1.)*shade*(1.-layer.a);
}`,

  terrain: `#version 300 es
precision highp float;
precision highp int;
precision highp sampler2D;
uniform vec2 res;
out vec4 frag;
// Alpine sunrise. World coordinates in kilometres, z increases along the flight.
float H2(ivec2 p){
    uint h=uint(p.x)*0x9E3779B9u+uint(p.y)*0x7f4a7c15u+7383u;
    h^=h>>16; h*=0x7feb352du; h^=h>>15; h*=0x846ca68bu;h^=h>>16;
    return float(h)*(1./4294967296.);
}
float nz(vec2 p){
    ivec2 a=ivec2(floor(p));vec2 t=fract(p);
    t=t*t*(3.-2.*t);
    return mix(mix(H2(a),H2(a+ivec2(1,0)),t.x),mix(H2(a+ivec2(0,1)),H2(a+ivec2(1,1)),t.x),t.y);
}
vec2 rot(vec2 p){return vec2(0.8*p.x+0.6*p.y,0.8*p.y-0.6*p.x);}
float fb(vec2 p,int oct){
    float a=.5,q=0.;
    for (int j=0;j<oct;j++){q+=a*nz(p); p=rot(p)*2.07+4.7; a*=.516;}
    return q;
}
float summit(vec2 p,float x,float z,float a,float b,float h){
    vec2 q=(p-vec2(x,z))*vec2(a,b);
    float slope=length(q);
    return h - slope + 0.17*min(abs(q.x),abs(q.y));
}
float hbase(vec2 p){
    vec2 w=vec2(fb(p*1.51,6), fb(p*1.12+vec2(42.,10.),6));
    vec2 P=p+0.275*(w-.5);
    float h=0.74+fb(p*.8,5)*.4; // the valley
    h=max(h,summit(P,-0.48,8.71,.86,.54,3.54));
    h=max(h,summit(P,-0.74,8.42,.69,.54,3.05));
    h=max(h,summit(P,1.47,8.52,1.09,.56,3.30));
    h=max(h,summit(P,2.09,8.73,.82,.64,3.61));
    h=max(h,summit(P,-1.97,7.89,.90,.62,3.43));
    h=max(h,summit(P,-1.07,6.29,.80,.61,2.59));
    h=max(h,summit(P,1.13,6.05,.84,.52,2.72));
    h=max(h,summit(P,0.87,4.89,.65,.71,2.12));
    h=max(h,summit(P,-0.91,4.03,.78,.68,2.34));
    h=max(h,summit(P,-0.20,3.00,.9,.45,2.31));
    float farHeight=1.28+2.05*fb(p*.64+vec2(9,18),6)+.15*abs(p.x);
    h=mix(h,max(h,farHeight),smoothstep(8.1,11.6,p.y));
    // Ridge multifractal. Domain follows the folds of the main mass.
    vec2 p2=rot(P*.72+vec2(-15.,7.1))+.15*w;
    float amp=.56,weight=1.0,f=0.;
    for (int i=0; i<10; i++){
        float u=abs(nz(p2)*2.-1.0);
        float r=1.-u;
        f+=amp*((r*r)-.49)*weight;
        weight=clamp(weight*.2+1.24*r,.28,1.);
        p2=rot(p2)*2.117+vec2(11.7,42.1);
        amp*=.489;
    }
    return h+f*.475;
}
void main(){
    vec2 p=(gl_FragCoord.xy/res-vec2(.5,0.))*16.;
    frag=vec4(hbase(p),0.,0.,1.);
}`,

  alpine: `#version 300 es
precision highp float;
precision highp int;
precision highp sampler2D;
uniform vec2 res;
out vec4 frag;
#define saturate(x) clamp((x),0.,1.)
uniform sampler2D topo, seeds;
uniform float T;
float heightAt(vec2 p,float l){
    return textureLod(topo,p*(1./16.)+vec2(.5,0.),max(0.,l)).r;
}
float heightAt(vec2 p){return heightAt(p,0.);}
// Alpine sunrise. World coordinates in kilometres, z increases along the flight.
float H2(ivec2 p){
    uint h=uint(p.x)*0x9E3779B9u+uint(p.y)*0x7f4a7c15u+7383u;
    h^=h>>16; h*=0x7feb352du; h^=h>>15; h*=0x846ca68bu;h^=h>>16;
    return float(h)*(1./4294967296.);
}
float nz(vec2 p){
    ivec2 a=ivec2(floor(p));vec2 t=fract(p);
    t=t*t*(3.-2.*t);
    return mix(mix(H2(a),H2(a+ivec2(1,0)),t.x),mix(H2(a+ivec2(0,1)),H2(a+ivec2(1,1)),t.x),t.y);
}
vec2 rot(vec2 p){return vec2(0.8*p.x+0.6*p.y,0.8*p.y-0.6*p.x);}
float fb(vec2 p,int oct){
    float a=.5,q=0.;
    for (int j=0;j<oct;j++){q+=a*nz(p); p=rot(p)*2.07+4.7; a*=.516;}
    return q;
}
vec3 normalAt(vec2 p,float l){
    float eps=16./float(textureSize(topo,0).x)*exp2(l);
    vec2 r=vec2(eps,0);
    return normalize(vec3(heightAt(p-r.xy,l)-heightAt(p+r.xy,l),eps*2.,heightAt(p-r.yx,l)-heightAt(p+r.yx,l)));
}
float trace(vec3 ro,vec3 rd){
    float st=.07,prev=0.;
    if(rd.y>.50)return 100.;
    for(int i=0;i<246;i++){
        vec3 X=ro+rd*st;
        if(X.z>=15.93||X.y>6.)return 100.;
        float diff=X.y-heightAt(X.xz);
        if(diff<.0){
            for(int j=0;j<9;j++){
                float mid=(prev+st)*.5;
                X=ro+rd*mid;
                if(X.y<heightAt(X.xz))st=mid;else prev=mid;
            }
            return .5*(st+prev);
        }
        prev=st; st+= max(.0024+st*.0008,min(.37,diff*.265));
    }
    return 100.;
}
float directVis(vec3 X,vec3 ld){
    float v=1.;
    for(float t=.005;t<8.5;t*=1.172){
        vec3 Q=X+ld*t;
        if(Q.z>15.9)break;
        float l=max(0.,log2(t*14.));
        float y=Q.y-heightAt(Q.xz,l);
        v=min(v,(y+.002)/t*11.+.42);
        if(v<.001)break;
    }
    return saturate(v);
}
float satE(float a,float b,float t){
    float m=saturate((t-a)/(b-a));
    return m*m*(3.-2.*m);
}
vec3 skyColor(vec3 rd,vec3 ld,float daylight,float T){
    float y=rd.y;
    float gamma=distance(rd,ld);
    vec3 night=mix(vec3(.042,.076,.155),vec3(.002,.006,.023),smoothstep(-.07,.36,y));
    vec3 dawn=mix(vec3(1.15,.345,.076),vec3(.038,.110,.218),smoothstep(.01,.211,y));
    dawn=mix(dawn,vec3(.0015,.0095,.037),smoothstep(.12,.44,y));
    dawn+=vec3(1.53,.74,.32)*exp(-abs(y-.03)*21.5);
    vec3 sky=mix(night,dawn,daylight);
    if(y>0.0){
        vec2 u=vec2(rd.x,rd.y)*vec2(3.7,25.);
        u+=vec2(y*2.+T*.013,23.1);
        float w=fb(u*1.25+2.45*fb(u*1.52,3),7);
        float veil=smoothstep(.37,.77,w)*.56*smoothstep(0.,.14,y);
        vec3 cirrus=mix(vec3(.02,.036,.088),vec3(1.94,.54,.108)*exp(-y*9.6)+vec3(.017,.082,.18),daylight);
        sky=mix(sky,cirrus,veil);
        vec2 star=rd.xy*410.;
        float l=H2(ivec2(floor(star)));
        vec2 off=fract(star)-.5;
        sky+=vec3(.45,.64,1.)*exp(-dot(off,off)*46.)*smoothstep(.990,1.,l)*smoothstep(.05,.4,y)*(1.-daylight*.85);
    }
    float scatter=exp(-gamma*15.2);
    sky+=vec3(2.76,1.23,.344)*daylight*scatter;
    return sky;
}
// A layer of slowly advecting suspended particles rolls through the pass.
// Coordinates in object space keep banks stable while the camera moves.
float field3(vec3 p){
    vec3 q=fract(p);q=q*q*(3.-2.*q);
    vec2 g=p.xz+vec2(37.,17.)*floor(p.y);
    vec2 uv=(floor(g)+.5+q.xz)/1024.;
    return mix(textureLod(seeds,uv,0.).r,textureLod(seeds,uv+vec2(37.,17.)/1024.,0.).r,q.y);
}
float vapour(vec3 p,float time){
    vec3 q=p*vec3(1.82,3.2,1.79)+vec3(35.2+time*.020,2.,30.);
    float w=field3(q)*.52;
    q=q*2.16+vec3(2,1,9);
    w+=.25*field3(q+time*.013);q=q*2.13+4.;
    w+=.125*field3(q);q=q*2.01+8.;
    w+=.062*field3(q);q=q*2.2-3.;
    w+=.035*field3(q);
    w+=.0275;
    float dy=(p.y-1.76)*1.73;
    return 1.75*smoothstep(1.04,1.48,p.y)*(1.-smoothstep(2.30,2.65,p.y))*saturate(5.3*(w-.484-.13*dy*dy));
}
vec3 fogbank(vec3 src,vec3 ro,vec3 rd,vec3 ld,float dist,float time,float daylight){
    if(rd.y>=-.005)return src;
    float n=max((2.67-ro.y)/rd.y,.15);
    float end=min(min((1.02-ro.y)/rd.y,dist),10.8);
    if(end<=n)return src;
    float delta=(end-n)/22.0;
    float transmission=1.;vec3 col=vec3(0.);
    for(int i=0;i<22;i++){
        vec3 p=ro+rd*(n+(float(i)+.5)*delta);
        float m=vapour(p,time);
        if(m>0.025){
            float cloudLight=saturate(.5+(m-vapour(p+vec3(.095,.094,.043),time))*.21);
            float local=heightAt(p.xz+vec2(.172,.28),3.);
            float exposed=1.-satE(-.09,.39,local-p.y);
            vec3 light=mix(vec3(.029,.067,.154),vec3(.71,.582,.512),satE(1.61,2.56,p.y)*(.39+exposed*.61)*(.50+cloudLight*.49));
            light=mix(vec3(.015,.033,.080),light,daylight);
            float t=exp(-m*delta*1.5);
            col+=light*transmission*(1.-t);
            transmission*=t;
            if(transmission<.018)break;
        }
    }
    return col+src*transmission;
}
float shafts(vec3 ro,vec3 rd,vec3 ld,float d){
    float c=min(d,9.), s=0.;
    for(int i=0;i<10;i++){
        vec3 p=ro+rd*c*((float(i)+.5)/10.);
        float v=1.;
        for(int j=1;j<=8;j++){
            float q=0.875*float(j);
            vec3 x=p+ld*q;
            float h=heightAt(x.xz,4.45);
            v=min(v,satE(-.032*q,.046*q,x.y-h));
        }
        s+=v;
    }
    return s*c*(1./90.);
}

void main(){
    float lift=satE(.55,4.18,T);
    float daylight=satE(.60,2.48,T);
    float a=satE(0.,5.95,T);
    vec3 ro=vec3(-.71 + a*1.47, 2.69+lift*1.07, 1.23+T*.557+.22*lift);
    const float F=1.56;
    vec2 pp=(gl_FragCoord.xy-res*vec2(.5,.517))/min(res.x,res.y);
    vec3 rd=normalize(vec3(pp,F));
    float elev=mix(-.033,.120,satE(.90,4.46,T));
    vec3 ld=normalize(vec3(0.,elev,1.));
    float gamma=distance(rd,ld);
    float d=trace(ro,rd);
    vec3 col=skyColor(rd,ld,daylight,T);
    vec3 sunlight=vec3(1.,.424,.113);
    if (d<50.){
        vec3 p=ro+rd*d;
        float mip=max(0.,log2(d*.66/min(res.x,res.y)*float(textureSize(topo,0).x)/16.));
        vec3 nm=normalAt(p.xz,mip);
        vec3 broad=normalAt(p.xz,2.+mip);
        vec3 pale=normalAt(p.xz,4.+mip);
        float snow=smoothstep(.46,.73,nm.y*.45+.32*broad.y+.23*pale.y
            +.119*(p.y-2.48)+.142*(fb(p.xz*137.,4)-.5));
        float farIce=fb(p.xz*vec2(119,67),4);
        float dark=(.44+.89*farIce)*(.6+.57*nz(p.xz*33.));
        vec3 rock=mix(vec3(.022,.027,.052)*dark,vec3(.8,.91,1.02)*(1.05-.24*farIce),snow);
        float occlusion=saturate(.74+(p.y-heightAt(p.xz,5.))*2.55+(p.y-heightAt(p.xz,7.))*.8);
        vec3 side=normalize(vec3(.806,.344,.526));
        float amount=directVis(p+.002*nm,side);
        float sun=pow(saturate(dot(nm,side)),.83)*amount;
        float amb=.016+.081*nm.y+.057*dot(nm,vec3(-.82,.03,.54));
        vec3 under=rock*(vec3(.29,.71,1.30)*amb*occlusion+.013);
        col=under*(.17+.83*daylight);
        col+=rock*(1.8+smoothstep(2.22,3.48,p.y)*1.41)*sun*sunlight*daylight;
        float fall=pow(1.-saturate(dot(nm,-rd)),4.);
        col+=.084*fall*sunlight*amount*daylight;
        vec3 vapor=mix(vec3(.008,.064,.148), vec3(.126,.146,.22),saturate(.92-abs(p.y-3.4)));
        vapor+=vec3(1.,.39,.06)*exp(-gamma*11.8)*daylight*1.25;
        float V=exp(-d*0.068);
        col=mix(vapor*(.17+.83*daylight),col,V);
        float valley=exp(-abs(p.y-1.66)*3.14)*satE(1.25,5.2,d)*.77;
        col=mix(col,vec3(.072,.14,.26)*(.10+.9*daylight),valley);
    }
    col=fogbank(col,ro,rd,ld,d,T,daylight);
    float discRadius=.055;
    float direct=satE(2.03,2.69,T);
    if(d>50.)col+=vec3(9.,5.4,2.3)*satE(discRadius+.00065,discRadius-.00065,gamma);
    float bloom=exp(-gamma*16.3)+.10*exp(-gamma*5.7)+.17*exp(-gamma*84.);
    col+=bloom*vec3(1.49,.68,.26)*direct;
    vec2 dv=pp-vec2(0.,elev*F);
    col+=vec3(.29,.12,.054)*exp(-abs(dv.y)*302.-abs(dv.x)*6.6)*direct;
    if (gamma < .76 && d<50. && T>1.1) {
        float beam=shafts(ro,rd,ld,d);
        col+=beam*direct*vec3(2.7,.94,.20)*exp(-gamma*7.3);
    }
    vec2 rim=dv-vec2(.028,.066);
    float a0=atan(rim.y,rim.x);
    float core=satE(2.13,2.50,T)*(1.-satE(2.48,3.37,T));
    float rays=pow(abs(cos(a0*5.)),22.)*exp(-length(rim)*13.3);
    col+=vec3(1.87,.94,.217)*core*(.68*rays+exp(-length(rim)*15.2)+.46*exp(-abs(rim.y)*385.-abs(rim.x)*4.8));
    vec3 hdr=max(col,vec3(0.));
    hdr=pow(hdr,vec3(1.105,1.085,1.04));
    float v=1.-.21*dot(pp,pp);
    vec3 srgb=pow(1.-exp(-hdr*vec3(1.005,.975,.93)*max(v,0.)*1.14),vec3(.4545));
    // The ridgeline occludes the disk before the sky turns to daylight.
    float opacity=d<50. ? 1. : satE(.94,2.25,T);
    frag=vec4(srgb*opacity,opacity);
}`
};
