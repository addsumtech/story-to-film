// WINTER POST. Coordinates local to the globe. The snow and foreground trees are at separate depths.
float scurve(float x){return .433+.092*cos(x*3.1)+.037*sin(x*6.3-.8);}
float bokeh(V p,float r){
    float d=length(p)/r;
    return .54*glow(p,r*1.15)+sm(1.06,.9,d)*(.24+.29*pwr(d,2.))+.48*bell(11.*(d-.94));
}
C pine(C col,V pos,float size,float seed,float ambient,float px,Art a){
    V p=pos/size;
    if(p.y< -1.04||abs(p.x)>.43||p.y>.04)return col;
    p.y+=1.;
    float sp=px/size;
    p.x+=p.y*.025*sin(seed*6.);
    float wood=box(p-V(0,.69),V(.016,.327));
    col=mix(col,ink(0x2f1f36),aa(wood,sp));
    if(p.y>.986||p.y<-.01)return col;
    float x=abs(p.x);
    float needle=wig(a,p*V(24.,29.)+seed)*.015+wig(a,p*V(9.,11.))*.027;
    float shag=wig(a,V(p.x*7.+seed,p.y*.4))*.064;
    float y=p.y-needle-.17*x;
    float j=floor(sqrt(max(y,0.f))*10.8);
    for(int i=0;i<3;i++){
        float id=j+float(i)-1.;
        if(id<1.||id>9.)continue;
        float n=hash(id*77.31+seed);
        float top=sq((id-.7)/10.);
        float h=.076+id*.023;
        float w=(.055+.026*id)*(.82+.32*n);
        float v=(p.y-top-needle-shag*.06*id)/h;
        float line=v-x/w*(.85+.15*n);
        float edge=min(line,1.-v+.22*x/w);
        C leaf=mix(ink(0x080e27),ink(0x283c67),ambient);
        C light=mix(ink(0x496ba0),ink(0xfaf4fa),sat(.52-.97*p.x+.38*shag));
        light=mix(light,ink(0xb5d4fc),sm(.8,.0,p.y)*.46);
        leaf*=.55+.7*sat(v);
        leaf+=ink(0xe1511e)*sm(.098,.34,-p.x)*.26;
        float snow=sm(.39,.24,line+.095*noise(p*61.-n)*2.-.11*sin(p.x*72.+id*5.19));
        snow=max(snow,sm(.23,.04,v));
        C arm=mix(leaf,light*(.31+.69*ambient),snow*(.8+.19*sm(.95,.23,v)));
        arm*=.85+.21*fn(a,p*7.);
        col=mix(col,arm,aa(-edge*h,sp));
    }
    return col;
}
C chalet(C col,V p,Art a,float t,float px,float lit){
    float x=p.x,y=p.y;
    V w=p-V(-.078,-.157);
    float shift=x-.116,ang=.25;
    if(x>-.28&&x<.4&&y<.096){
        // Chimney with a lip of snow, and a plume caught in the wind.
        V g=V(x-.151,y+.622);
        float u=max(0.f,-g.y);
        V smoke=V(g.x-.38*u-.035*sin(t*1.1-u*15.)*sm(.0,.19,u),g.y);
        float st=fb(a,smoke*V(6.1,2.4)+V(0,t*.174));
        float plume=bell(smoke.x/(.022+u*.4))*sm(.34,.02,u)*sm(-.01,.063,u);
        col=mix(col,ink(0xceddfb),plume*.69*sm(.16,.78,st));
        float ch=box(g-V(0,.133),V(.026,.133));
        ch=min(ch,box(g-V(0,.011),V(.036,.009)));
        C brick=mix(ink(0x4d2728),ink(0x91605a),sm(-.008,-.01,g.x));
        col=mix(col,brick,aa(ch,px));
        col=mix(col,ink(0xc3daff),aa(roundbox(g,V(.034,.009),.008),px));
        float facade=max(max(abs(x)-.185,-y-.467+abs(x)*1.225),y-.009);
        float side=box(V(x-.264,y+.11+.29*(x-.185)),V(.079,.12));
        float plank=fract(y*37.+max(0.f,x-.185)*11.);
        C cl=mix(ink(0x52252a),ink(0x211628),sm(-.29,.01,y)*.55);
        cl+=ink(0xc15622)*lit*(.057+.47*glow(w,.134));
        cl*=.68+.42*sm(.0,.16,plank)+.21*wig(a,V(x*3.,y*52.));
        cl*=1.-.45*sm(.171,.175,abs(x));
        col=mix(col,cl,aa(facade,px));
        col=mix(col,cl*C(.48,.48,.65),aa(side,px));
        float roof=box(V((x-.095)-.75*(y+.464+.35*(x-.095)),y+.464+.35*(x-.095)),V(.101,.3));
        // Ridge to eave is a proper quadrilateral.
        float roofy=y+.479+.295*x;
        V s=V(x-roofy*.637,roofy);
        roof=max(max(-s.x-.012,s.x-.204),max(-s.y,s.y-.353));
        col=mix(col,ink(0x180f23),aa(roof,px));
        float drips=.006*wig(a,p*19.)+.005*cos(s.x*165.);
        float white=max(max(-s.x-.014,s.x-.208),max(-s.y-.024,s.y-.331+drips));
        C snow=mix(ink(0x425d96),ink(0xd7e7ff),sm(.344,.316,s.y+drips));
        snow*=1.-.34*sm(.126,.31,s.y)+.2*wig(a,V(x,y)*4.);
        col=mix(col,snow,aa(white,px));
        float rafter=seg(V(abs(x),y),V(0,-.476),V(.226,-.203));
        col=mix(col,ink(0x3c1925)+lit*ink(0xeb762b)*.22,aa(rafter-.022,px));
        col=mix(col,ink(0xb5cffa),aa(seg(V(abs(x),y),V(0,-.498),V(.229,-.227))-.022+drips*.69,px));
        col=mix(col,ink(0xe9f1ff),aa(seg(V(abs(x),y),V(0,-.507),V(.229,-.236))-.012+drips*.47,px));
        // lintel and door
        float door=box(p-V(.085,-.087),V(.043,.097));
        col=mix(col,ink(0x180f21),aa(door-.009,px));
        col=mix(col,mix(ink(0x9e3422),ink(0x62222c),y+.32),aa(door,px));
        col+=ink(0xfcb444)*aa(length(p-V(.057,-.069))-.006,px);
        float win=box(w,V(.066,.066));
        col=mix(col,ink(0x28172a),aa(win-.014,px));
        col=mix(col,ink(0xb07450),aa(win-.006,px));
        float panes=max(win,.003-min(abs(w.x),abs(w.y)));
        C glass=mix(ink(0x304066),SC_window+C(.28,.19,.084)*glow(w,.052),lit);
        glass*=.75+.25*sm(-.02,.021,w.y);
        col=mix(col,glass,aa(panes,px));
        col=mix(col,ink(0xffebc8),aa(roundbox(w-V(0,.077),V(.092,.008),.006),px));
        float o=length(p-V(0,-.331));
        col=mix(col,ink(0x190d1b),aa(o-.041,px));
        col=mix(col,ink(0x86614b)+ink(0xff9f28)*lit,aa(max(o-.029,.003-abs(x)),px));
        col=mix(col,ink(0x292032),aa(seg(p,V(.016,-.004),V(.144,-.004))-.011,px));
        V sw=p-V(.259,-.154-.28*max(0.f,x-.185));
        col=mix(col,ink(0x28101a),aa(box(sw,V(.049,.074)),px));
        col=mix(col,ink(0xf8962c)*(.21+.79*lit),aa(max(box(sw,V(.037,.062)),.004-min(abs(sw.x),abs(sw.y))),px));
        // Golden beads down the snowy roof.
        float k=clamp(round(abs(x)*28.),0.f,6.f);
        V bulb=V(abs(x),y)-V(.0357*k,-.444+.04335*k);
        col+=ink(0xffae49)*(hot(bulb,.006)+.32*hot(bulb,.018))*(.75+.19*cos(4.*t+3.*k))*lit;
    }
    col+=lit*ink(0xff9727)*(.31*hot(w,.124)+.285*hot(w,.059)+.31*hot(p-V(.258,-.155),.067));
    col+=lit*ink(0xff8e26)*(.46*hot(p-V(0,-.328),.043));
    return col;
}
C village(V q,Art a,float t,float px,float lit){
    float m=sm(-.88,.39,q.y);
    C col=mix(ink(0x091541),SC_sky,m);
    float sunset=sm(.41,-.26,-q.y)*(.26+.58*fb(a,q*V(.76,2.4)));
    col+=C(.41,.17,.087)*sunset;
    float cloud=fb(a,V(q.x*.49+t*.004,q.y*1.287));
    col+=ink(0x9b75d6)*cloud*sm(.35,.96,cloud)*.31;
    col+=C(.93,.94,1.)*stars(q,21.,.029,t);
    V moon=q-V(.224,-.394);
    col+=C(.58,.44,.37)*hot(moon,.123)*.94;
    float cres=max(length(moon)-.104,.094-length(moon-V(.04,-.04)));
    col=mix(col,ink(0xffefd5),aa(cres,px));
    for(int j=0;j<3;j++){
        float n=float(j);
        float x=q.x+1.897*n;
        float edge=.063+.103*n-.51*abs(x-1.897*n)-.104*sin(x*6.)-.19*wig(a,V(x*.82,n+.225));
        edge+=.031*wig(a,V(x*4.,.133*n))+.011*wig(a,V(x*13.,.216*n));
        float d=q.y-edge;
        C h=mix(ink(0x213465),ink(0xa596c0),.87-.28*n);
        h=mix(h,ink(0xefe9fd),sm(.095,.0,d+wig(a,V(x*3.+q.y*2.5,q.y))*.085)*.75);
        col=mix(col,h,sm(-.003,.003,d));
    }
    for(int j=0;j<3;j++){
        float d=float(j);float pitch=.077+.038*d;
        float xx=q.x/pitch+d*5.3;float i=floor(xx+.5);
        float n=hash(i+51.4*d+136.78);
        float h=(.2+.148*d)*(.5+.59*n+.73*abs(q.x));
        float bottom=.356+.059*d-.21*abs(q.x)+.034*n;
        float dx=abs(xx-i)*pitch;
        float off=(q.y-bottom+h)/h;
        float tree=off*.21*h-dx+.012*wig(a,V(q.x*6.,q.y*17.))-.008*fract(off*9.56);
        col=mix(col,mix(ink(0x1e3158),ink(0x746ca4),.81-.39*d),sm(-.004,.002,tree)*sm(-.07,.13,off));
        col+=ink(0xb7bcff)*.19*sm(.0,.007,tree)*sm(.031,.006,tree)*sm(.0,.14,off);
    }
    float ground=scurve(q.x)+.015*wig(a,q*1.8);
    if(q.y>ground-.02){
        C snow=mix(ink(0xe0ebff),ink(0x4a6aa6),sm(ground-.047,ground+.285,q.y));
        snow+=.11*wig(a,q*4.6)+.069*(nt(a,q*.53).b-.5);
        V road=q-V(.101,.492);
        float path=road.x-.122*sin(road.y*14.);
        snow=mix(snow,ink(0xfbc274),lit*glow(road*V(1.09,1.42),.237)*.83);
        snow+=ink(0xed751c)*lit*bell(path/(.039+max(0.f,road.y)*.65))*sm(.36,.01,road.y)*.22;
        float stepId=floor((road.y-.032)/.036);
        float fy=.053+stepId*.036;
        V stepPos=V(road.x-.122*sin(fy*14.)-.023*cos(PI*stepId),road.y-fy);
        if(stepId>=0.)snow=mix(snow,ink(0x676280),.68*aa(length(stepPos*V(1.1,.75))-.008,px));
        col=mix(col,snow,aa(ground-q.y,px));
    }
    col=pine(col,q-V(.442,.459),.951,32.,.81,px,a);
    col=pine(col,q-V(-.324,.481),.781,8.,.93,px,a);
    col=pine(col,q-V(-.517,.51),1.12,2.,.57,px,a);
    V house=q-V(-.048,.459);
    col=chalet(col,house,a,t,px,lit);
    col=pine(col,q-V(-.294,.541),.412,11.,.76,px,a);
    col=pine(col,q-V(.399,.613),.66,7.,.86,px,a);
    col+=ink(0xff7027)*.24*lit*hot(house-V(-.078,-.137),.21);
    float hill=.719-.363*sq(q.x)+sin(q.x*5.+.3)*.035+.043*wig(a,q*1.8);
    if(q.y>hill-.01){
        float d=q.y-hill;
        C snowy=mix(ink(0xc7d9ff),ink(0x364b91),sm(0.,.225,d));
        snowy+=.092*wig(a,q*6.)+.09*(nt(a,q).b-.5);
        col=mix(col,snowy,aa(-d,px));
    }
    float v=sm(2.4,6.7,t);
    col=pine(col,q-V(-.628-.161*v,.766),1.423,69.,.44,px,a);
    col=pine(col,q-V(.482+.305*v,.827),1.248,56.,.61,px,a);
    return col;
}

