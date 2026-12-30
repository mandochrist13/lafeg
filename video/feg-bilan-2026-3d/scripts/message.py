"""message.py <sortie.txt> : le message d'accompagnement (v3/REVIEW_v3.md) et les crédits obligatoires (CREDITS.md du dépôt), sans mise en forme, prêts à copier dans WhatsApp ou sous la vidéo"""
import re, sys
F = "/tmp/claude-0/s/484716051818/scratchpad/feg26"; R = "/home/user/lafeg/video/feg-bilan-2026-3d"
def bloc(t, repere):
    L = t[t.index(repere):].splitlines(); i = next(k for k, l in enumerate(L) if l.startswith(">")); q = []
    while i < len(L) and L[i].startswith(">"): q.append(L[i][1:].strip()); i += 1
    return "\n\n".join(" ".join(p.split("\n")) for p in "\n".join(q).split("\n\n"))
m = bloc(open(F + "/v3/REVIEW_v3.md").read(), "Un message prêt à coller"); c = re.sub(r"\((https?://[^)\s]+)\)", r"\1", bloc(open(R + "/CREDITS.md").read(), "## À recopier"))
open(sys.argv[1], "w").write("1. LE MESSAGE D'ACCOMPAGNEMENT (à adapter)\n\n%s\n\n\n2. LES CRÉDITS (obligatoires : sous la vidéo, ou dans un message juste après elle)\n\n%s\n" % (m, c))
