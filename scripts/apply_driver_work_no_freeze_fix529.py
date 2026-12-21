from pathlib import Path
import hashlib

ROOT=Path('.')
TARGETS=[ROOT/'patches.js', ROOT/'WEB_VERSION'/'patches.js', ROOT/'app'/'src'/'main'/'assets'/'www'/'patches.js']
if any(not p.is_file() for p in TARGETS):
    raise SystemExit('FIX529: one or more patches.js runtime targets are missing')

JS=r"""
/* FIX529: isolate driver-folder/detail rendering from full contract scans and oversized record values. */
(function fix529DriverDetailNoFreeze(){
 if(window.__FIX529_DRIVER_DETAIL__)return;
 window.__FIX529_DRIVER_DETAIL__=true;
 const root=()=>document.getElementById('view');
 const clean=v=>String(v??'').replace(/[ي]/g,'ی').replace(/[ك]/g,'ک').replace(/[\\u200c\\u200f\\u200e]/g,' ').replace(/\\s+/g,' ').trim();
 const latin=v=>String(v??'').replace(/[۰-۹]/g,d=>'۰۱۲۳۴۵۶۷۸۹'.indexOf(d)).replace(/[٠-٩]/g,d=>'٠١٢٣٤٥٦٧٨٩'.indexOf(d));
 const fa=v=>String(v??'').replace(/[0-9]/g,d=>'۰۱۲۳۴۵۶۷۸۹'[Number(d)]);
 const esc=v=>typeof window.esc==='function'?window.esc(String(v??'')):String(v??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
 const read=()=>{try{const a=JSON.parse(localStorage.getItem('records:کارکرد راننده‌ها')||'[]');return Array.isArray(a)?a:[]}catch(e){return []}};
 const name=r=>clean(r?.['نام راننده']||r?.['نام و نام خانوادگی راننده']||r?.['نام کامل راننده']||[r?.['نام'],r?.['نام خانوادگی']].filter(Boolean).join(' '))||'بدون نام';
 const date=r=>String(r?.['تاریخ']||r?._date||'');
 const number=v=>{const n=Number(latin(v).replace(/[٬,،\\s]/g,'').replace(/[^0-9.-]/g,''));return Number.isFinite(n)?n:0};
 const minutes=r=>{if(typeof window.driverWorkMinutes==='function'){try{return Math.max(0,Number(window.driverWorkMinutes(r))||0)}catch(e){}}return Math.max(0,number(r?.['کارکرد خالص (دقیقه)']))};
 // Deliberately never calls driverWorkAmount/contractInfo: those may scan every machine contract on detail navigation.
 const amount=r=>{const saved=number(r?.['مبلغ کارکرد برآوردی']);if(saved>0)return saved;const rate=number(r?.['مبلغ قرارداد']);const unit=clean(r?.['نوع توافق']);return unit.includes('ساعتی')&&rate>0?Math.round(minutes(r)/60*rate):0};
 const dateSort=v=>latin(v).replace(/[^0-9]/g,'').slice(0,8);
 let folderName='';
 function showFolder(n){
  folderName=clean(n);window._driverHistoryName=folderName;
  try{
   const rows=read(),items=[];
   for(let i=0;i<rows.length;i++)if(name(rows[i])===folderName)items.push({index:i,record:rows[i]});
   items.sort((a,b)=>dateSort(date(b.record)).localeCompare(dateSort(date(a.record))));
   const v=root();if(!v)return;
   v.innerHTML='<div class="page fix529DriverFolder"><button class="back" id="fix529FolderBack" type="button">بازگشت به فهرست و سوابق راننده‌ها</button><h2>📁 '+esc(folderName)+'</h2><p>تعداد سوابق: '+fa(items.length)+'</p><div id="fix529FolderRows" class="list">'+items.map(x=>'<div class="record"><strong>'+esc(date(x.record)||'بدون تاریخ')+'</strong><p>'+esc(x.record['معدن']||'معدن نامشخص')+' | '+esc(x.record['کارکرد خالص']||'')+' | '+fa(amount(x.record).toLocaleString('en-US'))+' تومان</p><button type="button" data-index="'+x.index+'">جزئیات</button></div>').join('')+'</div></div>';
   document.getElementById('fix529FolderBack').onclick=()=>window.driverWorkRecordsPage?.();
   v.querySelectorAll('#fix529FolderRows [data-index]').forEach(b=>b.onclick=()=>{window._driverWorkDetailSource='folder';window.driverWorkDetail(Number(b.dataset.index))});
  }catch(e){console.error('FIX529 folder render',e);window.appToast?.('نمایش پوشه راننده با خطا روبه‌رو شد.');}
 }
 window.openDriverWorkFolder=showFolder;
 window.driverWorkDetail=function(index){
  try{
   index=Number(index);const rows=read(),r=rows[index];if(!Number.isInteger(index)||!r)return;
   const m=minutes(r),pay=amount(r),history=clean(window._driverHistoryName||''),source=window._driverWorkDetailSource||'';
   const fields=Object.entries(r).filter(([k,v])=>!k.startsWith('_')&&!/GPS|جغرافیایی|اعمال شود/.test(k)&&k!=='امضاء روزانه راننده'&&v!==''&&v!=null&&typeof v!=='object');
   const detail=fields.map(([k,v])=>{
    let shown=k==='مبلغ کارکرد برآوردی'?pay:v;
    let value=String(shown??'');
    if(/^data:image\\//i.test(value))return '';
    if(value.length>700)value=value.slice(0,700)+'…';
    if(typeof window.isMoneyField==='function'&&window.isMoneyField(k)&&typeof window.moneyFormat==='function'){try{value=window.moneyFormat(shown)}catch(e){}}
    return '<p><b>'+esc(k)+':</b> '+esc(value)+'</p>';
   }).join('');
   const sig=typeof r['امضاء روزانه راننده']==='string'&&/^data:image\\//i.test(r['امضاء روزانه راننده'])?'<p><b>امضای روزانه راننده:</b><br><img alt="امضای راننده" src="'+esc(r['امضاء روزانه راننده'])+'" style="width:220px;max-width:100%;max-height:120px;object-fit:contain;border:1px solid #ccc"></p>':'<p><b>امضای روزانه راننده:</b> ثبت نشده</p>';
   const v=root();if(!v)return;
   v.innerHTML='<div class="page fix529DriverDetail"><button class="back" id="fix529DetailBack" type="button">'+(history?'بازگشت به سوابق راننده':'بازگشت به فهرست و سوابق راننده‌ها')+'</button><h2>جزئیات کارکرد</h2><section class="fix528DailyTotal"><div><span>کارکرد خالص روز</span><strong>'+fa(Math.floor(m/60)+' ساعت و '+m%60+' دقیقه')+'</strong></div><div><span>جمع مبلغ روزانه</span><strong>'+fa(pay.toLocaleString('en-US'))+' تومان</strong></div></section>'+detail+sig+'<div class="fix528Actions"><button type="button" id="fix529Edit">ویرایش اطلاعات کارکرد</button><button type="button" id="fix529Delete">حذف سابقه کارکرد</button></div><div class="list"><button type="button" id="fix529Pdf">چاپ / ذخیره PDF</button><button type="button" id="fix529Jpg">ذخیره JPG</button></div></div>';
   document.getElementById('fix529DetailBack').onclick=()=>history?showFolder(history):(source==='registration'?window.driverWorkRegistrationPage?.():window.driverWorkRecordsPage?.());
   document.getElementById('fix529Edit').onclick=()=>window.driverWorkEdit?.(index);
   document.getElementById('fix529Delete').onclick=()=>window.deleteDriverWork?.(index);
   document.getElementById('fix529Pdf').onclick=()=>window.driverWorkRecordExport?.(index,'pdf');
   document.getElementById('fix529Jpg').onclick=()=>window.driverWorkRecordExport?.(index,'jpg');
  }catch(e){console.error('FIX529 detail render',e);window.appToast?.('نمایش جزئیات کارکرد با خطا روبه‌رو شد.');}
 };
 const style=document.createElement('style');style.textContent='#view .fix529DriverDetail,#view .fix529DriverFolder{max-width:100%;box-sizing:border-box}#view .fix529DriverDetail p{overflow-wrap:anywhere;word-break:break-word}';document.head.appendChild(style);
})();
"""
for p in TARGETS:
    current=p.read_text(encoding='utf-8')
    marker='/* FIX529: isolate driver-folder/detail rendering'
    if marker in current: current=current[:current.index(marker)].rstrip()
    p.write_text(current.rstrip()+'\\n\\n'+JS.strip()+'\\n',encoding='utf-8')

# Keep the three shipped runtime copies byte-identical.
for name in ('app.js','patches.js','persist.js','index.html','style.css','sw.js'):
    paths=[ROOT/name,ROOT/'WEB_VERSION'/name,ROOT/'app'/'src'/'main'/'assets'/'www'/name]
    if all(p.is_file() for p in paths):
        hashes={hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}
        if len(hashes)!=1: raise SystemExit('FIX529 runtime mirror mismatch: '+name)
print('FIX529 appended: isolated driver detail and folder pages from contract scans.')
