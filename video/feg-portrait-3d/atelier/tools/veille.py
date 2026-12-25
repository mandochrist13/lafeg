"""veille.py : annonce les livraisons des plans, les rendus et les finitions terminés, les erreurs et la mémoire basse. Lecture seule. Ce qui est déjà là au lancement n'est pas annoncé."""
import os, re, time
B = "/tmp/claude-0/s/484716051818/scratchpad/b3d/"


def lit(p):
    try:
        with open(B + p, errors="replace") as f:
            return f.read()
    except OSError:
        return ""


def etat():
    s = set()
    for p in ("p1", "p2", "p3", "p4", "p5"):
        if len(lit("plans/%s.md" % p)) > 50:
            s.add("LIVRE plans/%s.md" % p)
        journal = lit("out/%s_final.log" % p)
        for i in range(journal.count("TERMINE")):
            s.add("RENDU %s : étape %d terminée" % (p, i + 1))
        for l in journal.splitlines():
            if "rror" in l:
                s.add("ERREUR rendu %s : %s" % (p, l[:160]))
        j = lit("out/%s_suite.log" % p)
        if "SUITE TERMINEE" in j:
            s.add("FINITION TERMINEE %s" % p)
        if "Traceback" in j or "rror" in j:
            s.add("ERREUR de finition %s" % p)
    for l in lit("out/file_rendus.log").splitlines():
        if " FINI (" in l or "FILE TERMINEE" in l:
            s.add("FILE : " + l[:140])
    return s


vu = etat()
while True:
    e = etat()
    for t in sorted(e - vu):
        print(t, flush=True)
    vu |= e
    with open("/proc/meminfo") as f:
        libre = next(int(l.split()[1]) for l in f if l.startswith("MemAvailable"))
    if libre < 1200000:
        print("MEMOIRE BASSE :", libre // 1024, "Mo", flush=True)
        time.sleep(60)
    time.sleep(8)
