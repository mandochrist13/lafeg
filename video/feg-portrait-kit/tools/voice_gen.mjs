// Voix off des portraits : une requête Gemini TTS par « passe » (groupe de phrases lues d'un seul tenant,
// pour une prosodie continue), puis découpage et calage par voice_align.py.
//
// Usage : NODE_USE_ENV_PROXY=1 node ../feg-portrait-kit/tools/voice_gen.mjs <projet> [--voice Sadaltager] [--only 1,3] [--take b]
// La clé n'est jamais dans ce fichier : le proxy de la session l'injecte.
import { readFileSync, mkdirSync, existsSync } from "node:fs";
import { join, resolve } from "node:path";
import { synthesizeGemini } from "../../../.agents/skills/media-use/audio/scripts/lib/gemini-tts.mjs";

const args = process.argv.slice(2);
const opt = (n, d) => {
  const i = args.indexOf("--" + n);
  return i >= 0 ? args[i + 1] : d;
};
const PROJECT = resolve(args[0]);
const VOICE = opt("voice", "Sadaltager");
const MODEL = opt("model", "gemini-3.8-flash-tts");
const ONLY = opt("only", null)?.split(",").map(Number);
const TAKE = opt("take", "a");
const STYLE =
  "Narrateur de documentaire français, accent standard de France. Voix grave, posée et chaleureuse, sobre : " +
  "le ton d'un grand documentaire d'économie qui raconte une histoire vraie, avec conviction tranquille. " +
  "Jamais publicitaire, jamais théâtral, jamais emphatique. Débit mesuré, environ 145 mots par minute. " +
  "Marque une vraie pause, d'environ une seconde, entre chaque paragraphe ; courte pause aux virgules. " +
  "Les noms propres sont prononcés clairement. « A.C.K. » se dit lettre par lettre : A, C, K.";

const cfg = JSON.parse(readFileSync(join(PROJECT, "tools/lines.json"), "utf8"));
const byId = Object.fromEntries(cfg.lines.map((l) => [l.id, l]));
const raw = join(PROJECT, "assets/voice/raw");
mkdirSync(raw, { recursive: true });
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

for (let p = 0; p < cfg.passes.length; p++) {
  const n = p + 1;
  if (ONLY && !ONLY.includes(n)) continue;
  const out = join(raw, `pass${n}-${VOICE}-${TAKE}.wav`);
  if (existsSync(out)) {
    console.log("déjà là :", out);
    continue;
  }
  const text = cfg.passes[p].map((id) => byId[id].text).join("\n\n");
  let r;
  for (let a = 0; a < 6; a++) {
    r = await synthesizeGemini(
      { text, voiceId: VOICE, model: MODEL, style: STYLE, wavAbs: out },
      { authenticate: () => ({ headers: {}, secret: undefined }) },
    );
    if (r.ok) break;
    console.log(`passe ${n}, essai ${a + 1} :`, r.error.slice(0, 160));
    await sleep(/429/.test(r.error) ? 45000 : 15000);
  }
  console.log(r.ok ? `passe ${n} : ${out}` : `passe ${n} : ÉCHEC`);
  await sleep(21000); // 3 requêtes par minute au plus
}
