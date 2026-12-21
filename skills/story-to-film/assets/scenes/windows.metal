// GOODNIGHT, RECEIVED. A dialogue in amber and teal. Only the two signal windows blink.
constant V amberWindow=V(-.306,-.157);
constant V tealWindow=V(.283,-.291);
float nightSwitch(float t,float a,float b){
    return sm(a,a+.049,t)*sm(b+.064,b,t);
}
float amberLight(float t){
    return (1.-nightSwitch(t,1.154,1.548))*(1.-nightSwitch(t,5.316,5.741))*sm(21.433,21.25,t);
}
float tealLight(float t){
    float night1=1.-nightSwitch(t,2.808,3.189);
    float night2=sm(18.421,18.631,t)*(1.-nightSwitch(t-SC_reply_delay,19.405,19.792));
    return t<4.?night1:night2;
}
C rain06(C col,V p,float t,float strength,float size){
    V s=p*V(1.,.43)/size;
    s.x+=.37*s.y;
    s.y-=1.24*t/size;
    V grid=s*17.;
    V cell=floor(grid);
    V q=fract(grid)-.5;
    V n=h22(cell);
    q-=V((n.x-.5)*.86,(n.y-.5)*.37);
    float d=abs(q.x)*.066;
    float h=max(0.f,.131+.27*n.y);
    float k=sm(h,.009,abs(q.y))*bell(d*1411.);
    col+=C(.468,.682,.94)*k*(.23+.49*n.x)*strength*SC_rain;
    return col;
}
C houseLights(V p,Art a,float t){
    float n=fb(a,p*V(.631,1.256)+V(t*.0023,.131));
    C sky=mix(ink(0x101938),ink(0x5777a1),sm(-.991,.273,p.y));
    sky+=C(.234,.206,.338)*n*sm(-.367,-.82,p.y)+C(.161,.109,.157)*glow(p-V(.045,-.319),.355);
    sky+=C(.549,.647,.99)*hot(p-V(-.033,-.513),.146)*(.22+.44*n);
    for(int i=0;i<5;i++){
        float j=float(i);
        V pos=p+V(j*.5487,0);
        float w=.031+.018*j;
        float number=floor(pos.x/w);
        float r=h2(V(number,j));
        float h=-.344+.146*j-.259*r-.178*abs(p.x);
        float x=(fract(pos.x/w)-.5)*w;
        float d=max(-p.y+h,abs(x)-.51*w);
        d=min(d,box(V(x,p.y-h+.027*r),V(.003,.067*r)));
        C tower=mix(ink(0x394e73),ink(0x0d1e3b),j*.221);
        V u=(p+V(.037*j,h))*V(92.-13.*j,69.-8.*j);
        V mark=fract(u)-.5;
        float f=h2(floor(u)+j*.53);
        C tint=mix(ink(0x79aada),ink(0xff925d),sm(.6,.8,r));
        tower+=tint*aa(box(mark,V(.17,.163)),.077)*sm(.714,.792,f)*sm(h,h+.018,p.y)*(.31+.18*r);
        sky=mix(sky,tower,aa(d,.012-.00193*j));
        sky=mix(sky,ink(0x7193be),.188*sm(-.424,.337,p.y));
    }
    // Lanterns at the far end of the street.
    for(int i=0;i<6;i++){
        float f=float(i);
        V q=p-V(-.149+.304*hash(f+5.),.253+.247*hash(f+52.1));
        C hue=mix(ink(0xff9f4b),ink(0x65bbee),hash(f+17.41));
        sky+=hue*(aa(length(q)-.008,.005)+.29*hot(q,.059));
    }
    sky=mix(sky,ink(0x627ca8),sm(.377,.61,p.y)*.43);
    return sky;
}
C vine6(C col,V q,float k,float t,float px,float alpha){
    float d=box(q-V(0,.008),V(.023,.025));
    d=min(d,roundbox(q-V(0,-.014),V(.031,.007),.003));
    for(int i=0;i<7;i++){
        float j=float(i);
        float f=hash(j+31.*k);
        float h=.035+.066*f;
        V dst=V((j-3.)*.014+.008*sin(.73*t+j),-h);
        d=min(d,taper(q,V(0,-.01),dst,.00161,.0003));
        V p=rr(q-dst,.356*(j-3.));
        d=min(d,length(p*V(1.72,.61))-.012);
    }
    return mix(col,ink(0x081325),aa(d,px)*alpha);
}
float wd6(V q,float arch){
    float rect=roundbox(q,V(.102,.113),.003);
    float arc=min(box(q-V(0,.031),V(.094,.109)),length(q+V(0,.074))-.094);
    return mix(rect,arc,arch);
}
C room6(C col,V q,bool blue,float active,Art a,float t,float px){
    float sign6=blue?1.:-1.;
    float lift=blue?.14:.113;
    float arch=blue?1.:0.;
    float d=wd6(q,arch);
    C warm=blue?SC_right:SC_left;
    C lit=mix(warm,C(1.),blue?.47:.37);
    C h=blue?ink(0x163247):ink(0x573340);
    float f=fb(a,q*V(.89,1.227));
    float stone=aa(d-.033,px);
    C frame=ink(0x152038)+C(.19,.254,.36)*(.39+.61*f);
    if(blue&&q.y<-.077)frame*=1.-.36*sm(.419,.487,abs(fract(atan2(q.x,q.y+.074)*3.87)-.5));
    col=mix(col,frame,stone);
    col=mix(col,ink(0x101b31),aa(d-.021,px));
    col+=C(.17,.24,.31)*aa(abs(d-.025)-.0013,px);
    col=mix(col,ink(0x050e22),aa(d-.012,px));
    V lamp=q-V(.033*sign6,-.021);
    float glow6=hot(lamp,.094);
    C interior=mix(h,lit,.49+.29*f+.51*glow6);
    // Pleated curtains are backlit only when this particular room is turned on.
    float curtain=abs(q.x+.007*sin(7.*q.y))-.064-.022*sin(14.*q.y-.6);
    float ripple=.11*sin(q.x*371.+2.8*sin(q.y*9.41));
    interior*=1.-(.24+ripple)*aa(-curtain,px);
    interior*=.66+.36*sm(.143,.014,abs(q.y));
    interior*=1.-.194*aa(abs(q.y-.064)-.003,px);
    float book=step(hash(floor(q.x*72.)),.675);
    interior*=1.-.56*book*aa(box(q-V(-.046,.043),V(.037,.017)),px);
    float shade=box(lamp*V(1.-lamp.y*12.,1.),V(.03,.021));
    float stand=seg(lamp,V(0,.021),V(0,.107))-.0017;
    if(blue){
        shade=max(length(lamp*V(1.,1.46))-.037,lamp.y-.005);
        stand=seg(lamp,V(0,-.17),V(0,-.018))-.0016;
    }
    interior=mix(interior,ink(0xfff2ca)+.11,aa(shade,px));
    interior*=1.-.83*aa(stand,px);
    interior+=warm*.383*glow6;
    C cold=mix(ink(0x040a19),ink(0x12243b),.23+.6*sm(.125,-.118,q.y));
    cold+=C(.06,.117,.161)*bell((q.x+q.y*.41+.051)*43.)*.7;
    C window=mix(cold,interior,active);
    float pane=min(abs(q.x)-.0042,abs(q.y+(blue?.075:.046))-.0046);
    if(blue&&q.y<-.075){
        V z=q+V(0,.075);
        pane=min(pane,abs(z.x*.68+z.y*.73)-.0021);
        pane=min(pane,abs(z.x*.68-z.y*.73)-.0021);
    }
    C grille=ink(0x0b1525)+warm*(.069*active);
    window=mix(window,grille,aa(pane,px));
    for(int j=0;j<8;j++){
        float x=hash(float(j)*361.+.31)-.5;
        float d6=abs(q.x-.22*x+.00086*sin(q.y*117.+float(j)));
        float trail=sm(.0,.14,fract(q.y*2.+x*4.57-t*.174));
        window+=C(.29,.47,.54)*aa(d6-.00027,px)*.34*trail;
    }
    col=mix(col,window,aa(d,px));
    col+=warm*active*(.43*exp(-abs(d)*50.)+.256*hot(q,.123));
    if(!blue){
        float slat=abs(fract(q.y*109.)-.5);
        V v=V(abs(q.x)-.15,q.y);
        float shutter=box(v,V(.025,.132));
        col=mix(col,ink(0x101b37)*(.872+.322*sm(.13,.36,slat)),aa(shutter,px));
        col+=warm*.23*active*aa(shutter,px)*sm(.026,-.023,v.x);
    }
    float slab=box(q-V(0,lift+.019),V(.146,.014));
    slab=min(slab,box(q-V(0,lift+.036),V(.137,.006)));
    col=mix(col,ink(0x0b1024),aa(slab,px));
    col+=C(.268,.411,.554)*aa(abs(q.y-lift-.007)-.0016,px)*step(abs(q.x),.144);
    col+=warm*.71*active*aa(abs(q.y-lift-.009)-.0025,px)*sm(.136,.0,abs(q.x));
    if(!blue)col=vine6(col,q-V(-.059,lift-.025),1.,t,px,1.);
    else{
        float y=lift-.067;
        float iron=roundbox(q-V(0,y),V(.135,.003),.002);
        iron=min(iron,box(q-V(.0,y+.042),V(.136,.00121)));
        float x=abs(fract(q.x/.018+.5)-.5)*.018;
        iron=min(iron,max(max(abs(q.x)-.13,x-.00126),abs(q.y-y-.038)-.042));
        col=mix(col,grille,aa(iron,px));
        col=vine6(col,q-V(.077,lift-.022),5.,t,px,.967);
    }
    col+=warm*active*.25*glow(q,.216);
    return col;
}
C building6(C col,V p,bool blue,float live,float t,Art a,float px){
    V decor=blue?tealWindow:amberWindow;
    V q=p-decor;
    float x=blue?p.x:-p.x;
    float edge=blue?.086:.105;
    float side=x-edge;
    float roof=(blue?-.659:-.557)-.354*side;
    float base=.465+.326*side;
    float mask=max(max(roof-p.y,p.y-base),-side);
    if(mask>.176)return col;
    float y=p.y;
    float ridge=abs(x-edge);
    V bricks=V(x*13.6,(y+side*.118)*31.7);
    bricks.x+=.49*floor(bricks.y);
    V seams=abs(fract(bricks)-.5);
    float mortar=sm(.432,.5,max(seams.x,seams.y));
    float face=sm(.040,.041,side);
    float dirt=fb(a,p*V(6.,1.476))*.6+.32*fn(a,p*4.31);
    C wall=mix(ink(0x213056),ink(0x191735),(.54+.36*(blue?-1.:1.)));
    wall+=C(.061,.072,.095)*(dirt+.13*h2(floor(bricks)));
    wall*=.88+.14*face-.122*mortar;
    wall+=C(.118,.19,.22)*bell(side*44.);
    wall+=C(.051,.069,.139)*sm(.173,.0,y-roof);
    wall*=.53+.47*sm(.014,.187,y-roof);
    float band=abs(fract((q.y+.205)/.386)-.5);
    wall*=1.-.376*sm(.416,.444,band);
    wall+=C(.108,.17,.215)*sm(.44,.453,band)*sm(.472,.463,band);
    float pipe=min(abs(side-.029),abs(side-.437));
    wall=mix(wall,ink(0x0a1025)+C(.119,.184,.27)*bell(pipe*218.),aa(pipe-.008,px));
    wall=mix(wall,ink(0x132038),aa(box(V(pipe,fract((y+.02)*5.)-.5),V(.013,.017)),px));
    for(int j=-1;j<=2;j++){
        if(j==0)continue;
        V v=q-V(0,.387*float(j));
        float w=max(abs(v.x)-.08,abs(v.y)-.109);
        if(w>.062||v.y<-.168)continue;
        float f=hash(float(j)*242.7+(blue?71.:17.));
        float win=box(v,V(.078,.102));
        wall=mix(wall,ink(0x0d142b),aa(win-.012,px));
        float curl=sm(.096,.021,abs(v.x));
        C soft=mix(ink(0x0a1426),ink(0x68a7bf),f*.556);
        if((blue&&j==2)||(!blue&&j==1))soft=ink(0xc68660)*.48;
        soft*=.796+.177*curl+.107*sin(v.x*176.);
        float trim=min(abs(v.x)-.003,abs(v.y+.029)-.0031);
        wall=mix(wall,soft,aa(max(-trim,win),px));
        wall=mix(wall,ink(0x0a1326),aa(box(v-V(0,.117),V(.107,.009)),px));
    }
    if(blue){
        for(int j=0;j<5;j++){
            float step=sm(13.336+.877*j,13.637+.877*j,t);
            V lamp=p-V(.461,.353-float(j)*.157);
            float d=roundbox(lamp,V(.025,.038),.004);
            C gold=ink(0xffbc6c);
            wall=mix(wall,ink(0x060d20),aa(d-.007,px));
            wall=mix(wall,mix(ink(0x172237),gold,step*.86),aa(d,px));
            wall*=1.-.72*aa(box(lamp,V(.025,.0018)),px);
            wall+=gold*step*(.36*hot(lamp,.052)+.366*glow(lamp,.029));
        }
    }
    float skirt=sm(base-.054,base-.019,p.y);wall*=1.-.76*skirt;
    wall+=C(.211,.296,.419)*bell((p.y-base+.027)*276.);
    wall=room6(wall,q,blue,live,a,t,px);
    col=mix(col,wall,aa(mask,px));
    float roofLine=max(abs(p.y-roof)-.017,-.033-side);
    col=mix(col,ink(0x090f22),aa(roofLine,px));
    col+=C(.226,.285,.346)*aa(abs(p.y-roof+.018)-.0016,px)*sm(-.036,-.021,side);
    V tv=V(side-.089,p.y-roof);
    float wire=seg(tv,V(.0,-.01),V(.0,-.137))-.0024;
    wire=min(wire,seg(tv,V(-.071,-.106),V(.061,-.096))-.0019);
    wire=min(wire,seg(tv,V(-.061,-.081),V(.029,-.073))-.0016);
    col=mix(col,ink(0x0c1226),aa(wire,px));
    float sign=blue?1.:-1.;
    C signal=blue?SC_right:SC_left;
    col+=signal*.205*live*glow((p-decor)*V(1.,1.1),.226);
    return col;
}

