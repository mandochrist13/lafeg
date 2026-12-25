"""mesure des alternances clair / sombre : luminance relative moyenne de chaque image finie (ou, si toutes les images n'y sont pas, modèle calé sur celles qui y sont), puis nombre de paires de changements opposés d'au moins 10 % dans toute fenêtre d'une seconde"""
import sys, os, glob, numpy as np, cv2
sys.path.insert(0,"plans"); import n2_commun as K
D=sys.argv[1]; L={}
for p in sorted(glob.glob(D+"/fini_*.png")):
    f=int(p[-8:-4]); a=cv2.imread(p)[138:942][::4,::4,::-1]/255.; l=np.where(a<=.04045,a/12.92,((a+.055)/1.055)**2.4)@np.array([.2126,.7152,.0722]); L[f]=float(l.mean())
F=sorted(L); print({f:round(L[f],3) for f in F})
if len(F)<113:
    X=lambda f:(lambda c:[1,c["jour"],c["soleil"]*max(0.,1-max(0,abs(-.0046*c["az"])-.21)/.09)])(K.ciel(K.sec(f)))
    G=[f for f in F if 34<f<96]; w=np.linalg.lstsq(np.array([X(f) for f in G]),np.array([L[f] for f in G]),rcond=None)[0]; print("modèle",w.round(3),"écart",np.abs(np.array([X(f) for f in G])@w-[L[f] for f in G]).max().round(3)); S=np.array([float(np.dot(X(f),w)) if 37<f<93 else float(np.interp(f,F,[L[q] for q in F])) for f in range(1,114)])
    for f in F: S[f-1]=L[f]
else: S=np.array([L[f] for f in range(1,114)])
# extrema successifs séparés d'au moins 0,10 de luminance relative, l'image la plus sombre étant sous 0,80
ch=[]; lo=hi=S[0]; d=0
for i,v in enumerate(S,1):
    if d==0:
        lo,hi=min(lo,v),max(hi,v)
        if v-lo>=.10: ch.append(("clair",i)); d,hi=1,v
        elif hi-v>=.10: ch.append(("sombre",i)); d,lo=-1,v
    elif d>0:
        hi=max(hi,v)
        if hi-v>=.10: ch.append(("sombre",i)); d,lo=-1,v
    else:
        lo=min(lo,v)
        if v-lo>=.10: ch.append(("clair",i)); d,hi=1,v
print("changements d'au moins 10 % :",ch); im=[c[1] for c in ch]
print("au plus",max([sum(1 for x in im if a<=x<a+24) for a in range(1,91)]+[0]),"changements, soit",max([sum(1 for x in im if a<=x<a+24) for a in range(1,91)]+[0])/2,"éclairs, dans une seconde (limite : 3 éclairs)"); print("plus grand écart d'une image à la suivante : %.3f"%np.abs(np.diff(S)).max(), "entre", int(np.abs(np.diff(S)).argmax())+1,"et la suivante")
