import json,os,sys
B=os.path.join(os.path.dirname(os.path.abspath(__file__)),"..")+"/"
p=B+"out/mots/voix.json"
if not os.path.exists(p): print("pas encore"); raise SystemExit
d=json.load(open(p,encoding="utf8",errors="replace")); M=json.load(open(B+"son2/montage.json"))["plans"]; t=0; D=[]
for q,k in M: D.append((q,t/24,(t+k)/24)); t+=k
out={}
for s in d["transcription"]:
    for tk in s["tokens"]:
        x=tk["text"]
        if x.startswith("[_"): continue
        dt=tk.get("t_dtw",-1)/100
        for q,a,b in D:
            if a<=dt<b: out.setdefault(q,[]).append((round(dt-a,2),x))
for q,_,_ in D: print(q," ".join("%.2f%s"%(a,x.replace(" ","·")) for a,x in out.get(q,[])))
