// Portrait ACK : construit un film à partir du kit commun.
// Usage : node ../feg-portrait-kit/tools/build.mjs <projet> [--only=scene1,scene2]
// Lit <projet>/tools/film.json et <projet>/audio_meta.json, copie le kit (assets, scènes) dans le projet,
// écrit <projet>/assets/cues.js (temps des phrases, des mots, des ancres, fenêtres des scènes) et index.html.
import { readFileSync, writeFileSync, existsSync, mkdirSync, cpSync, readdirSync } from "node:fs";
import { dirname, join, resolve } from "node:path";
import { fileURLToPath } from "node:url";

const KIT = join(dirname(fileURLToPath(import.meta.url)), "..");
const ROOT = resolve(process.argv[2] || ".");
const ONLY = (process.argv.find((a) => a.startsWith("--only=")) || "").slice(7).split(",").filter(Boolean);
const film = JSON.parse(readFileSync(join(ROOT, "tools/film.json"), "utf8"));
const meta = JSON.parse(readFileSync(join(ROOT, "audio_meta.json"), "utf8"));
const lineDefs = JSON.parse(readFileSync(join(ROOT, "tools/lines.json"), "utf8"));
const r3 = (x) => Math.round(x * 1000) / 1000;
const norm = (s) =>
  String(s)
    .toLowerCase()
    .normalize("NFD")
    .replace(/[\u0300-\u036f]/g, "")
    .replace(/[^a-z0-9%]+/g, "");

// ----- 1. copie du kit
mkdirSync(join(ROOT, "assets"), { recursive: true });
mkdirSync(join(ROOT, "compositions"), { recursive: true });
for (const d of ["fonts", "img", "sfx", "geo"]) if (existsSync(join(KIT, "assets", d))) cpSync(join(KIT, "assets", d), join(ROOT, "assets", d), { recursive: true });
for (const f of ["kit.js", "kit.css", "draw.js"]) cpSync(join(KIT, "assets", f), join(ROOT, "assets", f));
for (const sc of film.scenes) {
  const src = join(KIT, "compositions", sc.id + ".html");
  if (existsSync(src)) cpSync(src, join(ROOT, "compositions", sc.id + ".html"));
}

