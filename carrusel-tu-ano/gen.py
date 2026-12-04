from playwright.sync_api import sync_playwright
LOGO='<svg class="logo" viewBox="0 0 100 110"><defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="1"><stop stop-color="#2f6df6"/><stop offset="1" stop-color="#1fc8c8"/></linearGradient></defs><path d="M50 2L96 28V82L50 108L4 82V28Z" fill="url(#g)"/><circle cx="50" cy="55" r="26" fill="none" stroke="#fff" stroke-width="9"/></svg>'
def waves(c,pos,seed):
    stops=''.join(f'<ellipse cx="{540+((i*seed*37)%260-130)}" cy="{40+i*6}" rx="{780-i*125}" ry="{250-i*40}" fill="{c[i%len(c)]}"/>' for i in range(6))
    return f'<svg class="w {pos}" viewBox="0 0 1080 420"><filter id="f{pos}" x="-30%" y="-60%" width="160%" height="220%"><feTurbulence type="fractalNoise" baseFrequency="0.0025 0.008" numOctaves="2" seed="{seed}"/><feDisplacementMap in="SourceGraphic" scale="230"/><feGaussianBlur stdDeviation="17"/></filter><g filter="url(#f{pos})">{stops}</g></svg>'
V=['#4b3a9e','#8f86ff','#3c5a1c','#bfe8ff','#ffd29a','#7a6cf0']
L=['#34461a','#ff6a50','#2c3d17','#9b8cff','#8fbf3a','#ff7a45']
T=['#1d5a33','#4fc3d4','#ff6a60','#7f86ff','#b7f4ff','#58a83a']
S=[
('#b3a8ff',waves(V,'top',4),'<div class="a">Este año dijiste</div><div class="big">47</div><div class="a">veces</div><div class="q">«Mañana respondo<br>ese mensaje».</div><div class="s">Spoiler: el cliente no esperó.</div>'),
('#d3ee6a',waves(L,'top',9),'<div class="m">Escribiste «ya te<br>paso el precio»<br>312 veces.<br>A mano. Una por una.</div>'),
('#b3a8ff',waves(V,'bot',12),'<div class="h">Pasaste 2.190<br>minutos</div><div class="p">Buscando en el chat qué talla<br>era la que te habían pedido.</div>'),
('#d3ee6a',waves(L,'top',21),'<div class="list"><div class="t">Tus preguntas en repeat:</div>'+''.join(f'<div class="r"><i>{i}</i>{x}</div>' for i,x in enumerate(['¿Precio?','¿Hay disponible?','¿Hacen envíos?','¿A qué hora abren?','¿Sigues ahí?'],1))+'</div>'),
('#55c9d9',waves(T,'top',6)+waves(T,'bot',15),'<div class="h xl">El próximo año<br>que responda<br>tu asistente</div><div class="p">Comenta RESUMEN y te mostramos<br>cómo quedaría en tu negocio.</div>'),
]
CSS='''*{margin:0;padding:0;box-sizing:border-box}body{width:1080px;height:1350px;background:#232126;overflow:hidden;font-family:Montserrat;text-align:center;position:relative}
.w{position:absolute;left:-60px;width:1200px;height:466px}.top{top:-170px}.bot{bottom:-170px;transform:rotate(180deg)}
.c{position:absolute;inset:0;display:flex;flex-direction:column;justify-content:center;align-items:center;padding:150px 60px 130px}
.a{font-size:100px;font-weight:800;letter-spacing:-3px}.big{font-size:430px;font-weight:900;line-height:.98;letter-spacing:-18px;text-shadow:0 0 70px #7b5cff88}
.q{font-size:62px;font-weight:700;margin-top:45px;line-height:1.3}.s{font-size:40px;font-weight:500;margin-top:42px}
.m{font-size:76px;font-weight:800;line-height:1.38;letter-spacing:-1px}.h{font-size:88px;font-weight:900;line-height:1.2;letter-spacing:-2px}.xl{font-size:82px}.p{font-size:44px;font-weight:500;line-height:1.45;margin-top:55px}
.list{width:100%;padding:0 30px;text-align:left;margin-top:90px}.t{font-size:48px;font-weight:700;padding-bottom:45px;border-bottom:3px solid}
.r{font-size:61px;font-weight:800;padding:42px 0;border-bottom:3px solid;white-space:nowrap}.r i{font-style:normal;font-size:38px;font-weight:500;display:inline-block;width:70px}
.logo{position:absolute;width:56px;left:70px;bottom:52px}.n{position:absolute;right:52px;bottom:60px;color:#fff;font-size:25px;font-weight:600;background:#232126cc;padding:8px 18px;border-radius:30px}
.grain{position:absolute;inset:0;opacity:.13;mix-blend-mode:overlay}'''
GR='<svg class="grain" width="1080" height="1350"><filter id="n"><feTurbulence type="fractalNoise" baseFrequency="0.8"/><feColorMatrix type="saturate" values="0"/></filter><rect width="100%" height="100%" filter="url(#n)"/></svg>'
with sync_playwright() as p:
    b=p.chromium.launch(); pg=b.new_page(viewport={'width':1080,'height':1350})
    for i,(col,w,body) in enumerate(S,1):
        open('/tmp/s.html','w').write(f'<meta charset="utf-8"><style>{CSS}</style><body style="color:{col}">{w}<div class="c">{body}</div>{LOGO}<div class="n">Cifras de ejemplo</div>{GR}</body>')
        pg.goto('file:///tmp/s.html'); pg.evaluate('document.fonts.ready'); pg.screenshot(path=f'{i:02d}.jpg',type='jpeg',quality=93)
    b.close()
