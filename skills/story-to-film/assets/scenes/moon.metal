// MOONLIGHT. The light stays in the positive-x half plane. Perspective changes through the orbit.
V uvmap(C n){
    return V(.5+atan2(n.x,n.z)/TAU,.5+asin(clamp(n.y,-1.f,1.f))/PI);
}
C luna(C col,V p,Art a,float r,float phi,float yaw,float strength,float focus){
    float len=length(p);
    V u=p/r;
    float z=sqrt(sat(1.-dot2(u)));
    C lamp=C(sin(phi),0.,-cos(phi));
    C n=C(u,z);
    float incidence=dot(n,lamp);
    float surface=aa(len-r,PX+focus);
    float edge=abs(len-r);
    C lunar=ink(0xffe3ad);
    float amount=sat(.47+.71*incidence)*strength;
    col+=lunar*amount*(.11*bell(edge/(r*.5))+.15*bell(edge/(r*.087)));
    if(surface>.0001){
        C local=n;
        local.xz=rr(local.xz,yaw);
        V map=uvmap(local);
        C packed=tex(a,V(1120.,16.)+map*V(2816.,1408.),clamp(log2((PX+focus)*410./r),.0f,5.f));
        C east=normalize(C(n.z,.0,-n.x)+.000001);
        C south=cross(n,east);
        C b=normalize(n-(packed.g-.5)*east*.97-(packed.b-.5)*south);
        float value=sat(.56*dot(lamp,b)+.44*incidence);
        float angle=sm(-.092,.06,incidence+.56*dot(lamp,b));
        float reflectance=(.36+.74*pwr(value,.4))*angle;
        float cool=sm(.9,.2,sin(phi*.5));
        C indirect=ink(0x334565)*(.63+.21*n.z)*(.47+.53*cool);
        C material=packed.r*(indirect*(1.-angle)+C(1.13,1.07,.96)*reflectance*1.115);
        material=mix(material,indirect*.9+lunar*reflectance,sm(.001,.04,focus));
        material+=lunar*.22*bell((len-r)/(.001+.007*r))*sm(-.1,.124,incidence);
        col=mix(col,material,surface*strength);
    }
    return col;
}
C universe(V p,Art a,float t){
    C base=mix(ink(0x020519),SC_sky,sm(-.61,.123,p.y));
    V s=rr(p+V(.024,t*.00053),.483);
    float density=fb(a,s*V(.77,1.376));
    float smoke=.64*density+.23*fn(a,s*3.9)+.13*fb(a,s*7.4);
    float k=s.y+.225+.056*wig(a,s*2.36);
    float air=(.66*bell(k*11.)+.41*bell(k*4.93));
    float clusters=stars(p*.977,166.,.05,t*.32)+stars(p*1.112,254.,.04,t*.56);
    C nebula=mix(ink(0x3e6695),SC_nebula,sat(smoke*1.39));
    base+=nebula*air*(.44*sm(.416,.744,smoke)+.24*smoke+.48*clusters);
    base+=C(.41,.61,.91)*sm(.45,.91,density)*.121;
    base+=SC_starlight*C(.74,.86,1.)*(.58*stars(p,86.,.041,t*.39)+.34*stars(p+.1,42.,.023,t*.6)+.12*clusters);
    return base;
}
float ridge01(float x,float j,Art a){
    float u=x+.943*j;
    float scale=.94+.24*sin(u*5.13+.3*j);
    float n=.149*wig(a,V(u*1.34,.279*j))+.053*wig(a,V(u*3.82,j*.56))+.013*wig(a,V(u*12.,j*.671));
    return .065+.023*j+(.088*sin(u*7.4)+n)*(.59+.73*abs(x))-(.473-.067*j)*scale*abs(x)+.032*sin(u*3.+.3*j);
}
C hills(C col,V q,Art a,float t,float mul){
    float x=q.x;
    for(int j=0;j<5;j++){
        float f=float(j);
        float height=ridge01(x,f,a);
        float d=q.y-height;
        if(d<-.016)continue;
        float detail=wig(a,V(x*5.3+(q.y)*3.9,q.y*2.3));
        float vein=fb(a,V(x*2.1+q.y*.778,q.y*.678)+float(j));
        float flank=sm(.39,.72,vein+detail*.35);
        float mist=sm(-.19,.21,q.y)*(.27+.53*sq(mul));
        C rock=mix(ink(0x132949),ink(0x03091a),f*.22);
        rock+=C(.16,.24,.31)*(flank*.54+detail*.135)*sm(.181,-.07,d);
        float snow=sm(.004,-.153,height)*sm(.24,.023,d+.12*detail)*sm(.35,.75,vein+.463*detail);
        rock+=C(.59,.66,.73)*snow;
        if(j<4)rock=mix(rock,ink(0x718cb1),mist*(.85-.17*f));
        float trees=(.002+.001*float(j))*sat(atan(.061*(x-.12))*5.+.6);
        float limit=height-trees*noise(V(x*751.,j*16.));
        col=mix(col,rock,sm(limit-.001,limit+.00056,q.y));
    }
    return col;
}
C reeds(C col,V p,Art a,float t,float focus){
    float f=1.-sm(1.897,3.896,t);
    if(f<=0.&&t<20.)return col;
    for(int j=0;j<20;j++){
        float num=float(j);
        float z=hash(num+9.71);
        float k=hash(num+13.81);
        float side=j<12?-1.:1.;
        float x0=side*(.463+.486*z);
        float height=.326+.702*k;
        V loc=V(x0,.59);
        float bend=.161*(z-.43)-.052*side+.033*sin(t*1.57+z*5.63);
        float u=(loc.y-p.y)/height;
        V head=loc+V(bend,-height);
        float x=p.x-(loc.x+bend*sq(u));
        float d=max(abs(x)-(.002+.003*k),max(-u,u-1.));
        float w=PX+focus*(.021+.025*z);
        V off=p-head;
        float stalk=taper(off,V(0),V(.25*bend,-.133*k),.0082,.007);
        float line=min(d,stalk);
        float leaf=seg(V(x,p.y)+V(-.072*sin(u*4.+k*3.),0.),V(.009,.54),V(-.13*side,.188-.082*k))-.005;
        line=min(line,leaf);
        float glowEdge=.33*aa(line-.002,w*.79)*sm(-.025,.003,off.x);
        C back=ink(0x030512)+C(.22,.17,.127)*glowEdge;
        float alp=mix(.997,.46,focus);
        col=mix(col,back,aa(line,w)*alp*(t<19.?f:.78)*sm(.052,.24,abs(p.x)));
    }
    return col;
}
C lake(V p,Art a,float t,float moonPhase,float rise){
    float focus=sm(1.78,.31,t);
    float pitch=.28*(1.-rise);
    V q=p+V(0,pitch);
    V center=V(.068,-.17);
    float r=.156;
    float level=.149;
    float d=max(0.f,q.y-level);
    float mag=sin(.5*moonPhase);
    bool reflection=q.y>=level;
    V sky=q;
    V water=V(0);
    if(reflection){
        float travel=.0026/(.049+d);
        V uv=V(q.x/(1.+d)*.73,travel*52.+t*.061);
        float a1=wig(a,uv),a2=wig(a,uv*V(2.37,6.)-.081*t);
        water=V(a1*.14+a2*.11,a1*.38+a2*.733);
        sky.y=level-d*1.18;
        sky+=SC_ripple*water*(.031+1.39*d);
        sky.x+=SC_ripple*.075*d*sin(q.y*141.+1.3*t);
    }
    C col=universe(sky,a,t);
    col=mix(col,ink(0x6895ba),sm(-.154,.13,sky.y)*.708);
    float sunset=sm(-.175,.127,sky.y);
    col+=C(.61,.32,.13)*pwr(sunset,3.)*.41;
    V rel=sky-center;
    col+=C(.3,.39,.45)*hot(rel,.311)*(.36+.47*mag);
    col=luna(col,rel,a,r,moonPhase,.0,1.,focus*.046);
    col=hills(col,sky,a,t,mag);
    if(reflection){
        col=mix(ink(0x03172a),col,.806-.38*d);
        float shine=bell((q.x-.068+water.x*.53)/(.071+.211*d));
        float shimmer=bell((d-.242+water.y*.213)*6.);
        float glitter=sm(.36,.77,fn(a,V(p.x*1.891,p.y*26.+t*.057)));
        col+=C(.96,.83,.626)*shine*(glitter*.82+.38*shimmer)*sm(.0,.048,d)*(.199+.82*mag);
        col+=C(.26,.44,.59)*pwr(glitter,5.1)*.188;
        col*=1.-.416*sm(.213,.59,d);
    }
    for(int i=0;i<15;i++){
        float f=float(i);float n=hash(28.+f);
        float x=mix(-.515,-.212,n);
        float y=.136-.016*hash(f*7.);
        V pt=q-V(x,y);
        col+=C(.94,.53,.168)*(.37+.51*hash(f+23.))*(glow(pt,.0026)+.24*hot(pt,.012));
        if(reflection){
            col+=C(.94,.53,.168)*.38*hot(V(pt.x+.021*water.x,(pt.y-.027)*.139),.0027)*pwr(sat(1.-abs(water.y)),2.);
        }
    }
    if(t<4.||t>=20.)col=reeds(col,p+V(0,.12*(1.-rise)),a,t,t<20.?1.-focus:.63);
    col*=1.-.29*dot2(p);
    return col;
}
C earth(C col,V q,Art a,float r,float t){
    float d=length(q);
    col+=C(.12,.47,1.)*bell((d-r)*41.)*.49;
    col+=C(.04,.21,.79)*hot(q,.171)*.38;
    if(d>r+PX)return col;
    V p=q/r;
    C n=C(p,sqrt(sat(1.-dot2(p))));
    C lc=n;
    lc.xz=rr(lc.xz,t*.048-1.94);
    V uv=uvmap(lc);
    float f=fb(a,uv*V(1.74,.88))+.187*wig(a,uv*5.766);
    float coast=sm(.563,.589,f);
    C ground=mix(ink(0x0c5dc9),mix(ink(0x447f62),ink(0xbb975e),sm(.6,.87,f)),coast);
    float cloud=fb(a,uv*V(4.94,4.13)+V(.51,.103*t*.06))+.234*wig(a,uv*19.);
    ground=mix(ground,ink(0xfaffff),sm(.61,.806,cloud));
    ground=mix(ground,ink(0xf0f9f5),sm(.89,.978,abs(n.y)+.082*(cloud-.43)));
    float k=sm(-.147,.331,n.x);
    C body=ground*(.115+.89*k);
    body+=C(1.,.64,.171)*pwr(fb(a,uv*49.),4.)*coast*(1.-k)*.74;
    body+=C(.38,.66,.99)*pwr(1.-n.z,2.9)*(.29+.96*k);
    return mix(col,body,aa(d-r));
}
float phase1(float t){return mix(.827,PI*.5,sm(14.63,16.1,t))+.977*sm(17.046,18.318,t)+(.5*PI-.977)*sm(18.58,19.99,t);}
C scene(V p,Art a,constant Frame& c,device const float4* buf){
    float t=max(0.f,c.time),tc=c.nominal;
    if(tc<4.)return lake(p,a,t,.827,sm(1.33,3.87,t));
    if(tc>=20.)return lake(p,a,t,PI,1.);
    C sky=universe(p,a,t)*.55;
    if(tc<9.){
        float zoom=sm(3.994,7.61,t);
        float near=sm(6.85,8.97,t);
        V center=mix(V(.068,-.17),V(-.074,.11),zoom);
        float r=mix(.156,.635,zoom);
        V d=p-center;
        C col=luna(sky,d,a,r,.827+.738*sm(4.62,8.56,t),-.28*sm(4.,8.51,t),1.,.0);
        col+=C(.31,.167,.062)*glow((p-V(.984,-.167))*V(.43,.61),.264)*zoom;
        if(t<4.46)col=mix(lake(p,a,t,.827,1.),col,sm(4.,4.46,t));
        return col;
    }
    float back=sm(9.,9.824,t);
    float follow=sm(13.763,14.83,t);
    float level=1.-follow;
    float mx=.121-.99*sm(9.55,13.926,t);
    float radius=.325;
    V pos=V(0,-.007);
    V moon=pos+unit(mx)*radius;
    float zoom=1.+7.6986*sq(1.-back);
    V axis=mix(moon-V(-.074,.11)/zoom,pos,back);
    V global=p/zoom+axis;
    C col=sky;
    float stage=sm(9.035,9.9,t)*level;
    float r=length(global-pos);
    float dash=sm(.1,.236,fract((atan2(global.y-pos.y,global.x-pos.x)+PI)*45./TAU));
    col+=C(.53,.72,.93)*aa(abs(r-radius)-.000847,PX/zoom)*stage*(.34+.48*dash);
    for(int j=0;j<24;j++){
        V anchor=pos+radius*unit(float(j)*TAU/24.);
        float hit=sm(.054,.007,length(anchor-moon));
        col+=C(.74,.86,1.)*aa(length(global-anchor)-.0036,PX/zoom)*stage;
        col+=C(1.,.81,.44)*hot(global-anchor,.021)*hit*stage;
    }
    for(int j=0;j<5;j++){
        float y=.11*float(j-2);
        float x=global.x;
        float z=.447+.151*fract((x-.014)*6.6225+t*1.051);
        float arrow=seg(V(z,abs(global.y-y)),V(.476,0),V(.502,.0128))-.00221;
        float lane=(aa(abs(global.y-y)-.00114)*.73+aa(arrow)*1.32);
        col+=C(1.,.828,.406)*lane*stage*sm(.208,.37,x)*sm(.888,.749,x);
        col+=C(1.,.72,.26)*.11*bell((x-.93)*5.)*stage;
    }
    col=mix(col,earth(col,(global-pos)*zoom,a,.113*zoom,t),level);
    V c2=mix((moon-axis)*zoom,V(0,-.024),follow);
    float cr=mix(.073*zoom,.302,follow);
    V center=c2;
    float finalpull=sm(19.1,20.,t);
    if(t>=19.1){
        center=mix(center,V(.068,-.17),finalpull);
        cr=mix(cr,.156,finalpull);
    }
    col=luna(col,p-center,a,cr,mix(PI*.5,phase1(t),follow),-.282*(1.-follow),1.,0.);
    float text=letter(a,p,V(.644,-.286),.033,L_sun);
    col=mix(col,ink(0xffdb8e),text*stage);
    float marks=letter(a,p,V(-.626,-.415),.026,L_scale)*.75;
    marks+=letter(a,p,V(0,.154),.031,L_earth);
    marks+=letter(a,p,moon+V(-.132,-.024),.031,L_moon);
    col=mix(col,ink(0xe9f3ff),marks*stage*sm(9.74,10.13,t));
    float label=sm(14.27,14.86,t)*sm(19.37,19.067,t);
    col=mix(col,ink(0xffe4ab),label*letter(a,p,V(.672,-.409),.033,L_time));
    float4 stamp=t<16.086?L_ph1:(t<17.06?L_ph2:L_ph3);
    label*=sm(.0,.18,abs(t-16.08))*sm(.0,.18,abs(t-17.058));
    if(phase1(t)<3.022)col=mix(col,ink(0xfff6db),letter(a,p,V(-.592,.017),.052,stamp)*label);
    if(t>=19.1)col=mix(col,lake(p,a,t,PI,1.),finalpull);
    return col;
}
