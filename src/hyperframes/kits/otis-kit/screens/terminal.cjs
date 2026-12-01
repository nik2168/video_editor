// node terminal.cjs take.json [--still t] : replay a real captured session (asciicast) and render it 60 fps.
// take: {cast, title, out, segs:[[castFrom,castTo,seconds],...]}  time is remapped, text is never changed.
const fs=require('fs'),os=require('os'),path=require('path'),cp=require('child_process'),D=__dirname,
 pup=require((d=>fs.readdirSync(d).map(x=>d+'/'+x+'/node_modules/puppeteer-core').find(x=>fs.existsSync(x)))(os.homedir()+'/.npm/_npx')),
 T=JSON.parse(fs.readFileSync(process.argv[2])),H=p=>p.replace(/^~/,os.homedir()),
 L=fs.readFileSync(H(T.cast),'utf8').trim().split('\n').map(JSON.parse),hd=L.shift(),still=process.argv[3]==='--still'?+process.argv[4]:null,
 chrome=cp.execSync("ls -d ~/.cache/hyperframes/chrome/chrome-headless-shell/*/*/chrome-headless-shell | tail -1").toString().trim();
(async()=>{const b=await pup.launch({executablePath:chrome,args:['--allow-file-access-from-files']}),p=await b.newPage();
 await p.setViewport({width:1000,height:760,deviceScaleFactor:3});await p.goto('file://'+D+'/term.html');
 await p.evaluate(async(th,hd,n)=>{await Promise.all([document.fonts.load('12px SFT'),document.fonts.load('bold 12px SFT'),document.fonts.load('italic 12px SFT')]);
  document.getElementById('n').textContent=n;const t=window.term=new Terminal({cols:hd.width,rows:hd.height,fontFamily:'SFT,Menlo,"Apple Symbols","Apple Color Emoji"',fontSize:12,theme:th,allowProposedApi:true,scrollback:0,cursorBlink:false,customGlyphs:true,drawBoldTextInBrightColors:false});
  t.loadAddon(new Unicode11Addon.Unicode11Addon());t.unicode.activeVersion='11';t.open(document.getElementById('t'));},JSON.parse(fs.readFileSync(D+'/theme.json')),hd,T.title||'renewals — claude — '+hd.width+'×'+hd.height);
 const el=await p.$('#w');const bad=new Set();let i=0,shot=null;const adv=async ct=>{let s='';while(i<L.length&&L[i][0]<=ct)s+=L[i++][2].replaceAll('⏺','●');if(!s&&shot)return shot;
  if(s)await p.evaluate(s=>new Promise(r=>term.write(s,()=>requestAnimationFrame(()=>requestAnimationFrame(r)))),s);if(await p.evaluate(u=>{const b=term.buffer.active;for(let y=0;y<term.rows;y++)if(b.getLine(b.viewportY+y).translateToString().includes(u))return true},os.userInfo().username))bad.add(ct.toFixed(1));return shot=await el.screenshot({type:'jpeg',quality:96})};
 if(still!==null){fs.writeFileSync(H(T.out).replace('.mp4','')+'.jpg',await adv(still));return b.close()}
 const ff=cp.spawn('ffmpeg',['-v','error','-y','-f','image2pipe','-c:v','mjpeg','-r','30','-i','-','-vf','crop=trunc(iw/2)*2:trunc(ih/2)*2','-c:v','libx264','-crf','14','-preset','medium','-pix_fmt','yuv420p','-g','15','-movflags','+faststart',H(T.out)],{stdio:['pipe','inherit','inherit']});
 // seg {type:text, at:castTime, sec}: draws the same text the real session received, one key at a time, on its prompt row
 for(const G of T.segs){if(G.type){await adv(G.at);const n=Math.round(G.sec*30);for(let f=0;f<n;f++){const k=Math.min(G.type.length,Math.floor(G.type.length*f/(n*.86)));
  await p.evaluate(s=>{const b=term.buffer.active;let r=0;for(let y=0;y<term.rows;y++)if((b.getLine(b.viewportY+y).translateToString()).startsWith('❯'))r=y+1;return new Promise(d=>term.write('\x1b['+r+';3H'+s.padEnd(110)+'\x1b['+r+';'+(3+s.length)+'H',()=>requestAnimationFrame(()=>requestAnimationFrame(d))))},G.type.slice(0,k));
  if(!ff.stdin.write(await el.screenshot({type:'jpeg',quality:96})))await new Promise(r=>ff.stdin.once('drain',r))}shot=null;continue}
 const[a,z,d]=G;for(let f=0,n=Math.round(d*30);f<n;f++)if(!ff.stdin.write(await adv(a+(z-a)*f/n)))await new Promise(r=>ff.stdin.once('drain',r))}
 if(bad.size)console.log('USERNAME VISIBLE',T.out,[...bad].slice(0,3),bad.size);ff.stdin.end();await new Promise(r=>ff.on('close',r));await b.close()})();
