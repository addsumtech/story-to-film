// Procedural shots. No baked video, user recordings, fonts or network requests.
// Scene units use a short side of 1000. Pixel buffers keep the requested aspect.
const StoryToFilmTransitions = (() => {
  const {sin, cos, PI, min, max, hypot, round} = Math;
  const tau = 2*PI;
  const rgb = hex => hex.slice(1).match(/../g).map(v => parseInt(v,16)/255);
  // Side projection of the two paths from the original ray integration (8° elevation).
  // Samples at x = -14…25, one gravitational radius apart. The diagram is not to scale.
  const paths = [
    [0,.900,1.784,2.647,3.482,4.281,5.036,5.740,6.388,6.976,7.504,7.975,8.392,8.760,
      9.086,9.376,9.635,9.870,10.084,10.282,10.468,10.644,10.813,10.976,11.134,11.289,
      11.441,11.590,11.738,11.885,12.031,12.176,12.320,12.463,12.606,12.749,12.892,13.034,13.176,13.317],
    [0,-.723,-1.437,-2.140,-2.826,-3.491,-4.126,-4.724,-5.274,-5.770,-6.205,-6.574,-6.877,
      -7.116,-7.293,-7.414,-7.485,-7.512,-7.503,-7.464,-7.401,-7.320,-7.225,-7.119,-7.005,
      -6.885,-6.761,-6.633,-6.502,-6.369,-6.235,-6.099,-5.963,-5.826,-5.688,-5.550,-5.411,-5.273,-5.133,-4.994]
  ];
  function board(w, h) {
    const el = document.createElement("canvas");
    el.width = round(w); el.height = round(h);
    return el;
  }
  function place(c, src, left, top, w, h, fit = false) {
    const sw = src.naturalWidth || src.width, sh = src.naturalHeight || src.height;
    const s = (fit ? min : max)(w/sw, h/sh);
    c.save();
    c.beginPath(); c.rect(left, top, w, h); c.clip();
    c.drawImage(src, left+(w-sw*s)/2, top+(h-sh*s)/2, sw*s, sh*s);
    c.restore();
  }
  function mount(id, {c, w, h, media, p}, tools) {
    const {mix, clamp, ease, noise, fill, circle, halo, gradient, type, sans, rule} = tools;
    if (p.video || p.audio) throw Error("请先用 motion.mjs 提取视频画格或音量。");
    const frames = (p.images || []).map((_,i) => media["frame"+i]);
    if (frames.some(x => !x) || ["before","after","image"].some(key => p[key] && !media[key]))
      throw Error("缺少图片。请在动效库中选择本机文件，或用 motion.mjs 生成工程。");
    const gl = MotionOptics();
    const W=c.canvas.width, H=c.canvas.height, scale=W/w, x=w/2, y=h/2;
    const tall = h>w, screen = [w,h], length = hypot(x,y);
    const paint = (img, dx=0, dy=0) => c.drawImage(img, dx, dy, w, h);
    const smooth = (a,b,t) => {
      const v=clamp((t-a)/(b-a));
      return v*v*(3-2*v);
    };
    function opacity(a, draw) {
      if (a <= 0) return;
      c.save(); c.globalAlpha *= min(1,a); draw(); c.restore();
    }
    function aperture(cx, cy, r) {
      c.beginPath(); c.arc(cx,cy,max(.01,r),0,tau); c.clip();
    }
    function glint(cx,cy,k,alpha) {
      opacity(alpha, () => {
        c.globalCompositeOperation="lighter";
        halo(c,cx,cy,164*k,"#ff8d3957");
        halo(c,cx,cy,264*k,"#ffc87891",.024);
        halo(c,cx,cy,42*k,"#fff0bdc0");
        halo(c,cx,cy,78*k,"#ffd0a28f",.13);
        circle(c,cx,cy,4*k,"#fffbe7");
      });
    }
    function space(t) {
      fill(c,"#02091d",0,0,w,h);
      halo(c,x,y,length*1.12,"#1c3f77c0",1.1);
      halo(c,x*.76,y*.92,538,"#a6a5b82d");
      halo(c,x*1.22,y*1.11,584,"#10448032");
      for (let i=0; i<round(w*h/1170); i++) {
        const z=noise(i*4+1), r=.36+1.12*z**6;
        const px=(noise(i*4+2)*(w+22)+z*5*t)%(w+22)-11;
        const py=(noise(i*4+3)*(h+22)+3*z*t)%(h+22)-11;
        c.globalAlpha=.085+(.41+.12*sin(i+t*1.6))*noise(i*4+4)**2;
        circle(c,px,py,r,i%7 ? "#b9d6ff" : "#ffdcac");
        if (i%79===0) halo(c,px,py,7,"#aabfff69");
      }
      c.globalAlpha=1;
    }
    function ring({k=17.15, angle=90, time=12, sky=.22, power=.60, ...etc}={}) {
      paint(gl.disk(W,H,{k,angle,time,sky,power,...etc}));
    }
    function portal({title, mark, subtitle, label, reverse}=p) {
      c.save();
      const i=title.indexOf(mark), left=title.slice(0,i), right=title.slice(i+mark.length);
      const measure=(s,size) => {
        c.font="750 "+size+"px "+sans;
        c.letterSpacing=-.043*size+"px";
        return c.measureText(s).width;
      };
      const titleWidth=min(w*.79, tall ? 860 : 980);
      const sz=min(tall?324:345, titleWidth*300/(measure(left,300)+measure(right,300)+201));
      const l=measure(left,sz), r=measure(right,sz);
      const cx=x+(l-r)/2, cy=y-(subtitle ? .42 : 0)*sz;
      const subSize=min(.8*sz, titleWidth*200/max(1,measure(subtitle,200)));
      c.restore();
      const draw = v => {
        const u=reverse?1-v:v, z=ease(.22,.80,u), drift=smooth(0,.48,u);
        const X=mix(x-38*drift,cx,z), Y=mix(y+25*drift,cy,z);
        ring({x:X/w, y:Y/h, k:mix(47-9*drift,.0286*sz,z),
          angle:mix(10.8-5.4*drift,69+5*sin(u*6.8),z),
          roll:mix(18-24*drift,15+4*cos(u*5.2),z), sky:mix(.34-.42*drift,-.23,z),
          time:8+3.95*u, power:mix(.52,.64,z)});
        opacity(z, () => {
          const g=c.createRadialGradient(X,Y,.12*sz,X,Y,950);
          g.addColorStop(0,"#04081a00"); g.addColorStop(.32,"#071431a1"); g.addColorStop(1,"#030a19f1");
          fill(c,g,0,0,w,h);
          halo(c,x+260,cy+50,566,"#2a6bb538");
          halo(c,x-267,cy-78,500,"#4584bd33");
          halo(c,cx,cy,298,"#fa872312");
        });
        opacity(smooth(.25,.86,z), () => {
          const zoom=1+7*(1-z)**2;
          c.translate(X,Y); c.scale(zoom,zoom);
          const sweep=titleWidth*(smooth(.60,.995,u)*1.85-.95)+x-cx;
          function word(s,xx,yy,size,align) {
            c.save();
            c.font="750 "+size+"px "+sans;
            c.letterSpacing=-.043*size+"px"; c.textAlign=align; c.textBaseline="alphabetic";
            c.shadowColor="#030814cb"; c.shadowBlur=16*scale;
            c.fillStyle="#111b34"; c.fillText(s,xx,yy+5);
            c.shadowBlur=0; c.fillStyle="#f7fbff"; c.fillText(s,xx,yy-1.5);
            c.fillStyle=gradient(c,yy-size*.82,size*.9,["#f7fbff","#d7e4ff","#9caed1"]);
            c.fillText(s,xx,yy);
            const warm=c.createRadialGradient(0,0,sz*.21,0,0,sz*.73);
            warm.addColorStop(0,"#fff4d5"); warm.addColorStop(.45,"#ffd391bd"); warm.addColorStop(1,"#ffdbac00");
            c.fillStyle=warm; c.fillText(s,xx,yy);
            const g=c.createLinearGradient(sweep-175,0,sweep+175,-94);
            g.addColorStop(0,"#fff0"); g.addColorStop(.5,"#ffffff98"); g.addColorStop(1,"#fff0");
            c.fillStyle=g; c.fillText(s,xx,yy); c.restore();
          }
          word(left,-.33*sz,.284*sz,sz,"right");
          word(right,.33*sz,.284*sz,sz,"left");
          const sub=smooth(.62,.97,z);
          opacity(sub,()=>word(subtitle,x-cx,.43*sz+subSize*.82+42*(1-sub),subSize,"center"));
          opacity(smooth(.82,1,z),()=>type(c,label,min(54,sz*.24),x-cx,-sz*.74,"#ffd8a8",
            {weight:600,tracking:4,max:titleWidth}));
        });
      };
      draw.anchor=[cx,cy];
      return draw;
    }

    // Demo exposures are generated from the same disk as the opening. No source video is bundled.
    function proof(i, width, height) {
      if (i%8===7) {
        const q=board(width,height), g=q.getContext("2d");
        fill(g,"#060a19",0,0,width,height);
        diagram(g,width,height,.79,"#58dfff");
        return q;
      }
      const [angle,k,roll,blue] = [
        [7,44,14,0], [27,34,-12,0], [8,40,3,1], [7,50,13,0],
        [9,56,-7,1], [6,61,-8,0], [82,27,0,0]
      ][i%8];
      return gl.disk(width,height,{angle,k,roll,blue,time:4.4+i*1.73,dim:.61*blue,power:.6});
    }
    function ribbon() {
      const atlas=board(3072,864), a=atlas.getContext("2d");
      fill(a,"#090914",0,0,3072,864);
      for (let i=0; i<8; i++) {
        const src=frames.length ? frames[i%frames.length] : proof(i,768,432);
        place(a,src,(i%4)*768,(i>>2)*432,768,432);
      }
      const rim=rgb(p.rim);
      // Only the sample film starts in the sample title. Custom media opens on its first exposure.
      const lead=frames.length ? null : portal(shots.portal.props);
      const [ax,ay]=lead?.anchor || [x,y];
      // Sample a short shutter on the fast entry and exit. Hold the fold, not the film.
      const layer=board(W,H), shutter=layer.getContext("2d");
      return u => {
        const open=ease(0,.226,u);
        if (open<1) {
          if (lead) lead(1);
          else place(c,frames[0],0,0,w,h);
          if (open===0) return;
          c.save();
          aperture(ax,ay,open*(length+hypot(ax-x,ay)+12));
        }
        space(3.8*u);
        const samples = u<.49 || u>.76 ? 5 : 1;
        shutter.clearRect(0,0,W,H);
        shutter.globalCompositeOperation="lighter"; shutter.globalAlpha=1/samples;
        for (let j=0; j<samples; j++) {
          const v=clamp(u+((j+.5)/samples-.5)*.0045);
          const enter=ease(0,.32,v), turn=smooth(.064,.49,v), depart=ease(.76,1,v);
          const t=6.16+v*3.04, sweep=smooth(.07,.66,v);
          const pose={
            x:x-135*(1-enter)-9*turn+(x+654)*depart, y:y+74*sin(PI*turn)+90*depart,
            k:mix(1.35,1.255,enter)-.158*turn+.71*depart,
            r:mix(.38,-.033,enter)+.075*turn+.175*depart, curve:turn*(1-.7*depart),
            rx:.10*turn+.16*sin(PI*turn), ry:.25*(1-turn)-.08*turn+.61*depart,
            theta:.42+turn*.18+.11*sin(t*2), off:-1.136+enter*.445+turn*.618-.264*depart+.27*(t-6.6),
            shine:-1.2+3.6*sweep, width:206, wind:.15, twist:.136, rim, t
          };
          shutter.drawImage(gl.reel(W,H,screen,atlas,pose),0,0);
        }
        opacity(1-smooth(.90,1,u),()=>{
          c.shadowColor="#150e4880"; c.shadowBlur=49*scale; c.shadowOffsetY=32*scale;
          paint(layer);
        });
        if (open<1) {
          c.restore();
          const r=open*(length+hypot(ax-x,ay)+12);
          glint(ax+r*cos(open*PI),ay+r*sin(open*PI),1.07,sin(PI*open)*.8);
        }
      };
    }
    function pulse() {
      const levels=p.levels.length ? p.levels :
        Array.from({length:192},(_,i)=>.16+.52*sin(.052*i+.94)**2*(.34+.66*noise(i+52))+.12*sin(i*.312)**2);
      const peaks=board(levels.length,1), g=peaks.getContext("2d");
      levels.forEach((v,i)=>fill(g,"rgb("+round(v*255)+",0,0)",i,0,1,1));
      function level(u) {
        const q=clamp(u)*(levels.length-1), i=Math.floor(q);
        return mix(levels[i],levels[min(i+1,levels.length-1)],q-i);
      }
      return u => {
        const t=17.42+u*5.88, fold=ease(.57,.925,u), glow=1-smooth(.60,.80,u);
        const amp=(level(u-.009)+2*level(u)+level(u+.009))/4;
        space(3.8+u*4.6);
        opacity(smooth(0,.085,u)*(1-smooth(.79,1,u)),()=>{
          c.globalCompositeOperation="lighter";
          halo(c,x-200,y,690,"#1577ef2b");
          halo(c,x+220,y-15,675,"#ff741223");
          paint(gl.voice(W,H,screen,peaks,[t,amp,fold,smooth(.62,.91,u)],mix(.705,.995,fold)));
          opacity(glow,()=>{
            for (const side of [-1,1]) for (let i=0; i<5; i++) {
              c.beginPath();
              for (let j=0; j<=154; j++) {
                const v=tau*j/154;
                const wiggle=(13+69*amp)*sin(v*1.68+1.40*i+.50*t)*sin(v/2)*sin(v-.42*t);
                c.lineTo(j*w/154,y+side*(286+i*6+wiggle));
              }
              c.lineWidth=1.28; c.strokeStyle=side<0?"#4db8ff42":"#ffbf6747"; c.stroke();
            }
          });
        });
        opacity(glow*smooth(.01,.12,u),()=>type(c,p.caption,75,x,y-(tall?475:390),"#e9f4ff",
          {weight:700,max:w*.8}));
        opacity(smooth(.785,1,u),()=>ring({time:12+(u-1)*2.6,k:mix(21.2,17.15,fold)}));
      };
    }
    function arc(time, tint, tilt, blue) {
      ring({time, tint, k:mix(17.15,34.5,tilt), angle:90-82*tilt,
        sky:.22-.244*tilt, power:.60+.03*tilt, blue, dim:.9*blue});
    }
    function accent() {
      return rgb(p.tint).map(v=>v*v*1.3);
    }
    function gravity() {
      const tint=accent();
      return u => {
        const blue=smooth(.20,.36,u), tilt=ease(.39,.765,u);
        arc(12+u*2.5,tint,tilt,blue);
        opacity(smooth(.07,.17,u)*(1-smooth(.31,.42,u)),()=>{
          const r=76+17*(1-smooth(.05,.28,u)), cy=y-15*17.15;
          c.beginPath(); c.arc(x,cy,r,0,tau);
          c.lineWidth=9; c.strokeStyle=p.tint+"44"; c.stroke();
          c.lineWidth=2.5; c.strokeStyle="#ccf7ff"; c.stroke();
        });
        for (const [i,dy] of [-9.70,8.45].entries()) {
          const flash=smooth(.739+i*.067,.90+i*.067,u);
          opacity(sin(PI*flash),()=>{
            const yy=y+dy*34.5;
            circle(c,x,yy,6,"#ffffff");
            c.beginPath(); c.arc(x,yy,26+48*flash,0,tau);
            c.lineWidth=2.7; c.strokeStyle="#dcf7ff"; c.stroke();
          });
        }
      };
    }
    function diagram(g, width, height, u, tint) {
      const k=min(width/41,height/28), peak=smooth(.56,.975,u);
      g.save();
      g.translate(width/2,height/2+1.45*k);
      g.scale(k,k);
      halo(g,0,0,11,"#ff883b91",.42);
      for (const side of [-1,1]) {
        for (let j=0; j<15; j++) {
          const y0=(noise(j+82)-.5)*.68;
          rule(g,j%3?"#ff954272":"#ffd99dbb",.044,side*2,y0,side*(10+10*noise(j+19)),y0+sin(j)*.27);
        }
        halo(g,side*4.6,0,4.6,"#ff9f54a5",.075);
      }
      circle(g,0,0,2.14,"#ffd19a"); circle(g,0,0,2.055,"#04060f");
      halo(g,-14,0,2.7,tint+"c5"); fill(g,"#ccf6ff",-14.68,-.39,1.36,.78);
      paths.forEach((line,i)=>{
        const progress=smooth(.16+.025*i,.61+.025*i,u);
        const tip=progress*(line.length-1), lead=peak*(line.length-1);
        function point(t) {
          const n=Math.floor(t);
          return [t-14,-mix(line[n],line[min(n+1,line.length-1)],t-n)];
        }
        function stroke(from,to,colour,size) {
          g.beginPath(); g.moveTo(...point(from));
          for (let j=Math.ceil(from); j<to; j++) g.lineTo(...point(j));
          g.lineTo(...point(to)); g.lineWidth=size; g.strokeStyle=colour; g.stroke();
        }
        g.shadowColor=tint; g.shadowBlur=max(3,k*.58);
        stroke(0,tip,tint,.245);
        g.shadowBlur=0;
        stroke(0,tip,"#dffbff",.082);
        if (peak>0 && peak<1) stroke(max(0,lead-3.8),lead,"#aff4ff",.25);
        const [xx,yy]=point(peak>0?lead:tip);
        halo(g,xx,yy,3.7,tint+"b5");
        halo(g,xx,yy,1.67,"#b2f8ffbe");
        circle(g,xx,yy,.285,"#fff");
      });
      g.restore();
    }
    function rays() {
      const tint=accent();
      return u => {
        const pull=ease(.01,.235,u);
        space(2*u);
        opacity(1-pull,()=>ring({time:14.5+u*2.5,tint,blue:1,dim:.90,angle:8,
          k:mix(34.5,18,pull),sky:-.024,power:.63}));
        opacity(pull,()=>diagram(c,w,h,u,p.tint));
      };
    }
    function sweep() {
      const tint=accent();
      return u => {
        const f=ease(.065,.935,u), slope=.267;
        const edge=mix(-y*slope-158,w+y*slope+158,f);
        if (f<1) {
          if (media.before) place(c,media.before,0,0,w,h);
          else { space(2); diagram(c,w,h,1,p.tint); }
        }
        if (f===0) return;
        c.save();
        c.beginPath(); c.moveTo(-1,-1); c.lineTo(edge+y*slope,-1);
        c.lineTo(edge-y*slope,h+1); c.lineTo(-1,h+1); c.clip();
        if (media.after) place(c,media.after,0,0,w,h);
        else arc(14.5+.48*(u-1),tint,1,1);
        c.restore();
        opacity(sin(f*PI),()=>{
          c.translate(edge,y); c.rotate(Math.atan(slope));
          const beam=c.createLinearGradient(-172,0,144,0);
          beam.addColorStop(0,"#64baff00"); beam.addColorStop(.35,"#97d1ff37");
          beam.addColorStop(.54,"#ffd8b275"); beam.addColorStop(1,"#ffaf4600");
          fill(c,beam,-172,-h,316,h*2);
          rule(c,"#ffedc7",4,0,-h,0,h);
          glint(0,h*(.3-.6*f),1.66,.94);
        });
      };
    }
    const sunY = T => h*.483-1560*mix(-.033,.120,smooth(.90,4.46,T));
    function dawn() {
      const tint=accent();
      return u => {
        const T=-1+5.6*u, view=smooth(-.78,.45,T), rise=ease(-.85,1.51,T);
        const blue=1-smooth(-1,-.37,T);
        if (T<2.25) {
          ring({time:14.5+(T+1)*.81,tint,blue,dim:.9*blue,y:mix(y,sunY(T),rise)/h,
            k:mix(34.5,5.91,smooth(.02,1.97,T)),angle:mix(8,86.4,view),
            roll:8.2*sin(PI*rise), sky:-.024-.324*view, power:.63-.01*view});
        }
        if (T>.04) {
          const offset=h*.74*(1-ease(.04,1.38,T));
          paint(gl.alpine(W,H,T),0,offset);
        }
      };
    }

    function fileMark() {
      c.save();
      function widths(size) {
        c.font="720 "+size+"px "+sans; c.letterSpacing=-.027*size+"px";
        return [p.stem,p.suffix].map(s=>c.measureText(s).width);
      }
      const [a,b]=widths(200), sz=min(185, min(w*.84,1200)*200/(a+b+74));
      const [l,r]=widths(sz), cx=x+(l-r)/2, ty=y+sz*.27, cy=ty-.094*sz;
      c.restore();
      function draw(u) {
        const leave=ease(0,.42,u), fall=ease(.21,.68,u);
        const T=4.6+u*3.2, Y=sunY(T);
        const X1=mix(x,cx,fall), Y1=mix(Y,cy,fall);
        const R=mix(87.5,.094*sz,fall);
        space(3.2*u);
        if (leave<1) {
          const rad=R+(length+205)*(1-leave)**1.47;
          c.save(); aperture(X1,Y1,rad);
          const k=R/87.5;
          c.drawImage(gl.alpine(W,H,T),X1-x*k,Y1-Y*k,w*k,h*k);
          c.restore();
          opacity(sin(PI*leave),()=>{
            c.beginPath(); c.arc(X1,Y1,rad,0,tau); c.strokeStyle="#ffe4be"; c.lineWidth=3; c.stroke();
            c.beginPath(); c.arc(X1,Y1,rad+17,0,tau); c.strokeStyle="#ffdeb85a"; c.lineWidth=1.6; c.stroke();
            glint(X1+cos(leave*PI)*rad,Y1+sin(leave*PI)*rad,1.35,.86);
          });
        }
        const reveal=ease(.36,.74,u);
        opacity(reveal,()=>{
          const across=(max(l,r)+sz*.3)*reveal;
          c.beginPath(); c.rect(cx-across,ty-sz*1.25,across*2,sz*1.8); c.clip();
          c.font="720 "+sz+"px "+sans; c.letterSpacing=-.027*sz+"px";
          c.textBaseline="alphabetic"; c.textAlign="right"; c.fillStyle="#f0f5ff";
          c.fillText(p.stem,cx-.185*sz,ty);
          c.textAlign="left"; c.fillStyle="#deeafe"; c.fillText(p.suffix,cx+.185*sz,ty);
        });
        opacity(smooth(.16,.32,u),()=>{
          const trail=sin(PI*fall);
          opacity(trail*.84,()=>{
            for (let i=1; i<=94; i++) {
              const n=noise(i+44), t=max(0,fall-.58*n);
              const xx=mix(x,cx,t)+(noise(i*17)-.5)*123*n;
              const yy=mix(Y,cy,t)+(noise(i*19)-.5)*96*n;
              circle(c,xx,yy,1+noise(i*11)*3,"#ffdc9cb8");
            }
          });
          glint(X1,Y1,1.56*(1+.8*trail-.61*fall),.42+.3*trail-.27*smooth(.70,.86,u));
          circle(c,X1,Y1,R,"rgb(255,"+round(254-60*fall)+","+round(234-140*fall)+")");
          glint(cx,cy,.92,sin(PI*smooth(.6,.84,u))*.76);
        });
      }
      return {cx,cy,r:.094*sz,draw};
    }
    const cardWidth=min(.89*w,1.50*h), cardHeight=cardWidth*9/16;
    function plate(label, img, back=false) {
      const width=min(2304,max(640,round(cardWidth*scale))), el=board(width,width*9/16);
      const g=el.getContext("2d");
      g.scale(width/1920,el.height/1080);
      fill(g,"#081022",0,0,1920,1080);
      if (img) {
        place(g,img,0,0,1920,1080,true);
      } else if (back) {
        g.drawImage(gl.alpine(width,el.height,3.7),0,0,1920,1080);
        fill(g,gradient(g,0,1080,["#06122500","#050c1d00","#081429a9"]),0,0,1920,1080);
        type(g,label,125,127,873,"#fff8eb",{align:"left",weight:650,max:1640});
      } else {
        g.drawImage(gl.glass(width,el.height,width/2,el.height/2,width/1920,1),0,0,1920,1080);
        type(g,p.title,146,129,462,"#0d2036",{align:"left",weight:720,max:737});
        rule(g,"#132a46",4,136,591,246,591);
        type(g,p.subtitle,69,130,698,"#334a65",{align:"left",weight:490,max:730,tracking:4});
      }
      return el;
    }
    function card(cx,cy,size,r,draw) {
      const cw=1920*size, ch=1080*size;
      c.save(); c.beginPath(); c.roundRect(cx-cw/2,cy-ch/2,cw,ch,r);
      c.shadowColor="#02050db0"; c.shadowBlur=48*scale; c.shadowOffsetY=24*scale;
      c.fillStyle="#081022"; c.fill(); c.shadowColor="#0000";
      c.clip(); draw(cx-cw/2,cy-ch/2,cw,ch);
      c.restore();
    }
    function glass() {
      const mark=fileMark(), slide=plate(p.title,media.image);
      return u => {
        const iris=ease(.015,.32,u), tilt=smooth(.04,.63,u), pull=ease(.16,.665,u);
        if (iris<1) mark.draw(1);
        if (iris===0) return;
        const rad=mark.r+iris*(length+hypot(mark.cx-x,mark.cy-y)+45);
        // Keep the dolly easing back while the lettering settles, then match the page-turn frame.
        const settle=1+.085*(1-smooth(.56,.99,u));
        const size=mix(max(w/1670,h/1050)*1.24,cardWidth*settle/1920,pull);
        const cx=mix(x-360*size-337*(1-smooth(.1,.48,u)),x,pull);
        const reveal=smooth(.62,.79,u);
        c.save(); aperture(mark.cx,mark.cy,rad);
        space(3.2+u*3.6);
        card(cx,y,size,13*pull*cardWidth/930,(a,b,cw,ch)=>{
          if (reveal<1) paint(gl.glass(W,H,cx*scale,y*scale,size*scale,tilt));
          opacity(reveal,()=>c.drawImage(slide,a,b,cw,ch));
        });
        c.restore();
        opacity(sin(PI*iris),()=>{
          c.beginPath(); c.arc(mark.cx,mark.cy,rad,0,tau);
          c.strokeStyle="#ffca86"; c.lineWidth=4; c.stroke();
          glint(mark.cx+rad*cos(iris*6),mark.cy+rad*sin(iris*6),1.34,.76);
        });
      };
    }
    function curl() {
      const before=plate(p.title,media.before), after=plate(p.reveal,media.after,true);
      return u => {
        const f=smooth(.13,.788,u);
        space(6.8+u*2.4);
        card(x,y,cardWidth/1920,13*cardWidth/930,(a,b,cw,ch)=>{
          c.drawImage(f===0 ? before : after,a,b,cw,ch);
        });
        if (f>0 && f<1) paint(gl.curl(W,H,cardWidth*scale/930,before,f));
      };
    }
    function wall() {
      const tw=round(460*min(1,w/h)), th=round(tw*h/w);
      const tray=board(tw*5,th*4), a=tray.getContext("2d");
      const hero=board(W,H), b=hero.getContext("2d");
      const main=media.image || frames[0];
      const outgoing=main || plate(shots.curl.props.reveal,null,true);
      if (main) place(b,main,0,0,W,H);
      else b.drawImage(gl.disk(W,H,{k:47,angle:10.8,roll:18,time:8,sky:.34,power:.52}),0,0);
      for (let i=0; i<20; i++) {
        const dx=tw*(i%5), dy=th*Math.floor(i/5);
        if (frames.length) place(a,frames[i%frames.length],dx,dy,tw,th);
        else {
          if ([1,6,8,12,17].includes(i)) {
            fill(a,"#0b1832",dx,dy,tw,th);
            a.drawImage(gl.alpine(tw,th,1.47+((i*7)%13)*.31),dx,dy);
          } else if ([2,13,16].includes(i)) {
            a.drawImage(gl.glass(tw,th,tw*.28,th/2,min(tw,th)/1010,.18+.82*i/20),dx,dy);
          } else if ([3,7,11,14,19].includes(i)) {
            const source = [3,11,19].includes(i) ? "pulse" : "ribbon";
            const thumb = board(tw,th);
            const draw = mount(source, {c:thumb.getContext("2d"),w,h,p:shots[source].props,media:{}}, tools);
            thumb.getContext("2d").scale(tw/w,th/h);
            draw(i===3 ? .16 : i===7 ? .28 : i===19 ? .86 : .61);
            a.drawImage(thumb,dx,dy);
          } else a.drawImage(proof(i,tw,th),dx,dy);
        }
      }
      return u => {
        const widen=ease(.015,.395,u), glide=ease(.405,.982,u), arm=ease(.185,.83,u);
        const width=mix(mix(.377,.219,widen),1,glide), dz=1430*310/(w*width);
        space(9.2+u*4.2);
        const exit=ease(0,.18,u);
        opacity(1-exit,()=>{
          const width=cardWidth*(1-.62*exit);
          card(x,y-165*exit,width/1920,13*width/930,(a,b,cw,ch)=>place(c,outgoing,a,b,cw,ch));
        });
        const cue=[52.12+u*3.79,1.28*smooth(0,.51,u),glide,dz];
        const focus=[.4*(1-arm),(-213+295*widen)*(1-arm),(-129*(1-arm)-61*(1-glide))*h/1778];
        opacity(smooth(.026,.164,u),()=>paint(gl.wall(W,H,screen,tray,hero,cue,focus)));
      };
    }
    const factories={portal, ribbon, pulse, gravity, rays, sweep, dawn, sunfile:()=>fileMark().draw, glass, curl, wall};
    return factories[id]();
  }
  return {mount};
})();
