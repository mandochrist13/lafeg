# retouche de la peau CC0 : crane chauve (la texture d'origine a des cheveux ras)
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
W="work_human"
im=Image.open("./dl/sysassets/skins/old_african_male/old_darkskinned_male_diffuse.png").convert('RGB'); a=np.asarray(im).astype(np.float64)/255; h,w=a.shape[:2]; print(w,h)
lin=np.where(a<=0.04045,a/12.92,((a+0.055)/1.055)**2.4); L=lin@[0.2126,0.7152,0.0722]; Ls=ndi.gaussian_filter(L,4)
xx=np.arange(w)[None,:]*np.ones((h,1)); yy=np.arange(h)[:,None]*np.ones((1,w))
from PIL import ImageDraw
k=w/900; poly=[(560,330),(575,250),(635,185),(720,162),(806,155),(812,230),(800,300),(752,308),(738,332),(728,372),(700,384),(694,470),(700,562),(728,574),(738,592),(752,616),(800,626),(812,700),(806,775),(720,755),(635,725),(575,650),(560,570),(580,520),(645,465),(580,410)]
q=Image.new('L',(w,h),0); ImageDraw.Draw(q).polygon([(x*k,y*k) for x,y in poly],fill=255); hair=np.asarray(q)>127; c=np.array([0,5000]); print("cheveux % de l'image",hair.mean().round(4))
Image.fromarray((hair*255).astype(np.uint8)).resize((512,512)).save(W+"/out/hair_mask.png")
# peau de reference autour (tete et cou seulement)
bg=np.abs(a-a[5,5]).max(2)<0.012; bg=ndi.binary_dilation(ndi.binary_opening(bg,iterations=2),iterations=4)
ok=(~hair)&(~bg)&(xx>1285)&(yy>330)&(yy<1770)&(Ls>0.060)&(Ls<0.20)
g=np.stack([np.median(lin[:,:,k][ok&(xx>1700)]) for k in range(3)]); g=0.5*g+0.5*np.stack([np.median(lin[:,:,k][ok&(xx<1700)]) for k in range(3)])
ww=ndi.gaussian_filter(ok.astype(float),36); loc=np.stack([ndi.gaussian_filter(lin[:,:,k]*ok,36)/(ww+1e-9) for k in range(3)],2); u=np.clip(ww*2.2,0,1)[:,:,None]; fill=loc*u+g*(1-u)
rng=np.random.default_rng(4); det=ndi.gaussian_filter(rng.normal(size=(h,w)),1.2); det/=det.std(); mot=ndi.gaussian_filter(rng.normal(size=(h,w)),14); mot/=mot.std(); mot2=ndi.gaussian_filter(rng.normal(size=(h,w)),45); mot2/=mot2.std()
fill=fill*(1+0.030*det)[:,:,None]*1.04
m=np.clip(ndi.gaussian_filter(hair.astype(float),13),0,1)[:,:,None]
# ombre de rasage : couronne laterale et arriere, laissee tres legere (l'ancien cheveu a 9 %)
new=lin*(1-m)+(fill*0.91+lin*0.09)*m
out=np.where(new<=0.0031308,new*12.92,1.055*np.clip(new,0,None)**(1/2.4)-0.055); o=Image.fromarray((np.clip(out,0,1)*255+0.5).astype(np.uint8)); o.save(W+"/tex/peau.png"); o.resize((900,900)).save(W+"/out/peau_v.png"); print("couleur moyenne peau lineaire",g.round(4))
