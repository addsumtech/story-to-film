// TWO WHEELS. 20° involute profiles share the same module and visual contact line.
constant float mod4=.02030;
constant float r1=mod4*6.;
constant float r2=mod4*18.;
constant V hub1=V(-.359,-.034);
constant V hub2=V(-.359+r1+r2,-.034);
float sym(float x,float d){return (fract(x/d+.5)-.5)*d;}
float angular(float a){return fract(a/TAU)*TAU;}
float center4(V p){return atan2(p.y,p.x);}
C metal4(float a,float r,Art texa,float ph,float bright,bool bronze){
    float theta=a-.39+.04*ph;
    float striation=sin(1794.*r+1.4*sin(53.*a));
    float texture=fb(texa,V((a-ph)*.113,r*21.1))*.35+nt(texa,unit(a-ph)*r*.96).b*.65;
    float polish=.107+.477*sq(cos(theta+.02))+.46*bell(5.*cos(theta+1.))+.59*bell(2.72*sin(theta*2.37+.7))+.09*sin(3.*theta);
    polish*=.9+.20*texture+.031*striation;
    polish*=bright;
    C brass=mix(ink(0x6b2b10),SC_brass,sat(polish*.902));
    brass+=C(.98,1.,.81)*pwr(polish*.73,4.5);
    C chrome=mix(ink(0x253148),SC_steel,sat(polish));
    chrome+=C(.87,.94,1.)*pwr(polish*.701,4.);
    return bronze?brass:chrome;
}
C jewel(C col,V p,float size,Art a,float seed,float px){
    V u=rr(p/size,seed);
    float w=px/size;
    float r=length(u);
    if(r>1.84)return col;
    float ang=atan2(p.y,p.x);
    col*=1.-.64*sm(1.84,1.05,length((p-V(.003,.008))/size));
    C body=metal4(ang,r*.021,a,0.,.84,false);
    body+=C(.61,.69,.82)*bell(23.*(r-.88))*sat(1.-p.y/size);
    body=mix(body,ink(0x10151f),sm(.93,.985,r)+.29*sm(.64,.59,r));
    float neck=roundbox(u,V(.847,.124),.081);
    body=mix(body,ink(0xe1e7f3),aa(neck-.034,w)*sm(-.1,.1,u.y));
    body=mix(body,ink(0x030708),aa(neck,w));
    return mix(col,body,aa(r-1.,w));
}
C plate4(V p,Art a,float t,float px){
    V q=p+V(.024,-.001);
    float ang=center4(q),r=length(q);
    float l=wig(a,q*V(.86,13.5))*.139+.1*(nt(a,q*2.2).b-.5);
    C col=mix(ink(0x080d16),ink(0x263344),.63+.34*cos(ang*2.83+r*7.)+l);
    for(int j=0;j<3;j++){
        float signx=j==0?-1.:1.;
        V center=j==2?V(-.371,.542):V(.771*signx,j==0?-.388:-.211);
        V v=p-center;
        float r3=j==2?.251:(j==0?.356:.232);
        float d=length(v)-r3;
        float a3=center4(v);
        if(d>.074)continue;
        col*=1.-.87*sm(.074,.048,d);
        float ring=abs(d+.041)-.037;
        ring=min(ring,abs(d+.192)-.016);
        float theta=sym(a3+.009*t*(j==0?1.:-1.),TAU/48.);
        ring=min(ring,max(abs(d)-.009,abs(theta*r3)-.008));
        float spokes=max(abs(d+.139)-.101,abs(sin(4.*(a3+.004*t)))*length(v)-.051);
        ring=min(ring,spokes);
        col=mix(col,metal4(a3,length(v),a,0.,.84,j==1)*.475,aa(ring,px));
        col+=C(.34,.26,.134)*bell((d+.018)*963.);
    }
    // Blackened bridge, counterbores and fine circular engraving around each pivot.
    float d1=length(p-hub1)-r1,d2=length(p-hub2)-r2;
    float d=min(d1,d2);
    float body=d-.073;
    float furrow=max(-body+.021,abs(p.y+.041)-.274);
    C main=mix(ink(0x151c25),ink(0x0c1720),.34+wig(a,q*.57));
    main+=l*.247;
    main+=ink(0x394b65)*(.67*glow(q-V(-.399,-.141),.223)+.38*hot(q-V(.46,-.14),.216));
    main+=C(.13,.18,.21)*sm(.056,.071,d);
    main+=C(.038,.028,.022)*bell((d-.047)*282.);
    main*=1.-.57*bell((d-.055)*496.);
    col=mix(col,main,aa(body,px));
    col+=C(.31,.29,.24)*exp(-abs(body)*499.);
    float c1=length(q-V(-.412,-.32)),c2=length(q-V(.793,.246));
    for(int i=0;i<5;i++){
        V pos=i==0?V(-.583,.199):(i==1?V(.663,.224):(i==2?V(-.226,-.317):(i==3?V(-.639,-.21):V(.623,-.309))));
        float dist=length(p-pos);
        col=mix(col,ink(0x08090d),sm(.053,.047,dist));
        col+=ink(0x926538)*.64*bell((dist-.054)*467.);
        col=jewel(col,p-pos,.033,a,float(i)*.64-.19,px);
    }
    return col;
}
float gearProfile(V p,float count,float ph,bool small){
    float pitch=mod4*.5*count;
    float r=length(p);float base=pitch*.93969262;
    float da=TAU/count;
    float theta=abs(sym(center4(p)-ph,da));
    float alpha=acos(min(1.f,base/max(.0001f,r)));
    float invangle=tan(alpha)-alpha;
    float halfangle=(PI*.488/count)+.0149044-invangle;
    float flank=(theta-halfangle)*r;
    float root=pitch-mod4*1.236;
    float edge=max(r-pitch-mod4*.961,flank);
    float profile=min(r-root,edge);
    float hole=r-(small?.064:.101);
    float da2=small?TAU/6.:TAU/9.;
    float spokeangle=sym(center4(p)-ph,da2);
    V radial=unit(spokeangle)*r;
    float cutout=min(hole,pitch-(small?.047:.068)-r);
    float sx=abs(radial.y)-((small?.0062:.0108)+r*(small?.047:.026));
    float smooth=.007+(.0073*float(!small));
    float open=min(sx,cutout)-.28*max(0.f,smooth-abs(sx-cutout));
    profile=max(profile,open);
    return profile;
}
C wheel(C col,V p,float count,float rot,float marker,bool small,Art a,float px,float t){
    float r=length(p),R=count*mod4*.5;
    if(r>R+.071)return col;
    float ph=rot+(small?0.:PI/count);
    float arg=center4(p);
    float d=gearProfile(p,count,ph,small);
    float cast=gearProfile(p-V(.005,.012),count,ph,small);
    col*=1.-.71*aa(cast,.021);
    col=mix(col,ink(0x060904),aa(gearProfile(p-V(.002,.006),count,ph,small),px));
    C face=metal4(arg,r,a,ph,.93,small);
    if(!small&&r<R-.097)face*=.79+.29*bell((r-.121)*73.);
    float engraving=min(abs(r-R+.05),abs(r-R+.034));
    float ring=abs(r-(small?.051:.091));
    face*=1.-.54*aa(engraving-.0014,px)-.55*aa(ring-.002,px);
    face+=C(.39,.42,.45)*aa(abs(engraving-.002)-.00069,px);
    face+=C(.29,.31,.35)*aa(abs(ring-.0037)-.00081,px);
    float inner=small?.031:.076;
    float hole=abs(r-inner);
    face*=1.-.62*aa(hole-.004,px);
    float thick=.0028;
    if(d>-.006&&d<.004){
        float valx=gearProfile(p+V(.0009,0),count,ph,small)-d;
        float valy=gearProfile(p+V(0,.0009),count,ph,small)-d;
        float incidence=dot(normalize(V(valx,valy)+1.e-11f),V(-.462,-.887));
        C finished=mix(face*.21,face*1.59+.29,sm(-.65,.66,incidence));
        finished+=C(.71,.81,.92)*bell(incidence*4.12)*sm(-.003,-.001,d);
        face=mix(face,finished,aa(-d-thick,px));
    }
    col=mix(col,face,aa(d,px));
    float opening=sm(3.14,3.47,t)*sm(7.2,6.96,t);
    float teeth=TAU/count;
    float turn=angular(arg-ph+.5*teeth);
    float n=floor(turn/teeth);
    float lights=small?sm(3.22,4.54,t):sm(4.551,6.71,t);
    float along=(n+.5)/count;
    float during=opening*sm(along-.065,along,lights);
    float from=angular(arg-PI+.00001);
    float third=sm(7.,7.12,t)*sm(12.,11.81,t);
    float covered=turn;
    float ticked=sm(.0,.001,t-7.)*(1.-sm(11.74,12.,t));
    float total=TAU/3.*ramp(7.,11.5,t);
    float tickedA=1.-sm(total-.004,total+.004,angular(arg-PI));
    float tickedB=1.-sm(total-.004,total+.004,angular(PI-arg));
    float contact=ticked*tickedB;
    float segAngle=abs(sym(arg-ph,teeth));
    float dotD=length(V(r-(R+.008),r*segAngle))-.0051;
    float tick=during+(!small?contact:0.);
    C amber=ink(0xffbc58);
    C ice=ink(0xb9effa);
    col+=mix(ice,amber,float(small))*tick*(.95*aa(dotD,px)+.46*exp(-abs(dotD)*127.));
    if(!small){
        col+=C(.26,.84,.96)*third*tickedB*(aa(abs(r-R-.03)-.002,px)+.39*bell((r-R-.03)*202.));
        // keep the measured third inside the rim wherever it meets the brass wheel
        col+=C(.26,.74,.92)*third*tickedB*.585*aa(abs(r-R+.056)-.0022,px);
    }
    // Only the dots rotate with the wheels. The datum notch is bolted to the case.
    float track=small?R-.032:R-.046;
    float start=small?0.:PI-TAU/3.;
    float swing=sm(18.71,21.44,t)*(small?2.44:2.44/3.);
    float arc=angular((arg-start)*(small?1.:-1.));
    float distLine=abs(r-track);
    float coveredLine=sm(swing+.015,swing-.004,arc)*sm(18.71,18.985,t);
    col=mix(col,ink(0xfeefe2),aa(distLine-.0036,px)*coveredLine);
    float datum=angular((marker-start)*(small?1.:-1.));
    V anchor=unit(start)*track;
    float lock=sm(11.77,12.09,t)*sm(18.92,18.22,t);
    col=mix(col,ink(0x11161e),aa(abs(length(p-anchor)-.021)-.003,px)*lock);
    col=mix(col,ink(0xffe9b5),aa(abs(length(p-anchor)-.021)-.0013,px)*lock);
    V pin=p-unit(marker)*track;
    col=mix(col,ink(0x191412),aa(length(pin)-.0183,px));
    col=mix(col,SC_marker,aa(length(pin)-.0131,px));
    col+=C(.92,.96,1.)*.46*hot(pin,.013);
    float rp=small?.0392:.061;
    col=jewel(col,p,rp,a,rot+.73,px);
    return col;
}
float4 numeral(int n){
    switch(n){
        case 0:return L_n0;case 1:return L_n1;case 2:return L_n2;case 3:return L_n3;case 4:return L_n4;
        case 5:return L_n5;case 6:return L_n6;case 7:return L_n7;case 8:return L_n8;case 9:return L_n9;
        case 10:return L_n10;case 11:return L_n11;default:return L_n12;
    }
}
C scene(V p,Art a,constant Frame& c,device const float4* buf){
    float t=max(0.f,c.time);
    float zoom=sm(3.,4.325,t);
    float mag=mix(SC_closeup,1.,zoom);
    V camera=mix(V(-.231,-.032),V(0),zoom);
    V q=p/mag+camera;
    float px=PX/mag;
    float u=t<3.?-.714*(1.-sm(.05,2.418,t)):ramp(7.,11.5,t)+3.*ramp(12.,18.,t)+2.44/TAU*sm(18.71,21.44,t);
    float rot=u*TAU;float large=-rot/3.;
    C col=plate4(q,a,t,px);
    col=wheel(col,q-hub2,36.,large,PI+large,false,a,px,t);
    col=wheel(col,q-hub1,12.,rot,rot,true,a,px,t);
    float orb=sm(3.17,3.52,t)*sm(7.32,7.,t);
    float loop=sm(12.,12.24,t)*sm(19.,18.78,t);
    float speed=sm(7.06,7.32,t)*sm(12.,11.875,t);
    int s=int(clamp(floor((c.nominal-12.)*.5+.0002),0.f,3.f));
    for(int j=0;j<2;j++){
        bool small=j==0;V v=q-(small?hub1:hub2);
        float m=float(small);
        float vis=(orb+loop+speed*float(j))*(small?sm(3.55,4.01,t):sm(4.654,4.926,t));
        float r=length(v),r3=small?.056:.082;
        if(vis>0.){
            col=mix(col,ink(0x0c141f),aa(r-r3,px)*vis*.948);
            col+=C(.86,.77,.6)*aa(abs(r-r3)-.001,px)*vis;
            float4 lab=small?L_small:L_big;
            if(loop>.0)lab=small?(s==0?L_count0:(s==1?L_count1:(s==2?L_count2:L_count3))):(s==3?L_count1:L_count0);
            if(speed>.0)lab=numeral(int(floor(clamp((t-7.)*12./4.5+.5,0.f,12.f))));
            float ht=small?.026:.036;
            if(speed>.0)ht=.055;
            col=mix(col,ink(0xfff6db),letter(a,v,V(0),ht,lab)*vis);
        }
    }
    V contact=q-(hub1+V(r1,0));
    float impulse=bell(6.*sin((t-7.)*12.*PI/4.5));
    col+=glint(contact,ink(0xffedb1),.176)*(.22+.78*impulse)*speed*sm(11.51,11.46,t);
    float home=bell(13.*sin(PI*(t-12.)/2.))*sm(12.253,12.42,t)*sm(18.24,18.06,t);
    col+=home*glint(q-hub1-V(r1-.032,0),ink(0xffd587),.298);
    float dark=sm(.36,.473,p.y);
    col*=1.-.48*dark;
    col*=1.-.332*dot2(p*V(.993,1.));
    return col;
}
