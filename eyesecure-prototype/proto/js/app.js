const $=id=>document.getElementById(id);
const esc=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const safe=u=>/^(https?:\/\/|\/)/.test(u||'')?u:'';
try{const th=localStorage.getItem('theme');if(th)document.documentElement.dataset.theme=th}catch{}
document.addEventListener('keydown',e=>{if((e.key=='Enter'||e.key==' ')&&e.target.matches('.cam[data-a]')){e.preventDefault();e.target.click()}});
const API=window.EYESECURE_API||'/api'; // set window.EYESECURE_API before this script to point at the backend
// No credentials, users, roles or data live in the browser. The backend decides all of it; these guards are UX only.
async function api(p,o={}){let r;try{r=await fetch(API+p,{credentials:'include',headers:{'Content-Type':'application/json'},...o})}catch{throw{k:'net'}}
 if(r.status==401)throw{k:'auth'};if(!r.ok)throw{k:'srv',s:r.status};return r.status==204?null:r.json()}
const T={dash:'Overview',search:'Search Footage',recon:'Incidents',alerts:'Alerts',cams:'Cameras',users:'Users',set:'Manage Profile'};
const ACC={admin:['dash','cams','users','alerts','set'],operator:['dash','search','recon','alerts','set']};
const NEED={dash:['cameras','alerts'],cams:['cameras','rules'],users:['users'],alerts:['alerts'],recon:['incidents'],search:['cameras'],set:[]};
let me=null,cur='dash',busy=0;const D={};
const errText=e=>e.k=='net'?'Service unavailable.':e.k=='auth'?'Session expired. Sign in again.':e.s==409?'That record already exists.':e.s==403?'Not permitted.':'Request failed.';
async function load(k){D[k]={s:'loading',items:[]};draw();try{const d=await api('/'+k);D[k]={s:'ok',items:d.items||d}}catch(e){if(e.k=='auth')return logout();D[k]={s:'error',key:k,m:errText(e),items:[]}}draw()}
function st(k,empty,f){const r=D[k];if(!r||r.s=='loading')return'<p class="mu">Loading…</p>';if(r.s=='error')return`<div class="err">${r.m} <button class="b" data-a="retry" data-id="${k}">Retry</button></div>`;return r.items.length?f(r.items):`<p class="mu">${empty}</p>`}
const ok=k=>D[k]&&D[k].s=='ok'?D[k].items:null;
function nav(){$('nav').innerHTML='<div class="logo">Eye<span>Secure</span></div>'+(me?`<div class="mu" style="padding:0 10px 8px"><b style="color:var(--tx)">${esc(me.name)}</b><br>${me.role=='admin'?'Admin':'Security Operator'}</div>`+ACC[me.role].map(v=>`<button data-a="go" data-id="${v}" class="${v==cur?'on':''}">${T[v]}</button>`).join('')+'<button data-a="out">Sign Out</button>':'')}
function go(v){if(!me)return;if(!ACC[me.role].includes(v))v='dash';cur=v;$('pgTitle').textContent=T[v];history.replaceState(null,'','#'+v);document.querySelectorAll('.view').forEach(e=>e.classList.toggle('on',e.id=='v-'+v));nav();NEED[v].forEach(load);if(v=='set')drawMe();draw();window.scrollTo(0,0)}
const fmt=s=>{const d=new Date(s);return isNaN(d)?esc(s):esc(d.toLocaleDateString()+" "+d.toLocaleTimeString())};
const camTile=c=>`<div class="cam" data-a="full" tabindex="0" role="button" aria-label="Expand ${esc(c.name)} to full screen" style="padding:8px"><div><span class="dot ${c.connection=='online'?'':'off'}"></span> ${esc(c.name)}</div><div>${esc(c.location)}</div><div>Connection: ${esc(c.connection)} · Analysis: ${esc(c.analysis||'unknown')}</div>${c.connection=='online'&&c.streamUrl&&safe(c.streamUrl)?`<video src="${safe(c.streamUrl)}" autoplay muted playsinline style="width:100%"></video>`:''}</div>`;
const alRow=a=>`<div class="card al ${a.read?'ok':''}"><b>${esc(a.description)}</b><div class="mu">${esc(a.id)} · ${esc(a.camera)} · ${esc(a.time)}${a.severity?' · '+esc(a.severity):''}</div><div class="mu">Alert device: ${esc(a.deviceOutcome||'no outcome reported')} · ${a.read?'Read':'Unread'}</div>${me.role=='operator'&&a.incidentId?`<button class="b" data-a="inc" data-id="${esc(a.incidentId)}">View Incident</button>`:''}</div>`;
function draw(){if(!me)return;const A=ok('alerts');$('bellN').textContent=A?A.filter(a=>!a.read).length:'';
 if(cur=='dash'){const c=ok('cameras');$('stats').innerHTML=[['Cameras online',c?c.filter(x=>x.connection=='online').length+'/'+c.length:'—'],['Unread alerts',A?A.filter(a=>!a.read).length:'—']].map(s=>`<div class="card" style="margin:0"><b>${s[1]}</b><span class="mu">${s[0]}</span></div>`).join('');
  $('live').innerHTML=st('cameras','No cameras configured.',i=>`<p class="mu" style="grid-column:1/-1">Showing 1–${Math.min(9,i.length)} of ${i.length} cameras</p>`+i.slice(0,9).map(camTile).join(''));
  $('dashAl').innerHTML=st('alerts','No alerts.',i=>i.slice(0,4).map(a=>`<div class="ev"><div class="sp"><b>${esc(a.description)}</b><div class="mu">${esc(a.time)}</div></div></div>`).join(''))}
 if(cur=='alerts')$('alerts').innerHTML=st('alerts','No alerts.',i=>i.map(alRow).join(''));
 if(cur=='recon'&&!D.det)$('incList').innerHTML=st('incidents','No incidents.',i=>i.map(x=>`<div class="ev"><span class="t">${fmt(x.time)}</span><div class="sp"><b>${esc(x.description)}</b><div class="mu">${esc(x.camera)}</div></div><button class="b" data-a="inc" data-id="${esc(x.id)}">View Details</button></div>`).join(''));
 if(cur=='cams'){$('camList').innerHTML=st('cameras','No cameras configured.',i=>i.map(c=>`<div class="card row"><span class="dot ${c.connection=='online'?'':'off'}"></span><div class="sp"><b>${esc(c.name)}</b><div class="mu">${esc(c.id)} · ${esc(c.location)} · ${esc(c.connection)}</div></div><button class="b d" data-a="delCam" data-id="${esc(c.id)}">Remove</button></div>`).join(''));
  $('rCam').innerHTML=(ok('cameras')||[]).map(c=>`<option value="${esc(c.id)}">${esc(c.name)}</option>`).join('');
  $('rules').innerHTML=st('rules','No rules configured.',i=>i.map(r=>`<div class="card row"><div class="sp"><b>${esc(r.name)}</b><div class="mu">${esc(r.condition)} · ${esc(r.camera)} · ${r.enabled?'Enabled':'Disabled'}</div></div><button class="b d" data-a="delRule" data-id="${esc(r.id)}">Remove</button></div>`).join(''))}
 if(cur=='users')$('uList').innerHTML=st('users','No users.',i=>'<table class="tb"><tr><th>Name</th><th>Email</th><th>Role</th><th>Status</th><th></th></tr>'+i.map(u=>`<tr><td>${esc(u.name)}</td><td>${esc(u.email)}</td><td>${esc(u.role)}</td><td>${esc(u.status)}</td><td><button class="b d" data-a="delUser" data-id="${esc(u.id)}">Remove</button></td></tr>`).join('')+'</table>');
 if(cur=='search'){const v=$('sCam').value;$('sCam').innerHTML='<option value="">Global Search (all authorized cameras)</option>'+(ok('cameras')||[]).map(c=>`<option value="${esc(c.id)}">Camera: ${esc(c.name)}</option>`).join('');$('sCam').value=v}}
