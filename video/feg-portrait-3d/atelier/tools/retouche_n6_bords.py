"""retouche_n6_bords.py <dossier d'origine> <sortie> — première étape des retouches de n6 (la seconde : retouche_n6.py, à qui l'on donne ce dossier de sortie).
Images 6, 14, 18, 22, 24, 26 et 28 : déduites par flot optique, elles se déchiraient au bord du cadre. La zone abîmée est reprise de l'image calculée
voisine (celle où le motif est encore dans le cadre), déplacée de la moitié du mouvement mesuré entre f-1 et f+1.
PLAN : image -> [(zone où l'on mesure le mouvement, zone remplacée, voisine -1 ou +1)], en pixels x0 y0 x1 y1."""
import sys, os, time; import numpy as np, cv2; cv2.setNumThreads(1)
E, W = sys.argv[1:3]; assert os.path.realpath(E) != os.path.realpath(W); os.makedirs(W, exist_ok=True)
R=lambda i: cv2.imread(f'{E}/fini_{i:04d}.png').astype(np.float32)
def mouvement(a,b,z):
    x0,y0,x1,y1=z; g=lambda im: cv2.GaussianBlur(cv2.cvtColor(im[y0:y1,x0:x1].astype(np.uint8),cv2.COLOR_BGR2GRAY),(0,0),1.5).astype(np.float32)/255
    c,M=cv2.findTransformECC(g(a),g(b),np.eye(2,3,dtype=np.float32),cv2.MOTION_AFFINE,(cv2.TERM_CRITERIA_EPS|cv2.TERM_CRITERIA_COUNT,80,1e-5),None,5)
    T=np.array([[1,0,x0],[0,1,y0],[0,0,1]],np.float64); return c,T@np.vstack([M,[0,0,1]])@np.linalg.inv(T)
PQ=(640,150,1500,235); G=(0,300,300,600)
PLAN={6:[((640,160,1500,235),(760,150,840,182),1),((900,150,1480,200),(930,138,1150,158),1)],14:[(G,(0,290,110,440),-1)],18:[(PQ,(1090,138,1180,162),-1)],22:[(PQ,(1060,138,1190,154),-1),(PQ,(640,138,720,148),-1)],
      24:[(PQ,(1130,138,1330,156),-1)],26:[(PQ,(1230,138,1420,154),-1),(G,(0,340,60,420),-1)],28:[(PQ,(1340,138,1460,150),-1),(G,(0,340,80,430),-1)]}
if __name__=='__main__':
    t0=time.time()
    for f,L in PLAN.items():
        a,c,b=R(f-1),R(f),R(f+1); out=c.copy()
        for z,(x0,y0,x1,y1),v in L:
            cc,M=mouvement(a,b,z); m=(M+np.eye(3))/2; H=m if v<0 else m@np.linalg.inv(M)
            src=(a if v<0 else b).copy(); w=cv2.warpPerspective(src,H,(1920,1080),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE); vide=cv2.warpPerspective(np.pad(np.ones((804,1920),np.float32),((138,138),(0,0))),H,(1920,1080))[138:138+3,x0:x1].min() if y0==138 else 1
            k=np.zeros((1120,2000),np.float32); k[(20 if y0<=138 else 20)+(y0 if y0>138 else 100):20+y1,40+(x0 if x0>0 else -40):40+x1]=1; k=cv2.GaussianBlur(k,(0,0),2.5)[20:1100,40:1960,None].copy(); k[:138]=0
            print(f,'corrélation %.4f'%cc,'bord couvert' if vide>.99 else 'BORD VIDE',(x0,y0,x1,y1)); out=out*(1-k)+w*k
        cv2.imwrite(f'{W}/essai_n6_{f:04d}.png',np.clip(out,0,255).astype(np.uint8))
    print('%.1f s'%(time.time()-t0))