float crystal(V p,float w){
    float arg=atan2(p.y,p.x);
    V u=rr(p,-round(arg*6./TAU)*TAU/6.);
    u.y=abs(u.y);
    float d=taper(u,V(0),V(.992,0),.047,.012);
    d=min(d,seg(u,V(.274,0),V(.422,.211))-.031);
    d=min(d,seg(u,V(.54,0),V(.815,.286))-.042);
    d=min(d,seg(u,V(.727,0),V(.865,.137))-.023);
    d=min(d,seg(u,V(.168,0),V(.265,.156))-.009);
    d=min(d,seg(u,V(.153,0),V(.09,.196))-.024);
    d=min(d,abs(length(u-V(.719,.18))-.043)-.016);
    return aa(d,w);
}
C snow(V q,Art a,float t,float px){
    C col=0.;
    float f=t-.435*sq(clamp(t-15.f,0.f,3.f))/3.;
    for(int i=0;i<6;i++){
        float z=float(i);
        float s=mix(13.,2.2,z/5.);
        float sp=(.058+.023*z)*SC_snowfall;
        V v=rr(q,-.05*f*(.48+.136*z));
        v.y-=f*sp;
        v.x+=.044*sin(v.y*5.4+t*.6+z)-.019*f*SC_drift;
        V grid=v*s+V(23.38*z,2.836*z);
        V ij=floor(grid);
        V local=fract(grid)-.5;
        float random=h2(ij+4.);
        V d=(local-(h22(ij+V(4.3,79.))-.5)*.683)/s;
        d.x+=.08/s*cos(t*1.21+9.*random);
        float r=(.0022+.00059*z+.000165*z*z)*(.36+.94*random);
        float k=i<4?aa(length(d)-r,px):bokeh(d,r*(i==4?1.65:2.7))*.37;
        k*=.71+.29*cos(t*2.+TAU*random);
        col+=ink(0xfdfaff)*k*(.39+.54*random)*sm(.815,.477,q.y+.097*max(0.f,t-15.));
    }
    return col;
}
C parlor(V p,Art a,float t){
    C col=mix(ink(0x260d1e),ink(0x651821),sm(-.75,.52,p.y));
    col+=ink(0xb33521)*.31*bell((p.x+.45)*3.);
    col*=.89+.21*fb(a,V(p.x*2.,p.y*.61));
    for(int i=0;i<29;i++){
        float j=float(i);
        float f=hash(j*31.6);
        float g=hash(j*3.721+2.1);
        float x=.58-.235*f;if(i%2==0)x=-x;
        float y=-.92+1.28*g;
        if(j<7.){x=-.6+.201*j;y=-.94+.19*sin(4.*x+2.);}
        V d=p-V(x,y);
        float r=.014+.071*hash(9.69*j+6.13);
        C amber=mix(ink(0xff6424),ink(0xffe197),hash(23.76*j));
        col+=amber*(bokeh(d,r)*.65+.38*hot(d,r*1.8))*(.52+.26*hash(j*2.)+.167*cos(.6*t+j))*sm(.205,.421,abs(x));
    }
    if(p.y>.201){
        float depth=p.y-.21;
        V grain=V(p.x*.727,p.y*9.);
        float f=wig(a,grain);
        C mahogany=mix(ink(0x601720),ink(0x210e19),sm(.25,.865,p.y));
        mahogany+=C(.167,.067,.019)*f+C(.052,.024,.015)*wig(a,grain*V(3.,15.));
        mahogany+=C(.73,.275,.062)*(.064+.36*fb(a,grain))*bell((abs(p.x)-.397)*8.);
        mahogany+=C(.34,.31,.49)*glow((p-V(0,.43))*V(1.,1.5),.306);
        mahogany*=1.-.81*glow((p-V(0,.692))*V(1.,3.8),.359);
        col=mix(col,mahogany,sm(.203,.357,p.y));
    }
    // Long satin ribbon coming back into the foreground.
    float phase=6.9*p.x+.48;
    float line=.734+.082*cos(phase)-.052*p.x;
    float w=.028+.018*sin(phase);
    float s=(p.y-line)/w;
    col*=1.-.6*bell((p.y-line-.033)/(.056+w));
    C satin=mix(ink(0x680b20),SC_ribbon,.51+.46*cos(phase*1.34+1.21));
    satin+=C(.56,.11,.094)*pwr(cos(phase*2.5),8.)+.038*wig(a,p*9.);
    satin+=C(.51,.22,.11)*bell((abs(s)-.88)*19.);
    col=mix(col,satin,aa((abs(s)-1.)*w));
    return col;
}
C plinth(C col,V q,Art a,float px){
    float x=q.x;
    if(abs(x)>.834||q.y<.538||q.y>1.337)return col;
    float w=.745-.051*sm(.7,.851,q.y)+.067*sm(.996,1.054,q.y)+.037*sm(1.079,1.133,q.y);
    float u=asin(clamp(x/max(.1f,w),-.999f,.999f));
    float ys=.114*cos(u);
    float y=q.y-ys;
    float d=roundbox(V(x,y-.915),V(w,.23),.03);
    float ring=length(V(x/.744,(q.y-.701)/.119))-1.;
    C frost=mix(ink(0x7995cc),ink(0xe7ebff),sm(.815,.632,q.y));
    frost+=ink(0xe3864e)*.25*hot(V(x*1.1,y-.6),.206)+.114*wig(a,q*4.);
    col=mix(col,frost,aa(ring,px*2.)*sm(.6,.735,q.y));
    col=mix(col,ink(0xc18141),aa(abs(ring)-.045,px)*sm(.647,.704,q.y));
    float gloss=.99*bell((u+.76)*4.)+.87*bell((u-.873)*3.3);
    V g=V(u*.21,y*6.4);float wood=fb(a,g);
    float grain=.79+.12*fb(a,g*V(2.,8.))+.22*wood+.06*cos(y*261.+wood*16.);
    C walnut=mix(ink(0x2d1219),ink(0x803121),.12+.78*gloss+.19*cos(5.*u));
    walnut*=grain*(.72+.32*sm(.767,.899,y));
    walnut+=C(.27,.14,.064)*gloss*gloss;
    C gold=ink(0xfca755)*(.31+.68*gloss+.27*bell((u-.01)*3.)+.14*noise(q*38.));
    gold+=C(.68,.62,.36)*pwr(gloss,4.);
    float metal=min(min(abs(y-.711)-.022,abs(y-1.046)-.012),abs(y-1.111)-.008);
    float line=abs(fract((y-.713)*73.)-.5);
    walnut*=1.-.85*bell((y-.747)*89.)-.73*bell((y-1.021)*126.);
    walnut+=C(.65,.26,.09)*bell((y-1.068)*96.)*(.3+gloss);
    C sides=mix(walnut,gold,aa(metal,px));
    sides*=1.-.59*bell((y-.72)*213.);
    V pat=V((fract(u*4.3+.5)-.5)*.238,y-.898);
    float motif=min(abs(length(pat)-.052)-.0024,abs(length(pat)-.063)-.0013);
    sides=mix(sides,gold,.85*max(aa(motif,px),crystal(pat/.044,px/.044)));
    return mix(col,sides,aa(d,px));
}
C scene(V p,Art a,constant Frame& c,device const float4* buf){
    float t=max(0.f,c.time);
    float onset=sm(0.,3.8,t);
    float fly=sm(2.2,7.,t);
    float pull=sm(6.,11.79,t);
    float wide=sm(10.35,14.78,t);
    float r=2.826-.76*onset-.308*fly-.531*pull-.833*wide;
    V target=mix(V(-.084,.169),V(-.041,.123),onset);
    target=mix(target,V(-.009,.027),fly);
    target=mix(target,V(0,0),pull);
    V center=-target*r+V(0,.192*wide+.024*sm(13.24,13.58,t)-.006*sm(13.58,13.87,t));
    V point=(p-center)/r;
    float radius=length(point);
    float px=PX/r;
    C col=0.;
    float lit=sm(1.886,2.051,t)*(.976+.024*sin(4.2*t));
    if(radius>1.-px||point.y>.634)col=parlor(p+V(0,.062*(1.-wide)),a,t);
    if(radius<1.+px&&point.y<.814){
        float z=sqrt(max(.0001f,1.-sq(radius)));
        V q=point*(.966+.121*(1.-z)+.063*pow(1.-z,2.));
        float dof=.0215*sm(2.525,.517,t);
        C inside=0.;
        if(dof>.00042){
            float seed=h2(floor(p/PX)+float(c.sampleIndex)*15.)*TAU;
            for(int j=0;j<8;j++){
                float id=float(j)+.5;
                V offset=unit(2.4*id+seed)*sqrt(id/8.)*dof;
                inside+=.125*village(q+offset,a,t,px+dof*.32,lit);
            }
        }else inside=village(q,a,t,px,lit);
        inside+=snow(q,a,t,px);
        inside*=1.-.45*sm(.79,.999,radius);
        float fr=.012+.78*pow(1.-z,3.);
        C glass=mix(inside,mix(ink(0xa34847),ink(0xffdea2),sm(.4,-.7,point.y)),fr);
        float edge=1.-radius;
        float ang=atan2(point.y,point.x);
        glass+=C(.53,.81,1.)*bell((edge-.024)*188.)*(.46+.42*sin(ang*5.+1.6));
        glass+=C(1.,.69,.44)*bell((edge-.008)*318.)*(.43+.41*cos(ang*7.-.6));
        glass+=C(.98,.84,.79)*bell((edge-.066)*99.)*pwr(cos(ang*2.+2.063),8.)*.5;
        glass+=C(.99,.64,.42)*bell((edge-.07)*19.)*pwr(cos(ang*3.+.45),5.)*.36;
        // Reflected studio windows slide over the curved surface.
        V s=rr(point,-.69);
        float wx=mix(.5,-.708,sm(7.,11.12,t));
        float pos=s.x-.21*s.y*s.y-wx;
        float spec=sm(.098,.085,abs(pos))*sm(.41,.368,abs(s.y+.101));
        spec*=1.-.82*sm(.012,.006,abs(s.y+.074));
        spec*=1.-.91*sm(.009,.004,abs(pos+.021));
        spec*=sm(.991,.878,radius);
        glass+=C(.68,.79,.92)*(spec*.32+.146*glow((s-V(wx,-.16))*V(1.,.43),.18))*sm(7.,8.,t);
        glass+=glint(point-V(-.644,-.668),ink(0xfff8dc),.664)*sm(9.,13.,t);
        glass+=glint(point-V(.845,.401),ink(0xffcb81),.516)*sm(10.,14.,t);
        glass+=C(.45,.65,.9)*pwr(max(.0f,dot(C(point,z),normalize(C(.58,-.52,-.083)))),24.);
        glass+=C(1.,.63,.27)*(.137*hot(point-V(-.62,.43),.16)+.104*hot(point-V(.526,-.53),.167))*pull;
        col=mix(col,glass,aa(radius-1.,px));
    }
    col=plinth(col,point,a,px);
    if(t<3.1){
        V d=p-V(-.167+.141*sin(t*1.182),-.527+.424*t);
        float u=.14-.037*onset;
        V q=rr(d/u,.22+t*.34);q.x*=1.13-.13*sin(t*2.);
        float fade=sm(2.81,1.33,t);
        float snowflake=crystal(q,.018+.178*(1.-fade));
        col+=C(.67,.9,1.)*fade*(snowflake*.935+.153*glow(q,.89));
        col+=glint(d,ink(0xefedff),.31)*fade*(.42+.27*cos(t*4.1));
    }
    col*=1.-.113*dot2(p*V(1.,1.));
    float text=sm(14.86,15.55,t);
    if(text>0.){
        float m=letter(a,p,V(.022,-.568),fitText(.064,.816,L_card),L_card)*text+letter(a,p,V(0,-.439),fitText(.087,.842,L_window),L_window)*sm(15.14,15.78,t);
        col=mix(col,ink(0xffecd3),m);
    }
    return col;
}
