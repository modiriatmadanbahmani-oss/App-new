from pathlib import Path
import hashlib, zipfile, tempfile, shutil
ROOT=Path('.')
JS=[ROOT/'app.js',ROOT/'WEB_VERSION/app.js',ROOT/'app/src/main/assets/www/app.js']
for p in JS:
    s=p.read_text(encoding='utf-8')
    old="'مبلغ توافقی هر ساعت (تومان)','تایم صبحانه','تایم ناهار','سوخت به عهده'"
    new="'مبلغ توافقی هر ساعت (تومان)','تایم صبحانه','مدت کسر صبحانه (دقیقه)','تایم ناهار','مدت کسر ناهار (دقیقه)','سوخت به عهده'"
    if old in s:s=s.replace(old,new,1)
    elif new not in s:raise SystemExit('Lease contract field list anchor missing in '+str(p))
    # Add dedicated numeric field renderer
    anchor="if(f==='متن قرارداد')return"
    special="if(f==='مدت کسر صبحانه (دقیقه)'||f==='مدت کسر ناهار (دقیقه)')return `<label>\u0645\u062f\u062a ${esc(f.includes('\u0635\u0628\u062d\u0627\u0646\u0647')?'\u06a9\u0633\u0631 \u0635\u0628\u062d\u0627\u0646\u0647':'\u06a9\u0633\u0631 \u0646\u0627\u0647\u0627\u0631')} (\u062f\u0642\u06cc\u0642\u0647)</label><input name="${esc(f)}" type="number" min="0" step="1" inputmode="numeric" placeholder="\u0645\u062b\u0644\u0627\u064b ۳۰" value="0"><small>\u0645\u062f\u062a \u0627\u0633\u062a\u0631\u0627\u062d\u062a \u0628\u0631\u0627\u06cc \u06a9\u0633\u0631 \u0627\u0632 \u06a9\u0627\u0631\u06a9\u0631\u062f \u0631\u0648\u0632\u0627\u0646\u0647</small>`;"
    if special not in s:
      if anchor not in s:raise SystemExit('fieldHTML insertion point missing '+str(p))
      s=s.replace(anchor,special+anchor,1)
    # Contract duration aliases only, never confuse meal clock-time with duration
    oldmap="breakfast:c['صبحانه']||c['تایم صبحانه']||c['صبحانه (دقیقه)']||0,lunch:c['تایم ناهار']||c['ناهار']||0"
    newmap="breakfast:c['مدت کسر صبحانه (دقیقه)']??c['مدت صبحانه (دقیقه)']??c['کسر صبحانه (دقیقه)']??c['صبحانه (دقیقه)']??c['مدت صبحانه']??0,lunch:c['مدت کسر ناهار (دقیقه)']??c['مدت ناهار (دقیقه)']??c['کسر ناهار (دقیقه)']??c['ناهار (دقیقه)']??c['مدت ناهار']??0"
    if oldmap in s:s=s.replace(oldmap,newmap,1)
    elif newmap not in s:raise SystemExit('Driver contract meal mapping anchor missing '+str(p))
    # Make Persian digits explicit (WebView locale can still render Latin digits)
    anchor="function fillDriverWorkDetails(unit,breakfast=0,lunch=0){"
    if anchor not in s:raise SystemExit('fillDriverWorkDetails missing '+str(p))
    helper="function driverFaDigits(v){return String(v??'').replace(/[0-9]/g,d=>'۰۱۲۳۴۵۶۷۸۹'[Number(d)])}function driverFaDate(){return driverFaDigits(new Date().toLocaleDateString('fa-IR',{timeZone:'Asia/Tehran'}).replace(/-/g,'/'))}"
    if 'function driverFaDigits(v)' not in s:s=s.replace(anchor,helper+anchor,1)
    s=s.replace("value="${new Date().toLocaleDateString('fa-IR',{timeZone:'Asia/Tehran'})}"","value="${driverFaDate()}"",1)
    # duration parser: time ranges and Persian words
    old="function contractMinutes(v){if(v==null||v==='')return 0;let s=String(v).replace(/[۰-۹]/g,d=>'۰۱۲۳۴۵۶۷۸۹'.indexOf(d));if(s.includes(':')){let [h,m]=s.split(':').map(Number);return (h||0)*60+(m||0)}return Number(s)||0}"
    new="function contractMinutes(v){if(v==null||v==='')return 0;let s=String(v).trim().replace(/[۰-۹]/g,d=>'۰۱۲۳۴۵۶۷۸۹'.indexOf(d)).replace(/[٠-٩]/g,d=>'٠١٢٣٤٥٦٧٨٩'.indexOf(d));if(/نیم\s*ساعت/.test(s))return 30;if(/یک\s*ربع/.test(s))return 15;if(/سه\s*ربع/.test(s))return 45;let hm=s.match(/(\\d+)\\s*[:：]\\s*(\\d+)/);if(hm)return (Number(hm[1])||0)*60+(Number(hm[2])||0);let h=s.match(/(\\d+(?:\\.\\d+)?)\\s*ساعت/),m=s.match(/(\\d+(?:\\.\\d+)?)\\s*دقیق/);if(h||m)return Math.round((Number(h?.[1]||0)*60)+(Number(m?.[1]||0)));let n=s.replace(/[^0-9.]/g,'');return Number(n)||0}"
    if old in s:s=s.replace(old,new,1)
    elif new not in s:raise SystemExit('contractMinutes anchor missing '+str(p))
    # Persianize readonly rate and calculated pay
    s=s.replace("workContractAmount.value=driverNumeric(o.dataset.amount).toLocaleString('fa-IR')+' تومان'","workContractAmount.value=driverFaDigits(driverNumeric(o.dataset.amount).toLocaleString('en-US'))+' تومان'",1)
    s=s.replace("if(pv)pv.value=pay.toLocaleString('fa-IR')","if(pv)pv.value=driverFaDigits(pay.toLocaleString('en-US'))",1)
    s=s.replace("if(net)net.value=`${Math.floor(mins/60)} ساعت و ${mins%60} دقیقه`","if(net)net.value=driverFaDigits(`${Math.floor(mins/60)} ساعت و ${mins%60} دقیقه`)",1)
    s=s.replace("r['کارکرد خالص']=`${Math.floor(mins/60)} ساعت و ${mins%60} دقیقه`","r['کارکرد خالص']=driverFaDigits(`${Math.floor(mins/60)} ساعت و ${mins%60} دقیقه`)",1)
    p.write_text(s,encoding='utf-8')
# Synchronize app.js mirrors already patched independently; validate hashes
hashes=[hashlib.sha256(p.read_bytes()).hexdigest() for p in JS]
if len(set(hashes))!=1:raise SystemExit('JS runtime mirrors diverged after FIX438')
# Persist normalized source archive after all changes
archive=ROOT/'Modiriat_Madan_FIX430_ReleaseReady.zip'
if archive.exists():
  with tempfile.TemporaryDirectory() as td:
    with zipfile.ZipFile(archive) as zin: zin.extractall(td)
    base=Path(td)
    for rel in ['app.js','WEB_VERSION/app.js','app/src/main/assets/www/app.js']:
      dest=base/rel;dest.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(ROOT/rel,dest)
    tmp=ROOT/'/tmp-fix438.zip'
    with zipfile.ZipFile(tmp,'w',zipfile.ZIP_DEFLATED) as zout:
      for f in base.rglob('*'):
        if f.is_file():zout.write(f,f.relative_to(base).as_posix())
    shutil.move(str(tmp),str(archive))
print('FIX438 validated: Persian digits for date and money; separate explicit contract meal deduction durations; duration parsing; contract-linked deductions.')
