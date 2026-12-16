from pathlib import Path
import hashlib
ROOT=Path('.')
JS=[ROOT/'app.js',ROOT/'WEB_VERSION/app.js',ROOT/'app/src/main/assets/www/app.js']
for p in JS:
 s=p.read_text(encoding='utf-8')
 old="'مبلغ توافقی هر ساعت (تومان)','تایم صبحانه','تایم ناهار','سوخت به عهده'"
 new="'مبلغ توافقی هر ساعت (تومان)','تایم صبحانه','مدت کسر صبحانه (دقیقه)','تایم ناهار','مدت کسر ناهار (دقیقه)','سوخت به عهده'"
 if old in s:s=s.replace(old,new,1)
 elif new not in s:raise SystemExit('Lease contract field list anchor missing: '+str(p))
 anchor="if(f==='متن قرارداد')return"
 special=r'''if(f==='مدت کسر صبحانه (دقیقه)'||f==='مدت کسر ناهار (دقیقه)')return `<label>\${esc(f)}</label><input name="\${esc(f)}" type="number" min="0" step="1" inputmode="numeric" placeholder="مثلاً ۳۰" value="0"><small>مدت استراحت بر حسب دقیقه برای کسر از کارکرد روزانه</small>`;'''
 if special not in s:
  if anchor not in s:raise SystemExit('fieldHTML insertion point missing: '+str(p))
  s=s.replace(anchor,special+anchor,1)
 oldmap="breakfast:c['صبحانه']||c['تایم صبحانه']||c['صبحانه (دقیقه)']||0,lunch:c['تایم ناهار']||c['ناهار']||0"
 newmap="breakfast:c['مدت کسر صبحانه (دقیقه)']??c['مدت صبحانه (دقیقه)']??c['کسر صبحانه (دقیقه)']??c['صبحانه (دقیقه)']??c['مدت صبحانه']??0,lunch:c['مدت کسر ناهار (دقیقه)']??c['مدت ناهار (دقیقه)']??c['کسر ناهار (دقیقه)']??c['ناهار (دقیقه)']??c['مدت ناهار']??0"
 if oldmap in s:s=s.replace(oldmap,newmap,1)
 elif not (("breakfast:c['مدت کسر صبحانه (دقیقه)']" in s and "lunch:c['مدت کسر ناهار (دقیقه)']" in s) or ("breakfast:c['تایم صبحانه']||0,lunch:c['تایم ناهار']||0,breakfastPayer:c['هزینه صبحانه به عهده']||'',lunchPayer:c['هزینه ناهار به عهده']||''" in s)):raise SystemExit('Driver contract meal mapping anchor missing: '+str(p))
 anchor="function fillDriverWorkDetails(unit,breakfast=0,lunch=0){"
 if anchor not in s and "function fillDriverWorkDetails(unit,breakfast=0,lunch=0,breakfastPayer='',lunchPayer=''){" not in s:raise SystemExit('fillDriverWorkDetails missing: '+str(p))
 helper="function driverFaDigits(v){return String(v??'').replace(/[0-9]/g,d=>'۰۱۲۳۴۵۶۷۸۹'[Number(d)])}function driverFaDate(){return driverFaDigits(new Date().toLocaleDateString('fa-IR',{timeZone:'Asia/Tehran'}).replace(/-/g,'/'))}"
 if 'function driverFaDigits(v)' not in s:s=s.replace(anchor,helper+anchor,1)
 s=s.replace("""value="\${new Date().toLocaleDateString('fa-IR',{timeZone:'Asia/Tehran'})}">""","""value="\${driverFaDate()}">""",1)
 oldparser="function contractMinutes(v){if(v==null||v==='')return 0;let s=String(v).replace(/[۰-۹]/g,d=>'۰۱۲۳۴۵۶۷۸۹'.indexOf(d));if(s.includes(':')){let [h,m]=s.split(':').map(Number);return (h||0)*60+(m||0)}return Number(s)||0}"
 newparser=r"""function contractMinutes(v){if(v==null||v==='')return 0;let s=String(v).trim().replace(/[۰-۹]/g,d=>'۰۱۲۳۴۵۶۷۸۹'.indexOf(d)).replace(/[٠-٩]/g,d=>'٠١٢٣٤٥٦٧٨٩'.indexOf(d));if(/نیم\s*ساعت/.test(s))return 30;if(/یک\s*ربع/.test(s))return 15;if(/سه\s*ربع/.test(s))return 45;let hm=s.match(/(\d+)\s*[:：]\s*(\d+)/);if(hm)return (Number(hm[1])||0)*60+(Number(hm[2])||0);let h=s.match(/(\d+(?:\.\d+)?)\s*ساعت/),m=s.match(/(\d+(?:\.\d+)?)\s*دقیق/);if(h||m)return Math.round((Number(h?.[1]||0)*60)+(Number(m?.[1]||0)));let n=s.replace(/[^0-9.]/g,'');return Number(n)||0}"""
 if oldparser in s:s=s.replace(oldparser,newparser,1)
 elif newparser not in s:raise SystemExit('contractMinutes anchor missing: '+str(p))
 s=s.replace("workContractAmount.value=driverNumeric(o.dataset.amount).toLocaleString('fa-IR')+' تومان'","workContractAmount.value=driverFaDigits(driverNumeric(o.dataset.amount).toLocaleString('en-US'))+' تومان'",1)
 s=s.replace("if(pv)pv.value=pay.toLocaleString('fa-IR')","if(pv)pv.value=driverFaDigits(pay.toLocaleString('en-US'))",1)
 s=s.replace("if(net)net.value=`\${Math.floor(mins/60)} ساعت و \${mins%60} دقیقه`","if(net)net.value=driverFaDigits(`\${Math.floor(mins/60)} ساعت و \${mins%60} دقیقه`)",1)
 s=s.replace("r['کارکرد خالص']=`\${Math.floor(mins/60)} ساعت و \${mins%60} دقیقه`","r['کارکرد خالص']=driverFaDigits(`\${Math.floor(mins/60)} ساعت و \${mins%60} دقیقه`)",1)
 p.write_text(s,encoding='utf-8')

# FIX439: support the single full-name contract field and legacy meal-time values.
for p in JS:
 s=p.read_text(encoding='utf-8')
 old="name:[c['نام راننده'],c['نام خانوادگی راننده']].filter(Boolean).join(' ').trim(),mine:c['معدن']||''"
 new="name:String(c['نام و نام خانوادگی راننده']||c['نام و نام خانوادگی']||[c['نام راننده'],c['نام خانوادگی راننده']||c['نام راننده خانوادگی']].filter(Boolean).join(' ')).replace(/\\s+/g,' ').trim(),mine:c['معدن']||''"
 if old in s:s=s.replace(old,new,1)
 elif new not in s:raise SystemExit('Driver full-name mapping anchor missing: '+str(p))
 s=s.replace("??c['مدت صبحانه']??0","??c['مدت صبحانه']??c['تایم صبحانه']??0",1)
 s=s.replace("??c['مدت ناهار']??0","??c['مدت ناهار']??c['تایم ناهار']??0",1)
 p.write_text(s,encoding='utf-8')

hashes=[hashlib.sha256(p.read_bytes()).hexdigest() for p in JS]
if len(set(hashes))!=1:raise SystemExit('Runtime JavaScript mirrors diverged after FIX438')
print('FIX438 validated: Persian digits for date and money, explicit contract meal-deduction minutes, and contract-linked deductions.')
