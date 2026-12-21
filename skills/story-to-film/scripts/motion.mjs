#!/usr/bin/env node
// Build one portable HyperFrames composition and a cut.py-compatible shot, in a new directory.
import { parseArgs } from "node:util";
import { execFileSync } from "node:child_process";
import { copyFileSync, existsSync, mkdirSync, readFileSync, realpathSync, writeFileSync } from "node:fs";
import { dirname, extname, join, resolve } from "node:path";
import { fileURLToPath } from "node:url";
import { createRequire } from "node:module";
import "../assets/motion/catalog.js";

const { shots, optionsFor } = globalThis.StoryToFilmCatalog;
const library = fileURLToPath(new URL("../assets/motion/", import.meta.url));
const version = "0.10.41";
const read = file => readFileSync(file, "utf8");
const pretty = obj => JSON.stringify(obj, null, 2);

// Prefer a matching local package. Even an offline npx lookup can require registry metadata.
function runtime() {
  let root;
  try {
    const pkg = createRequire(import.meta.url).resolve("hyperframes/package.json",
      {paths: [process.cwd(), library]});
    if (JSON.parse(read(pkg)).version === version) root = dirname(pkg);
  } catch (error) {
    if (error.code !== "MODULE_NOT_FOUND" && error.code !== "ERR_PACKAGE_PATH_NOT_EXPORTED") throw error;
  }
  if (!root) {
    const path = execFileSync("npx", ["--yes", "--prefer-offline", "--package=hyperframes@" + version,
      "--", "which", "hyperframes"], {encoding: "utf8", cwd: library}).trim();
    root = dirname(dirname(realpathSync(path)));
  }
  const cli = join(root, "bin/hyperframes.mjs");
  const gsap = join(root, "dist/vendor/npm/gsap@3.14.2/dist/gsap.min.js");
  if (JSON.parse(read(join(root, "package.json"))).version !== version || !existsSync(cli) || !existsSync(gsap))
    throw Error("Expected HyperFrames " + version + " and its bundled GSAP runtime");
  return {cli, gsap};
}

function probe(file) {
  const result = execFileSync("ffprobe", ["-v", "error", "-select_streams", "v:0",
    "-show_entries", "stream=width,height,nb_frames,r_frame_rate", "-of", "json", file]);
  return JSON.parse(result).streams[0];
}

// Derive only the visuals. The portable composition never needs the source clip or narration.
function audioLevels(file) {
  const pcm = execFileSync("ffmpeg", ["-v", "error", "-i", file, "-map", "0:a:0",
    "-ar", "8000", "-ac", "1", "-f", "s16le", "-"], {maxBuffer:64*1024*1024});
  const n = pcm.length / 2;
  if (!n) throw Error("No audio samples");
  const samples = Math.min(256,n);
  const values = Array.from({length:samples}, (_, i) => {
    const start = Math.floor(i*n/samples), end = Math.floor((i+1)*n/samples);
    let sum = 0;
    for (let j=start; j<end; j++) sum += pcm.readInt16LE(j*2) ** 2;
    return Math.sqrt(sum/(end-start));
  });
  const peak = Math.max(1,...values);
  return values.map(v => Math.round(1000*v/peak)/1000);
}

function exposures(file, count) {
  const info = JSON.parse(execFileSync("ffprobe", ["-v", "error", "-select_streams", "v:0",
    "-show_entries", "format=duration:stream=duration,avg_frame_rate", "-of", "json", file]));
  const stream = info.streams?.[0];
  const duration = Number(stream?.duration || info.format?.duration);
  if (!stream || !Number.isFinite(duration) || duration <= 0) throw Error("Expected a video with a known duration");
  const [num, den] = stream.avg_frame_rate.split("/").map(Number);
  const last = Math.max(0, duration - (num ? den/num : .1));
  return Array.from({length:count}, (_,i) => {
    const key = "frame"+i, name = key+".jpg";
    const at = Math.min(last, (i+.5)*duration/count);
    const bytes = execFileSync("ffmpeg", ["-v", "error", "-ss", at.toFixed(6), "-i", file,
      "-map", "0:v:0", "-frames:v", "1", "-vf", "scale=1280:1280:force_original_aspect_ratio=decrease",
      "-q:v", "2", "-c:v", "mjpeg", "-f", "image2pipe", "-"], {maxBuffer:8*1024*1024});
    if (!bytes.length) throw Error("No video frame at " + at.toFixed(3) + "s");
    return {key, name, bytes};
  });
}

