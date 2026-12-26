"""variante.py : la variante prudente du film. Même film, sans la phrase « Un homme en a pris le contrôle », à diffuser si la vente de Colas Gabon n'est pas close.
Écrit dans variante/ la voix sans cette phrase et ses sous-titres, puis refait le mixage (la musique remonte d'elle-même là où la voix se tait). Le film de référence n'est pas touché.
Ensuite : film_variante.sh."""
import json, os, subprocess, sys
import numpy as np, soundfile as sf
H = os.path.dirname(os.path.abspath(__file__)); V = H + "/variante"; os.makedirs(V, exist_ok=True); DEBUT = "Un homme en a pris"
PH = json.load(open(H + "/phrases.json")); q = next(p for p in PH if p["texte"].startswith(DEBUT)); json.dump([p for p in PH if p is not q], open(V + "/phrases.json", "w"), ensure_ascii=False, indent=1)
v, sr = sf.read(next(p for p in (H + "/voix.wav", H + "/voix.flac") if os.path.exists(p))); a, b = int((q["pose"] - .06) * sr), int((q["pose"] + q["coupe"][1] - q["coupe"][0] + .06) * sr); n = int(.05 * sr)
print("voix aux deux bords de la coupe (crête) : %.5f et %.5f" % (np.abs(v[a - n:a]).max(), np.abs(v[b:b + n]).max())); v[a:b] = 0; sf.write(V + "/voix.wav", v, sr, subtype="PCM_24")
L = open(H + "/soustitres.ass", encoding="utf8").read().split("\n"); K = [x for x in L if DEBUT not in x]; assert len(L) - len(K) == 1; open(V + "/soustitres.ass", "w", encoding="utf8").write("\n".join(K))
S = [x.split("\n", 1)[1] for x in open(H + "/soustitres.srt", encoding="utf8").read().strip().split("\n\n") if DEBUT not in x]; open(V + "/soustitres.srt", "w", encoding="utf8").write("".join("%d\n%s\n\n" % (i + 1, x) for i, x in enumerate(S)))
print(len(PH) - 1, "phrases,", len(S), "sous-titres"); subprocess.run([sys.executable, H + "/mix.py", "--sortie", V + "/mix.wav"], check=True, env=dict(os.environ, VOIX=V))
