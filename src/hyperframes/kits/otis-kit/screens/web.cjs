// node web.cjs pages.json <outdir> [names...] : tall real-page captures + browser bar + smooth scroll -> 30 fps takes. All numbers in CSS px.
const os=require('os'),cp=require('child_process'),fs=require('fs'),pup=require((d=>fs.readdirSync(d).map(x=>d+'/'+x+'/node_modules/puppeteer-core').find(x=>fs.existsSync(x)))(os.homedir()+'/.npm/_npx'));
const chrome=cp.execSync("ls -d ~/.cache/hyperframes/chrome/chrome-headless-shell/*/*/chrome-headless-shell | tail -1").toString().trim(),[,,PAGES,OUTD,...ARG]=process.argv,OUT=OUTD.replace(/\/?$/,'/');
// page row: [name, url, shown url, page height, scroll keys [[t,y],...], seconds (0 = still)]
const P=JSON.parse(fs.readFileSync(PAGES));
const bar=u=>`<!doctype html><body style="font-family:system-ui;margin:0;background:#0000"><div style="width:1280px;height:52px;background:#1f2023;border-bottom:1px solid #000;box-sizing:border-box;position:relative;font:13px system-ui">${['#ff5f57','#febc2e','#28c840'].map((c,i)=>`<i style="position:absolute;left:${20+i*20}px;top:20px;width:12px;height:12px;border-radius:50%;background:${c}"></i>`).join('')}<div style="position:absolute;left:400px;width:480px;top:11px;height:30px;border-radius:8px;background:#34363b;color:#e4e4e6;text-align:center;line-height:30px">${u}</div><span style="position:absolute;left:106px;top:15px;color:#8e9096;font-size:17px;letter-spacing:18px">‹›</span></div>`;
(async()=>{const b=await pup.launch({executablePath:chrome,args:['--allow-file-access-from-files']});
for(const[n,u,su,h,K,d]of P){if(ARG.length&&!ARG.includes(n))continue;const p=await b.newPage();await p.setViewport({width:1280,height:748,deviceScaleFactor:2});await p.emulateMediaFeatures([{name:'prefers-color-scheme',value:'dark'}]);
 await p.goto(u,{waitUntil:'networkidle2',timeout:60000}).catch(()=>{});await new Promise(r=>setTimeout(r,2500));
 const T='/tmp/otk-'+n;await p.screenshot({path:T+'.png',clip:{x:0,y:0,width:1280,height:h},captureBeyondViewport:true});
 await p.setViewport({width:1280,height:52,deviceScaleFactor:2});await p.goto('data:text/html;charset=utf8,'+encodeURIComponent(bar(su)));await p.screenshot({path:T+'-b.png',clip:{x:0,y:0,width:1280,height:52}});await p.close();
 const D='[1]pad=2560:1600:0:0[b];';
 if(!d){cp.execSync(`ffmpeg -v error -y -i ${T}.png -i ${T}-b.png -filter_complex "[0]crop=2560:'min(ih,1496)':0:0,pad=2560:1496:0:0:black[p];[1][p]vstack" -frames:v 1 ${OUT}${n}.png`);}
 else{let y=String(K[0][1]*2);for(let i=1;i<K.length;i++){const[t0,a]=K[i-1],[t1,z]=K[i];y+=`+${(z-a)*2}*(3*pow(clip((t-${t0})/${t1-t0},0,1),2)-2*pow(clip((t-${t0})/${t1-t0},0,1),3))`.replace(/,/g,'\\,')}
  cp.execSync(`ffmpeg -v error -y -loop 1 -framerate 30 -t ${d} -i ${T}.png -loop 1 -framerate 30 -t ${d} -i ${T}-b.png -filter_complex "[0]format=yuv444p,crop=2560:1496:0:${y}[p];[1]format=yuv444p[b];[b][p]vstack,format=yuv420p" -c:v libx264 -crf 15 -preset medium -g 15 ${OUT}${n}.mp4`);}
 console.log(n)}
await b.close()})();
