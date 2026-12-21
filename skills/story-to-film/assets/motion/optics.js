// Reuse one WebGL context across the player, thumbnails and independent canvas mounts.
// Each pass binds its own target, viewport, uniforms, textures and drawing state.
const MotionOptics = (() => {
  const TAU = 2 * Math.PI;
  let instance;
  function create() {
    const surface = document.createElement("canvas");
    const gl = surface.getContext("webgl2", {alpha:true, antialias:true, premultipliedAlpha:true});
    if (!gl) throw Error("此镜头需要 WebGL 2。请用开启图形加速的 Chrome 打开。");
    const hdr = gl.getExtension("EXT_color_buffer_float") && gl.getExtension("OES_texture_float_linear");
    const programs = new Map(), textures = new WeakMap();
    const t2 = gl.TEXTURE_2D;
    let stars, tracks, strip, mountain, bright;
    function program(name) {
      if (programs.has(name)) return programs.get(name);
      const p = gl.createProgram();
      const vert = MotionShaders[name + "Vertex"] || MotionShaders.full;
      for (const [type, src] of [[gl.VERTEX_SHADER, vert], [gl.FRAGMENT_SHADER, MotionShaders[name]]]) {
        const sh = gl.createShader(type);
        gl.shaderSource(sh, src);
        gl.compileShader(sh);
        if (!gl.getShaderParameter(sh, gl.COMPILE_STATUS)) throw Error(name + " " + gl.getShaderInfoLog(sh));
        gl.attachShader(p, sh);
        gl.deleteShader(sh);
      }
      gl.linkProgram(p);
      if (!gl.getProgramParameter(p, gl.LINK_STATUS)) throw Error(name + " " + gl.getProgramInfoLog(p));
      programs.set(name, p);
      return p;
    }
    function texture(mip = false, repeat = false) {
      const t = gl.createTexture();
      gl.bindTexture(t2, t);
      gl.texParameteri(t2, gl.TEXTURE_MIN_FILTER, mip ? gl.LINEAR_MIPMAP_LINEAR : gl.LINEAR);
      gl.texParameteri(t2, gl.TEXTURE_MAG_FILTER, gl.LINEAR);
      for (const axis of [gl.TEXTURE_WRAP_S, gl.TEXTURE_WRAP_T])
        gl.texParameteri(t2, axis, repeat ? gl.REPEAT : gl.CLAMP_TO_EDGE);
      return t;
    }
    function photo(image) {
      if (!textures.has(image)) {
        const t = texture(true);
        gl.texImage2D(t2, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, image);
        gl.generateMipmap(t2);
        const ext = gl.getExtension("EXT_texture_filter_anisotropic");
        if (ext) gl.texParameterf(t2, ext.TEXTURE_MAX_ANISOTROPY_EXT, Math.min(8, gl.getParameter(ext.MAX_TEXTURE_MAX_ANISOTROPY_EXT)));
        textures.set(image, t);
      }
      return textures.get(image);
    }
    function target(width, height, single) {
      if (!hdr) throw Error("此镜头需要 WebGL 2 浮点纹理。请打开浏览器的图形加速。");
      const t = texture(true);
      gl.texImage2D(t2, 0, single ? gl.R16F : gl.RGBA16F, width, height, 0,
        single ? gl.RED : gl.RGBA, gl.HALF_FLOAT, null);
      const f = gl.createFramebuffer();
      gl.bindFramebuffer(gl.FRAMEBUFFER, f);
      gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, t2, t, 0);
      if (gl.checkFramebufferStatus(gl.FRAMEBUFFER) !== gl.FRAMEBUFFER_COMPLETE)
        throw Error("无法创建浮点帧缓冲区");
      return {t, f, width, height};
    }
    function mipmaps(frame) {
      gl.bindFramebuffer(gl.FRAMEBUFFER, null);
      gl.bindTexture(t2, frame.t);
      gl.generateMipmap(t2);
    }
    function begin(name, w, h, values, inputs = {}, frame = null) {
      if (!frame && (surface.width !== w || surface.height !== h)) {
        surface.width = w; surface.height = h;
      }
      gl.bindVertexArray(null);
      gl.bindFramebuffer(gl.FRAMEBUFFER, frame?.f || null);
      gl.viewport(0, 0, w, h);
      gl.disable(gl.BLEND); gl.disable(gl.DEPTH_TEST);
      gl.clearColor(0, 0, 0, 0);
      gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT);
      const p = program(name);
      gl.useProgram(p);
      const loc = key => gl.getUniformLocation(p, key);
      for (const [key, v] of Object.entries(values)) {
        if (typeof v === "number") gl.uniform1f(loc(key), v);
        else gl["uniform" + v.length + "fv"](loc(key), v);
      }
      let unit = 0;
      for (const [key, t] of Object.entries(inputs)) {
        gl.activeTexture(gl.TEXTURE0 + unit);
        gl.bindTexture(t2, t);
        gl.uniform1i(loc(key), unit++);
      }
      return p;
    }
    function quad(...args) {
      begin(...args);
      gl.drawArrays(gl.TRIANGLES, 0, 3);
      return surface;
    }
    function noiseMap() {
      if (stars) return stars;
      const data = new Uint8Array(1024 * 1024 * 4);
      let seed = 15873;
      for (let j = 0; j < data.length; j++) {
        seed ^= seed << 13; seed ^= seed >>> 17; seed ^= seed << 5;
        data[j] = seed >>> 24;
      }
      stars = texture(false, true);
      gl.texImage2D(t2, 0, gl.RGBA8, 1024, 1024, 0, gl.RGBA, gl.UNSIGNED_BYTE, data);
      return stars;
    }
    // Non-rotating hole in units G=M=c=1. Integrate u'' = 3u² - u in each ray's plane.
    // More samples near the critical impact parameter. Brightness and gas are illustrative.
    function trajectories() {
      const W = 4096, H = 1536, d = 2 * TAU / H;
      const map = new Float32Array(W * (H + 1)), escape = new Float32Array(W);
      const a = u => u * (3 * u - 1);
      for (let i = 0; i < W; i++) {
        const x = 4 * i / (W - 1) - 2;
        let u = 0, v = 1 / (Math.sqrt(27) * Math.exp(x * Math.abs(x)));
        for (let j = 0; j < H; j++) {
          const u2 = u + v*d/2, v2 = v + a(u)*d/2;
          const u3 = u + v2*d/2, v3 = v + a(u2)*d/2;
          const u4 = u + v3*d, v4 = v + a(u3)*d;
          const next = u + (v + 2*v2 + 2*v3 + v4)*d/6;
          if (next <= 0) { escape[i] = d * (j + u/(u - next)); break; }
          if (next >= .5) {
            for (let q = j+1; q <= H; q++) map[q*W+i] = .5;
            break;
          }
          v += (a(u) + 2*a(u2) + 2*a(u3) + a(u4))*d/6;
          u = next;
          map[(j+1)*W+i] = u;
        }
      }
      function upload(data) {
        const t = texture();
        gl.texImage2D(t2, 0, gl.R32F, W, data.length/W, 0, gl.RED, gl.FLOAT, data);
        return t;
      }
      return {rays:upload(map), background:upload(escape), seeds:noiseMap()};
    }
    function disk(w, h, {x=.5, y=.5, k=33, angle=8, roll=0, time=0, power=.62,
                         blue=0, dim=0, sky=0, tint=[.006,.385,1.3]} = {}) {
      if (bright?.width !== w || bright.height !== h) {
        if (bright) { gl.deleteTexture(bright.t); gl.deleteFramebuffer(bright.f); }
        bright = target(w, h, false);
      }
      tracks ||= trajectories();
      const rad = Math.PI/180;
      quad("disk", w, h, {res:[w,h], center:[x,1-y], optics:[k,angle*rad,roll*rad,power],
        act:[time,1,blue,dim], skyAngle:sky, tint}, tracks, bright);
      mipmaps(bright);
      return quad("glow", w, h, {res:[w,h], frame:Math.floor(time*30)}, {hdr:bright.t});
    }
    function alpine(w, h, time) {
      if (!mountain) {
        const n = 3072;
        mountain = target(n, n, true);
        quad("terrain", n, n, {res:[n,n]}, {}, mountain);
        mipmaps(mountain);
      }
      return quad("alpine", w, h, {res:[w,h], T:time}, {topo:mountain.t, seeds:noiseMap()});
    }
    function glass(w, h, x, y, size, tilt) {
      return quad("glass", w, h, {shot:[size,tilt], centre:[x + 360*size, h - y - 2*size]});
    }
    function curl(w, h, scale, image, fraction) {
      return quad("curl", w, h, {res:[w,h], scale, fraction}, {cover:photo(image)});
    }
    function voice(w, h, screen, peaks, pulse, squeeze) {
      begin("voice", w, h, {screen, scale:w/screen[0], pulse, squeeze}, {peaks:photo(peaks)});
      gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.ONE);
      gl.drawArrays(gl.POINTS, 0, 1536*384);
      return surface;
    }
    function wall(w, h, screen, covers, hero, cue, focus) {
      begin("wall", w, h, {screen, cue, focus}, {tray:photo(covers), live:photo(hero)});
      gl.enable(gl.DEPTH_TEST);
      gl.drawArraysInstanced(gl.TRIANGLE_STRIP, 0, 4, 49);
      return surface;
    }
    function reel(w, h, screen, atlas, pose) {
      const {x, y, k, off, shine, rim} = pose;
      const p = begin("reel", w, h, {screen, optics:[x-screen[0]/2,y-screen[1]/2,k,2250],
        phase:off, flare:shine, rim}, {film:photo(atlas)});
      strip ||= makeStrip(gl, p);
      gl.enable(gl.DEPTH_TEST);
      strip(pose);
      return surface;
    }
    return {disk, alpine, glass, curl, voice, wall, reel, lost:() => gl.isContextLost()};
  }

  // Sweep a perforated gate along three equal arcs and their tangent lines.
  // Integrate the changing tangent to preserve the strip's length throughout the fold.
  function makeStrip(gl, p) {
    const vao = gl.createVertexArray(), data = gl.createBuffer();
    gl.bindVertexArray(vao);
    gl.bindBuffer(gl.ARRAY_BUFFER, data);
    for (const [key, dim, offset] of [["P",3,0], ["N",3,12], ["T",2,24]]) {
      const a = gl.getAttribLocation(p, key);
      gl.vertexAttribPointer(a, dim, gl.FLOAT, false, 32, offset);
      gl.enableVertexAttribArray(a);
    }
    const steps = 360, span = 8, points = new Float32Array((steps+1)*(span+1)*8);
    const elements = [];
    for (let i = 0; i < steps; i++) for (let j = 0; j < span; j++) {
      const a = (span+1)*i+j;
      elements.push(a, a+1, a+span+1, a+span+1, a+1, a+span+2);
    }
    gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, gl.createBuffer());
    gl.bufferData(gl.ELEMENT_ARRAY_BUFFER, new Uint16Array(elements), gl.STATIC_DRAW);
    const {cos, sin, PI} = Math;
    const R = 112, d = 400, L = R*TAU/3 + d, P = L*3, D = d/Math.sqrt(3);
    const corners = [[D,0], [-D/2,d/2], [-D/2,-d/2]];
    function station(u) {
      let s = u*P + R*PI/3;
      const i = Math.floor(s/L);
      s -= i*L;
      const a = i*TAU/3 + Math.min(s/R, TAU/3) - PI/3, q = Math.max(0, s-R*TAU/3);
      const v = corners[(i+6)%3];
      return [v[0]+R*cos(a)-sin(a)*q-57, v[1]+R*sin(a)+cos(a)*q, a+PI/2];
    }
    const mid = steps/2, base = -1/6, pivot = station(base);
    const ptx = new Float64Array(steps+1), pty = new Float64Array(steps+1);
    const angles = Array.from({length:2*steps+1}, (_,i) => station(i/(2*steps)-.5+base)[2]);
    return ({r, ry, rx, width, theta, t, wind, curve, twist}) => {
      const cx=cos(rx), sx=sin(rx), cy=cos(ry), sy=sin(ry), cz=cos(r), sz=sin(r);
      let index = 0;
      function transform(a, b, c) {
        const y=b*cx-c*sx, z=c*cx+b*sx, x=a*cy+z*sy;
        points[index++] = x*cz-y*sz;
        points[index++] = y*cz+x*sz;
        points[index++] = z*cy-a*sy;
      }
      for (let i=1; i<=steps; i++) {
        const angle = angles[2*i-1]*curve;
        ptx[i] = ptx[i-1]+cos(angle)*P/steps;
        pty[i] = pty[i-1]+sin(angle)*P/steps;
      }
      for (let i=0; i<=steps; i++) {
        const s=i/steps-.5, u=s+base, orient=angles[2*i]*curve;
        const x=ptx[i]-ptx[mid]+pivot[0]*curve, y=pty[i]-pty[mid]+pivot[1]*curve;
        const nx=-sin(orient), ny=cos(orient);
        const a=theta+wind*cos(u*TAU+1.7*t)+twist*sin(u*TAU*2+t);
        for (let j=0; j<=span; j++) {
          const v=j/span, h=(v-.5)*width, bend=5*(1-4*(v-.5)**2);
          const b=a+.078*(v*2-1), depth=h*sin(a)+bend, dz=h*(1+(cos(a)-1)*curve);
          transform(x+dz*nx, y+dz*ny, depth*curve);
          transform(-nx*sin(b)*curve, -ny*sin(b)*curve, 1+(cos(b)-1)*curve);
          points[index++] = s*8+.5;
          points[index++] = v;
        }
      }
      gl.bindVertexArray(vao);
      gl.bindBuffer(gl.ARRAY_BUFFER, data);
      gl.bufferData(gl.ARRAY_BUFFER, points, gl.DYNAMIC_DRAW);
      gl.drawElements(gl.TRIANGLES, elements.length, gl.UNSIGNED_SHORT, 0);
    };
  }
  return () => {
    if (!instance || instance.lost()) instance = create();
    return instance;
  };
})();
