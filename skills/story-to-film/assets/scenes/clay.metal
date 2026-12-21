// THROW / TRIM / FIRE. Intersect the camera ray with a surface of revolution.
// x spans the pot, y rises off the wheel and z points toward the workshop.
struct Pot{
    float height, raise, neck, yaw, time, incline, invert, glaze, fire, rough;
    int part;
};
float slip(float v,float t){
    float z=sat(v);
    return .012*bell((z-.967)*123.)+.004*sin(22.*z+.07*t);
}
float vase(float y){
    // Hermite tangents, indexed from foot to turned lip. Each derivative is dr/du.
    const float xx[11]={0.,.042,.069,.169,.335,.48,.619,.755,.91,.969,1.};
    const float rr[11]={.149,.151,.183,.251,.296,.265,.182,.095,.078,.089,.102};
    const float ss[11]={.061,.27,1.04,.497,.0,-.416,-.74,-.261,.036,.331,.15};
    int id=y<.169?(y<.042?0:(y<.069?1:2)):(y<.619?(y<.335?3:(y<.48?4:5)):(y<.91?(y<.755?6:7):(y<.969?8:9)));
    float span=xx[id+1]-xx[id],u=sat((y-xx[id])/span);
    return mix(rr[id],rr[id+1],u*u*(3.-2.*u))+u*(1.-u)*span*((1.-u)*ss[id]-u*ss[id+1]);
}
float radial10(float y,Pot m){
    float u=sat(y);
    float v=m.invert>.5?1.-u:u;
    float lump=.321*sqrt(sat(1.-sq((v-.121)/.942)))+.024*bell((v-.82)*8.6);
    float cylinder=.244+.038*sin(v*PI)+.016*v+.009*bell((v-.979)*58.);
    float wet=mix(lump,cylinder,m.raise);
    float r=mix(wet,vase(v),m.neck);
    r+=m.rough*.0016*sin(v*45.+.3)*sin(PI*v);
    r+=.0031*bell((v-.99)*152.);
    r+=.0016*bell((v-.039)*192.);
    // A pair of restrained incisions through the wet wall, readable beneath the glaze.
    r-=(.0015*bell((v-.417)*218.)+.00085*bell((v-.43)*299.))*m.neck;
    return r;
}
float sdf10(float z,V q,Pot m){
    float h=(-q.y+z*m.incline)/m.height;
    float r=radial10(h,m);
    return max(length(V(q.x,z))-r,max(h-1.,-h)*m.height);
}
C ware10(V q,Art a,Pot m,C back,float px){
    float x=q.x,tilt=m.incline;
    if(abs(x)>.35||q.y>.35*tilt+.024||q.y< -m.height-.35*tilt-.004)return back;
    float Rt=radial10(1.,m);
    V top=V(x,(q.y+m.height)/tilt);
    float td=length(top);
    float hollow=m.invert>.5?Rt-.029:(m.part==0?Rt*sm(.02,3.68,m.time)*.67:Rt-.022);
    float u0=.369,u1=.369;
    bool struck=false;
    for(int i=1;i<=49;i++){
        u1=.369-.0091*float(i);
        if(sdf10(u1,q,m)<=0.){struck=true;break;}
        u0=u1;
    }
    if(!struck&&td>Rt)return back;
    for(int i=0;i<8;i++){
        float mid=(u0+u1)*.5;
        if(sdf10(mid,q,m)>0.)u0=mid;else u1=mid;
    }
    float z=u1;
    bool cap=td<=Rt&&(!struck||top.y>z-.004);
    if(cap)z=top.y;
    float height=sat((-q.y+z*tilt)/m.height);
    float v=m.invert>.5?1.-height:height;
    float r=max(.0001f,radial10(height,m));
    float yaw=atan2(x,z);
    float lon=yaw-m.yaw;
    float slice=(radial10(height+.001,m)-radial10(height-.001,m))/(.002*m.height);
    V uv=V(lon/TAU+.5,v*.658);
    V media=V(lon*.062,v*1.139);
    float grain=nt(a,media*V(.87,2.194)).b-.5;
    float mott=wig(a,media*V(.37,1.73));
    float lathe=sin(318.*v+3.*v*v+1.4*sin(41.*v)+mott*4.7+.613*sin(lon+v*13.)+.18*sin(lon*4.+v*41.))*(.57+.39*cos(v*51.+sin(v*5.)))+.123*sin(889.*v+2.14*sin(lon));
    float fine=cos(912.*v+3.8*mott+1.02*sin(lon+21.*v));
    float ripple=(.053*lathe+.023*fine+.077*mott+.052*grain)*m.rough;
    C n=normalize(C(x/r,-slice+ripple,z/r));
    float single=dot(n,C(.05,1.,.19));
    if(cap){
        n=normalize(C(.02,1.,.015));
        if(abs(td-Rt)<.009)n=normalize(mix(C(x/r,.08,z/r),n,sm(Rt,Rt-.009,td)));
        if(td<hollow){
            n=normalize(C(-x/max(.01f,td),.249,-z/max(.01f,td)));
            if(m.invert>.5)n=normalize(C(.126,1.,.011));
        }
        lathe=cos(637.*td);
    }
    float w=m.glaze;
    float bump=wig(a,media*V(2.3,3.118));
    n=normalize(n+C(bump*.044+grain*.019,.008*sin(lon*6.)+.023*mott,.021*bump));
    C eye=normalize(C(.0,tilt,1.));
    C light=normalize(C(-.73,.61,.327));
    float diff=sm(-.35,.926,dot(n,light));
    float fill=sat(dot(n,normalize(C(.92,.35,-.25))));
    float rim=pwr(1.-abs(dot(n,eye)),2.53);
    float fres=1.-sat(dot(n,eye));
    C refl=reflect(-eye,n);
    C body=mix(ink(0x67534a),ink(0xb4a897),.34+.21*v+.37*mott+.26*grain+.041*lathe);
    if(m.part>=3)body=mix(ink(0x925639),ink(0xd1a789),.53+.14*mott+.23*grain);
    if(m.part>=4)body=mix(ink(0xe1b089),ink(0xf5dbc0),.38+grain*.17+mott*.45);
    C clay=body*(C(.45,.37,.32)+C(.84,.88,.91)*diff+.33*C(.68,.714,.86)*fill);
    clay*=.94+.056*lathe*m.rough+.0165*fine*m.rough;
    float wet=m.part<2?.91:.146;
    if(m.part==5)wet=1.148;
    float glint1=pwr(dot(refl,normalize(C(-.697,.672,.297))),29.);
    float glint2=pwr(dot(refl,normalize(C(.866,.39,-.28))),14.);
    float strip=bell((refl.x+.43)*5.6)*sm(-.17,.16,refl.y)*sm(-.1,.3,refl.z);
    C shiny=C(.91,.914,.881)*(glint1*.79+strip*.379)+C(.71,.86,1.)*.38*glint2;
    shiny*=wet*(.6+.26*lathe+.113*fine+.35*grain);
    clay+=shiny;
    clay+=C(.86,.68,.51)*rim*.38;
    if(w>.0){
        V at=fract(uv*V(2.,1.24)+.015*bump)*1023.+V(1104.5,8.5);
        C micro=tex(a,at,clamp(log2(px*524.),.0f,2.f));
        float crack=SC_crazing*micro.x;
        float jade=fb(a,media*V(1.19,.721));
        float glaze=.67+.29*jade+.19*mott+.04*micro.y;
        C liquid=mix(SC_shadow,SC_glaze,sat(.26+.71*diff+.26*fill+.19*jade));
        liquid=mix(ink(0x082427),liquid,sat(.44+.64*diff+.43*fill));
        liquid*=glaze;
        liquid*=1.-crack*.112;
        liquid+=C(.36,.529,.48)*.13*bell((v-.437)*137.);
        liquid+=C(.45,.72,.74)*.43*rim;
        liquid+=C(.099,.246,.157)*pwr(max(0.f,n.y),1.82);
        float side=bell((refl.x+.896)*10.6)*sm(-.46,.138,refl.z);
        float env=sm(.04,.82,refl.y)*.23;
        // Slender rectangular softboxes move independently of surface pitting.
        float key=-.921+.356*sm(19.,22.823,m.time);
        V rv=V(refl.x-key,(refl.y-.192)*.473);
        float spec=sm(.0,-.033,roundbox(rv,V(.059,.205),.049))*sm(-.17,.27,refl.z);
        float hair=sm(.018,.003,abs(rv.x-.095))*sm(.21,.13,abs(rv.y))*sm(.16,.42,refl.z);
        float backlight=pwr(dot(refl,normalize(C(.735,.23,-.646))),22.);
        float hot=bell((refl.x+.692)*5.6)*bell((refl.y-.4)*3.57)*sm(-.08,.36,refl.z);
        liquid+=C(.92,.98,1.)*(.077*side+.668*spec+.327*hair+.21*hot+env+.56*backlight);
        liquid+=C(.46,.75,.861)*glint2*.43;
        liquid*=1.-.15*bell((v-.418)*197.);
        liquid=mix(liquid,ink(0xba8962)*(.46+.71*diff),sm(.027,.014,v));
        if(m.part==5)liquid=mix(liquid,C(.789,.831,.737)*(.51+.64*diff)+shiny,.81);
        clay=mix(clay,liquid,w);
    }
    float belly=bell((v-.417)*227.)+.58*bell((v-.43)*318.);
    clay*=1.-m.neck*.221*belly;
    if(cap){
        if(td<hollow){
            float cove=sm(.0,hollow,td);
            float inner=m.invert>.5?.626:.069+.194*cove;
            clay*=inner;
            if(m.invert>.5)clay+=C(.18,.112,.1)*pwr(cove,4.);
        }else{
            clay+=C(.36,.33,.258)*(.39*bell((td-hollow)*461.)+.64*bell((td-Rt+.002)*385.));
        }
    }
    clay*=.58+.42*sm(-.012,.059,height);
    if(m.fire>.0){
        C emissive=mix(C(.65,.133,.038),C(1.47,.894,.31),sat(.32+.54*fres+.17*mott+.109*diff));
        clay=mix(clay*C(1.,.48,.204),emissive,.65*m.fire);
    }
    if(m.part==1){
        float finger=glow((q-V(.19,-m.height+.044))*V(.61,1.),.103);
        clay*=1.-.47*finger;
    }
    return clay;
}
C potterWheel(C back,V q,Art a,Pot m,float px){
    float tilt=.159;
    float r=length(V(q.x,q.y/tilt));
    float ang=atan2(q.x,q.y/tilt);
    float h=m.part>=7?.584:.842;
    float d=r-h;
    if(d>.0&&q.y<.0)return back;
    float side=length(V(q.x,(q.y-.088)/tilt))-h;
    C col=back;
    float f=wig(a,q*V(.78,12.));
    col=mix(col,ink(0x21100f)+.086*f,aa(side,px)*step(.0,q.y));
    if(m.part>=7){
        V paper=V(q.x*.32,q.y*4.19);
        float striation=fb(a,paper);
        col=mix(ink(0x091416),ink(0x283638),striation*.64+.181);
        col+=ink(0x79bfb0)*.186*hot((q+V(.117,.006))*V(.52,1.47),.232);
        col*=1.-.81*glow(q*V(.38,1.21),.105);
        return mix(back,col,sm(-.164,-.044,q.y));
    }
    if(d>px)return col;
    V st=V((ang-m.yaw)*.129,r*2.98);
    float spin=sin(r*317.+.579*sin(ang-m.yaw));
    float ridges=cos(r*154.+fb(a,st)*3.09);
    float reflection=bell((ang+1.91)*4.)+.47*bell((ang-1.39)*6.);
    C w=mix(ink(0x150d10),ink(0x9c5e39),.34+.25*spin+.16*ridges+.27*wig(a,st));
    w*=.46+.86*fb(a,st*V(.83,5.42));
    float ring=sm(-.133,.061,fb(a,st)-.492+.149*ridges);
    w+=C(.29,.275,.26)*ring*(r<h-.026?.821:.259);
    w+=C(.98,.93,.86)*reflection*(.23+.243*spin+.32*ridges)*(.72+.61*f);
    float wline=.339+.407*sm(.068,3.98,m.time);
    w+=C(.77,.93,1.)*bell((r-wline)*151.)*sm(4.,3.71,m.time)*(.18+.44*reflection);
    w*=1.-.881*glow((q-V(.136,.027))*V(.26,1.91),.121);
    w+=ink(0xffb25b)*bell((d+.009)*376.)*(.38+.27*sin(ang*3.532));
    return mix(col,w,aa(d,px));
}
C hand10(C col,V q,Art a,float px,bool inside,float t){
    // A macro crop of two pads, gripping opposite faces of the rim.
    V p=rr(q,inside?-.286:.136);
    if(inside)p=V(-p.y,p.x);
    V c=V(max(p.x,.078f),.012*sin(6.*p.x));
    float w=.094+.036*sm(.08,.39,p.x);
    V v=p-c;
    float r=length(v)/w;
    if(r>1.+px/w)return col;
    C n=C(v/w,sqrt(sat(1.-r*r)));
    float d=dot(n,normalize(C(-.34,-.72,.53)));
    float hue=.35+.65*sat(d);
    float ridges=sin(length(v-V(.103,.032))*1939.+3.7*wig(a,p*3.));
    float folds=bell((p.x-.248-.054*p.y)*187.)+.57*bell((p.x-.262-.063*p.y)*136.);
    C skin=mix(ink(0x4c2015),ink(0xf2af81),hue);
    skin*=.946+.036*ridges+.141*wig(a,p*8.)-.19*folds;
    V nailp=rr(p-V(.119,-.05),-.029);
    float nail=roundbox(nailp,V(.08,.044),.032);
    skin=mix(skin,ink(0xffc69f)*(.63+.27*d),aa(nail,px)*.65);
    float mud=sm(.208,.107,p.x+.14*wig(a,p*3.)+.017*wig(a,p*13.)-.45*p.y);
    skin=mix(skin,mix(ink(0x4e3930),ink(0xb8a897),hue)*(.89+.21*wig(a,p*7.)),mud);
    skin+=C(.89,.84,.79)*pwr(d,11.)*.27;
    skin+=C(.69,.44,.29)*.32*sm(.79,.998,r);
    return mix(col,skin,aa((r-1.)*w,px));
}

