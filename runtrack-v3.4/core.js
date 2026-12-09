// RUNTRACK Kernlogik (aus Phase 3/9/13 portiert, ohne Abhängigkeiten, in Node testbar)
(function(root){
const MAX_ACC=25, MAX_SPEED=12, MIN_STEP=3, R=6371008.8, rad=d=>d*Math.PI/180;
function haversine(a,b){const dl=rad(b.lat-a.lat),dn=rad(b.lng-a.lng);
 const h=Math.sin(dl/2)**2+Math.cos(rad(a.lat))*Math.cos(rad(b.lat))*Math.sin(dn/2)**2;
 return 2*R*Math.asin(Math.min(1,Math.sqrt(h)));}
function evaluate(prev,n){
 if(n.acc==null||n.acc<0||n.acc>MAX_ACC)return{v:'inaccurate',d:0};
 if(!prev)return{v:'accept',d:0};
 const dt=(n.t-prev.t)/1000; if(dt<=0)return{v:'duplicate',d:0};
 const d=haversine(prev,n); if(d/dt>MAX_SPEED)return{v:'jump',d:0};
 if(d<Math.max(MIN_STEP,n.acc*0.4))return{v:'jitter',d:0}; return{v:'accept',d};}
function recentSpeed(p,w=12000){if(p.length<2)return 0;const l=p[p.length-1];let i=p.length-1;
 while(i>0&&l.t-p[i-1].t<=w)i--; const dt=(l.t-p[i].t)/1000; if(dt<3)return 0;
 let d=0;for(let k=i+1;k<p.length;k++)d+=haversine(p[k-1],p[k]);return d/dt;}
function segD(p,a,b){const kx=Math.cos(rad(a.lat))*111320,ky=110540;
 const px=(p.lng-a.lng)*kx,py=(p.lat-a.lat)*ky,bx=(b.lng-a.lng)*kx,by=(b.lat-a.lat)*ky,l2=bx*bx+by*by;
 const t=l2===0?0:Math.max(0,Math.min(1,(px*bx+py*by)/l2));return Math.hypot(px-t*bx,py-t*by);}
function altDev(p,a,b){if([p,a,b].some(q=>typeof q.alt!=='number'))return 0;const sp=b.t-a.t,f=sp>0?(p.t-a.t)/sp:0;return Math.abs(p.alt-(a.alt+(b.alt-a.alt)*f));}
function elevation(pts,distM){if(distM<1000)return null;const a=pts.filter(p=>typeof p.alt==='number');if(a.length<5||a.length<pts.length*0.8)return null;
 const v=a.map(p=>p.alt),s=v.map((_,i)=>{const w=v.slice(Math.max(0,i-2),i+3);return w.reduce((x,y)=>x+y,0)/w.length;});
 let ref=s[0],g=0,l=0;for(const x of s){if(x-ref>=3){g+=x-ref;ref=x;}else if(ref-x>=3){l+=ref-x;ref=x;}}return{gain:Math.round(g),loss:Math.round(l)};}
function simplify(pts,eps=2.5){if(pts.length<3)return pts;const k=new Uint8Array(pts.length);k[0]=k[pts.length-1]=1;
 const st=[[0,pts.length-1]];while(st.length){const[a,b]=st.pop();let m=0,ix=-1;
  for(let i=a+1;i<b;i++){const d=Math.max(segD(pts[i],pts[a],pts[b])/eps,altDev(pts[i],pts[a],pts[b])/3);if(d>m){m=d;ix=i;}}
  if(ix>-1&&m>1){k[ix]=1;st.push([a,ix],[ix,b]);}}
 return pts.filter((_,i)=>k[i]);}
// Auto-Pause: 8 s unter ~3 km/h pausiert, 3 s über ~4,7 km/h setzt fort
function stepAuto(s,sp,t){
 if(!s.paused){if(sp<0.8){const slow=s.slow??t;return{paused:t-slow>=8000,slow,fast:null};}return{paused:false,slow:null,fast:null};}
 if(sp>=1.3){const fast=s.fast??t;return{paused:!(t-fast>=3000),slow:null,fast};}
 return{paused:true,slow:null,fast:null};}
const startOfWeek=d=>{const x=new Date(d);x.setHours(0,0,0,0);x.setDate(x.getDate()-((x.getDay()+6)%7));return x;};
const weekIdx=d=>{const s=startOfWeek(d);return Math.floor(Date.UTC(s.getFullYear(),s.getMonth(),s.getDate())/6048e5);};
function streak(runs,now=new Date()){const w=new Set(runs.map(r=>weekIdx(new Date(r.startedAt))));const c=weekIdx(now);
 let cur=0;for(let i=w.has(c)?c:c-1;w.has(i);i--)cur++;
 let best=0,run=0,pv=NaN;for(const x of[...w].sort((a,b)=>a-b)){run=x===pv+1?run+1:1;best=Math.max(best,run);pv=x;}
 return{current:cur,best};}
function badges(runs,goalM){let tot=0,lg=0;const pw=new Map();
 for(const r of runs){tot+=r.distanceM;lg=Math.max(lg,r.distanceM);const w=weekIdx(new Date(r.startedAt));pw.set(w,(pw.get(w)||0)+r.distanceM);}
 const gw=goalM>0?[...pw.values()].filter(m=>m>=goalM).length:0,bs=streak(runs).best;
 return[['first','Erster Lauf','1',runs.length,1],['km1','Erster Kilometer','1K',lg,1000],['r5','Erste 5 km','5K',lg,5000],
 ['r10','Erste 10 km','10K',lg,10000],['half','Halbmarathon','21K',lg,21097],['t50','50 km gesamt','50',tot,50000],
 ['t100','100 km gesamt','100',tot,100000],['t250','250 km gesamt','250',tot,250000],['wk3','3 Wochen in Folge','3W',bs,3],
 ['wk8','8 Wochen in Folge','8W',bs,8],['goal','Wochenziel erreicht','Ziel',gw,1]]
 .map(([id,title,label,v,t])=>({id,title,label,earned:v>=t,progress:Math.min(1,v/t)}));}
function activeWeeks(runs,n=12,now=new Date()){const w=new Set(runs.map(r=>weekIdx(new Date(r.startedAt)))),c=weekIdx(now);let k=0;for(let i=0;i<n;i++)if(w.has(c-i))k++;return k;}
const api={activeWeeks,haversine,evaluate,recentSpeed,simplify,stepAuto,startOfWeek,weekIdx,streak,badges,elevation};
if(typeof module!=='undefined')module.exports=api;else root.Core=api;
})(this);
