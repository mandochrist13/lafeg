# Patron du veston (cm). u = distance depuis la couture milieu dos en tournant par la droite ; v = hauteur / ligne de poitrine (z=1,30 m)
import numpy as np
from pattern import curve, length, resample, Panel
VENT=-31.0            # haut des fentes laterales
HEM=-52.0
UND=3.6             # dessous de fente
def J(points): return curve(points)
def back():
    cb=J([(1.5,HEM),(1.6,-38),(1.9,-21),(1.3,-10),(0.6,0),(0.15,11),(0,24.5)])[::-1]          # nuque -> bas
    neck=J([(8.9,29.2),(6.5,26.3),(3.3,24.8),(0,24.5)])                                       # encolure -> milieu dos
    sho=J([(22.9,22.9),(16,26.3),(8.9,29.2)])                                                 # epaule -> encolure
    arm=J([(21.9,5.5),(21.5,9.5),(21.5,14),(21.9,19),(22.9,22.9)])                            # emmanchure dos (bas->haut)
    s1=J([(22.2,VENT),(20.6,-26),(19.6,-20),(20.9,-9),(21.8,0),(21.9,5.5)])                   # couture dos/petit cote au-dessus de la fente
    s2=J([(23.4,HEM),(23.0,-42),(22.2,VENT)])
    hem=J([(1.5,HEM),(12,HEM-0.35),(23.4,HEM)])
    return Panel('dos',[('hem',hem),('fente',s2),('cote',s1),('emm',arm),('epaule',sho),('enc',neck),('milieu',cb)],'veste')
def side():
    c=28.0
    L=lambda v:np.interp(v,[HEM,-38,-20,-9,0,5.5],[15.2/2,13.8/2,11.1/2,11.5/2,12.5/2,12.7/2])
    s1=J([(c-L(VENT),VENT),(c-L(-26),-26),(c-L(-20),-20),(c-L(-9),-9),(c-L(0),0),(c-L(5.5),5.5)])[::-1]
    s2=J([(c-L(HEM),HEM),(c-L(-42),-42),(c-L(VENT),VENT)])[::-1]
    top=J([(c+L(0),1.6),(c+3.2,0.1),(c-0.6,-0.1),(c-4.0,2.2),(c-L(5.5),5.5)])                  # dessous d'emmanchure (devant->dos)
    f=J([(c+L(HEM),HEM),(c+L(-38),-38),(c+L(-20),-20),(c+L(-9),-9),(c+L(0),1.6)])
    hem=J([(c-L(HEM),HEM),(c,HEM-0.1),(c+L(HEM),HEM)])
    return Panel('cote',[('hem',hem),('devant',f),('emm',top),('cote',s1),('fente',s2)],'veste')
def front():
    cf=57.5
    w=lambda v:np.interp(v,[HEM,-38,-20,-9,0,2],[22.9,24.1,23.4,23.6,24.0,24.0])
    s=J([(cf-w(HEM),HEM),(cf-w(-38),-38),(cf-w(-20),-20),(cf-w(-9),-9),(cf-w(1.6),1.6)])[::-1]
    arm=J([(35.6,25.0),(36.6,19.5),(37.2,12.5),(36.2,5.5),(cf-w(1.6),1.6)])                    # epaule -> bas
    sho=J([(48.6,31.2),(42,28.3),(35.6,25.0)])
    v=J([(57.5,-13.0),(54.5,5),(50.6,22),(48.6,31.2)])
    b1=J([(57.5,-25),(57.5,-13.0)]); b2=J([(53.5,HEM-1.0),(56.4,-47),(57.4,-36),(57.5,-25)])
    hem=J([(cf-w(HEM),HEM),(45,HEM-0.8),(53.5,HEM-1.0)])
    return Panel('devant',[('hem',hem),('bas',b2),('bouton',b1),('revers',v),('epaule',sho),('emm',arm),('cote',s)],'veste')
# --- manche : u autour du bras (0 = dehors, + = vers l'avant), v = 0 a la ligne de biceps
CAP=18.0; CUFF=-43.5; ELB=-15.0
def axis(v,bend): return np.where(v<ELB,(ELB-v)*np.tan(np.radians(bend)),0.0)
def top_sleeve(cap=CAP,bend=8.0,cuff=CUFF,wk=1.0):
    wd=lambda v:wk*np.interp(v,[cuff,ELB,0,8],[17.0,21.8,24.4,24.0]); c=lambda v:axis(v,bend)
    hv=7.8; vs=np.array([cuff,-34,-25,ELB,-7,0,hv])
    hind=J([(c(v)-wd(v)/2-(0.45 if v==ELB else 0),v) for v in vs])[::-1]
    vs2=np.array([cuff,-34,-25,ELB,-7,1.2]); fore=J([(c(v)+wd(v)/2-(0.35 if v==ELB else 0),v) for v in vs2])
    HT=(-wd(hv)/2,hv); FT=(wd(1.2)/2,1.2)
    capc=J([FT,(10.7,5.2),(8.6,11.2),(5.2,15.8),(0.6,cap),(-4.6,16.2),(-9.0,12.0),HT])
    hem=J([(c(cuff)-wd(cuff)/2,cuff-0.0),(c(cuff)+wd(cuff)/2,cuff+0.6)])
    fore[0]=hem[-1]
    return Panel('mdessus',[('hem',hem),('avant',fore),('tete',capc),('arriere',hind)],'manche')
def under_sleeve(bend=8.0,cuff=CUFF,wk=1.0):
    wd=lambda v:wk*np.interp(v,[cuff,ELB,0,8],[12.4,15.4,17.4,18.0]); c=lambda v:-axis(v,bend)
    hv=7.8; vs=np.array([cuff,-34,-25,ELB,-7,0,hv]); hind=J([(c(v)+wd(v)/2+(0.45 if v==ELB else 0),v) for v in vs])
    vs2=np.array([cuff,-34,-25,ELB,-7,1.2]); fore=J([(c(v)-wd(v)/2+(0.35 if v==ELB else 0),v) for v in vs2])[::-1]
    top=J([(wd(hv)/2,hv),(5.8,3.0),(1.6,0.2),(-3.4,-0.3),(-wd(1.2)/2,1.2)])
    hem=J([(c(cuff)-wd(cuff)/2,cuff+0.6),(c(cuff)+wd(cuff)/2,cuff)])
    fore[-1]=hem[0]
    return Panel('mdessous',[('hem',hem),('arriere',hind),('tete',top),('avant',fore)],'manche')
def report():
    b,s,f=back(),side(),front(); AH=b.len('emm')+s.len('emm')+f.len('emm'); t,u=top_sleeve(),under_sleeve()
    print("emmanchure",round(b.len('emm'),1),round(s.len('emm'),1),round(f.len('emm'),1),"=",round(AH,1),"tete de manche",round(t.len('tete'),1),round(u.len('tete'),1),"=",round(t.len('tete')+u.len('tete'),1))
    print("epaules dos/devant",round(b.len('epaule'),2),round(f.len('epaule'),2)," cote dos/petit cote",round(b.len('cote'),2),round(s.len('cote'),2)," petit cote/devant",round(s.len('devant'),2),round(f.len('cote'),2))
    print("manche arriere",round(t.len('arriere'),2),round(u.len('arriere'),2)," avant",round(t.len('avant'),2),round(u.len('avant'),2))
if __name__=="__main__": report()
