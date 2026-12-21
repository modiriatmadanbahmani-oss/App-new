#!/usr/bin/env python3
from pathlib import Path
import hashlib

ROOT=Path('.')
JS=r"""
/* FIX530: initialize the driver-work date to today's Jalali date on every new registration.
   The date picker remains available; this only repairs the stale initial value. */
(function fix530DriverWorkTodayDate(){
  if(window.__FIX530_DRIVER_WORK_TODAY__) return;
  window.__FIX530_DRIVER_WORK_TODAY__=true;
  const previous=window.fillDriverWorkDetails;
  if(typeof previous!=='function') return;
  const today=()=>{
    try{
      const p=new Intl.DateTimeFormat('en-u-ca-persian-nu-latn',{
        timeZone:'Asia/Tehran',year:'numeric',month:'2-digit',day:'2-digit'
      }).formatToParts(new Date());
      const v={};p.forEach(x=>v[x.type]=x.value);
      return String(v.year)+'/'+String(v.month).padStart(2,'0')+'/'+String(v.day).padStart(2,'0');
    }catch(e){
      return new Date().toLocaleDateString('fa-IR',{timeZone:'Asia/Tehran'}).replace(/-/g,'/');
    }
  };
  const fa=s=>String(s).replace(/[0-9]/g,d=>'۰۱۲۳۴۵۶۷۸۹'[Number(d)]);
  const wrapped=function(){
    const result=previous.apply(this,arguments);
    const applyToday=()=>{
      const el=document.querySelector('#workForm input[name="تاریخ"]');
      if(!el)return;
      const value=fa(today());
      el.type='text';
      el.value=value;
      el.setAttribute('value',value);
      el.dir='rtl';
      el.style.textAlign='right';
      if(typeof window.fix163Calendar==='function')window.fix163Calendar(el);
    };
    applyToday();
    setTimeout(applyToday,0);
    return result;
  };
  wrapped.__fix530=true;
  window.fillDriverWorkDetails=wrapped;
})();
"""
for name in ('patches.js',):
    paths=[ROOT/name,ROOT/'WEB_VERSION'/name,ROOT/'app'/'src'/'main'/'assets'/'www'/name]
    if not all(p.is_file() for p in paths):
        raise SystemExit('FIX530 missing runtime mirror: '+name)
    current=paths[0].read_text(encoding='utf-8')
    if 'FIX530: initialize the driver-work date' not in current:
        updated=current.rstrip()+'\\n\\n'+JS.strip()+'\\n'
        for p in paths:p.write_text(updated,encoding='utf-8')
for name in ('app.js','patches.js','persist.js','index.html','style.css','sw.js'):
    paths=[ROOT/name,ROOT/'WEB_VERSION'/name,ROOT/'app'/'src'/'main'/'assets'/'www'/name]
    if all(p.is_file() for p in paths):
        hashes={hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}
        if len(hashes)!=1:raise SystemExit('FIX530 runtime mirror mismatch: '+name)
print('FIX530 applied: new driver-work entries default to today in Jalali calendar.')
