// AFTERGLOW. A match cut from a distant sun to an opal diffuser.
float turn2(float t){return sm(8.265,8.834,t)+sm(9.337,9.963,t);}
C bronze2(float a,float v,float noise,float power){
    float brush=.078*sin(v*1787.+noise*3.74)+.07*noise;
    float k=.12+.68*sq(cos(a*2.58-.51))+.26*sq(cos(a*5.5+2.1))+.3*bell((a+.65)*6.);
    k*=.823+brush;
    C metal=mix(ink(0x341507),SC_brass,k);
    metal+=C(.81,.517,.275)*pwr(k*.91,3.2);
    metal+=C(1.,.81,.459)*(.61*bell((a+.611)*18.)+.42*bell((a-1.292)*19.)+.46*bell((a-.39)*10.));
    metal*=.71+.29*power;
    return metal;
}
float skyline(V p,float scale,float base,float seed){
    float i=p.x*scale;
    float k=floor(i);
    float r=hash(k+seed);
    float x=fract(i)-.5;
    float y=p.y-base+.122*r+.056*noise(V(i*.51,seed));
    float d=max(abs(x)-(.458+.042*r),-y*scale);
    d=min(d,box(V(x,y*scale)-V(.16,-.136),V(.141,.15)));
    d=min(d,box(V(x,y*scale)-V(.103,-.293),V(.008,.193+r*.366)));
    d=min(d,box(V(x,y*scale)-V(-.224,-.059),V(.038,.112)));
    return d/scale;
}
C dusk(V p,Art a,float t){
    V sun=p-V(.049,-.273+.079*sm(-.81,3.,t));
    float d=length(sun)-.169;
    C col=mix(ink(0x873e46),SC_sunset,sm(-.837,-.12,p.y));
    col+=C(.302,.192,.087)*hot(sun,.513);
    float haze=fb(a,p*V(.371,4.1)+V(.003*t,.531));
    float mist=wig(a,p*V(.31,16.12));
    col+=C(.29,.195,.114)*(haze-.51+mist*.35)*sm(-.05,-.51,p.y);
    col+=C(.73,.31,.092)*hot(sun,.151);
    col+=C(.27,.12,.051)*exp(-abs(d)*23.);
    C solar=mix(ink(0xfff1ae),ink(0xffc45a),sm(-.2,.148,sun.y));
    col=mix(col,solar,aa(d-.0014*wig(a,p*V(3.,14.)),.004));
    col+=C(.73,.492,.316)*hot(sun,.168);
    float clouds=sm(.52,.81,fb(a,p*V(.42,7.1)+V(t*.008,.87))+.14*mist);
    col=mix(col,ink(0xb7381c),.37*clouds);
    for(int j=0;j<5;j++){
        float jj=float(j);
        float dist=skyline(V(p.x+1.2*jj+t*(.0005+.0016*jj),p.y),23.-jj*4.6,.118+.094*jj,136.+jj*8.);
        if(j==0)dist=min(dist,-p.y+.034+.066*wig(a,V(p.x*.668,.1)));
        C house=mix(ink(0xa54231),ink(0x130e19),sm(.04,3.9,jj));
        house+=C(.516,.223,.052)*hot(sun,.36)*pwr(1.-jj/5.,2.);
        V windows=V(p.x+t*(.0005+.0016*jj),p.y)*V(112.,84.)/(1.+.318*jj);
        float n=h2(floor(windows)+jj);
        if(n>.861)house+=C(.88,.47,.15)*sm(.0,.249,-dist)*aa(box(fract(windows)-.5,V(.164,.199)),.295);
        col=mix(col,house,aa(dist,.0023+.00093*jj));
        col+=C(.26,.113,.066)*bell(dist*153.)*(.123+1.-jj/4.);
    }
    V b=p-V(-.652+.21*t,.216-.103*t-.014*sin(4.*t));
    b=rr(b,.299);
    float wing=sin(12.31*t+.86);
    float d1=taper(b,V(-.018,.0),V(.024,.001),.004,.0016);
    for(float i=-1.;i<2.;i+=2.){
        V k=V(.011+i*.027,-.035+.024*wing*i);
        d1=min(d1,taper(b,V(.004,.0),k,.007,.0051));
        d1=min(d1,taper(b,k,k+V(-.036+i*.015,-.026+.033*wing),.0056,.0002));
    }
    col=mix(col,ink(0x221718),aa(d1,.0026));
    return col*(1.-.169*dot2(p));
}
C room2(V p,Art a,float t,float power,float blur){
    float dr=.171-.034*p.x;
    float ms=.002+blur;
    C wall=mix(ink(0x140d10),ink(0x543125),sm(-.76,.14,p.y));
    wall+=C(.132,.069,.045)*wig(a,p*V(1.69,.426));
    wall+=C(.687,.269,.07)*hot((p-V(.088,-.086))*V(1.06,.962),.398)*(.241+.759*power);
    float x=p.x-.177;
    if(x>-.117){
        float sky=sm(-.62,-.087,p.y);
        C window=mix(ink(0x2b324d),ink(0xd97451),sky);
        window=mix(window,ink(0xffab5d),bell((p.y+.017)*14.));
        float city=skyline(p,13.,.119,32.);
        window=mix(window,ink(0x231824),aa(city,.026+blur));
        for(int i=0;i<13;i++){
            float j=float(i);
            V q=p-V(.146+.37*hash(26.+j),.176*hash(j+79.));
            window+=C(.99,.486,.193)*.858*aa(length(q)-.012,.013+blur);
        }
        float period=.057;
        float v=fract((p.y-.046*p.x)/period)-.5;
        float bar=abs(v)*period;
        C wood=mix(ink(0x291512),ink(0x8e482a),sm(.172,.381,v));
        wood+=C(.056,.037,.018)*wig(a,p*V(.7,15.));
        window=mix(window,wood,aa(bar-.0181,.005+blur));
        window+=C(.77,.299,.095)*.413*bell((v+.289)/(.065+blur));
        window=mix(window,ink(0x251515),aa(abs(p.x-.448)-.003,.006+blur));
        window=mix(window,ink(0x170e0c),aa(abs(x)-.027,.005+blur));
        wall=mix(wall,window,sm(-.041-blur,.005+blur,x));
    }
    float fy=p.y-dr;
    if(fy<-.067)return wall;
    float depth=.12+fy;
    V wood=V(p.x-.45*fy,p.y*5.2);
    float curl=fb(a,wood*V(.267,1.43));
    float grain=.54*wig(a,wood*V(.74,6.3)+curl*.146)+.58*wig(a,wood*V(.59,1.13))+.09*wig(a,wood*V(1.,48.));
    V beam=p-V(.146,.376);
    float b=glow(beam*V(.815,1.191),.27+.263*power);
    C desk=mix(ink(0x251311),ink(0x9a4921),b*(.261+.765*power));
    desk*=.82+.46*curl+.594*grain;
    float pool=hot(beam*V(.749,1.11),.185+.194*power);
    desk+=C(.744,.384,.135)*b*power*(.414+grain);
    desk+=C(.521,.365,.193)*power*bell((beam.x+.048-.071*grain)/.123)*(.617+grain)*pool;
    float line=abs(fract(wood.y*.877)-.5);
    desk*=1.-.174*aa(line-.003,.014);
    desk*=1.-.896*glow((beam-V(.0,.051))*V(.49,1.214),.124);
    desk+=.082*(nt(a,p*V(.73,2.91)).b-.5);
    return mix(wall,desk,sm(-ms,.022+ms,fy));
}
C cup2(C col,V p,Art a,float power,float blur,float t){
    V q=p-V(-.253,.343);
    float shadow=seg(q*V(.54,1.),V(.0,.0),V(-.199,.219));
    col*=1.-(.24+.564*power)*aa(shadow-.088,.051+.19*(1.-power))*sm(-.01,.042,q.y);
    col*=1.-.64*hot(q*V(.583,1.43),.074);
    float u=q.x/.107;
    float z=sqrt(sat(1.-u*u));
    float d=max(abs(q.x)-.106-.013*abs(q.y),max(q.y-.026*z,-q.y-.177-.028*z));
    float handle=abs(length((q-V(-.112,-.087))*V(1.38,1.))-.064)-.011;
    float m=min(d,handle);
    float lit=sm(-.613,.968,u)*(.134+.866*power);
    C ceramic=mix(ink(0x201819),ink(0xfac585),lit);
    ceramic+=C(.314,.245,.176)*bell((u-.771)*17.)*(.21+.79*power);
    ceramic+=C(.57,.32,.09)*.362*exp(-abs(d)*125.)*sm(-.096,-.177,q.y);
    ceramic+=.017*wig(a,p*8.);
    float top=length(V(q.x,(q.y+.177)*3.918));
    ceramic=mix(ceramic,ink(0xedb67c)*(.55+.46*lit),aa(top-.109,.013+blur));
    ceramic=mix(ceramic,ink(0x3a1e15),aa(top-.092,.008+blur));
    ceramic+=C(.42,.16,.051)*bell((top-.084)*162.)*sm(.051,.087,q.x);
    col=mix(col,ceramic,aa(m,.005+blur));
    V vapor=q+V(.0,.19);
    float y=-vapor.y;
    float x=vapor.x+.027*sin(y*17.-t*1.85)+.023*wig(a,vapor*4.);
    float mist=sm(.26,.78,fb(a,V(x*4.,vapor.y*2.08+t*.086)));
    col+=C(.84,.651,.436)*.216*mist*bell(x/(.043+.131*abs(y)))*sm(-.01,.07,y)*sm(.36,.059,y)*(.31+.69*power);
    return col;
}
C shade2(C col,V q,Art a,float power,float px){
    float r=.206;
    float d=length(q)-r;
    V v=q/r;
    float h=sqrt(sat(1.-dot2(v)));
    float f=pow(1.-h,2.);
    float warm=sat(.369+.31*v.y+.194*h+.065*v.x);
    float grain=nt(a,q*V(.72,.6)).b-.5;
    C glass=mix(ink(0xc36a32),ink(0xffd89e),.473+.42*h+.074*v.y);
    C sunny=mix(ink(0xff9838),SC_bulb,sm(-.616,.579,v.y));
    sunny+=C(.178,.223,.226)*hot(v-V(-.132,.306),.638);
    sunny+=C(.33,.17,.14)*f;
    glass=mix(glass,sunny,power);
    glass+=C(.37,.23,.155)*(.17+.83*power)*hot((v-V(.01,.326))*V(.77,.97),.512);
    glass+=C(.66,.63,.541)*glow((v-V(-.482,-.54))*V(.989,1.73),.367)*.269;
    glass+=.027*grain+.041*wig(a,q*3.31);
    glass+=C(.577,.405,.274)*f*.42;
    glass*=1.-.12*sm(.87,1.03,v.y);
    float ambient=(.243+.81*power);
    col+=ink(0xff7629)*ambient*(.39*hot(q,.284)+.27*glow(q,.289));
    col+=C(.652,.314,.143)*.389*ambient*bell(d*13.);
    col=mix(col,glass,aa(d,px));
    col+=C(.369,.193,.064)*.36*ambient*exp(-abs(d)*175.);
    return col;
}
C control2(C col,V q,Art a,float t,float power,float px){
    float y=q.y,x=q.x;
    float r=.189;
    float u=asin(clamp(x/r,-.999f,.999f));
    float tilt=.244;
    float z=cos(u);
    float g=wig(a,q*V(.52,13.))+.68*(nt(a,q*2.173).b-.5);
    float top=length(V(x,y/tilt))-r;
    float rot=turn2(t)*TAU/31.;
    C flat=bronze2(atan2(x,y/tilt),top,g,power)*.84;
    flat*=.59+.41*sm(-.143,-.073,top);
    flat+=C(.51,.193,.033)*bell((top+.014)*766.);
    col=mix(col,flat,aa(top,px));
    float py=y-r*tilt*z;
    float base=max(abs(x)-r,max(-py,py-.079));
    float spin=u+rot;
    float texture=.5+.5*cos(248.*spin);
    float grooves=sm(.148,.588,texture);
    C body=bronze2(u,py,g,power);
    C ring=body*(.52+.473*grooves+.287*sin(248.*spin))+.011*g;
    float band=max(-py+.017,py-.052);
    ring*=.72+.28*sm(.0,-.005,band);
    body=mix(body,ring,aa(band,px));
    body*=1.-.767*aa(abs(py-.058)-.0028,px);
    body*=1.-.821*aa(abs(py-.013)-.0017,px);
    body*=.38+.62*sm(.079,.074,py);
    body*=.67+.33*sm(.001,.009,r-abs(x));
    body+=C(.71,.461,.204)*aa(abs(py-.002)-.001,px);
    body+=C(.47,.321,.152)*aa(abs(py-.069)-.00089,px);
    // The engraved index on the case stays put as the numbered collar rotates into place.
    float dim=fract(spin*31./TAU+.5)-.5;
    float gapD=abs(dim)*TAU*r/31.;
    float mark=max(gapD-.00121,abs(py-.035)-.012);
    body=mix(body,ink(0x2d160e),aa(mark-.00104,px));
    body=mix(body,ink(0xffecb5),aa(mark,px));
    float index=tri(V(x,py),V(-.006,.072),V(.006,.072),V(.0,.061));
    body=mix(body,ink(0xffebbd),aa(index,px));
    col=mix(col,body,aa(base,px));
    float contact=sm(7.027,7.957,t)*sm(10.931,10.29,t);
    if(contact>.0){
        float xo=.086-.0367*turn2(t);
        V tip=V(xo+.183*(1.-contact),.074+.013*(1.-contact));
        V loc=rr(q-tip,-.346);
        float radius=.069+.025*sm(.072,.213,loc.x);
        V u2=loc-V(max(loc.x,.058f),.042*loc.x);
        float d=length(u2)-radius;
        col*=1.-.728*aa(length((u2+V(.007,.005))*V(.937,.791))-radius,.031)*contact*aa(base,.084);
        if(d<px){
            C normal=C(u2/radius,sqrt(sat(1.-dot2(u2/radius))));
            float hue=sat(.472+.61*dot(normal,normalize(C(-.442,-.682,.542))));
            float fold=bell((loc.x-.201+.128*loc.y)*212.);
            float skinlines=sin(length((loc-V(.059,.065))*V(.83,.732))*3641.+10.*wig(a,loc*1.47));
            C skin=mix(ink(0x592616),ink(0xf49e57),hue);
            skin*=.971+.025*skinlines+.117*wig(a,loc*8.)-.142*fold;
            skin+=C(.43,.21,.13)*pwr(hue,6.);
            V nail=rr(loc-V(.079,-.019),-.034);
            float fingernail=roundbox(nail,V(.065,.043),.031);
            skin*=1.-.36*bell((fingernail-.0011)*731.);
            C bed=mix(ink(0xb84e38),ink(0xffb177),.661-.27*nail.x/.064);
            bed+=C(.28,.171,.109)*.65*bell((nail.y+.023)*141.);
            bed+=C(.34,.268,.185)*aa(fingernail+.004,px)*sm(-.044,-.064,nail.x);
            skin=mix(skin,bed,aa(fingernail,px));
            skin+=C(.28,.16,.057)*aa(abs(fingernail)-.00082,px);
            col=mix(col,skin,aa(d,px));
        }
    }
    return col;
}

