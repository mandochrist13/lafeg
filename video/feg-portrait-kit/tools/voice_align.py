"""Calage de la voix off des portraits.

Pour chaque passe (assets/voice/raw/pass<N>-<voix>-<prise>.wav) :
  1. normalise la passe à -16 LUFS (crête -1,5 dBTP) ;
  2. transcrit mot à mot avec whisper (npx hyperframes transcribe, français) ;
  3. aligne les mots transcrits sur le texte écrit (difflib) et signale les écarts ;
  4. coupe la passe en une phrase par fichier (assets/voice/<ID>.wav), au milieu du silence entre deux phrases ;
  5. écrit audio_meta.json : durée de chaque phrase et temps de chaque mot écrit, relatifs au début du fichier.

Usage : python3 voice_align.py <projet> [--voice Sadaltager] [--take a] [--model small]
"""
import json, os, re, subprocess, sys, difflib, unicodedata, shutil

args = sys.argv[1:]
def opt(n, d):
    return args[args.index("--" + n) + 1] if "--" + n in args else d
PROJECT = os.path.abspath(args[0])
VOICE = opt("voice", "Sadaltager")
TAKE = opt("take", "a")
MODEL = opt("model", "small")
NPX = ["npx", "--yes", "hyperframes@0.9.41"]

cfg = json.load(open(os.path.join(PROJECT, "tools/lines.json"), encoding="utf8"))
by_id = {l["id"]: l for l in cfg["lines"]}
vdir = os.path.join(PROJECT, "assets/voice")
raw = os.path.join(vdir, "raw")
work = os.path.join(raw, "work")
os.makedirs(work, exist_ok=True)


def run(cmd, **kw):
    return subprocess.run(cmd, capture_output=True, text=True, **kw)


def dur(f):
    return float(run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f]).stdout.strip())


def norm(w):
    w = unicodedata.normalize("NFD", w.lower())
    w = "".join(c for c in w if unicodedata.category(c) != "Mn")
    w = w.replace("’", "'")
    return re.sub(r"[^a-z0-9']", "", w)


def words_of(text):
    # mots écrits, tels qu'affichés ; « A.C.K. » reste un seul mot
    return [w for w in re.split(r"\s+", text.strip()) if w and not re.fullmatch(r"[:;,.!?«»—–-]+", w)]


def split_tokens(w):
    # découpe un mot écrit en jetons comparables à whisper (l'homme -> l homme, cent-cinquante -> cent cinquante)
    w = w.replace("’", "'")
    parts = re.split(r"[-'\s]", w)
    out = [norm(p) for p in parts if norm(p)]
    if re.fullmatch(r"(?:[A-Z]\.){2,}", w):  # A.C.K. : whisper l'écrit en un mot (« ACK »)
        out = ["".join(c.lower() for c in w if c.isalpha())]
    return out


def silences(f, noise="-38dB", d=0.12):
    r = run(["ffmpeg", "-hide_banner", "-i", f, "-af", f"silencedetect=noise={noise}:d={d}", "-f", "null", "-"])
    res, s = [], None
    for line in r.stderr.split("\n"):
        a = re.search(r"silence_start: ([0-9.]+)", line)
        b = re.search(r"silence_end: ([0-9.]+)", line)
        if a:
            s = float(a.group(1))
        if b and s is not None:
            res.append((s, float(b.group(1))))
            s = None
    if s is not None:
        res.append((s, 1e9))
    return res


