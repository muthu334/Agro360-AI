const $=id=>document.getElementById(id), crops=['Tomato','Onion','Groundnut','Maize'], titles={benchmark:'Snapdragon evidence',evidence:'Market & yield data',mix:'Mixed-crop planner',daily:'My farm today',overview:'Farm overview',plan:'AI crop planner',risk:'Cultivation alerts',maintain:'Crop analyzer',sensor:'Sensor readiness',forecast:'Market forecast',profit:'Harvest & profit',market:'Buyer marketplace'};
const esc=x=>String(x??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c])); const money=n=>'₹'+Number(n).toLocaleString('en-IN',{maximumFractionDigits:2}), kg=n=>Number(n).toLocaleString('en-IN',{maximumFractionDigits:2})+' kg'; const kv=(a,b)=>`<div class="kv"><span>${esc(a)}</span><b>${esc(b)}</b></div>`; const formdata=f=>Object.fromEntries(new FormData(f));
function go(page){document.querySelectorAll('.page').forEach(x=>x.hidden=x.id!==page);document.querySelectorAll('nav button').forEach(x=>x.classList.toggle('active',x.dataset.page===page));$('title').textContent=titles[page];$('error').hidden=true;window.scrollTo(0,0);if(page==='market'){refresh();window.previewDraft?.()}if(page==='daily'&&typeof window.refreshFarm==='function') window.refreshFarm();}
document.querySelectorAll('[data-page],[data-go]').forEach(b=>b.onclick=()=>go(b.dataset.page||b.dataset.go));document.querySelectorAll('.crops').forEach(s=>s.innerHTML=crops.map(x=>`<option>${x}</option>`).join(''));
function dateAdd(n){let d=new Date();d.setDate(d.getDate()+n);return [d.getFullYear(),String(d.getMonth()+1).padStart(2,'0'),String(d.getDate()).padStart(2,'0')].join('-')};$('listingform').elements.harvest.value=dateAdd(20);$('buyerform').elements.deadline.value=dateAdd(30);
async function api(path,d){const r=await fetch('/api/'+path,d===undefined?{}:{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(d)});const j=await r.json();if(!r.ok)throw Error(j.error||'Request failed');return j}
function error(e){$('error').textContent=e.message;$('error').hidden=false;window.scrollTo(0,0)}function bind(id,fn){$(id).onsubmit=async e=>{e.preventDefault();$('error').hidden=true;let b=e.target.querySelector('button');b.disabled=true;try{await fn(formdata(e.target))}catch(e){error(e)}finally{b.disabled=false}}}
let currentPlan=[], planInputs={};bind('planform',async d=>{const result=await api('plan',d);if(JSON.stringify(formdata($('planform')))!==JSON.stringify(d))return;planInputs=d;currentPlan=result;autoPlan(currentPlan,d);const feasible=currentPlan.findIndex(x=>x.warnings.length===0);
const summary=feasible<0
 ? '<div class="notice" role="status"><strong>No crop meets all the selected limits.</strong> '+(currentPlan.every(x=>x.warnings.includes('Exceeds budget'))?'All four crops exceed your cultivation budget for '+esc(d.area)+' acres. Try a smaller area or review the budget.':'Review the warnings for each crop before changing the inputs.')+' Results below are for comparison only.</div>'
 : '';
$('planout').innerHTML=summary+'<div class="subnote">Synthetic-trained model weights and assumed prices/yields. Not field-validated. Ranked by demo constraint compatibility, then model weight, then estimated profit.</div><div class="resultgrid">'+currentPlan.map((x,i)=>`<article class="panel"><h2>${esc(x.crop)} ${i===feasible?'<span class="pill">Top ranked</span>':''}</h2><div class="muted">Model weight ${x.weight}%</div><div class="bar"><i style="width:${x.weight}%"></i></div>${kv('Estimated yield / acre',kg(x.yieldkg))}${kv('Saleable harvest',kg(x.saleable))}${kv('Assumed farmgate price',money(x.price)+'/kg')}${kv('Cultivation cost',money(x.cost))}${kv('Approx. harvest duration',x.days+' days')}${kv('Scenario surplus before selling costs',money(x.profit))}<p class="warning">${esc(x.warnings.join(' · ')||'No demo constraints flagged')}</p><button data-transfer="${i}">Use in profit planner →</button></article>`).join('')+'</div>';document.querySelectorAll('[data-transfer]').forEach(b=>b.onclick=()=>{choosePlan(+b.dataset.transfer);go('profit')})});
bind('weatherform',async d=>{const w=await api('weather',d);for(const k of ['temp','humidity','rain','et']) $('riskform').elements[k].value=w[k];$('weatherstatus').textContent=w.source+' · '+w.date+' · values can be edited.'});bind('riskform',async d=>{let x=await api('risk',d);$('riskout').innerHTML=`<article class="panel">${scoutPanel(x.scouting)}<h2>Field scouting priorities</h2>${x.alerts.map(a=>`<p class="warning">• ${esc(a)}</p>`).join('')}<h3>Illustrative daily water balance</h3>${kv('Net water deficit',x.net_mm+' mm')}${kv('Gross irrigation estimate',x.gross_mm+' mm')}${kv('Volume for entered area',Number(x.litres).toLocaleString('en-IN')+' L')}<p>${esc(x.note)}</p></article>`});
$('csvfile').onchange=async e=>{let f=e.target.files[0];if(f){if(f.size>1500000){error(Error('CSV file too large'));return}$('forecastform').elements.csv.value=await f.text()}};
function chart(h,p){const all=[...h,...p],v=all.map(x=>x.price),min=Math.min(...v)*.9,max=Math.max(...v)*1.1,w=760,H=240,x=i=>50+i*(w-75)/(all.length-1),y=a=>H-28-(a-min)/(max-min)*(H-55),pts=(arr,offset)=>arr.map((a,i)=>`${x(i+offset)},${y(a.price)}`).join(' ');let lines=Array.from({length:5},(_,i)=>{let z=min+(max-min)*i/4;return `<line x1="50" y1="${y(z)}" x2="735" y2="${y(z)}" stroke="#dce5dc"/><text x="4" y="${y(z)+4}">${z.toFixed(1)}</text>`}).join('');return `<svg class="chart" viewBox="0 0 ${w} ${H}" role="img" aria-label="Historical price and projected price chart">${lines}<polyline fill="none" stroke="#286747" stroke-width="3" points="${pts(h,0)}"/><polyline fill="none" stroke="#bd7a28" stroke-width="3" stroke-dasharray="6 4" points="${pts([h.at(-1),...p],h.length-1)}"/><text x="50" y="235">${esc(h[0].date)}</text><text x="735" y="235" text-anchor="end">${esc(p.at(-1).date)}</text></svg>`}
bind('forecastform',async d=>{delete d.file;let x=await api('forecast',d);$('forecastout').innerHTML=`<article class="panel"><h2>Price projection</h2><div class="subnote">${esc(x.source)}</div>${chart(x.history,x.forecast)}<p>Green: history · amber dashed: model forecast</p>${kv('Last projected price',money(x.forecast.at(-1).price)+'/kg')}${kv('Model MAE (holdout)',money(x.mae)+'/kg')}${kv('Naive last-price baseline MAE',money(x.baseline_mae)+'/kg')}${kv('Holdout observations',x.test_points)}${kv('Holdout runtime',x.inference.holdout.backend)}${kv('Forecast runtime',x.inference.forecast.backend)}<p>${esc(x.method)}. ${esc(x.warning)}</p><details><summary>Daily predictions</summary>${x.forecast.map(r=>kv(r.date,money(r.price)+'/kg')).join('')}</details></article>`});
let profitRevision=0;
function sellingPreview(){
 const f=$('profitform').elements, auto=$('saleMode').value==='auto';
 const rate=$('saleRate'), total=$('saleManual');
 $('rateLabel').hidden=rate.disabled=!auto;
 $('totalLabel').hidden=total.disabled=auto;
 const active=auto?rate:total;
 $('saleHint').textContent=auto?'₹1.50/kg is an example. Enter your own combined selling rate. The estimate uses harvest after losses.':'Enter one total for the entire harvest. This amount stays fixed when yield changes.';
 active.setCustomValidity('');
 const a=f.area.valueAsNumber,y=f.yieldkg.valueAsNumber,l=f.loss.valueAsNumber,v=active.valueAsNumber;
 if(![a,y,l,v].every(Number.isFinite)||a<0.1||a>10000||y<0||y>100000||l<0||l>100||v<0){
   $('salePreview').textContent='Enter valid harvest and selling cost values.';
   return null;
 }
 const q=a*y*(1-l/100);
 const cost=auto?q*v:v;
 if(!Number.isFinite(cost)||cost>1e10){
   active.setCustomValidity('Total selling cost must be at most ₹10,000,000,000.');
   $('salePreview').textContent=active.validationMessage;
   return null;
 }
 const amount=Math.round((cost+Number.EPSILON*cost)*100)/100;
 $('salePreview').textContent='Total selling cost · '+money(amount)+(auto?'  ('+kg(q)+' × ₹'+v+'/kg)':'  (manual)');
 return amount;
}
function refreshSelling(){
 profitRevision++;
 $('profitout').textContent='';
 sellingPreview();
}
$('profitform').addEventListener('input',refreshSelling);
$('profitform').addEventListener('change',refreshSelling);
refreshSelling();
bind('profitform',async d=>{
 const revision=profitRevision;
 const amount=sellingPreview();
 if(amount===null)throw Error('Check the harvest and selling cost inputs.');
 d.selling=amount;
 let x=await api('profit',d);
 if(revision!==profitRevision)return;
$('profitout').innerHTML=`<article class="panel"><div class="muted">Scenario net profit (before unentered costs)</div><div class="big">${money(x.profit)}</div>${kv('Total harvest',kg(x.production))}${kv('Saleable harvest',kg(x.saleable))}${kv('Revenue',money(x.revenue))}${kv('Selling cost',money(d.selling))}${kv('Total expenses',money(x.expense))}${kv('Break-even sale price',x.break_even===null?'No saleable harvest':money(x.break_even)+'/kg')}${kv('20% lower price scenario',money(x.low))}${kv('20% higher price scenario',money(x.high))}<p>Scenario arithmetic, not a confidence interval or guaranteed profit.</p><button id="tolist" ${x.saleable<1?'disabled':''}>Review harvest draft →</button></article>`;prepareDraft(d,x);
$('tolist').onclick=()=>{go('market')};
});
let listingID=null;function renderMarket(m){marketData=m;$('orders').textContent=m.bookings.length;$('listings').innerHTML=m.listings.map(l=>`<div class="item"><h3>${esc(l.crop)} · ${esc(l.farmer)}</h3><div class="muted">${kg(l.qty)} remaining · ${esc(l.harvest)} · min ${money(l.price)}/kg${l.min_net==null?'':' · min net '+money(l.min_net)+'/kg'}</div>${bestLine(l.offers)}<button data-match="${l.id}" ${l.qty<1?'disabled':''}>Review matches</button></div>`).join('')||'<p>No listings yet. Publish a test harvest above.</p>';$('buyers').innerHTML=m.buyers.map(b=>`<div class="item"><b>${esc(b.name)}</b><div class="muted">${esc(b.crop)} · ${kg(b.qty)} remaining · ${money(b.price)}/kg · by ${esc(b.deadline)}</div></div>`).join('');$('bookings').innerHTML=m.bookings.map(b=>`<div class="item"><b>Reservation #${b.id} · ${kg(b.qty)}</b><div class="muted">Listing #${b.listing} / Buyer #${b.buyer} · net ${money(b.qty*(b.price-b.transport))}</div></div>`).join('')||'<p>No reservations yet.</p>';document.querySelectorAll('[data-match]').forEach(b=>b.onclick=()=>{showMatch(+b.dataset.match);$('matchpanel').scrollIntoView({block:'start'})});
 autoOffers(m);
}
api('info').then(x=>{$('rows').textContent=x.training_rows;$('modelinfo').innerHTML=kv('Crop classifier accuracy (synthetic holdout)',x.crop_demo_accuracy+'%')+kv('Yield regressor MAE (synthetic holdout)',x.yield_demo_mae+' kg/acre')+'<p>'+esc(x.data)+' Model performance on synthetic samples does not establish field accuracy.</p>'}).catch(error);
// v2 maintenance and future sensor input. All provenance is displayed explicitly.
$('maintform').elements.planted.value=dateAdd(-35);
bind('maintweather',async d=>{let w=await api('weather',d);for(let k of ['temp','humidity','rain','et']) $('maintform').elements[k].value=w[k];$('maintsource').textContent=w.source+' · '+w.date+' · editable';});
bind('maintform',async d=>{let x=await api('analyze',d);$('nutform').elements.area.value=d.area;$('maintout').innerHTML=`<article class="panel"><h2>${esc(d.crop)} · ${esc(x.stage)}</h2><p class="muted">${esc($('maintsource').textContent)}</p><div class="metrics"><article><small>Days since planting</small><strong>${x.age}</strong></article><article><small>Estimated days to maturity</small><strong>${x.days_left}</strong></article><article><small>Daily water scenario (L)</small><strong>${Number(x.litres).toLocaleString('en-IN')}</strong></article></div>${kv('Planned maturity',x.harvest)}${kv('Crop coefficient (FAO indicative)',x.kc)}${kv('Crop ET',x.etc+' mm/day')}${kv('Net deficit scenario',x.net+' mm')}${kv('Gross water depth scenario',x.gross+' mm')}<h3>What to check today</h3>${x.alerts.map(a=>`<p>• ${esc(a)}</p>`).join('')}<div class="subnote">${esc(x.note)}</div></article>`;});
$('nutfields').innerHTML=[['n','Nitrogen (N)','Urea / N-only',46],['p','Phosphate (P₂O₅)','SSP / P-only',16],['k','Potash (K₂O)','MOP / K-only',60]].map(([k,n,p,g])=>`<h3>${n}</h3><div class="fields"><label>Approved seasonal target<input name="${k}" type="number" min="0" step="any" required></label><label>Nutrient already applied (kg, whole plot)<input name="${k}done" type="number" min="0" step="any" value="0" required></label><label>${p} label grade (%)<input name="${k}pct" type="number" min=".1" max="100" step="any" value="${g}" required></label></div>`).join('');
$('nutdemo').onclick=()=>{let f=$('nutform').elements;f.source.value='DEMO ASSUMPTIONS — not a field recommendation';f.unit.value='ha';for(let [k,v] of [['n',100],['p',50],['k',50]]){f[k].value=v;f[k+'done'].value=0;}f.confirmed.checked=true;};
bind('nutform',async d=>{let x=await api('nutrients',d);$('nutout').innerHTML=`<article class="panel"><h2>Remaining nutrient budget</h2><div class="subnote">Source: ${esc(x.source)}</div><div class="resultgrid">${x.rows.map(r=>`<article class="panel"><h3>${esc(r.nutrient)}</h3>${kv('Seasonal target',kg(r.target))}${kv('Already applied',kg(r.applied))}${kv('Remaining nutrient',kg(r.remaining))}${kv('Equivalent '+r.product,kg(r.product_kg))}${r.over>0?`<p class="warning">Entered amount exceeds target by ${kg(r.over)}.</p>`:''}</article>`).join('')}</div><p>${esc(x.note)}</p></article>`;});
$('sensordemo').onclick=()=>{let f=$('sensorform').elements;f.mode.value='simulated';let timestamp=new Date().toISOString();f.json.value=JSON.stringify([{zone:'North',vwc:16,temp:30,humidity:72,timestamp},{zone:'Centre',vwc:26,temp:29,humidity:75,timestamp},{zone:'South',vwc:39,temp:28,humidity:85,timestamp}],null,2);};$('sensordemo').click();
bind('sensorform',async d=>{let x=await api('sensor',{mode:d.mode,low:d.low,high:d.high,zones:JSON.parse(d.json)});$('sensorout').innerHTML=`<article class="panel"><h2>Zone inspection priorities</h2><div class="subnote">Source: ${esc(x.mode)}</div><div class="resultgrid">${x.zones.map(z=>`<article class="panel"><h3>${esc(z.zone)}</h3>${kv('Volumetric moisture',z.vwc+'%')}${kv('Temperature',z.temp+' °C')}${kv('Humidity',z.humidity+'%')}<p>${esc(z.status)}</p><small>${esc(z.timestamp)}</small></article>`).join('')}</div><p>${esc(x.note)}</p></article>`;});
$('maintform').elements.crop.onchange=()=>{$('maintform').elements.duration.value=({Tomato:100,Onion:120,Groundnut:115,Maize:105})[$('maintform').elements.crop.value];};
for(const k of ['temp','humidity','rain','et']) $('maintform').elements[k].addEventListener('input',()=>{$('maintsource').textContent='Manually edited values · verify source';});

