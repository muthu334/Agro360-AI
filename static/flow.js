// Local automation. Drafts stay in the current tab. Only explicit submissions write to SQLite.
let marketData=null, profileKey='', activeFarm=null, latestDay=null;
let previewVersion=0, refreshVersion=0, pendingPreview;
const edited=new Set();
const watched=['planform','mixform','maintform','riskform','profitform','listingform','nutform','weatherform','maintweather'];
for(const key of watched){
 $(key).addEventListener('input',()=>{
  edited.add(key);
  if(key==='listingform'){notice('draftSource','Edited draft · check quantity, date and both price limits before publishing.');previewDraft()}
  if(key==='profitform')notice('profitSource','Edited inputs · calculate economics again to update the draft.');
  if(key==='planform')$('planout').textContent='';
  if(key==='mixform')$('mixout').textContent='';
 });
}
function notice(id,msg,action,callback){
 const box=$(id);box.hidden=false;box.textContent=msg;
 if(action){
  const btn=document.createElement('button');btn.type='button';btn.textContent=action;btn.onclick=callback;
  box.append(' ',btn);
 }
}
function assignInputs(key,values){
 const form=$(key);
 for(const [name,value] of Object.entries(values)){
  const field=form.elements.namedItem(name);
  if(field&&value!=null)field.value=value;
 }
}
function syncFarm(day){
 const p=day.profile;
 if(!p)return;
 const key=JSON.stringify(p);
 if(key!==profileKey){
  profileKey=key;activeFarm=p;
  for(const [form,id] of [['planform','planout'],['mixform','mixout'],['maintform','maintout'],['riskform','riskout'],['nutform','nutout']]){
   if(!edited.has(form))$(id).textContent='';
  }
  if(edited.has('listingform'))notice('draftSource','Profile changed. Check your existing draft before publishing.');
  const apply=(form,values)=>{if(!edited.has(form))assignInputs(form,values)};
  for(const form of ['weatherform','maintweather'])apply(form,{lat:p.lat,lon:p.lon});
  apply('maintform',{crop:p.crop,area:p.area,planted:p.planted,duration:p.duration,eff:p.eff,stage:'auto'});
  apply('riskform',{crop:p.crop,area:p.area,eff:p.eff});
  apply('nutform',{area:p.area});
  for(const [form,source] of [['planform','planSource'],['mixform','mixSource']]){
   apply(form,{area:p.area});
   notice(source,edited.has(form)?'Keeping your edited scenario.':'Saved farm · '+p.area+' acres. Review the remaining seasonal assumptions.');
  }
  if(!edited.has('listingform')){
   assignInputs('listingform',{farmer:p.name,crop:p.crop,harvest:plannedDate(p.crop),qty:'',price:'',min_net:''});
   notice('draftSource','Saved farm · calculate harvest economics for an automatic draft, or enter your own values.');
   previewDraft();
  }
  const defaults={Tomato:[9000,25,75000,1.5],Onion:[6500,28,55000,1.5],Groundnut:[1050,65,23000,1],Maize:[2200,24,24000,1]};
  const [yieldkg,price,cost,rate]=defaults[p.crop];
  loadProfit({crop:p.crop,area:p.area,yieldkg,price,cost,loss:5},rate,'Saved crop and area · yield, loss, costs and price are demo assumptions.');
 }
 if(day.date){
  latestDay=day;
  const w=day.days.find(r=>r.date===day.date);
  for(const [form,source] of [['maintform','maintsource'],['riskform','weatherstatus']]){
   if(edited.has(form))continue;
   const weather=w?{temp:w.temp,humidity:w.humidity,rain:w.rain,et:w.et}:{temp:'',humidity:'',rain:'',et:''};
   assignInputs(form,weather);
   $(form==='maintform'?'maintout':'riskout').textContent='';
   $(source).textContent=w?day.source+' · '+day.date:'Forecast unavailable. Enter weather values before calculating.';
  }
  dailyAlerts();
 }
}
function plannedDate(crop){
 if(!activeFarm||activeFarm.crop!==crop)return '';
 const d=new Date(activeFarm.planted+'T00:00:00Z');
 d.setUTCDate(d.getUTCDate()+Number(activeFarm.duration));
 const iso=d.toISOString().slice(0,10);
 return iso>=dateAdd(0)?iso:'';
}
function loadProfit(values,rate,source,force=false){
 if(!force&&edited.has('profitform')){
  notice('profitSource','Your edits were kept. '+source,'Replace with this scenario',()=>loadProfit(values,rate,source,true));return;
 }
 edited.delete('profitform');assignInputs('profitform',values);
 $('saleMode').value='auto';$('saleRate').value=rate;refreshSelling();
 notice('profitSource',source+' Review before calculating.');
}
function autoPlan(rows,d){
 const best=rows.find(r=>!r.warnings.length);
 if(!best){notice('profitSource','No eligible crop in the last comparison. Existing harvest inputs are unchanged.');return}
 choosePlan(rows.indexOf(best),false);
}
function choosePlan(i,force=true){
 const r=currentPlan[i];
 loadProfit({area:planInputs.area,crop:r.crop,yieldkg:r.yieldkg,cost:Math.round(r.cost/planInputs.area),price:r.price,loss:planInputs.loss},
 ['Tomato','Onion'].includes(r.crop)?1.5:1,'Crop planner · '+r.crop+' · synthetic model estimate. '+r.warnings.join(' · '),force);
}
function transferMix(d,x){
 const rows=x.crops.filter(r=>r.acres>0).sort((a,b)=>b.acres-a.acres);
 const use=(r,force)=>{
  const item=d.crops.find(c=>c.crop===r.crop);
  loadProfit({area:r.acres,crop:r.crop,yieldkg:item.yieldkg,price:item.price,cost:item.cost,loss:d.loss},item.selling,
    'Mixed plan · '+r.crop+' only ('+r.acres+' acres).',force);
 };
 if(!rows.length){notice('profitSource','No area allocated. Existing harvest inputs are unchanged.');return}
 use(rows[0],false);
 const bar=document.createElement('div');bar.className='flowbox';
 bar.textContent='Harvest estimates are per crop. The largest allocation is suggested first. ';
 for(const r of rows){
  const b=document.createElement('button');b.type='button';b.textContent='Review '+r.crop+' →';
  b.onclick=()=>{use(r,true);go('profit')};bar.append(b);
 }
 $('mixout').append(bar);
}
function prepareDraft(d,x,force=false){
 if(edited.has('listingform')&&!force){
  notice('draftSource','Your edited draft is unchanged. New estimate · '+d.crop+' · '+kg(x.saleable),'Replace draft',()=>prepareDraft(d,x,true));return;
 }
 edited.delete('listingform');
 const harvest=plannedDate(d.crop);
 assignInputs('listingform',{farmer:activeFarm?.name||'Demo farmer',crop:d.crop,qty:x.saleable,price:d.price,harvest,min_net:''});
 notice('draftSource','Unpublished estimate · '+(harvest?'Check the profile maturity date.':'Enter the harvest date.')+' Confirm actual stock and your minimum price. Net limit is optional.');
 previewDraft();
}
function bestLine(offers){
 const b=offers[0];
 return b?'<div class="flowbox"><strong>Best net offer · '+esc(b.name)+'</strong><br>'+money(b.net_per_kg)+'/kg after transport · '+kg(b.matched_qty)+' · '+money(b.net)+' proceeds</div>':
 '<div class="flowbox">No eligible offer. Check crop, stock, buyer deadlines and price limits.</div>';
}
function previewDraft(){
 const version=++previewVersion;
 clearTimeout(pendingPreview);
 const d=formdata($('listingform'));
 if(!d.harvest||!d.qty||!d.price){$('draftBest').textContent='Enter quantity, date and price to preview available buyers.';return}
 $('draftBest').textContent='Checking local offers…';
 pendingPreview=setTimeout(async()=>{
  try{
   const offers=await api('preview',d);
   if(version===previewVersion)$('draftBest').innerHTML='Draft preview · simulated buyers'+bestLine(offers);
  }catch(e){if(version===previewVersion)$('draftBest').textContent=e.message}
 },200);
}
function dailyAlerts(){
 if(!activeFarm)return;
 const p=activeFarm,lines=[],day=latestDay;
 if(day&&JSON.stringify(day.profile)===profileKey){
  if(day.warning)lines.push(day.warning);
  if(day.days_left<=7)lines.push(day.days_left+' days to estimated maturity. Check the crop before listing.');
  const w=day.days.find(r=>r.date===day.date);
  if(w)lines.push(...w.alerts.slice(0,3));
  else lines.push('No forecast for today. Check conditions manually.');
  if(!day.nutrients)lines.push('No nutrient plan saved. Add reviewed seasonal targets if available.');
 }
 const own=(marketData?.listings||[]).filter(l=>l.farmer===p.name&&l.qty>=1&&l.crop===p.crop);
 const matched=own.filter(l=>l.offers.length);
 if(own.length)lines.push(matched.length+' of '+own.length+' open '+p.crop+' listings have eligible demo buyers.');
 const best=matched.map(l=>l.offers[0]).sort((a,b)=>b.net_per_kg-a.net_per_kg)[0];
 if(best)lines.push('Best after transport · '+best.name+' · '+money(best.net_per_kg)+'/kg.');
 if(!lines.length){$('attention').hidden=true;return}
 $('attention').hidden=false;
 $('attention').innerHTML='<strong>Today’s checks · '+esc(day?.date||dateAdd(0))+'</strong><ul>'+lines.map(s=>'<li>'+esc(s)+'</li>').join('')+'</ul>';
}
async function refresh(){
 const request=++refreshVersion;
 try{const m=await api('market');if(request===refreshVersion)renderMarket(m)}
 catch(e){if(request===refreshVersion)error(e)}
}
function autoOffers(m){
 ++refreshVersion;
 const row=m.listings.find(l=>l.id===(m.created_listing||listingID))||m.listings.find(l=>l.offers.length)||m.listings[0];
 if(row)showMatch(row.id);else $('matchpanel').hidden=true;
 dailyAlerts();previewDraft();
}
function showMatch(id){
 const l=marketData.listings.find(r=>r.id===id);
 if(!l)return;
 listingID=id;
 $('matchpanel').hidden=false;
 $('matches').innerHTML='<strong>Listing #'+id+' · '+esc(l.crop)+' · '+esc(l.harvest)+' · '+kg(l.qty)+' remaining</strong>'+
 (l.offers.map((b,i)=>`<div class="item"><h3>${esc(b.name)} ${i===0?'<span class="pill">Best net price</span>':''}</h3>${kv('Available quantity',kg(b.matched_qty))}${kv('Offer',money(b.price)+'/kg')}${kv('Transport',money(b.transport)+'/kg')}${kv('Net per kg',money(b.net_per_kg))}${kv('Net for available quantity',money(b.net))}<label>Reserve quantity (kg)<input id="q${b.id}" type="number" step="any" required min="1" max="${b.matched_qty}" value="${b.matched_qty}"></label><button class="primary" data-book="${b.id}">Reserve demo quantity</button></div>`).join('')||'<p>No eligible demo buyers for this listing.</p>');
 $('matches').querySelectorAll('[data-book]').forEach(button=>button.onclick=async()=>{
  const buyer=+button.dataset.book,input=$('q'+buyer);
  if(!input.reportValidity())return;
  button.disabled=true;
  try{renderMarket(await api('book',{listing:id,buyer,qty:input.value}))}
  catch(e){error(e);button.disabled=false}
 });
}
bind('listingform',async d=>{
 const m=await api('listing',d);
 assignInputs('listingform',{qty:''});edited.delete('listingform');
 notice('draftSource','Published demo listing #'+m.created_listing+'. See offers below.');
 renderMarket(m);
});
bind('buyerform',async d=>renderMarket(await api('buyer',d)));
// Check for changes from another local tab. Avoid replacing a quantity being edited.

setInterval(async()=>{
 if(document.hidden||($('daily').hidden&&$('market').hidden)||$('matches').contains(document.activeElement))return;
 const version=refreshVersion;
 try{
  const state=await api('market');
  if(version!==refreshVersion||$('matches').contains(document.activeElement))return;
  if(JSON.stringify(state)!==JSON.stringify(marketData))renderMarket(state);
 }catch(e){notice('draftBest','Local buyer refresh failed. Reopen the marketplace to retry.')}
},60000);
refresh();