def line_words(wav, lid, wl):
    """Transcrit une phrase seule (whisper) et rend {index_mot: (début, fin)} relatifs au fichier."""
    ldir = os.path.join(work, "lines", lid)
    os.makedirs(ldir, exist_ok=True)
    tj = os.path.join(ldir, "transcript.json")
    sig = os.path.join(ldir, "sig.txt")
    size = str(os.path.getsize(wav))
    if not (os.path.exists(tj) and os.path.exists(sig) and open(sig).read() == size):
        if os.path.exists(tj):
            os.remove(tj)
        run(NPX + ["transcribe", wav, "--dir", ldir, "--engine", "whisper", "--model", MODEL, "--language", "fr", "--json"], timeout=900)
        if not os.path.exists(tj):
            c = [f for f in os.listdir(ldir) if f.endswith(".json")]
            if not c:
                return None
            shutil.move(os.path.join(ldir, c[0]), tj)
        open(sig, "w").write(size)
    T = json.load(open(tj, encoding="utf8"))
    tw = T.get("words") if isinstance(T, dict) else T
    hyp = []
    for w in tw or []:
        txt = w.get("text", w.get("word", ""))
        for tok in [norm(x) for x in re.split(r"[-'\s]", txt.replace("’", "'"))]:
            if tok:
                hyp.append((tok, float(w["start"]), float(w["end"])))
    if not hyp:
        return None
    ref = []
    for wi, w in enumerate(wl):
        for tok in split_tokens(w):
            ref.append((tok, wi))
    sm = difflib.SequenceMatcher(a=[r[0] for r in ref], b=[h[0] for h in hyp], autojunk=False)
    tt = [None] * len(ref)
    matched = 0
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == "equal":
            for k in range(i2 - i1):
                tt[i1 + k] = (hyp[j1 + k][1], hyp[j1 + k][2]); matched += 1
        elif tag == "replace":
            t0, t1 = hyp[j1][1], hyp[j2 - 1][2]
            n = i2 - i1
            for k in range(n):
                tt[i1 + k] = (t0 + (t1 - t0) * k / n, t0 + (t1 - t0) * (k + 1) / n)
    if matched < max(1, len(ref) // 3):
        return None
    for k in range(len(ref)):
        if tt[k] is None:
            prev = next((tt[j] for j in range(k - 1, -1, -1) if tt[j]), (0, 0))
            nxt = next((tt[j] for j in range(k + 1, len(ref)) if tt[j]), (prev[1] + 0.3, prev[1] + 0.3))
            tt[k] = (prev[1], max(prev[1], nxt[0]))
    res = {}
    for (tok, wi), (a, b) in zip(ref, tt):
        res[wi] = (min(res[wi][0], a), max(res[wi][1], b)) if wi in res else (a, b)
    return res


meta = {"voice": VOICE, "model": "gemini-3.8-flash-tts", "take": TAKE, "lines": {}, "issues": []}
for p, ids in enumerate(cfg["passes"], start=1):
    src = os.path.join(raw, f"pass{p}-{VOICE}-{TAKE}.wav")
    if not os.path.exists(src):
        print("manque", src); sys.exit(1)
    # 1. normalisation (deux passes loudnorm) -> 48 kHz mono
    nfile = os.path.join(work, f"pass{p}-norm.wav")
    m = run(["ffmpeg", "-hide_banner", "-i", src, "-af", "loudnorm=I=-16:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"]).stderr
    js = json.loads(m[m.rindex("{"):m.rindex("}") + 1])
    af = (f"loudnorm=I=-16:TP=-1.5:LRA=11:measured_I={js['input_i']}:measured_TP={js['input_tp']}:"
          f"measured_LRA={js['input_lra']}:measured_thresh={js['input_thresh']}:offset={js['target_offset']}:linear=true")
    run(["ffmpeg", "-y", "-hide_banner", "-i", src, "-af", af, "-ar", "48000", "-ac", "1", nfile])
    # 2. transcription mot à mot
    tdir = os.path.join(work, f"t{p}")
    os.makedirs(tdir, exist_ok=True)
    tjson = os.path.join(tdir, "transcript.json")
    if not os.path.exists(tjson):
        r = run(NPX + ["transcribe", nfile, "--dir", tdir, "--engine", "whisper", "--model", MODEL, "--language", "fr", "--json"], timeout=1800)
        if not os.path.exists(tjson):
            # selon la version, le fichier peut s'appeler autrement : on prend le premier .json écrit
            cands = [f for f in os.listdir(tdir) if f.endswith(".json")]
            if cands:
                shutil.move(os.path.join(tdir, cands[0]), tjson)
            else:
                print(r.stdout[-2000:], r.stderr[-2000:]); sys.exit(1)
    T = json.load(open(tjson, encoding="utf8"))
    tw = T.get("words") if isinstance(T, dict) else T
    if tw is None and isinstance(T, dict):
        tw = [w for seg in T.get("segments", []) for w in seg.get("words", [])]
    hyp = []  # (jeton, début, fin)
    for w in tw:
        txt = w.get("text", w.get("word", ""))
        for tok in [norm(x) for x in re.split(r"[-'\s]", txt.replace("’", "'"))]:
            if tok:
                hyp.append((tok, float(w["start"]), float(w["end"])))
    # 3. jetons du texte écrit, avec renvoi au mot et à la phrase
    ref = []  # (jeton, id_ligne, index_mot)
    for lid in ids:
        for wi, w in enumerate(words_of(by_id[lid]["text"])):
            for tok in split_tokens(w):
                ref.append((tok, lid, wi))
    sm = difflib.SequenceMatcher(a=[r[0] for r in ref], b=[h[0] for h in hyp], autojunk=False)
    tok_time = [None] * len(ref)
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == "equal":
            for k in range(i2 - i1):
                tok_time[i1 + k] = (hyp[j1 + k][1], hyp[j1 + k][2])
        else:
            a = " ".join(r[0] for r in ref[i1:i2]); b = " ".join(h[0] for h in hyp[j1:j2])
            if tag != "insert" or b.strip():
                meta["issues"].append({"pass": p, "tag": tag, "texte": a, "entendu": b})
            if tag == "replace" and i2 > i1 and j2 > j1:
                t0, t1 = hyp[j1][1], hyp[j2 - 1][2]
                n = i2 - i1
                for k in range(n):
                    tok_time[i1 + k] = (t0 + (t1 - t0) * k / n, t0 + (t1 - t0) * (k + 1) / n)
    # interpolation des jetons sans temps
    for k in range(len(ref)):
        if tok_time[k] is None:
            prev = next((tok_time[j] for j in range(k - 1, -1, -1) if tok_time[j]), (0, 0))
            nxt = next((tok_time[j] for j in range(k + 1, len(ref)) if tok_time[j]), (prev[1] + 0.3, prev[1] + 0.3))
            tok_time[k] = (prev[1], max(prev[1], nxt[0]))
    # temps par mot écrit
    words = {lid: {} for lid in ids}
    for (tok, lid, wi), (s, e) in zip(ref, tok_time):
        cur = words[lid].get(wi)
        words[lid][wi] = (min(cur[0], s), max(cur[1], e)) if cur else (s, e)
    # 4. points de coupe : au milieu du silence entre deux phrases
    total = dur(nfile)
    sil = silences(nfile)
    bounds = []
    fixes = {}
    fpath = os.path.join(PROJECT, "tools/cuts.json")
    if os.path.exists(fpath):
        fixes = json.load(open(fpath, encoding="utf8")).get(str(p), {})
    for lid in ids:
        ws = words[lid]
        if lid in fixes:  # bornes de parole fixées à la main (whisper a sauté la phrase)
            bounds.append(tuple(fixes[lid]))
        else:
            bounds.append((min(v[0] for v in ws.values()), max(v[1] for v in ws.values())))
    cuts = [0.0]
    for k in range(len(ids) - 1):
        end_k, start_n = bounds[k][1], bounds[k + 1][0]
        # silence qui chevauche l'intervalle [fin de k, début de k+1]
        best = None
        for a, b in sil:
            if b > end_k - 0.25 and a < start_n + 0.25:
                if best is None or (b - a) > (best[1] - best[0]):
                    best = (a, b)
        if best:
            cut = (max(best[0], end_k - 0.05) + min(best[1], start_n + 0.05)) / 2
        else:
            cut = (end_k + start_n) / 2
            meta["issues"].append({"pass": p, "tag": "coupe-sans-silence", "texte": ids[k] + "/" + ids[k + 1]})
        cuts.append(cut)
    cuts.append(total)
    for k, lid in enumerate(ids):
        a, b = cuts[k], cuts[k + 1]
        # rogne le silence en tête et en queue, garde 60 ms
        s0 = max(a, bounds[k][0] - 0.06)
        s1 = min(b, bounds[k][1] + 0.12)
        out = os.path.join(vdir, f"{lid}.wav")
        run(["ffmpeg", "-y", "-hide_banner", "-i", nfile, "-ss", f"{s0:.3f}", "-to", f"{s1:.3f}",
             "-af", "afade=t=in:st=0:d=0.02,areverse,afade=t=in:st=0:d=0.04,areverse", "-ar", "48000", "-ac", "1", out])
        wl = words_of(by_id[lid]["text"])
        lw = line_words(out, lid, wl)
        if lw:
            words[lid] = {i: (lw[i][0] + s0, lw[i][1] + s0) for i in lw}
        meta["lines"][lid] = {
            "path": f"assets/voice/{lid}.wav",
            "duration": round(dur(out), 3),
            "text": by_id[lid]["text"],
            "words": [{"text": wl[i], "start": round(words[lid][i][0] - s0, 3), "end": round(words[lid][i][1] - s0, 3)} for i in sorted(words[lid])],
        }
    print(f"passe {p} : {len(ids)} phrases, {total:.1f} s")

json.dump(meta, open(os.path.join(PROJECT, "audio_meta.json"), "w", encoding="utf8"), ensure_ascii=False, indent=1)
for lid, m in meta["lines"].items():
    print(lid, m["duration"], " ".join(w["text"] for w in m["words"])[:70])
print("écarts :", json.dumps(meta["issues"], ensure_ascii=False, indent=1))