function drawMe(){$('pp').innerHTML=`<div class="row"><input type="text" id="pN" value="${esc(me.name)}" aria-label="Full name"><input type="email" id="pE" value="${esc(me.email)}" aria-label="Email"><span class="tag">${me.role=='admin'?'Admin':'Security Operator'}</span>${me.role=='admin'?'<button class="b p" data-a="saveMe">Save Changes</button>':''}</div><div class="err" id="pMsg" role="alert"></div>`;if(me.role!='admin'){$('pN').disabled=$('pE').disabled=true}}
async function mut(p,o,k,el){if(busy)return;busy=1;try{await api(p,o);if(k)load(k);if(el)$(el).textContent='';return 1}catch(e){if(e.k=='auth')return logout();if(el)$(el).textContent=errText(e)}finally{busy=0}}
const em=s=>/^\S+@\S+\.\S+$/.test(s);
document.addEventListener('click',async e=>{const b=e.target.closest('[data-a]');if(!b)return;const a=b.dataset.a,id=b.dataset.id,j=x=>({method:'POST',body:JSON.stringify(x)});
 if(a=='go')go(id);else if(a=='full'){const t=b.closest('.cam')||b;document.fullscreenElement?document.exitFullscreen():(t.requestFullscreen||t.webkitRequestFullscreen).call(t)}else if(a=='theme'){const d=document.documentElement,dark=d.dataset.theme=='dark'||(!d.dataset.theme&&matchMedia('(prefers-color-scheme:dark)').matches),n=dark?'light':'dark';d.dataset.theme=n;try{localStorage.setItem('theme',n)}catch{}}else if(a=='retry')load(id);else if(a=='out')logout(1);
 else if(a=='delCam'){if(confirm('Remove this camera? Past incidents keep their recorded camera details.'))mut('/cameras/'+encodeURIComponent(id),{method:'DELETE'},'cameras','cErr')}
 else if(a=='delRule'){if(confirm('Remove this rule?'))mut('/rules/'+encodeURIComponent(id),{method:'DELETE'},'rules','rErr')}
 else if(a=='delUser'){if(confirm('Remove this user? They will lose access.'))mut('/users/'+encodeURIComponent(id),{method:'DELETE'},'users','uErr')}
 else if(a=='addCam'){const n=$('cName').value.trim(),l=$('cLoc').value.trim(),u=$('cUrl').value.trim();if(!n||!l||!u){$('cErr').textContent='Name, location and stream address are required.';return}
  if(await mut('/cameras',j({name:n,location:l,streamAddress:u}),'cameras','cErr'))$('cName').value=$('cLoc').value=$('cUrl').value=''}
 else if(a=='addRule'){const n=$('rName').value.trim();if(!n||!$('rCam').value){$('rErr').textContent='Rule name and a camera are required.';return}
  if(await mut('/rules',j({name:n,cameraId:$('rCam').value,condition:$('rCond').value,durationSeconds:+$('rSec').value}),'rules','rErr'))$('rName').value=''}
 else if(a=='addUser'){const n=$('uN').value.trim(),m=$('uE').value.trim();if(!n||!em(m)){$('uErr').textContent='Enter a name and a valid email.';return}
  if(await mut('/users',j({name:n,email:m,role:$('uR').value}),'users','uErr'))$('uN').value=$('uE').value=''}
 else if(a=='saveMe'){const n=$('pN').value.trim(),m=$('pE').value.trim();if(!n||!em(m)){$('pMsg').textContent='Name and a valid email are required.';return}
  try{me={...me,...await api('/me',{method:'PUT',body:JSON.stringify({name:n,email:m})})};nav();$('pMsg').textContent='';$('pMsg').style.color='var(--gn)';$('pMsg').textContent='Saved.'}catch(x){$('pMsg').style.color='';$('pMsg').textContent=errText(x)}}
 else if(a=='inc'){go('recon');D.det=1;$('incList').style.display='none';const d=$('incDet');d.style.display='';d.innerHTML='<p class="mu">Loading…</p>';
  try{const i=await api('/incidents/'+encodeURIComponent(id));d.innerHTML=`<button class="b" data-a="back">Back</button><h3>${esc(i.description)}</h3><p class="mu">${esc(i.id)} · ${esc(i.camera)}, ${esc(i.location)} · ${fmt(i.time)} · Rule: ${esc(i.rule||'n/a')}</p>${safe(i.recordingUrl)?`<video id="rv" controls src="${safe(i.recordingUrl)}" style="width:100%"></video>`:'<p class="mu">Recording unavailable.</p>'}<p>Alert device: ${esc(i.deviceOutcome||'no outcome reported')}</p><b>Timeline</b>${(i.timeline||[]).map(t=>`<div class="ev"><button class="b" data-a="seek" data-id="${+t.offsetSeconds||0}">▶ Play</button><span class="t" style="width:auto">${fmt(t.timestamp||t.time)}</span><div class="sp">${esc(t.label)}</div></div>`).join('')||'<p class="mu">No timeline events.</p>'}`}
  catch(x){d.innerHTML=`<div class="err">${errText(x)}</div><button class="b" data-a="back">Back</button>`}}
 else if(a=='back'){D.det=0;$('incDet').style.display='none';$('incList').style.display='';draw()}
 else if(a=='seek'){const v=$('rv');if(v){v.currentTime=+id;v.play()}}});
