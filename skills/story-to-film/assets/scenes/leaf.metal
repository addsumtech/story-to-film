// A LETTER FROM THE MAPLE. One paper die, an indented spine and a rotating book cover.
C stock(C color,V p,Art a,float scale){
    V uv=p*scale;
    float threadlet=tex(a,V(2192.5,8.5)+fract(uv)*1023.,clamp(log2(PX*scale*1024.),0.f,3.f)).r;
    float marks=wig(a,uv*2.7)*.144+(nt(a,uv*.94).b-.5)*.25+.177*(threadlet-.5);
    return color*(.982+marks)+.264*marks;
}
C cut9(C col,C paper,float d,float shadow,float px){
    if(d>.22)return col;
    col=mix(col,ink(0x05261d),.33*aa(shadow,px+.018)*sm(.16,0.,d));
    col=mix(col,ink(0x132a1b),.213*aa(d-.004,.009));
    col=mix(col,paper,aa(d,px));
    col+=C(.616,.592,.39)*.29*bell((d+.0006)/(.00079+.19*px));
    return col;
}
C petals(V p,Art a,float lod){
    if(max(abs(p.x),abs(p.y))>1.157)return C(0);
    return tex(a,V(1616.,520.)+438.*p,lod);
}
C maple(C col,V dist,float size,float angle,float lean,Art a,float height,float px,float age){
    V q=rr(dist,-angle)/size;
    float ca=cos(lean);
    if(abs(ca)<.025)ca=ca<0.?-.025:.025;
    q.x/=ca;
    q.y-=.091*sq(q.x)+.044*abs(q.x)*sin(lean)+.026*sq(q.y)*sin(lean);
    float lod=clamp(log2(412.*px/size)-.111,.0f,3.21f);
    C card=petals(q,a,lod);
    V sh=V(.057,.084)*height;
    V st=rr(dist-sh,-angle)/size;
    st.x/=ca;
    if(height<1.147){
        C shadow=petals(st,a,clamp(lod+1.4*height,0.f,4.f));
        col=mix(col,ink(0x18251b),shadow.r*.443*(1.-.6*height));
    }
    if(card.r<.001)return col;
    float crease=sm(.02,-.016,q.x);
    C leaf=mix(SC_leaf,SC_tip,.33+.33*crease-.34*q.y);
    leaf=mix(leaf,ink(0x941e0e),.36*sm(.02,.53,q.y)+.14*sm(.36,1.,abs(q.x)));
    if(ca<0.)leaf=mix(SC_reverse,ink(0xffcf90),crease*.318-.19*q.y);
    leaf=mix(leaf,ink(0xffba64),card.g*.76);
    leaf+=C(.94,.468,.194)*.654*bell((card.b-.537)*37.);
    leaf=stock(leaf,q+V(.446,.73),a,.41);
    leaf*=1.-.22*abs(sin(lean));
    return mix(col,leaf,card.r);
}
float treetop(V v,float seed,Art a,bool pine){
    float r=length(v);
    if(r>1.94)return r-.78;
    float angle=atan2(v.y,v.x);
    float shape=length(v*V(1.,.756))-.652-.031*sin(angle*8.+.38*seed)-.026*sin(angle*17.+seed);
    if(pine){
        shape=tri(v,V(.0,-1.031),V(-.486,-.136),V(.476,-.103));
        shape=min(shape,tri(v,V(-.024,-.728),V(-.586,.304),V(.562,.326)));
        shape=min(shape,tri(v,V(.036,-.325),V(-.652,.692),V(.679,.725)));
    }
    return shape+.031*wig(a,v*2.+seed);
}
C tree9(C col,V p,Art a,float size,float k,float z,float yscale,float px){
    if(p.y>.016||p.y< -2.68*size||abs(p.x)>1.04*size||yscale<.029)return col;
    V v=p/size;
    v.y/=yscale;
    V loc=v+V(0,1.286);
    float w=px/size;
    bool pine=hash(k*.79+.826)>.39;
    float d=treetop(loc,k,a,pine);
    float stem=seg(v,V(0),V(.0,-1.728))-.067;
    C base=mix(ink(0x072f29),ink(0x708660),sat(z*.75+.27*hash(k*15.371)));
    C lit=stock(base*1.272,loc+V(1.7,k*.013),a,.193);
    lit*=.77+.23*sm(.006,-.006,loc.x);
    lit=mix(lit,ink(0xc4bb79),.35*bell(loc.x*136.));
    C trunk=mix(ink(0x213622),ink(0x60582e),sm(.03,.011,v.x));
    col=mix(col,trunk,aa(stem,w));
    col=mix(col,ink(0x0a2318),aa(d-.043,w+.01));
    col=mix(col,lit,aa(d,w));
    col+=C(.66,.76,.472)*.587*aa(abs(d+.015)-.007,w)*sm(.41,-.22,loc.x);
    if(d<0.){
        float limb=abs(v.x)-.012;
        V off=V(abs(v.x),v.y);
        for(int j=0;j<3;j++){
            float id=float(j);
            limb=min(limb,seg(off,V(.003,-.682-.305*id),V(.371-.051*id,-.968-.304*id))-.009);
        }
        col=mix(col,ink(0xc2c994),aa(limb,w)*.728);
    }
    return col;
}
float hill9(V q,int j,Art a){
    float f=float(j);
    float h=.26+.12*sin(q.x*4.12-1.92*f)+.079*cos(q.x*2.37+.927*f)+.12*f;
    h+=.033*wig(a,V(q.x*1.28,f))-.094*abs(q.x);
    return h;
}
C branch9(C col,V p,Art a,float t,float scroll,float px){
    V v=p+V(.54+scroll,.0);
    float x=v.x,stretch=sat(x/.476);
    float release=sm(.971,1.191,t);
    float point=.03*sin(4.12*(t-.89)*3.48)*exp(-2.16*max(0.f,t-1.056))*release;
    v.y+=stretch*stretch*(.114*release+point);
    float trunk=taper(v,V(-.084,.83),V(.0,-.64),.14,.068);
    float d=taper(v,V(-.013,.061),V(.213,-.214),.064,.028);
    d=min(d,taper(v,V(.2,-.207),V(.47,-.248),.032,.006));
    d=min(d,taper(v,V(.207,-.21),V(.264,-.479),.023,.0031));
    d=min(d,taper(v,V(.417,-.239),V(.476,-.204),.008,.0038));
    d=min(d,taper(v,V(.358,-.231),V(.46,-.389),.012,.0029));
    d=min(d,taper(v,V(.421,-.33),V(.548,-.383),.006,.0018));
    d=min(d,taper(v,V(-.025,-.157),V(.104,-.376),.039,.009));
    d=min(d,taper(v,V(.092,-.351),V(.032,-.464),.011,.002));
    d=min(d,taper(v,V(-.028,-.071),V(-.312,-.263),.046,.009));
    d=min(d,trunk);
    d+=.008*wig(a,v*1.97);
    C leaf=stock(ink(0x0b382e),v,a,1.56);
    leaf+=C(.164,.163,.084)*bell((d+.005)*337.);
    col=cut9(col,leaf,d,d-.013,px);
    if(trunk<.0){
        float sc=sin(55.*x+3.*wig(a,v*V(.562,.396)));
        col+=C(.137,.21,.117)*bell(sc*8.);
    }
    return col;
}
C grove9(V p,Art a,float t){
    float z=sm(3.597,8.47,t);
    float scroll=z*1.233;
    float down=sm(1.05,4.23,t)*.151;
    V cam=p+V(-.008,down);
    C cream=ink(0xf4e9c9);
    C col=stock(cream,p,a,1.);
    V sun=cam-V(.208-.12*scroll,-.126);
    col=mix(col,stock(ink(0xfffae3),sun,a,.87),aa(length(sun)-.226));
    col+=C(.078,.06,.024)*glow(sun,.366);
    for(int i=0;i<4;i++){
        V q=cam+V(scroll*(.039+.14*i),.267+.016*i);
        float d=hill9(q,i,a)-q.y;
        float dr=hill9(q-V(.023,.024),i,a)-q.y+.025;
        C base=mix(ink(0xbfc89e),ink(0x446948),float(i)*.286);
        col=cut9(col,stock(base,q,a,1.05),d,dr,PX);
        if(i>0){
            float step=.131+.048*i;
            float index=round(q.x/step);
            float x=index*step-.031;
            float seed=hash(index+562.*i);
            float level=hill9(V(x,q.y),i,a)+.028;
            col=tree9(col,q-V(x,level),a,.036+(.026+.036*i)*seed,index+193.*i,1.-i*.214,1.,PX);
        }
    }
    for(int j=0;j<4;j++){
        float u=float(j);
        float x0=.751+u*.413-scroll*(.776+.173*u);
        V v=cam-V(x0,.573);
        float k=hash(u+2.3);
        col=tree9(col,v,a,.386+.235*k,14.+k,.23,1.,PX);
    }
    col=branch9(col,cam,a,t,scroll*.941,PX);
    for(int j=0;j<3;j++){
        float f=float(j);
        float x=cam.x+scroll*(.66+.135*f);
        float v=.49+.064*sin(4.3*x+.99*f)-.256*sq(x)-.076*f+.056*wig(a,V(x*1.707,f*2.371));
        float d=v-cam.y;
        C forest=mix(ink(0x234832),ink(0x092f29),f*.466);
        col=cut9(col,stock(forest,cam+V(scroll*.66,0),a,1.33),d,d-.017,PX);
    }
    float release=sm(1.02,4.27,t);
    float x=-.064+.07*sin(2.83*t)*release-.163*z+.311*sin(2.69*(t-4.))*sin(z*PI);
    float y=-.032+.113*release+.076*sin(1.97*t)*release+.13*sm(6.3,8.,t);
    float angle=PI+.633*release+SC_flutter*(.109*sin(3.*t)-.546*sin(2.7*t)*release);
    float flip=TAU*sm(1.021,3.81,t)+.486*sm(4.04,6.22,t)-1.093*sm(6.23,7.95,t);
    float leafSize=.175-.043*z;
    V stem=rr(V(-.057*cos(flip),1.04),angle)*leafSize;
    V anchored=V(-.064,-.206)-stem;
    V position=mix(anchored,V(x,y),sm(1.02,1.675,t));
    col=maple(col,p-position,leafSize,angle,flip,a,1.48,PX,0.);
    // Three approaching trunks pass at different rates, the near one brushes the leaf.
    for(int j=0;j<4;j++){
        float f=float(j);
        float width=.061+.02*hash(f+234.);
        V v=p-V(.794+f*.763-scroll*1.692,-.136+down);
        v.x+=.071*v.y+.028*sin(v.y*3.13+f);
        float d=abs(v.x)-width-.082*sq(v.y)-.006*wig(a,v*1.368);
        d=min(d,taper(v,V(0,-.04),V(-.31,-.409),.055,.009));
        d=min(d,taper(v,V(.04,.241),V(.253,-.125),.041,.009));
        C dark=stock(ink(0x092620),v,a,1.31);
        dark+=C(.139,.172,.084)*bell((d+.009)*213.)*sm(.0,-.066,v.x);
        dark+=C(.099,.132,.07)*bell(9.*sin(137.*v.x+4.55*v.y+2.*wig(a,v*2.118)));
        col=cut9(col,dark,d,d-.018,.003);
    }
    // Golden paper particles catch the raking light.
    for(int i=0;i<27;i++){
        float j=float(i);
        V dot=V(fract(hash(j*.871+.113)+.018*t-.094*z)*1.82-.91,fract(hash(j*15.12)+t*.026)-.5);
        col+=C(.88,.652,.163)*glow(p-dot,.0039)*(.61+.34*sin(t+j));
    }
    return col;
}


