#!/usr/bin/env python3
from pathlib import Path
import hashlib

ROOT=Path('.')
JS=r"""
/* FIX530: repair driver-work agreement binding and default Jalali date. */
(function fix530DriverWorkDefaults(){
 if(window.__FIX530_DRIVER_WORK_DEFAULTS__)return;
 window.__FIX530_DRIVER_WORK_DEFAULTS__=true;
 const norm=v=>String(v??'').replace(/[ي]/g,'ی').replace(/[ك]/g,'ک').replace(/[\u200c\u200e\u200f]/g,' ').replace(/\s+/g,' ').trim();
 const fa=v=>String(v??'').replace(/[0-9]/g,d=>'۰۱۲۳۴۵۶۷۸۹'[Number(d)]);
 function today(){
  const parts=new Intl.DateTimeFormat('en-u-ca-persian-nu-latn',{timeZone:'Asia/Tehran',year:'numeric',month:'2-digit',day:'2-digit'}).formatToParts(new Date());
  const p={};parts.forEach(x=>{p[x.type]=x.value});
  return fa(p.year+'/'+p.month+'/'+p.day);
 }
 function setDate(){
  const el=document.querySelector('#workDetails input[name="تاریخ"],#workForm input[name="تاریخ"]');
  if(!el)return;
  el.type='text';el.value=today();el.setAttribute('value',el.value);
  el.setAttribute('dir','rtl');el.style.direction='rtl';el.style.textAlign='right';
  el.readOnly=false;
  if(typeof window.fix163Calendar==='function')window.fix163Calendar(el);
 }
 const oldFill=window.fillDriverWorkDetails;
 if(typeof oldFill==='function'&&!oldFill.__fix530){
  const wrapped=function(){
   const out=oldFill.apply(this,arguments);
   setDate();setTimeout(setDate,0);setTimeout(setDate,80);
   return out;
  };
  wrapped.__fix530=true;window.fillDriverWorkDetails=wrapped;
 }
 function contractForSelected(){
  const machine=document.getElementById('workMachine')?.value||'';
  const driver=document.getElementById('workDriver')?.value||'';
  const mine=document.getElementById('workMineSelect')?.value||document.getElementById('workMine')?.value||'';
  let records=[];try{records=window.load('records:'+machine)||[]}catch(e){}
  const candidates=records.filter(c=>{
   const name=norm(c['نام و نام خانوادگی راننده']||c['نام و نام خانوادگی']||[c['نام راننده'],c['نام خانوادگی راننده']||c['نام راننده خانوادگی']].filter(Boolean).join(' '));
   return name===norm(driver)&&(!mine||!c['معدن']||norm(c['معدن'])===norm(mine));
  });
  const c=candidates[0]||{};
  let unit='';
  for(const [k,v] of Object.entries(c)){
   if(/نوع\s*توافق/.test(norm(k))&&norm(v)){unit=norm(v);break}
  }
  if(!unit)unit=machine==='بیل مکانیکی معدن'?'ماهانه':machine==='بیل مکانیکی اجاره‌ای'?'ساعتی':'';
  const amountKeys=['مبلغ توافقی هر ساعت (تومان)','مبلغ توافقی ساعت کار','مبلغ توافقی ساعتی','مبلغ توافقی ساعتی (تومان)','مبلغ توافقی','مبلغ توافق','مبلغ قرارداد','مبلغ توافقی ماهانه'];
  let amount='';for(const k of amountKeys){if(c[k]!=null&&String(c[k]).trim()){amount=c[k];break}}
  return {c,unit,amount};
 }
 const oldRefresh=window.refreshWorkForm;
 if(typeof oldRefresh==='function'&&!oldRefresh.__fix530){
  const wrapped=function(){
   const out=oldRefresh.apply(this,arguments);
   const driver=document.getElementById('workDriver');
   if(driver&&!driver.dataset.fix530){
    driver.dataset.fix530='1';
    driver.addEventListener('change',()=>{
     const {c,unit,amount}=contractForSelected();
     const unitEl=document.getElementById('workUnit');
     const amountEl=document.getElementById('workContractAmount');
     const mineEl=document.getElementById('workMineSelect')||document.getElementById('workMine');
     if(unitEl)unitEl.value=unit;
     if(amountEl&&amount!==''){
      const n=typeof window.driverNumeric==='function'?window.driverNumeric(amount):Number(String(amount).replace(/[^0-9.]/g,''));
      amountEl.value=(typeof window.driverFaDigits==='function'?window.driverFaDigits(n.toLocaleString('en-US')):fa(n.toLocaleString('en-US')))+' تومان';
     }
     if(mineEl&&c['معدن'])mineEl.value=c['معدن'];
     if(typeof window.fillDriverWorkDetails==='function'){
      window.fillDriverWorkDetails(unit,c['تایم صبحانه']||0,c['تایم ناهار']||0,c['هزینه صبحانه به عهده']||'',c['هزینه ناهار به عهده']||'');
      setDate();setTimeout(setDate,0);setTimeout(setDate,80);
     }
    });
   }
   return out;
  };
  wrapped.__fix530=true;window.refreshWorkForm=wrapped;
 }
})();
"""
for name in ('patches.js',):
 paths=[ROOT/name,ROOT/'WEB_VERSION'/name,ROOT/'app'/'src'/'main'/'assets'/'www'/name]
 if not all(p.is_file() for p in paths):raise SystemExit('FIX530 missing runtime mirror: '+name)
 current=paths[0].read_text(encoding='utf-8')
 marker='FIX530: repair driver-work agreement binding'
 if marker not in current:
  updated=current.rstrip()+'\n\n'+JS.strip()+'\n'
  for p in paths:p.write_text(updated,encoding='utf-8')
 else:
  start=current.rfind('/* FIX530:')
  end=current.find('})();',start)+4
  if start<0 or end<4:raise SystemExit('Cannot locate existing FIX530 block')
  updated=current[:start]+JS.strip()+current[end:]
  for p in paths:p.write_text(updated,encoding='utf-8')
for name in ('app.js','patches.js','persist.js','index.html','style.css','sw.js'):
 paths=[ROOT/name,ROOT/'WEB_VERSION'/name,ROOT/'app'/'src'/'main'/'assets'/'www'/name]
 if all(p.is_file() for p in paths):
  hashes={hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}
  if len(hashes)!=1:raise SystemExit('FIX530 runtime mirror mismatch: '+name)
print('FIX530 applied: agreement type and current Jalali date repaired.')
