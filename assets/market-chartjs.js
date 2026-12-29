/* The original research SVGs remain the accessible/source fallback. Chart.js
 * enhances only two figures using the exact cited official data. */
(() => {
 "use strict";
 const vendor=document.getElementById("market-chart-vendor");
 const reduced=window.matchMedia("(prefers-reduced-motion: reduce)");
 const palette=["#536457","#b4a06d","#8c9d91","#a9b396","#9a8878","#d8cfc0"];
 const format=n=>Number(n).toLocaleString("zh-TW");
 const font={family:'"Noto Sans TC","PingFang TC",system-ui,sans-serif',size:12};
 const ink="#403c34",muted="#62564d",sage=palette[0];
 const charts=[];
 const animate=()=>reduced.matches?false:{duration:900,easing:"easeOutQuart"};
 function enhance(id,configFactory){
   const canvas=document.getElementById(id);
   if(!canvas||typeof window.Chart!=="function")return;
   const wrap=canvas.parentElement,host=wrap.parentElement;
   if(host.classList.contains("market-chart-ready"))return;
   let chart;
   try{
     const config=configFactory(canvas,host);
     wrap.hidden=false;
     host.classList.add("market-chart-ready");
     chart=new Chart(canvas,config);
     charts.push(chart);
     if(id==="market-mix-chart"){
       const buttons=[...host.querySelectorAll(".viz-key")];
       const sync=()=>{
         const selected=buttons.findIndex(b=>b.getAttribute("aria-pressed")==="true");
         chart.data.datasets[0].offset=buttons.map((_,i)=>i===selected?9:0);
         chart.update("none");
       };
       buttons.forEach(b=>b.addEventListener("click",()=>queueMicrotask(sync)));
       if(buttons.some(b=>b.getAttribute("aria-pressed")==="true"))sync();
     }
   }catch(error){
     chart?.destroy();
     host.classList.remove("market-chart-ready");wrap.hidden=true;
   }
 }
 const lineLabels={
   id:"portfolioLineLabels",
   afterDatasetsDraw(chart){
     const ctx=chart.ctx,points=chart.getDatasetMeta(0).data;ctx.save();
     ctx.fillStyle=sage;ctx.font="700 12px system-ui, sans-serif";ctx.textAlign="center";
     points.forEach((p,i)=>ctx.fillText(format(chart.data.datasets[0].data[i]),p.x,p.y-10));
     ctx.restore();
   }
 };
 const centerLabels={
   id:"portfolioRingLabels",
   afterDatasetsDraw(chart){
     const ctx=chart.ctx,arcs=chart.getDatasetMeta(0).data;
     if(!arcs.length)return;
     ctx.save();ctx.textAlign="center";ctx.textBaseline="middle";
     arcs.forEach((arc,i)=>{
       const pos=arc.tooltipPosition();ctx.fillStyle=i===0?"#fffdf7":ink;
       ctx.font="700 12px system-ui, sans-serif";
       // Narrow slices retain their exact values in the interactive legend.
       if(chart.data.datasets[0].data[i]>=7)ctx.fillText(chart.data.datasets[0].data[i].toFixed(1)+"%",pos.x,pos.y);
     });
     const {x,y}=arcs[0];ctx.fillStyle=sage;ctx.font="800 17px system-ui, sans-serif";ctx.fillText(chart.canvas.closest("figure").querySelector(".viz-ring-year").textContent.trim(),x,y-26);
     ctx.fillStyle=muted;ctx.font="600 12px system-ui, sans-serif";ctx.fillText("商品銷售結構",x,y-8);
     ctx.fillStyle=sage;ctx.font="800 24px system-ui, sans-serif";ctx.fillText("100%",x,y+17);
     ctx.fillStyle=muted;ctx.font="600 12px system-ui, sans-serif";ctx.fillText("各品類合計",x,y+38);ctx.restore();
   }
 };
 function lineConfig(canvas,host){
   const source=host.querySelector("svg.turnover"),values=[...source.querySelectorAll(".amount")].map(e=>Number(e.textContent.replace(/,/g,"")));
   const labels=[...source.querySelectorAll("g .axis")].map(e=>e.textContent.trim());
   if(values.length!==5||labels.length!==5)throw Error("Unexpected turnover data");
   return {type:"line",data:{labels,datasets:[{label:"年度營業額",data:values,borderColor:sage,backgroundColor:sage,borderWidth:2.5,pointRadius:5,pointHoverRadius:7,pointHitRadius:16,tension:0}]},
    options:{responsive:true,maintainAspectRatio:false,animation:animate(),layout:{padding:{top:16,right:14}},interaction:{mode:"nearest",intersect:false},plugins:{legend:{display:false},tooltip:{callbacks:{label:c=>format(c.raw)+" 億元"}}},scales:{
     x:{grid:{display:false},ticks:{font,color:muted}},y:{min:1800,max:2200,ticks:{stepSize:100,font,color:muted,callback:format},grid:{color:"#d7cfc1"}}}},plugins:[lineLabels]};
 }
 function ringConfig(canvas,host){
   const buttons=[...host.querySelectorAll(".viz-key")],labels=buttons.map(b=>b.querySelector("span").textContent.trim()),values=buttons.map(b=>Number(b.querySelector("b").textContent.replace("%","")));
   if(values.length!==6||Math.abs(values.reduce((a,b)=>a+b,0)-100)>.01)throw Error("Unexpected product structure");
   return {type:"doughnut",data:{labels,datasets:[{label:"商品銷售額占比",data:values,backgroundColor:palette,borderWidth:0,hoverOffset:5,offset:values.map(()=>0)}]},
    options:{responsive:true,maintainAspectRatio:false,cutout:"56%",radius:"82%",animation:animate(),layout:{padding:9},plugins:{legend:{display:false},tooltip:{callbacks:{label:c=>c.label+" "+Number(c.raw).toFixed(1)+"%"}}},
    onClick:(_,active)=>{if(active.length)buttons[active[0].index]?.click();}},plugins:[centerLabels]};
 }
 function start(){
   if(typeof window.Chart!=="function")return;
   const entries=[["market-revenue-chart",lineConfig],["market-mix-chart",ringConfig]];
   if("IntersectionObserver" in window){
     const observer=new IntersectionObserver(items=>{for(const e of items){if(e.isIntersecting){const found=entries.find(([id])=>id===e.target.dataset.chartFor);if(found)enhance(...found);observer.unobserve(e.target);}}},{rootMargin:"100px 0px"});
     for(const [id] of entries){const host=document.getElementById(id)?.parentElement.parentElement;if(host&&!host.dataset.chartFor){host.dataset.chartFor=id;observer.observe(host);}}
   }else entries.forEach(entry=>enhance(...entry));
 }
 vendor?.addEventListener("load",start,{once:true});
 start();
 reduced.addEventListener?.("change",()=>charts.forEach(c=>{c.options.animation=animate();c.update("none");}));
})();