$('sForm').onsubmit=async e=>{e.preventDefault();if(busy)return;const q=$('q').value.trim(),f=$('sFrom').value,t=$('sTo').value,er=$('sErr');er.textContent='';
 if(!q){er.textContent='Enter a query.';return}if(!f||!t||new Date(f)>=new Date(t)){er.textContent='Choose a valid time range (start before end).';return}
 const cam=$('sCam').value,scope=cam?'camera':'global';busy=1;$('sGo').disabled=true;$('res').innerHTML='<span class="mu">Searching…</span>';
 try{const r=await api('/search',{method:'POST',body:JSON.stringify({query:q,scope,cameraId:cam||undefined,from:f,to:t})});
  $('res').innerHTML=`<p class="mu">Scope: ${cam?esc($('sCam').selectedOptions[0].text):'all authorized cameras'} · ${esc(f)} to ${esc(t)}</p>`+(r.clarification?`<p>${esc(r.clarification)}</p>`:r.results.length?r.results.map(x=>`<div class="ev"><span class="t">${esc(x.timestamp)}</span><div class="sp">${esc(x.description)}<div class="mu">${esc(x.camera)}</div></div>${safe(x.recordingUrl)?`<a href="${safe(x.recordingUrl)}">Recording</a>`:'<span class="mu">Recording unavailable</span>'}${x.incidentId&&me.role=='operator'?`<button class="b" data-a="inc" data-id="${esc(x.incidentId)}">View Incident</button>`:''}</div>`).join(''):'<p class="mu">No results.</p>')}
 catch(x){if(x.k=='auth')return logout();$('res').innerHTML=`<div class="err">${errText(x)}</div>`}finally{busy=0;$('sGo').disabled=false}};
