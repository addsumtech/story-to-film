// RED SAND HARBOR. The two port spires share a vanishing point.
C heavens(V p,Art a,float t,float pan) {
    float h=sm(-.56,.102,p.y);
    C sky=mix(ink(0x050f22),ink(0x477194),sm(-.56,-.015,p.y));
    sky=mix(sky,ink(0xffb880),pwr(h,5.));
    float st=stars(p+V(pan,0),68.,.024,t*.3)+stars(p+.9,159.,.034,t*.1)*.45;
    sky+=st*sm(.0,-.39,p.y)*ink(0xfffae4);
    V o=p-V(.314-pan,-.305);float R=SC_planet_radius;
    V b=o/R;float rad=length(b);V ring=rr(b,SC_ring_tilt);
    float rlen=length(ring*V(1.,6.9));
    float rings=sm(1.13,1.15,rlen)*sm(1.94,1.93,rlen)*(.06+.09*nv(rlen*150.)+.09*nv(rlen*9.))
        +.25*bell((rlen-1.72)*120.)+.41*bell((rlen-1.24)*225.);
    rings*=1.-.97*sm(.013,.009,abs(rlen-1.51));
    if(ring.y<0.)sky+=rings*ink(0x8ddcff);
    if(rad<=1.){
        C n=C(b,sqrt(max(0.f,1.-rad*rad)));
        float light=dot(n,normalize(C(-.93,.13,-.28)));
        V gas=V(atan2(b.x,n.z)*.115+.001*t,asin(clamp(ring.y,-.999f,.999f))*.33);
        float vort=wig(a,gas*V(1.1,4.))*.027+wig(a,gas*V(2.,7.4))*.016;
        gas.y+=vort;
        float bands=.36*fb(a,gas*V(.25,14.))+.36*fn(a,gas*V(.22,3.))+.28*nv(gas.y*59.);
        C body=mix(ink(0x061a44),SC_planet,.5*bands+.53*h);
        C lit=mix(ink(0x1757ac),ink(0xa6ebff),sm(.29,.76,bands));
        sky=mix(body,lit,sm(-.22,.5,light));
        sky+=pwr(1.-n.z,3.)*(.24+.8*sat(light))*C(.38,.8,1.);
        sky=mix(sky,ink(0xffbf9e),.68*pwr(h,3.6));
        sky+=C(.08,.18,.32)*bell((rad-.984)*47.);
    }
    sky+=C(.16,.36,.49)*exp(-abs(rad-1.)*96.)*(.53-.48*b.x);
    if(ring.y>=0.)sky+=rings*ink(0x9edded)*(.86-.65*sm(.3,.55,ring.x));
    V clouds=V(p.x*.31+pan*.3+t*.0017,p.y*1.1)+.7;
    float c=sm(.54,.79,fb(a,clouds)+wig(a,clouds*V(2.,6.))*.28);
    sky=mix(sky,ink(0xffca92),c*.39*sm(-.26,.075,p.y));
    V sun=p-V(-.64-.9*pan,.044);float dst=length(sun);
    sky+=C(.65,.29,.105)*hot(sun,.245)+C(.79,.48,.14)*hot(sun,.059);
    sky=mix(sky,ink(0xfffcd9),aa(dst-.034));
    return sky;
}
C spire(C col,V p,float h,float side,float t,Art a){
    V q=V(p.x*side,-p.y)/h;float z=q.y;
    if(z<-.02||z>1.12||abs(q.x)>.38)return col;
    float x=q.x,px=PX/h;
    float w=.091-.059*sat(z)+.015*sm(.23,.09,z);
    float base=min(abs(x)-w,abs(x-.102+z*.094)-.02);
    float d=max(base,max(z-1.,-z));
    d=min(d,box(q-V(-.026,1.009),V(.005,.048)));
    d=min(d,box(q-V(.002,.99),V(.003,.085)));
    d=min(d,box(q-V(.036,.84),V(.01,.114)));
    d=min(d,box(q-V(-.041,.833),V(.038,.021)));
    d=min(d,box(q-V(.136,.044),V(.128,.041)));
    d=min(d,box(q-V(-.078,.024),V(.102,.028)));
    d=min(d,seg(q,V(.269,0),V(.033,.687))-.0014);
    d=min(d,seg(q,V(.225,0),V(.022,.89))-.0012);
    d=min(d,seg(q,V(-.145,0),V(-.022,.611))-.001);
    float face=sm(.1,.112,-x*side/w);
    C tc=mix(ink(0x151b29),ink(0x9c5141),face);
    tc=mix(tc,ink(0x2b2834),sm(.45,.47,x/w));
    tc*=.72+.52*fb(a,q*V(9,2));
    tc*=.85+.15*step(.19,fract(z*23.));
    tc+=C(.79,.41,.18)*sm(.9,.98,-x*side/w);
    if(fract(x*119.)<.19&&h2(floor(q*V(80.,173.)))>.73)tc+=C(.68,.39,.15);
    tc+=C(.7,.3,.13)*aa(abs(q.y-.78)-.002,px);
    tc=mix(tc,ink(0xe99360),.64*sm(.5,0.,z));
    col=mix(col,tc,aa(d,px));
    float level=clamp(floor(z*6.+.5),1.f,5.f)/6.;
    V led=q-V(-.09+level*.058,level);
    float v=sm(12.6+(1.-level)*3.,12.78+(1.-level)*3.,t);
    col+=(.1+.9*v)*glint(led,ink(0xffb948),.3);
    col+=glint(q-V(.002,1.074),ink(0xff6434),.23)*(.28+.72*bell(5.*sin(t*3.14)));
    return col;
}
C desert(V p,Art a,float t,float travel,V port,float ht,float spread,float shutter) {
    float pan=.018*sin(.43*t)-.005*max(0.f,t-5.);
    C col=heavens(p,a,t,pan);
    for(int i=0;i<4;i++){
        float j=float(i);
        float x=p.x+travel*(.008+j*.005);
        float hill=.5+.5*cos(8.*x+3.*j);
        float m=.026+j*.018-.035*hill-.059*fb(a,V(x*.8+1.3*j,.742+j*.22))+.003*noise(V(x*180.,j));
        m+=.034*sm(.46,.02,abs(p.x-.56));
        C mcol=mix(ink(0x8c5254),ink(0xf1a271),.89-.21*j);
        mcol*=1.+.17*wig(a,V(x*3.,p.y*1.8));
        col=mix(col,mcol,sm(m-.004,m+.001,p.y));
    }
    for(float j=-1.;j<2.;j+=2.)col=spire(col,p-port-V(j*spread,0),ht*(j<0.?1.:.962),j,t,a);
    if(p.y>-.045){
        for(int i=0;i<9;i++){
            float j=float(i)/8.;
            float x=p.x+travel*(.017+.5*j*j)+.78*i;
            float height=.075+.56*sq(j)-(.034+.099*j)*cos(x*4.1+sin(2.2*x+9.*j)) - (.018+.11*j)*sin(1.91*x+.57);
            height+=wig(a,V(x*.43,j*.8))*.009;
            float d=p.y-height;
            if(d<-PX*2.)continue;
            float k=sin(x*4.1+sin(2.2*x+9.*j)+.32+sqrt(max(0.f,d))*2.3)-.2*cos(1.91*x+.57);
            k+=.084*wig(a,V(x*.67,p.y*2.2))+.032*wig(a,V(x*3.,p.y*5.));
            float shade=sm(.083-.13*j,.75-.13*j,k)*.63+.37*sm(.54,.595,k);
            C sand=mix(SC_sand,ink(0xc8451e),sm(0.,.14,d+.062*j));
            sand=mix(sand,ink(0x711f21),sm(.067,.27,d));
            sand=mix(sand,mix(ink(0x4b1720),ink(0xae3929),sm(0.,.25,d)),.94*shade);
            float ripple=sin(246.*x+d*270.+11.*sin(d*25.+x*9.)+fb(a,V(x,d*4.))*5.);
            float br=fb(a,V(x*2.,d*8.));
            sand*=.91+br*.12+.061*ripple*j+.25*j*(nt(a,V(x,d)*.68).b-.5);
            sand+=ink(0xff9c48)*exp(-abs(d)*260.)*.32;
            sand=mix(sand,ink(0xe79164),.94*pow(1.-j,3.));
            col=mix(col,sand,aa(-d));
        }
    }
    V dust=V(p.x*.47+t*.021,p.y*2.1);
    float wind=sm(.35,.71,fb(a,dust)+wig(a,dust*V(1.,5.))*.5)*bell((p.y-.106)*12.);
    col=mix(col,C(1.,.65,.36),wind*.36);
    col+=C(1.,.42,.18)*hot((p-V(-.62,.038))*V(.6,2.),.138)*.55;
    col*=1.-shutter*.52;
    return col;
}
// A taut little sail with an asymmetric notch, a reef seam and a translucent leech.
C sailboat(C col,V p,Art a,float t,float size,float roll,float open){
    V q=rr(p/size,-roll);float px=PX/size;
    if(abs(q.x)>1.6||q.y< -1.25 ||q.y>.32)return col;
    float d=seg(q,V(-.46,.053),V(.49,-.04))-.006;
    V top=V(-.142,-.93*open);
    d=min(d,seg(q,V(-.046,.03),top)-.006);
    d=min(d,seg(q,top,V(.501,-.035))-.0024);
    d=min(d,seg(q,top,V(-.413,.05))-.0024);
    d=min(d,seg(q,top*.83,V(.35,.05))-.0021);
    d=min(d,seg(q,V(-.29,.02),V(-.124,-.389*open))-.002);
    col=mix(col,C(.042,.048,.07),aa(d,px));
    V v=V(q.x,q.y/max(.1f,open));float f=sat(1.+v.y);
    v.x+=.005*sin(14.*f+8.*t)*f;
    float billow=.074*sin(f*PI);
    float s=tri(v+V(-billow,0),V(-.143,-.994),V(-.034,-.065),V(.464,-.112));
    float notch=tri(v,V(.23,-.36),V(.36,-.43),V(.465,-.257));
    s=max(s,-notch);col+=C(.02,.24,.62)*aa(notch,px)*sm(.44,.3,v.x)*sm(-.44,-.32,v.y);
    float l=tri(v+V(.028*sin(f*PI),0),V(-.165,-.835),V(-.428,-.026),V(-.081,-.086));
    float seam=abs(fract(11.*v.y+.63*v.x+billow)-.5);
    float u=(v.x+.143-billow-.108*f)/max(.02f,f);
    float flute=.08*sin(65.*u+sin(7.*v.y+3.*t))+.15*cos(u*7.-.76);
    C silk=mix(ink(0xe77132),ink(0xfff6d6),sm(-.12,.04,v.x));
    silk+=flute+.032*wig(a,v*5.);
    silk*=1.-.35*aa(seam-.011,px*9.);
    silk=mix(silk,SC_stripe,aa(abs(v.y+.171+v.x*.074)-.021,px));
    silk=mix(silk,ink(0xbb351c),aa(abs(length(v-V(.104,-.345))-.048)-.009,px));
    C fore=mix(ink(0xd15727),ink(0xffd480),sm(-.091,-.32,v.x));
    fore*=.92+.07*sin(50.*v.x)-.19*aa(seam-.012,px*9.);
    col=mix(col,fore,aa(l,px));col=mix(col,silk,aa(s,px));
    col+=C(.87,.52,.19)*exp(-abs(min(s,l))*198.)*.52;
    float hull=tri(q,V(-.454,.035),V(.536,-.068),V(-.026,.155));
    hull=min(hull,roundbox(rr(q-V(-.03,.008),.098),V(.162,.026),.023));
    C body=mix(ink(0x15101a),ink(0x493232),sm(.033,.01,q.y));
    body=mix(body,ink(0xe77931),aa(abs(q.y+.09*q.x-.014)-.007,px));
    if(q.y<.012)body=mix(ink(0x0c1520),ink(0x72cad5),sm(-.04,.0,q.y));
    col=mix(col,body,aa(hull,px));
    col+=glint(q-V(-.36,.076),C(.35,.79,1.),.48);
    col+=glint(q-V(.48,-.052),C(1.,.81,.49),.36);
    return col;
}
C scene(V p, Art a,constant Frame& c,device const float4* buf){
    float t=max(0.f,c.time);float tc=c.nominal;
    float f=0.,h=.162,sep=.001,sz=.12,travel=t*.26,open=1.;
    V ship=V(-1.,.258),port=V(.575,.109);
    if(tc<4.){
        f=t/4.; h=.125+.022*f; p.y+=-.125*(1.-sm(0.,4.,t))+.044;
        travel=1.5*t;ship=V(-1.59+f*1.58,.12);sz=.32;
    }else if(tc<8.){
        f=(t-4.)/4.;h=.166+.065*f;sep=.007*f;travel=6.+(t-4.)*.72;
        ship=V(-.322+.314*sm(0.,1.,f),.293+.012*sin(t*4.));sz=.616-.135*f;
    }else if(tc<12.){
        f=(t-8.)/4.;travel=8.88+f*6.;sep=.003+.085*sm(.08,.91,f);
        port.x=.477-.19*f; h=.18+.309*sm(.13,1.,f);
        ship=V(.046+.13*f,.201+.014*sin(t*3.));sz=.272-.185*f;
    }else if(tc<17.){
        f=(t-12.)/5.;travel=15.1;h=.516;sep=.181;port=V(.285,.16);ship=V(-.72+.83*f,.185-.029*f);sz=.093-.025*f;
    }else{
        f=sm(17.,20.,t);travel=15.2;h=.552;sep=.195;port=V(.344,.166);
        ship=V(.163+.184*sm(17.,18.63,t),.151);sz=.127;
        open=1.-.896*sm(17.63,19.3,t);
    }
    float arch=sm(8.64,9.65,t)*sm(11.21,10.26,t)*sm(-.26,.22,p.y);
    C col=desert(p,a,t,travel,port,h,sep,arch);
    // Narrow wedge of the planetary sky through the damaged sail.
    if(tc<4.){
        V s=rr(p-V(-1.22+t*.47,.31),-.1);
        s.y+=.028*sin(p.x*10.+3.41*t)+.014*sin(p.x*6.5-1.9*t)+.009*wig(a,p*6.);
        float shadow=tri(s,V(-.53,-.055),V(.68,.01),V(-.62,.12));
        shadow=min(shadow,tri(s,V(-.42,-.076),V(.45,-.013),V(-.37,-.141)));
        shadow=min(shadow,seg(s,V(-.71,-.12),V(-.61,.124))-.006);
        col*=1.-.53*aa(shadow,.041);
    }else{
        V q=(p-ship)/sz;
        V wake=q+V(0,-.21);wake.y-=-.26*min(q.x,0.f);
        float shadow=glow(wake*V(.54,2.3),.331);
        col*=1.-.66*shadow;
        float u=sm(.18,-.58,q.x)*sm(-4.,-.16,q.x);
        V cloud=V(q.x*.38+t*.45,q.y*1.08-.28*q.x);
        float dust=sm(.24,.74,fb(a,cloud)+wig(a,cloud*3.)*.36)*u*bell((q.y-.2)*2.58);
        col=mix(col,ink(0xffb969),dust*.89);
        col=sailboat(col,p-ship,a,t,sz,.04*sin(2.*t)-.07*open,open);
        col+=ink(0xffc469)*u*hot((q-V(-.34,.085))*V(.23,3.),.116)*.61;
        if(t>17.)col=mix(col,ink(0xffb772),sm(17.7,19.9,t)*.38*bell((p.y-.15)*32.)*fb(a,p*3.+t*.03));
    }
    if(tc>=8.&&tc<12.){
        float u=ramp(8.,11.72,t);
        float mag=.342/(1.-.948*u);
        V loc=(p-V(.131-.129*u,.11+.131*u))/mag;
        V st=loc*V(.983,1.05);st.x+=.08*st.y;
        float grain=fn(a,loc*V(.43,2.2));
        float distort=wig(a,loc*1.42)*.164+.044*wig(a,loc*4.)+.01*fn(a,loc*16.);
        float tunnel=.60-length(V(st.x+st.y*.055,min(st.y,.024f)))+distort*.83+.066*sin(st.x*6.3+st.y*2.8);
        float crown=.923+.046*sin(7.*loc.x)+.31*abs(loc.x)+.072*sin(3.5*loc.x+.28)+.052*sin(16.*loc.x+2.)+.31*wig(a,V(loc.x*.82,.927));
        float cut=max(tunnel,-loc.y-crown-distort);
        float floorY=.23+.11*abs(loc.x)+.068*cos(loc.x*6.);
        cut=max(cut,loc.y-floorY+distort*.32);
        float inset=tunnel+.027*sin(loc.y*6.)-.023*loc.x;
        V veins=V(loc.x+.16*loc.y,loc.y+.06*sin(loc.x*4.)+.039*wig(a,loc*2.1));
        float shard=fb(a,veins*V(1.29,.97))*.58+.39*fn(a,veins*V(.65,6.))+.17*fb(a,veins*8.);
        C stone=mix(ink(0x0b0712),ink(0x4f1918),.53*grain+.67*shard);
        stone+=ink(0xaa3420)*(.15+.5*shard)*sm(-.38,-.6,loc.y)*sm(.07,.65,shard);
        stone+=ink(0xff9647)*(.33*sm(.65,.97,shard)+.58*sm(-.073,.01,-loc.y-crown-distort));
        stone*=.38+.42*sm(-.79,-1.6,loc.y);
        stone+=ink(0x87362a)*pwr(fn(a,loc*V(.6,7.)),2.2)*sm(-.22,.02,inset)*1.23;
        stone+=ink(0xf99239)*exp(-abs(tunnel)*70.)*(.08+.92*sat(-loc.x*2.))*(.41+grain);
        stone+=ink(0xcf5421)*sm(-.13,.02,cut)*(.1+.18*grain);
        stone=mix(stone,ink(0xff9959),.42*sm(.11,.34,loc.y));
        float solid=aa(cut,.0025+.004/mag);
        col=mix(col,stone,solid*sm(.99,.93,u));
    }
    float ground=sat((p.y-.12)*3.);
    V stream=V(p.x+min(12.f,t)*1.5+t*.06,p.y)*V(13.,31.);
    col+=ink(0xffce81)*stars(stream*.03,139.,.034,t)*ground*.86;
    col*=1.-.17*dot2(p*V(.83,1.));
    if(tc>=17.){
        float v=sm(17.32,18.07,t);
        col*=1.-.4*glow((p-V(-.395,-.018))*V(.68,1.6),.48)*v;
        float m=letter(a,p,V(-.406,-.057),fitText(.133,.776,L_title),L_title)+letter(a,p,V(-.406,.063),fitText(.025,.776,L_roman),L_roman);
        col=mix(col,ink(0xffedc7),m*v);
    }
    return col;
}