C kiln(C col,V p,Art a,float t){
    V q=V(p.x*.56,p.y*.487+.084*t);
    float h=fb(a,q)+.148*fb(a,q*V(3.61,1.5));
    float f=sm(.2,.78,h);
    C fire=mix(ink(0x822010),SC_fire,f)+C(1.,.226,.07)*bell((abs(p.x)-.33)*6.)*.496;
    fire+=C(1.,.78,.19)*stars(q*1.1,32.,.052,t);
    return fire;
}
C ribbon10(C col,V q,float t,Art a,float px){
    float start=sm(11.063,11.748,t);
    float finish=sm(13.46,13.932,t);
    V tip=V(.177-.033*start+.119*finish,-.843-.039*start+.104*finish);
    V d=rr(q-tip,-.257);
    float metal=seg(d,V(.003,.026),V(.008,-.019))-.0038;
    metal=min(metal,seg(d,V(.008,-.019),V(.096,-.051))-.004);
    metal=min(metal,seg(d,V(.003,.026),V(.101,-.031))-.0048);
    C steel=mix(ink(0x334151),ink(0xf1c681),.56+.46*cos(d.x*186.));
    col=mix(col,steel,aa(metal,px));
    V blade=rr(d-V(.273,-.061),.137);
    float stickD=roundbox(blade,V(.189,.023),.012);
    C stick=mix(ink(0x28130c),ink(0x9a5430),.51+.48*cos(blade.y*127.));
    stick+=C(.15,.117,.06)*wig(a,blade*V(.62,17.));
    if(blade.x<-.132)stick=steel+.21*cos(blade.y*123.);
    col=mix(col,stick,aa(stickD,px));
    float length=sm(11.352,13.35,t);
    V cnt=tip+V(.015,.007);
    V prev=cnt;
    float distance=1.,point=0.;
    for(int j=1;j<=64;j++){
        float u=length*float(j)/64.;
        V next=cnt+V(.09*u+.044*sin(u*22.),-.254*u+.03*sin(u*19.)+.041*cos(u*18.78)-.041);
        next.x+=.024*sin(8.*t+u*12.)*u;
        next+=V(.02,.51)*finish;
        float s=seg(q,prev,next);
        if(s<distance){point=u;distance=s;}
        prev=next;
    }
    C shave=mix(ink(0x653924),ink(0xd5a276),.5+.46*cos(point*18.78))+.153*wig(a,q*13.);
    col=mix(col,shave,aa(distance-.009+.003*cos(point*17.),px)*sm(.01,.09,length)*sm(.69,.0,finish));
    return col;
}
C scene(V p,Art a,constant Frame& c,device const float4* buf){
    float t=max(0.f,c.time),tc=c.nominal;
    int j=tc<4.?0:tc<9.?1:tc<11.06?2:tc<14.?3:tc<15.041?4:tc<15.93?5:tc<17.375?6:tc<19.?7:8;
    float lift=sm(4.24,8.9,t);
    float rise=sm(.12,4.37,t);
    float neck=sm(8.85,10.942,t);
    float dl=sm(15.997,17.321,t);
    float fire=sm(17.37,18.38,t);
    float release=sm(19.,22.86,t);
    int material=j<3?(j==0?0:1):j==3?2:j==4?3:j==5?4:j==6?5:j==7?6:7;
    float height=.295+.172*rise+.394*lift+.077*neck;
    float tilt=.159;
    float yaw=t*4.259;
    float mood=1.;
    V base=V(0,.243);float zoom=1.35;
    if(j==0){
        zoom=1.262+.151*sm(0.,3.99,t);
        base.y=.196+.141*rise;tilt=.299-.14*rise;
    }else if(j==1){
        zoom=1.922-.37*lift;
        base=V(-.106-.033*lift,-.234+height*zoom);
        tilt=.27-.117*lift;
    }else if(j==2){
        zoom=1.34-.176*neck;
        base=V(0,.55);tilt=.186;
    }else if(j==3){
        zoom=1.901+.19*sm(11.06,13.86,t);
        base=V(-.06,-.276+height*zoom);
        tilt=.284;
    }else if(j==6){
        zoom=1.005;
        base=V(0,.864-.461*dl);
        yaw=2.267;
    }else if(j==7){
        zoom=1.096;
        base=V(0,.499);yaw=2.267;
    }else if(j==8){
        zoom=1.211-.113*release;
        base=V(.0,.511);yaw=1.607+1.94*release;tilt=.127;
    }else{
        zoom=1.099;base=V(0,.509);yaw=2.267;
    }
    V q=(p-base)/zoom;
    float px=PX/zoom;
    Pot pot={height,.105+.42*rise+.475*lift,neck,yaw,t,tilt,j==3?1.f:0.f,j>=6?1.f:0.f,j==7?fire:0.f,j==8?.21f:j>=4?.55f:1.f,material};
    float grain=wig(a,p*V(1.417,.461));
    C wall=mix(ink(0x0d0c0d),ink(0x523321),.25+.63*glow(p+V(.432,.46),.718));
    wall+=C(.151,.1,.084)*grain;
    V w=p-V(-.348,-.432);
    wall+=C(.69,.42,.204)*sm(.121,.0,roundbox(w,V(.092,.286),.033))*.57;
    wall+=C(.59,.29,.078)*hot(w,.38)*.17;
    for(int i=0;i<11;i++){
        float k=float(i);V position=V(-.516+hash(k+14.)*.289,-.673+.867*hash(k+47.));
        wall+=C(.709,.376,.101)*.164*sm(.044,.029,length(p-position));
    }
    wall*=1.-.624*sm(.31,.77,p.y);
    if(j==8){
        wall=mix(ink(0x03070c),ink(0x123338),glow(p-V(.291,-.097),.546));
        wall+=C(.055,.191,.227)*glow(rr(p+V(.283,.238),-.219)*V(1.21,.43),.274);
        wall+=C(.04,.071,.064)*grain;
    }
    if(j==7){
        wall=kiln(wall,p,a,t);
        q.x+=.011*wig(a,V(p.x*.812,p.y*2.76+t*.54))*fire;
    }
    C col=wall;
    if(j!=6&&j!=7)col=potterWheel(wall,q,a,pot,px);
    if(j==7){
        col=mix(col,ink(0x74200b),sm(.413,.489,p.y));
    }
    float pinch=.022*sin(t*3.2);
    float hold=sm(4.,4.47,t)*sm(10.977,10.411,t);
    V outer=V(radial10(.924,pot),-height+.093+.015*cos(t*4.12)) + V((1.-hold)*.477,.08*(1.-hold));
    float pull=sm(9.518,10.214,t);
    V inner=V(outer.x-.118+.098*pull,-height+.084-.371*pull);
    if(j==1||j==2)col=hand10(col,q-inner,a,px,true,t);
    col=ware10(q,a,pot,col,px);
    if(j==1||j==2){
        float radius=radial10(1.,pot)-.023;
        float ee=sqrt(sat(sq(radius)-sq(q.x)));
        float coverage=aa(q.y+height-ee*tilt+.001,px)*sm(radius+.005,radius-.002,abs(q.x));
        coverage=max(coverage,sm(-.019,-.067,q.y+height));
        col=mix(col,hand10(col,q-inner,a,px,true,t),coverage);
        col=hand10(col,q-outer,a,px,false,t);
    }
    if(j==3)col=ribbon10(col,q,t,a,px);
    if(j==6){
        V grip=V(abs(q.x),q.y+height);
        float pin=seg(grip,V(.13,-.324),V(.121,.007))-.0055;
        pin=min(pin,seg(grip,V(.121,.007),V(.089,.032))-.0067);
        pin=min(pin,seg(grip,V(.089,.036),V(.087,.09))-.009);
        C spring=mix(ink(0x2d2018),ink(0xb2987b),sm(.134,.12,grip.x));
        spring+=C(.6,.57,.396)*bell((pin+.0021)*819.);
        col=mix(col,spring,aa(pin,px));
        float level=.319+.204*dl;
        float rad=length(V(p.x,(p.y-level)*4.23));
        float d=p.y-level;
        float waver=bell((rad-.214-.469*dl)*39.)+.71*bell((rad-.134-.424*dl)*58.);
        float glaze=aa(-d-.004*wig(a,p*4.));
        C bath=mix(ink(0xc1c8b8),ink(0x414d4e),sm(.342,.822,p.y));
        bath*=.76+.26*sm(.042,.377,abs(p.x));
        bath+=C(.22,.26,.21)*waver;
        bath+=C(.78,.78,.686)*.37*bell((p.x+.236)*12.);
        bath+=.048*wig(a,p*V(1.,14.));
        col=mix(col,bath,glaze);
        float z=max(.0f,t-16.976);
        V drip=p-V(.047,.427+.034*z+2.103*z*z);
        if(t>16.976&&p.y>base.y)col=mix(col,ink(0xb5c2aa),aa(length(drip*V(1.,.619))-.014));
    }
    if(j==7){
        float close=sm(18.15,18.875,t);
        float edge=1.16*close-.593;
        float d=edge-p.x;
        C iron=mix(ink(0x0b0b0d),ink(0x2a1710),.53+.51*wig(a,p*1.56));
        iron+=C(.76,.18,.037)*exp(-abs(d)*16.)+C(.03,.024,.025)*wig(a,p*4.3);
        col=mix(col,iron,aa(-d));
        col+=C(1.,.285,.017)*.72*bell(d*65.);
    }
    col*=.977-.219*dot2(p);
    if(j>=4){
        float4 label=j==4?L_dry:j==5?L_bisque:j==6?L_glaze:j==7?L_fire:L_end;
        float m=letter(a,p,V(-.307,-.718),.047,label);
        if(j==8)m*=sm(21.437,20.738,t);
        col=mix(col,ink(0xffefda),m);
    }
    if(j==8){
        float m=letter(a,p,V(0,-.703),fitText(.097,.81,L_pot),L_pot);
        col=mix(col,ink(0xe1f9ed),m*sm(21.49,22.09,t));
    }
    return col;
}