$('aForm').onsubmit=async e=>{e.preventDefault();if(busy)return;const m=$('aEmail').value.trim(),p=$('aPw').value,er=$('aErr');er.textContent='';
 if(!em(m)||!p){er.textContent='Enter a valid email and your password.';return}busy=1;$('aGo').disabled=true;
 try{await api('/auth/sign-in',{method:'POST',body:JSON.stringify({email:m,password:p})});$('aPw').value='';await boot()}
 catch(x){er.textContent=x.k=='net'?'Cannot reach the authentication service.':x.k=='auth'?'Incorrect email or password.':'Sign-in failed. Try again.'}finally{busy=0;$('aGo').disabled=false}};
async function boot(){try{me=await api('/auth/session')}catch(x){me=null;if(x.k=='net')$('aErr').textContent='Authentication service unreachable.';return}
 $('auth').style.display='none';$('app').style.display='flex';$('av').textContent=me.name.split(' ').map(x=>x[0]).join('').slice(0,2).toUpperCase();load('alerts');go(location.hash.slice(1)||'dash')}
async function logout(manual){try{if(manual)await api('/auth/sign-out',{method:'POST'})}catch{}me=null;for(const k in D)delete D[k];$('app').style.display='none';$('auth').style.display='flex';if(!manual)$('aErr').textContent='Session expired. Sign in again.'}
window.addEventListener('hashchange',()=>go(location.hash.slice(1)||'dash'));
boot();
