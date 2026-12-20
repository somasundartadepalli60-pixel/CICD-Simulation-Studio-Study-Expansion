'use strict';
const $=id=>document.getElementById(id);
const defaults=[
 ['Checkout',2,0,''],['Build',5,5,'Checkout'],['Unit tests',4,8,'Build'],
 ['Security scan',3,4,'Build'],['Package',2,0,'Unit tests, Security scan'],
 ['Deploy',4,5,'Package'],['Health check',2,5,'Deploy']
];
let current=null,busy=false;
const node=(tag,text,cls)=>{const x=document.createElement(tag);if(text!==undefined)x.textContent=text;if(cls)x.className=cls;return x;};
function row(values){
 const tr=node('tr');
 values.forEach((value,i)=>{const td=node('td'),input=node('input');input.type=i===1||i===2?'number':'text';input.value=value;input.setAttribute('aria-label',['Stage name','Duration','Failure percent','Dependencies'][i]);if(i===1||i===2){input.min=i===1?1:0;input.max=i===1?60:100;input.required=true;}else{input.maxLength=i===0?40:1700;input.required=i===0;}td.append(input);tr.append(td);});
 const td=node('td'),button=node('button','Remove');button.type='button';button.onclick=()=>tr.remove();td.append(button);tr.append(td);$('stages').append(tr);
}
function reset(){ $('stages').replaceChildren();defaults.forEach(row);for(const [k,v] of Object.entries({workers:2,retries:1,seed:42,strategy:'canary',instances:6,health_failure:5}))$(k).value=v;$('approval').checked=$('rollback').checked=true;}
function preset(failure){reset();for(const tr of $('stages').rows)tr.cells[2].firstChild.value=0;$('health_failure').value=failure?100:0;}
function config(){return {workers:Number($('workers').value),retries:Number($('retries').value),seed:Number($('seed').value),strategy:$('strategy').value,instances:Number($('instances').value),health_failure:Number($('health_failure').value),rollback:$('rollback').checked,approval:$('approval').checked,stages:[...$('stages').rows].map(r=>{const v=[...r.querySelectorAll('input')].map(e=>e.value);return {name:v[0].trim(),duration:Number(v[1]),failure:Number(v[2]),depends:v[3].split(',').map(x=>x.trim()).filter(Boolean)};})};}
async function api(path,method='GET',data){const res=await fetch(path,{method,headers:data===undefined?{}:{'Content-Type':'application/json'},body:data===undefined?undefined:JSON.stringify(data)});const body=await res.json();if(!res.ok)throw Error(body.error||'Request failed');return body;}
async function action(fn){if(busy)return;busy=true;$('status').textContent='Working…';try{await fn();$('status').textContent='Complete.';}catch(e){$('status').textContent=e.message;}finally{busy=false;}}
function table(id,rows){$(id).replaceChildren(...rows.map(values=>{const tr=node('tr');values.forEach(v=>tr.append(node('td',v)));return tr;}));}
function render(r){current=r;$('metrics').replaceChildren();for(const [k,v] of Object.entries({'Pipeline':r.pipeline_passed?'Passed':'Failed','Pipeline ticks':r.pipeline_ticks,'Total ticks':r.total_ticks,'Retries':r.retry_count,'Worker utilization':r.worker_utilization+'%','Release':r.deployment.status})){const x=node('div',undefined,'metric');x.append(node('span',k),node('strong',v));$('metrics').append(x);}
 table('attempts',r.timeline.map(t=>[t.stage,t.attempt,t.start,t.end,t.status]));
 $('states').replaceChildren(...Object.entries(r.states).map(([k,v])=>node('span',k+' · '+v,'state '+v)));
 $('deployment').textContent=r.deployment.status+' · '+r.deployment.new_instances+' updated / '+r.config.instances+' total';
 $('instancesView').replaceChildren(...Array.from({length:r.config.instances},(_,i)=>node('span','Instance '+(i+1)+' · '+(i<r.deployment.new_instances?'new':'previous'),'state '+(i<r.deployment.new_instances?'passed':'skipped'))));
 table('releaseEvents',r.deployment.events.map(x=>[x.tick,x.batch,x.new_instances,x.action]));
 $('tips').replaceChildren(...r.recommendations.map(t=>node('li',t)));$('json').disabled=$('csv').disabled=false;draw(r);}
function draw(r){const canvas=$('timeline'),ctx=canvas.getContext('2d'),w=canvas.width;const names=Object.keys(r.states);canvas.height=Math.max(180,names.length*32+35);ctx.font='13px system-ui';const left=165,scale=(w-left-25)/Math.max(1,r.pipeline_ticks);names.forEach((n,i)=>{const y=i*32+22;ctx.fillStyle='#19283b';ctx.fillText(n.slice(0,24),6,y+12);ctx.strokeStyle='#dbe3ed';ctx.beginPath();ctx.moveTo(left,y+22);ctx.lineTo(w-15,y+22);ctx.stroke();for(const row of r.timeline.filter(a=>a.stage===n)){ctx.fillStyle=row.status==='passed'?'#18825b':'#d66a50';ctx.fillRect(left+row.start*scale,y,Math.max(1,(row.end-row.start)*scale),18);}});}
async function history(){const rows=await api('/api/history');$('runs').replaceChildren();if(!rows.length)$('runs').append(node('p','No saved experiments.'));for(const r of rows){const x=node('div',undefined,'history-row'),open=node('button','Open'),del=node('button','Delete');open.onclick=()=>action(async()=>render(await api('/api/history/'+r.id)));del.onclick=()=>action(async()=>{await api('/api/history/'+r.id,'DELETE');await history();});x.append(node('span','Experiment '+r.id+' · '+r.created),open,del);$('runs').append(x);}}
function download(name,text,type){const url=URL.createObjectURL(new Blob([text],{type}));const a=node('a');a.href=url;a.download=name;a.click();setTimeout(()=>URL.revokeObjectURL(url),1000);}
$('config').onsubmit=e=>{e.preventDefault();action(async()=>{render(await api('/api/run','POST',config()));await history();});};
$('add').onclick=()=>{if($('stages').rows.length<40)row(['Stage '+($('stages').rows.length+1),2,0,'']);};
$('healthy').onclick=()=>preset(false);$('failure').onclick=()=>preset(true);$('reset').onclick=reset;
$('compare').onclick=()=>{if(!$('config').reportValidity())return;action(async()=>{const rows=await api('/api/compare','POST',config());table('compareRows',rows.map(({name,result:r})=>[name,r.deployment.status,r.total_ticks,r.deployment.new_instances]));});};
$('refresh').onclick=()=>action(history);$('json').onclick=()=>download('pipeline.json',JSON.stringify(current,null,2),'application/json');
$('csv').onclick=()=>{const lines=['stage,attempt,start,end,status',...current.timeline.map(r=>[r.stage,r.attempt,r.start,r.end,r.status].join(','))];download('pipeline.csv',lines.join('\n'),'text/csv');};
reset();action(history);
