"""wfstat.py <dossier du workflow> : où en est chaque agent."""
import json, sys, os
D = sys.argv[1]
names, done = {}, {}
for l in open(D + "/journal.jsonl"):
    try: d = json.loads(l)
    except Exception: continue
    if d.get("type") == "started": names[d["agentId"]] = d.get("label")
    elif d.get("agentId") in names and d.get("type") != "started": done[d["agentId"]] = d.get("type")
for a, n in names.items():
    last = ""; k = 0
    try: L = open("%s/agent-%s.jsonl" % (D, a), errors="replace").read().splitlines()
    except Exception: L = []
    for l in reversed(L):
        try: e = json.loads(l)
        except Exception: continue
        m = e.get("message", {})
        if m.get("role") == "assistant" and isinstance(m.get("content"), list):
            for c in m["content"]:
                if c.get("type") == "tool_use": last = c["name"] + " " + str(c["input"].get("description") or c["input"])[:100]; break
                if c.get("type") == "text": last = "texte: " + c["text"][:100].replace("\n", " "); break
        if last: break
    print("%-9s %-28s %4d | %s" % (done.get(a, "en cours"), n, len(L), last))