function scoutPanel(s) {
  if (!s) return '';
  const checks = s.checks;
  const flagged = checks.filter(day => day.watch);
  const title = checks.length ? flagged.length + ' of ' + checks.length + ' weather checks flagged' : 'No forecast available';
  const rows = checks.map(day => `<tr><td>${esc(day.date)}</td><td>${day.humidity}%</td><td>${day.rain} mm</td><td>${day.watch ? '<strong>Inspect</strong>' : 'Routine'}</td></tr>`).join('');
  return `<section class="watch" aria-label="Crop disease watch">
    <div class="eyebrow">DISEASE WATCH · ${esc(s.crop)}</div>
    <h3>${esc(s.disease)}</h3>
    <p><strong>${esc(s.action)}</strong> ${esc(s.signs)}</p>
    ${rows ? `<details open><summary>${title}</summary><div style="overflow-x:auto"><table><thead><tr><th>Day</th><th>Peak RH</th><th>Rain</th><th>Scouting</th></tr></thead><tbody>${rows}</tbody></table></div></details>` : ''}
    <p class="subnote">Demo rule for all crops: rain above 0 mm and peak relative humidity of at least 80%. Weather alone cannot confirm or rule out disease. Seek local advice if symptoms appear.</p>
    <a href="${esc(s.url)}" target="_blank" rel="noopener noreferrer">View field identification guide ↗</a>
  </section>`;
}
