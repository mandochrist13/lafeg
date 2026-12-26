"""regul.py <dossier> <a-b> : régularité d'une suite finie. Luminosité, netteté (énergie du laplacien, grain retiré par un léger flou) et différence d'une image à l'autre ; signale les images qui sortent du lot."""
import sys,cv2,numpy as np,os
D=sys.argv[1]; a,b=(int(x) for x in sys.argv[2].split("-")); R=[]; P=None
for f in range(a,b+1):
    p="%s/fini_%04d.png"%(D,f)
    if not os.path.exists(p): P=None; continue
    g=cv2.cvtColor(cv2.imread(p),cv2.COLOR_BGR2GRAY)[138:942].astype(np.float32); s=cv2.GaussianBlur(g,(0,0),1.0); R.append((f,g.mean(),np.abs(cv2.Laplacian(s,cv2.CV_32F)).mean(),np.abs(s-P).mean() if P is not None else np.nan)); P=s
R=np.array(R); 
for j,n in ((1,"luminosite"),(2,"nettete"),(3,"ecart")):
    x=R[:,j]; ok=~np.isnan(x); med=np.convolve(np.pad(x,2,mode="edge"),np.ones(5)/5,"valid"); r=np.abs(x-med)/np.maximum(np.abs(med),1e-3); print("%-10s min %.2f max %.2f  ondulation moyenne %.2f %%, pire %.2f %% (image %d)"%(n,np.nanmin(x),np.nanmax(x),100*np.nanmean(r),100*np.nanmax(r),R[int(np.nanargmax(r)),0]))
if "-v" in sys.argv: [print("%3d  %.2f  %.3f  %.2f"%tuple(q)) for q in R]
