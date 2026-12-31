from pathlib import Path
import hashlib

TARGETS = [
    Path("patches.js"),
    Path("WEB_VERSION/patches.js"),
    Path("app/src/main/assets/www/patches.js"),
]
if any(not p.is_file() for p in TARGETS):
    raise SystemExit("FIX562: runtime patches.js mirrors missing")

MARKER = "/* FIX562: intercept the real leave form submit before legacy async handlers. */"
PATCH = r"""
/* FIX562: intercept the real leave form submit before legacy async handlers. */
(function fix562DriverLeaveSubmitAndPrint(){
 if(window.__FIX562_DRIVER_LEAVE__)return;
 window.__FIX562_DRIVER_LEAVE__=true;

 // FIX559 registered a document-capture submit handler that still calls
 // fileInputsToData(). A window-capture handler must stop that older path
 // before it can start, and invoke the synchronous, file-free FIX561 saver.
 window.addEventListener('submit',function(e){
  const form=e.target;
  if(!form||form.id!=='workForm'||!document.getElementById('fix303Leave')?.checked)return;
  e.preventDefault();
  e.stopImmediatePropagation();
  if(typeof window.fix544SaveLeave!=='function'){
   console.error('FIX562: stable leave saver is not installed');
   window.appToast?.('ذخیره مرخصی آماده نیست؛ صفحه را دوباره باز کنید.');
   return;
  }
  window.fix544SaveLeave(form);
 },true);

 // Keep the weekday in the actual field even when the form is re-rendered.
 function syncLeaveField(){
  const cb=document.getElementById('fix303Leave');
  if(!cb?.checked)return;
  const box=document.getElementById('workDetails');
  const date=box?.querySelector('[name="تاریخ"]');
  const field=box?.querySelector('textarea[name="مرخصی"]');
  if(!date||!field)return;
  const ascii=String(date.value||'').replace(/[۰-۹]/g,d=>String('۰۱۲۳۴۵۶۷۸۹'.indexOf(d))).replace(/[٠-٩]/g,d=>String('٠١٢٣٤٥٦٧٨٩'.indexOf(d)));
  const m=ascii.replace(/[٫.\-]/g,'/').match(/(13\d{2}|14\d{2})\/(\d{1,2})\/(\d{1,2})/);
  if(!m)return;
  const jy=+m[1],jm=+m[2],jd=+m[3];
  if(jm<1||jm>12||jd<1||jd>(jm<=6?31:jm<=11?30:30))return;
  let y=jy+1595,days=-355668+365*y+Math.floor(y/33)*8+Math.floor((y%33+3)/4)+jd+(jm<7?(jm-1)*31:(jm-7)*30+186);
  let gy=400*Math.floor(days/146097);days%=146097;
  if(days>36524){days--;gy+=100*Math.floor(days/36524);days%=36524;if(days>=365)days++}
  gy+=4*Math.floor(days/1461);days%=1461;
  if(days>365){gy+=Math.floor((days-1)/365);days=(days-1)%365}
  let gd=days+1;const leap=(gy%4===0&&gy%100!==0)||gy%400===0;
  const md=[0,31,leap?29:28,31,30,31,30,31,31,30,31,30,31];let gm=1;
  while(gm<=12&&gd>md[gm]){gd-=md[gm];gm++}
  if(gm>12)return;
  const day=['یکشنبه','دوشنبه','سه‌شنبه','چهارشنبه','پنجشنبه','جمعه','شنبه'][new Date(gy,gm-1,gd,12).getDay()];
  if(field.value!==day){field.disabled=false;field.value=day;field.dispatchEvent(new Event('input',{bubbles:true}));field.dispatchEvent(new Event('change',{bubbles:true}));}
  const hint=document.getElementById('fix303LeaveDay');if(hint)hint.textContent='روز هفته: '+day;
 }
 const root=document.getElementById('view');
 if(root&&!root.dataset.fix562LeaveObserver){
  root.dataset.fix562LeaveObserver='1';
  new MutationObserver(syncLeaveField).observe(root,{childList:true,subtree:true});
 }
 window.addEventListener('change',e=>{
  if(e.target?.id==='fix303Leave'||e.target?.matches?.('#workDetails [name="تاریخ"]'))setTimeout(syncLeaveField,0);
 },true);
 window.addEventListener('input',e=>{
  if(e.target?.matches?.('#workDetails [name="تاریخ"]'))setTimeout(syncLeaveField,0);
 },true);
 syncLeaveField();
})();

/* FIX562: include the saved weekday in the printed daily leave cell. */
(function fix562DriverLeavePrintWeekday(){
 const marker="const mins=netMinutes(r),daily=isLeave(r)?'مرخصی':(r['کارکرد خالص']||duration(mins));";
 const replacement="const leaveDay=clean(r['روز مرخصی']||r['مرخصی']||'');const mins=netMinutes(r),daily=isLeave(r)?('مرخصی'+(/^(شنبه|یکشنبه|دوشنبه|سه‌شنبه|چهارشنبه|پنجشنبه|جمعه)$/.test(leaveDay)?' - '+leaveDay:'')):(r['کارکرد خالص']||duration(mins));";
 // The Python wrapper replaces this marker in the report source before appending
 // this block, so this runtime assertion is only a defensive check.
 if(typeof window.driverWorkReportPrint!=='function')console.warn('FIX562: driver print function not yet available');
})();
"""

for path in TARGETS:
    source = path.read_text(encoding="utf-8")
    if MARKER in source:
        source = source[:source.index(MARKER)].rstrip() + "\n"
    report_marker = "const mins=netMinutes(r),daily=isLeave(r)?'مرخصی':(r['کارکرد خالص']||duration(mins));"
    report_replacement = "const leaveDay=clean(r['روز مرخصی']||r['مرخصی']||'');const mins=netMinutes(r),daily=isLeave(r)?('مرخصی'+(/^(شنبه|یکشنبه|دوشنبه|سه‌شنبه|چهارشنبه|پنجشنبه|جمعه)$/.test(leaveDay)?' - '+leaveDay:'')):(r['کارکرد خالص']||duration(mins));"
    count = source.count(report_marker)
    if count != 1 and report_replacement not in source:
        raise SystemExit(f"FIX562: expected one active print leave cell in {path}, found {count}")
    if count == 1:
        source = source.replace(report_marker, report_replacement, 1)
    source = source.rstrip() + "\n\n" + PATCH.strip() + "\n"
    path.write_text(source, encoding="utf-8")

hashes = {hashlib.sha256(p.read_bytes()).hexdigest() for p in TARGETS}
if len(hashes) != 1:
    raise SystemExit("FIX562: runtime patches.js mirrors differ")
for path in TARGETS:
    source = path.read_text(encoding="utf-8")
    for token in (MARKER, "window.fix544SaveLeave(form)", "مرخصی'+(/^(شنبه|یکشنبه|دوشنبه|سه‌شنبه|چهارشنبه|پنجشنبه|جمعه)$/"):
        if token not in source:
            raise SystemExit("FIX562 audit failed: " + token)
print("FIX562 applied: leave submit bypasses legacy file conversion; weekday is kept in the form and printed with leave.")
