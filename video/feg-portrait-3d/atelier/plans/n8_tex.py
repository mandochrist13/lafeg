import cv2,numpy as np,glob
O=[]
for n in ("plywood","ash_veneer","white_maple_veneer","okoume_veneer","cherry_veneer"):
    f=[x for x in glob.glob("lib/texture/%s/**/*"%n,recursive=True) if "diff" in x.lower()][:1]
    im=cv2.imread(f[0]); print(n,f[0],im.shape,(im/255.).mean((0,1))[::-1]**2.2); O.append(cv2.resize(im,(380,380)))
cv2.imwrite("epreuves/n8/tex.jpg",np.hstack(O))
