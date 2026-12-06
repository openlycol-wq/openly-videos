import json,subprocess,re,numpy as np,pathlib,sys
R=pathlib.Path(__file__).parent; g=json.load(open(R/"guion.json"))
REP=[("Openly","Ópenli"),("«open»","óupen"),("WhatsApp","guasap"),("La O ","La o, "),("La P,","La pe,"),("La E,","La e,"),("La N,","La ene,"),("La L,","La ele,"),("la Y,","la i griega,"),("30 días","treinta días"),("ABIERTO","abierto"),("A las 10","A las diez"),("7 de la","siete de la"),("3 de la","tres de la"),("9 de la","nueve de la"),("DÍA","día"),("mesa 6","mesa seis"),("SÁBADO","sábado"),("en 3D","en tres de"),("ZAPATOS","zapatos"),("construcción en 3D","construcción en tres de"),("Comenta 3D","Comenta tres de"),("cm","centímetros"),("IA","i a")]
CLI="/root/.claude/skills/hyperframes/scripts/plugin-cli.mjs"
only=[int(x) for x in sys.argv[1:]]
def tail(f):
    x=subprocess.run(["ffmpeg","-v","error","-i",f,"-ac","1","-ar","24000","-f","f32le","-"],capture_output=True).stdout
    a=np.frombuffer(x,np.float32); e=a[-1440:]; return 20*np.log10(np.sqrt((e**2).mean())+1e-9), len(a)/24000
D=json.load(open(R/"voz/duraciones.json")) if (R/"voz/duraciones.json").exists() else {}
txts=[]
for i,f in enumerate(g["frases"]):
    t=f["t"]
    for a,b in REP: t=t.replace(a,b)
    txts.append(t)
    if only and i not in only: continue
    out=str(R/f"voz/f{i:02d}.wav")
    for k,suf in enumerate(["",' …',' … .']):
        subprocess.run(["node",CLI,"tts",t+suf,"-v","em_alex","-l","es","-s","1.0","-o",out],cwd=R/"proj",capture_output=True)
        db,d=tail(out)
        if db<-55: break
    # trim trailing silence
    subprocess.run(["ffmpeg","-v","error","-y","-i",out,"-af","areverse,silenceremove=start_periods=1:start_threshold=-50dB,areverse,apad=pad_dur=0.05",out+".t.wav"]); pathlib.Path(out+".t.wav").replace(out)
    db,d=tail(out); D[str(i)]=round(d,2); print(i,k,round(db,1),round(d,2),t,flush=True)
json.dump(D,open(R/"voz/duraciones.json","w")); json.dump(txts,open(R/"voz/tts.json","w"),ensure_ascii=False)
print(D, sum(D.values()))
