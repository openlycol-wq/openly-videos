import puppeteer from '/home/claude/rec/node_modules/puppeteer-core/lib/esm/puppeteer/puppeteer-core.js';
const [dir,n]=[process.argv[2],+process.argv[3]];
const b=await puppeteer.launch({executablePath:'/opt/pw-browsers/chromium-1243/chrome-linux64/chrome',args:['--no-sandbox','--allow-file-access-from-files']});
const p=await b.newPage();await p.setViewport({width:1080,height:1350});
for(let i=1;i<=n;i++){await p.goto('file://'+dir+'/s'+i+'.html');await p.evaluateHandle('document.fonts.ready');await new Promise(r=>setTimeout(r,250));
const o=await p.evaluate(()=>{let bad=[];document.querySelectorAll('.chk').forEach(e=>{const r=e.getBoundingClientRect();if(r.bottom>1290||r.right>1030||r.left<50||r.top<40)bad.push(e.className+':'+Math.round(r.left)+','+Math.round(r.top)+','+Math.round(r.right)+','+Math.round(r.bottom))});return bad});
console.log(i,o.length?'FUERA '+o.join(' | '):'ok');
await p.screenshot({path:dir+'/carrusel-0'+i+'.jpg',type:'jpeg',quality:93});}
await b.close();
