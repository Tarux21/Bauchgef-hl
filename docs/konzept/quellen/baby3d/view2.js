const {chromium}=require('playwright');const fs=require('fs');const [,,out,sz,...vs]=process.argv;
(async()=>{const b=await chromium.launch({args:['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});const n=vs.length,W=+sz,c=Math.min(Math.floor(1920/W),n);const p=await b.newPage({viewport:{width:c*W,height:Math.ceil(n/c)*W}});
p.on('console',m=>{if(!/Driver/.test(m.text()))console.log(m.text())});p.on('pageerror',e=>console.log(e.message));
await p.setContent('<body style="margin:0;display:flex;flex-wrap:wrap">'+vs.map(()=>`<div style="width:${W}px;height:${W}px;background:radial-gradient(circle at 50% 45%,#b8443a,#6b1a24 60%,#2c0a14)"><canvas width=${W} height=${W}></canvas></div>`).join('')+'</body>');
await p.addScriptTag({path:__dirname+'/baby.js'});const t=Date.now();
await p.evaluate(([d,vs])=>{const o=document.createElement('canvas');const c0=document.querySelector('canvas');o.width=o.height=c0.width*2;const B=createBaby(o,JSON.parse(d));document.querySelectorAll('canvas').forEach((c,i)=>{const[w,y,x,z,h]=vs[i].split(',').map(Number);B.draw({w,yaw:y||0,pitch:x||0,zoom:z||.86,heart:h||0,t:1});const q=c.getContext('2d');q.imageSmoothingQuality='high';q.drawImage(o,0,0,c.width,c.height)})},[fs.readFileSync(__dirname+'/babydata.json','utf8'),vs]);
console.log('ms',Date.now()-t);await p.screenshot({path:out+'.png'});await b.close()})()
