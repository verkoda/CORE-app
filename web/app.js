"use strict";
const el=id=>document.getElementById(id);
const put=(id,v)=>{el(id).textContent=v;};
const known=v=>typeof v==="number"&&Number.isFinite(v);
const pct=v=>known(v)?v.toFixed(1)+"%":"Unavailable";
const gib=v=>known(v)?(v/1073741824).toFixed(2)+" GiB":"Unavailable";
let busy=false, lastSample=null;
function metric(id,value,detail){
  put(id,pct(value));put(id+"-detail",detail);
  const bar=el(id+"-bar");bar.hidden=!known(value);if(known(value))bar.value=value;
}
function uptime(s){
  if(!known(s))return "Unavailable";
  const m=Math.floor(s/60);return Math.floor(m/1440)+"d "+Math.floor(m%1440/60)+"h "+m%60+"m";
}
function status(text,cls){put("connection",text);el("connection").className="status "+cls;}
function render(s){
  const h=s.host||{};
  put("hostname",h.name||"Unavailable");
  put("hostinfo",[h.os,h.architecture,h.kernel].filter(Boolean).join(" · ")||"Unavailable");
  put("uptime",uptime(s.uptime_seconds));
  metric("cpu",s.cpu_percent,[h.cpu_model,known(h.logical_cpus)?h.logical_cpus+" logical CPUs":null].filter(Boolean).join(" · ")||"Unavailable");
  metric("ram",s.memory?.percent,s.memory?gib(s.memory.used_bytes)+" / "+gib(s.memory.total_bytes):"Unavailable");
  metric("disk",s.storage?.percent,s.storage?gib(s.storage.free_bytes)+" free · "+gib(s.storage.total_bytes)+" total":"Unavailable");
  put("temp",known(s.temperature_c)?s.temperature_c.toFixed(1)+" °C":"Unavailable");
  put("temp-detail",known(s.temperature_c)?"Maximum reported CPU sensor":"No supported CPU sensor");
  put("ac",s.power?.ac_online===true?"Connected":s.power?.ac_online===false?"Disconnected":"Unavailable");
  put("battery",(s.power?.batteries||[]).map(b=>b.name+" · "+pct(b.percent)+" · "+(b.status||"Unknown")).join(" / ")||"Not reported");
  put("swap",s.swap?s.swap.total_bytes===0?"Not configured":gib(s.swap.used_bytes)+" / "+gib(s.swap.total_bytes):"Unavailable");
  const list=el("network");list.replaceChildren();
  for(const n of s.network||[]){const li=document.createElement("li");li.textContent=n.name+" · "+(n.state||"Unknown")+(n.carrier===true?" · link":n.carrier===false?" · no carrier":"");list.append(li);}
  if(!list.children.length){const li=document.createElement("li");li.textContent="No interfaces reported";list.append(li);}
  lastSample=s.sampled_at;
  put("sampled","Sample "+new Date(lastSample).toLocaleTimeString());
}
async function refresh(){
  if(busy)return;busy=true;el("refresh").disabled=true;
  const controller=new AbortController();const timeout=setTimeout(()=>controller.abort(),6000);
  try{
    const health=await fetch("/api/v1/health",{cache:"no-store",signal:controller.signal});
    if(!health.ok)throw Error("API unavailable");
    const info=await health.json();put("version","v"+info.version+" · STAGING");put("api","Responding");
    const response=await fetch("/api/v1/host",{cache:"no-store",signal:controller.signal});
    if(!response.ok)throw Error("Telemetry unavailable");
    const s=await response.json();render(s);status("CONNECTED","");
  }catch(e){status(lastSample?"STALE · DISCONNECTED":"UNAVAILABLE",lastSample?"stale":"offline");put("api","Live telemetry unverified");put("sampled",lastSample?"Last sample "+new Date(lastSample).toLocaleTimeString()+" · STALE":"No live sample");}
  finally{clearTimeout(timeout);busy=false;el("refresh").disabled=false;}
}
el("refresh").addEventListener("click",refresh);document.addEventListener("visibilitychange",()=>{if(!document.hidden)refresh();});refresh();setInterval(()=>{if(!document.hidden)refresh();},5000);
