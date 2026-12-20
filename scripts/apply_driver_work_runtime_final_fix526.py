from pathlib import Path
import hashlib

ROOT=Path(".")
TARGETS=[ROOT/"app/src/main/assets/www/patches.js",ROOT/"WEB_VERSION/patches.js",ROOT/"patches.js"]
if any(not p.is_file() for p in TARGETS):
    raise SystemExit("FIX526: runtime patches.js mirror missing")

PATCH=r'''/* FIX526: final runtime repair for driver work form calculation, exact saved Jalali date and detail actions. */
(function fix526DriverWorkFinalRuntime(){
 if(window.__FIX526__)return;window.__FIX526__=true;
 const clean=v=>String(v??'').replace(/[ي]/g,'ی').replace(/[ك]/g,'ک').replace(/[\u200c\u200f\u200e]/g,' ').replace(/\s+/g,' ').trim();
 const en=v=>String(v??'').replace(/[۰-۹]/g,d=>'۰۱۲۳۴۵۶۷۸۹'.indexOf(d)).replace(/[٠-٩]/g,d=>'٠١٢٣٤٥٦٧٨٩'.indexOf(d));
 const fa=v=>String(v??'').replace(/[0-9]/g,d=>'۰۱۲۳۴۵۶۷۸۹'[Number(d)]);
 const num=v=>{const n=Number(en(v).replace(/[٬,،\s]/g,'').replace(/[^0-9.-]/g,''));return Number.isFinite(n)?n:0};
 const root=()=>document.getElementById('view');
 function jalali(v){
  let s=en(clean(v)).replace(/[.\-]/g,'/').replace(/\s/g,'');
  const m=s.match(/^(\d{4})\/(\d{1,2})\/(\d{1,2})$/);if(!m)return clean(v);
  let y=+m[1],mo=+m[2],d=+m[3];
  if(y>=1900&&y<=2100){const dt=new Date(y,mo-1,d,12),p={};new Intl.DateTimeFormat('en-u-ca-persian-nu-latn',{timeZone:'Asia/Tehran',year:'numeric',month:'2-digit',day:'2-digit'}).formatToParts(dt).forEach(x=>p[x.type]=x.value);y=+p.year;mo=+p.month;d=+p.day;}
  if(y<1300||y>1499||mo<1||mo>12||d<1||d>31)return clean(v);
  return fa(y+'/'+String(mo).padStart(2,'0')+'/'+String(d).padStart(2,'0'));
 }
 function duration(v){
  const s=en(v);
  if(/نیم\s*ساعت/.test(s))return 30;
  if(/یک\s*ربع/.test(s))return 15;
  if(/سه\s*ربع/.test(s))return 45;
  const hm=s.match(/(\d+)\s*[:：]\s*(\d+)/);if(hm)return +hm[1]*60+(+hm[2]);
  const h=s.match(/(\d+(?:\.\d+)?)\s*ساعت/),m=s.match(/(\d+(?:\.\d+)?)\s*دقیق/);
  if(h||m)return Math.round(+(h?.[1]||0)*60+(m?.[1]||0));
  return num(s);
 }
 function minutes(r){
  const a=String(r['شروع']||'').match(/^(\d{1,2}):(\d{2})/),b=String(r['پایان']||'').match(/^(\d{1,2}):(\d{2})/);
  if(!a||!b)return Math.max(0,num(r['کارکرد خالص (دقیقه)']));
  let span=(+b[1]*60 + +b[2])-(+a[1]*60 + +a[2]);if(span<0)span+=1440;
  const deduction=(r['کسر صبحانه اعمال شود']==='بله'?duration(r['صبحانه']):0)+(r['کسر ناهار اعمال شود']==='بله'?duration(r['ناهار']):0)+duration(r['تعمیر'])+duration(r['جریمه']);
  return Math.max(0,span-deduction);
 }
 window.driverNumeric=num;window.driverWorkMinutes=minutes;
 window.calcWorkTime=function(){
  const f=document.getElementById('workForm');if(!f)return 0;
  const r=Object.fromEntries(new FormData(f)),m=minutes(r),unit=clean(r['نوع توافق']),rate=num(r['مبلغ قرارداد']);
  const pay=unit.includes('ساعتی')?Math.round(m/60*rate):num(r['مبلغ کارکرد برآوردی']);
  const net=document.getElementById('workNet'),hidden=document.getElementById('workNetMinutes'),amount=document.getElementById('workPayValue');
  if(net)net.value=fa(Math.floor(m/60)+' ساعت و '+(m%60)+' دقیقه');
  if(hidden)hidden.value=String(m);
  if(amount)amount.value=fa(pay.toLocaleString('en-US'));
  return m;
 };
 function syncCalculation(){if(document.getElementById('workForm'))window.calcWorkTime()}
 document.addEventListener('input',e=>{if(e.target?.closest?.('#workForm'))syncCalculation()},true);
 document.addEventListener('change',e=>{if(e.target?.closest?.('#workForm'))syncCalculation()},true);
 document.addEventListener('submit',e=>{
  const f=e.target;if(f?.id!=='workForm')return;
  const date=f.querySelector('input[name="تاریخ"]');
  if(date){const d=jalali(date.value);date.value=d;date.setAttribute('value',d);}
  syncCalculation();
 },true);
 let currentIndex=-1;
 const oldDetail=window.driverWorkDetail;
 if(typeof oldDetail==='function'&&!oldDetail.__fix526){
  const wrapped=function(i){currentIndex=Number(i);window.__driverWorkActiveIndex=currentIndex;const out=oldDetail.apply(this,arguments);setTimeout(repair,0);setTimeout(repair,80);return out};
  wrapped.__fix526=true;window.driverWorkDetail=wrapped;
 }
 function getIndex(page){
  for(const b of [...page.querySelectorAll('button')]){
   const s=b.getAttribute('onclick')||'',m=s.match(/(?:deleteDriverWork|driverWorkEdit|editDriverWorkRecord)\s*\(\s*(\d+)/);
   if(m)return +m[1];
  }
  const n=Number(window.__driverWorkActiveIndex??currentIndex);
  return Number.isInteger(n)&&n>=0?n:-1;
 }
 function repair(){
  const page=root()?.querySelector('.page');
  if(!page||!clean(page.querySelector('h2')?.textContent).includes('جزئیات کارکرد'))return;
  const index=getIndex(page);if(index<0)return;
  const rows=(()=>{try{return JSON.parse(localStorage.getItem('records:کارکرد راننده‌ها')||'[]')}catch(e){return []}})(),r=rows[index];
  if(!r)return;
  page.id='driverWorkDetailPage';page.dataset.fix526Index=String(index);
  const m=minutes(r),rate=num(r['مبلغ قرارداد']),unit=clean(r['نوع توافق']);
  if(m>0){r['کارکرد خالص (دقیقه)']=m;r['کارکرد خالص']=fa(Math.floor(m/60)+' ساعت و '+(m%60)+' دقیقه');}
  if(m>0&&rate>0&&unit.includes('ساعتی'))r['مبلغ کارکرد برآوردی']=Math.round(m/60*rate);
  localStorage.setItem('records:کارکرد راننده‌ها',JSON.stringify(rows));
  page.querySelectorAll('.fix378-daily-total,.fix522-daily-total').forEach(x=>x.remove());
  const phrase='جمع مبلغ کل کارکرد روز';
  [...page.querySelectorAll('div,section')].filter(el=>el!==page&&clean(el.textContent).includes(phrase)&&![...el.children].some(ch=>clean(ch.textContent).includes(phrase))).forEach(el=>el.remove());
  page.querySelectorAll('.fix524DetailActions,.fix525DetailActions,.fix522DetailActions,.fix519DetailActions,.fix526DetailActions').forEach(x=>x.remove());
  [...page.querySelectorAll('button')].filter(b=>/^(ویرایش ثبت|حذف این ثبت)$/.test(clean(b.textContent))).forEach(b=>b.remove());
  const actions=document.createElement('div');actions.className='fix526DetailActions';
  const edit=document.createElement('button');edit.type='button';edit.textContent='ویرایش ثبت';
  edit.onclick=()=>{if(typeof window.driverWorkEdit==='function')window.driverWorkEdit(index);else window.appToast?.('تابع ویرایش در دسترس نیست')};
  const del=document.createElement('button');del.type='button';del.textContent='حذف این ثبت';
  del.onclick=()=>{if(typeof window.deleteDriverWork==='function')window.deleteDriverWork(index);else window.appToast?.('تابع حذف در دسترس نیست')};
  actions.append(edit,del);
  const exportList=[...page.querySelectorAll('.list')].find(el=>[...el.querySelectorAll('button')].some(b=>/ذخیره JPG|ذخیره PDF/.test(clean(b.textContent))));
  if(exportList)exportList.parentNode.insertBefore(actions,exportList);else page.appendChild(actions);
  let summary=page.querySelector('.fix524DailyTotal');
  if(!summary){summary=document.createElement('section');summary.className='fix524DailyTotal';const h=page.querySelector('h2');if(h)h.insertAdjacentElement('afterend',summary);else page.prepend(summary);}
  const pay=num(r['مبلغ کارکرد برآوردی'])||Math.round(m/60*rate);
  summary.innerHTML='<div><span>کارکرد خالص روز</span><strong>'+fa(Math.floor(m/60)+' ساعت و '+(m%60)+' دقیقه')+'</strong></div><div><span>جمع مبلغ روزانه</span><strong>'+fa(pay.toLocaleString('en-US'))+' تومان</strong></div>';
  summary.style.cssText='box-sizing:border-box;width:100%;max-width:100%;min-height:96px;height:auto;overflow:visible;margin:14px 0 18px;padding:14px;border:2px solid #177b4b;border-radius:14px;background:#eef8f1;display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:10px;direction:rtl;text-align:center';
 }
 const rootEl=root();
 if(rootEl&&!rootEl.dataset.fix526Observer){rootEl.dataset.fix526Observer='1';new MutationObserver(()=>{const h=clean(rootEl.querySelector('.page h2')?.textContent);if(h.includes('جزئیات کارکرد'))setTimeout(repair,0)}).observe(rootEl,{childList:true,subtree:true});}
 const style=document.createElement('style');style.textContent='#view .fix526DetailActions{display:flex!important;gap:10px!important;width:100%!important;margin:16px 0!important;flex-wrap:nowrap!important}#view .fix526DetailActions>button{flex:1 1 0!important;min-width:0!important;width:50%!important;margin:0!important;white-space:normal!important;padding:12px 8px!important}#view .fix524DailyTotal strong{overflow-wrap:anywhere!important;line-height:1.6!important}';document.head.appendChild(style);
})();
'''
for p in TARGETS:
    s=p.read_text(encoding="utf-8")
    if "FIX526: final runtime repair for driver work form calculation" not in s:
        p.write_text(s+"\n"+PATCH+"\n",encoding="utf-8")
for name in ("app.js","patches.js","persist.js","index.html","style.css","sw.js"):
    copies=[ROOT/name,ROOT/"WEB_VERSION"/name,ROOT/"app/src/main/assets/www"/name]
    if any(not p.is_file() for p in copies): raise SystemExit("FIX526 missing runtime mirror: "+name)
    if len({hashlib.sha256(p.read_bytes()).hexdigest() for p in copies})!=1: raise SystemExit("FIX526 runtime mirror mismatch: "+name)
print("FIX526 appended to synchronized Android, web and root runtime mirrors.")
