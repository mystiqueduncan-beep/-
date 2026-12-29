const sourcePaths=[[[253,565,5],[365,525,590,325,544,252,6],[528,217,449,250,455,426,10],[456,523,511,712,409,720,9],[361,725,338,668,473,608,6],[661,513,928,250,944,146,6],[960,47,797,112,793,367,9],[788,479,895,667,836,712,10],[789,756,714,692,853,624,7],[1018,508,1359,168,1284,118,6],[1221,89,1281,262,1297,423,12],[1319,818,1075,746,1175,676,9],[1210,651,1242,652,1273,646,6],[1511,619,1686,453,1597,394,13],[1511,337,1327,400,1156,497,6]],[[1156,497,6],[1288,424,1501,327,1500,245,12],[1497,124,1168,237,891,399,6]],[[962,319,6],[954,334,945,351,937,366,6],[961,362,991,357,1012,354,6],[1004,370,994,389,985,405,6]]];
const sourceBounds={"x":238,"y":86,"width":1401,"height":662};
(() => {
 const wrap=document.querySelector('.pearl-canvas-logo');
 if(!wrap)return;
 const canvas=wrap.querySelector('canvas'),ctx=canvas.getContext('2d',{alpha:true});
 if(!ctx)return;
 const {x:ox,y:oy,width,height}=sourceBounds;canvas.width=width;canvas.height=height;
 const points=[];let length=0;
 for(const path of sourcePaths){
  let P=path[0];
  for(const [x,y,u,v,X,Y,w] of path.slice(1)){
   for(let j=0;j<=65;j++){
    const t=j/65,s=1-t,F=(f,g,h,i)=>s*s*s*f+3*s*s*t*g+3*s*t*t*h+t*t*t*i;
    const q=[F(P[0],x,u,X),F(P[1],y,v,Y),P[2]+(w-P[2])*t*t*(3-2*t)];
    if(j){const before=points[points.length-1];length+=Math.hypot(q[0]-before[0],q[1]-before[1]);}
    points.push([...q,length,j===0]);
   }P=[X,Y,w];
  }
 }
 const ink='#214b3e',period=2700;
 const colors=[ink,'#4b7b72','#a69ab2','#deb6a2','#faf1d5','#86afa2','#486b62',ink];
 const stops=[0,.19,.34,.44,.50,.62,.81,1];
 function draw(c,end,fill){
  c.fillStyle=fill;
  for(let i=1;i<points.length;i++){
   const [x,y,w,l,start]=points[i];if(l>end*length)break;if(start)continue;
   const [X,Y,W]=points[i-1],r=Math.atan2(y-Y,x-X),dx=Math.sin(r),dy=-Math.cos(r);
   c.beginPath();c.moveTo(X+dx*W/2,Y+dy*W/2);c.lineTo(x+dx*w/2,y+dy*w/2);
   c.lineTo(x-dx*w/2,y-dy*w/2);c.lineTo(X-dx*W/2,Y-dy*W/2);c.fill();
   c.beginPath();c.arc(x,y,w/2,0,2*Math.PI);c.fill();
  }
 }
 const mask=document.createElement('canvas');mask.width=width;mask.height=height;
 const m=mask.getContext('2d',{alpha:true});m.translate(-ox,-oy);draw(m,1,ink);
 let priorOffset=null,direction=1,lastPhase=0;
 // The existing AI dock paints its shared 2.7 s cosine offset; infer the phase
 // without changing any behavior of either floating button.
 function dockPhase(elapsed){
  const dock=document.querySelector('#bs-ai-root .bs-ai-dock');
  const offset=dock?parseFloat(dock.style.getPropertyValue('--bs-reading-offset')):NaN;
  if(!Number.isFinite(offset)){priorOffset=null;return (elapsed%period)/period;}
  const half=Math.acos(Math.max(-1,Math.min(1,1+offset/3)))/(2*Math.PI);
  if(priorOffset!==null){
   const delta=offset-priorOffset;
   if(delta < -0.001)direction=1;
   if(delta > 0.001)direction=-1;
   if(Math.abs(delta) <= .001)return lastPhase;
  }else direction=1;
  priorOffset=offset;lastPhase=direction===1?half:1-half;return lastPhase;
 }
 const preference=matchMedia('(prefers-reduced-motion: reduce)');
 const start=performance.now();let frame=null,completed=false;
 function paint(now){
  const elapsed=now-start,p=Math.max(0,Math.min(1,(elapsed/1000-.12)/2.95));
  const eased=.68*p+.32*(.5-.5*Math.cos(Math.PI*p));
  ctx.setTransform(1,0,0,1,0,0);ctx.globalCompositeOperation='source-over';
  // Clear to transparent, never paint the source video's ivory background.
  ctx.clearRect(0,0,width,height);
  if(preference.matches){ctx.drawImage(mask,0,0);return;}
  if(p<1&&!completed){
   ctx.setTransform(1,0,0,1,-ox,-oy);draw(ctx,eased,ink);ctx.resetTransform();
  }else{
   completed=true;wrap.dataset.writingComplete="true";ctx.drawImage(mask,0,0);
   const phase=dockPhase(elapsed),gx=940+(phase-.48)*3600;
   ctx.globalCompositeOperation='source-in';ctx.setTransform(1,0,0,1,-ox,-oy);
   const gradient=ctx.createLinearGradient(gx-480,600,gx+380,250);
   colors.forEach((color,i)=>gradient.addColorStop(stops[i],color));
   ctx.fillStyle=gradient;ctx.fillRect(ox,oy,width,height);
   ctx.resetTransform();ctx.globalCompositeOperation='source-over';
  }
 }
 function tick(now){paint(now);if(!preference.matches&&!document.hidden)frame=requestAnimationFrame(tick);else frame=null;}
 function resume(){
  if(frame!==null)cancelAnimationFrame(frame);
  if(preference.matches){completed=true;wrap.dataset.writingComplete="true";paint(performance.now());frame=null;}
  else if(!document.hidden)frame=requestAnimationFrame(tick);
 }
 wrap.dataset.canvasReady='true';resume();
 document.addEventListener('visibilitychange',resume);
 if(preference.addEventListener)preference.addEventListener('change',resume);
 else if(preference.addListener)preference.addListener(resume);
})();
