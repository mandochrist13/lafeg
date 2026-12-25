"""essai plan 2 : image m reconstruite depuis a et b, avec et sans la part de soleil exacte"""
import sys,json,importlib,numpy as np,cv2; sys.path[:0]=["tools","plans"]
import finish as F, reproj as R; import p2_fini as M; import p2_commun as G
D=sys.argv[4]; a,b,m=(int(x) for x in sys.argv[1:4]); C={int(k):v for k,v in json.load(open(D+"/cams.json")).items()}
def it(f):
    E=F.read_exr(D+"/%04d.exr"%f); P,miss=R.fill_pos(E,C[f]); al=E["alpha"]; return {"rgba":np.concatenate([E["rgb"],al[...,None]],-1).astype(np.float32),"P":P,"miss":miss,"cam":C[f],"f":f}
masque=lambda P,f: np.asarray(G.soleil_porte(P[...,0],P[...,1],P[...,2],f),np.float32)
A,B,T=it(a),it(b),it(m); h,w=T["miss"].shape; tone=lambda r: np.clip(r[...,:3]*1.6,0,1)**(1/2.2); out=[tone(T["rgba"])]
for q in (None,(masque,a,b,m)):
    W=R.middle(A,B,C[m],h,w,(m-a)/(b-a),masque=q); e=tone(W["rgba"])-tone(T["rgba"]); print("sans" if q is None else "avec","psnr %.2f"%(-10*np.log10((e**2).mean()))); out.append(tone(W["rgba"]))
cv2.imwrite("out/_ombre2.png",(np.vstack([o[h//3:,w//4:w*3//4] for o in out])[...,::-1]*255).astype(np.uint8))
