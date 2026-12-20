from pathlib import Path
import hashlib
R=Path(".")
files=[R/"patches.js",R/"WEB_VERSION/patches.js",R/"app/src/main/assets/www/patches.js"]
PATCH=r"""
/* FIX523: recover hourly work amount from saved driver contract; normalize visible Jalali date. */
(function fix523DriverAmountAndDate(){
 if(window.__FIX523__)return;window.__FIX523__=true;
 const fa=v=>String(v??'').replace(/[0-9]/g,d=>'۰۱۲۳۴۵۶۷۸۹'[Number(d)]);
 const en=v=>String(v??'').replace(/[۰-۹]/g,d=>'۰۱۲۳۴۵۶۷۸۹'.indexOf(d)).replace(/[٠-٩]/g,d=>'٠١٢٣٤٥٦٧٨٩'.indexOf(d));
 const num=v=>{const n=Number(en(v).replace(/[٬,،\\s]/g,'').replace(/[^0-9.-]/g,''));return Number.isFinite(n)?n:0};
 const clean=v=>String(v??'').replace(/\\s+/g,' ').trim();
 const rateKeys=['مبلغ توافقی هر ساعت (تومان)','مبلغ توافق ساعت کار','مبلغ توافقی ساعت کار','مبلغ توافقی ساعتی','مبلغ توافقی ساعتی (تومان)','مبلغ توافقی ساعت','مبلغ توافقی','مبلغ توافق','مبلغ قرارداد'];
 const nameKeys=['نام و نام خانوادگی راننده','نام و نام خانوادگی','نام راننده','راننده'];
 function contractFor(r){
  const wanted=clean(r['نام راننده']||r['نام و نام خانوادگی راننده']);
  const mine=clean(r['معدن']);
  if(!wanted)return null;
  let types=Array.isArray(window.machineTypes)?window.machineTypes:[];
  if(typeof machineTypes!=='undefined'&&Array.isArray(machineTypes))types=machineTypes;
  const found=[];
  for(const type of types){
   let rows=[];try{rows=JSON.parse(localStorage.getItem('records:'+type)||'[]')}catch(_){}
   for(const c of rows){
    let n=nameKeys.map(k=>c[k]).find(v=>clean(v));
    if(!n&&c['نام']&&c['نام خانوادگی'])n=c['نام']+' '+c['نام خانوادگی'];
    if(clean(n)!==wanted)continue;
    if(mine&&clean(c['معدن'])&&clean(c['معدن'])!==mine)continue;
    const raw=rateKeys.map(k=>c[k]).find(v=>v!=null&&clean(v)!=='');
    const unit=clean(c['نوع توافق (ساعتی / تناژ / سرویس)']||c['نوع توافق']||c['نوع توافق مالی']);
    if(raw!=null)found.push({rate:num(raw),unit,raw,type});
   }
  }
  return found.find(x=>x.rate>0&&x.unit.includes('ساعتی'))||found.find(x=>x.rate>0)||null;
 }
 function recalc(r){
  if(!r)return false;
  const unit=clean(r['نوع توافق']);
  let mins=typeof window.driverWorkMinutes==='function'?window.driverWorkMinutes(r):num(r['کارکرد خالص (دقیقه)']);
  if(!mins)mins=num(r['کارکرد خالص (دقیقه)']);
  const c=contractFor(r);
  const rate=num(r['مبلغ قرارداد'])||c?.rate||0;
  const effectiveUnit=unit||c?.unit||'';
  if(mins>0&&rate>0&&effectiveUnit.includes('ساعتی')){
   const amount=Math.round(mins/60*rate);
   if(num(r['مبلغ کارکرد برآوردی'])!==amount||!unit||!num(r['مبلغ قرارداد'])){
    r['مبلغ کارکرد برآوردی']=amount;
    r['مبلغ قرارداد']=rate;
    r['نوع توافق']=effectiveUnit;
    r['کارکرد خالص (دقیقه)']=mins;
    r['کارکرد خالص']=fa(Math.floor(mins/60)+' ساعت و '+(mins%60)+' دقیقه');
    return true;
   }
  }
  return false;
 }
 const oldDetail=window.driverWorkDetail;
 if(typeof oldDetail==='function'&&!oldDetail.__fix523){
  const wrapped=function(index){
   try{const rows=JSON.parse(localStorage.getItem('records:کارکرد راننده‌ها')||'[]');const r=rows[index];if(recalc(r))localStorage.setItem('records:کارکرد راننده‌ها',JSON.stringify(rows));}catch(e){console.warn('FIX523 detail recalculation',e)}
   return oldDetail.apply(this,arguments);
  };
  wrapped.__fix523=true;window.driverWorkDetail=wrapped;
 }
 const oldFill=window.fillDriverWorkDetails;
 if(typeof oldFill==='function'&&!oldFill.__fix523){
  const wrapped=function(){
   const out=oldFill.apply(this,arguments);
   setTimeout(()=>{
    const el=document.querySelector('#workForm input[name="تاریخ"]');
    if(!el)return;
    el.type='text';el.inputMode='none';el.dir='rtl';el.style.textAlign='right';
    const raw=clean(el.value);
    const digits=en(raw);
    if(/^\\d{4}-\\d{2}-\\d{2}$/.test(digits)){
     const d=new Date(digits+'T12:00:00');
     const parts=new Intl.DateTimeFormat('en-u-ca-persian',{timeZone:'Asia/Tehran',year:'numeric',month:'2-digit',day:'2-digit'}).formatToParts(d);
     const o={};parts.forEach(p=>o[p.type]=p.value);
     el.value=fa(o.year+'/'+o.month+'/'+o.day);
    }else if(/^\\d{4}\\/\\d{1,2}\\/\\d{1,2}$/.test(digits)){
     const [y,m,d]=digits.split('/');el.value=fa(y+'/'+m.padStart(2,'0')+'/'+d.padStart(2,'0'));
    }
    if(typeof window.fix163Calendar==='function')window.fix163Calendar(el);
   },0);
   return out;
  };
  wrapped.__fix523=true;window.fillDriverWorkDetails=wrapped;
 }
 document.addEventListener('change',e=>{
  if(e.target?.id==='workDriver'||e.target?.closest?.('#workForm'))setTimeout(()=>{if(typeof window.calcWorkTime==='function')window.calcWorkTime()},0);
 },true);
})();
"""
for p in files:
 s=p.read_text(encoding="utf-8")
 if "FIX523: recover hourly work amount" not in s:s+="\\n"+PATCH+"\\n"
 p.write_text(s,encoding="utf-8")
for p in files:
 if len({hashlib.sha256(x.read_bytes()).hexdigest() for x in files})!=1:raise SystemExit("FIX523 runtime mirrors differ")
print("FIX523 OK: missing hourly amounts are reconstructed from the matching saved contract and persisted; visible work-date input is normalized to Jalali.")
