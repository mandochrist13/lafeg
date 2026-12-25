import sys,json,numpy as np,cv2
sys.path.insert(0,"tools"); import finish as F, reproj as R
a,b,m=(int(x) for x in sys.argv[1:4]); P1="final/p1"
C={int(k):v for k,v in json.load(open(P1+"/cams.json")).items()}
def it(f):
    E=F.read_exr(P1+"/%04d.exr"%f); P,miss=R.fill_pos(E,C[f]); al=E["alpha"]; return {"rgba":np.concatenate([E["rgb"],al[...,None]],-1).astype(np.float32),"P":P,"miss":miss,"cam":C[f]}
A,B,T=it(a),it(b),it(m); h,w=T["miss"].shape; W=R.middle(A,B,C[m],h,w,(m-a)/(b-a))
tone=lambda r: np.clip(r[...,:3]*2.2,0,1)**(1/2.2)
e=np.abs(tone(W["rgba"])-tone(T["rgba"])).mean(-1); print("psnr %.2f"%(-10*np.log10((e**2).mean())), "alpha faux", int((np.abs(W["rgba"][...,3]-T["rgba"][...,3])>.5).sum()))
g=cv2.GaussianBlur(e,(0,0),6); print("bruit de reference entre images calculees : ", end=""); y,x=np.unravel_index(g[60:-60,120:-120].argmax(),g[60:-60,120:-120].shape); y+=60; x+=120; print("pire zone",x,y,"%.3f"%g[y,x])
def cut(i,y,x): y0=min(max(0,y-75),h-150); x0=min(max(0,x-150),w-300); return cv2.resize((tone(i["rgba"])[y0:y0+150,x0:x0+300,::-1]*255).astype(np.uint8),None,fx=2.6,fy=2.6,interpolation=cv2.INTER_CUBIC)
Y,X=(int(v) for v in sys.argv[4:6]) if len(sys.argv)>5 else (560,900)
cv2.imwrite("out/_dbg.png",np.vstack([np.hstack([cut(T,y,x),cut(W,y,x)]),np.hstack([cut(T,Y,X),cut(W,Y,X)])]))
