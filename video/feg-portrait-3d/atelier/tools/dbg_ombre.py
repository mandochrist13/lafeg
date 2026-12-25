"""essai : image m reconstruite depuis a et b, avec et sans la limite d'ombre exacte"""
import sys,json,numpy as np,cv2; sys.path[:0]=["tools","plans"]
import finish as F, reproj as R, p1_fini as M
a,b,m=(int(x) for x in sys.argv[1:4]); P1="final/p1"; C={int(k):v for k,v in json.load(open(P1+"/cams.json")).items()}
def it(f):
    E=F.read_exr(P1+"/%04d.exr"%f); P,miss=R.fill_pos(E,C[f]); al=E["alpha"]; return {"rgba":np.concatenate([E["rgb"],al[...,None]],-1).astype(np.float32),"P":P,"miss":miss,"cam":C[f],"f":f}
A,B,T=it(a),it(b),it(m); h,w=T["miss"].shape; tone=lambda r: np.clip(r[...,:3]*2.2,0,1)**(1/2.2); out=[T["rgba"]]
for q in (None,(M.masque,a,b,m)):
    W=R.middle(A,B,C[m],h,w,(m-a)/(b-a),masque=q); e=tone(W["rgba"])-tone(T["rgba"]); print("sans" if q is None else "avec","psnr %.2f"%(-10*np.log10((e**2).mean()))); out.append(W["rgba"])
M0=M.masque(T["P"],m); ys=np.where((M0>.2)&(M0<.8)&(T["rgba"][...,3]>.9)); y=int(np.median(ys[0])) if len(ys[0]) else 300; x=int(np.median(ys[1])) if len(ys[1]) else 800; print("limite vers",x,y)
y0,x0=min(max(0,y-120),h-240),min(max(0,x-260),w-520); cv2.imwrite("out/_ombre.png",(np.vstack([np.hstack([tone(o)[y0:y0+240,x0:x0+520] for o in out[:1]]) ,*[tone(o)[y0:y0+240,x0:x0+520] for o in out[1:]]])[...,::-1]*255).astype(np.uint8))
