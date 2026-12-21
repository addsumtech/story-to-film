// All shots draw absolute state. No accumulated camera motion, random frames or wall clock.
const Motion = (() => {
  const sans = '"Helvetica Neue", "PingFang SC", "Noto Sans CJK SC", "Microsoft YaHei", sans-serif';
  const serif = '"Songti SC", "Noto Serif CJK SC", "STSong", "Noto Serif SC", serif';
  const tau = Math.PI * 2;
  const mix = (a, b, t) => a + (b - a) * t;
  const clamp = (v, lo = 0, hi = 1) => Math.max(lo, Math.min(hi, v));
  function ease(a, b, t) {
    const x = clamp((t - a) / (b - a));
    return x * x * x * (10 + x * (6 * x - 15));
  }
  function noise(i) {
    let n = Math.imul(i ^ (i >>> 16), 0x7feb352d);
    n = Math.imul(n ^ (n >>> 15), 0x846ca68b);
    return ((n ^ (n >>> 16)) >>> 0) / 4294967296;
  }
  function grain(c) {
    const tile = document.createElement("canvas");
    tile.width = tile.height = 256;
    const g = tile.getContext("2d"), im = g.createImageData(256, 256);
    for (let i = 0; i < im.data.length; i += 4) {
      im.data[i] = im.data[i + 1] = im.data[i + 2] = noise(i) < .5 ? 255 : 0;
      im.data[i + 3] = 9 * noise(i + 1);
    }
    g.putImageData(im, 0, 0);
    return c.createPattern(tile, "repeat");
  }
  function fill(c, color, x, y, w, h) {
    c.fillStyle = color;
    c.fillRect(x, y, w, h);
  }
  function rule(c, color, width, x, y, X, Y) {
    c.beginPath(); c.moveTo(x, y); c.lineTo(X, Y);
    c.strokeStyle = color; c.lineWidth = width; c.stroke();
  }
  function circle(c, x, y, r, color) {
    c.fillStyle = color; c.beginPath(); c.arc(x, y, r, 0, tau); c.fill();
  }
  function halo(c, x, y, r, color, ratio = 1) {
    c.save();
    c.translate(x, y); c.scale(1, ratio);
    const g = c.createRadialGradient(0, 0, 0, 0, 0, r);
    g.addColorStop(0, color); g.addColorStop(1, color.slice(0, 7) + "00");
    fill(c, g, -r, -r, r * 2, r * 2);
    c.restore();
  }
  function gradient(c, y, h, colors) {
    const g = c.createLinearGradient(0, y, 0, y + h);
    colors.forEach((color, i) => g.addColorStop(i / (colors.length - 1), color));
    return g;
  }
  // Shrink type uniformly; Canvas fillText(maxWidth) horizontally distorts the glyphs.
  function type(c, text, size, x, y, color, opts = {}) {
    const {weight = 500, face = sans, align = "center", max = Infinity, tracking = 0} = opts;
    c.letterSpacing = tracking + "px";
    c.font = weight + " " + size + "px " + face;
    const width = c.measureText(text).width;
    if (width > max) c.font = weight + " " + (size * max / width) + "px " + face;
    c.textAlign = align; c.textBaseline = "middle";
    c.fillStyle = color; c.fillText(text, x, y);
    c.letterSpacing = "0px";
  }
  function night(c, w, h) {
    fill(c, "#060c17", 0, 0, w, h);
    halo(c, w * .52, h * .47, w * .68, "#18365895", h / w);
  }
  function cursor(c, x, y, press) {
    c.save(); c.translate(x, y);
    c.scale(1 - .16 * press, 1 - .16 * press);
    c.shadowColor = "#01091260"; c.shadowBlur = 8; c.shadowOffsetY = 4;
    const arrow = new Path2D("M0,0 L6,48 L18,36 L29,56 L39,50 L28,31 L45,29 Z");
    c.lineJoin = "round"; c.lineWidth = 5; c.strokeStyle = "#fff"; c.stroke(arrow);
    c.shadowColor = "transparent"; c.fillStyle = "#0b0f15"; c.fill(arrow);
    c.restore();
  }
  // Diff just the changed run. Common digits stay attached to the original baseline.
  function editNumber(c, x, y, width, before, after, unit, u) {
    const a = String(before), b = String(after);
    let left = 0, right = 0;
    while (a.length === b.length && left < a.length && a[left] === b[left]) left++;
    while (a.length === b.length && right < a.length - left &&
           a[a.length - right - 1] === b[b.length - right - 1]) right++;
    const cols = Math.max(a.length, b.length);
    const size = Math.min(177, width / (cols * .59 + .27 * unit.length + .4));
    const cell = size * .58, start = x - (cols * cell + .26 * size * unit.length) / 2;
    const first = start + left * cell, last = start + (cols - right) * cell;
    const enter = ease(.16, .29, u), select = enter * (1 - ease(.465, .5, u));
    const turn = ease(.475, .55, u);
    c.save();
    c.globalAlpha *= select;
    fill(c, "#2867ad", first - 2, y - size * .52, last - first + 4, size);
    c.restore();
    for (let i = 0; i < cols; i++) {
      const old = a.padStart(cols)[i], next = b.padStart(cols)[i];
      const px = start + (i + .5) * cell;
      const draw = (ch, offset) => type(c, ch, size, px, y + offset, "#ffdda8", {weight: 300});
      if (old === next) draw(old, 0);
      else {
        c.save(); c.beginPath(); c.rect(px - cell / 2, y - size * .51, cell, size); c.clip();
        draw(old, -turn * size); draw(next, (1 - turn) * size); c.restore();
      }
    }
    c.save(); c.globalAlpha *= ease(.49, .53, u) * (1 - ease(.63, .73, u));
    fill(c, "#ffd094", last, y - size * .48, 3, size * .9);
    c.restore();
    type(c, unit, size * .28, start + cols * cell + size * .08, y + size * .185,
         "#ffdb9d", {align: "left", weight: 400});
  }
  function points(p, change, w, h) {
    const min = Math.min(...p.values, p.to), max = Math.max(...p.values, p.to);
    const box = {x: .115 * w, y: .452 * h, w: .77 * w, h: h * .28};
    const series = p.values.map((v, i) => i === p.index ? mix(v, p.to, change) : v);
    return series.map((v, i) => [
      box.x + box.w * i / (series.length - 1),
      box.y + box.h * (max - v) / (max - min)
    ]);
  }
  function chart(c, w, h, p, u, fade = 0) {
    const change = ease(.5, .85, u), pts = points(p, change, w, h);
    const left = pts[0][0], right = pts.at(-1)[0], center = w / 2;
    const [x, y] = pts[p.index], accent = "#ffc27b";
    const top = h * .452, bottom = h * .732, numY = h * (w > h ? .272 : .305);
    const step = pts[1][0] - left;
    c.save();
    c.globalAlpha = 1 - fade;
    const labelY = numY - (w > h ? 139 : 163);
    type(c, p.labels[p.index], 35, center, labelY, "#c7d9e9", {tracking: 5, max: w * .6});
    editNumber(c, center, numY, w * .79, p.values[p.index], p.to, p.unit, u);
    const grid = "#8fb3d12c";
    for (let i = 0; i < 5; ++i) {
      const yy = mix(top, bottom, i / 4);
      rule(c, grid, 1, left, yy, right, yy);
      rule(c, "#7e9cb2", 1.4, left - 11, yy, left - 5, yy);
    }
    c.setLineDash([3, 6]);
    rule(c, "#f9c38587", 1.6, x, y, x, bottom + 13);
    c.setLineDash([]);
    c.beginPath();
    for (const [px, py] of pts) c.lineTo(px, py);
    c.lineTo(right, bottom + 1); c.lineTo(left, bottom + 1); c.closePath();
    c.fillStyle = gradient(c, top, bottom - top, ["#eaa35e35", "#eaa35e00"]); c.fill();
    for (let i = 0; i < pts.length; i++) {
      type(c, p.labels[i], w > h ? 27 : 25, pts[i][0], bottom + 58, i === p.index ? accent : "#9db3c5",
        {weight: i === p.index ? 600 : 400, max: Math.min(.91 * step, w * .21)});
    }
    c.restore();
    c.beginPath();
    for (const [px, py] of pts) c.lineTo(px, py);
    c.strokeStyle = accent; c.lineWidth = 4; c.lineJoin = "round"; c.stroke();
    c.save(); c.globalAlpha = 1 - fade;
    for (const [px, py] of pts) {
      circle(c, px, py, 7.5, accent); circle(c, px, py, 4, "#101b2b");
    }
    const ring = ease(.48, .92, u);
    halo(c, x, y, 57, "#ffaf5740");
    circle(c, x, y, 10, "#ffb563"); circle(c, x, y, 5, "#fff4cf");
    c.globalAlpha *= Math.sin(ring * Math.PI);
    c.beginPath(); c.arc(x, y, 14 + ring * 31, 0, tau); c.strokeStyle = accent; c.lineWidth = 2; c.stroke();
    c.restore();
  }
  function edit({c, w, h, p}, u) {
    night(c, w, h); chart(c, w, h, p, u);
  }

  // Value noise with fixed octaves for the brush edge and projected height field.
  function field(t) {
    const k = Math.floor(t), a = t - k;
    return mix(noise(k), noise(k + 1), a * a * (3 - 2 * a)) - .5;
  }
  const hills = t => field(t) + .5 * field(t * 2.15) + .24 * field(t * 4.43) +
    .105 * field(t * 9.13) + .052 * field(t * 18.71) + .026 * field(t * 37.1);

  // Pigment is generated once per shot, separately from the sun, type, and moving camera.
  function paper(c, w, h) {
    fill(c, "#f6efde", 0, 0, w, h);
    halo(c, w * .18, h * .2, w, "#fffef9a2", h / w);
    halo(c, w * .9, h * .9, w * .7, "#dbc9a949", h / w);
  }
  function paintPlate(ratio, resolution) {
    const canvas = document.createElement("canvas");
    const w = canvas.width = Math.ceil(resolution * Math.max(1, ratio));
    const h = canvas.height = Math.ceil(resolution * Math.max(1, 1 / ratio));
    const c = canvas.getContext("2d");
    const im = c.createImageData(w, h), data = im.data;
    // A dry edge, a dark crest and a wet lower wash for each slope. Keep the sky clear.
    for (let layer = 0; layer < 7; layer++) {
      const opacity = [.24, .36, .43, .58, .72, .88, .98][layer];
      for (let x = 0; x < w; x++) {
        const v = x / w;
        const i = 71 + 59 * layer + 3.65 * v;
        const slope = hills(i) * .125 + Math.sin(v * 11.5 + layer * 1.7) * .031;
        const m = layer === 0 ? .154 * Math.exp(-(((v - .61) / .113) ** 2)) :
          .082 * Math.exp(-(((v - (layer % 2 ? .25 : .78)) / .17) ** 2));
        const top = h * (.536 + .076 * layer + slope - m) + resolution * .004 * field(x * 360 / resolution);
        const direction = (layer % 2 ? 1 : -1) * .17;
        const density = .85 + .2 * hills(3.2 * i);
        for (let y = Math.max(0, Math.floor(top - 5)); y < Math.min(h, top + h * .344); y++) {
          const offset = 4 * (x + y * w), s = noise(offset + 93 * layer);
          const depth = (y - top + (.006 * s - .003) * resolution) / h;
          if (depth < 0) continue;
          const streak = .14 * field((x + y * direction) * 82 / resolution + 27 * layer);
          const a = clamp(opacity * (density + streak + (s - .5) * .25) *
            (1 - ease(0, layer === 6 ? .5 : .344, depth)));
          const previous = data[offset + 3] / 255, alpha = a + previous * (1 - a);
          if (alpha < .001) continue;
          const ink = 17 + Math.floor(20 * s);
          for (let k = 0; k < 3; k++)
            data[offset + k] = mix(data[offset + k], ink + [0, 8, 8][k], a / alpha);
          data[offset + 3] = Math.round(255 * alpha);
        }
      }
    }
    c.putImageData(im, 0, 0);
    c.strokeStyle = "#2a3233b8"; c.lineWidth = resolution * .00135;
    for (let i = 0; i < 7; i++) {
      const x = w * (.59 + .032 * i), y = h * (.348 - .012 * i + .025 * field(i + 4));
      const r = (5 + 7 * noise(i + 29)) * Math.min(w, h) / 1280;
      c.beginPath(); c.moveTo(x - r, y - r * .32);
      c.quadraticCurveTo(x - r * .25, y - r * .36, x, y);
      c.quadraticCurveTo(x + r * .32, y - .47 * r, x + r, y - .53 * r); c.stroke();
    }
    return canvas;
  }
  function disc(c, w, h, r = 68, color = "#c63720") {
    circle(c, w * .44, h * .307, r, color);
  }
  function printScene({c, w, h, plate}) {
    paper(c, w, h); disc(c, w, h); c.drawImage(plate, 0, 0, w, h);
  }
  function light(c, x, y, radius, strength) {
    c.save(); c.globalCompositeOperation = "lighter";
    c.globalAlpha = strength;
    halo(c, x, y, 650, "#ff5b152b", .78);
    halo(c, x, y, 275, "#fe872067");
    halo(c, x, y, 152, "#ff8d3382");
    halo(c, x, y, 485, "#ffae7350", .004);
    halo(c, x, y, 186, "#ffbe7385", .035);
    c.restore();
    circle(c, x, y, radius, "#fff8ce");
  }

  function ridge(s, u) {
    const {c, w, h, p} = s;
    const wipe = ease(.774, .968, u);
    if (wipe === 1) return printScene(s);
    night(c, w, h);
    const fade = ease(0, .145, u);
    if (u < .145) return chart(c, w, h, p, 1, fade);

    const pts = points(p, 1, w, h), [cx, cy] = pts[p.index];
    const step = pts[1][0] - pts[0][0];
    const rise = ease(.145, .54, u), travel = ease(.155, .78, u);
    const day = ease(.486, .774, u);
    const anchor = mix(cx, .50 * w, travel) + Math.sin(travel * Math.PI) * w * .075;
    const summit = mix(cy, h * .397, travel);
    const sx = anchor - w * .06 * day, sy = summit - h * .09 * day;
    const scale = 1 + 1.55 * travel;
    const ignition = ease(.145, .29, u);

    c.save(); c.globalAlpha = rise;
    halo(c, w * .49, summit, w * .76, "#4687b880", h / w * .52);
    for (let i = 0; i < 710; i++) {
      const x = (noise(i + 82) + .012 * travel) * w, y = noise(6081 + i) * h * .69;
      fill(c, "#f4edd849", x, y, .5 + 1.4 * noise(i), .75 + noise(i));
    }
    c.restore();
    light(c, sx, sy, mix(4, 68, day), (.34 + .66 * day) * ignition);

    // Project a stack of height contours in perspective. At depth 0 every original
    // control point lands on exactly the same pixel as the last chart frame.
    const project = (z, j) => {
      const index = clamp(j, 0, pts.length - 1), base = Math.min(Math.floor(index), pts.length - 2);
      const raw = mix(pts[base][1], pts[base + 1][1], index - base) - cy;
      const dx = (j - p.index) * step * scale / w;
      const near = 1 / (1 - z * .44 * rise);
      const x = anchor + w * near * (dx + z * (.13 * Math.sin(travel * Math.PI) - .085 * travel));
      const terrain = hills(7.25 * dx + 1.26 * z + 51) * .085 + Math.sin(14 * dx - 4 * z) * .035;
      const fold = Math.min(.27, Math.abs(dx) * .64) + terrain * Math.min(1, Math.abs(dx) * 6 + Math.abs(z));
      const elevation = mix(raw * (1 + .46 * travel), h * fold, rise * (.4 + .54 * Math.min(1, Math.abs(z))));
      return [x, summit + (elevation + h * (Math.abs(z) * .18 + z * .207 + .052 * Math.sin(z * 8 + dx * 11) * z) * rise) * near];
    };
    const rows = Math.ceil(58 * rise);
    const perSpan = Math.ceil(224 / (pts.length - 1));
    const count = perSpan * (pts.length - 1);
    const extra = count * rise * .63;
    for (let i = -rows; i <= rows; ++i) {
      const z = i / 58;
      const weight = i === 0 ? 1 : clamp(rows - Math.abs(i) + .5) * rise;
      c.beginPath();
      const sparks = [];
      for (let n = -Math.ceil(extra); n <= count + Math.ceil(extra); n++) {
        const j = clamp(n, -extra, count + extra) / perSpan;
        const [x, y] = project(z, j);
        c.lineTo(x, y);
        if ((n + i * 17) % 15 === 0) sparks.push([x, y]);
      }
      c.save();
      c.globalAlpha = weight;
      if (i === 0) {
        c.shadowColor = "#ff9d47"; c.shadowBlur = 14 * ignition;
        c.strokeStyle = "#ffcc8e"; c.lineWidth = 4 - rise * 1.65;
      } else {
        c.strokeStyle = i % 13 === 0 ? "#ffbc7166" : i < 0 ? "#82c6ff57" : "#58a6ea98";
        c.lineWidth = 1.18;
      }
      c.stroke(); c.shadowBlur = 0;
      c.lineTo(project(z, (count + extra) / perSpan)[0], h * 2);
      c.lineTo(project(z, -extra / perSpan)[0], h * 2); c.closePath();
      c.globalAlpha *= ease(.31, .465, u);
      c.fillStyle = i === 0 ? "#020710ab" : "#0207112b"; c.fill();
      if (i !== 0) {
        for (const [x, y] of sparks)
          circle(c, x, y, .85 + .5 * noise(i + 271), "#b3deffb3");
      }
      c.restore();
    }
    light(c, sx, sy, 4 + 64 * day, (.53 + .47 * day) * ignition);
    if (wipe > 0) {
      c.save();
      // Light moves radially across the entire frame; the disc stays pinned.
      const radius = Math.hypot(w, h) * wipe;
      const rim = 145;
      const g = c.createRadialGradient(sx, sy, Math.max(0, radius - rim), sx, sy, radius + rim);
      g.addColorStop(0, "#fff6d9"); g.addColorStop(.52, "#ffce87bd"); g.addColorStop(1, "#ffb56a00");
      c.globalAlpha = ease(0, .09, wipe);
      fill(c, g, 0, 0, w, h);
      c.beginPath(); c.arc(sx, sy, Math.max(0, radius - rim * .55), 0, tau); c.clip();
      printScene(s);
      c.restore();
    }
  }

  function dot({c, w, h, p, plate}, u) {
    paper(c, w, h);
    c.save(); c.globalAlpha = 1 - ease(.04, .37, u);
    c.drawImage(plate, 0, h * .16 * ease(.02, .43, u), w, h);
    c.restore();
    c.font = "500 100px " + serif;
    const a = c.measureText(p.stem).width / 100;
    c.font = "400 100px " + sans;
    const b = c.measureText(p.suffix).width / 100;
    const fs = Math.min(140, w * .79 / (a + b + .46));
    const x = (w + (a - b) * fs) * .5;
    const fall = ease(.09, .57, u);
    const y = mix(h * .307, h / 2 + .24 * fs, fall) - Math.sin(Math.PI * fall) * 46;
    circle(c, mix(w * .44, x, fall), y, mix(68, fs * .082, fall), "#c63720");
    const inA = ease(.32, .67, u), inB = ease(.45, .76, u);
    c.save(); c.globalAlpha = inA;
    type(c, p.stem, fs, x - .23 * fs - (1 - inA) * 90, h / 2, "#1e2a2c",
      {align: "right", face: serif});
    c.globalAlpha = inB;
    type(c, p.suffix, fs, x + .23 * fs + (1 - inB) * 58, h / 2 - .09 * fs,
      "#1e2a2c", {align: "left", weight: 400});
    c.restore();
  }

  function cover(c, image, w, h, anchor = .5) {
    const k = Math.max(w / image.width, h / image.height);
    c.drawImage(image, (w - image.width * k) * anchor, (h - image.height * k) / 2,
      image.width * k, image.height * k);
  }

  // Demonstration artwork only. Real UI pairs use the supplied pixels.
  function study(c, art, changed) {
    fill(c, "#fff", 0, 0, 1200, 730);
    fill(c, "#edece8", 0, 0, 800, 730);
    fill(c, "#ffffff", 0, 0, 1200, 70);
    type(c, "群山之间", 23, 36, 38, "#172123", {align: "left", weight: 600});
    type(c, "01    /    08", 19, 1156, 38, "#53606b", {align: "right"});
    c.save();
    c.translate(52, 204);
    c.beginPath(); c.rect(0, 0, 696, 392); c.clip();
    fill(c, "#f6efde", 0, 0, 696, 392);
    c.drawImage(art, 0, 0, 696, 392);
    circle(c, 449, 96, 35, changed ? "#c63720" : "#233f52");
    type(c, "群山之间", 53, 78, 101, "#1e3038", {align: "left", face: serif, weight: 600});
    c.restore();
    type(c, "形状填充", 31, 844, 236, "#20262f", {align: "left", weight: 600});
    type(c, "最近使用", 22, 844, 294, "#6a7177", {align: "left"});
    const colors = ["#233f52", "#c63720", "#dd964a", "#97a5a1"];
    colors.forEach((color, i) => {
      if (i === Number(changed)) circle(c, 875 + 79 * i, 365, 33, color);
      circle(c, 875 + 79 * i, 365, 30, "#fff");
      circle(c, 875 + 79 * i, 365, 25, color);
    });
    rule(c, "#e4e6e9", 1.5, 844, 435, 1145, 435);
    type(c, "不透明度", 22, 844, 500, "#6a7177", {align: "left"});
    type(c, "100%", 23, 1145, 500, "#203041", {align: "right"});
    rule(c, "#313940", 4, 844, 553, 1136, 553);
    circle(c, 1136, 553, 10, "#313940");
  }
  function focus({c, w, h, p, media, plate}, u) {
    fill(c, gradient(c, 0, h, ["#cdd8e1", "#e7e9eb", "#c3ccd2"]), 0, 0, w, h);
    const shot = u < .5 ? media.before : media.after;
    const W = shot?.width || 1200, H = shot?.height || 730;
    const [tx, ty] = shot ? p.target : [.795, .5];
    const move = ease(.045, .4, u) - ease(.64, .972, u);
    const s = Math.min(.865 * w / W, .79 * h / H) * mix(1, p.zoom, move);
    // Keep both the poster title and the palette visible in the study. A real
    // crop follows the supplied point even for a target near the screenshot edge.
    const x = w / 2 - W * s / 2 + (.5 - (shot ? tx : .535)) * W * s * move;
    const y = h / 2 - H * s / 2 + (.5 - ty) * H * s * move;
    const px = x + tx * W * s, py = y + ty * H * s;
    c.save(); c.translate(x, y); c.scale(s, s);
    c.shadowColor = "#101d3249"; c.shadowBlur = 39; c.shadowOffsetY = 23;
    c.beginPath(); c.roundRect(0, 0, W, H, shot ? 0 : 17);
    c.fillStyle = "white"; c.fill(); c.clip(); c.shadowColor = "transparent";
    if (shot) c.drawImage(shot, 0, 0);
    else study(c, plate, u >= .5);
    c.restore();

    const travel = ease(.085, .432, u);
    const nx = mix(w * (tx > .5 ? .28 : .72), px, travel);
    const ny = mix(h * .625, py, travel) - 68 * Math.sin(travel * Math.PI);
    const press = ease(.43, .49, u) - ease(.5, .566, u);
    const ring = ease(.495, .693, u);
    c.save();
    c.globalAlpha = Math.sin(ring * Math.PI);
    c.strokeStyle = "#233a5f7a"; c.lineWidth = 2;
    c.beginPath(); c.arc(px, py, 17 + ring * 51, 0, tau); c.stroke();
    c.globalAlpha = ease(.035, .113, u) * (1 - ease(.68, .81, u));
    cursor(c, nx + 67 * ease(.57, .78, u), ny + 76 * ease(.575, .79, u), press);
    c.restore();
  }

  // Ten seconds of story time. Resizing or seeking never changes the data.
  function revise({c, w, h, p}, u) {
    const t = u * 10, tall = h > w, ink = "#102344";
    const colors = ["#155ce6", "#ee602d"], light = ["#57c5fa", "#ffb155"];
    function pill(x, y, width, height, style) {
      c.beginPath(); c.roundRect(x - width / 2, y - height / 2, width, height, 12);
      c.fillStyle = style; c.fill();
    }
    if (t >= 6.2 && t < 7) {
      night(c, w, h);
      const grow = ease(6.2, 6.45, t), size = Math.min(154, w * .14);
      c.font = "700 " + size + "px " + sans;
      const width = Math.min(w * .6, c.measureText(p.lines[2]).width);
      type(c, p.lines[2], size, w / 2 - 70, h / 2, "#fff", {weight: 700, max: width});
      light.forEach((color, i) => pill((w + width) / 2 - 14 + i * 47, h / 2, 26, 26 + 94 * grow, color));
      return;
    }
    fill(c, gradient(c, 0, h, ["#fcfdff", "#f2f6ff"]), 0, 0, w, h);
    const head = tall ? .096 : .08;
    type(c, p.title, 40, w * .075, h * head, ink, {align: "left", weight: 600, max: w * .57});
    type(c, "功能示意", 31, w * .925, h * head, "#506079", {align: "right"});
    const cue = t < 2.8 ? 0 : t < 6.2 ? 1 : 3;
    const appear = cue === 1 ? ease(2.8, 3.03, t) : cue === 3 ? ease(7, 7.24, t) : 1;
    c.save();
    c.globalAlpha = cue === 0 ? 1 - ease(2.58, 2.8, t) : appear;
    type(c, p.lines[cue], tall ? 77 : 80, w / 2, h * (head + .105) + 18 * (1 - appear),
      ink, {weight: 700, max: w * .86});
    c.restore();

    const zoom = ease(.38, 1.03, t) - ease(2.09, 2.74, t);
    const pivot = ease(3.48, 4.38, t);
    // The legend moves around the data. Make room at the side before it travels vertically.
    const down = ease(4.8, 5.27, t), up = ease(8.26, 8.87, t);
    const side = ease(4.31, 4.8, t) - ease(5.27, 5.79, t) + ease(7.64, 8.26, t);
    const lx = mix(w * (.35 + .15 * down), w * .842, side);
    const ly = h * (.317 + .565 * down - .287 * up);
    const gap = Math.min(w * .201, 202);
    const spread = gap * (1 - ease(.34, 1, side));
    const n = p.labels.length, peak = Math.max(...p.values.flat());
    const step = w * .8 / n, row = h * .41 / n, base = h * .794;
    const a = pivot * Math.PI / 2, bend = Math.sin(Math.PI * pivot);
    const thickness = mix(Math.min(74, step * .304), Math.min(48, row * .30), pivot);
    const startX = w * .216, endX = w * (.76 - .17 * side);
    const opacity = 1 - ease(.30, .78, t) + ease(2.39, 2.86, t);
    const vertical = 1 - ease(3.41, 3.63, t), horizontal = ease(4.23, 4.46, t);
    c.save();
    c.globalAlpha = opacity * vertical;
    rule(c, "#b8c6dd", 2, w * .10, base, w * .90, base);
    c.globalAlpha = opacity * horizontal;
    rule(c, "#b8c6dd", 2, startX, h * .39, startX, h * .80);
    for (let j = 0; j < n; j++) {
      const x = .10 * w + (j + .5) * step, y = .39 * h + (j + .5) * row;
      c.globalAlpha = opacity * vertical;
      type(c, p.labels[j], 39, x, base + 53, ink, {max: step * .89});
      c.globalAlpha = opacity * horizontal;
      type(c, p.labels[j], 39, startX - 26, y, ink, {align: "right", max: startX - w * .074});
      for (let i = 0; i < 2; i++) {
        // Both bars use the same moving baseline and normal. Only length encodes the value.
        const value = p.values[j][i], offset = (i - .5) * thickness * 1.21;
        const bx = mix(x, startX, pivot) + offset * Math.cos(a);
        const by = mix(base, y, pivot) + offset * Math.sin(a) + .061 * h * bend;
        const length = value / peak * mix(.316 * h, endX - startX, pivot) * (1 - .56 * bend);
        if (length > 0) {
          c.save(); c.globalAlpha = opacity;
          c.translate(bx, by); c.rotate(a);
          pill(0, -length / 2, thickness, length, gradient(c, -length, length, [light[i], colors[i]]));
          c.restore();
        }
        c.globalAlpha = opacity * vertical;
        type(c, String(value), 33, bx, by - length - 31, ink, {weight: 600, max: thickness * 1.1});
        c.globalAlpha = opacity * horizontal;
        type(c, String(value), 33, bx + length + 15, by, ink, {weight: 600, align: "left", max: w * .114});
      }
    }
    c.globalAlpha = opacity;
    p.series.forEach((label, i) => {
      const x = lx + (i - .5) * spread;
      const y = ly + (i - .5) * 67 * ease(0, .66, side);
      circle(c, x - gap * .32, y, 12, colors[i]);
      type(c, label, 35, x - gap * .32 + 28, y, ink, {align: "left", max: gap * .60});
    });
    c.restore();

    // A question draws attention. Wait for the next instruction before clicking.
    const button = 1 - ease(3.68, 4.14, t);
    const press = ease(3.33, 3.47, t) - ease(3.47, 3.64, t);
    const scale = 1 + zoom * (tall ? .88 : 1.12);
    const x = w * mix(.77, .5, zoom), y = h * mix(.317, .528, zoom);
    if (button > 0) {
      c.save(); c.globalAlpha = button;
      c.translate(x, y); c.scale(scale, scale);
      const mark = ease(.99, 1.71, t) - ease(2.11, 2.54, t);
      if (mark > 0) {
        c.beginPath(); c.ellipse(0, 0, 182, 78, -.034, .51, .51 + mark * tau);
        c.lineWidth = 6; c.lineCap = "round"; c.strokeStyle = colors[0]; c.stroke();
      }
      c.scale(1 - press * .085, 1 - press * .085);
      pill(0, 0, 295, 87, "#dceaff");
      for (let i = 0; i < 3; i++) {
        const height = [24, 40, 32][i];
        pill(-114 + i * 14, 19 - height / 2, 9, height, colors[0]);
      }
      type(c, p.control, 38, 9, 0, ink, {weight: 600, max: 162});
      rule(c, ink, 4, 103, -5, 113, 5); rule(c, ink, 4, 113, 5, 123, -5);
      c.restore();
    }
    const reach = ease(.04, 1.04, t), follow = ease(3.68, 4.47, t);
    const pointerX = mix(x + 103 * scale, lx + spread / 2 + gap * .48, follow);
    const pointerY = mix(y + (43 - 36 * ease(2.91, 3.33, t)) * scale, ly + 9, follow);
    c.save(); c.globalAlpha = ease(.04, .32, t) * (1 - ease(8.98, 9.42, t));
    c.translate(mix(w * .6, pointerX, reach), mix(h * .37, pointerY, reach));
    c.scale(scale, scale); cursor(c, 0, 0, press);
    c.restore();
  }

  function reframe({c, w, h, p, plate, media}, u) {
    night(c, w, h);
    const scales = p.ratios.map(r => {
      const [x, y] = r.split(":");
      return x / y;
    });
    const k = clamp((u - .09) / .82) * (scales.length - 1);
    const i = Math.min(scales.length - 2, Math.floor(k));
    const mixRatio = ease(.27, .93, k - i);
    const r = mix(scales[i], scales[i + 1], mixRatio);
    const W = Math.min(w * .79, h * .725 * r), H = W / r;
    const x = (w - W) / 2, y = h * .47 - H / 2;
    const vertical = ease(1.47, .68, r);
    c.save(); c.translate(x, y);
    c.shadowColor = "#0007"; c.shadowBlur = 33; c.shadowOffsetY = 15;
    fill(c, "#efe7d7", 0, 0, W, H); c.shadowColor = "transparent";
    c.beginPath(); c.rect(0, 0, W, H); c.clip();
    if (media.image) {
      cover(c, media.image, W, H);
      fill(c, gradient(c, 0, H * .65, ["#08121aca", "#08121a00"]), 0, 0, W, H * .65);
    } else {
      paper(c, W, H);
      circle(c, W * mix(.74, .655, vertical), H * mix(.26, .411, vertical),
        Math.min(W, H) * .081, "#c63720");
      const ph = Math.max(W * .56, H * .74);
      const pw = ph * plate.width / plate.height;
      c.drawImage(plate, (W - pw) / 2, H - ph, pw, ph);
    }
    const color = media.image ? "#fff" : "#1e2d30";
    const base = Math.min(W, H);
    const tx = W * mix(.093, .1, vertical), ty = H * mix(.275, .207, vertical);
    type(c, p.title, base * mix(.133, .154, vertical), tx, ty, color,
      {face: serif, weight: 600, align: "left", max: W * mix(.53, .82, vertical)});
    type(c, p.subtitle, base * .043, tx + base * .005, ty + base * .134, color,
      {weight: 500, tracking: base * .009, align: "left", max: W * .62});
    c.restore();
    for (const sx of [-1, 1]) for (const sy of [-1, 1]) {
      const ax = w / 2 + sx * (W / 2 + 14), ay = h * .47 + sy * (H / 2 + 14);
      rule(c, "#abb8c7", 1.65, ax, ay, ax - sx * 19, ay);
      rule(c, "#abb8c7", 1.65, ax, ay, ax, ay - sy * 19);
    }
    const gap = Math.min(w * .72 / p.ratios.length, 203);
    const start = (w - (p.ratios.length - 1) * gap) * .5;
    const baseline = h * .915;
    p.ratios.forEach((name, j) => {
      const on = Math.abs(j - i - mixRatio) <= .5;
      type(c, name, 31, start + j * gap, baseline, on ? "#ffce8d" : "#94a3b6", {max: gap * .85});
    });
    const ax = start + (i + mixRatio) * gap;
    rule(c, "#ffce8d", 3.2, ax - 27, baseline + 32, ax + 27, baseline + 32);
  }

  // Find the marked substring in the original source. Anchor both the highlighter
  // and connector to measured glyph positions, not to guessed character counts.
  function trace({c, w, h, p}, u) {
    paper(c, w, h);
    const tall = w / h < 1.3, lines = p.quote.split("\n");
    const left = w * (tall ? .11 : .09), usable = w * (tall ? .78 : .435);
    c.font = "500 100px " + serif;
    const longest = Math.max(...lines.map(line => c.measureText(line).width)) / 100;
    const fs = Math.min(68, usable / longest, h * (tall ? .32 : .49) / (lines.length * 1.7));
    const step = fs * 1.78;
    const top = h * (tall ? .336 : .52) - step * (lines.length - 1) / 2;
    const bottom = top + (lines.length - 1) * step;
    const ink = "#172825", vermilion = "#b33a23";
    const label = (text, x, y) => {
      rule(c, vermilion, 3, x, y, x + 36, y);
      type(c, text, 27, x + 55, y, "#7a4437", {align: "left", tracking: 3, max: usable * .64});
    };
    label(p.source, left, top - 108);
    const idx = lines.findIndex(line => line.includes(p.mark));
    c.font = "500 " + fs + "px " + serif;
    const prefix = lines[idx].split(p.mark)[0];
    const x = left + c.measureText(prefix).width, y = top + idx * step;
    const tw = c.measureText(prefix + p.mark).width - (x - left);
    const read = ease(.165, .36, u);
    fill(c, "#f3c66e8c", x - 3, y - fs * .43, (tw + 6) * read, fs * 1.01);
    lines.forEach((line, n) => type(c, line, fs, left, top + n * step, ink, {align: "left", face: serif}));
    const toX = tall ? w * .17 : w * .655;
    const toY = tall ? h * .739 : h * .50;
    const path = new Path2D();
    const edgeY = y + fs * .665, ex = x + tw;
    path.moveTo(x, edgeY);
    path.bezierCurveTo(x + .37 * tw, edgeY - 5, ex - .18 * tw, edgeY + 3, ex, edgeY - 2);
    const margin = left + usable + w * .027;
    const tx = toX - 33, ty = toY - 69;
    const endOfLine = left + c.measureText(lines[idx]).width;
    path.lineTo(Math.max(ex, endOfLine), edgeY - 2);
    if (tall) {
      path.bezierCurveTo(margin, edgeY, margin, bottom + 36, margin, bottom + 68);
      path.bezierCurveTo(margin, ty, tx, bottom + 55, tx, ty);
    } else path.bezierCurveTo(margin + 27, edgeY, margin - 12, ty, tx, ty);
    const length = 2 * (w + h);
    c.save(); c.strokeStyle = vermilion; c.lineWidth = 2.8; c.lineCap = "round";
    const distance = tw + (tall ? (margin - ex) + (margin - tx) + (ty - edgeY) : endOfLine - ex + Math.abs(tx - endOfLine) + Math.abs(ty - edgeY));
    c.setLineDash([distance * 1.12 * ease(.222, .657, u), length]);
    if (u > .222) c.stroke(path);
    c.restore();
    const show = ease(.585, .755, u);
    c.save(); c.globalAlpha = show;
    circle(c, tx, ty, 6, vermilion); label(p.label, toX, ty);
    type(c, p.result, tall ? 123 : 95, toX - 5, toY + 36 + 19 * (1 - show), vermilion,
      {align: "left", face: serif, weight: 600, max: w * (tall ? .73 : .297)});
    c.restore();
  }

  const painters = {edit, ridge, dot, focus, revise, reframe, trace};
  function mount(canvas, id, props, media = {}) {
    const p = optionsFor(id, props), c = canvas.getContext("2d");
    const k = Math.min(canvas.width, canvas.height) / 1000;
    const w = canvas.width / k, h = canvas.height / k;
    const texture = grain(c);
    if (id === "focus" && p.before && (!media.before || !media.after ||
        media.before.width !== media.after.width || media.before.height !== media.after.height))
      throw Error("截图缺失或前后尺寸不一致");
    if (id === "reframe" && p.image && !media.image) throw Error("缺少封面图片");
    const scene = {c, w, h, p, media};
    const resolution = Math.min(1450, Math.max(240, Math.min(canvas.width, canvas.height) * 1.2));
    if (id === "ridge" || id === "dot") scene.plate = paintPlate(w / h, resolution);
    if ((id === "focus" && !p.before) || (id === "reframe" && !p.image)) scene.plate = paintPlate(16 / 9, resolution);
    const draw = shots[id].fx ? StoryToFilmTransitions.mount(id, scene,
      {mix, clamp, ease, noise, fill, circle, halo, gradient, type, sans, rule}) : u => painters[id](scene,u);
    return progress => {
      c.save();
      if (shots[id].fx) c.clearRect(0, 0, canvas.width, canvas.height);
      c.setTransform(k, 0, 0, k, 0, 0);
      draw(clamp(progress));
      c.restore();
      c.save(); c.globalAlpha = id === "focus" ? 0 : .73;
      fill(c, texture, 0, 0, canvas.width, canvas.height);
      c.restore();
    };
  }
  return {mount, cursor, editNumber};
})();
