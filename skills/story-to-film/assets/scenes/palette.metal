// THE THREE COLOURS. All colour values are read from the unmodified photograph on the GPU.
constant V side=V(.612,.612*1402./1122.);
constant V src=V(-.455,.010);
constant V dst=V(.455,.010);
constant V photoSize=V(1122,1402);
V point3(int j){return j==0?pick0:(j==1?pick1:pick2);}
V pin3(int j){return src+(point3(j)/photoSize-.5)*side;}
V chip3(int j){return V(0.,-.19+.181*float(j));}
C sourceColor(Art a,V xy){return tex(a,V(1120.,16.)+clamp(xy,V(.51),photoSize-.51));}
C picked(Art a,int j){return sourceColor(a,point3(j));}
C icon3(C col,V p,float alpha){
    V a=V(.0,.0),b=V(.004,.049),c=V(.034,.032);
    float arrow=tri(p,a,b,c);
    arrow=min(arrow,seg(p,V(.013,.027),V(.026,.051))-.005);
    col=mix(col,ink(0x101217),.46*aa(arrow-.005,.013)*alpha);
    col=mix(col,ink(0xffffff),aa(arrow-.0023)*alpha);
    return mix(col,ink(0x13161b),aa(arrow)*alpha);
}
V tip3(float t){
    V p=V(-.636,.204);
    p=mix(p,pin3(0),sm(1.23,3.381,t));
    p=mix(p,pin3(1),sm(6.222,7.671,t));
    p=mix(p,pin3(2),sm(8.84,10.119,t));
    p=mix(p,chip3(1),sm(11.399,12.16,t));
    p=mix(p,dst+V(-.21,.243),sm(12.234,13.196,t));
    p=mix(p,chip3(0),sm(13.34,13.86,t));
    p=mix(p,dst+V(.0,.113),sm(13.978,14.831,t));
    p=mix(p,chip3(2),sm(14.976,15.57,t));
    p=mix(p,dst+V(.057,-.216),sm(15.726,16.641,t));
    p=mix(p,dst+V(.29,.046),sm(16.73,17.321,t));
    return p;
}
float click3(int i){return i==0?5.366:(i==1?8.259:10.892);}
float left3(int i){return i==0?13.978:(i==1?12.234:15.726);}
float right3(int i){return i==0?14.831:(i==1?13.196:16.641);}
V land3(int i){return i==0?dst+V(.0,.113):(i==1?dst+V(-.21,.243):dst+V(.057,-.216));}
C scene(V p,Art a,constant Frame& c,device const float4* buf){
    float t=max(c.time,0.f),tc=c.nominal;
    C carbon=ink(0x1a1b21),gray=ink(0x62646d),paper=ink(0xf7f7f7);
    float opening=sm(.0,.792,t);
    float shrink=sm(16.98,17.91,t);
    V tip=tip3(t);
    float select=sm(2.71,3.162,t)*sm(11.719,11.369,t);
    float camera=sm(2.82,4.166,t)*sm(6.453,5.446,t)+sm(6.839,7.571,t)*sm(8.841,8.289,t)+sm(9.175,10.169,t)*sm(11.673,10.947,t);
    float zoom=1.+.476*camera;
    V frame=p;
    V track=V(tip.x-.123,-.096);
    p=p/zoom+track*(1.-1./zoom);
    C col=mix(ink(0xf3f4f5),ink(0xe8e9eb),.41+.2*p.x+.21*p.y);
    float d=box(p-src,side*.5);
    float e=box(p-dst,side*.5);
    for(int j=0;j<2;j++){
        V u=p-(j==0?src:dst);
        col=mix(col,ink(0x586677),.169*aa(box(u-V(.0,.021),side*.5),.076)+.082*aa(box(u-V(.0,.008),side*.5),.019));
    }
    float bg=sm(13.19,13.465,t);
    float disk=sm(14.832,15.078,t);
    float type=sm(16.643,16.912,t);
    C thermal=picked(a,0),navy=picked(a,1),shell=picked(a,2);
    C poster=mix(ink(0xe0e0e2),navy,bg);
    C label=ink(0x81838a);
    label=mix(label,shell,type);
    V tx=p-dst;
    float headline=letter(a,tx,V(0.,-.213),fitText(.109,.54,L_poster),L_poster);
    float circle=length(tx-V(0,.113))-.178;
    poster=mix(poster,ink(0x9799a1),aa(abs(circle)-.00174));
    poster=mix(poster,thermal,disk*aa(circle-.0018));
    poster=mix(poster,label,headline);
    col=mix(col,poster,aa(e));
    if(d<PX){
        V pt=((p-src)/side+.5)*photoSize;
        C original=tex(a,V(1120.,16.)+clamp(pt,V(.51),photoSize-.51),max(.0f,log2(1833.*PX/zoom)-.15));
        col=mix(col,original,aa(d));
    }
    float lines=sm(.08,.45,t);
    float leftlabel=letter(a,p,V(src.x-side.x*.5+.038,-.423),.028,L_source);
    float rightlabel=letter(a,p,V(dst.x-side.x*.5+.039,-.423),.028,L_result);
    col=mix(col,carbon,lines*(leftlabel+rightlabel));
    col=mix(col,gray,letter(a,p,V(.695,-.423),.023,L_mode)*lines);
    // The tool indicator is a tiny, monochrome nib until the first pick.
    V tool=p-V(.0,-.307);
    float toolmask=aa(roundbox(tool,V(.092,.032),.032));
    col=mix(col,carbon,toolmask*(1.-shrink));
    col=mix(col,paper,(1.-shrink)*letter(a,tool,V(.018,.0),.023,t<11.71?L_copy:L_paint));
    V nib=rr(tool+V(t<11.71?.033:.053,0),PI*.24);
    float nibD=min(roundbox(nib,V(.004,.013),.003),box(nib-V(0,-.005),V(.008,.002)));
    nibD=min(nibD,length(nib-V(.0,.016))-.0024);
    col=mix(col,paper,aa(nibD)*(1.-shrink));
    for(int i=0;i<3;i++){
        V from=pin3(i);
        float start=click3(i);
        C color=picked(a,i);
        float appear=sm(start,start+.173,t);
        float arrived=sm(start+.208,start+.826,t);
        V home=chip3(i);
        V dot=mix(from,home,arrived);
        dot.y-=.078*sin(PI*arrived);
        float rad=length(p-dot);
        float size=.041*(1.-.15*shrink)*appear*(1.+.213*sin(PI*arrived));
        float inside=sm(start+.75,start+.959,t);
        if(appear>0.){
            float touch=sm(left3(i)-.226,left3(i),t)*sm(left3(i)+.28,left3(i)+.097,t);
            col=mix(col,carbon,.173*aa(length(p-dot-V(.001,.004))-size,.017));
            col=mix(col,paper,aa(rad-size-.0041*appear));
            col=mix(col,color,aa(rad-size));
            col=mix(col,carbon,aa(abs(rad-(size+.011))-.00102)*touch);
            float4 code=i==0?L_rgb0:(i==1?L_rgb1:L_rgb2);
            col=mix(col,carbon,letter(a,p,home+V(.0,.072),.022,code)*inside);
            float ring=length(p-from);
            float mark=sm(17.41,17.02,t)*sm(start+.35,start+.61,t);
            col=mix(col,ink(0x000000),aa(ring-.0099)*mark*.66);
            col=mix(col,ink(0xffffff),aa(ring-.0082)*mark);
            col=mix(col,color,aa(ring-.0051)*mark);
        }
        float drag=sm(left3(i)-.05,left3(i)+.19,t)*sm(right3(i)+.031,right3(i)-.11,t);
        float u=ramp(left3(i),right3(i),t);
        if(drag>.0){
            V trail=tip-V(.018,-.023);
            float halo=length(p-trail);
            col=mix(col,carbon,.18*aa(halo-.054,.021));
            col=mix(col,paper,aa(halo-.044*drag));
            col=mix(col,color,aa(halo-.04*drag));
            float outline=i==0?abs(circle):(i==1?abs(e):abs(roundbox(tx-V(.0,-.213),V(.269,.076),.008)));
            col=mix(col,color,aa(outline-.002)*drag*sm(.623,.797,u));
        }
        float effect=ramp(right3(i),right3(i)+.484,t);
        float wave=abs(length(p-land3(i))-.146*sqrt(effect));
        col=mix(col,shell,aa(wave-.0018)*sin(PI*effect)*.54);
    }
    float lens=0.;
    for(int i=0;i<3;i++){
        lens+=sm(click3(i)-(i==0?2.34:1.051),click3(i)-(i==0?1.93:.671),t)*sm(click3(i)+.312,click3(i)+.121,t);
    }
    if(lens>.001){
        V q=tip;
        V locus=q+V(.092,q.y>.0?-.119:.119);
        V k=p-locus;
        float r=.115*lens;
        float d=length(k);
        V offset=((q-src)/side+.5)*photoSize;
        V pixel=k/.0122;
        V texel=floor(pixel+.5)+floor(offset)+.5;
        C sample=sourceColor(a,texel);
        V grid=abs(fract(pixel+.5)-.5);
        sample=mix(sample,C(1.),.29*sm(.426,.494,max(grid.x,grid.y)));
        float sampleBox=abs(box(pixel,V(.5)));
        sample=mix(sample,carbon,aa(sampleBox-.14,.117));
        sample=mix(sample,paper,aa(sampleBox-.065,.098));
        float stem=seg(p,q,locus)-.003;
        col=mix(col,carbon,aa(stem-.002)*.63);
        col=mix(col,paper,aa(stem)*.94);
        col=mix(col,carbon,.37*aa(length(k-V(.006,.012))-r,.048));
        col=mix(col,carbon,aa(d-r-.0063));
        col=mix(col,paper,aa(d-r-.0049));
        col=mix(col,sample,aa(d-r));
    }
    if(select>.0){
        V origin=p-tip;
        float reticle=abs(length(origin)-.014)-.0014;
        reticle=min(reticle,abs(box(origin,V(.00088,.022))));
        reticle=min(reticle,abs(box(origin,V(.022,.00088))));
        col=mix(col,carbon,.82*aa(reticle-.0015)*select);
        col=mix(col,paper,aa(reticle)*select);
    }
    col=icon3(col,p-tip,sm(.54,1.07,t)*sm(17.274,16.96,t)*(1.-select));
    return col;
}