// ----- 2. phrases : ordre des passes de lines.json, silences de film.json
const order = lineDefs.passes ? lineDefs.passes.flat() : lineDefs.lines.map((L) => L.id);
let t = film.lead;
const lines = {};
order.forEach((id, i) => {
  const v = meta.lines[id];
  if (!v) throw new Error("phrase absente de audio_meta.json : " + id);
  if (i > 0) t += film.gaps?.[id] ?? film.gap;
  // b : le mot sans son article élidé (« l'humilité » → « humilite ») pour les ancres
  const words = (v.words || []).map((w) => ({ w: w.text, n: norm(w.text), b: norm(w.text.replace(/^(?:[ldnsjmtc]|qu)['’]/i, "")), s: r3(t + w.start), e: r3(t + w.end) }));
  lines[id] = { id, start: r3(t), end: r3(t + v.duration), dur: r3(v.duration), src: v.path, words };
  t += v.duration;
});
const lastEnd = lines[order[order.length - 1]].end;
const total = r3(lastEnd + film.tail);

// ancre : "L05" (début), "L05$" (fin), "L05:mot" (début du mot), "L05:mot$" (fin du mot), "L05:mot#2"
// (2e occurrence), suffixe "+0.3" / "-0.2" ; ou "@12.5" (temps absolu)
const at = (spec) => {
  const m = /^(@[\d.]+|[A-Z]\d+)(?::([^#$+\-]+(?:-[^#$+\-]+)*?))?(?:#(\d+))?(\$)?([+-][\d.]+)?$/.exec(spec.trim());
  if (!m) throw new Error("ancre illisible : " + spec);
  const off = m[5] ? parseFloat(m[5]) : 0;
  if (m[1][0] === "@") return r3(parseFloat(m[1].slice(1)) + off);
  const L = lines[m[1]];
  if (!L) throw new Error("phrase inconnue dans l'ancre : " + spec);
  if (!m[2]) return r3((m[4] ? L.end : L.start) + off);
  const n = norm(m[2]);
  const nth = m[3] ? parseInt(m[3], 10) : 1;
  let hits = L.words.filter((w) => w.n === n || w.b === n);
  if (hits.length < nth) hits = L.words.filter((w) => (w.n && w.n.startsWith(n)) || (w.b && w.b.startsWith(n)));
  if (hits.length < nth) throw new Error(`mot introuvable : ${spec} (${L.words.map((w) => w.w).join(" ")})`);
  const w = hits[nth - 1];
  return r3((m[4] ? w.e : w.s) + off);
};
const anchors = {};
for (const [k, spec] of Object.entries(film.anchors || {})) anchors[k] = at(spec);

// ----- 3. scènes : chacune commence à son ancre moins « pre », finit au début de la suivante
const scenes = film.scenes.map((sc, i) => ({ ...sc, start: i === 0 ? 0 : r3(at(sc.at) - (sc.pre ?? 0.35)) }));
scenes.forEach((sc, i) => {
  sc.end = i < scenes.length - 1 ? scenes[i + 1].start : total;
  sc.dur = r3(sc.end - sc.start);
  // transition : « xin » (s) = la scène suivante s'ouvre par-dessus celle-ci, qui continue de jouer dessous
  // pendant xin secondes (sa « traîne », tail) ; la scène qui entre découpe son cadre (masque, rideau, bandes…)
  sc.xin = r3(sc.xin ?? 0);
  sc.tail = i < scenes.length - 1 ? r3(scenes[i + 1].xin ?? 0) : 0;
  // « xover » sur la scène suivante : c'est la scène qui sort qui reste au-dessus pendant la traîne
  // (elle rétrécit, s'envole… et découvre la suivante, déjà en place dessous)
  sc.over = i < scenes.length - 1 && !!scenes[i + 1].xover;
  sc.actNew = i === 0 || scenes[i - 1].act !== sc.act;
  sc.stampNew = i === 0 || scenes[i - 1].stamp !== sc.stamp;
  if (sc.dur <= 0) throw new Error("scène vide : " + sc.id);
  if (i < scenes.length - 1 && sc.tail >= scenes[i + 1].end - scenes[i + 1].start) throw new Error("traîne plus longue que la scène suivante : " + sc.id);
});

const cues = {
  film: film.film,
  total,
  order,
  lines,
  anchors,
  sc: Object.fromEntries(scenes.map((o) => [o.id, { start: o.start, dur: o.dur, xin: o.xin, tail: o.tail, over: o.over, act: o.act, stamp: o.stamp, actNew: o.actNew, stampNew: o.stampNew }])),
};
writeFileSync(join(ROOT, "assets/cues.js"), `// Généré par feg-portrait-kit/tools/build.mjs depuis tools/film.json : ne pas éditer à la main.\nwindow.__CUES = ${JSON.stringify(cues)};\n`);

// ----- 4. sons : voix (une piste par phrase), musique (automation de volume), bruitages
const has = (p) => existsSync(join(ROOT, p));
const audio = [];
order.forEach((id, i) => {
  const L = lines[id];
  audio.push(`      <audio id="vo-${id}" src="${L.src}" data-start="${L.start}" data-duration="${L.dur}" data-track-index="${40 + (i % 2)}" data-volume="${film.voiceVolume ?? 1}"></audio>`);
});
const M = film.music;
if (M && has(M.src)) {
  // M.offset : seconde de la musique jouée à t = 0 du film ; M.duck : volume sous la voix ; M.gap : entre les actes
  // M.duckMap : [{ until: "L17", v: 0.3 }, …] — volume sous la voix par section (la musique est plus douce au début)
  const duckMap = (M.duckMap || []).map((d) => ({ t: at(d.until), v: d.v }));
  const duckAt = (tt) => (duckMap.find((d) => tt < d.t) || { v: M.duck }).v;
  const pts = [{ t: 0, v: M.intro ?? M.gap }];
  const push = (tt, v) => {
    tt = r3(Math.max(0, tt));
    if (tt <= pts[pts.length - 1].t) tt = r3(pts[pts.length - 1].t + 0.02);
    pts.push({ t: tt, v });
  };
  order.forEach((id, k) => {
    const L = lines[id];
    const dk = duckAt(L.start);
    push(L.start - 0.45, pts[pts.length - 1].v);
    push(L.start - 0.05, dk);
    const next = order[k + 1] ? lines[order[k + 1]] : null;
    if (!next || next.start - L.end >= (M.swellGap ?? 1.4)) {
      push(L.end + 0.08, dk);
      push(L.end + 0.5, next ? M.gap : M.end ?? M.gap);
    }
  });
  for (const p of M.points || []) push(at(p.at), p.v);
  const dur = r3(Math.min(total, M.length - M.offset));
  const auto = JSON.stringify({ version: 1, lanes: [{ target: "volume", points: pts }] });
  audio.push(
    `      <audio id="bgm" src="${M.src}" data-start="0" data-duration="${dur}" data-media-start="${M.offset}" data-track-index="50" data-volume="1" data-fade-in="${M.fadeIn ?? 0.8}" data-fade-out="${M.fadeOut ?? 2.5}" data-automation='${auto}'></audio>`,
  );
}
(film.sfx || []).forEach((s, i) => {
  if (!has(s.src)) return;
  // s.at : une ancre nommée du film (« lb.lamb ») ou la grammaire des phrases (« L13:Lambaréné+0.2 »)
  // « scene:<id> » : le début d'une scène (raccords v2)
  const sc0 = s.at.startsWith("scene:") ? scenes.find((o) => o.id === s.at.slice(6)) : null;
  if (s.at.startsWith("scene:") && !sc0) throw new Error("scène inconnue pour un son : " + s.at);
  const tAbs = r3((sc0 ? sc0.start : s.at in anchors ? anchors[s.at] : at(s.at)) + (s.offset || 0));
  audio.push(`      <audio id="${s.id}" src="${s.src}" data-start="${tAbs}" data-duration="${s.dur}" data-track-index="${60 + (i % 6)}" data-volume="${s.volume}"></audio>`);
});

// ----- 5. index.html
const css = readFileSync(join(ROOT, "assets/kit.css"), "utf8")
  .split("\n")
  .map((l) => (l ? "      " + l : l))
  .join("\n");
const hosts = scenes
  .filter((o) => (!ONLY.length || ONLY.includes(o.id)) && has(`compositions/${o.id}.html`))
  .map(
    (o, i) =>
      `      <div id="sc-${o.id}"${o.over ? ' style="z-index: 3"' : ""} data-composition-id="${o.id}" data-composition-src="compositions/${o.id}.html" data-start="${o.start}" data-duration="${r3(o.dur + o.tail)}" data-track-index="${1 + (i % 2)}" data-track-kind="graphics" data-width="1920" data-height="1080"></div>`,
  )
  .join("\n");
const extra = (film.overlays || [])
  .filter((o) => has(`compositions/${o.id}.html`))
  .map(
    (o) =>
      `      <div id="ov-${o.id}" data-composition-id="${o.id}" data-composition-src="compositions/${o.id}.html" data-start="0" data-duration="${total}" data-track-index="${o.track || 10}" data-track-kind="${o.kind || "graphics"}" data-width="1920" data-height="1080"></div>`,
  )
  .join("\n");
const geo = readdirSync(join(ROOT, "assets/geo"), { withFileTypes: true }).filter((d) => d.isFile() && d.name.endsWith(".js"));
const html = `<!doctype html>
<html lang="fr">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1920, height=1080" />
    <title>${film.title}</title>
    <script src="lib/gsap.min.js"></script>
    <script src="assets/kit.js"></script>
    <script src="assets/draw.js"></script>
    <script src="assets/cues.js"></script>
${geo.map((d) => `    <script src="assets/geo/${d.name}"></script>`).join("\n")}
    <style>
      * {
        margin: 0;
        padding: 0;
        box-sizing: border-box;
      }
      html,
      body {
        width: 1920px;
        height: 1080px;
        overflow: hidden;
        background: #0b1622;
      }
      #root {
        position: relative;
        width: 1920px;
        height: 1080px;
        overflow: hidden;
        background: #0b1622;
      }
${css}
    </style>
  </head>
  <body>
    <!-- ${film.title}. Généré par feg-portrait-kit/tools/build.mjs depuis tools/film.json (scènes, ancres, sons). -->
    <div id="root" data-composition-id="main" data-start="0" data-duration="${total}" data-width="1920" data-height="1080">
${hosts}
${extra}
${audio.join("\n")}
    </div>
    <script>
      window.__timelines = window.__timelines || {};
      window.__timelines["main"] = gsap.timeline({ paused: true });
    </script>
  </body>
</html>
`;
writeFileSync(join(ROOT, "index.html"), html);
console.log(`total ${total} s · ${order.length} phrases · ${audio.length} sons`);
for (const o of scenes) console.log(`${o.id.padEnd(13)} ${String(o.start).padStart(8)} → ${String(o.end).padStart(8)}  (${o.dur} s)${has(`compositions/${o.id}.html`) ? "" : "  [absente]"}`);
