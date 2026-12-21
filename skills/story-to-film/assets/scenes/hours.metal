// ONE THIRD OF AN HOUR. The wedges use the same identity from the calendar to the sum.
float metric(V p,float inner,float outer,float divisions,float w,float px){
    float r=length(p);
    float angle=atan2(p.y,p.x);
    float k=TAU/divisions;
    float d=abs(fract(angle/k+.5)-.5)*k*r;
    return aa(max(max(inner-r,r-outer),d-w),px);
}
C dial(C col,V v,Art a,float r,float f,float px,bool labels){
    float d=length(v)-r;
    if(d>.27*r||f<=0.)return col;
    float angle=atan2(v.y,v.x);
    float l=cos(angle+.97);
    C navy=ink(0x122d4e);
    C ivory=ink(0xfff9ec);
    C base=col;
    base=mix(base,ink(0x724d2f),.21*aa(length(v-V(.057,.081)*r)-r,.193*r)+.119*aa(length(v-V(.018,.025)*r)-r,.056*r));
    C body=ivory-.17*sm(-.012,0.,d)*sat(l);
    body+=C(.04,.06,.09)*cos(angle+.27)*.37;
    base=mix(base,body,aa(d,px));
    float ring=abs(d+.039*r)-.021*r;
    C brass=mix(ink(0x986937),ink(0xf4cf85),.51+.37*l+.226*cos(5.*angle))+.64*pwr(cos(3.*angle+.14),11.);
    base=mix(base,brass,aa(ring,px));
    base=mix(base,ink(0xbe986c),aa(abs(d+.088*r)-.0028*r,px));
    base*=1.-.16*bell((d+.071*r)/(.025*r))*(.54+.42*l);
    float shortTick=metric(v,.815*r,.871*r,60.,.0034*r,px);
    float mainTick=metric(v,.762*r,.876*r,12.,.0099*r,px);
    base=mix(base,navy,max(mainTick,shortTick*.72));
    if(labels){
        for(int j=1;j<=12;j++){
            base=mix(base,navy,letter(a,v,unit(PI/6.*float(j)-PI*.5)*r*.633,.085*r,hrLabels[j-1]));
        }
    }
    return mix(col,base,f);
}
float segment7(V v,float r,float angle,float sweep){
    V dir=unit(angle);
    V end=unit(angle+sweep);
    float cutoff=max(cross2(v,dir),cross2(end,v));
    return max(length(v)-r,cutoff);
}
C wedge(C col,V p,Art a,float r,float angle,float extent,float id,float lifted,float depth,float t){
    if(r<.00007||length(p)>r*1.81||extent<=.0001)return col;
    float d=segment7(p,r,angle,extent);
    float gain=.047+lifted*.165;
    V shift=V(.813,1.051)*r*gain;
    float shadow=segment7(p-shift,r,angle,extent);
    float x=(p.x*.76+p.y*.55)/r;
    float grain=wig(a,(p/r)*.72+id);
    float offset=segment7(p-V(.008,.045)*r,r,angle,extent);
    C bottom=ink(0x043070);
    float blur=.058*r+lifted*.31*r;
    col=mix(col,ink(0x2a3b52),.26*aa(shadow,blur+.26*r));
    col=mix(col,ink(0x132850),.24*aa(shadow,blur));
    col=mix(col,bottom,aa(offset,PX));
    float i=fract(id/3.+.02);
    C lapis=mix(SC_tile,SC_edge,i);
    C enamel=mix(lapis,ink(0x142e87),.22+.39*x+.18*sin(id));
    enamel+=C(.17,.31,.34)*pwr(1.-sat((x+.93)*.55),1.32);
    enamel+=C(.38,.72,.91)*bell((x+.691+.076*sin(t*.94+id))*13.)*.264;
    enamel+=.018*grain+.019*(nt(a,p*1.6).b-.5);
    float bevel=sm(-.039*r,0.,d);
    enamel=mix(enamel,ink(0x2bbeff),bevel*.38);
    enamel+=C(.61,.64,.63)*bell((d+.021*r)/(.016*r))*(.39-.31*x);
    // A white inlaid trim belongs to wedge 01 throughout all five shots.
    float border=abs(d+.047*r)-.011*r;
    if(id==0.){
        enamel=mix(enamel,ink(0xffffff),aa(border-.005*r,PX));
        V stud=p-unit(angle+.5*extent)*r*.817;
        enamel=mix(enamel,ink(0xffdb80),aa(length(stud)-.039*r,PX));
    }
    float seam=1.-.77*aa(abs(d)-.008*r,PX);
    enamel=mix(enamel,ink(0xd9edff),.5*(1.-seam));
    return mix(col,enamel,aa(d,PX));
}
C pin7(C col,V p,float r){
    float d=length(p)/r;
    if(d>=2.5)return col;
    C metal=mix(ink(0xc28144),ink(0xffebb6),sm(.8,-1.,p.y/r));
    metal+=.24*sin(atan2(p.y,p.x)*3.);
    col*=1.-.33*aa(length(p-V(.13,.34)*r)-r,.37*r);
    col=mix(col,ink(0x243041),aa((d-1.19)*r));
    col=mix(col,metal,aa((d-1.)*r));
    col=mix(col,ink(0x1d2a4f),aa((d-.387)*r));
    return col;
}
C scene(V p,Art a,constant Frame& c,device const float4* buf){
    float t=max(0.f,c.time);
    C navy=ink(0x16325a);
    C blue=SC_tile;
    C col=mix(SC_paper,ink(0xe7dac0),.34+.29*p.x+.23*p.y);
    col+=.046*wig(a,p*.8)+.032*(nt(a,p*1.97).b-.5);
    // Slats reflected in the varnished table, outside the counting grid.
    V sun=rr(p+V(.29,-.33+t*.018),-.67);
    float sill=sm(.463,.69,abs(p.x)+.343*abs(p.y));
    float stripes=.63+.32*sin(sun.y*22.+.22*cos(2.*sun.x));
    col*=1.-.11*stripes*sill;
    float open=sm(3.9,4.943,t);
    float second=sm(7.94,9.397,t);
    float grid=sm(11.98,13.31,t);
    float scale=1.-open;
    float dialR=.412;
    V mid=V(0,-.127);
    float sweep=sm(.291,3.089,t)*TAU/3.;
    col=dial(col,p-mid,a,dialR*(1.-.263*open),1.-sm(3.89,4.49,t),PX,true);
    float before=sm(4.77,5.27,t)*sm(8.34,7.995,t);
    float calendar=sm(4.09,4.76,t)*sm(8.798,8.05,t);
    float board=roundbox(p-V(0,-.072),V(.456,.583),.035);
    col=mix(col,ink(0x6f5845),.133*calendar*aa(board-.014,.074));
    col=mix(col,ink(0xfefbf3),calendar*aa(board));
    float title=letter(a,p,V(.004,-.742),.069,L_days);
    col=mix(col,navy,title*before);
    float set=sm(8.12,8.71,t)*sm(12.49,12.,t);
    V join=V(0,-.30);
    col=dial(col,p-join,a,.323,set,PX,false);
    V centers[SC_days];
    float sizes[SC_days], angles[SC_days], lifts[SC_days];
    for(int j=0;j<SC_days;j++){
        float n=float(j);
        constexpr int columns=SC_days==30?5:(SC_days==12?4:6);
        constexpr int rows=SC_days/columns;
        V cell=V((float(j%columns)-.5*(columns-1))*(columns==6?.144:.171),
                 (float(j/columns)-.5*(rows-1))*.182-.074);
        V loc=cell+V(-.019,.026);
        V pos=cell-V(0,.0);
        float dist=roundbox(p-pos,V(columns==6?.068:.077,.082),.013);
        if(calendar>.0&&dist<.031){
            col=mix(col,ink(0xb7ad99),.46*calendar*aa(abs(dist)-.00068));
            col=mix(col,navy,letter(a,p,cell+V(-.049,-.054),.022,dateLabels[j])*calendar);
        }
        float start=4.32+n*SC_day_step;
        float into=sm(start,start+.472,t);
        float nap=sm(7.968,8.951,t);
        int group=j/3,index=j%3;
        float rot=TAU/3.*index;
        V inset=V((float((j-3)%9)-4.)*.0908,(float((j-3)/9)-1.)*.101+.338)+V(-.019,.016);
        float stagger=sm(8.064+index*.475,8.902+index*.475,t);
        float mag=j==0?mix(.232,.073,open):.073*pwr(into,.76);
        V z=j==0?mix(mid,loc,open):loc+V(.012,-.077)*(1.-into);
        float head=-.5*PI;
        float lift=j==0?sin(PI*open):sin(PI*into);
        if(group==0){
            z=mix(z,join,stagger);
            head+=rot*stagger;
            mag=mix(mag,.234,stagger);
            lift+=sin(PI*stagger);
        }else{
            z=mix(z,inset,nap);
            mag=mix(mag,.044,nap);
            head+=.047*sin(n)*nap;
        }
        V finalpos=V((group%2==0?-.16:.16),-.157+(float(group/2)-.5*(SC_days/6-1))*.223);
        float build=group==0?grid:sm(12.188+(group-1)*SC_group_step+.081*index,12.984+(group-1)*SC_group_step+.081*index,t);
        if(group!=0){
            z+=V(.041*cos(n*.67),-.061)*sin(PI*build);
            lift+=sin(PI*build);
        }
        z=mix(z,finalpos,build);head=mix(head,-.5*PI+rot,build);
        mag=mix(mag,.094,build);
        sizes[j]=mag;centers[j]=z;angles[j]=head;lifts[j]=lift;
        if(index==0&&build>.066){
            V track=p-finalpos;
            float dd=length(track);
            col*=1.-.14*build*aa(dd-.099,.018);
            col=mix(col,navy,metric(track,.098,.104,12.,.00089,PX)*build*.92);
        }
    }
    // Recede the other thirds, then the first three are fitted together in front.
    for(int j=SC_days-1;j>=0;j--){
        col=wedge(col,p-centers[j],a,sizes[j],angles[j],j==0?sweep:TAU/3.,float(j),lifts[j],0.,t);
    }
    if(t<4.67){
        V dir=unit(sweep-PI*.5);
        float alpha=sm(4.33,3.942,t);
        V q=p-mid;
        C hand=col;
        float stem=seg(q,-dir*.058,dir*.323);
        hand*=1.-.19*aa(seg(q-V(.004,.007),-dir*.063,dir*.326)-.008,.009);
        hand=mix(hand,ink(0x162843),aa(stem-.0075));
        hand=mix(hand,ink(0xef8a34),aa(seg(q,dir*.255,dir*.35)-.004));
        hand=pin7(hand,q,.019);
        col=mix(col,hand,alpha);
        float type=sm(2.49,3.13,t)*alpha;
        col=mix(col,blue,letter(a,p,V(-.102,.406),.131,L_twenty)*type);
        col=mix(col,navy,letter(a,p,V(.117,.427),.073,L_min)*type);
    }
    col=mix(col,navy,letter(a,p,V(0,.127),.073,L_one)*sm(9.935,10.27,t)*sm(12.35,11.963,t));
    float read=sm(15.64,16.232,t)*sm(17.42,17.14,t);
    col=mix(col,navy,letter(a,p,V(0,.512),.071,L_sum)*read);
    float end=sm(17.37,17.916,t);
    col=mix(col,blue,letter(a,p,V(-.11,.515+.036*(1.-end)),.137,L_total)*end);
    col=mix(col,navy,letter(a,p,V(.116,.542+.036*(1.-end)),.084,L_hour)*end);
    return col;
}