float cable6(float x){return .067+.053*(1.-sq(x/.258))-.08*x;}
C laundry6(C col,V p,float t,float px){
    if(abs(p.x)>.266)return col;
    float line=cable6(p.x);
    C cold=ink(0x070e1c);
    col=mix(col,cold,aa(abs(p.y-line)-.00136,px));
    for(int j=0;j<5;j++){
        float pos=.076*float(j)-.154;
        V q=p-V(pos,cable6(pos));
        q.x+=q.y*(.075+.079*sin(t*3.14+float(j)));
        float pin=box(V(abs(q.x),q.y)-V(.018,.003),V(.0026,.008));
        col=mix(col,ink(0x090b1a),aa(pin,px));
        if(t>=4.)continue;
        float h=.041+.009*hash(j*31.618);
        float d=box(q-V(0,h),V(.026,h));
        if(j==1||j==3){
            d=min(d,box(rr(V(abs(q.x),q.y)-V(.026,.019),-.43),V(.009,.019)));
            d=max(d,.009-length(q));
        }
        C cloth=mix(ink(0x121528),ink(0x9297af),hash(j*133.41));
        cloth*=.983+.16*sin(314.*q.x+t*.485);
        col=mix(col,cloth,aa(d,px));
    }
    return col;
}
C alley6(V q,Art a,float t,float px){
    float left=amberLight(t),right=tealLight(t);
    C col=houseLights(q,a,t);
    float street=.453;
    float h=q.y-street;
    if(h>.0){
        V v=V(q.x*1.57,.919)/(h+.201);
        float wet=wig(a,v*V(.472,.61))+.224*wig(a,V(q.x*8.,q.y*57.));
        float water=wig(a,q*V(2.1,27.)+.097*t);
        float u=q.x+.071*wet+.023*water;
        C asphalt=mix(ink(0x2c4973),ink(0x060c20),sm(.0,.398,h));
        asphalt+=SC_left*.84*bell((u+.187)*13.)*(.156+.195*left);
        asphalt+=SC_right*.95*bell((u-.218)*13.)*(.091+.181*right);
        asphalt+=ink(0xb1c8dd)*bell(u*31.)*sm(.332,.0,h)*.45;
        float strips=abs(fract((h+.27*sq(h))*13.+.079*wet)-.5);
        asphalt*=.77+.351*sm(.041,.106,strips)+.451*wet+.35*water;
        V puddle=q*V(6.3,14.73);float blip=fract(t*1.11+h2(floor(puddle))*26.);
        V u0=fract(puddle)-.5;
        float ring=length(u0*V(.76,1.09))-.34*sqrt(blip);
        asphalt+=C(.43,.59,.81)*pwr(1.-blip,1.33)*bell(ring*67.)*sm(.1,.41,abs(u0.y));
        asphalt+=C(.16,.33,.51)*.24*sm(.53,.82,fb(a,puddle*.24));
        col=mix(col,asphalt,sm(.0,.047,h));
    }
    col=building6(col,q,false,left,t,a,px);
    col=building6(col,q,true,right,t,a,px);
    col=laundry6(col,q,t,px);
    for(int i=0;i<3;i++){
        float j=float(i);
        float y=-.584+.026*j+.22*sq(.39)-(.59-.09*j)*sq(q.x+.076*j)+q.x*.079*j;
        col=mix(col,ink(0x060d1e),aa(abs(q.y-y)-.00127,px));
    }
    // Lamp, roof reflections and a row of slate paving.
    V p=q-V(-.161,.239);
    float post=seg(p,V(-.051,-.016),V(-.051,.429))-.005;
    post=min(post,seg(p,V(-.051,-.013),V(.002,-.013))-.003);
    post=min(post,tri(p,V(-.051,.043),V(-.051,-.011),V(.019,-.014)));
    post=min(post,seg(p,V(-.036,-.011),V(.029,-.011))-.006);
    post=min(post,box(p-V(-.051,.41),V(.016,.044)));
    col=mix(col,ink(0x0a0e1d),aa(post,px));
    float glass=roundbox(p-V(0,.01),V(.019,.023),.005);
    col=mix(col,ink(0xffd996),aa(glass,px));
    col+=ink(0xf78a32)*(.51*hot(p,.066)+hot(p,.021));
    col+=ink(0x8c591d)*glow((p-V(0,.174))*V(1.,.38),.086)*.227;
    col+=ink(0x557da8)*.138*bell((q.y-.423)*8.);
    col=rain06(col,q,t,.326,.59);
    col=rain06(col,q+V(.18,-.03),t,.422,1.27);
    return col;
}
V glassDrop(V p,float t,float seed,thread float& glitter){
    V grid=V(7.41,2.61)*seed;
    V uv=p*grid;
    float x=floor(uv.x);
    float k=hash(x+12.141*seed);
    float time=t*(.38+1.06*k);
    uv.y-=time+.083*sin(2.*time+k*17.)+.191*sin(4.*time-3.42*x);
    V id=floor(uv);
    V v=fract(uv)-.5;
    V n=h22(id+seed);
    float w=.038+.127*n.x;
    v.x-=.58*(n.y-.5)+.066*sin(p.y*12.2+k*37.);
    v.y*=2.23;
    V pt=v/w;
    float d=length(pt);
    float trail=sm(.195,.0,abs(pt.x))*sm(-.23,-1.,pt.y)*sm(-6.7,-2.,pt.y);
    float light=glow(pt-V(-.386,-.46),.216)*.53+.171*bell((d-.86)*10.);
    glitter+=light+.081*trail;
    return (pt*sm(1.,.53,d)*.031+V(trail*.0051,0.))*n.y;
}
C scene(V p,Art a,constant Frame& c,device const float4* buf){
    float t=max(0.f,c.time),tc=c.nominal;
    float zoom=1.;V center=V(0);
    float wait=0.;
    if(tc>=4.&&tc<9.){
        zoom=1.089+.04*sm(4.,9.,t);center=V(-.004,-.043);
    }else if(tc>=9.&&tc<13.){
        float toward=sm(8.734,13.744,t);
        zoom=1.546+1.432*toward;
        center=mix(V(.174,-.119),tealWindow,toward);
        wait=sm(8.884,9.277,t);
    }else if(tc>=13.&&tc<18.){
        float rise=sm(13.006,17.794,t);
        center=V(.303-.007*rise,.102-.218*rise);
        zoom=1.607+.29*rise;
    }
    float sparkle=0.;
    V distortion=V(0);
    if(wait>.0){
        distortion=glassDrop(p+V(.172,.31),t,1.,sparkle);
        distortion+=glassDrop(p+V(.244,.913),t*.47,2.27,sparkle);
    }
    V q=(p+distortion)/zoom+center;
    C col=alley6(q,a,t,PX/zoom);
    if(wait>.0){
        col+=C(.68,.81,1.)*sparkle;
        col+=C(.827,.329,.105)*hot(p-V(-.572,.204),.216)*.49;
        col+=C(.184,.261,.349)*glow(p+V(.42,.32),.69)*.23;
        col=mix(col,ink(0x0c0a11),sm(-.311,-.49,p.x-.032*sm(9.,13.,t)));
        col+=C(.486,.192,.075)*bell((p.x+.409)*23.)*.282;
    }else col=rain06(col,p*.731+V(.57,-.316),t,.428,1.88);
    col*=C(.97,.99,1.)*(1.-.31*dot2(p*V(1.19,.97)));
    return col;
}
