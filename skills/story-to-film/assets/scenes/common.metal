// Coordinates are centred, one unit per short edge, +y goes down.
typedef float2 V;
typedef float3 C;
typedef texture2d<float> Art;
#define PI 3.14159265358979323846f
#define TAU 6.2831853071795864769f
#define J float2
#define T float3
constexpr sampler samp(coord::normalized,address::clamp_to_edge,filter::linear,mip_filter::linear);
inline C ink(uint u){return C(float(u>>16),float((u>>8)&255),float(u&255))/255.f;}
inline float sat(float x){return saturate(x);}
inline float ramp(float a,float b,float x){return sat((x-a)/(b-a));}
inline float sm(float a,float b,float x){float y=ramp(a,b,x);return y*y*(3.-2.*y);}
inline float sq(float x){return x*x;}
inline float cu(float x){return x*x*x;}
inline float dot2(V p){return dot(p,p);}
inline float bell(float x){return exp(-x*x);}
inline float aa(float d,float w=PX){return sm(w*.65,-w*.65,d);}
inline float ls(float v,float w){return aa(abs(v)-w);}
inline float pwr(float v,float e){return pow(max(v,0.f),e);}
inline float hash(float p){p=fract(p*.1031f);p*=p+33.33f;p*=p+p;return fract(p);}
inline float h2(V p){C q=fract(p.xyx*C(.1031,.1030,.0973));q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}
inline V h22(V p){C q=fract(p.xyx*C(.1031,.1030,.0973));q+=dot(q,q.yzx+33.33);return fract((q.xx+q.yz)*q.zy);}
inline float noise(V x){V i=floor(x),f=fract(x);f=f*f*(3.-2.*f);return mix(mix(h2(i),h2(i+V(1,0)),f.x),mix(h2(i+V(0,1)),h2(i+1.),f.x),f.y);}
inline float nv(float x){float i=floor(x),f=fract(x);return mix(hash(i),hash(i+1.),f*f*(3.-2.*f));}
inline V rr(V p,float a){float cs=cos(a),sn=sin(a);return V(cs*p.x-sn*p.y,sn*p.x+cs*p.y);}
inline V unit(float a){return V(cos(a),sin(a));}
inline float cross2(V a,V b){return a.x*b.y-a.y*b.x;}
inline float box(V p,V b){V q=abs(p)-b;return length(max(q,V(0)))+min(0.f,max(q.x,q.y));}
inline float roundbox(V p,V b,float r){return box(p,b-r)-r;}
inline float seg(V p,V a,V b){V q=p-a,d=b-a;return length(q-d*sat(dot(q,d)/max(dot(d,d),1.e-9f)));}
inline float taper(V p,V a,V b,float r0,float r1){V q=p-a,d=b-a;float t=sat(dot(q,d)/max(dot(d,d),1.e-9f));return length(q-t*d)-mix(r0,r1,t);}
inline float tri(V p,V a,V b,V c){float s=sign(cross2(b-a,c-a));return max(max(cross2(p-a,normalize(b-a))*s,cross2(p-b,normalize(c-b))*s),cross2(p-c,normalize(a-c))*s);}
inline C tex(Art a,V uv,float lod=0.){return a.sample(samp,uv/4096.f,level(lod)).rgb;}
inline C nt(Art a,V uv){return tex(a,fract(uv)*1023.+.5);}
inline float fb(Art a,V p){return nt(a,p).r;}
inline float fn(Art a,V p){return nt(a,p).g;}
inline float wig(Art a,V p){return fb(a,p)-.5;}
// Preserve glyph aspect as the copy changes. Fit within the authored safe width.
inline float fitText(float h,float w,float4 at){return min(h,w*at.w/at.z);}
inline float letter(Art a,V p,V center,float h,float4 at){
    V q=(p-center)/h*at.w+.5*at.zw;
    if(any(q<0.)||any(q>at.zw)) return 0.;
    return tex(a,at.xy+q,clamp(log2(PX*at.w/h)-.35,0.f,3.5f)).r;
}
inline float glow(V p,float r){return exp(-dot2(p)/(r*r));}
inline float hot(V p,float r){return 1./(1.+dot2(p)/(r*r));}
inline C glint(V v,C tint,float scale){
    V u=v/scale;
    float g=hot(u,.021)*1.8+hot(u,.25)*.29+hot(u*V(1.,21.),.25)*.72+hot(u*V(23.,1),.098)*.54;
    return tint*g;
}
inline C caption(C col,V p,Art a,float4 at,float y,float ht,bool paper){
    ht=fitText(ht,y>.5?.86:1.52,at);
    float w=at.z/at.w*ht;
    float m=letter(a,p,V(0,y),ht,at);
    if(paper)return mix(col,ink(0x132f4d),m);
    float soft=sm(.055,.0,box(p-V(0,y),V(w*.5,.54*ht)));
    col*=1.-.39*soft;
    col*=1.-.5*letter(a,p,V(.0006,y+.002),ht,at);
    return mix(col,C(.996,.985,.946),m);
}
inline C display(C col,V uv,constant Frame& c){
    float grain=(h2(floor(uv*V(c.width,c.height)) + V(1.245,3.033)*float(c.frame%257))- .5f);
    C s=saturate(col+grain*.021);
    return select(pow((s+.055)/1.055,C(2.4)),s/12.92,s<=.04045);
}
inline float stars(V p,float density,float size,float t){
 V grid=p*density,cell=floor(grid),x=fract(grid)-.5;
 float n=h2(cell);
 if(n<.66)return 0.;
 V d=x-.62*(h22(cell+13.)-.5);
 float w=(.5+sq(ramp(.91,1.,n))*1.8)*size;
 return (.12+.7*sq(ramp(.76,1.,n)))*(.82+.18*cos(t*2.+90.*n))*(glow(d,w)+hot(d,w*3.)*.17);
}
