(function(root){
const finite=x=>typeof x==='number'&&Number.isFinite(x);
const mean=a=>a.length&&a.every(finite)?a.reduce((s,x)=>s+x,0)/a.length:null;
const sum=a=>a.length&&a.every(finite)?a.reduce((s,x)=>s+x,0):null;
function stage(v,lo,hi){return !finite(v)?null:{value:v,mid:(lo+hi)/2,delta:Math.round(100*(v-(lo+hi)/2)),status:v>hi?'Above typical range':v<lo?'Below typical range':'Within typical range'};}
function outlook(q,base){if(!finite(q)||!finite(base)||base<=0)return 'Unavailable';let r=q/base;return r>1.15?'Increasing':r<0.85?'Decreasing':'Little change';}
function board(s){s=s.toLowerCase();return /stream increasing/.test(s)?'Yellow — stream increasing':/stream decreasing/.test(s)?'Yellow — stream decreasing':/strong stream/.test(s)?'Red — strong stream':/no stream warnings/.test(s)?'No stream warnings':'Unknown — check EA';}
function weather(rows,today){if(!Array.isArray(rows)||rows.length!==8)throw Error('Incomplete catchment sample');let dates=rows[0].daily.time;let index=dates.indexOf(today);if(index<7||dates.length<index+8)throw Error('Incomplete weather dates');if(rows.some(r=>r.daily.time.join()!==dates.join()))throw Error('Mismatched dates');let rain=dates.map((_,i)=>mean(rows.map(r=>r.daily.precipitation_sum[i])));let soil=mean(rows.map(r=>r.daily.soil_moisture_0_to_100cm_mean[index-1]));return {past:sum(rain.slice(index-7,index)),future:sum(rain.slice(index+1,index+8)),soil,dates:dates.slice(index+1,index+8),rain:rain.slice(index+1,index+8)};}
const api={stage,outlook,board,weather,mean,sum};if(typeof module!=='undefined')module.exports=api;else root.Thames=api;
})(globalThis);
