from pathlib import Path
import hashlib

ROOT=Path(".")
targets=[ROOT/"app/src/main/assets/www/patches.js",ROOT/"WEB_VERSION/patches.js",ROOT/"patches.js"]
if any(not p.is_file() for p in targets):
    raise SystemExit("FIX524: runtime patches.js missing")

PATCH=r"""
/* FIX524: bind driver work amount, edit action, daily total and Jalali date to the actual active UI. */
(function fix524ActualDriverWorkRuntime(){
 if(window.__FIX524__)return;window.__FIX524__=true;
 const fa=v=>String(v??'').replace(/[0-9]/g,d=>'۰۱۲۳۴۵۶۷۸۹'[Number(d)]);
 const en=v=>String(v??'').replace(/[۰-۹]/g,d=>'۰۱۲۳۴۵۶۷۸۹'.indexOf(d)).replace(/[٠-٩]/g,d=>'٠١٢٣٤٥٦٧٨٩'.indexOf(d));
 const clean=v=>String(v??'').replace(/[ي]/g,'ی').replace(/[ك]/g,'ک').replace(/[\u200c\u200f\u200e]/g,' ').replace(/\s+/g,' ').trim();
 const num=v=>{const n=Number(en(v).replace(/[٬,،\s]/g,'').replace(/[^0-9.-]/g,''));return Number.isFinite(n)?n:0};
 const rateKeys=['مبلغ توافقی هر ساعت (تومان)','مبلغ توافقی ساعت کار','مبلغ توافقی هر ساعت کار','مبلغ توافقی ساعتی','مبلغ توافقی ساعتی (تومان)','مبلغ توافقی ساعت','مبلغ توافقی','مبلغ توافق','مبلغ قرارداد'];
 const unitKeys=['نوع توافق (ساعتی / تناژ / سرویس)','نوع توافق','نوع توافق مالی'];
 const fullName=c=>clean(c?.['نام و نام خانوادگی راننده']||c?.['نام کامل راننده']||c?.['نام و نام خانوادگی']||[c?.['نام راننده']||c?.['نام'],c?.['نام خانوادگی راننده']||c?.['نام خانوادگی']||c?.['نام راننده خانوادگی']].filter(Boolean).join(' '));
 const machineList=()=>{try{if(Array.isArray(window.machineTypes))return window.machineTypes;if(typeof machineTypes!=='undefined'&&Array.isArray(machineTypes))return machineTypes}catch(e){}return []};
 function findContract(name,mine,type){
  const wanted=clean(name),wantedMine=clean(mine),types=type?[type]:machineList(),found=[];
  if(!wanted)return null;
  for(const t of types){
   let rows=[];try{rows=JSON.parse(localStorage.getItem('records:'+t)||'[]')}catch(e){}
   for(const c of rows){
    if(clean(fullName(c))!==wanted)continue;
    if(wantedMine&&clean(c['معدن'])&&clean(c['معدن'])!==wantedMine)continue;
    const raw=rateKeys.map(k=>c[k]).find(v=>v!=null&&clean(v)!=='');
    const unit=clean(unitKeys.map(k=>c[k]).find(v=>v!=null&&clean(v)!=='')||((t==='بیل مکانیکی اجاره‌ای')?'ساعتی':''));
    const rate=num(raw);
    if(rate>0)found.push({rate,unit,record:c,type:t});
   }
  }
  return found.find(x=>x.unit.includes('ساعتی'))||found[0]||null;
 }
 function minutes(r){
  if(typeof window.driverWorkMinutes==='function'){const n=Number(window.driverWorkMinutes(r));if(n>0)return n}
  const a=String(r?.['شروع']||'').match(/^(\d{1,2}):(\d{2})/),b=String(r?.['پایان']||'').match(/^(\d{1,2}):(\d{2})/);
  if(!a||!b)return num(r?.['کارکرد خالص (دقیقه)']);
  let span=(+b[1]*60 + +b[2])-(+a[1]*60 + +a[2]);if(span<0)span+=1440;
  const deduction=(r?.['کسر صبحانه اعمال شود']==='بله'?num(r?.['صبحانه']):0)+(r?.['کسر ناهار اعمال شود']==='بله'?num(r?.['ناهار']):0)+num(r?.['تعمیر'])+num(r?.['جریمه']);
  return Math.max(0,span-deduction);
 }
 function repairRecord(r){
  if(!r)return false;
  const c=findContract(r['نام راننده']||r['نام و نام خانوادگی راننده'],r['معدن'],'');
  const rate=num(r['مبلغ قرارداد'])||(c?.rate||0),unit=clean(r['نوع توافق'])||(c?.unit||'');
  const mins=minutes(r);
  if(!mins||!rate||!unit.includes('ساعتی'))return false;
  const amount=Math.round(mins/60*rate);
  const changed=num(r['مبلغ کارکرد برآوردی'])!==amount||num(r['مبلغ قرارداد'])!==rate||!clean(r['نوع توافق']);
  if(changed){
   r['مبلغ قرارداد']=rate;r['نوع توافق']=unit;r['کارکرد خالص (دقیقه)']=mins;
   r['کارکرد خالص']=fa(Math.floor(mins/60)+' ساعت و '+(mins%60)+' دقیقه');
   r['مبلغ کارکرد برآوردی']=amount;
  }
  return changed;
 }
 function syncActiveForm(){
  const form=document.getElementById('workForm'),driver=document.getElementById('workDriver');
  if(!form||!driver||!driver.value)return;
  const type=document.getElementById('workMachine')?.value||'';
  const option=driver.selectedOptions?.[0],mine=option?.dataset?.mine||document.getElementById('workMineSelect')?.value||document.getElementById('workMine')?.value||'';
  const c=findContract(driver.value,mine,type);
  const rate=num(option?.dataset?.amount)||c?.rate||num(document.getElementById('workContractAmount')?.value);
  const unit=clean(option?.dataset?.unit)||c?.unit||clean(document.getElementById('workUnit')?.value);
  const rateInput=form.elements.namedItem('مبلغ قرارداد'),unitInput=form.elements.namedItem('نوع توافق');
  if(rateInput&&rate>0)rateInput.value=fa(rate.toLocaleString('en-US'))+' تومان';
  if(unitInput&&unit)unitInput.value=unit;
  if(typeof window.calcWorkTime==='function')window.calcWorkTime();
 }
 function normalizeDate(el){
  if(!el)return;
  el.type='text';el.dir='rtl';el.style.textAlign='right';
  let raw=clean(el.value),d=en(raw).replace(/-/g,'/');
  let m=d.match(/^(\d{4})\/(\d{1,2})\/(\d{1,2})$/);
  if(m){
   let y=+m[1],mo=+m[2],day=+m[3];
   if(y>=1900&&y<=2100){
    const date=new Date(y,mo-1,day,12),parts=new Intl.DateTimeFormat('en-u-ca-persian-nu-latn',{timeZone:'Asia/Tehran',year:'numeric',month:'2-digit',day:'2-digit'}).formatToParts(date),p={};parts.forEach(x=>p[x.type]=x.value);
    y=+p.year;mo=+p.month;day=+p.day;
   }
   if(y>=1300&&y<=1499&&mo>=1&&mo<=12&&day>=1&&day<=31)el.value=fa(y+'/'+String(mo).padStart(2,'0')+'/'+String(day).padStart(2,'0'));
  }
  if(typeof window.fix163Calendar==='function')window.fix163Calendar(el);
 }
 function decorateDetail(index){
  const root=document.getElementById('view'),page=root?.querySelector('.page');
  if(!page||!(/جزئیات کارکرد/.test(page.querySelector('h2')?.textContent||'')))return;
  page.id='driverWorkDetailPage';page.classList.add('fix524DriverWorkDetail');
  page.querySelectorAll('.fix378-backbar,.fix519DetailActions,.fix522DetailActions,hr').forEach(x=>x.remove());
  let rows=[];try{rows=JSON.parse(localStorage.getItem('records:کارکرد راننده‌ها')||'[]')}catch(e){}
  const r=rows[index];if(!r)return;
  if(repairRecord(r))localStorage.setItem('records:کارکرد راننده‌ها',JSON.stringify(rows));
  const mins=minutes(r),rate=num(r['مبلغ قرارداد']),amount=num(r['مبلغ کارکرد برآوردی']);
  page.querySelector('.fix524DailyTotal')?.remove();
  const summary=document.createElement('section');summary.className='fix524DailyTotal';
  summary.innerHTML='<div><span>کارکرد خالص روز</span><strong>'+fa(Math.floor(mins/60)+' ساعت و '+(mins%60)+' دقیقه')+'</strong></div><div><span>جمع مبلغ روزانه</span><strong>'+fa((amount||Math.round(mins/60*rate)).toLocaleString('en-US'))+' تومان</strong></div>';
  const heading=page.querySelector('h2');if(heading)heading.insertAdjacentElement('afterend',summary);else page.prepend(summary);
  const del=[...page.querySelectorAll('button')].find(b=>/حذف این ثبت/.test(clean(b.textContent)));
  let edit=[...page.querySelectorAll('button')].find(b=>/ویرایش ثبت/.test(clean(b.textContent)));
  if(!edit){edit=document.createElement('button');edit.type='button';edit.textContent='ویرایش ثبت';}
  edit.onclick=()=>{if(typeof window.driverWorkEdit==='function')window.driverWorkEdit(index);else if(typeof window.editDriverWorkRecord==='function')window.editDriverWorkRecord(index);else if(typeof window.appToast==='function')window.appToast('تابع ویرایش در دسترس نیست');};
  if(del){let row=page.querySelector('.fix524DetailActions');if(!row){row=document.createElement('div');row.className='fix524DetailActions';del.parentNode.insertBefore(row,del);}row.append(edit,del)}
  else if(!edit.isConnected)summary.insertAdjacentElement('afterend',edit);
 }
 const oldDetail=window.driverWorkDetail;
 if(typeof oldDetail==='function'&&!oldDetail.__fix524){
  const wrapped=function(index){const result=oldDetail.apply(this,arguments);const i=Number(index);setTimeout(()=>decorateDetail(i),0);return result};
  wrapped.__fix524=true;window.driverWorkDetail=wrapped;
 }
 document.addEventListener('change',e=>{
  if(e.target?.id==='workDriver'){setTimeout(syncActiveForm,0)}
  if(e.target?.matches?.('#workForm [name="تاریخ"]'))normalizeDate(e.target);
 },true);
 document.addEventListener('input',e=>{
  if(e.target?.closest?.('#workForm')&&e.target?.name!=='تاریخ')setTimeout(syncActiveForm,0);
 },true);
 document.addEventListener('submit',e=>{if(e.target?.id==='workForm')syncActiveForm()},true);
 document.addEventListener('change',e=>{if(e.target?.closest?.('#workForm')&&e.target?.name!=='تاریخ')setTimeout(syncActiveForm,0)},true);
 const root=document.getElementById('view');
 if(root&&!root.dataset.fix524Observer){
  root.dataset.fix524Observer='1';
  new MutationObserver(()=>{
   const el=root.querySelector('#workDetails input[name="تاریخ"]');
   if(el&&!el.dataset.fix524Date){el.dataset.fix524Date='1';normalizeDate(el)}
   const h=root.querySelector('.page h2')?.textContent||'';
   if(/جزئیات کارکرد/.test(h)&&!root.querySelector('.fix524DailyTotal')){
    const rows=(()=>{try{return JSON.parse(localStorage.getItem('records:کارکرد راننده‌ها')||'[]')}catch(e){return []}})();
    const page=root.querySelector('.page'),del=page?.querySelector('button[onclick^="deleteDriverWork("]');
    const match=del?.getAttribute('onclick')?.match(/deleteDriverWork\((\d+)\)/);
    if(match)decorateDetail(Number(match[1]));
   }
  }).observe(root,{childList:true,subtree:true});
 }
 const style=document.createElement('style');
 style.textContent='#view .fix524DriverWorkDetail{padding-bottom:18px!important;border:0!important;box-shadow:none!important}#view .fix524DriverWorkDetail::before,#view .fix524DriverWorkDetail::after,#view .fix524DriverWorkDetail hr{display:none!important;content:none!important;border:0!important;box-shadow:none!important}#view .fix524DriverWorkDetail>*{border-bottom:0!important;box-shadow:none!important}#view .fix524DailyTotal{box-sizing:border-box!important;display:grid!important;grid-template-columns:repeat(2,minmax(0,1fr))!important;gap:10px!important;width:100%!important;min-height:104px!important;height:auto!important;overflow:visible!important;margin:14px 0 18px!important;padding:14px!important;border:2px solid #177b4b!important;border-radius:14px!important;background:#eef8f1!important;direction:rtl!important;text-align:center!important}#view .fix524DailyTotal>div{min-width:0!important;display:flex!important;flex-direction:column!important;gap:8px!important;align-items:center!important;justify-content:center!important;overflow-wrap:anywhere!important}#view .fix524DailyTotal span{font-size:14px!important}#view .fix524DailyTotal strong{font-size:clamp(16px,4.6vw,22px)!important;line-height:1.6!important;overflow-wrap:anywhere!important}#view .fix524DetailActions{display:flex!important;gap:10px!important;width:100%!important;margin:14px 0!important;flex-wrap:nowrap!important}#view .fix524DetailActions button{box-sizing:border-box!important;flex:1 1 0!important;min-width:0!important;width:50%!important;margin:0!important;white-space:normal!important}';
 document.head.appendChild(style);
})();
"""
for p in targets:
    s=p.read_text(encoding="utf-8")
    if "FIX524: bind driver work amount" not in s:
        s += "\n"+PATCH+"\n"
    p.write_text(s,encoding="utf-8")

for name in ("app.js","patches.js","persist.js","index.html","style.css","sw.js"):
    copies=[ROOT/name,ROOT/"WEB_VERSION"/name,ROOT/"app/src/main/assets/www"/name]
    if any(not p.is_file() for p in copies):
        raise SystemExit("FIX524 missing runtime mirror: "+name)
    if len({hashlib.sha256(p.read_bytes()).hexdigest() for p in copies})!=1:
        raise SystemExit("FIX524 runtime mirror mismatch: "+name)
for p in targets:
    s=p.read_text(encoding="utf-8")
    if "fix524DailyTotal" not in s or "syncActiveForm" not in s or "window.driverWorkEdit" not in s:
        raise SystemExit("FIX524 audit failed: "+str(p))
print("FIX524 OK: actual driver form contract rate sync, live amount recalculation, Jalali date normalization, detail edit action, daily total card and bottom-rule removal; runtime mirrors identical.")