function build() {
  const {positionals: [id, path, ...rest], values} = parseArgs({
    allowPositionals: true,
    options: {data: {type: "string"}, size: {type: "string", default: "1920x1080"},
      fps: {type: "string", default: "30"}, frames: {type: "string"}, render: {type: "boolean"},
      help: {type: "boolean", short: "h"}}
  });
  if (!id || id === "list" || values.help) {
    console.log("node motion.mjs SHOT NEW_DIRECTORY [--data props.json] [--size 1920x1080] [--fps 30] [--frames N] [--render]");
    for (const [key, s] of Object.entries(shots)) console.log(key.padEnd(10), s.title, s.seconds + "s", s.tag);
    return;
  }
  if (!path || rest.length) throw Error("Supply one shot id and one new output directory. See --help.");
  const dir = resolve(path);
  const props = optionsFor(id, values.data ? JSON.parse(read(values.data)) : {});
  const meta = shots[id];
  const fps = Number(values.fps);
  if (![24, 25, 30, 50, 60, 120, 240].includes(fps)) throw Error("Unsupported integer fps");
  const frames = values.frames === undefined ? Math.round(meta.seconds * fps) : Number(values.frames);
  if (!Number.isSafeInteger(frames) || frames < 1) throw Error("--frames must be a positive integer");
  const size = values.size.split("x").map(Number);
  if (size.length !== 2 || !size.every(n => Number.isInteger(n) && n > 0 && n % 2 === 0))
    throw Error("--size must be WIDTHxHEIGHT in positive even pixels");
  const [width, height] = size;
  if (existsSync(dir)) throw Error("Use a new output directory: " + dir);
  const files = [], base = values.data ? dirname(resolve(values.data)) : process.cwd();
  function image(key, path) {
    const src = resolve(base, path);
    const ext = extname(src).toLowerCase();
    if (![".jpg", ".jpeg", ".png", ".webp"].includes(ext)) throw Error("Use a local PNG, JPEG or WebP");
    const info = probe(src);
    if (!info?.width || Number(info.nb_frames) > 1) throw Error("Expected a still image: " + key);
    if (id === "focus" && key === "after" && (info.width !== files[0].width || info.height !== files[0].height))
      throw Error("Screenshots must have matching dimensions");
    const name = key + ext;
    files.push({key, name, src, ...info});
    return name;
  }
  for (const key of ["before", "after", "image"]) {
    if (props[key]) props[key] = image(key, props[key]);
  }
  if (props.audio) {
    props.levels = audioLevels(resolve(base, props.audio));
    props.audio = "";
  }
  if (props.video) {
    const batch = exposures(resolve(base, props.video), id === "ribbon" ? 8 : 20);
    files.push(...batch);
    props.images = batch.map(f => f.name);
    props.video = "";
  } else if (props.images) props.images = props.images.map((path,i) => image("frame"+i,path));
  const fx = meta.fx ? ["shaders.js","optics.js","transitions.js"] : [];
  function tag({key,name,src,bytes}) {
    // Chrome treats separate file:// images as cross-origin when used as WebGL textures.
    const type = extname(name).slice(1).replace(/^jpg$/, "jpeg");
    const url = meta.fx ? "data:image/"+type+";base64,"+(bytes || readFileSync(src)).toString("base64") : name;
    return '<img hidden id="' + key + '" src="' + url + '" alt="">';
  }
  const params = {
    ID: id, NAME: meta.title, W: width, H: height, SECONDS: frames / fps,
    // The terrain, close-up camera, film and full-frame effects intentionally cross the frame boundary.
    BLEED: id === "ridge" || id === "focus" || meta.fx ? " data-layout-allow-overflow" : "",
    PROPS: pretty(props).replaceAll("<", "\\u003c"),
    FX: fx.map(file => '<script src="' + file + '"></script>').join("\n  "),
    IMAGES: files.map(tag).join("\n  ")
  };
  const html = read(join(library, "shot.html")).replace(/\{\{([A-Z]+)\}\}/g, (_, name) => params[name]);
  const {cli, gsap} = runtime();
  mkdirSync(dirname(dir), {recursive: true});
  mkdirSync(dir);
  copyFileSync(gsap, join(dir, "gsap.min.js"));
  for (const {name, src, bytes} of files) {
    if (bytes) writeFileSync(join(dir,name), bytes);
    else copyFileSync(src, join(dir,name));
  }
  for (const file of ["catalog.js", ...fx, "motion.js"]) copyFileSync(join(library, file), join(dir, file));
  writeFileSync(join(dir, "index.html"), html);
  writeFileSync(join(dir, "props.json"), pretty(props) + "\n");
  writeFileSync(join(dir, "edit.json"), pretty({size, fps, shots: [
    {name: meta.title, file: "shot.mp4", frames}
  ]}) + "\n");
  console.log(dir, id, values.size, frames + "f", fps + " fps");
  if (!values.render) return;

  const env = {...process.env, HYPERFRAMES_SKIP_SKILLS: "1", HYPERFRAMES_NO_TELEMETRY: "1",
    HYPERFRAMES_NO_UPDATE_CHECK: "1"};
  const chrome = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome";
  if (!env.HYPERFRAMES_BROWSER_PATH && existsSync(chrome)) env.HYPERFRAMES_BROWSER_PATH = chrome;
  const run = (...args) => execFileSync(process.execPath, [cli, ...args], {
    cwd: dir, env, stdio: "inherit"
  });
  run("check", ".", "--timeout", "90000");
  run("render", ".", "--workers", "1", "--fps", String(fps), "--output", join(dir, "shot.mp4"));
  const out = probe(join(dir, "shot.mp4"));
  const [num, den] = out.r_frame_rate.split("/").map(Number);
  if (out.width !== width || out.height !== height || Number(out.nb_frames) !== frames || num / den !== fps)
    throw Error("Output does not match edit.json: " + pretty(out));
  console.log("Verified", join(dir, "shot.mp4"), frames + "f");
}

try { build(); }
catch (error) { console.error("motion:", error.message); process.exitCode = 1; }
