// TIDAL RESONANCE. The studio light is shared by a pool, its droplet, and thousands of steel filaments.
C panels(C r){
    float low=sm(-.87,.89,r.y);
    C c=mix(ink(0x010207),ink(0x0c1120),low);
    c+=C(.48,.71,1.)*pwr(dot(r,normalize(C(-.55,-.36,.38))),19.);
    c+=C(.035,.185,1.27)*pwr(dot(r,normalize(C(.63,.34,.67))),12.);
    c+=1.89*C(.85,.94,1.)*pwr(dot(r,normalize(C(-.07,-.84,.44))),73.);
    c+=C(2.3,2.6,3.)*sm(.162,.087,abs(r.x-.38))*sm(.68,.4,abs(r.y+.2))*sm(.3,.75,r.z);
    c+=C(.93,.97,1.)*sm(.059,.023,abs(r.y+.362*r.x+.073))*sm(.63,.94,r.z);
    c+=C(.16,.52,1.)*bell((r.x-.02)*12.)*sm(.81,1.,-r.y);
    return c;
}
float slope(float r,float t){
    float pos=.438*t;
    float wave=r-pos;
    float v=sm(-.04,.097,t)*exp(-.483*max(.0f,t));
    float freq=59.+17.*t;
    float q=(wave+.001)*freq-1.87*wave;
    float g=sin(q)*(bell(wave*10.)+.52*bell((wave+.147)*8.));
    float ripple=.43*sin((wave+.133)*158.+2.4*sin(t))*bell((wave+.153)*14.);
    float core=(.46*sin(13.2*t-r*27.)+.67*cos(7.*t-.99))*bell(11.*r)*sm(1.59,.17,t);
    return (g*.92+ripple*.62+core)*v;
}
C pool(V p,Art a,float t,float diff){
    float r=length(p)+.00001;
    float h=slope(r,t);
    V s=p/r;
    V uw=V(p.x+.0023*t,p.y-.023*t);
    V n=V(wig(a,uw*V(.76,2.7)),wig(a,uw.yx*V(1.48,.22)+.53));
    n+=V(wig(a,uw*V(2.,7.)),wig(a,uw.yx*V(9.,2.19)))*.23;
    V g=s*h+n*(.041+.09*abs(h)+.1*diff);
    C normal=normalize(C(g,1.));
    C cam=normalize(C(.39*p.x-.27,.3*p.y+.11,-1.));
    C refl=reflect(cam,normal);
    C v=panels(refl);
    C col=ink(0x01030b)+v*C(.72,.78,.91)*(.14+.82*sm(.013,.31,abs(h)));
    col+=C(.076,.195,.56)*pwr(max(.0f,1.-normal.z),.44)*bell((r-.438*t)*6.);
    col+=C(.08,.17,.57)*bell((p.x+.48*p.y+.48+n.x*.076)*5.)*(.22+.26*n.y);
    col*=1.-.81*sm(.32,1.166,r);
    return col;
}
C drop(C base,V p,float r){
    if(length(p)>r+PX)return base;
    V s=p/max(.00001f,r);
    float d=length(s),z=sqrt(max(0.f,1.-d*d));
    C n=C(s,z);
    C spec=panels(reflect(C(.022,-.041,-1.),n));
    C body=mix(C(.01,.023,.065),C(.04,.24,.67),sm(.6,1.,d));
    body+=C(.54,.74,1.)*(.59*bell((d-.86)*18.)+.176*bell((d-.69)*7.))*sm(-.1,.47,s.y);
    body+=C(.53,.86,1.)*hot(s-V(-.24,-.51),.231);
    body+=spec*(.58+sq(1.-z));
    body+=C(.86,.95,1.)*pwr(1.-z,2.);
    return mix(base,body,aa(length(p)-r));
}
C wavefield(V p,Art a,float t,int stage){
    float u=t-2.;
    float fly=sm(5.62,9.98,t);
    float dive=stage==1?sm(2.,5.936,t):1.;
    float eye=mix(.208,.109,dive)-.119*fly;
    float pitch=.059+.282*(1.-dive)-.044*fly;
    float focal=.84;
    float pulse=exp(-5.9*fract(t));
    C col=ink(0x010208)+C(.063,.13,.31)*glow((p+V(-.14,eye))*V(.52,1.87),.398);
    float blue=sm(6.,8.27,t)*sm(10.16,9.16,t);
    float height=p.y+eye;
    if(height>-.076){
        V sea=p;
        sea.y=height;
        V water=V(sea.x,.283)/max(.052f,.092+height);
        V texco=water*V(.15,1.29)+V(.01,t*.14);
        float ridge=fb(a,texco);
        float brush=fb(a,texco*V(.4,3.1));
        float sky=bell((sea.x+.37+.92*(ridge-.5))*4.2);
        C light=mix(SC_water,ink(0xf6faff),sky);
        col+=light*(.067+.65*sm(.59,.84,brush))*(.28+.76*sky)*sm(.8,.13,height)*sm(-.08,.07,height);
    }
    float truck=.227*u+.93*fly+.013*cos(u*2.);
    float phase=t<6.?u*.087:.348+(u-4.)*1.9+.44*sq(u-4.);
    float gust=sm(5.94,8.69,t);
    float fuse=sm(7.92,8.71,t);
    float zoom=1.+.21*fly;
    const int rows=23;
    // A projected ruled surface. Each row is evaluated back to front, including its reflection.
    for(int j=rows;j>=0;j--){
        float id=float(j)+1.-fract(phase);
        float z=.28+.114*id;
        float depth=1./(.32+z*1.38);
        float l=sm(.0,.29,z-.285)*sm(3.01,1.67,z);
        if(l<.001)continue;
        float world=id+phase;
        float b=-eye+pitch/z;
        float baseY=b+.022*sin(world*.407+.88*t);
        float lim=baseY-p.y;
        bool mirror=lim<0.;
        float distance=abs(lim);
        float y=distance*z/(focal*zoom);
        float dl=world*.22;
        float wind=.86*t*SC_wind-.52*z;
        float bend=.271*sin(2.9*y+wind+dl*.8)+.276*cos(y*6.27+dl*.7-wind)*(.41+.35*gust);
        float broad=.57*sin(y*2.4+dl+.65*t)*y;
        float leftright=p.x<0.?-1.:1.;
        float x=p.x*z/(focal*zoom)+truck;
        float actual=x-truck;
        float arc=sm(4.6,6.88,t);
        x-=y*bend+broad+.08*sin(t*2.1-1.7*y+.37*world)*y;
        float interaction=abs(actual)+y*.134;
        float front=mix(1.39,-.48,gust);
        float beat=sm(-.13,.29,u-.11*z)*sm(1.07,.442,u-1.-.14*z);
        float packet=.23+.18*sin((x+world*.021)*4.54-u*1.6)+.16*sin(2.2*x+u*2.72+world*.31);
        float wake=bell((interaction-front)*3.4);
        float f=sm(-.023,.47,u-z*.091);
        float h=.062+.32*beat+packet*.65+.161*cos((x+world*.034)*2.7-1.15*t)+.064*sin(6.*x-t*.86+world*.41);
        h=max(.018f,h)*(.31+.64*f)+.11*exp(-5.8*fract(t-.123*z));
        h*=mix(1.,.18+.82*sm(1.98,2.67,t-.11*z),1.-arc);
        h=mix(h,.156+.245*sm(.045,.53,interaction)+.73*wake+.159*sin(.64*world+actual*4.+t*1.9),arc);
        h*=SC_wave*(1.07-.18*depth);
        float stepWidth=mix(.0158,.0126,dive);
        float idx=x/stepWidth+world*1.37;
        float rnd=h2(V(floor(idx),floor(world+.5)));
        h+=.034*(rnd-.48);
        float film=PX*z/focal;
        float alpha=sm(h+film,h-film,y)*l;
        if(alpha<=0.)continue;
        float fraction=y/h;
        float sky=sin(fraction*3.47+actual*.96+dl*.58+t*1.24);
        float focus=abs((z-1.048)*.004);
        float width=.00094+.00052*rnd;
        float line=abs(fract(idx)-.5)*stepWidth;
        float wire=aa(line-width,film+focus);
        wire*=sat(width*2.18/(film+focus));
        float shine=.38+.25*sky+.48*bell((sky-.52)*13.5)+.86*bell((sky+.94)*9.);
        float brilliance=shine*(.4+1.34*rnd)*(.62+.17*depth+.26*pulse);
        float edge=bell((y-h)*116.);
        float gap=sm(.008,.134,abs(x-truck)-.05);
        float gap2=sm(.012,.115,abs(p.x)-.042);
        alpha*=mix(1.,gap*gap2,arc*(1.-.67*fuse));
        float glimmer=bell((rnd-.94)*110.)*bell((y-h)*43.);
        C silver=mix(SC_filament,ink(0xffffff),sm(.16,.81,brilliance));
        C dye=mix(silver,C(.024,.27,1.69),.83*sm(.26,.91,wake)*arc+.17*sm(.84,1.,fraction));
        C filament=dye*(brilliance+1.6*edge)*wire;
        filament+=C(.82,.91,1.)*glimmer*.71;
        if(mirror){
            float shake=fb(a,V(p.x*.9,p.y*9.+t*.14));
            filament*=C(.22,.28,.52)*sm(.18,.81,shake);
            alpha*=sm(1.12,.063,fraction)*.93;
        }
        col*=1.-alpha*min(.9f,.013+.66*wire);
        col+=alpha*(filament+.008*dye*brilliance);
    }
    float crossing=glow((p+V(0,eye-.031))*V(.38,1.8),.328);
    col+=blue*C(.017,.24,.92)*crossing;
    col+=glint(p+V(0,eye-.03),C(.83,1.1,1.69),.68)*bell((t-8.388)*3.32);
    col+=C(.013,.135,.86)*bell((t-8.4)*1.7)*(bell(p.x*89.)+.24*bell(p.x*17.));
    return col*(1.-.41*dot2(p*V(1.,.79)));
}
C glyphs(V p,Art a,float t){
    float f=sm(10.,13.44,t);
    float finalHeight=fitText(.216,1.48,L_title);
    float h=finalHeight+.024*(1.-f);
    float spin=.52*sq(1.-f);
    V center=V(0,-.034);
    V q=p-center;
    float radial=length(q);
    float instant=sm(10.1,13.39,t-.195*radial);
    V x=rr(q,spin*(.5+2.2*radial));
    x.y+=.49*(1.-f)*sin(x.x*6.76-t*2.16+q.y*1.8);
    x.x+=.189*(1.-f)*cos(x.y*9.22+t*2.1+x.x*1.1);
    float y=sm(10.,13.14,t);
    float dx=.0059;
    float id=floor(x.x/dx+.5);
    float k=hash(id+172.);
    float xx=id*dx;
    float yy=x.y-.274*(1.-instant)*(k-.5);
    float wire=aa(abs(x.x-xx)-.00102);
    float shape=letter(a,V(xx,yy),V(0),h,L_title);
    float target=letter(a,q,V(0),finalHeight,L_title);
    float pen=letter(a,x,V(0),h,L_title);
    float field=0.;
    for(int j=-6;j<=6;j++){
        float off=1./13.;
        field+=letter(a,V(xx,yy+j*.042*(1.-instant)),V(0),h,L_title)*off;
    }
    float a1=sm(12.81,13.44,t);
    float a2=sm(13.47,14.05,t);
    float a3=sm(13.01,13.52,t);
    float pulse=bell((x.x+.793-(t-10.)*.483)*11.);
    C base=ink(0x02050b)+C(.05,.127,.29)*glow(q*V(.73,2.11),.522)*(.34+.58*(1.-a1));
    float waves=length(q*V(.78,1.4))+wig(a,p*V(.38,1.96)+V(0,.032*t))*.037-t*.081;
    float env=sm(.14,.34,radial)*sm(.889,.44,radial);
    base+=C(.128,.271,.56)*env*(.147*sq(sin(waves*51.))+.166*pwr(sin(waves*32.),7.))*(.81+.19*cos(3.*t));
    float fill=pen*y*.25+wire*(.46+1.34*k)*(shape+field*1.38);
    C lettering=mix(C(.5,.76,1.13),C(1.08,1.1,1.23),sm(.23,.9,shape));
    base+=lettering*fill*(1.-a1);
    base+=C(.074,.41,1.12)*pulse*(field*1.62+pen)*(1.-a3);
    base+=C(.033,.32,.86)*glow((q-V(.487*(t-10.)-.777,0))*V(1.42,2.),.43)*(1.-a3);
    base=mix(base,SC_lettering,target*a1);
    base=mix(base,ink(0xb4cce7),letter(a,p,V(0,.198+.026*(1.-a2)),fitText(.041,1.31,L_sub),L_sub)*a2);
    return base;
}
C scene(V p,Art a,constant Frame& c,device const float4* buf){
    float t=max(0.f,c.time);
    float tc=c.nominal;
    if(tc<2.){
        float f=max(0.f,t-.3125);
        V u=rr(p,.087*t);
        C col=pool(u,a,t-.3125,.0);
        if(t<.314){
            float r=mix(.141,.045,pwr(t/.316,1.63));
            col=drop(col,p+V(0,.083*(1.-sm(0.,.313,t))),r);
        }else{
            float extent=sm(.0,.16,f)*sm(.8,.156,f);
            for(int j=0;j<18;j++){
                float b=float(j);
                float k=hash(321.24+b);
                V d=p-unit(b*TAU/18.+.19*k)*(.07+.28*k)*pwr(f,.728);
                float r=.016*(.245+k)*extent;
                if(r>.00024)col=drop(col,d,r);
            }
            float r=.03*sm(.147,.297,f)*sm(.67,.38,f);
            if(r>.00038)col=drop(col,p,r);
        }
        return col;
    }
    if(tc<10.0)return wavefield(p,a,t,tc<6.?1:2);
    if(tc<10.82){
        float w=sm(10.,10.82,t);
        return mix(wavefield(rr(p,w*.39)/(1.+.28*w),a,t,2),glyphs(p,a,t),w);
    }
    return glyphs(p,a,t);
}