C lamp2(C col,V q,Art a,float t,float power,float px){
    float y=q.y;
    float x=q.x;
    float width=.041+.053*sm(.41,.446,y)+.027*sm(.263,.218,y);
    float ang=asin(clamp(x/width,-1.f,1.f));
    float v=y-.01*cos(ang);
    float shape=max(abs(x)-width,max(.165-y,y-.437));
    float s=wig(a,q*V(.36,9.))+nt(a,q).b-.5;
    C body=bronze2(ang,v,s,power);
    body*=1.-.78*aa(abs(v-.261)-.0035,px);
    body*=.79+.21*sm(.252,.169,v);
    body+=C(.81,.51,.22)*power*bell((v-.217)*31.1);
    body+=C(.56,.42,.31)*aa(abs(v-.255)-.001,px);
    col=mix(col,body,aa(shape,px));
    V base=q-V(0,.419);
    C bulk=control2(col,base,a,t,power,px);
    float collar=length(V(q.x,(q.y-.418)/.267));
    col=bulk;
    col=mix(col,body*.81,aa(shape,px)*sm(.443,.395,q.y));
    float ring=length(V(q.x,(q.y-.428)/.255))-.092;
    col+=C(.61,.42,.21)*aa(abs(ring)-.002,px)*sm(.399,.431,q.y);
    col=shade2(col,q,a,power,px);
    return col;
}
C book2(C col,V p,Art a,float t,float power){
    float f=sm(15.084,15.937,t);
    float angle=PI*f;
    V q=p-V(-.281,.581);
    q=rr(q,-.171);
    float skew=.406;
    float t0=sm(-.216,.212,q.y);
    float dx=q.x+.59*q.y;
    if(abs(q.x)>.619||q.y>.31||q.y<-.49)return col;
    float bottom=max(max(-dx-.006,dx-.323),abs(q.y)-.122);
    col*=1.-.674*aa(max(max(-dx-.012,dx-.348),abs(q.y-.034)-.132),.094);
    col=mix(col,ink(0x281414),aa(bottom-.009));
    float rim=max(max(-dx-.0,dx-.322),max(abs(q.y+.022)-.123,abs(q.y+.015)-.146));
    C pages=mix(ink(0x543525),ink(0xd09a61),.37+.45*power);
    pages*=.85+.132*sin(q.y*1744.);
    col=mix(col,pages,aa(rim));
    float paper=max(max(-dx,dx-.319),abs(q.y+.037)-.119);
    C ivory=ink(0xf3d69b)*(.45+.47*power);
    float rows=abs(fract((q.y+.116)*104.)-.5);
    float inkline=max(max(abs(dx-.149)-.113,abs(q.y+.04)-.084),rows*.011-.00092);
    C page=ivory*(1.-.39*aa(inkline))*(.51+.49*sm(.0,.041,dx));
    col=mix(col,page,aa(paper));
    float y0=q.y+.038;
    float den=-cos(angle)*.331-.596*sin(angle)*.308;
    float u=(q.x+.59*q.y)/((den<0.?-1.:1.)*max(.00002f,abs(den)));
    float v=y0+u*.308*sin(angle);
    float left=max(max(-u,u-1.)*.223,abs(v)-.124);
    C interior=ivory*(.72+.26*cos(angle))*(1.-.31*aa(max(abs(v)-.09,rows*.01-.001)));
    C fabric=ink(0x152323)+C(.21,.14,.057)*power;
    fabric*=.82+.23*fb(a,V(u*.71,v)*V(10.,19.));
    float detail=abs(box(V((u-.5)*.322,v),V(.133,.098)))-.00087;
    fabric+=C(.46,.26,.071)*aa(detail);
    fabric+=ink(0xe8a541)*aa(abs(length(V((u-.5)*.324,v*2.48))-.056)-.003)*.71;
    col=mix(col,den<0.?interior:fabric,aa(left)*sm(.0,.018,abs(den)));
    return col;
}
C scene(V p,Art a,constant Frame& c,device const float4* buf){
    float t=max(0.f,c.time),tc=c.nominal;
    if(tc<3.)return dusk(p,a,t);
    float slide=sm(3.,6.871,t);
    float end=sm(14.996,15.916,t);
    float scale=mix(.169/.206,1.221,slide);
    float level=(tc<11.?1.:mix(1.,SC_dim_to,sm(11.061,13.964,t)));
    V origin=V(.138,-.096);
    V pos=mix(V(.049,-.194),V(.105,-.161),slide);
    if(tc>=7.&&tc<11.){
        scale=4.363+.136*sm(7.,11.,t);
        pos=V(-.031,-.488*scale-.01);
    }else if(tc>=11.){
        scale=1.156-.176*end;
        pos=mix(V(.142,-.145),V(.162,-.056),end);
    }
    float px=PX/scale;
    V q=(p-pos)/scale;
    V world=q+origin;
    float blur=scale>3.?.044:.004;
    C col=room2(world,a,t,level,blur);
    col=cup2(col,world,a,level,blur,t);
    col=book2(col,world,a,t,level);
    col=lamp2(col,q,a,t,level,px);
    col*=1.-.142*dot2(p);
    if(tc>=15.){
        float u=sm(15.15,15.69,t);
        float m1=letter(a,p,V(-.235,-.633+.023*(1.-u)),fitText(.103,.433,L_title),L_title)*u;
        float m2=letter(a,p,V(-.173,-.477+.015*(1.-u)),fitText(.111,.555,L_title2),L_title2)*sm(15.38,15.945,t);
        float info=letter(a,p,V(-.265,.77),.028,L_tag)*u;
        col*=1.-.294*glow((p+V(.156,.541))*V(.63,1.),.333);
        col=mix(col,ink(0xffeeca),m1+m2);
        col=mix(col,ink(0xf2ddbc),info);
    }
    return col;
}
