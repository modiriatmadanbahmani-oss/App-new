from pathlib import Path
import hashlib

ROOT=Path(".")
TARGETS=[ROOT/"app/src/main/assets/www/patches.js",ROOT/"WEB_VERSION/patches.js",ROOT/"patches.js"]
if any(not p.is_file() for p in TARGETS):
    raise SystemExit("FIX526: runtime patches.js mirror missing")

PATCH=r'''/* FIX526: replace conflicting legacy driver detail wrappers with one authoritative renderer and calculation path. */
(function fix526AuthoritativeDriverWork(){
 if(window.__FIX526__)return;window.__FIX526__=true;
 const clean=v=>String(v??'').replace(/[ي]/g,'ی').replace(/[ك]/g,'ک').replace(/[\u200c\u200f\u200e]/g,' ').replace(/\s+/g,' ').trim();
 const en=v=>String(v??'').replace(/[۰-۹]/g,d=>'۰۱۲۳۴۵۶۷۸۹'.indexOf(d)).replace(/[٠-٩]/g,d=>'٠١٢٣٤٥٦٧٨٩'.indexOf(d));
 const fa=v=>String(v??'').replace(/[0-9]/g,d=>'۰۱۲۳۴۵۶۷۸۹'[Number(d)]);
 const num=v=>{const n=Number(en(v).replace(/[٬,،\s]/g,'').replace(/[^0-9.-]/g,''));return Number.isFinite(n)?n:0};
 function duration(v){const s=en(v);if(/نیم\s*ساعت/.test(s))return 30;if(/یک\s*ربع/.test(s))return 15;if(/سه\s*ربع/.test(s))return 45;const hm=s.match(/(\d+)\s*[:：]\s*(\d+)/);if(hm)return +hm[1]*60+(+hm[2]);const h=s.match(/(\d+(?:\.\d+)?)\s*ساعت/),m=s.match(/(\d+(?:\.\d+)?)\s*دقیق/);if(h||m)return Math.round(+(h?.[1]||0)*60+(m?.[1]||0));return num(s)}
 function minutes(r){const a=String(r['شروع']||'').match(/^(\d{1,2}):(\d{2})/),b=String(r['پایان']||'').match(/^(\d{1,2}):(\d{2})/);if(!a||!b)return Math.max(0,num(r['کارکرد خالص (دقیقه)']));let span=(+b[1]*60 + +b[2])-(+a[1]*60 + +a[2]);if(span<0)span+=1440;return Math.max(0,span-(r['کسر صبحانه اعمال شود']==='بله'?duration(r['صبحانه']):0)-(r['کسر ناهار اعمال شود']==='بله'?duration(r['ناهار']):0)-duration(r['تعمیر'])-duration(r['جریمه']))}
 function jalali(v){let s=en(clean(v)).replace(/[.\-]/g,'/').replace(/\s/g,'');const m=s.match(/^(\d{4})\/(\d{1,2})\/(\d{1,2})$/);if(!m)return clean(v);let y=+m[1],mo=+m[2],d=+m[3];if(y>=1900&&y<=2100){const dt=new Date(y,mo-1,d,12),p={};new Intl.DateTimeFormat('en-u-ca-persian-nu-latn',{timeZone:'Asia/Tehran',year:'numeric',month:'2-digit',day:'2-digit'}).formatToParts(dt).forEach(x=>p[x.type]=x.value);y=+p.year;mo=+p.month;d=+p.day}if(y<1300||y>1499||mo<1||mo>12||d<1||d>31)return clean(v);return fa(y+'/'+String(mo).padStart(2,'0')+'/'+String(d).padStart(2,'0'))}
 window.driverNumeric=num;window.driverWorkMinutes=minutes;
 window.calcWorkTime=function(){const f=document.getElementById('workForm');if(!f)return 0;const r=Object.fromEntries(new FormData(f)),m=minutes(r),u=clean(r['نوع توافق']),rate=num(r['مبلغ قرارداد']),pay=u.includes('ساعتی')?Math.round(m/60*rate):num(r['مبلغ کارکرد برآوردی']);const net=document.getElementById('workNet'),hidden=document.getElementById('workNetMinutes'),amount=document.getElementById('workPayValue');if(net)net.value=fa(Math.floor(m/60)+' ساعت و '+m%60+' دقیقه');if(hidden)hidden.value=String(m);if(amount)amount.value=fa(pay.toLocaleString('en-US'));return m};
 document.addEventListener('input',e=>{if(e.target?.closest?.('#workForm'))window.calcWorkTime()},true);
 document.addEventListener('change',e=>{if(e.target?.closest?.('#workForm'))window.calcWorkTime()},true);
 document.addEventListener('submit',e=>{const f=e.target;if(f?.id!=='workForm')return;const date=f.querySelector('input[name="تاریخ"]');if(date){const d=jalali(date.value);date.value=d;date.setAttribute('value',d)}window.calcWorkTime()},true);
 // Bypass the old FIX378/519/522/524/525 wrappers: they each append or move their own detail UI.
 window.driverWorkDetail=function(index){
  index=Number(index);const rows=typeof window.load==='function'?window.load('records:کارکرد راننده‌ها'):JSON.parse(localStorage.getItem('records:کارکرد راننده‌ها')||'[]');const r=rows[index];if(!r)return;
  const m=minutes(r),rate=num(r['مبلغ قرارداد']),unit=clean(r['نوع توافق']);
  if(m>0){r['کارکرد خالص (دقیقه)']=m;r['کارکرد خالص']=fa(Math.floor(m/60)+' ساعت و '+m%60+' دقیقه')}
  if(m>0&&rate>0&&unit.includes('ساعتی'))r['مبلغ کارکرد برآوردی']=Math.round(m/60*rate);
  rows[index]=r;localStorage.setItem('records:کارکرد راننده‌ها',JSON.stringify(rows));
  const root=document.getElementById('view');if(!root)return;
  const fields=Object.entries(r).filter(([k,v])=>!k.startsWith('_')&&!k.includes('GPS')&&!k.includes('جغرافیایی')&&!k.includes('اعمال شود')&&k!=='امضاء روزانه راننده'&&v!==''&&v!=null);
  const detail=fields.map(([k,v])=>{let value=v;try{if(typeof window.isMoneyField==='function'&&window.isMoneyField(k)&&typeof window.moneyFormat==='function')value=window.moneyFormat(v)}catch(e){}return '<p><b>'+window.esc(k)+':</b> '+window.esc(value)+'</p>'}).join('');
  const pay=num(r['مبلغ کارکرد برآوردی']),signature=r['امضاء روزانه راننده']?'<p><b>امضاء روزانه راننده:</b><br><img src="'+r['امضاء روزانه راننده']+'" style="width:220px;max-height:120px;object-fit:contain;border:1px solid #ccc"></p>':'<p><b>امضاء روزانه راننده:</b> ثبت نشده</p>';
  const historyName=clean(window._driverHistoryName||''),backLabel=historyName?'بازگشت به سوابق راننده':'بازگشت به کارکرد راننده‌ها';
  root.innerHTML='<div class="page fix526DriverDetail"><button class="back" id="fix526DetailBack" type="button">'+backLabel+'</button><h2>جزئیات کارکرد</h2><section class="fix526DailyTotal"><div><span>کارکرد خالص روز</span><strong>'+fa(Math.floor(m/60)+' ساعت و '+m%60+' دقیقه')+'</strong></div><div><span>جمع مبلغ روزانه</span><strong>'+fa(pay.toLocaleString('en-US'))+' تومان</strong></div></section>'+detail+signature+'<div class="fix526DetailActions"><button type="button" id="fix526Edit">ویرایش ثبت</button><button type="button" id="fix526Delete">حذف این ثبت</button></div><div class="list"><button type="button" id="fix526Pdf">چاپ / ذخیره PDF</button><button type="button" id="fix526Jpg">ذخیره JPG</button></div></div>';
  document.getElementById('fix526DetailBack').onclick=()=>{if(historyName&&typeof window.openDriverWorkFolder==='function')window.openDriverWorkFolder(historyName);else if(typeof window.driverWorkPage==='function')window.driverWorkPage()};
  document.getElementById('fix526Edit').onclick=()=>window.driverWorkEdit?.(index);
  document.getElementById('fix526Delete').onclick=()=>window.deleteDriverWork?.(index);
  document.getElementById('fix526Pdf').onclick=()=>window.driverWorkRecordExport?.(index,'pdf');
  document.getElementById('fix526Jpg').onclick=()=>window.driverWorkRecordExport?.(index,'jpg');
 };
 window.driverWorkDetail.__fix526=true;
 const style=document.createElement('style');style.textContent='#view .fix526DriverDetail{padding-bottom:20px!important;border:0!important;box-shadow:none!important}#view .fix526DailyTotal{box-sizing:border-box!important;width:100%!important;max-width:100%!important;min-height:96px!important;height:auto!important;overflow:visible!important;margin:14px 0 18px!important;padding:14px!important;border:2px solid #177b4b!important;border-radius:14px!important;background:#eef8f1!important;display:grid!important;grid-template-columns:repeat(2,minmax(0,1fr))!important;gap:10px!important;direction:rtl!important;text-align:center!important}#view .fix526DailyTotal strong{overflow-wrap:anywhere!important;line-height:1.6!important}#view .fix526DetailActions{display:flex!important;gap:10px!important;width:100%!important;margin:16px 0!important;flex-wrap:nowrap!important}#view .fix526DetailActions>button{flex:1 1 0!important;min-width:0!important;width:50%!important;margin:0!important;white-space:normal!important;padding:12px 8px!important}';
 document.head.appendChild(style);
})();
'''
for p in TARGETS:
    s=p.read_text(encoding="utf-8")
    if "FIX526: replace conflicting legacy driver detail wrappers" not in s:
        p.write_text(s+"\n"+PATCH+"\n",encoding="utf-8")
for name in ("app.js","patches.js","persist.js","index.html","style.css","sw.js"):
    copies=[ROOT/name,ROOT/"WEB_VERSION"/name,ROOT/"app/src/main/assets/www"/name]
    if any(not p.is_file() for p in copies): raise SystemExit("FIX526 missing runtime mirror: "+name)
    if len({hashlib.sha256(p.read_bytes()).hexdigest() for p in copies})!=1: raise SystemExit("FIX526 mirror mismatch: "+name)
print("FIX526 authoritative detail renderer and calculation installed in synchronized runtime mirrors.")
