#!/usr/bin/env python3
"""Reel catálogo · estilo chat de WhatsApp. Tiempos desde voz/duraciones.json.  python3 generar.py"""
import json,re,pathlib
R=pathlib.Path(__file__).parent
ICONS=pathlib.Path("/home/claude/openly-video-01/deps/node_modules/lucide-static/icons")
g=json.load(open(R/"guion.json")); dur=json.load(open(R/"voz/duraciones.json"))
GAP={0:1.2,1:.5,2:.8,3:.3,4:.4,5:.5,6:2.0,7:.5,8:.9,9:1.0}
T=[];t=0.45
for i,f in enumerate(g["frases"]):
    t+=GAP.get(i,0.18);T.append(round(t,2));t+=dur[str(i)]+0.22
MAIN=round(t+1.2,1)
json.dump({"T":T,"MAIN":MAIN},open(R/"voz/tiempos.json","w"))
KEY=["noche","lleno","Camilo","audios","llamadas","servilleta","mesa","pierde","espera","va","Marta","demo","web","cocina","estado","platos","SÁBADO","ejemplo"]
subs=[]
for i,f in enumerate(g["frases"]):
    ws=f["t"].split();ch=[ws[k:k+3] for k in range(0,len(ws),3)]
    if len(ch)>1 and len(ch[-1])==1: x=ch.pop(); ch[-1]+=x
    tot=sum(len(w)+1 for w in ws);a=T[i];d=dur[str(i)]
    for c in ch:
        L=sum(len(w)+1 for w in c);e=a+d*L/tot
        kw=-1
        for j,w in enumerate(c):
            if re.sub(r"[^\wÁÉÍÓÚáéíóúñÑ]","",w) in KEY: kw=j
        subs.append({"s":round(a,2),"e":round(e,2),"w":c,"k":kw});a=e
def icon(m):
    n,s,c=m.group(1),m.group(2),m.group(3)
    x=(ICONS/f"{n}.svg").read_text();x=re.sub(r'width="\d+"',f'width="{s}"',x,count=1);x=re.sub(r'height="\d+"',f'height="{s}"',x,count=1)
    x=x.replace('stroke="currentColor"',f'stroke="{c}"');return re.sub(r"\s+"," ",re.sub(r"<!--.*?-->","",x,flags=re.S)).strip()
h=(R/"template.html").read_text()
h=re.sub(r"\{\{i:([\w-]+):(\d+):(#?\w+)\}\}",icon,h)
h=h.replace("__T__",json.dumps(T)).replace("__MAIN__",str(MAIN)).replace("__SUBS__",json.dumps(subs,ensure_ascii=False))
(R/"proj/index.html").write_text(h)
print("OK",len(T),"frases",MAIN,"s");print(T)