float stream9(float y,float blend){
    return (1.-blend)*(.137*sin(y*9.16-.132)+.045*sin(y*17.44+.5));
}
C river9(V q,Art a,float t,float blend,float px){
    float x=q.x,y=q.y;
    float s=stream9(y,blend);
    float w=.161-.119*blend+.021*(1.-blend)*sin(y*11.);
    C color=ink(0x0d3c37);
    for(int j=0;j<5;j++){
        float i=float(j);
        float d=abs(x-s)-w-.117*(4.-i)*(1.12-.6*blend);
        float cuts=.041*wig(a,V(y*1.798,i*.45))+.022*cos(y*13.4+2.1*i)+.003*wig(a,q*13.);
        d+=cuts*(1.-.91*blend);
        C base=mix(ink(0x1b523e),ink(0x93a66e),sat(.449+.35*i-.2*blend));
        if(j==4)base=ink(0x84afad);
        if(j==3)base=ink(0xe2d6ab);
        C page=stock(base,q+V(i*.106,.316*i),a,1.74);
        float shadow=d-.016*sign(x-s)-.006;
        color=cut9(color,page,d,shadow,px);
    }
    float b=abs(x-s)-.645*w+.013*wig(a,q*2.7)*(1.-blend);
    color=cut9(color,stock(ink(0x206276),q,a,1.35),b,b-.011,px);
    float shine=abs(x-s-.041*w*sin(y*37.129+t*.3));
    float stria=abs(fract((x-s)/w*3.4+.113*cos(y*48.))-.5);
    float ridges=aa(stria-.044,px*3.4/w)*aa(shine-.823*w,px);
    color+=C(.336,.476,.421)*ridges*sm(.16,.74,fb(a,V((x-s)*4.1,y*2.39-.167*t)));
    color+=C(.33,.307,.159)*aa(abs(b-.017)-.0013,px);
    color*=1.-.571*blend*exp(-abs(x)*47.);
    return color;
}
C book09(V p,Art a,float t){
    float reveal=sm(11.92,15.61,t);
    float flatten=sm(15.97,16.977,t);
    float close=sm(16.31,18.653,t);
    float hinge=close*PI;
    float flip=cos(hinge);
    float w=.672;
    float halfY=.551;
    float beta=mix(1.398,.527,reveal)+.273*close;
    float sy=sin(beta),cy=cos(beta);
    float travel=sm(8.,12.36,t);
    float edge=sm(12.31,15.675,t);
    V origin=mix(V(0.),V(0,.086),reveal)+V(-.29,-.026)*close+V(.0,.116)*sin(hinge);
    float scale=mix(1.835,.941,reveal)*(.921+.079*sm(8.,11.68,t))*(1.-.081*close-.303*pwr(sin(hinge),.91));
    float px=PX/scale;
    V q=rr((p-origin)/scale,.162*close);
    q.y+=.02*sin(PI*reveal);
    float pad=.318*(1.-reveal)*(1.-travel);
    V uv=V(q.x,q.y/sy);
    float bookX=uv.x;
    float bookY=uv.y;
    // Deckle on the two long edges remains fixed in paper space.
    C background=stock(ink(0xd6cdb0),p+V(.824,.0),a,.81);
    V sun=rr(p,.431);
    float cast=sm(.04,.411,abs(sun.y-.05))*(.799+.201*wig(a,sun*.832));
    background*=1.-.151*cast;
    float widthL=w*max(.0f,flip);
    float span=w+widthL;
    float anchor=(w-widthL)*.5;
    V anchorUV=V(uv.x-anchor,uv.y);
    float groundShadow=roundbox(anchorUV-V(.064,.105),V(span*.491,halfY+.006),.041);
    C col=mix(background,ink(0x1e271a),.388*aa(groundShadow,.194));
    if(flip<=0.&&q.x<.0)col=mix(col,background,sm(.0,-.124,q.x));
    // The long edge of the text block is projected towards the viewer.
    float pageBound=roundbox(anchorUV,V(.5*span+.004,halfY+.014),.013);
    float yfront=bookY-halfY;
    float stack=.101-.059*close;
    float cover=roundbox(V(bookX-anchor,yfront+halfY-stack),V(.5*span+.021,halfY+.034),.023);
    col=mix(col,stock(SC_cover,uv,a,.88),aa(cover,px));
    float block=roundbox(V(bookX-anchor,yfront+halfY-stack*.53),V(.5*span+.005,halfY+.013),.011);
    C deck=mix(ink(0x886131),ink(0xf3e5ba),.27+.38*hash(floor((bookY+.176)*356.))+.261*sin(319.*bookY));
    col=mix(col,deck,aa(block,px));
    C stockPage=stock(ink(0xfff0cb),uv,a,.93);
    col=mix(col,stockPage,aa(pageBound,px));
    float side=bookX<0.?-1.:1.;
    float u=flip>.0&&side<0.?bookX/max(.001f,flip):bookX;
    float yP=bookY+(flip>.0&&side<0.?abs(u)*sin(hinge)*cy/sy:.0);
    V plane=V(u,yP);
    float fields=roundbox(plane,V(w-.042,halfY-.043),.014);
    float outline=abs(fields-.019)-.00133;
    C channel=river9(plane,a,t,edge,px);
    float crease=bell(plane.x*39.);
    channel*=1.-.347*edge*crease;
    float paperMargin=aa(plane.x<0.?max(fields,-flip):fields,px);
    col=mix(col,channel,paperMargin);
    col=mix(col,ink(0xa3905d),aa(outline,px)*aa(pageBound,px));
    // The two banks are populated by folded upright cut-outs. Bases and shadows stay on the page.
    float pop=sm(12.066,14.016,t)*(1.-flatten);
    if(pop>.01){
        for(int i=0;i<24;i++){
            float j=float(i);
            float sign=i%2==0?1.:-1.;
            float gy=-.433+.276*floor(j/6.)+.059*hash(j*5.+.48);
            float gx=(.098+.204*floor(float(i%6)*.5)+.082*hash(j+7.93))*sign;
            float size=(.117-.013*floor(j/6.)+.076*hash(j*3.65+.81))*(.63+.37*abs(gx));
            float x=gx*mix(1.,flip,float(gx<0.));
            float y=gy*sy+gx*sin(hinge)*cy*float(gx<0.);
            V spot=q-V(x,y);
            V shift=V(.088,.062)*size*7.;
            float shadow=seg(spot,V(0),shift*pop)-.28*size;
            col=mix(col,ink(0x09261a),pop*.37*aa(shadow,.076));
            float projected=.134+.866*pop;
            V card=spot;
            card.x-=spot.y/projected*(1.-pop)*.41*sign;
            col=mix(col,tree9(col,card,a,size,j*11.+1.43,.74-.17*floor(j/6.),projected,px),sm(.0,.236,pop));
            if(pop>.01){
                float line=seg(spot,V(-.024,0),V(.024,0))-.0021;
                col+=ink(0xf1d891)*.31*aa(line,px);
            }
        }
    }
    // Two folded blue edges overlap the leaf as it lands.
    float fall=sm(8.,9.376,t);
    float yLeaf=mix(-.119,.145,travel)+.361*sm(13.13,15.741,t);
    float xLeaf=stream9(yLeaf,edge)+.184*sm(13.582,15.842,t);
    V maplePt=V(xLeaf,yLeaf*sy-.034*(1.-fall));
    float dir=PI-.117*(1.-reveal)+.26*SC_flutter*(1.-reveal)*sin(t*2.19);
    V leaf=V(q.x-maplePt.x,(q.y-maplePt.y)/max(.489f,sy));
    float radius=.107-.038*fall+.116*reveal;
    col=maple(col,leaf,radius,dir,mix(-.376,.0,fall)+.075*sin(2.*t)*(1.-reveal),a,(1.-fall)*.967+.044,px,0.);
    if(t<12.6){
        float fl=abs(plane.x-stream9(plane.y,edge))-.136+.014*wig(a,plane*2.378);
        float skim=bell((fl+.027)*277.)*sm(12.59,11.93,t);
        col+=C(.74,.72,.543)*skim;
        V front=plane-V(xLeaf,yLeaf);
        float wave=length(front*V(.86,1.))-.045-.169*sm(9.089,10.06,t);
        col+=C(.47,.63,.617)*aa(abs(wave)-.0017,px)*bell((t-9.524)*3.58);
    }
    // Rigid book board with the hinge on the spine. The inner flyleaf is visible until 90 degrees.
    if(t>=16.24){
        float bound=max(.0004f,abs(flip));
        float mu=q.x/bound*(flip>0.?-1.:1.);
        float y0=(q.y+mu*sin(hinge)*cy+.031*close)/sy;
        V face=V(mu-w*.5,y0);
        float panel=roundbox(face,V(.5*w+.016,halfY+.022),.018);
        float wgt=px/bound;
        C page=stock(ink(0xefe1b7),face,a,.93);
        float outside=abs(roundbox(face,V(w*.5-.036,halfY-.041),.009))-.0036;
        float border=abs(roundbox(face,V(w*.5-.055,halfY-.061),.006))-.00117;
        float rules=min(outside,border);
        C foil=mix(ink(0xb58442),ink(0xffeba6),.63+.34*cos(7.1*y0+5.1*mu-t*.29));
        C coverArt=stock(SC_cover,face,a,1.153);
        coverArt+=C(.057,.133,.089)*glow(face,.36);
        coverArt*=.86+.14*sm(0.,.063,mu);
        coverArt+=C(.154,.169,.086)*bell((mu-.034)*223.);
        coverArt=mix(coverArt,foil,aa(rules,wgt));
        C die=petals(face*V(6.23,5.68),a,1.247);
        coverArt=mix(coverArt,foil,(.83*die.g+.92*bell((die.b-.54)*21.))*die.r);
        float medallion=abs(length(face*V(1.,.827))-.208)-.0018;
        coverArt=mix(coverArt,foil,aa(medallion,wgt));
        float rays=abs(fract(atan2(face.y*.827,face.x)*48./TAU)-.5);
        coverArt=mix(coverArt,foil,.63*aa(max(medallion-.014,rays*.034-.00073),wgt));
        C finalCover=flip>0.?page:coverArt;
        if(flip>0.){
            finalCover=mix(finalCover,channel,.69*aa(fields,wgt)*sm(16.948,16.44,t));
        }
        col=mix(col,ink(0x071e1b),aa(panel-.009,wgt)*sm(.004,.043,bound));
        col=mix(col,finalCover,aa(panel,wgt)*sm(.004,.043,bound));
        // Flexible rounding at the sewn spine.
        float edge=box(V(q.x+.006,q.y/sy),V(.018,halfY+.021));
        col=mix(col,ink(0x0a372c)+C(.09,.116,.054)*bell(q.x*111.),aa(edge,px)*sm(16.875,17.713,t));
    }
    return col;
}
C scene(V p,Art a,constant Frame& c,device const float4* buf){
    float t=max(.0f,c.time);
    C col=c.nominal<8.?grove9(p,a,t):book09(p,a,t);
    col*=1.-.114*dot2(p);
    col+=C(.136,.116,.063)*glow((p+V(.634,.481))*V(.86,1.),.641);
    return col;
}
