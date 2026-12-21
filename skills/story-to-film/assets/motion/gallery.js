// file:// preview. Only this player uses real time; renderers supply absolute frame numbers.
const $ = selector => document.querySelector(selector);
const film = $("#film"), slider = $("#seek"), editor = $("#data");
const ids = Object.keys(shots), buttons = {}, edits = {};
const tabs = [...document.querySelectorAll(".groups button")];
const groups = [ids.filter(k => !shots[k].fx), ids.filter(k => shots[k].fx)];
const picked = {}, files = $("#files"), nav = $("nav");
const sizes = {"16:9": [1280, 720], "3:4": [720, 960], "9:16": [720, 1280]};
const fps = 30;
let id, size = sizes["16:9"], draw, frames, frame, playing = false, start = 0;
let playlist = false, poster = false, request = 0;

for (const [key, recipe] of Object.entries(shots)) {
  const b = document.createElement("button");
  b.innerHTML = '<canvas width="256" height="144" aria-hidden="true"></canvas>' +
    '<span><strong></strong><small></small></span><span class="duration"></span>';
  b.querySelector("strong").textContent = recipe.title;
  b.querySelector("small").textContent = recipe.tag;
  b.querySelector(".duration").textContent = recipe.seconds.toFixed(1) + "s";
  if (!recipe.fx) Motion.mount(b.querySelector("canvas"), key, recipe.props)(recipe.poster);
  b.onclick = () => { playlist = false; select(key); play(0); };
  buttons[key] = b;
  nav.append(b);
}
// The preview page should not compile eleven GPU scenes just to display a list.
const stills = new Image();
stills.onload = () => {
  const width = stills.naturalWidth, height = width * 9 / 16;
  groups[1].forEach((key,i) => {
    const canvas = buttons[key].querySelector("canvas");
    canvas.getContext("2d").drawImage(stills, 0,i*height,width,height, 0,0,canvas.width,canvas.height);
  });
};
stills.src = "posters.webp";
tabs.forEach((button,i) => {
  button.querySelector("b").textContent = groups[i].length;
  button.onclick = () => { if (!groups[i].includes(id)) preview(groups[i][0]); };
});
function seek(f) {
  frame = Math.max(0, Math.min(frames - 1, f));
  try { draw(frame / frames); }
  catch (e) {
    $("#error").textContent = e.message;
    draw = () => {};
  }
  slider.value = frame;
  slider.style.setProperty("--pos", 100 * frame / (frames - 1) + "%");
  $("#counter").textContent = (frame === frames - 1 ? frames / fps : frame / fps).toFixed(2);
}
function transport() {
  $("#symbol").setAttribute("d", playing ? "M4 3h4v14H4zM12 3h4v14h-4z" : "M5 2 18 10 5 18Z");
  $("#play").setAttribute("aria-label", playing ? "暂停" : "播放");
  $("#all span").textContent = playlist ? "结束连播" : "全部连播";
  $("#group").hidden = !!playlist;
}
function stop() {
  cancelAnimationFrame(request);
  playing = false; transport();
}
function tick(now) {
  const next = Math.max(0, Math.floor((now - start) / 1000 * fps));
  if (next >= frames) {
    const index = playlist ? playlist.indexOf(id) + 1 : 0;
    if (playlist && index < playlist.length) { select(playlist[index]); play(0); }
    else { playlist = false; seek(frames - 1); stop(); }
    return;
  }
  if (frame !== next) seek(next);
  request = requestAnimationFrame(tick);
}
function play(f) {
  stop(); poster = false; playing = true; transport();
  seek(f); start = performance.now() - 1000 * f / fps;
  request = requestAnimationFrame(tick);
}
function toggle() {
  if (playing) stop();
  else play(poster || frame === frames - 1 ? 0 : frame);
}
function mount() {
  [film.width, film.height] = size;
  $(".stage").dataset.tall = size[1] > size[0];
  $("#error").textContent = "";
  try {
    const data = edits[id] || shots[id].props;
    draw = Motion.mount(film, id, data, sources(data));
  } catch (error) {
    $("#error").textContent = error.message;
    draw = () => {};
  }
  $("#cmd").textContent = "node scripts/motion.mjs " + id + " work/" + id +
    " --size " + size.join("x") + " --data " + id + ".json --render";
}
function select(key) {
  id = key; const item = shots[id];
  frames = Math.round(fps * item.seconds);
  slider.max = frames - 1;
  $("#name").textContent = item.title;
  $("#id").textContent = id;
  $("#note").textContent = item.note;
  $("#length").textContent = item.seconds.toFixed(2);
  $("#msg").textContent = "";
  editor.value = JSON.stringify(edits[id] || item.props, null, 2);
  const group = Number(!!item.fx);
  tabs.forEach((b,i) => b.setAttribute("aria-pressed", String(i === group)));
  for (const k of ids) {
    buttons[k].setAttribute("aria-current", String(k === id));
    buttons[k].hidden = !groups[group].includes(k);
  }
  const button = buttons[id], top = button.getBoundingClientRect().top - nav.getBoundingClientRect().top;
  if (top < 0 || top + button.offsetHeight > nav.clientHeight)
    nav.scrollTop += top - (nav.clientHeight - button.offsetHeight)/2;
  const p = item.props;
  $("#pick").hidden = !("image" in p || "before" in p || "images" in p);
  $("#pick").textContent = p.images ? "选择多张图" : "before" in p ? "选择前后两张图" : "选择图片";
  files.multiple = !!p.images || "before" in p;
  if (location.hash !== "#"+key) history.replaceState(null, "", "#"+key);
  mount();
}
for (const b of document.querySelectorAll(".ratios button")) {
  b.onclick = () => {
    for (const el of b.parentElement.children) el.setAttribute("aria-pressed", String(el === b));
    size = sizes[b.textContent];
    mount();
    if (playing) play(frame); else seek(frame);
  };
}
$("#play").onclick = $(".stage").onclick = toggle;
$("#replay").onclick = () => play(0);
$("#all").onclick = () => {
  playlist = playlist ? false : ids;
  if (playlist) { select(ids[0]); play(0); }
  else stop();
};
$("#group").onclick = () => {
  playlist = groups[Number(!!shots[id].fx)];
  select(playlist[0]); play(0);
};
slider.oninput = () => { stop(); poster = false; seek(Number(slider.value)); };
document.addEventListener("keydown", e => {
  if (e.target.matches("textarea,input,summary,button") || e.altKey || e.ctrlKey || e.metaKey) return;
  if (e.code === "Space") { e.preventDefault(); toggle(); }
  if (e.key === "ArrowLeft" || e.key === "ArrowRight") {
    e.preventDefault(); stop(); poster = false; seek(frame + (e.key === "ArrowRight" ? 1 : -1));
  }
});
function sources(data, local = picked[id]) {
  const media = {};
  function add(key,name) {
    if (!name) return;
    const img = local?.get(name);
    if (!img) throw Error("请先选择对应的本机图片，或保存参数后用下方命令渲染。");
    media[key] = img;
  }
  for (const key of ["before","after","image"]) add(key,data[key]);
  data.images?.forEach((name,i) => add("frame"+i,name));
  if (id === "focus" && media.before &&
      (media.before.width !== media.after.width || media.before.height !== media.after.height))
    throw Error("前后截图尺寸要相同。");
  return media;
}
function update(data) {
  if (id === "edit" || id === "ridge") edits.edit = edits.ridge = data;
  else edits[id] = data;
  playlist = false; select(id); play(0);
}
$("#reset").onclick = () => { delete picked[id]; update(shots[id].props); };
$("#pick").onclick = () => files.click();
files.onchange = async () => {
  const key = id, list = Array.from(files.files);
  files.value = "";
  if (!list.length) return;
  try {
    const data = JSON.parse(editor.value), props = shots[key].props;
    const names = list.map(f => f.name);
    if (new Set(names).size !== names.length) throw Error("请选择文件名不同的图片。");
    if (props.images) {
      data.images = names; data.video = "";
      if (data.image && !names.includes(data.image)) data.image = "";
    } else if ("before" in props) {
      if (names.length !== 2) throw Error("请同时选两张图片。第一张为切换前，第二张为切换后。");
      [data.before,data.after] = names;
    } else data.image = names[0];
    const valid = optionsFor(key,data), local = new Map();
    for (const file of list) {
      const img = new Image(), url = URL.createObjectURL(file);
      try { img.src = url; await img.decode(); local.set(file.name,img); }
      finally { URL.revokeObjectURL(url); }
    }
    if (id !== key) return;
    sources(valid,local);
    picked[key] = local;
    update(valid);
  } catch (e) { if (key === id) $("#msg").textContent = e.message; }
};
$("#apply").onclick = () => {
  try {
    const data = optionsFor(id, JSON.parse(editor.value));
    if (data.audio || data.video) throw Error("视频和音频请保存参数后用下方命令渲染。");
    sources(data);
    update(data);
  } catch (e) { $("#msg").textContent = e.message; }
};
$("#save").onclick = () => {
  try {
    const props = optionsFor(id, JSON.parse(editor.value));
    const a = document.createElement("a");
    a.href = URL.createObjectURL(new Blob([JSON.stringify(props, null, 2)], {type:"application/json"}));
    a.download = id + ".json"; a.click();
    setTimeout(() => URL.revokeObjectURL(a.href), 1000);
    $("#msg").textContent = "已生成 " + a.download;
  } catch (e) { $("#msg").textContent = e.message; }
};
function preview(key) {
  playlist = false;
  stop(); select(key); poster = true;
  seek(Math.round(frames * shots[id].poster));
}
function fromHash() {
  const key = location.hash.slice(1);
  preview(ids.includes(key) ? key : "ridge");
}
window.addEventListener("hashchange",fromHash);
fromHash();
