import numpy as np, cv2, trimesh
from PIL import Image
im=Image.open('cut_rembg.png').convert('RGBA')
a=np.array(im)
a=a[340:700,30:706]           # recorte del zapato (sin el logo de abajo)
al=a[...,3]
m=(al>140).astype(np.uint8)
n,lab,st,_=cv2.connectedComponentsWithStats(m)
k=1+np.argmax(st[1:,4]);m=(lab==k).astype(np.uint8)
m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((5,5),np.uint8))
m=cv2.GaussianBlur(m.astype(np.float32),(0,0),1.2)>0.5
m=m.astype(np.uint8)
H,W=m.shape;print('crop',W,H)
# textura RGB: rellenar fuera de la máscara con el color más cercano (evita bordes)
rgb=a[...,:3].copy()
inv=(m==0).astype(np.uint8)
rgb=cv2.inpaint(rgb,cv2.dilate(inv,np.ones((3,3),np.uint8)),5,cv2.INPAINT_TELEA)
Image.fromarray(rgb).save('shoe_tex.jpg',quality=95)
Image.fromarray((m*255).astype(np.uint8)).save('shoe_mask.png')
# profundidad inflada
d=cv2.distanceTransform(m,cv2.DIST_L2,5)
R=70.0                      # radio de redondeo en px
dn=np.clip(d/R,0,1)
prof=np.sqrt(1-(1-dn)**2)
yy=np.linspace(0,1,H)[:,None]
taper=1-0.38*np.clip((0.55-yy)/0.55,0,1)       # más angosto arriba (caña), más ancho en la suela
Hh=0.17*W
z=Hh*prof*taper
z=cv2.GaussianBlur(z.astype(np.float32),(0,0),2.0)*m
np.save('z.npy',z)
# malla (submuestreo 2)
s=2
ys,xs=np.mgrid[0:H:s,0:W:s]
mm=m[::s,::s]>0
zz=z[::s,::s].copy()
bd=mm & ~cv2.erode(mm.astype(np.uint8),np.ones((3,3),np.uint8)).astype(bool)
zz[bd]=0
h,w=mm.shape
idx=-np.ones((h,w),int);cnt=0
verts=[];uvs=[]
for j in range(h):
    for i in range(w):
        if mm[j,i]:
            idx[j,i]=cnt;cnt+=1
            verts.append((xs[j,i],ys[j,i]));uvs.append((xs[j,i]/W,1-ys[j,i]/H))
verts=np.array(verts,float);uvs=np.array(uvs);zv=np.array([zz[j,i] for j in range(h) for i in range(w) if mm[j,i]])
F=[]
for j in range(h-1):
    for i in range(w-1):
        q=[idx[j,i],idx[j,i+1],idx[j+1,i+1],idx[j+1,i]]
        if min(q)>=0:
            F+=[(q[0],q[1],q[2]),(q[0],q[2],q[3])]
F=np.array(F)
scale=0.30/W   # zapato de ~30 cm de largo (unidades en metros)
V=np.column_stack([(verts[:,0]-W/2)*scale,-(verts[:,1]-H)*scale,zv*scale])
Vb=V.copy();Vb[:,2]*=-1
nV=len(V)
Vall=np.vstack([V,Vb]);UV=np.vstack([uvs,uvs])
Fall=np.vstack([F[:,::-1],F+nV])
mesh=trimesh.Trimesh(Vall,Fall,process=False)
mesh.visual=trimesh.visual.TextureVisuals(uv=UV,image=Image.open('shoe_tex.jpg'))
mesh.export('zapato.glb')
print('verts',len(Vall),'faces',len(Fall),'size m',mesh.extents)
